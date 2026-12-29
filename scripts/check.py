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
DIVIDER = re.compile(r" {0,3}([-*_])(?:[ \t]*\1){2,}[ \t]*")
SETEXT = re.compile(r" {0,3}(?:-+|=+)[ \t]*")
HEADING = re.compile(r" {0,3}#{1,6}(?:[ \t]|$)")
QUOTE = re.compile(r" {0,3}>[ \t]*")
LIST = re.compile(r" {0,3}([-+*]|[0-9]{1,9}[.)])(?=[ \t]|$)[ \t]*")
BLANK = re.compile(r"^[ \t]*$")
TAG_LINE = re.compile(r"""</?[A-Za-z][\w-]*(?:[ \t](?:[^<>"']|"[^"]*"|'[^']*')*)?/?>[ \t]*""")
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


def html_end(line, paragraph):
    """Return the end pattern of a CommonMark HTML block starting here."""
    if not re.match(r" {0,3}<", line):
        return None
    tag = line.lstrip(" ")
    for start, end in HTML:
        if start.match(tag):
            return end
    # A standalone tag can start a raw block but cannot interrupt a paragraph.
    return BLANK if not paragraph and TAG_LINE.fullmatch(tag) else None


def list_item(line, paragraph):
    """Return the continuation indent and whether this item has content."""
    match = LIST.match(line)
    if not match:
        return None
    has_content = match.end() < len(line)
    # A list interrupting a paragraph must start with content and, if ordered, at 1.
    ordered = len(match[1]) > 1
    if paragraph and (not has_content or (ordered and int(match[1][:-1]) != 1)):
        return None
    width = match.end(1)
    space = len(match[0].expandtabs(4)) - width
    padding = space if has_content and space <= 4 else 1
    return width + padding, has_content


def unclosed_fence(text):
    """Check top-level fences. List examples and raw blocks can contain markers."""
    opening = raw_end = None
    # A paragraph can continue a list or quotation without repeated markers.
    # Only an outer paragraph restricts the first number of a new list.
    indent = 0
    paragraph = None
    empty_item = False
    for number, line in enumerate(text.split("\n"), 1):
        if raw_end:
            if raw_end.search(line):
                raw_end = None
            continue
        if opening:
            marker = FENCE.fullmatch(line)
            if marker and marker[1].startswith(opening) and not marker[2].strip(" \t"):
                opening = None
            continue
        if BLANK.fullmatch(line):
            paragraph = None
            if empty_item:
                indent = 0
            continue
        leading = line[: max(indent, 4)].expandtabs(4)
        if indent and leading.startswith(" " * indent):
            empty_item = False
            continue
        if not paragraph and leading.startswith("    "):
            continue

        quote = QUOTE.match(line)
        if quote:
            indent = 0
            paragraph = "nested" if quote.end() < len(line) else None
            continue
        if (
            DIVIDER.fullmatch(line)
            or HEADING.match(line)
            or (paragraph == "outer" and SETEXT.fullmatch(line))
        ):
            indent, paragraph = 0, None
            continue
        item = list_item(line, paragraph == "outer")
        if item:
            indent, content = item
            empty_item = not content
            paragraph = "nested" if content else None
            continue
        end = html_end(line, paragraph)
        if end:
            raw_end = None if end.search(line) else end
            indent, paragraph = 0, None
            continue

        marker = FENCE.fullmatch(line)
        if marker and (marker[1][0] == "~" or "`" not in marker[2]):
            opening = marker[1]
            start = (number, marker.start(1) + 1)
            indent, paragraph = 0, None
        else:
            if not paragraph:
                indent = 0
            paragraph = paragraph or "outer"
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
