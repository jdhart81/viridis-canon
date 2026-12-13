#!/usr/bin/env python3
"""Score one (toolchain, Mathlib) pin of a vetted submission with the dataset's own
scorer, `score.py --kernel` semantics, with outbound network cut before any
submitted Lean runs.

    # 1. as the runner user (has sudo, has network)
    python3 -I score_pin.py prepare --intake intake/ --toolchain T --mathlib-rev R \
        --work /opt/elb-work --sandbox-user elb-score
    # 2. as the sandbox user (no sudo, no network); stdout is the raw result
    sudo -n -u elb-score env -i HOME=/home/elb-score /usr/bin/python3 -I \
        /opt/elb-work/bin/score_pin.py score --state /opt/elb-work/state.json > raw.json
    # 3. as the runner user again, after killing every sandbox process
    python3 -I score_pin.py finish --state /opt/elb-work/state.json --raw raw.json --out pin-result.json

--- INVARIANTS ---
P1  prepare, in one process: downloads the dataset at the commit intake
    resolved, imports its scorer, calls score.shared_project for this pin so
    the Mathlib cache is fetched, then cuts outbound network (iptables and
    ip6tables REJECT on OUTPUT for the sandbox user's uid) and checks the cut
    before returning. Deviation from the brief, on purpose: the brief cut the
    network for "$(id -u)", the runner user; on GitHub-hosted runners the
    Actions runner agent runs as that same user, so that rule would also cut
    the job's own connection to GitHub. A dedicated user without sudo also
    means submitted code cannot lift the rule.
P2  score runs only the pin's task ids, per config, through score.score in
    kernel mode with the prepared project; no Lean runs on any other file.
P3  finish wraps the result with the workflow run id and URL and the dataset
    facts prepare recorded before any Lean ran; build_entry.py refuses a
    result without them (L1, L2).
"""
from __future__ import annotations

import argparse
import json
import os
import pwd
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from _common import CONFIGS, load_scorer, read_json, sha256, write_json  # noqa: E402

RESULT_SCHEMA = "eco-lean-bench-pin-result/1"
NET_PROBE = ("import socket\n"
             "for h in (('1.1.1.1', 443), ('huggingface.co', 443)):\n"
             "    try:\n"
             "        socket.create_connection(h, timeout=8).close()\n"
             "        raise SystemExit(0)\n"
             "    except OSError:\n"
             "        pass\n"
             "raise SystemExit(3)\n")


