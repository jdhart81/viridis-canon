#!/usr/bin/env python3
"""The `.eval_results/eco-lean-bench.yaml` a submitter adds to their own Hugging Face model repo (stdlib only).

    python3 -I eval_results.py --entry entries/242.json --credits credits/242.json --out eco-lean-bench.yaml

--- INVARIANTS ---
V1  One item per config the run scored: dataset id viridis-research/eco-lean-bench, task_id `frozen` and/or
    `extracted` (the eval.yaml task ids), revision = the dataset commit the workflow scored.
V2  value = credited / targets * 100, rounded half-up to 1 decimal, computed from the run's credit record
    (built from the workflow's own result.json files). When both the credit record and the entry are given
    they must agree on every count, or no file is produced (ValueError).
V3  source.url = the submission issue, source.name "Eco-Lean Bench verified run", notes
    "pass@k=<k>, Lean kernel + axiom audit, scored on v<version>".
V4  Nothing here writes anywhere but --out; the workflow only shows the text in its comment.
"""
from __future__ import annotations

import argparse
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import DATASET, read_json  # noqa: E402

TASK_IDS = ("frozen", "extracted")            # eval.yaml task ids == scorer config names
SOURCE_NAME = "Eco-Lean Bench verified run"
FILE = ".eval_results/eco-lean-bench.yaml"


def percent(credited: int, total: int) -> str:
    """V2: credited / total * 100, half-up to one decimal, as text (70.9, 100.0, 0.0)."""
    if total <= 0 or not 0 <= credited <= total:
        raise ValueError(f"bad counts {credited}/{total}")
    return str((Decimal(credited) * 100 / Decimal(total)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))


def counts(entry: dict, credits: dict | None = None) -> dict[str, tuple[int, int]]:
    """{task id: (credited, targets)}; from the credit record when there is one, checked against the entry."""
    out = {}
    for cfg in TASK_IDS:
        e = entry["configs"].get(cfg)
        if not e:
            continue
        if credits is None:
            out[cfg] = (int(e["solved"]), int(e["total"]))
            continue
        if credits.get("issue") != entry["issue"] or credits.get("dataset_commit") != entry["dataset_commit"]:
            raise ValueError("credit record belongs to another run")
        c = credits["configs"].get(cfg)
        if not c or len(c["credited"]) != c["solved"] or (c["solved"], c["total"]) != (e["solved"], e["total"]):
            raise ValueError(f"{cfg}: credit record and entry disagree")                          # V2
        out[cfg] = (c["solved"], c["total"])
    return out


def yaml_text(entry: dict, credits: dict | None = None) -> str:
    k = entry.get("k")
    notes = f"pass@k={k if k not in (None, '') else 'unknown'}, Lean kernel + axiom audit, scored on v{entry['bench_version']}"
    lines = []
    for task, (solved, total) in counts(entry, credits).items():
        lines += [
            "- dataset:",
            f"    id: {DATASET}",
            f"    task_id: {task}",
            f"    revision: {entry['dataset_commit']}",
            f"  value: {percent(solved, total)}",
            "  source:",
            f"    url: {entry['issue_url']}",
            f"    name: {SOURCE_NAME}",
            f'  notes: "{notes}"',
        ]
    return "\n".join(lines) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--entry", type=Path, required=True)
    ap.add_argument("--credits", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    text = yaml_text(read_json(a.entry), read_json(a.credits) if a.credits else None)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(text, encoding="utf-8")
    print(text, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
