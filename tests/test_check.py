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

    def cli(self, *args, stdin=b"", status=0):
        result = subprocess.run(
            [sys.executable, "-I", str(CHECK), *args],
            check=False,
            cwd=self.root,
            env={**os.environ, "HOME": str(self.root)},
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
        ]:
            with self.subTest(args=args):
                self.cli(*args, status=2)
        self.cli("-", stdin=b"\xff", status=2)


if __name__ == "__main__":
    unittest.main()
