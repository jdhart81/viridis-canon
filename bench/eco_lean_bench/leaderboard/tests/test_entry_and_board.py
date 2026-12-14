"""L1, L2, L11 and the board's ranking and escaping."""
from __future__ import annotations

import copy
import json
import unittest

from _helpers import TASK  # noqa: F401  (puts the scripts on sys.path)

import build_entry
import comments
import render
from _common import FINDINGS_URL

H = "ab" * 32
SHA = "c" * 40
RUN = "123456"
URL = "https://github.com/jdhart81/viridis-canon/actions/runs/123456"
PIN_A = {"toolchain": "leanprover/lean4:v4.28.0", "mathlib_rev": "8" * 40}
PIN_B = {"toolchain": "leanprover/lean4:v4.24.0", "mathlib_rev": "f" * 40}


def intake(cutoff="2026-07") -> dict:
    tasks = {"frozen": {"ELB-1": {**PIN_A, "target_count": 3, "depth": "substantial", "public_since": "2026-06-30"},
                        "ELB-2": {**PIN_A, "target_count": 2, "depth": "elementary", "public_since": "2026-08-02"}},
             "extracted": {"ELB-X-A": {**PIN_B, "target_count": 4, "depth": "substantial", "public_since": "2026-09-01"}}}
    return {"status": "ok", "mode": "issue",
            "submission": {"issue": 42, "issue_url": "https://github.com/jdhart81/viridis-canon/issues/42",
                           "system": "Prover-X", "model_link": "https://example.org", "affiliation": "Lab",
                           "submitter_type": "university lab", "training_cutoff": cutoff, "k": 8,
                           "paper_link": "", "dataset_revision": "main"},
             "archive": {"archives": {"frozen": {"sha256": H}, "extracted": {"sha256": H}}},
             "plan": {"dataset_commit": SHA, "bench_version": "0.18.0", "scorer_sha256": H,
                      "tasks_sha256": {"frozen": H, "extracted": H}, "tasks": tasks,
                      "files": {"frozen": ["ELB-1.lean", "ELB-2.lean"], "extracted": ["ELB-X-A.lean"]},
                      "pins": [{**PIN_A, "label": "a"}, {**PIN_B, "label": "b"}]}}


def result(pin, cfg, rows, run=RUN, authoritative=True, mode="kernel") -> dict:
    return {"schema": "eco-lean-bench-pin-result/1", "pin": pin, "workflow_run_id": run, "workflow_run_url": URL,
            "dataset_commit": SHA, "bench_version": "0.18.0", "scorer_sha256": H, "network_cut": True, "errors": [],
            "configs": {cfg: {"mode": mode, "authoritative": authoritative, "bench_version": "0.18.0",
                              "tasks_sha256": H, "solved": sum(r["solved"] for r in rows), "tasks": rows}}}


def results(**kw):
    return [result(PIN_A, "frozen", [{"task_id": "ELB-1", "solved": 2, "targets": 3},
                                     {"task_id": "ELB-2", "solved": 2, "targets": 2}], **kw),
            result(PIN_B, "extracted", [{"task_id": "ELB-X-A", "solved": 1, "targets": 4}], **kw)]


def entry(**kw) -> dict:
    return build_entry.build(intake(), results(), RUN, URL, "2026-12-13", **kw)


