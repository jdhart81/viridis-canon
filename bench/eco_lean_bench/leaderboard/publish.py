#!/usr/bin/env python3
"""GitHub side of the leaderboard: comments, labels and the `leaderboard` data branch.

    python3 -I publish.py started                        # job `started` (issues: write)
    python3 -I publish.py publish --artifacts artifacts/   # job `publish` (issues: write, contents: write)

Runs only in jobs that run no submitted code (L3). Reads the event from
$GITHUB_EVENT_PATH and the token from $GH_TOKEN; issue text is never put on a
command line (L5). Artifacts from earlier jobs are treated as data.

--- INVARIANTS ---
B1  `started` counts this workflow's own "scoring started" comments on the
    issue; at MAX_ATTEMPTS it posts one limit notice and scoring does not run
    (L8).
B2  The data branch holds only entries/<issue>.json, credits/<issue>.json,
    leaderboard.json, open_targets.json and LEADERBOARD.md. It is created as an
    orphan branch when missing, and every write is one commit that
    fast-forwards the branch (retried on a race).
B3  An issue labelled elb-withdrawn loses its entry file, its credit record and
    its row on the next run. A rejected re-run also removes the issue's earlier
    entry and credit record: the board shows the latest attempt only.
B4  Every run (a verified submission, a withdrawal, a re-render, and so the
    re-render the dataset release starts) recomputes open_targets.json from
    the current dataset release and the credit records of the board's rows
    (open_targets.py O1-O5). A credit record is built only from this run's own
    pin results; a board row without one on the branch takes its seed from
    credits_seed/ when the seed names the same issue, dataset commit and
    workflow run. When the dataset cannot be read, the previous
    open_targets.json stays; the board itself is never held back.
"""
from __future__ import annotations

import argparse
import base64
import datetime as dt
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _hf  # noqa: E402
import comments  # noqa: E402
import open_targets  # noqa: E402
from _common import (DATA_BRANCH, HERE, LABELS, LIMIT_MARK, MAX_ATTEMPTS, REPO, STARTED_MARK,  # noqa: E402
                     output, read_json, summary)
from build_entry import EntryError, build  # noqa: E402
from render import build_board, markdown  # noqa: E402

API = "https://api.github.com"
BOT = "github-actions[bot]"


