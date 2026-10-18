#!/usr/bin/env python3
"""Convert a document to Markdown with MarkItDown and print the output path.

Usage:
    python to_markdown.py path/to/file.pdf [--out path/to/output.md]

Prints the absolute path of the generated .md on stdout and stats on stderr.
Exit codes: 0 ok, 1 conversion failed, 2 input not found, 3 markitdown missing.
"""
import argparse
import sys
import tempfile
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="path to the file to convert")
    parser.add_argument("--out", help="output .md path (default: temp dir)")
    args = parser.parse_args()

    src = Path(args.input).expanduser().resolve()
    if not src.is_file():
        print(f"error: not a file: {src}", file=sys.stderr)
        return 2

    try:
        from markitdown import MarkItDown
    except ImportError:
        print("error: markitdown is not installed. Install it with:", file=sys.stderr)
        print('  pip install "markitdown[all]"  # or markitdown[pdf,docx,pptx,xlsx]', file=sys.stderr)
        return 3

    if args.out:
        dest = Path(args.out).expanduser().resolve()
    else:
        dest = Path(tempfile.gettempdir()) / "markitdown" / (src.stem + ".md")
    dest.parent.mkdir(parents=True, exist_ok=True)

    try:
        result = MarkItDown().convert(str(src))
    except Exception as exc:  # missing optional dependency, unsupported format, corrupt file
        print(f"error: conversion failed: {exc}", file=sys.stderr)
        print('If a format dependency is missing: pip install "markitdown[all]"', file=sys.stderr)
        print("If the file is a scanned PDF, the built-in converter cannot OCR it.", file=sys.stderr)
        return 1

    text = getattr(result, "markdown", None) or result.text_content
    dest.write_text(text, encoding="utf-8")

    print(dest)
    if not text.strip():
        print("warning: empty output - the file may contain no extractable text (e.g. a scanned PDF)", file=sys.stderr)
    print(f"lines={len(text.splitlines())} words={len(text.split())} chars={len(text)}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