class Entry(unittest.TestCase):
    def test_merge_and_cutoff(self):
        e = entry()
        self.assertEqual((e["configs"]["frozen"]["solved"], e["configs"]["frozen"]["total"]), (4, 5))
        self.assertEqual(e["configs"]["extracted"]["solved"], 1)
        self.assertEqual(e["configs"]["frozen"]["by_depth"]["substantial"], {"solved": 2, "total": 3})
        self.assertEqual(e["solved_after_cutoff"], {"solved": 3, "total": 6})   # ELB-2 and ELB-X-A
        e2 = build_entry.build(intake("unknown"), results(), RUN, URL, "2026-12-13")
        self.assertIsNone(e2["solved_after_cutoff"])

    def test_refuses_results_not_from_this_run(self):
        """L1"""
        with self.assertRaises(build_entry.EntryError):
            build_entry.build(intake(), results(run="999"), RUN, URL, "2026-12-13")
        with self.assertRaises(build_entry.EntryError):
            build_entry.build(intake(), results(run=""), "", URL, "2026-12-13")

    def test_refuses_non_authoritative(self):
        """L1: a submitted precheck or dry run never becomes an entry."""
        for kw in (dict(authoritative=False), dict(mode="precheck"), dict(mode="kernel (dry run)")):
            with self.subTest(kw=kw):
                with self.assertRaises(build_entry.EntryError):
                    build_entry.build(intake(), results(**kw), RUN, URL, "2026-12-13")

    def test_refuses_missing_pin_or_other_dataset(self):
        with self.assertRaises(build_entry.EntryError):
            build_entry.build(intake(), results()[:1], RUN, URL, "2026-12-13")
        bad = results()
        bad[0]["dataset_commit"] = "d" * 40
        with self.assertRaises(build_entry.EntryError):
            build_entry.build(intake(), bad, RUN, URL, "2026-12-13")
        rej = intake()
        rej["status"] = "rejected"
        with self.assertRaises(build_entry.EntryError):
            build_entry.build(rej, results(), RUN, URL, "2026-12-13")

    def test_provenance_fields(self):
        """L2: every field is recorded, and check_entry refuses an entry without any of them."""
        e = entry()
        for k in ("dataset_commit", "bench_version", "tasks_sha256", "archive_sha256", "scorer_sha256",
                  "workflow_run_url", "issue", "date"):
            self.assertTrue(e[k] or e[k] == 0, k)
        self.assertEqual(set(e["tasks_sha256"]), {"frozen", "extracted"})
        self.assertEqual(set(e["archive_sha256"]), {"frozen", "extracted"})
        build_entry.check_entry(e)
        for k in build_entry.REQUIRED:
            with self.subTest(drop=k):
                bad = copy.deepcopy(e)
                del bad[k]
                with self.assertRaises(build_entry.EntryError):
                    build_entry.check_entry(bad)
        bad = copy.deepcopy(e)
        bad["archive_sha256"]["extracted"] = ""
        with self.assertRaises(build_entry.EntryError):
            build_entry.check_entry(bad)


def variant(issue, frozen, extracted, date, version="0.18.0", system="S") -> dict:
    e = copy.deepcopy(entry())
    e.update(issue=issue, date=date, bench_version=version, system=system,
             issue_url=f"https://github.com/jdhart81/viridis-canon/issues/{issue}")
    e["configs"]["frozen"]["solved"] = frozen
    if extracted is None:
        del e["configs"]["extracted"]
        del e["archive_sha256"]["extracted"]
    else:
        e["configs"]["extracted"]["solved"] = extracted
    return e


class Board(unittest.TestCase):
    def test_ranking_and_older_versions(self):
        es = [variant(1, 3, 0, "2026-12-01"), variant(2, 4, None, "2026-12-05"), variant(3, 3, 1, "2026-12-03"),
              variant(4, 3, 1, "2026-12-02"), variant(5, 5, 4, "2026-11-01", version="0.17.0")]
        b = render.build_board(es, set(), "0.18.0")
        self.assertEqual([r["issue"] for r in b["entries"]], [2, 4, 3, 1, 5])
        self.assertEqual([r["rank"] for r in b["entries"]], [1, 2, 3, 4, None])
        self.assertFalse(b["entries"][-1]["latest_version"])
        self.assertIn("(older version)", render.markdown(b))

    def test_withdrawn_and_invalid_entries_are_dropped(self):
        bad = variant(7, 9, 9, "2026-12-01")
        del bad["scorer_sha256"]
        b = render.build_board([variant(1, 3, 0, "2026-12-01"), variant(2, 4, 0, "2026-12-01"), bad], {2})
        self.assertEqual([r["issue"] for r in b["entries"]], [1])

    def test_submitter_text_is_escaped(self):
        e = variant(1, 3, 0, "2026-12-01", system="| <script>alert(1)</script> [x](javascript:y) **b**")
        e["affiliation"] = "`code` | pipe"
        md = render.markdown(render.build_board([e]))
        row = [l for l in md.splitlines() if l.startswith("| 1 |")][0]
        self.assertNotIn("<script>", row)
        self.assertNotIn("](javascript", row)
        self.assertEqual(row.count(" | "), 10)       # 11 columns, no cell broken by a pipe

    def test_empty_board(self):
        md = render.markdown(render.build_board([]))
        self.assertIn("No entries yet", md)
        self.assertIn("issues/new?template=eco-lean-bench-submission.yml", md)


