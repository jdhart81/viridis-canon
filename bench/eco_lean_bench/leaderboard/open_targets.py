#!/usr/bin/env python3
"""Open targets: theorems in the current release that no verified run has closed (stdlib only).

    python3 -I open_targets.py --data DIR --credits DIR [--changelog CHANGELOG.md] [--prior open_targets.json] \
        [--version 0.20.0] [--commit SHA] --out open_targets.json [--markdown block.md]

DIR holds the dataset's data/tasks.jsonl and data/extracted.jsonl; --credits holds one credits/<issue>.json per
verified run (written by publish.py, or the seeds in credits_seed/). The leaderboard workflow runs the same
functions on every verified submission and on every re-render (which the dataset release starts).

--- INVARIANTS ---
O1  A run's credited targets come only from the workflow's own per-pin kernel results (the pin-result
    result.json files): for every task the scorer marked "scored", credited = the task's targets at the
    scored dataset commit minus the targets the scorer listed under "failures". The credited count must equal
    the scorer's own "solved" for every task, and the per-config total must equal the entry's, or the run
    gets no credit record at all (CreditError).
O2  open = every (config, task, target) of the current release minus every target credited by any run on the
    board (elb-verified, not withdrawn). A target whose task was not in a run's scored release counts as
    "not yet attempted" by that run, never as failed by it: attempted_by lists only runs whose result has the
    task as "scored" (a file was submitted and checked), so a task added later, or left out of an archive,
    never lists the run.
O3  first_closed_by credits the earliest crediting run, ordered by (date, issue). The choice depends only on
    the credit records, so every recomputation names the same run for the same records.
O4  first_release is read from the dataset's CHANGELOG: the 15 bench 0.1.0 tasks; ids named after "new task"
    in a version's "`default` grows" line or in its "From ...:" lines. A task the changelog never mentions
    after 0.2.0 was in 0.2.0. Any other task keeps the version in the previous open_targets.json, else gets
    the current version.
O5  The card / board block is one sentence with both open counts, a table of at most 15 tasks (task id, open
    count, depth), most open first, then a link to the full open_targets.json. Text is escaped like the board.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import DATA_BRANCH, REPO, jsonl, read_json, write_json  # noqa: E402

SCHEMA = "eco-lean-bench-open-targets/1"
CREDIT_SCHEMA = "eco-lean-bench-credits/1"
OPEN_TARGETS_URL = f"https://raw.githubusercontent.com/{REPO}/{DATA_BRANCH}/open_targets.json"
HF_CONFIG = {"frozen": "default", "extracted": "extracted"}       # scorer config -> dataset (eval.yaml) config
TASK_FILES = {"frozen": "tasks.jsonl", "extracted": "extracted.jsonl"}
BLOCK_ROWS = 15
# Bench 0.1.0's membership is frozen (bench/eco_lean_bench/data/manifest.json; the tests check the two agree).
V0_1_0 = ("ELB-123", "ELB-124", "ELB-125", "ELB-126", "ELB-127", "ELB-128", "ELB-129", "ELB-130", "ELB-131",
          "ELB-132", "ELB-133", "ELB-135", "ELB-137", "ELB-138", "ELB-139")


class CreditError(Exception):
    pass


def version_key(v: str) -> tuple:
    return tuple(int(x) if x.isdigit() else 0 for x in re.split(r"[.\-]", v or "0"))


def targets_by_task(rows: list[dict]) -> dict[str, list[str]]:
    return {r["task_id"]: list(r["targets"]) for r in rows}


def load_release(data: Path) -> dict[str, list[dict]]:
    """{scorer config: task rows} from a dataset download's data/ folder."""
    return {cfg: jsonl(Path(data) / name) for cfg, name in TASK_FILES.items() if (Path(data) / name).exists()}


def _canon(obj) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


# ---- O1: credits from the workflow's own results ---------------------------------

