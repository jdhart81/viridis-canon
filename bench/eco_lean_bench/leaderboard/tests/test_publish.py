"""L8 (3 runs per issue) and the data branch, against an in-memory stand-in for the GitHub API."""
from __future__ import annotations

import base64
import hashlib
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from test_entry_and_board import RUN, URL, intake, results

import publish
from _common import FINDINGS_URL, LIMIT_MARK, STARTED_MARK


class FakeGitHub:
    """Just the endpoints publish.py uses."""

    def __init__(self):
        self.comments: dict[int, list[dict]] = {}
        self.labels: set[str] = {"bug"}
        self.issue_labels: dict[int, set[str]] = {}
        self.objects: dict[str, dict] = {}
        self.refs: dict[str, str] = {}
        self.token, self.repo = "t", "jdhart81/viridis-canon"

    def _sha(self, obj) -> str:
        s = hashlib.sha1(json.dumps(obj, sort_keys=True).encode()).hexdigest()
        self.objects[s] = obj
        return s

    def req(self, method, path, body=None, ok=(200, 201, 204)):
        p = path.split("?")[0]
        if method == "GET" and p.startswith("/labels/"):
            return (200, {}) if p[8:] in self.labels else (404, {})
        if method == "POST" and p == "/labels":
            self.labels.add(body["name"])
            return 201, {}
        if p.startswith("/issues/") and p.endswith("/comments"):
            n = int(p.split("/")[2])
            if method == "POST":
                self.comments.setdefault(n, []).append({"user": {"login": "github-actions[bot]"}, "body": body["body"]})
                return 201, {}
            page = int(path.split("&page=")[1]) if "&page=" in path else 1
            return 200, self.comments.get(n, [])[(page - 1) * 100: page * 100]
        if p.startswith("/issues/") and "/labels" in p:
            n = int(p.split("/")[2])
            if method == "POST":
                self.issue_labels.setdefault(n, set()).update(body["labels"])
            else:
                self.issue_labels.setdefault(n, set()).discard(p.rsplit("/", 1)[1])
            return 200, {}
        if p == "/issues":
            lab = path.split("labels=")[1].split("&")[0]
            return 200, [{"number": n} for n, ls in self.issue_labels.items() if lab in ls]
        if p.startswith("/git/ref/heads/"):
            name = p[len("/git/ref/heads/"):]
            return (200, {"object": {"sha": self.refs[name]}}) if name in self.refs else (404, {})
        if method == "GET" and p.startswith("/git/commits/"):
            return 200, self.objects[p.rsplit("/", 1)[1]]
        if method == "GET" and p.startswith("/git/trees/"):
            t = self.objects[p.rsplit("/", 1)[1]]
            return 200, {"tree": [{"path": k, "type": "blob", "sha": v} for k, v in t["files"].items()]}
        if method == "GET" and p.startswith("/git/blobs/"):
            return 200, {"content": base64.b64encode(self.objects[p.rsplit("/", 1)[1]]["blob"].encode()).decode()}
        if method == "POST" and p == "/git/trees":
            files = dict(self.objects[body["base_tree"]]["files"]) if "base_tree" in body else {}
            for e in body["tree"]:
                if e.get("sha", "x") is None:
                    files.pop(e["path"], None)
                else:
                    files[e["path"]] = self._sha({"blob": e["content"]})
            return 201, {"sha": self._sha({"files": files})}
        if method == "POST" and p == "/git/commits":
            return 201, {"sha": self._sha({"tree": {"sha": body["tree"]}, "parents": body["parents"],
                                           "message": body["message"]})}
        if method == "POST" and p == "/git/refs":
            self.refs[body["ref"].split("/")[-1]] = body["sha"]
            return 201, {}
        if method == "PATCH" and p.startswith("/git/refs/heads/"):
            self.refs[p.rsplit("/", 1)[1]] = body["sha"]
            return 200, {}
        raise AssertionError(f"unexpected {method} {path}")

    must = publish.GitHub.must
    pages = publish.GitHub.pages

    def branch_files(self, name="leaderboard") -> dict[str, str]:
        tree = self.objects[self.objects[self.refs[name]]["tree"]["sha"]]["files"]
        return {k: self.objects[v]["blob"] for k, v in tree.items()}


def event(action="opened", n=42):
    return {"action": action, "issue": {"number": n}}


class Started(unittest.TestCase):
    def test_three_runs_then_one_limit_notice(self):
        gh = FakeGitHub()
        self.assertEqual([publish.cmd_started(gh, event("edited")) for _ in range(5)], [True, True, True, False, False])
        bodies = [c["body"] for c in gh.comments[42]]
        self.assertEqual(sum(STARTED_MARK in b for b in bodies), 3)
        self.assertEqual(sum(LIMIT_MARK in b for b in bodies), 1)
        self.assertIn("attempt 3 of 3", bodies[2])
        self.assertTrue(all(FINDINGS_URL in b for b in bodies))

    def test_creation_label_event_does_not_score_twice(self):
        gh = FakeGitHub()
        self.assertTrue(publish.cmd_started(gh, event("opened")))
        self.assertFalse(publish.cmd_started(gh, event("labeled")))
        gh2 = FakeGitHub()                       # labeled alone (a maintainer added the label later) scores
        self.assertTrue(publish.cmd_started(gh2, event("labeled")))