class HuggingFace(unittest.TestCase):
    """Community Evals: a ready-made `.eval_results` file for submitters whose model is on the Hub."""

    def hf_entry(self, link="https://huggingface.co/acme/prover-7b"):
        e = entry()
        e["model_link"] = link
        return e

    def test_eval_results_yaml(self):
        y = comments.eval_results_yaml(self.hf_entry())
        self.assertIn("    id: viridis-research/eco-lean-bench\n    task_id: frozen\n", y)
        self.assertIn("  value: 80.0\n", y)                     # 4/5
        self.assertIn("    task_id: extracted\n", y)
        self.assertIn("  value: 25.0\n", y)                     # 1/4
        self.assertIn(f"    revision: {SHA}\n", y)
        self.assertIn("    url: https://github.com/jdhart81/viridis-canon/issues/42\n", y)
        self.assertIn("    name: Eco-Lean Bench verified run\n", y)
        self.assertIn('  notes: "pass@k=8, Lean kernel + axiom audit, scored on v0.18.0"\n', y)
        self.assertEqual(y.count("- dataset:"), 2)

    def test_snippet_in_every_verified_comment(self):
        """B6: every verified result offers the file; the submitter opens the PR on their own model repo."""
        for link in ("https://huggingface.co/acme/prover-7b", "https://example.org", "https://huggingface.co/datasets/a/b"):
            for listed in (True, False):
                body = comments.result(self.hf_entry(link), hf_listed=listed)
                self.assertIn(".eval_results/eco-lean-bench.yaml", body)
                self.assertIn("on your own model repo; this workflow never writes to any other repository", body)
                self.assertEqual("once it lists Eco-Lean Bench as a benchmark" in body, not listed)
        self.assertIn("[acme/prover-7b](https://huggingface.co/acme/prover-7b)",
                      comments.result(self.hf_entry(), hf_listed=True))
        self.assertNotIn("](https://huggingface.co/datasets/a/b)", comments.result(
            self.hf_entry("https://huggingface.co/datasets/a/b"), hf_listed=True).split("```yaml")[0].split(
            "Show this score")[1].split("\n")[0])


class Links(unittest.TestCase):
    """L11: every bot comment and both board views link the findings page."""

    def test_comments(self):
        e = entry()
        bodies = [comments.started(1, URL), comments.limit_reached(), comments.rejected(["x"], URL),
                  comments.failed("timeout", URL), comments.result(e)]
        self.assertEqual(len(bodies), len(comments.ALL))
        for b in bodies:
            self.assertIn(FINDINGS_URL, b)
        self.assertEqual(FINDINGS_URL, "https://viridisconservation.com/findings?utm_source=github"
                                       "&utm_medium=leaderboard&utm_campaign=eco-lean-bench")

    def test_board_views(self):
        for es in ([], [entry()]):
            b = render.build_board(es)
            self.assertEqual(b["findings_url"], FINDINGS_URL)
            self.assertIn(FINDINGS_URL, render.markdown(b))
            self.assertIn(FINDINGS_URL, json.dumps(b))


if __name__ == "__main__":
    unittest.main()