def credits_from_results(entry: dict, results: list[dict], targets_at_commit: dict[str, dict[str, list[str]]]) -> dict:
    """The credit record of one verified run. ``targets_at_commit``: {config: {task_id: [targets]}} read from the
    dataset at entry["dataset_commit"]. Raises CreditError when the results and the task list disagree."""
    configs = {}
    for cfg in entry["configs"]:
        tasks = targets_at_commit.get(cfg)
        if tasks is None:
            raise CreditError(f"no task list for {cfg} at {entry['dataset_commit'][:12]}")
        credited: set[str] = set()
        scored: set[str] = set()
        for r in results:
            if r.get("dataset_commit") != entry["dataset_commit"]:
                raise CreditError("a result was scored against another dataset commit")
            for row in (r.get("configs", {}).get(cfg) or {}).get("tasks", []):
                tid = row.get("task_id")
                if row.get("status") != "scored":
                    if int(row.get("solved") or 0):
                        raise CreditError(f"{cfg}/{tid}: solved without being scored")
                    continue
                if tid not in tasks:
                    raise CreditError(f"{cfg}/{tid}: not a task at the scored commit")
                failed = set((row.get("failures") or {}).keys())
                unknown = failed - set(tasks[tid])
                if unknown:
                    raise CreditError(f"{cfg}/{tid}: failures name unknown targets {sorted(unknown)[:3]}")
                ok = [t for t in tasks[tid] if t not in failed]
                if len(ok) != int(row.get("solved", -1)):                                      # O1
                    raise CreditError(f"{cfg}/{tid}: {len(ok)} credited targets but the scorer says {row.get('solved')}")
                credited.update(f"{tid}::{t}" for t in ok)
                scored.add(tid)
        total = sum(len(v) for v in tasks.values())
        if total != entry["configs"][cfg]["total"] or len(credited) != entry["configs"][cfg]["solved"]:
            raise CreditError(f"{cfg}: {len(credited)}/{total} from the results, entry says "
                              f"{entry['configs'][cfg]['solved']}/{entry['configs'][cfg]['total']}")
        configs[cfg] = {"credited": sorted(credited), "solved": len(credited), "total": total,
                        "scored_task_ids": sorted(scored)}
    return {
        "schema": CREDIT_SCHEMA, "issue": entry["issue"], "issue_url": entry["issue_url"], "system": entry["system"],
        "date": entry["date"], "bench_version": entry["bench_version"], "dataset_commit": entry["dataset_commit"],
        "workflow_run_id": str(entry["workflow_run_id"]), "k": entry.get("k"), "configs": configs,
        "results_sha256": sorted(hashlib.sha256(_canon(r)).hexdigest() for r in results),
    }


def check_credits(c: dict) -> None:
    if c.get("schema") != CREDIT_SCHEMA or not isinstance(c.get("issue"), int):
        raise CreditError("not a credit record")
    for cfg, d in c.get("configs", {}).items():
        if cfg not in TASK_FILES or len(d["credited"]) != d["solved"] or d["solved"] > d["total"]:
            raise CreditError(f"credit record {c['issue']}: bad {cfg} block")


# ---- O4: first release of each task ----------------------------------------------

_SECTION = re.compile(r"^## (\d+\.\d+\.\d+)\b.*$", re.M)
_ID = re.compile(r"ELB-[A-Za-z0-9][A-Za-z0-9-]*[A-Za-z0-9]")


def first_releases(changelog: str) -> dict[str, str]:
    """{task_id: first version} for the tasks the dataset CHANGELOG names as added (O4), plus bench 0.1.0."""
    found: dict[str, str] = {t: "0.1.0" for t in V0_1_0}
    marks = list(_SECTION.finditer(changelog or ""))
    for i, m in enumerate(marks):
        ver = m.group(1)
        if version_key(ver) <= version_key("0.2.0"):
            continue
        body = changelog[m.end(): marks[i + 1].start() if i + 1 < len(marks) else len(changelog)]
        for line in body.splitlines():
            s = line.strip()
            if not (s.startswith("- From ") or (s.startswith("- `default` grows") and "new task" in s)):
                continue
            for tid in _ID.findall(s.split(":", 1)[-1] if s.startswith("- From ") else s.split("new task", 1)[-1]):
                if tid not in found or version_key(ver) < version_key(found[tid]):
                    found[tid] = ver
    return found


def _after_0_2_0(changelog: str) -> str:
    """The changelog text of every version after 0.2.0 (a task never mentioned there was present at 0.2.0)."""
    marks = list(_SECTION.finditer(changelog or ""))
    out = []
    for i, m in enumerate(marks):
        if version_key(m.group(1)) > version_key("0.2.0"):
            out.append(changelog[m.start(): marks[i + 1].start() if i + 1 < len(marks) else len(changelog)])
    return "".join(out)


# ---- O2, O3: the open list ---------------------------------------------------------

