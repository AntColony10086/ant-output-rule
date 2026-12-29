#!/usr/bin/env python3
"""Check the format and required literals of a reply, in any language."""

import argparse
import json
import re
import sys
from pathlib import Path


def unclosed_fence(text):
    """Look for an unfinished top-level Markdown fence, ignoring its contents."""
    opening = None
    for number, line in enumerate(text.splitlines(), 1):
        match = re.fullmatch(r" {0,3}(`{3,}|~{3,})(.*)", line)
        if not match:
            continue
        marker, rest = match.groups()
        if opening is not None:
            if marker.startswith(opening) and not rest.strip(" \t"):
                opening = None
        elif marker.startswith("~") or "`" not in rest:
            opening = marker
            start = (number, match.start(1) + 1)
    return start if opening else None


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate object key {key!r}")
        result[key] = value
    return result


def invalid_constant(token):
    raise ValueError(f"{token} is not a JSON number")


def check(text, fmt, required):
    """Yield a finding id, explanation, and optional source position."""
    if not text.strip():
        yield "empty", "The reply is empty.", 1, 1
        return

    if fmt == "markdown":
        position = unclosed_fence(text)
        if position:
            yield "unclosed-fence", "Check for a missing closing code fence.", *position
    elif fmt == "json":
        try:
            json.loads(
                text, parse_int=str, parse_constant=invalid_constant, object_pairs_hook=unique_keys
            )
        except json.JSONDecodeError as error:
            yield "invalid-json", error.msg, error.lineno, error.colno
        except (ValueError, RecursionError) as error:
            yield "invalid-json", str(error), None, None

    for literal in dict.fromkeys(required):
        if literal not in text:
            yield "missing-literal", f"Missing exact text {literal!r}.", None, None


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("paths", nargs="*", metavar="FILE", help="UTF-8 draft or - for stdin")
    parser.add_argument("--text", help="Check this string instead of files")
    parser.add_argument(
        "--format",
        choices=("markdown", "text", "json"),
        default="markdown",
        help="Expected reply format (default: markdown)",
    )
    parser.add_argument(
        "--require",
        action="append",
        default=[],
        metavar="LITERAL",
        help="Require exact text in the raw reply. Repeat for more literals.",
    )
    parser.add_argument("--json", action="store_true", help="Print findings as a JSON array")
    parser.add_argument("--selftest", action="store_true", help="Run the repository tests")
    args = parser.parse_args()

    if args.selftest:
        if len(sys.argv) != 2:
            parser.error("use --selftest on its own")
        import unittest

        tests = Path(__file__).resolve().parents[1] / "tests"
        if not (tests / "test_check.py").is_file():
            parser.error("--selftest requires the repository tests")
        suite = unittest.defaultTestLoader.discover(str(tests))
        return 0 if unittest.TextTestRunner().run(suite).wasSuccessful() else 1

    if args.text is None and not args.paths:
        parser.error("supply a file, - for stdin, or --text")
    if args.text is not None and args.paths:
        parser.error("cannot combine --text with files or stdin")
    if args.paths.count("-") > 1:
        parser.error("stdin can only be read once")
    if "" in args.require:
        parser.error("--require needs a nonempty literal")

    findings = []
    for name in args.paths or ["-"]:
        text = args.text
        if text is None:
            try:
                data = sys.stdin.buffer.read() if name == "-" else Path(name).read_bytes()
                text = data.decode("utf-8")
            except (OSError, UnicodeError) as error:
                print(f"{name}: {error}", file=sys.stderr)
                return 2
        for code, message, line, column in check(text, args.format, args.require):
            findings.append(
                {"path": name, "id": code, "line": line, "col": column, "message": message}
            )

    if args.json:
        print(json.dumps(findings, ensure_ascii=False, indent=2))
    else:
        for item in findings:
            pos = ":{line}:{col}".format(**item) if item["line"] else ""
            print(f"{item['path']}{pos} [{item['id']}] {item['message']}")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
