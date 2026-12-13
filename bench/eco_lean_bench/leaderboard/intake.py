#!/usr/bin/env python3
"""Intake for one submission: parse the form, fetch the archives, gate every file,
plan the pins. No Lean runs here and the job holds no token (L3, L4).

    python3 -I intake.py --event "$GITHUB_EVENT_PATH" --out intake/   # issue mode
    python3 -I intake.py --probe --out intake/                         # PR mode (probe fixture)

Writes intake/intake.json and intake/vetted/<config>/*.lean (only files that
passed the gate; if any file fails, nothing is vetted and status is
"rejected"). Step outputs: status (ok | rejected), pins (JSON matrix).
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _hf  # noqa: E402
import fetch_archive  # noqa: E402
import gate  # noqa: E402
import make_probe_fixture  # noqa: E402
import parse_issue  # noqa: E402
from _common import CONFIGS, jsonl, load_scorer, output, read_json, sha256, summary, write_json  # noqa: E402


def plan_for(elb: Path, sha: str, files: dict[str, dict[str, str]]) -> dict:
    """Dataset facts every later step needs, recorded before any Lean runs (L2)."""
    _, sc = load_scorer(elb / "scorer")
    plan = {"dataset_commit": sha, "bench_version": sc.BENCH_VERSION,
            "scorer_sha256": sha256((elb / "scorer" / "score.py").read_bytes()),
            "tasks_sha256": {}, "tasks": {}, "files": {}, "pins": []}
    pins = set()
    for cfg, (_, tasks_file) in CONFIGS.items():
        raw = (elb / "data" / tasks_file).read_bytes()
        plan["tasks_sha256"][cfg] = sha256(raw)
        plan["tasks"][cfg] = {t["task_id"]: {"toolchain": t["toolchain"], "mathlib_rev": t["mathlib_rev"],
                                             "target_count": t["target_count"], "depth": t["depth"],
                                             "public_since": t.get("public_since", "")}
                              for t in jsonl(elb / "data" / tasks_file)}
        plan["files"][cfg] = sorted(files.get(cfg, {}))
        for tid in plan["files"][cfg]:
            t = plan["tasks"][cfg][tid[:-5]]
            pins.add((t["toolchain"], t["mathlib_rev"]))
    plan["pins"] = [{"toolchain": t, "mathlib_rev": m, "label": f"{t.split(':')[-1]}-{m[:8]}"}
                    for t, m in sorted(pins)]
    return plan


def gate_all(elb: Path, files: dict[str, dict[str, str]]) -> dict[str, dict[str, list[str]]]:
    lt, sc = load_scorer(elb / "scorer")
    out: dict[str, dict[str, list[str]]] = {}
    for cfg, (label, tasks_file) in CONFIGS.items():
        tasks = {t["task_id"]: t for t in jsonl(elb / "data" / tasks_file)}
        for name, text in sorted(files.get(cfg, {}).items()):
            tid = name[:-5] if name.endswith(".lean") else name
            if tid not in tasks:
                reasons = [f"not a task id of the {label} config"]
            else:
                reasons = gate.gate_file(tasks[tid], text, lt, sc.FORBIDDEN_TOKENS)
            out.setdefault(cfg, {})[name] = reasons
    return out


def run(out: Path, event: dict | None, probe: bool, fetch=fetch_archive.download, resolve=_hf.resolve,
        download=_hf.download) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    rec: dict = {"status": "rejected", "mode": "probe" if probe else "issue", "reasons": []}
    if probe:
        sub = {"issue": 0, "issue_url": "", "system": "one-tactic probe (CI fixture)", "model_link": "",
               "submitter_type": "other", "affiliation": "", "training_cutoff": "unknown", "k": 1,
               "dataset_revision": "main", "archives": {}, "paper_link": "", "licence_ok": True,
               "contact_ok": False, "submitter": "", "errors": []}
    else:
        sub = parse_issue.from_event(event or {})
    rec["submission"] = sub
    if sub["errors"]:
        rec["reasons"] = [f"form: {e}" for e in sub["errors"]]
        return rec
    try:
        sha = resolve(sub["dataset_revision"])
    except Exception as e:  # noqa: BLE001 - any failure is a rejection with its reason
        rec["reasons"] = [f"dataset revision {sub['dataset_revision']!r}: {e}"]
        return rec
    with tempfile.TemporaryDirectory() as tmp:
        elb = download(sha, Path(tmp) / "elb")
        staging = Path(tmp) / "files"
        if probe:
            expected = make_probe_fixture.build(elb, staging)
            rec["probe_expected"] = expected
            arch = {"archives": {}, "errors": []}
            for cfg in CONFIGS:
                names = sorted(p.name for p in (staging / cfg).glob("*.lean")) if (staging / cfg).exists() else []
                blob = b"".join(n.encode() + b"\0" + (staging / cfg / n).read_bytes() for n in names)
                arch["archives"][cfg] = {"url": "probe fixture (generated in CI)", "source": "probe",
                                         "sha256": sha256(blob), "files": names, "notes": []}
        else:
            arch = fetch_archive.fetch_all(sub, staging, fetch=fetch)
        rec["archive"] = arch
        if arch["errors"]:
            rec["reasons"] = arch["errors"]
            return rec
        files = {cfg: {p.name: p.read_text(encoding="utf-8") for p in sorted((staging / cfg).glob("*.lean"))}
                 for cfg in CONFIGS if (staging / cfg).exists()}
        g = gate_all(elb, files)
        rec["gate"] = g
        bad = [f"{CONFIGS[c][0]}/{n}: {r}" for c, fs in g.items() for n, rs in fs.items() for r in rs]
        if bad:
            rec["reasons"] = bad
            return rec
        if "frozen" not in files and not probe:
            rec["reasons"] = ["the default-config archive holds no files"]
            return rec
        rec["plan"] = plan_for(elb, sha, files)
        for cfg, fs in files.items():                      # L4: only gated files leave intake
            for name, text in fs.items():
                p = out / "vetted" / cfg / name
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text(text, encoding="utf-8")
    rec["status"] = "ok"
    return rec


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--event", type=Path)
    ap.add_argument("--probe", action="store_true")
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    if bool(a.event) == a.probe:
        ap.error("give --event or --probe")
    if (a.out / "vetted").exists():
        shutil.rmtree(a.out / "vetted")
    rec = run(a.out, read_json(a.event) if a.event else None, a.probe)
    write_json(a.out / "intake.json", rec)
    pins = rec.get("plan", {}).get("pins", [])
    output("status", rec["status"])
    output("pins", json.dumps(pins))
    summary(f"### Eco-Lean Bench intake: {rec['status']}\n\n"
            + "\n".join([f"- {r}" for r in rec["reasons"][:50]] + [f"- pin {p['label']}" for p in pins]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
