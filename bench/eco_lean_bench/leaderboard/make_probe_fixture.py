#!/usr/bin/env python3
"""Build the one-tactic probe submission from a dataset download (used in PR mode).

    python3 -I make_probe_fixture.py --elb elb --out probe-fixture/

For every task with a probe/<task_id>[.vN].json file (the highest N wins), the
challenge is copied with each target the probe closed proved by
`by <tactic from the probe file>`; every other target stays `sorry`. Tasks
whose probe closed nothing get no file (they would score 0 either way and only
cost CI time). Output: <out>/frozen/*.lean and <out>/extracted/*.lean, plus
<out>/expected.json with the probe's own counts (L12: 20 default and 3 extracted solved,
since bench 0.18.0). The fixture is generated at CI time and never committed (L10).
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import CONFIGS, jsonl, load_scorer, read_json, write_json  # noqa: E402

PROOF = re.compile(r":=\s*by\s+sorry(?![\w'!?])")


def probe_file(probe_dir: Path, task_id: str) -> Path | None:
    best, best_v = None, -1
    for p in probe_dir.glob(f"{task_id}*.json"):
        m = re.fullmatch(re.escape(task_id) + r"(?:\.v(\d+))?\.json", p.name)
        if m:
            v = int(m.group(1) or 0)
            if v > best_v:
                best, best_v = p, v
    return best


def fill(task: dict, closed: list[str], tactic: str, lt) -> str:
    """Replace the `:= by sorry` of each closed target with `:= by <tactic>`."""
    src = task["challenge"]
    code = lt.strip(src)
    decls = lt.declarations(src)
    lines = src.split("\n")
    line_start = [0]
    for ln in lines:
        line_start.append(line_start[-1] + len(ln) + 1)
    edits = []
    for q in closed:
        idx = [i for i, d in enumerate(decls) if d.qualname == q and d.kind in ("theorem", "lemma")]
        if len(idx) != 1:
            raise ValueError(f"{task['task_id']}: probe target {q} not found once in the challenge")
        d = decls[idx[0]]
        a = line_start[d.line - 1]
        nxt = [x.line for x in decls[idx[0] + 1:]]
        b = line_start[nxt[0] - 1] if nxt else len(src)
        m = PROOF.search(code, a, b)
        if not m:
            raise ValueError(f"{task['task_id']}: {q} has no `:= by sorry` to replace")
        edits.append((m.start(), m.end()))
    for a, b in sorted(edits, reverse=True):
        src = src[:a] + ":= by\n  " + tactic + src[b:]
    return src


def build(elb: Path, out: Path) -> dict:
    lt, _ = load_scorer(elb / "scorer")
    expected = {}
    for cfg, (_, tasks_file) in CONFIGS.items():
        tasks = jsonl(elb / "data" / tasks_file)
        closed_total = 0
        for t in tasks:
            pf = probe_file(elb / "probe", t["task_id"])
            if pf is None:
                continue
            probe = read_json(pf)
            closed = [q for q in probe.get("closed", []) if q in t["targets"]]
            closed_total += len(closed)
            if closed:
                p = out / cfg / f"{t['task_id']}.lean"
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text(fill(t, closed, probe["tactic"], lt), encoding="utf-8")
        expected[cfg] = {"solved": closed_total, "total": sum(t["target_count"] for t in tasks)}
    write_json(out / "expected.json", expected)
    return expected


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--elb", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    exp = build(a.elb, a.out)
    print("probe fixture:", ", ".join(f"{c} {v['solved']}/{v['total']}" for c, v in exp.items()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
