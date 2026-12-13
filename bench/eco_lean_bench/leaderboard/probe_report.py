#!/usr/bin/env python3
"""Pull-request mode: show the rows the probe fixture would produce. Publishes nothing.

    python3 -I probe_report.py --artifacts artifacts/

L12: the probe fixture is expected to score 20/339 (default) and 3/108
(extracted), the card's published probe numbers. A different real-Lean result
is reported in the job summary as a finding; the numbers and the fixture are
never adjusted to match. Exits non-zero only if no entry could be built (the
pipeline itself is broken).
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import read_json, summary  # noqa: E402
from build_entry import EntryError, build  # noqa: E402
from render import build_board, markdown  # noqa: E402

PUBLISHED = {"frozen": (20, 339), "extracted": (3, 108)}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--artifacts", type=Path, required=True)
    a = ap.parse_args(argv)
    ip = a.artifacts / "elb-intake" / "intake.json"
    if not ip.exists():
        summary("### Probe fixture\n\nNo intake artifact: the intake job failed.")
        return 1
    intake = read_json(ip)
    results = [read_json(p) for p in sorted(a.artifacts.glob("elb-pin-*/pin-result*.json"))]
    srv, repo, rid = (os.environ.get(k, "") for k in ("GITHUB_SERVER_URL", "GITHUB_REPOSITORY", "GITHUB_RUN_ID"))
    try:
        entry = build(intake, results, rid, f"{srv}/{repo}/actions/runs/{rid}", "1970-01-01")
    except EntryError as e:
        summary(f"### Probe fixture\n\nNo entry could be built: {e}")
        for r in results:
            for err in r.get("errors", []):
                print("pin error:", err)
            for cfg, c in r.get("configs", {}).items():
                for row in c.get("tasks", []):
                    for q, why in row.get("failures", {}).items():
                        print(f"{cfg} {row['task_id']} {q}: {why}")
        return 1
    board = build_board([entry], set(), entry["bench_version"])
    lines = ["### Probe fixture through the real kernel (nothing published)", "",
             "| Config | Kernel result | Card's published probe | Match |", "|---|---|---|---|"]
    for cfg, (s, t) in PUBLISHED.items():
        c = entry["configs"].get(cfg)
        got = f"{c['solved']}/{c['total']}" if c else "not scored"
        lines.append(f"| {cfg} | {got} | {s}/{t} | {'yes' if c and (c['solved'], c['total']) == (s, t) else 'NO'} |")
    for r in results:
        for cfg, c in r.get("configs", {}).items():
            for row in c.get("tasks", []):
                for q, why in sorted(row.get("failures", {}).items()):
                    if row.get("status") == "scored":
                        lines.append(f"\n- {cfg} {row['task_id']} `{q}`: {why}")
    summary("\n".join(lines) + "\n\n#### Rendered board\n\n" + markdown(board))
    return 0


if __name__ == "__main__":
    sys.exit(main())