def compute(release: dict[str, list[dict]], credits: list[dict], version: str, commit: str = "",
            changelog: str = "", prior: dict | None = None, generated_at: str = "") -> dict:
    by_issue = {}
    for c in credits:
        check_credits(c)
        by_issue[c["issue"]] = c
    runs = sorted(by_issue.values(), key=lambda c: (c["date"], c["issue"]))                  # O3 order
    first = first_releases(changelog)
    prior_first = {(o["config"], o["task_id"]): o.get("first_release")
                   for o in (prior or {}).get("open", []) + (prior or {}).get("closed", []) if o.get("first_release")}
    later = _after_0_2_0(changelog)
    opened, closed, counts = [], [], {}
    for cfg, rows in release.items():
        hf = HF_CONFIG[cfg]
        n_open = n_total = 0
        for row in sorted(rows, key=lambda r: r["task_id"]):
            tid = row["task_id"]
            fr = first.get(tid) or prior_first.get((hf, tid)) or (
                "0.2.0" if later and tid not in later else version)
            for t in row["targets"]:
                n_total += 1
                key = f"{tid}::{t}"
                closers = [c for c in runs if key in c["configs"].get(cfg, {}).get("credited", ())]
                if closers:
                    c = closers[0]
                    closed.append({"config": hf, "task_id": tid, "target": t, "depth": row["depth"],
                                   "first_release": fr,
                                   "first_closed_by": {"issue": c["issue"], "issue_url": c["issue_url"],
                                                       "system": c["system"], "date": c["date"],
                                                       "bench_version": c["bench_version"]},
                                   "closed_by": [x["issue"] for x in closers]})
                else:
                    n_open += 1
                    attempted = [c["issue"] for c in runs                                       # O2
                                 if tid in c["configs"].get(cfg, {}).get("scored_task_ids", ())]
                    opened.append({"config": hf, "task_id": tid, "target": t, "depth": row["depth"],
                                   "first_release": fr, "attempted_by": attempted})
        counts[hf] = {"open": n_open, "total": n_total}
    return {"schema": SCHEMA, "generated_at": generated_at, "bench_version": version, "dataset_commit": commit,
            "counts": counts, "runs": [c["issue"] for c in runs], "open": opened, "closed": closed}


# ---- O5: the block under the leaderboard table -------------------------------------

def _cell(s) -> str:
    s = " ".join(str(s).split())[:100]
    s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return re.sub(r"([\\`*_{}\[\]()#+!|~])", r"\\\1", s)


def by_task(ot: dict) -> list[dict]:
    agg: dict[tuple, dict] = {}
    for o in ot.get("open", []):
        a = agg.setdefault((o["config"], o["task_id"]), {"config": o["config"], "task_id": o["task_id"],
                                                         "depth": o["depth"], "open": 0})
        a["open"] += 1
    return sorted(agg.values(), key=lambda a: (-a["open"], a["config"] != "default", a["task_id"]))


def block(ot: dict | None, url: str = OPEN_TARGETS_URL, limit: int = BLOCK_ROWS) -> list[str]:
    """Markdown lines for directly under the leaderboard table; [] when there is nothing to show."""
    if not ot or not isinstance(ot.get("counts"), dict):
        return []
    d = ot["counts"].get("default", {"open": 0, "total": 0})
    x = ot["counts"].get("extracted", {"open": 0, "total": 0})
    ver = _cell(ot.get("bench_version", ""))
    lines = [f"**Open targets:** {d['open']} of {d['total']} `default` and {x['open']} of {x['total']} `extracted` "
             f"theorems in bench {ver} have not been closed by any verified run, and the first run to close one is "
             f"named as its first prover in the list.", ""]
    tasks = by_task(ot)
    if tasks:
        lines += ["| Task | Open | Depth |", "|---|---|---|"]
        lines += [f"| {_cell(a['task_id'])} | {a['open']} | {_cell(a['depth'])} |" for a in tasks[:limit]]
        lines.append("")
    more = f" ({len(tasks) - limit} more tasks)" if len(tasks) > limit else ""
    lines.append(f"Full list, with each closed target's first prover: [open_targets.json]({url}){more}")
    return lines


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--data", type=Path, required=True, help="the dataset's data/ folder")
    ap.add_argument("--credits", type=Path, required=True)
    ap.add_argument("--changelog", type=Path)
    ap.add_argument("--prior", type=Path)
    ap.add_argument("--version", default="")
    ap.add_argument("--commit", default="")
    ap.add_argument("--generated-at", default="")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--markdown", type=Path)
    a = ap.parse_args(argv)
    credits = [read_json(p) for p in sorted(a.credits.glob("*.json"))]
    ot = compute(load_release(a.data), credits, a.version, a.commit,
                 a.changelog.read_text(encoding="utf-8") if a.changelog else "",
                 read_json(a.prior) if a.prior and a.prior.exists() else None, a.generated_at)
    write_json(a.out, ot)
    if a.markdown:
        a.markdown.write_text("\n".join(block(ot)) + "\n", encoding="utf-8")
    print({k: f"{v['open']}/{v['total']} open" for k, v in ot["counts"].items()})
    return 0


if __name__ == "__main__":
    sys.exit(main())
