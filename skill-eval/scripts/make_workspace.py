#!/usr/bin/env python3
"""Create the run workspace for one eval iteration.

Usage:
  python make_workspace.py --skill <skill-dir> --evals 16,17 \
      --out <workspace> --iteration 1 [--baseline] [--type plan|artifact|execution]

Creates, for each eval:
  iteration-N/eval-<id>/eval_metadata.json
  iteration-N/eval-<id>/with_skill/outputs/
  iteration-N/eval-<id>/baseline/outputs/      (only with --baseline)

--type overrides the auto heuristic (files present -> artifact, else plan).
"""

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8")

EVAL_TYPES = ("plan", "artifact", "execution")


def slug(text, limit=48):
    text = re.sub(r"[^0-9A-Za-zÀ-ỹ]+", "-", text.strip().lower()).strip("-")
    return (text[:limit].rstrip("-") or "eval")


def resolve_evals_path(skill_dir: Path) -> Path:
    return skill_dir / "evals" / "evals.json"


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--skill", type=Path, required=True)
    ap.add_argument("--evals", default="", help="comma-separated ids; empty = all")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--iteration", type=int, default=1)
    ap.add_argument("--baseline", action="store_true")
    ap.add_argument("--type", choices=EVAL_TYPES, default=None)
    ap.add_argument("--force", action="store_true", help="ghi đè eval_metadata.json đã có")
    args = ap.parse_args()

    evals_path = resolve_evals_path(args.skill)
    if not evals_path.is_file():
        print(f"ERROR: không thấy {evals_path}", file=sys.stderr)
        return 1
    data = json.loads(evals_path.read_text(encoding="utf-8"))
    all_evals = data.get("evals") or []
    wanted = {s.strip() for s in args.evals.split(",") if s.strip()}
    selected = [e for e in all_evals if not wanted or str(e.get("id")) in wanted]
    if not selected:
        print("ERROR: không chọn được eval nào", file=sys.stderr)
        return 1
    missing = wanted - {str(e.get("id")) for e in selected}
    if missing:
        print(f"WARN: không thấy eval id: {', '.join(sorted(missing))}")

    iteration_dir = args.out / f"iteration-{args.iteration}"
    created = []
    for ev in selected:
        eid = ev.get("id")
        eval_dir = iteration_dir / f"eval-{eid}"
        (eval_dir / "with_skill" / "outputs").mkdir(parents=True, exist_ok=True)
        if args.baseline:
            (eval_dir / "baseline" / "outputs").mkdir(parents=True, exist_ok=True)

        eval_type = args.type
        if eval_type is None:
            eval_type = "artifact" if ev.get("files") else "plan"

        meta_path = eval_dir / "eval_metadata.json"
        if meta_path.exists() and not args.force:
            print(f"SKIP {meta_path} (đã có; dùng --force để ghi đè)")
            created.append(eval_dir)
            continue

        meta = {
            "eval_id": eid,
            "eval_name": f"{eid}-{slug(ev.get('prompt', ''))}",
            "eval_type": eval_type,
            "prompt": ev.get("prompt", ""),
            "assertions": ev.get("expectations") or [],
            "files": ev.get("files") or [],
            "skill_path": str(args.skill.resolve()),
            "iteration": args.iteration,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n",
                             encoding="utf-8")
        created.append(eval_dir)

    print(f"workspace: {iteration_dir}")
    print(f"evals: {len(created)}")
    for d in created:
        print(f"  {d}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
