"""Run the public CLI in an empty directory without any user configuration."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CHECK = Path(__file__).resolve().parents[1] / "scripts" / "check.py"


class CheckTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)

    def cli(self, *args, stdin=b"", status=0, environment=None):
        result = subprocess.run(
            [sys.executable, "-s", "-S", str(CHECK), *args],
            check=False,
            cwd=self.root,
            env={**os.environ, "HOME": str(self.root), "PYTHONPATH": "", **(environment or {})},
            input=stdin,
            capture_output=True,
            timeout=10,
        )
        self.assertEqual(result.returncode, status, (args, result.stdout, result.stderr))
        self.assertNotIn(b"Traceback", result.stderr)
        if status != 2:
            self.assertEqual(result.stderr, b"")
        return result.stdout.decode("utf-8")

    def test_prose_needs_no_heading_or_prefix(self):
        for draft in ["Ready.", "The café is open.", "42", "A risk remains. The cause is unknown."]:
            with self.subTest(draft=draft):
                self.assertEqual(self.cli("--json", "--text", draft), "[]\n")

    def test_blank_input(self):
        self.assertIn("[empty]", self.cli("-", stdin=b" \n\t", status=1))

    def test_literals_match_exactly_in_the_raw_draft(self):
        args = ["--require", "café", "--require=--dry-run"]
        self.cli(*args, "-", stdin="Run `café --dry-run`.".encode())
        issues = json.loads(self.cli(*args, "--json", "--text", "Cafe --dry-run", status=1))
        self.assertEqual([i["id"] for i in issues], ["missing-literal"])
        self.assertIn("café", issues[0]["message"])

    def test_nested_and_mismatched_fences(self):
        draft = "Intro\n  ````md\n```\n~~~~\n````text\n"
        issues = json.loads(self.cli("--json", "--text", draft, status=1))
        self.assertEqual(
            [(i["id"], i["line"], i["col"]) for i in issues], [("unclosed-fence", 2, 3)]
        )
        self.cli("--text", draft + "   `````  \n")
        self.cli("--text", "~~~python\r\n```\r\n~~~\t")
        self.cli("--text", "    ~~~\n```inline```")

    def test_plain_text_can_contain_an_open_fence(self):
        self.cli("--format", "text", "--text", "```python")

    def test_json_is_one_value_without_wrappers(self):
        for draft in ['{"ready":false,"failed":2}', '["café"]', "true", '"~~~"', "null"]:
            with self.subTest(draft=draft):
                self.cli("--format", "json", "--text", draft)
        for draft in ["```json\n{}\n```", "{} {}", "[NaN]", "Infinity", '{"nested":{"x":1,"x":2}}']:
            with self.subTest(draft=draft):
                self.assertIn(
                    "[invalid-json]", self.cli("--format", "json", "--text", draft, status=1)
                )

    def test_file_and_stdin_findings_identify_the_source(self):
        (self.root / "input.json").write_bytes(b"{\n?")
        output = self.cli("--format", "json", "--json", "input.json", "-", status=1)
        first, second = json.loads(output)
        self.assertEqual((first["path"], first["line"], first["col"]), ("input.json", 2, 1))
        self.assertEqual((second["path"], second["id"]), ("-", "empty"))

    def test_invisible_input_is_blank_but_formatting_inside_text_is_valid(self):
        for text in ["\ufeff\n", "\u200b\u2060", "\x00\t", "\u200d \r\n"]:
            with self.subTest(text=text):
                self.assertIn("[empty]", self.cli("-", stdin=text.encode(), status=1))
        self.cli("--text", "a\u200db", "--require", "\u200d")

    def test_bom_and_crlf_do_not_change_raw_literal_matching(self):
        draft = "\ufeff```sh\r\ncommand"
        self.assertIn("1:1 [unclosed-fence]", self.cli("-", stdin=draft.encode(), status=1))
        self.cli("--require", draft, "-", stdin=(draft + "\r\n```").encode())
        self.assertIn(
            "[missing-literal]",
            self.cli(
                "--format", "text", "--require", "sh\ncommand", "-", stdin=draft.encode(), status=1
            ),
        )

    def test_nested_fences_do_not_hide_later_openers(self):
        for block in [
            "- ```sh\n  echo ok\n  ```",
            "1. ~~~\n   text\n   ~~~",
            "<!--\n```\n-->",
            "<pre>\n```\n</pre>",
            "<div>\n```\n</div>",
            "<div>example\n```\n</div>",
            "<![CDATA[\n```\n]]>",
            "<?test\n```\n?>",
        ]:
            with self.subTest(block=block):
                self.cli("--text", block)
                result = self.cli("--text", block + "\n\n```\nunfinished", status=1)
                self.assertIn("5:1 [unclosed-fence]", result)

    def test_paragraphs_and_dividers_do_not_hide_fences(self):
        for prefix in ["* * *", "- - -", "Build log\n<br>", "text\n<span>"]:
            with self.subTest(prefix=prefix):
                draft = prefix + "\n  ~~~sh\necho ok"
                self.cli("--text", draft, status=1)
                self.cli("--text", draft + "\n~~~")

    def test_list_boundaries_and_lazy_continuations(self):
        for block in ["-", "1.", "1.\t", "-     code", "1. example\nmore text", "- one\n-"]:
            with self.subTest(block=block):
                self.cli("--text=" + block + "\n   ~~~example")
                self.cli("--text=" + block + "\n   ~~~\n\n~~~outside", status=1)
        for prefix in ["body\n2. not a list", "title\n-", "-\n", "> quote\n<span>"]:
            with self.subTest(prefix=prefix):
                self.cli("--text=" + prefix + "\n   ~~~", status=1)

    def test_standalone_tags_after_a_block(self):
        for start in ["", "# Heading\n", "    example\n", "---\n", "end.\n\n"]:
            for tag in ["<span>", '<img src="x>y">', "<svg title='icon'>"]:
                with self.subTest(start=start, tag=tag):
                    block = start + tag + "\n~~~"
                    self.cli("--text=" + block)
                    self.cli("--text=" + block + "\n\n~~~outside", status=1)

    def test_only_markdown_line_endings_can_start_a_fence(self):
        for sep in ["\n", "\r", "\r\n"]:
            self.cli("--text", "```\ntext" + sep + "```")
        for sep in ["\u2028", "\u2029", "\x85", "\v", "\f"]:
            with self.subTest(sep=sep):
                self.cli("--text", "text" + sep + "```")
                self.cli("--text", "```\ntext" + sep + "```", status=1)

    def test_json_positions_across_line_endings(self):
        for sep in ["\n", "\r", "\r\n"]:
            draft = sep.join(["{", '"x":1,', "?", "}"])
            self.assertIn(
                "3:1 [invalid-json]", self.cli("--format", "json", "--text", draft, status=1)
            )

    def test_json_escapes_and_duplicate_names(self):
        self.cli("--format", "json", "--text", r'{"face":"\ud83d\ude00"}')
        self.cli("--format", "json", "--text", r'{"literal":"\\ud800"}')
        for draft in [r'{"a":"\ud800"}', r'{"\udc00":2}', r'{"name":1,"\u006eame":2}']:
            with self.subTest(draft=draft):
                self.assertIn(
                    "[invalid-json]", self.cli("--format", "json", "--text", draft, status=1)
                )

    def test_diagnostics_do_not_depend_on_terminal_encoding(self):
        for codec in ["cp1252", "ascii:backslashreplace", "utf-16"]:
            with self.subTest(codec=codec):
                env = {"PYTHONIOENCODING": codec}
                draft = '{"π":1,"π":2}'
                args = ["--format", "json", "--text", draft]
                output = self.cli(*args, "--json", environment=env, status=1)
                self.assertIn("π", json.loads(output)[0]["message"])
                self.assertIn("π", self.cli(*args, environment=env, status=1))

    @unittest.skipUnless(os.name == "posix", "POSIX byte arguments")
    def test_arguments_and_stdin_agree_in_ascii_locale(self):
        env = {"LC_ALL": "C", "PYTHONCOERCECLOCALE": "0", "PYTHONUTF8": "0"}
        literal = "café".encode()
        self.cli("--require", literal, "-", stdin=literal, environment=env)
        data = r'{"é":1,"\u00e9":2}'.encode()
        args = ["--format", "json", "--json"]
        via_text = self.cli(*args, "--text", data, environment=env, status=1)
        via_stdin = self.cli(*args, "-", stdin=data, environment=env, status=1)
        self.assertEqual(via_text, via_stdin)
        self.cli("--text", b"\xff", environment=env, status=2)

    def test_input_errors_are_distinct_from_bad_drafts(self):
        for args in [
            [],
            ["--text", "abc", "-"],
            ["missing.md"],
            ["."],
            ["-", "-"],
            ["--require", "", "-"],
            ["--format", "yaml", "-"],
            ["--selftest", "-"],
            ["--text", "", "--text", "ok"],
            ["--format", "json", "--format", "text", "-"],
        ]:
            with self.subTest(args=args):
                self.cli(*args, status=2)
        self.cli("-", stdin=b"\xff", status=2)


if __name__ == "__main__":
    unittest.main()