class Publish(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.env = mock.patch.dict(os.environ, {"GITHUB_RUN_ID": RUN, "GITHUB_REPOSITORY": "jdhart81/viridis-canon",
                                                "GITHUB_SERVER_URL": "https://github.com", "ELB_SCORING": "true"})
        self.env.start()
        self.addCleanup(self.env.stop)
        self.version = mock.patch.object(publish._hf, "current_version", return_value="0.18.0")
        self.listed = mock.patch.object(publish._hf, "benchmark_listed", return_value=False)
        self.version.start()
        self.listed.start()
        self.addCleanup(self.version.stop)
        self.addCleanup(self.listed.stop)
        # Offline by default: no task lists, so no credit record and no open-targets list (B4 keeps the board).
        for name in ("resolve", "task_targets"):
            m = mock.patch.object(publish._hf, name, side_effect=OSError("offline in tests"))
            m.start()
            self.addCleanup(m.stop)
        m = mock.patch.object(publish._hf, "changelog", return_value="")
        m.start()
        self.addCleanup(m.stop)

    def artifacts(self, rec, res):
        d = self.tmp / "a"
        (d / "elb-intake").mkdir(parents=True, exist_ok=True)
        (d / "elb-intake" / "intake.json").write_text(json.dumps(rec))
        for i, r in enumerate(res):
            (d / f"elb-pin-{i}").mkdir(exist_ok=True)
            (d / f"elb-pin-{i}" / f"pin-result-{i}.json").write_text(json.dumps(r))
        return d

    def test_verified_then_withdrawn(self):
        gh = FakeGitHub()
        publish.cmd_publish(gh, event(), self.artifacts(intake(), results()), "2026-12-13T10:00:00Z")
        files = gh.branch_files()
        self.assertEqual(set(files), {"entries/42.json", "leaderboard.json", "LEADERBOARD.md"})
        self.assertEqual(gh.objects[gh.refs["leaderboard"]]["parents"], [])      # orphan, data only
        board = json.loads(files["leaderboard.json"])
        self.assertEqual([(r["issue"], r["rank"]) for r in board["entries"]], [(42, 1)])
        self.assertIn("elb-verified", gh.issue_labels[42])
        self.assertTrue({"elb-submission", "elb-verified", "elb-rejected", "elb-withdrawn", "contact-ok"} <= gh.labels)
        self.assertIn("Verified", gh.comments[42][-1]["body"])

        gh.issue_labels[42].add("elb-withdrawn")
        with mock.patch.dict(os.environ, {"ELB_SCORING": ""}):
            publish.cmd_publish(gh, event("labeled"), self.tmp / "none", "2026-12-14T10:00:00Z")
        files = gh.branch_files()
        self.assertNotIn("entries/42.json", files)
        self.assertEqual(json.loads(files["leaderboard.json"])["entries"], [])
        self.assertIn("No entries yet", files["LEADERBOARD.md"])

    def test_forged_results_are_not_listed(self):
        gh = FakeGitHub()
        publish.cmd_publish(gh, event(), self.artifacts(intake(), results(run="1")), "2026-12-13T10:00:00Z")
        self.assertNotIn("entries/42.json", gh.branch_files())
        self.assertIn("did not finish", gh.comments[42][-1]["body"])

    def test_rejection_comment_and_labels(self):
        gh = FakeGitHub()
        rec = {"status": "rejected", "reasons": ["default/ELB-1.lean: uses `#eval` (line 3)"],
               "submission": {"issue": 42, "contact_ok": True}}
        publish.cmd_publish(gh, event(), self.artifacts(rec, []), "2026-12-13T10:00:00Z")
        self.assertIn("Not scored", gh.comments[42][-1]["body"])
        self.assertIn("#eval", gh.comments[42][-1]["body"].replace("\\", ""))
        self.assertIn("elb-rejected", gh.issue_labels[42])
        self.assertIn("contact-ok", gh.issue_labels[42])

    def test_intake_for_another_issue_is_refused(self):
        gh = FakeGitHub()
        with self.assertRaises(SystemExit):
            publish.cmd_publish(gh, event(n=7), self.artifacts(intake(), results()), "2026-12-13T10:00:00Z")


if __name__ == "__main__":
    unittest.main()


class BenchUpdate(Publish):
    """A new bench version on the Hub re-marks existing rows as older on the next run (no re-scoring)."""

    def test_new_hub_version_marks_rows_older(self):
        gh = FakeGitHub()
        publish.cmd_publish(gh, event(), self.artifacts(intake(), results()), "2026-12-13T10:00:00Z")
        with mock.patch.object(publish._hf, "current_version", return_value="0.19.0"), \
                mock.patch.dict(os.environ, {"ELB_SCORING": ""}):
            publish.cmd_publish(gh, {}, self.tmp / "none", "2026-12-20T10:00:00Z")
        board = json.loads(gh.branch_files()["leaderboard.json"])
        self.assertEqual(board["latest_bench_version"], "0.19.0")
        self.assertEqual([(r["issue"], r["rank"], r["latest_version"]) for r in board["entries"]], [(42, None, False)])
        self.assertIn("(older version)", gh.branch_files()["LEADERBOARD.md"])

    def test_hub_unreachable_falls_back_to_the_plan(self):
        gh = FakeGitHub()
        with mock.patch.object(publish._hf, "current_version", return_value=""):
            publish.cmd_publish(gh, event(), self.artifacts(intake(), results()), "2026-12-13T10:00:00Z")
        board = json.loads(gh.branch_files()["leaderboard.json"])
        self.assertEqual((board["latest_bench_version"], board["entries"][0]["rank"]), ("0.18.0", 1))
