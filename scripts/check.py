#!/usr/bin/env python3
"""Check explicit format and literal requirements, without grading the writing."""

import argparse
import json
import os
import re
import sys
import unicodedata
from pathlib import Path

FENCE = re.compile(r" {0,3}(`{3,}|~{3,})(.*)")
DIVIDER = re.compile(r" {0,3}([-*])(?:[ \t]*\1){2,}[ \t]*$")
LIST = re.compile(r" {0,3}(?:[-+*]|[0-9]{1,9}[.)])[ \t]{1,4}(?=\S)")
# CommonMark section 4.6. Only block tags can interrupt a paragraph in this
# group. A generic standalone tag can instead start after a blank line.
BLANK = re.compile(r"^[ \t]*$")
TAG_LINE = re.compile(r"</?[A-Za-z][\w-]*(?:[ \t][^<>]*)?/?>[ \t]*$")
BLOCK_TAG = re.compile(
    r"</?(?:address|article|aside|base|basefont|blockquote|body|caption|center|col|colgroup|dd|"
    r"details|dialog|dir|div|dl|dt|fieldset|figcaption|figure|footer|form|frame|frameset|h[1-6]|"
    r"head|header|hr|html|iframe|legend|li|link|main|menu|menuitem|nav|noframes|ol|optgroup|"
    r"option|p|param|search|section|summary|table|tbody|td|tfoot|th|thead|title|tr|track|ul)"
    r"(?:[ \t]|/?>|$)",
    re.IGNORECASE,
)
HTML = (
    (
        re.compile(r"<(?:pre|script|style|textarea)(?:[ \t>]|$)", re.IGNORECASE),
        re.compile(r"</(?:pre|script|style|textarea)>", re.IGNORECASE),
    ),
    (re.compile(r"<!--"), re.compile("-->")),
    (re.compile(r"<\?"), re.compile(r"\?>")),
    (re.compile(r"<![A-Za-z]"), re.compile(">")),
    (re.compile(r"<!\[CDATA\["), re.compile(r"\]\]>")),
    (BLOCK_TAG, BLANK),
)


def unclosed_fence(text):
    """Check top-level fences. List examples and raw blocks can contain markers."""
    opening = raw_end = None
    list_indent = 0
    lines = text.split("\n")
    for number, line in enumerate(lines, 1):
        if raw_end:
            if raw_end.search(line):
                raw_end = None
            continue
        if opening:
            marker = FENCE.fullmatch(line)
            if marker and marker[1].startswith(opening) and not marker[2].strip(" \t"):
                opening = None
            continue

        # An indented list continuation can look exactly like a top-level closer.
        if list_indent:
            if not line.strip(" \t") or line.expandtabs(4).startswith(" " * list_indent):
                continue
            list_indent = 0
        item = LIST.match(line)
        if item and not DIVIDER.fullmatch(line):
            list_indent = len(item[0].expandtabs(4))
            continue

        if re.match(r" {0,3}<", line):
            tag = line.lstrip(" ")
            for start_tag, end_tag in HTML:
                if start_tag.match(tag):
                    raw_end = None if end_tag.search(tag) else end_tag
                    break
            else:
                if TAG_LINE.match(tag) and (number == 1 or BLANK.match(lines[number - 2])):
                    raw_end = BLANK
            continue

        marker = FENCE.fullmatch(line)
        if marker and (marker[1][0] == "~" or "`" not in marker[2]):
            opening = marker[1]
            start = (number, marker.start(1) + 1)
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


def validate_json(text):
    # Validate decimal syntax without rounding values or overflowing a binary float.
    value = json.loads(
        text,
        parse_int=str,
        parse_float=str,
        parse_constant=invalid_constant,
        object_pairs_hook=unique_keys,
    )
    # The standard decoder accepts isolated UTF-16 surrogates in escaped strings.
    if "\\u" in text:
        try:
            json.dumps(value, ensure_ascii=False).encode("utf-8")
        except UnicodeEncodeError:
            raise ValueError("Unpaired surrogate in a JSON string.") from None


