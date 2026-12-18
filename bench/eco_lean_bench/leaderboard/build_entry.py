#!/usr/bin/env python3
"""Merge the per-pin kernel results of one workflow run into a leaderboard entry.

    python3 -I build_entry.py --intake intake/intake.json --results results/ \
        --run-id "$GITHUB_RUN_ID" --run-url URL --date YYYY-MM-DD --out entry.json

--- INVARIANTS ---
L1  Only kernel results produced by this workflow run are used: every per-pin
    result must carry this run's id, and every config result inside it must
    be `authoritative: true` in kernel mode. Anything else is refused. A
    result.json inside the submission never reaches this step.
L2  The entry records the dataset commit, bench_version, tasks_sha256 per
    config, the archive SHA-256 per config, the scorer.py SHA-256, the workflow
    run URL, the issue number and the date; check_entry() refuses an entry
    missing any of them.
E1  Totals come from the dataset's task list, so a pin that was not scored
    counts as zero, never as missing. "Solved after cutoff" counts solved
    targets of tasks whose public_since month is later than the training
    cutoff; it is null when the cutoff is "unknown".
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import read_json, write_json  # noqa: E402

ENTRY_SCHEMA = "eco-lean-bench-leaderboard-entry/1"
REQUIRED = ("issue", "issue_url", "date", "dataset_commit", "bench_version", "tasks_sha256", "archive_sha256",
            "scorer_sha256", "workflow_run_id", "workflow_run_url", "configs", "system")
HEX64 = re.compile(r"^[0-9a-f]{64}$")


class EntryError(Exception):
    pass


def check_entry(e: dict) -> None:
    """L2: raise EntryError unless every provenance field is present and well formed."""
    missing = [k for k in REQUIRED if e.get(k) in (None, "", {})]
    if missing:
        raise EntryError("entry is missing " + ", ".join(missing))
    if not re.fullmatch(r"[0-9a-f]{40}", e["dataset_commit"]):
        raise EntryError("dataset_commit is not a commit SHA")
    if not HEX64.match(e["scorer_sha256"]):
        raise EntryError("scorer_sha256 is not a SHA-256")
    if not isinstance(e["issue"], int) or e["issue"] < 0:
        raise EntryError("issue must be a number")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", e["date"]):
        raise EntryError("date must be YYYY-MM-DD")
    if "frozen" not in e["configs"]:
        raise EntryError("entry has no default-config result")
    for cfg in e["configs"]:
        if not HEX64.match(str(e["tasks_sha256"].get(cfg, ""))):
            raise EntryError(f"tasks_sha256 missing for {cfg}")
        if not HEX64.match(str(e["archive_sha256"].get(cfg, ""))):
            raise EntryError(f"archive_sha256 missing for {cfg}")
    if not str(e["workflow_run_url"]).startswith("https://"):
        raise EntryError("workflow_run_url must be a link to the run")


def after_cutoff(public_since: str, cutoff: str) -> bool:
    return bool(re.match(r"^\d{4}-\d{2}", public_since or "")) and public_since[:7] > cutoff


def build(intake: dict, results: list[dict], run_id: str, run_url: str, date: str) -> dict:
    if intake.get("status") != "ok":
        raise EntryError("intake did not pass")
    plan, sub = intake["plan"], intake["submission"]
    if not run_id:
        raise EntryError("no workflow run id")
    by_pin = {}
    for r in results:
        if str(r.get("workflow_run_id", "")) != str(run_id):                       # L1
            raise EntryError("a result does not come from this workflow run")
        if r.get("dataset_commit") != plan["dataset_commit"] or r.get("scorer_sha256") != plan["scorer_sha256"]:
            raise EntryError("a result was scored against a different dataset or scorer")
        if r.get("errors"):
            raise EntryError("scoring reported: " + "; ".join(map(str, r["errors"]))[:500])
        for cfg, c in r.get("configs", {}).items():
            if c.get("authoritative") is not True or not str(c.get("mode", "")).startswith("kernel") \
                    or "dry run" in str(c.get("mode")):                               # L1
                raise EntryError(f"{cfg} result is not an authoritative kernel result")
            if c.get("tasks_sha256") != plan["tasks_sha256"][cfg]:
                raise EntryError(f"{cfg} result was scored against a different task file")
        key = (r["pin"]["toolchain"], r["pin"]["mathlib_rev"])
        if key in by_pin:
            raise EntryError("two results for the same pin")
        by_pin[key] = r
    for p in plan["pins"]:
        if (p["toolchain"], p["mathlib_rev"]) not in by_pin:
            raise EntryError(f"no result for pin {p['label']}")

    cutoff = sub.get("training_cutoff") or "unknown"
    configs, after = {}, {"solved": 0, "total": 0}
    for cfg, tasks in plan["tasks"].items():
        if not plan["files"].get(cfg):
            continue
        solved_by_task = {}
        for r in by_pin.values():
            for row in r["configs"].get(cfg, {}).get("tasks", []):
                if row["task_id"] in tasks:
                    solved_by_task[row["task_id"]] = min(int(row["solved"]), tasks[row["task_id"]]["target_count"])
        by_depth: dict[str, dict[str, int]] = {}
        for tid, m in tasks.items():
            d = by_depth.setdefault(m["depth"], {"solved": 0, "total": 0})
            d["solved"] += solved_by_task.get(tid, 0)
            d["total"] += m["target_count"]
            if cutoff != "unknown" and after_cutoff(m["public_since"], cutoff):          # E1
                after["solved"] += solved_by_task.get(tid, 0)
                after["total"] += m["target_count"]
        configs[cfg] = {"solved": sum(solved_by_task.values()), "total": sum(m["target_count"] for m in tasks.values()),
                        "by_depth": dict(sorted(by_depth.items())), "tasks_solved": dict(sorted(solved_by_task.items()))}
    arch = intake.get("archive", {}).get("archives", {})
    entry = {
        "schema": ENTRY_SCHEMA, "issue": int(sub.get("issue") or 0), "issue_url": sub.get("issue_url") or "",
        "system": sub["system"], "model_link": sub.get("model_link", ""), "affiliation": sub.get("affiliation", ""),
        "team": sub.get("team", ""), "submitter": sub.get("submitter", ""),
        "submitter_type": sub.get("submitter_type", ""), "training_cutoff": cutoff, "k": sub.get("k"),
        "paper_link": sub.get("paper_link", ""), "dataset_revision": sub.get("dataset_revision", ""),
        "date": date, "bench_version": plan["bench_version"], "dataset_commit": plan["dataset_commit"],
        "tasks_sha256": {c: plan["tasks_sha256"][c] for c in configs},
        "archive_sha256": {c: arch.get(c, {}).get("sha256", "") for c in configs},
        "scorer_sha256": plan["scorer_sha256"], "workflow_run_id": str(run_id), "workflow_run_url": run_url,
        "pins": sorted(f"{t} / {m}" for t, m in by_pin), "configs": configs,
        "solved_after_cutoff": after if cutoff != "unknown" else None,
    }
    if intake.get("mode") == "probe":
        entry["probe"] = True                       # never ranked on the dataset card (card.py C2)
        entry["issue_url"] = entry["issue_url"] or "https://github.com/jdhart81/viridis-canon"
    check_entry(entry)                                                                     # L2
    return entry


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--intake", type=Path, required=True)
    ap.add_argument("--results", type=Path, required=True, help="folder with pin-result*.json files")
    ap.add_argument("--run-id", required=True)
    ap.add_argument("--run-url", required=True)
    ap.add_argument("--date", required=True)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    results = [read_json(p) for p in sorted(a.results.rglob("pin-result*.json"))]
    try:
        entry = build(read_json(a.intake), results, a.run_id, a.run_url, a.date)
    except EntryError as e:
        print(f"refused: {e}", file=sys.stderr)
        return 2
    write_json(a.out, entry)
    print({c: f"{v['solved']}/{v['total']}" for c, v in entry["configs"].items()})
    return 0


if __name__ == "__main__":
    sys.exit(main())
