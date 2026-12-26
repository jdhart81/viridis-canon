"""waiting.py W1-W3 and its workflow."""
from __future__ import annotations

import datetime as dt
import unittest

from _helpers import LB, ROOT  # noqa: F401

import waiting
from _common import MAX_ATTEMPTS, STARTED_MARK, WAITING_MARK

WF = ROOT / ".github" / "workflows" / "eco-lean-bench-waiting.yml"
NOW = dt.datetime(2026, 12, 20, 12, 0, tzinfo=dt.timezone.utc)


def issue(labels=("sub",), minutes_ago=120, state="open", title="[ELB submission] X", **extra):
    names = {"sub": waiting.SUBMISSION, "ver": waiting.VERIFIED, "wd": waiting.WITHDRAWN}
    t = (NOW - dt.timedelta(minutes=minutes_ago)).strftime("%Y-%m-%dT%H:%M:%SZ")
    return {"number": 7, "state": state, "title": title, "created_at": t, "updated_at": t,
            "labels": [{"name": names.get(l, l)} for l in labels], **extra}


def bot(body):
    return {"user": {"login": waiting.BOT}, "body": body}


class Notice(unittest.TestCase):
    def test_w1_dropped_submission_gets_the_notice(self):
        self.assertTrue(waiting.needs_notice(issue(), [], set(), NOW))
        human = {"user": {"login": "someone"}, "body": STARTED_MARK + " pasted by a person"}
        self.assertTrue(waiting.needs_notice(issue(), [human], set(), NOW))      # only the workflow's marks count

    def test_w1_every_other_case_is_left_alone(self):
        cases = {
            "closed": (issue(state="closed"), [], set()),
            "not a submission": (issue(labels=("bug",)), [], set()),
            "verified": (issue(labels=("sub", "ver")), [], set()),
            "withdrawn": (issue(labels=("sub", "wd")), [], set()),
            "too recent": (issue(minutes_ago=waiting.WAIT_MINUTES - 1), [], set()),
            "a run started": (issue(), [bot(STARTED_MARK + " started")], set()),
            "run still in line": (issue(), [], {"[ELB submission] X"}),
            "pull request": (issue(pull_request={}), [], set()),
        }
        for name, (i, c, a) in cases.items():
            with self.subTest(name):
                self.assertFalse(waiting.needs_notice(i, c, a, NOW))

    def test_w2_one_notice_only(self):
        self.assertFalse(waiting.needs_notice(issue(), [bot(waiting.notice())], set(), NOW))

    def test_w3_notice_text(self):
        n = waiting.notice()
        self.assertTrue(n.startswith(WAITING_MARK))
        self.assertIn("edit this issue", n)
        self.assertIn(f"None of your {MAX_ATTEMPTS} scoring runs has been used", n)


class Workflow(unittest.TestCase):
    def test_w3_least_privilege_and_schedule(self):
        t = WF.read_text(encoding="utf-8")
        self.assertIn("permissions: {}", t)
        self.assertIn("      issues: write\n      actions: read\n", t)
        self.assertNotIn("contents: write", t)
        self.assertNotIn("pull_request", t)
        self.assertIn("schedule:", t)
        self.assertIn("python3 -I bench/eco_lean_bench/leaderboard/waiting.py", t)
        self.assertIn("persist-credentials: false", t)


if __name__ == "__main__":
    unittest.main()