def check(text, fmt, required):
    """Normalize source lines for positions only. Match literals on the original."""
    if not any(not c.isspace() and unicodedata.category(c) not in ("Cf", "Cc") for c in text):
        yield "empty", "The reply is empty.", 1, 1
        return

    source = text.replace("\r\n", "\n").replace("\r", "\n")
    if fmt == "markdown":
        position = unclosed_fence(source[1:] if source.startswith("\ufeff") else source)
        if position:
            yield "unclosed-fence", "Check for a missing closing code fence.", *position
    elif fmt == "json":
        try:
            validate_json(source)
        except json.JSONDecodeError as error:
            yield "invalid-json", error.msg, error.lineno, error.colno
        except (ValueError, RecursionError) as error:
            yield "invalid-json", str(error), None, None

    for literal in dict.fromkeys(required):
        if literal not in text:
            yield "missing-literal", f"Missing exact text {literal!r}.", None, None


def utf8_argument(value):
    """On POSIX recover the original argument bytes even in a non-UTF-8 locale."""
    try:
        if os.name == "posix":
            return os.fsencode(value).decode("utf-8")
        value.encode("utf-8")
        return value
    except UnicodeError:
        raise argparse.ArgumentTypeError("expected UTF-8 text") from None


def selftest(parser):
    import unittest

    tests = Path(__file__).resolve().parents[1] / "tests"
    if not (tests / "test_check.py").is_file():
        parser.error("--selftest requires the repository tests")
    suite = unittest.defaultTestLoader.discover(str(tests))
    if not suite.countTestCases():
        parser.error("no tests found")
    return 0 if unittest.TextTestRunner().run(suite).wasSuccessful() else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("paths", nargs="*", metavar="FILE", help="UTF-8 draft or - for stdin")
    parser.add_argument(
        "--text", type=utf8_argument, action="append", help="Check one string instead of files"
    )
    parser.add_argument(
        "--format",
        choices=("markdown", "text", "json"),
        action="append",
        help="Expected reply format (default: markdown)",
    )
    parser.add_argument(
        "--require",
        action="append",
        type=utf8_argument,
        default=[],
        metavar="LITERAL",
        help="Require exact text in the raw reply. Repeat as needed. Use --require=--flag for flags.",
    )
    parser.add_argument("--json", action="store_true", help="Print findings as a JSON array")
    parser.add_argument("--selftest", action="store_true", help="Run the repository tests")
    args = parser.parse_args()

    if args.selftest:
        if len(sys.argv) != 2:
            parser.error("use --selftest on its own")
        return selftest(parser)

    if not (args.text or args.paths):
        parser.error("supply a file, - for stdin, or --text")
    if args.text and (args.paths or len(args.text) > 1):
        parser.error("use --text once, without files or stdin")
    if args.format and len(args.format) > 1:
        parser.error("use --format once")
    if args.paths.count("-") > 1:
        parser.error("stdin can only be read once")
    if "" in args.require:
        parser.error("--require needs a nonempty literal")

    fmt = args.format[0] if args.format else "markdown"
    findings = []
    for name in args.paths or ["-"]:
        try:
            if args.text:
                text = args.text[0]
            else:
                raw = sys.stdin.buffer.read() if name == "-" else Path(name).read_bytes()
                text = raw.decode("utf-8")
        except (OSError, UnicodeError) as error:
            print(f"{name}: {error}", file=sys.stderr)
            return 2
        for code, message, line, column in check(text, fmt, args.require):
            findings.append(
                {"path": name, "id": code, "line": line, "col": column, "message": message}
            )

    if args.json:
        print(json.dumps(findings, indent=2))
    else:
        for item in findings:
            pos = ":{line}:{col}".format(**item) if item["line"] else ""
            print(f"{item['path']}{pos} [{item['id']}] {item['message']}")
    return 1 if findings else 0


if __name__ == "__main__":
    # Produce consistent redirected output regardless of the caller's locale.
    sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    sys.stderr.reconfigure(encoding="utf-8", errors="backslashreplace")
    sys.exit(main())
