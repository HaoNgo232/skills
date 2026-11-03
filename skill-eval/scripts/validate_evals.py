#!/usr/bin/env python3
"""Validate a skill's evals/evals.json before running anything.

Usage:
  python validate_evals.py <evals.json | skill-dir> [--json] [--list]

Exit 0: no schema errors (warnings allowed).
Exit 1: schema errors.
"""

import argparse
import json
import sys
from pathlib import Path

for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8")


def fail(msg):
    print(f"ERROR: {msg}", file=sys.stderr)
    return 1


def resolve(path: Path) -> Path:
    if path.is_dir():
        return path / "evals" / "evals.json"
    return path


def validate(data):
    errors, warnings = [], []
    if not isinstance(data, dict):
        return ["root phải là object"], []
    evals = data.get("evals")
    if not isinstance(evals, list) or not evals:
        return ["thiếu mảng 'evals' hoặc mảng rỗng"], warnings
    if not data.get("skill_name"):
        warnings.append("thiếu 'skill_name' (không bắt buộc, nhưng nên có)")

    seen = set()
    for i, ev in enumerate(evals):
        where = f"evals[{i}]"
        if not isinstance(ev, dict):
            errors.append(f"{where} phải là object")
            continue
        eid = ev.get("id")
        if eid is None:
            errors.append(f"{where} thiếu 'id'")
        else:
            key = str(eid)
            if key in seen:
                errors.append(f"{where} id trùng: {eid}")
            seen.add(key)
            where = f"eval {eid}"
        prompt = ev.get("prompt")
        if not isinstance(prompt, str) or not prompt.strip():
            errors.append(f"{where}: 'prompt' phải là chuỗi không rỗng")
        exps = ev.get("expectations")
        if not isinstance(exps, list):
            warnings.append(f"{where}: thiếu 'expectations' — chỉ chấm định tính")
        elif not exps:
            warnings.append(f"{where}: 'expectations' rỗng — chỉ chấm định tính")
        else:
            for j, exp in enumerate(exps):
                if not isinstance(exp, str) or not exp.strip():
                    errors.append(f"{where}: expectations[{j}] phải là chuỗi không rỗng")
        files = ev.get("files")
        if files is not None and not isinstance(files, list):
            errors.append(f"{where}: 'files' phải là mảng nếu có")
    return errors, warnings


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("path", type=Path)
    ap.add_argument("--json", action="store_true", help="in kết quả dạng JSON")
    ap.add_argument("--list", action="store_true", help="liệt kê eval và expectation")
    args = ap.parse_args()

    path = resolve(args.path)
    if not path.is_file():
        return fail(f"không thấy {path}")

    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return fail(f"{path} không phải JSON hợp lệ: {exc}")

    errors, warnings = validate(data)
    evals = data.get("evals", []) if isinstance(data, dict) else []

    if args.json:
        print(json.dumps({"path": str(path), "errors": errors, "warnings": warnings,
                          "eval_count": len(evals)}, ensure_ascii=False, indent=2))
    else:
        print(f"{path}")
        print(f"  skill_name: {data.get('skill_name', '(thiếu)')}")
        print(f"  evals: {len(evals)}")
        for ev in evals:
            if not isinstance(ev, dict):
                continue
            exps = ev.get("expectations") or []
            print(f"  - id={ev.get('id')}  expectations={len(exps)}  files={len(ev.get('files') or [])}")
            if args.list:
                for j, exp in enumerate(exps):
                    print(f"      {j + 1}. {exp}")
        for w in warnings:
            print(f"WARN: {w}")
        for e in errors:
            print(f"ERROR: {e}", file=sys.stderr)

    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
