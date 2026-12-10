#!/usr/bin/env python3
"""Check the published Eco-Lean Bench dataset with Lean, one toolchain pin at a time.

    python3 hub_check.py plan  --elb DIR                       # pins + freshness, no Lean
    python3 hub_check.py check --elb DIR --toolchain T --mathlib-rev R --work W

DIR is a download of the Hugging Face dataset viridis-research/eco-lean-bench
(it holds data/, scorer/ and tools/). Used by .github/workflows/eco-lean-bench-check.yml.

--- INVARIANTS ---
H1  plan fails if data/theorems*.jsonl are missing or differ byte for byte from
    what tools/flatten.py builds from the task files (stale per-theorem rows).
H2  check passes only if every reference proof whose task uses this pin is
    accepted by the kernel with permitted axioms: solved == total == the sum of
    target_count over those tasks, for each config that has such tasks.
H3  check passes only if every per-theorem row with this pin compiles as
    header + informal_prefix + formal_statement + "sorry" with no Lean error.
H4  One Lake project (one Mathlib cache download) per pin, shared by H2 and H3.
H5  Nothing is written outside --work and the current directory.
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import filecmp
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

CONFIGS = (("frozen", "tasks.jsonl", "theorems.jsonl"),
           ("extracted", "extracted.jsonl", "theorems_extracted.jsonl"))


def jsonl(p: Path) -> list[dict]:
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


def summary(md: str) -> None:
    print(md)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write(md + "\n")


def plan(elb: Path) -> int:
    data = elb / "data"
    bad = []
    with tempfile.TemporaryDirectory() as tmp:
        p = subprocess.run([sys.executable, "-I", str(elb / "tools" / "flatten.py"), "--data", str(data),
                            "--out", tmp], capture_output=True, text=True)
        print(p.stdout + p.stderr)
        if p.returncode:
            bad.append("tools/flatten.py reported invariant errors")
        for _, _, rows in CONFIGS:
            hosted = data / rows
            if not hosted.exists():
                bad.append(f"data/{rows} is missing from the dataset")
            elif not filecmp.cmp(hosted, Path(tmp) / rows, shallow=False):
                bad.append(f"data/{rows} is stale: rebuild with tools/flatten.py --data data --out data/")
    pins = sorted({(r["toolchain"], r["mathlib_rev"])
                   for _, tasks, rows in CONFIGS for f in (tasks, rows) if (data / f).exists()
                   for r in jsonl(data / f)})
    matrix = [{"toolchain": t, "mathlib_rev": m, "label": f"{t.split(':')[-1]} / {m[:8]}"} for t, m in pins]
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
            f.write("pins=" + json.dumps(matrix) + "\n")
    summary("### Eco-Lean Bench plan\n\n" + "\n".join(f"- pin {m['label']}" for m in matrix)
            + ("\n\n" + "\n".join(f"- FAIL: {b}" for b in bad) if bad else "\n\n- per-theorem files are fresh"))
    return 1 if bad or not matrix else 0


def compile_row(base: Path, i: int, row: dict) -> tuple[str, str | None]:
    f = base / f"Row_{i:04d}.lean"
    f.write_text(row["header"] + row["informal_prefix"] + row["formal_statement"] + "  sorry\n", encoding="utf-8")
    try:
        p = subprocess.run(["lake", "env", "lean", f.name], cwd=base, capture_output=True, text=True, timeout=1800)
    except subprocess.TimeoutExpired:
        return row["name"], "timed out"
    out = p.stdout + p.stderr
    if p.returncode or ": error" in out:
        return row["name"], out[-2000:] or f"exit {p.returncode}"
    return row["name"], None


def check(elb: Path, toolchain: str, rev: str, work: Path, jobs: int) -> int:
    sys.path.insert(0, str(elb / "scorer"))
    import score  # noqa: E402  (the dataset's own scorer)

    work.mkdir(parents=True, exist_ok=True)
    data = elb / "data"
    pin = {"toolchain": toolchain, "mathlib_rev": rev}
    failures: list[str] = []
    lines = [f"### Eco-Lean Bench, pin {toolchain} / {rev[:8]}\n", "| Check | Result |", "|---|---|"]

    for cfg, tasks_file, _ in CONFIGS:
        tasks = [t for t in jsonl(data / tasks_file) if (t["toolchain"], t["mathlib_rev"]) == (toolchain, rev)]
        if not tasks:
            continue
        expected = sum(t["target_count"] for t in tasks)
        out = Path(f"ref-{cfg}-{rev[:8]}.json")
        argv = ["--reference", "--kernel", "--config", cfg, "--work", str(work), "--out", str(out)]
        for t in tasks:
            argv += ["--task", t["task_id"]]
        score.main(argv)
        r = json.loads(out.read_text(encoding="utf-8"))
        ok = r["solved"] == r["total"] == expected
        lines.append(f"| reference proofs, {cfg} ({len(tasks)} tasks) | {r['solved']} / {expected} |")
        if not ok:
            failures.append(f"{cfg} reference proofs: {r['solved']}/{r['total']}, expected {expected}")
            for row in r["tasks"]:
                for q, why in row.get("failures", {}).items():
                    print(f"FAIL {row['task_id']} {q}: {why}")

    base, err = score.shared_project({**pin, "task_id": "rows"}, work)
    for cfg, _, rows_file in CONFIGS:
        rows = [r for r in jsonl(data / rows_file) if (r["toolchain"], r["mathlib_rev"]) == (toolchain, rev)]
        if not rows:
            continue
        if err:
            failures.append(f"{rows_file}: {err}")
            continue
        with cf.ThreadPoolExecutor(max_workers=jobs) as ex:
            results = list(ex.map(lambda a: compile_row(base, *a), enumerate(rows)))
        bad = [(n, why) for n, why in results if why]
        for n, why in bad:
            print(f"FAIL {n}\n{why}\n")
        lines.append(f"| per-theorem rows, {rows_file} | {len(rows) - len(bad)} / {len(rows)} compile |")
        if bad:
            failures.append(f"{rows_file}: {len(bad)} of {len(rows)} rows failed")

    summary("\n".join(lines) + ("\n\n" + "\n".join(f"- FAIL: {f}" for f in failures) if failures else ""))
    return 1 if failures else 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("mode", choices=("plan", "check"))
    ap.add_argument("--elb", type=Path, required=True, help="downloaded dataset folder")
    ap.add_argument("--toolchain")
    ap.add_argument("--mathlib-rev")
    ap.add_argument("--work", type=Path, default=Path("elb-work"))
    ap.add_argument("--jobs", type=int, default=3, help="rows compiled in parallel")
    a = ap.parse_args(argv)
    if a.mode == "plan":
        return plan(a.elb.resolve())
    if not (a.toolchain and a.mathlib_rev):
        ap.error("check needs --toolchain and --mathlib-rev")
    return check(a.elb.resolve(), a.toolchain, a.mathlib_rev, a.work.resolve(), a.jobs)


if __name__ == "__main__":
    sys.exit(main())
