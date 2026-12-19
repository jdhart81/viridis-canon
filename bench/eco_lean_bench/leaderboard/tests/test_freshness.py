"""freshness.py F1-F2 and its workflow."""
from __future__ import annotations

import re
import unittest

from _helpers import LB, ROOT  # noqa: F401

import freshness

WF = ROOT / ".github" / "workflows" / "eco-lean-bench-freshness.yml"
LEADERBOARD_WF = ROOT / ".github" / "workflows" / "eco-lean-bench-leaderboard.yml"


class Verdict(unittest.TestCase):
    def test_f1(self):
        self.assertEqual(freshness.verdict("0.24.0", "0.24.0"), "fresh")
        self.assertEqual(freshness.verdict("0.24.0", "0.20.0"), "stale")
        self.assertEqual(freshness.verdict("0.24.0", None), "stale")
        self.assertEqual(freshness.verdict("", "0.20.0"), "fresh")      # unknown dataset version starts nothing
        self.assertEqual(freshness.verdict("", None), "fresh")

    def test_unreadable_board_is_none(self):
        self.assertIsNone(freshness.board_version("http://127.0.0.1:9/open_targets.json", timeout=2))

    def test_retries_return_first_value(self):
        calls = iter(["", "", "0.24.0"])
        self.assertEqual(freshness.read_with_retries(lambda: next(calls), tries=3, wait=0), "0.24.0")
        self.assertIsNone(freshness.read_with_retries(lambda: "", tries=2, wait=0))


class Workflow(unittest.TestCase):
    def setUp(self):
        self.text = WF.read_text(encoding="utf-8")

    def test_f2_least_privilege(self):
        self.assertIn("permissions: {}", self.text)
        self.assertIn("      contents: read\n      actions: write\n", self.text)
        self.assertNotIn("contents: write", self.text)
        self.assertNotIn("issues: write", self.text)
        self.assertIn("persist-credentials: false", self.text)
        self.assertNotIn("secrets.", self.text)
        for ref in re.findall(r"uses: (\S+)", self.text):
            self.assertRegex(ref, r"^[\w.-]+/[\w.-]+@[0-9a-f]{40}$")

    def test_only_starts_the_existing_rerender(self):
        self.assertIn("if: steps.fresh.outputs.state == 'stale'", self.text)
        self.assertIn("gh workflow run eco-lean-bench-leaderboard.yml", self.text)
        for word in ("elan", "lake", "score", "intake.py", "publish.py"):
            self.assertNotIn(word, self.text.split("jobs:", 1)[1].replace("scores nothing", ""))
        self.assertIn("workflow_dispatch: {}", LEADERBOARD_WF.read_text(encoding="utf-8"))
        self.assertNotIn("schedule", LEADERBOARD_WF.read_text(encoding="utf-8"))   # L8 unchanged

    def test_runs_after_the_bench_releases(self):
        self.assertEqual(re.findall(r'cron: "([^"]+)"', self.text), ["17 0 * * *", "17 12 * * *"])


if __name__ == "__main__":
    unittest.main()
