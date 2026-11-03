#!/usr/bin/env python3
"""Validate grading.json files and compute pass rates.

Usage:
  python validate_grading.py <grading.json | run-dir | workspace-dir> [...] \
      [--strict] [--markdown]

Accepted shape:
  {"expectations": [{"text": "...", "passed": true, "evidence": "..."}]}

Exit 0: no schema errors (with --strict also requires non-empty evidence).
Exit 1: schema errors, or strict evidence violations.
"""

import argparse
import json
import sys
from pathlib import Path

for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8")


def find_grading_files(paths):
    files = []
    for p in paths:
        if p.is_file():
            files.append(p)
        elif p.is_dir():
            files.extend(sorted(p.rglob("grading.json")))
        else:
            print(f"ERROR: không thấy {p}", file=sys.stderr)
    return files


def validate(data):
    errors = []
    if not isinstance(data, dict):
        return ["root phải là object"]
    exps = data.get("expectations")
    if not isinstance(exps, list) or not exps:
        return ["thiếu mảng 'expectations' hoặc mảng rỗng"]
    for i, item in enumerate(exps):
        where = f"expectations[{i}]"
        if not isinstance(item, dict):
            errors.append(f"{where} phải là object")
            continue
        for key in ("text", "passed", "evidence"):
            if key not in item:
                errors.append(f"{where} thiếu '{key}'")
        if "text" in item and (not isinstance(item["text"], str) or not item["text"].strip()):
            errors.append(f"{where}.text phải là chuỗi không rỗng")
        if "passed" in item and not isinstance(item["passed"], bool):
            errors.append(f"{where}.passed phải là true/false")
        if "evidence" in item and not isinstance(item["evidence"], str):
            errors.append(f"{where}.evidence phải là chuỗi")
    return errors


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("paths", nargs="+", type=Path)
    ap.add_argument("--strict", action="store_true",
                    help="evidence rỗng bị coi là lỗi")
    ap.add_argument("--markdown", action="store_true")
    args = ap.parse_args()

    files = find_grading_files(args.paths)
    if not files:
        print("ERROR: không tìm thấy grading.json nào", file=sys.stderr)
        return 1

    total_errors = 0
    rows = []
    for f in files:
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            print(f"ERROR: {f}: JSON lỗi: {exc}", file=sys.stderr)
            total_errors += 1
            continue
        errors = validate(data)
        exps = data.get("expectations") if isinstance(data, dict) else None
        if isinstance(exps, list):
            passed = sum(1 for e in exps if isinstance(e, dict) and e.get("passed") is True)
            empty = sum(1 for e in exps if isinstance(e, dict)
                        and isinstance(e.get("evidence"), str) and not e["evidence"].strip())
            if args.strict and empty:
                errors.append(f"{empty} expectation có evidence rỗng (--strict)")
            rows.append((f, passed, len(exps), empty))
        for e in errors:
            print(f"ERROR: {f}: {e}", file=sys.stderr)
        total_errors += len(errors)

    if args.markdown:
        print("| grading.json | passed | total | pass rate | empty evidence |")
        print("|---|---:|---:|---:|---:|")
        for f, passed, total, empty in rows:
            rate = f"{passed / total:.0%}" if total else "—"
            print(f"| {f} | {passed} | {total} | {rate} | {empty} |")
    else:
        for f, passed, total, empty in rows:
            rate = f"{passed / total:.0%}" if total else "—"
            print(f"{f}: {passed}/{total} ({rate}), evidence rỗng: {empty}")

    return 1 if total_errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