class GitHub:
    def __init__(self, token: str, repo: str = REPO):
        self.token, self.repo = token, repo

    def req(self, method: str, path: str, body=None, ok=(200, 201, 204)):
        url = path if path.startswith("https://") else f"{API}/repos/{self.repo}{path}"
        data = json.dumps(body).encode() if body is not None else None
        r = urllib.request.Request(url, data=data, method=method, headers={
            "Authorization": f"Bearer {self.token}", "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "eco-lean-bench-leaderboard"})
        try:
            with urllib.request.urlopen(r, timeout=60) as resp:
                raw = resp.read()
                return resp.status, (json.loads(raw) if raw else None)
        except urllib.error.HTTPError as e:
            raw = e.read()
            if e.code in ok:
                return e.code, None
            try:
                return e.code, json.loads(raw)
            except ValueError:
                return e.code, {"message": raw[:200].decode("utf-8", "replace")}

    def must(self, method: str, path: str, body=None):
        code, js = self.req(method, path, body)
        if code >= 300:
            raise RuntimeError(f"{method} {path}: HTTP {code} {(js or {}).get('message', '')}")
        return js

    def pages(self, path: str) -> list:
        out, page = [], 1
        while True:
            sep = "&" if "?" in path else "?"
            js = self.must("GET", f"{path}{sep}per_page=100&page={page}")
            out += js
            if len(js) < 100:
                return out
            page += 1


# ---- comments and labels --------------------------------------------------------

def bot_comments(gh: GitHub, issue: int, mark: str) -> list[dict]:
    return [c for c in gh.pages(f"/issues/{issue}/comments")
            if (c.get("user") or {}).get("login") == BOT and mark in (c.get("body") or "")]


def comment(gh: GitHub, issue: int, body: str) -> None:
    gh.must("POST", f"/issues/{issue}/comments", {"body": body})


def ensure_labels(gh: GitHub) -> None:
    for name, (color, desc) in LABELS.items():
        code, _ = gh.req("GET", f"/labels/{name}")
        if code == 404:
            gh.must("POST", "/labels", {"name": name, "color": color, "description": desc})


def set_labels(gh: GitHub, issue: int, add: list[str], remove: list[str]) -> None:
    if add:
        gh.must("POST", f"/issues/{issue}/labels", {"labels": add})
    for name in remove:
        gh.req("DELETE", f"/issues/{issue}/labels/{name}", ok=(200, 204, 404))


def withdrawn(gh: GitHub) -> set[int]:
    return {i["number"] for i in gh.pages("/issues?labels=elb-withdrawn&state=all") if "pull_request" not in i}


# ---- data branch (B2) -----------------------------------------------------------

def read_branch(gh: GitHub) -> tuple[str | None, dict[str, str]]:
    code, ref = gh.req("GET", f"/git/ref/heads/{DATA_BRANCH}")
    if code == 404:
        return None, {}
    if code >= 300:
        raise RuntimeError(f"cannot read branch {DATA_BRANCH}: HTTP {code}")
    head = ref["object"]["sha"]
    tree = gh.must("GET", f"/git/trees/{gh.must('GET', f'/git/commits/{head}')['tree']['sha']}?recursive=1")
    files = {}
    for e in tree.get("tree", []):
        p = e["path"]
        if e["type"] == "blob" and (p == OPEN_TARGETS or (p.startswith(("entries/", "credits/")) and p.endswith(".json"))):
            blob = gh.must("GET", f"/git/blobs/{e['sha']}")
            files[e["path"]] = base64.b64decode(blob["content"]).decode("utf-8")
    return head, files


def write_branch(gh: GitHub, head: str | None, changes: dict[str, str | None], message: str) -> str:
    tree = [{"path": p, "mode": "100644", "type": "blob", **({"content": c} if c is not None else {"sha": None})}
            for p, c in sorted(changes.items()) if c is not None or head]
    body = {"tree": tree}
    if head:
        body["base_tree"] = gh.must("GET", f"/git/commits/{head}")["tree"]["sha"]
    t = gh.must("POST", "/git/trees", body)
    c = gh.must("POST", "/git/commits", {"message": message, "tree": t["sha"], "parents": [head] if head else []})
    if head:
        code, js = gh.req("PATCH", f"/git/refs/heads/{DATA_BRANCH}", {"sha": c["sha"], "force": False})
    else:
        code, js = gh.req("POST", "/git/refs", {"ref": f"refs/heads/{DATA_BRANCH}", "sha": c["sha"]})
    if code >= 300:
        raise RuntimeError(f"updating branch {DATA_BRANCH} was refused: HTTP {code} {(js or {}).get('message', '')}")
    return c["sha"]


OPEN_TARGETS = "open_targets.json"
SEEDS = HERE / "credits_seed"


def _dump(obj) -> str:
    return json.dumps(obj, indent=2, sort_keys=True, ensure_ascii=False) + "\n"


def open_targets_update(merged: dict[str, str | None], board: dict, now: str) -> tuple[dict | None, dict[str, str]]:
    """B4: (open_targets or None, seed credit files to add). Never raises."""
    seeds: dict[str, str] = {}
    try:
        on_board = {r["issue"] for r in board["entries"]}
        entries = {}
        for p, text in merged.items():
            if p.startswith("entries/") and text is not None:
                try:
                    e = json.loads(text)
                    entries[e["issue"]] = e
                except (ValueError, KeyError, TypeError):
                    continue
        credits = []
        for n in sorted(on_board):
            path = f"credits/{n}.json"
            text = merged.get(path)
            if text is None and (SEEDS / f"{n}.json").exists():
                seed, e = read_json(SEEDS / f"{n}.json"), entries.get(n, {})
                if (seed.get("issue"), seed.get("dataset_commit"), seed.get("workflow_run_id")) == \
                        (n, e.get("dataset_commit"), str(e.get("workflow_run_id"))):
                    text = seeds[path] = _dump(seed)
            if text is not None:
                try:
                    c = json.loads(text)
                    open_targets.check_credits(c)
                    credits.append(c)
                except (ValueError, open_targets.CreditError, KeyError, TypeError):
                    continue
        sha = _hf.resolve("main")
        release = _hf.task_targets(sha)
        version = _hf.current_version(sha) or board.get("latest_bench_version", "")
        prior = json.loads(merged[OPEN_TARGETS]) if merged.get(OPEN_TARGETS) else None
        return open_targets.compute(release, credits, version, sha, _hf.changelog(sha), prior, now), seeds
    except Exception as e:  # noqa: BLE001 - B4: the board is never held back by the open-targets list
        summary(f"Open targets not recomputed ({e.__class__.__name__}: {str(e)[:200]}); the previous list stays.")
        return None, {}


def sync_board(gh: GitHub, set_entry: tuple[int, str | None] | None, current: str, now: str,
               credit: dict | None = None) -> dict:
    """Apply one entry change, drop withdrawn entries, re-render, commit. Retries a lost race."""
    gone = withdrawn(gh)
    last = None
    for _ in range(3):
        head, files = read_branch(gh)
        changes: dict[str, str | None] = {}
        if set_entry:
            path = f"entries/{set_entry[0]}.json"
            if set_entry[1] is not None or path in files:
                changes[path] = set_entry[1]
            cpath = f"credits/{set_entry[0]}.json"
            if set_entry[1] is not None and credit is not None:
                changes[cpath] = _dump(credit)
            elif cpath in files:
                changes[cpath] = None                         # B3, B4: no stale credits from an earlier attempt
        for n in gone:                                                                   # B3
            for p in (f"entries/{n}.json", f"credits/{n}.json"):
                if p in files:
                    changes[p] = None
        merged = {**files, **changes}
        entries = []
        for p, text in merged.items():
            if text is not None and p.startswith("entries/"):
                try:
                    entries.append(json.loads(text))
                except ValueError:
                    continue
        board = build_board(entries, gone, current, now)
        ot, seeds = open_targets_update(merged, board, now)                              # B4
        changes.update(seeds)
        if ot is not None:
            changes[OPEN_TARGETS] = _dump(ot)
        else:
            try:
                ot = json.loads(merged[OPEN_TARGETS]) if merged.get(OPEN_TARGETS) else None
            except ValueError:
                ot = None
        changes["leaderboard.json"] = _dump(board)
        changes["LEADERBOARD.md"] = markdown(board, open_targets.block(ot))
        try:
            write_branch(gh, head, changes, "Update Eco-Lean Bench leaderboard")
            return board
        except RuntimeError as e:
            last = e
            if "refused: HTTP 422" not in str(e) and "refused: HTTP 409" not in str(e):
                raise
    raise RuntimeError(f"could not update the data branch after 3 tries: {last}")


# ---- commands -----------------------------------------------------------------

def run_url() -> str:
    return (f"{os.environ.get('GITHUB_SERVER_URL', 'https://github.com')}/{os.environ.get('GITHUB_REPOSITORY', REPO)}"
            f"/actions/runs/{os.environ.get('GITHUB_RUN_ID', '')}")


def cmd_started(gh: GitHub, event: dict) -> bool:
    n = int(event["issue"]["number"])
    used = len(bot_comments(gh, n, STARTED_MARK))
    if event.get("action") == "labeled" and used:
        return False          # a form issue fires `opened` and `labeled` together: score it once
    if used >= MAX_ATTEMPTS:                                                             # B1
        if not bot_comments(gh, n, LIMIT_MARK):
            comment(gh, n, comments.limit_reached())
        return False
    comment(gh, n, comments.started(used + 1, run_url()))
    return True


def cmd_publish(gh: GitHub, event: dict, artifacts: Path, now: str) -> None:
    ensure_labels(gh)
    issue = int((event.get("issue") or {}).get("number") or 0)
    action = event.get("action", "")
    scoring = os.environ.get("ELB_SCORING") == "true" and issue
    intake_path = artifacts / "elb-intake" / "intake.json"
    current = _hf.current_version()          # the dataset's version now, so a bench update re-marks older rows
    set_entry = None
    if scoring:
        if not intake_path.exists():
            comment(gh, issue, comments.failed("the intake step did not finish", run_url()))
        else:
            intake = read_json(intake_path)
            sub = intake.get("submission", {})
            if int(sub.get("issue") or 0) != issue:
                raise SystemExit("intake artifact belongs to another issue")
            current = current or (intake.get("plan") or {}).get("bench_version", "")
            set_labels(gh, issue, ["contact-ok"] if sub.get("contact_ok") else [],
                       [] if sub.get("contact_ok") else ["contact-ok"])
            if intake.get("status") != "ok":
                comment(gh, issue, comments.rejected(intake.get("reasons") or ["unknown reason"], run_url()))
                set_labels(gh, issue, ["elb-rejected"], ["elb-verified"])
                set_entry = (issue, None)                                                # B3
            else:
                results = [read_json(p) for p in sorted(artifacts.glob("elb-pin-*/pin-result*.json"))]
                try:
                    entry = build(intake, results, os.environ.get("GITHUB_RUN_ID", ""), run_url(), now[:10])
                except EntryError as e:
                    comment(gh, issue, comments.failed(str(e), run_url()))
                else:
                    set_entry = (issue, json.dumps(entry, indent=2, sort_keys=True, ensure_ascii=False) + "\n")
                    credit = None
                    try:                                                                 # B4, O1
                        at = _hf.task_targets(entry["dataset_commit"])
                        credit = open_targets.credits_from_results(
                            entry, results, {c: open_targets.targets_by_task(r) for c, r in at.items()})
                    except Exception as e:  # noqa: BLE001
                        summary(f"No credit record for #{issue} ({e.__class__.__name__}: {str(e)[:200]}).")
                    board = sync_board(gh, set_entry, current, now, credit)
                    comment(gh, issue, comments.result(entry, _hf.benchmark_listed(), credit))
                    set_labels(gh, issue, ["elb-verified"], ["elb-rejected"])
                    summary(f"Published issue #{issue}: {len(board['entries'])} rows on the board.")
                    return
    elif action and action != "labeled":
        return
    board = sync_board(gh, set_entry, current, now)
    summary(f"Re-rendered the leaderboard: {len(board['entries'])} rows.")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("command", choices=("started", "publish"))
    ap.add_argument("--artifacts", type=Path, default=Path("artifacts"))
    a = ap.parse_args(argv)
    token = os.environ.get("GH_TOKEN", "")
    if not token:
        raise SystemExit("GH_TOKEN is not set")
    gh = GitHub(token, os.environ.get("GITHUB_REPOSITORY", REPO))
    event = read_json(Path(os.environ["GITHUB_EVENT_PATH"]))
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    if a.command == "started":
        output("go", "true" if cmd_started(gh, event) else "false")
    else:
        cmd_publish(gh, event, a.artifacts, now)
    return 0


if __name__ == "__main__":
    sys.exit(main())
