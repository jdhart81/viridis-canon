#!/usr/bin/env python3
"""Tell a submitter when their submission never started scoring.

The leaderboard workflow scores one submission at a time (L8) and GitHub keeps only one more
run waiting, so a submission that arrives while one is scoring and another is waiting is
dropped without a word. Run on a schedule by .github/workflows/eco-lean-bench-waiting.yml.

    GH_TOKEN=... python3 -I waiting.py          # comments where needed, prints the issue numbers

--- INVARIANTS ---
W1  An issue gets the notice only when all hold: it is open; it has the submission label and
    neither the verified nor the withdrawn label; it was last edited (or opened) more than
    WAIT_MINUTES ago; no workflow comment with any elb-leaderboard marker is on it (so no run
    ever started, was refused, or was already noticed); and no leaderboard run for it is
    queued or in progress (matched by the run's title, which is the issue title).
W2  At most one notice per issue, ever (the notice carries WAITING_MARK, which W1 checks).
W3  Writes nothing but that comment: no label, no score, no run. The notice says that editing
    the issue starts scoring and that no scoring run has been used.
"""
from __future__ import annotations

import datetime as dt
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import CONTACT, LABELS, MAX_ATTEMPTS, WAITING_MARK  # noqa: E402

SUBMISSION, VERIFIED, WITHDRAWN = "elb-submission", "elb-verified", "elb-withdrawn"
assert {SUBMISSION, VERIFIED, WITHDRAWN} <= set(LABELS)

WAIT_MINUTES = 45
MARKER = "<!-- elb-leaderboard:"
BOT = "github-actions[bot]"
ACTIVE = ("queued", "in_progress", "pending", "waiting", "requested")
WORKFLOW = "eco-lean-bench-leaderboard.yml"


def _when(s: str) -> dt.datetime:
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))


def needs_notice(issue: dict, comments: list[dict], active_titles: set[str], now: dt.datetime) -> bool:
    """W1, W2."""
    labels = {l.get("name") for l in issue.get("labels") or []}
    if issue.get("state") != "open" or "pull_request" in issue:
        return False
    if SUBMISSION not in labels or labels & {VERIFIED, WITHDRAWN}:
        return False
    last = _when(issue.get("updated_at") or issue["created_at"])
    if now - last < dt.timedelta(minutes=WAIT_MINUTES):
        return False
    if any((c.get("user") or {}).get("login") == BOT and MARKER in (c.get("body") or "") for c in comments):
        return False
    return issue.get("title") not in active_titles


def notice() -> str:
    return (f"{WAITING_MARK}\n**Scoring has not started for this submission.** The leaderboard scores one "
            "submission at a time, and this one arrived while others were in line, so its run was dropped.\n\n"
            "To start it, edit this issue (any small change to the text is enough). None of your "
            f"{MAX_ATTEMPTS} scoring runs has been used. Sorry for the wait.\n\nQuestions? {CONTACT}")


def main() -> int:
    from publish import GitHub
    gh = GitHub(os.environ["GH_TOKEN"])
    now = dt.datetime.now(dt.timezone.utc)
    runs = gh.must("GET", f"/actions/workflows/{WORKFLOW}/runs?per_page=50")["workflow_runs"]
    active = {r.get("display_title") for r in runs if r.get("event") == "issues" and r.get("status") in ACTIVE}
    done = []
    for issue in gh.pages(f"/issues?state=open&labels={SUBMISSION}"):
        comments = gh.pages(f"/issues/{issue['number']}/comments")
        if needs_notice(issue, comments, active, now):
            gh.must("POST", f"/issues/{issue['number']}/comments", {"body": notice()})   # W3
            done.append(issue["number"])
    print(" ".join(map(str, done)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
