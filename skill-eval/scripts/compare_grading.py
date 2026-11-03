#!/usr/bin/env python3
"""Compare with-skill grading against a baseline.

Usage:
  python compare_grading.py --with <grading.json | run-dir> \
      --baseline <grading.json | run-dir> [--fail-on-regression] [--markdown]

Delta is computed per expectation, not only as an aggregate rate. A regression is
an expectation that passed in baseline but failed with the skill.

Exit 0: compared (or no regression with --fail-on-regression).
Exit 1: load/schema error, mismatched expectations, or a regression under
        --fail-on-regression.
"""

import argparse
import json
import sys
from pathlib import Path

for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8")


def load_grading(path: Path):
    if path.is_dir():
        for candidate in (path / "with_skill" / "grading.json",
                          path / "baseline" / "grading.json",
                          path / "grading.json"):
            if candidate.is_file():
                path = candidate
                break
        else:
            matches = sorted(path.rglob("grading.json"))
            if len(matches) == 1:
                path = matches[0]
            else:
                raise ValueError(f"không xác định được grading.json trong {path}")
    data = json.loads(path.read_text(encoding="utf-8"))
    exps = data.get("expectations")
    if not isinstance(exps, list) or not exps:
        raise ValueError(f"{path}: thiếu 'expectations'")
    for i, item in enumerate(exps):
        if not isinstance(item, dict) or not isinstance(item.get("passed"), bool):
            raise ValueError(f"{path}: expectations[{i}] thiếu 'passed' boolean")
        if not isinstance(item.get("text"), str) or not item["text"].strip():
            raise ValueError(f"{path}: expectations[{i}] thiếu 'text'")
    return path, exps


def pair_expectations(base, with_skill):
    if len(base) != len(with_skill):
        raise ValueError(f"số expectation khác nhau: baseline {len(base)}, with {len(with_skill)}")
    pairs = []
    for i, (b, w) in enumerate(zip(base, with_skill)):
        if b["text"].strip() != w["text"].strip():
            raise ValueError(f"expectation #{i + 1} khác text giữa hai bên")
        pairs.append((i + 1, b, w))
    return pairs


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--with", dest="with_path", type=Path, required=True)
    ap.add_argument("--baseline", type=Path, required=True)
    ap.add_argument("--fail-on-regression", action="store_true")
    ap.add_argument("--markdown", action="store_true")
    args = ap.parse_args()

    try:
        base_path, base = load_grading(args.baseline)
        with_path, with_skill = load_grading(args.with_path)
        pairs = pair_expectations(base, with_skill)
    except (ValueError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    base_pass = sum(1 for _, b, _ in pairs if b["passed"])
    with_pass = sum(1 for _, _, w in pairs if w["passed"])
    total = len(pairs)
    regressions = [p for p in pairs if p[1]["passed"] and not p[2]["passed"]]
    improvements = [p for p in pairs if not p[1]["passed"] and p[2]["passed"]]

    if args.markdown:
        print("| # | Expectation | Baseline | With skill | Delta |")
        print("|---:|---|---|---|---|")
        for n, b, w in pairs:
            before = "pass" if b["passed"] else "fail"
            after = "pass" if w["passed"] else "fail"
            delta = "same" if b["passed"] == w["passed"] else ("+" if w["passed"] else "-")
            print(f"| {n} | {b['text']} | {before} | {after} | {delta} |")
    else:
        for n, b, w in pairs:
            if b["passed"] != w["passed"]:
                tag = "IMPROVED" if w["passed"] else "REGRESSED"
                print(f"  {tag} #{n}: {b['text']}")

    print()
    print(f"baseline: {base_pass}/{total} ({base_pass / total:.0%})  [{base_path}]")
    print(f"with skill: {with_pass}/{total} ({with_pass / total:.0%})  [{with_path}]")
    print(f"delta: {with_pass - base_pass:+d} expectation "
          f"({(with_pass - base_pass) / total:+.0%} điểm)")
    print(f"improvements: {len(improvements)}  regressions: {len(regressions)}")

    if args.fail_on_regression and regressions:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