def sh(*cmd: str, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(list(cmd), capture_output=True, text=True, check=check)


def cut_network(user: str) -> int:
    """Create the sandbox user, REJECT its outbound traffic, verify. Returns its uid."""
    try:
        pwd.getpwnam(user)
    except KeyError:
        sh("sudo", "-n", "useradd", "--create-home", "--shell", "/usr/sbin/nologin", user)
    uid = pwd.getpwnam(user).pw_uid
    for tool in ("iptables", "ip6tables"):
        sh("sudo", "-n", tool, "-I", "OUTPUT", "1", "-m", "owner", "--uid-owner", str(uid), "-j", "REJECT")
    p = sh("sudo", "-n", "-u", user, "/usr/bin/python3", "-I", "-c", NET_PROBE, check=False)
    if p.returncode != 3:
        raise SystemExit(f"network cut for {user} could not be verified (probe exit {p.returncode})")
    return uid


def prepare(intake: Path, toolchain: str, rev: str, work: Path, user: str, download=None) -> dict:
    import _hf
    download = download or _hf.download
    rec = read_json(intake / "intake.json")
    if rec.get("status") != "ok":
        raise SystemExit("intake did not pass; nothing to score")
    plan = rec["plan"]
    work.mkdir(parents=True, exist_ok=True)
    elb = work / "elb"
    if elb.exists():
        shutil.rmtree(elb)
    download(plan["dataset_commit"], elb)
    scorer_sha = sha256((elb / "scorer" / "score.py").read_bytes())
    if scorer_sha != plan["scorer_sha256"]:
        raise SystemExit("scorer.py at the dataset commit differs from the one intake recorded")
    lt, sc = load_scorer(elb / "scorer")
    configs: dict[str, list[str]] = {}
    for cfg in CONFIGS:
        ids = sorted(t for t, m in plan["tasks"][cfg].items()
                     if (m["toolchain"], m["mathlib_rev"]) == (toolchain, rev))
        if not ids:
            continue
        if sha256((elb / "data" / CONFIGS[cfg][1]).read_bytes()) != plan["tasks_sha256"][cfg]:
            raise SystemExit(f"{cfg} tasks file differs from the one intake recorded")
        configs[cfg] = ids
        dest = work / "files" / cfg
        dest.mkdir(parents=True, exist_ok=True)
        for name in plan["files"][cfg]:
            if name[:-5] in ids:
                shutil.copyfile(intake / "vetted" / cfg / name, dest / name)
    projects = work / "projects"
    projects.mkdir(exist_ok=True)
    base, err = sc.shared_project({"toolchain": toolchain, "mathlib_rev": rev}, projects)   # Mathlib cache
    lake = shutil.which("lake")                  # a stand-in in local tests
    if not err and shutil.which("elan"):         # in CI: the pinned toolchain's own lake, not elan's proxy
        p = subprocess.run(["elan", "which", "lake"], cwd=base, capture_output=True, text=True)
        if p.returncode == 0 and p.stdout.strip():
            lake = p.stdout.strip()
    bindir = work / "bin"
    bindir.mkdir(exist_ok=True)
    for f in HERE.glob("*.py"):
        shutil.copyfile(f, bindir / f.name)
    state = {"pin": {"toolchain": toolchain, "mathlib_rev": rev}, "elb": str(elb), "base": str(base),
             "files": str(work / "files"), "configs": configs, "error": err,
             "lake_bin_dir": str(Path(lake).parent) if lake else "",
             "dataset_commit": plan["dataset_commit"], "bench_version": plan["bench_version"],
             "scorer_sha256": scorer_sha, "tasks_sha256": plan["tasks_sha256"], "network_cut": False}
    if user and not err:
        cut_network(user)                                                                    # P1
        state["network_cut"] = True
        sh("sudo", "-n", "chown", "-R", f"{user}:{user}", str(base))
    write_json(work / "state.json", state)
    return state


def score_phase(state: dict) -> dict:
    """P2. Runs as the sandbox user; returns {config: scorer result}."""
    if state.get("error"):
        return {"error": state["error"]}
    if state.get("lake_bin_dir"):
        os.environ["PATH"] = state["lake_bin_dir"] + os.pathsep + os.environ.get("PATH", "/usr/bin:/bin")
    _, sc = load_scorer(Path(state["elb"]) / "scorer")
    pin = state["pin"]
    sc._SHARED[(pin["toolchain"], pin["mathlib_rev"])] = Path(state["base"])    # the prepared project
    out = {}
    for cfg, ids in state["configs"].items():
        sc.CONFIG = cfg
        d = Path(state["files"]) / cfg
        files = {p.stem: p.read_text(encoding="utf-8") for p in sorted(d.glob("*.lean"))} if d.exists() else {}
        out[cfg] = sc.score(files, "kernel", keep=Path(state["base"]).parent, only=set(ids))
    return out


def finish(state: dict, raw: dict, run_id: str, run_url: str) -> dict:
    """P3. Validate the raw result's shape and wrap it with trusted provenance."""
    if not run_id:
        raise SystemExit("no workflow run id: finish only runs inside the workflow")
    configs = {}
    errors = [raw["error"]] if isinstance(raw.get("error"), str) else []
    for cfg, ids in state["configs"].items():
        r = raw.get(cfg)
        if not isinstance(r, dict):
            errors.append(f"{cfg}: no result")
            continue
        rows = r.get("tasks") if isinstance(r.get("tasks"), list) else []
        if {x.get("task_id") for x in rows} != set(ids) or r.get("tasks_sha256") != state["tasks_sha256"][cfg]:
            errors.append(f"{cfg}: result does not match the planned tasks")
            continue
        clean_rows = []
        for x in rows:
            solved, n = x.get("solved"), x.get("targets")
            if not (isinstance(solved, int) and isinstance(n, int) and 0 <= solved <= n):
                errors.append(f"{cfg}: malformed row for {x.get('task_id')}")
                break
            clean_rows.append({"task_id": x["task_id"], "solved": solved, "targets": n, "depth": x.get("depth"),
                               "status": str(x.get("status", ""))[:40],
                               "failures": {str(k)[:200]: str(v)[:200] for k, v in (x.get("failures") or {}).items()}})
        configs[cfg] = {"mode": r.get("mode"), "authoritative": r.get("authoritative") is True,
                        "bench_version": r.get("bench_version"), "tasks_sha256": r.get("tasks_sha256"),
                        "solved": sum(x["solved"] for x in clean_rows), "tasks": clean_rows}
    return {"schema": RESULT_SCHEMA, "pin": state["pin"], "workflow_run_id": str(run_id), "workflow_run_url": run_url,
            "dataset_commit": state["dataset_commit"], "bench_version": state["bench_version"],
            "scorer_sha256": state["scorer_sha256"], "network_cut": state["network_cut"],
            "configs": configs, "errors": errors}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="phase", required=True)
    p = sub.add_parser("prepare")
    p.add_argument("--intake", type=Path, required=True)
    p.add_argument("--toolchain", required=True)
    p.add_argument("--mathlib-rev", required=True)
    p.add_argument("--work", type=Path, required=True)
    p.add_argument("--sandbox-user", default="", help="empty only for local tests with a stand-in lake")
    s = sub.add_parser("score")
    s.add_argument("--state", type=Path, required=True)
    f = sub.add_parser("finish")
    f.add_argument("--state", type=Path, required=True)
    f.add_argument("--raw", type=Path, required=True)
    f.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    if a.phase == "prepare":
        st = prepare(a.intake, a.toolchain, a.mathlib_rev, a.work.resolve(), a.sandbox_user)
        print(f"prepared {a.toolchain} / {a.mathlib_rev[:8]}: {st['configs']}; network cut: {st['network_cut']}")
        return 1 if st["error"] else 0
    if a.phase == "score":
        sys.stdout.write(json.dumps(score_phase(read_json(a.state))) + "\n")
        return 0
    try:
        raw = json.loads(a.raw.read_text(encoding="utf-8") or "{}")
    except json.JSONDecodeError:
        raw = {"error": "the scoring step produced no readable result"}
    srv = os.environ.get("GITHUB_SERVER_URL", "https://github.com")
    run_id = os.environ.get("GITHUB_RUN_ID", "")
    url = f"{srv}/{os.environ.get('GITHUB_REPOSITORY', '')}/actions/runs/{run_id}"
    res = finish(read_json(a.state), raw if isinstance(raw, dict) else {}, run_id, url)
    write_json(a.out, res)
    print(json.dumps({c: v["solved"] for c, v in res["configs"].items()}), res["errors"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
