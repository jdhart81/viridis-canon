"""Invariants N1 to N5 of canon_core/nodes.py (docs/nodes/README.md)."""
import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from canon_core.auto_intake import IntakeError, decide
from canon_core.nodes import LABELS, NodeError, label, load_snapshot, register, snapshot

ROOT = Path(__file__).resolve().parents[1]


def stmt(*evidence, contradicted=False):
    return {"contradicted": contradicted, "assumptions": [{"id": f"M-{i}", "evidence": e} for i, e in enumerate(evidence)]}


def index():
    premise = {"id": "M-A", "kind": "modelling", "text": "a holds", "evidence": "SUPPORTED",
               "tested_by": [{"run_dir": "runs/2026-01-02_P1", "claim_id": "C1", "plan": "PL", "empirical": "SUPPORTED"}]}
    return {
        "schema": "viridis-certified-index-v1", "proven": ["P1.X"],
        "statements": {"P1.X": {"path": "lean/X.lean", "sha256": "s", "proof": {
            "doi": "10.1/x", "run_dir": "runs/2026-01-01_P1", "candidate_sha256": "p"}}},
        "tested_claims": [{"run_dir": "runs/2026-01-02_P1", "claim_id": "C1", "doi": "10.1/t", "text": "words"}],
        "epistemic": {
            "statements": {"P1.X": {"status": "CONDITIONALLY_PROVED", "premise_contradicted": False, "premises": [premise]}},
            "plans": {"PL": {"tests": ["M-A"]}},
            "tested_claims": [{"run_dir": "runs/2026-01-02_P1", "claim_id": "C1", "date": "2026-01-02",
                               "empirical": "SUPPORTED", "preregistration": {"plan": "PL"}}]}}


class Register(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.snap, cls.reg = load_snapshot(ROOT), register(ROOT)

    def test_n1_every_proven_statement_is_in_exactly_one_place(self):
        placed = [s for d in self.reg["decision"] for s in d["statements"]]
        placed += [b["id"] for b in self.reg["building_block"]]
        placed += [w["statement"] for w in self.reg["waiting"] + self.reg["held"]]
        self.assertEqual(sorted(placed), sorted(self.snap["statements"]))
        self.assertEqual([e["id"] for e in self.reg["evidence"]], sorted(self.snap["tests"]))

    def test_every_live_kernel_is_a_decision_node(self):
        order = json.loads((ROOT / "os/core.json").read_text())["function_order"]
        self.assertEqual([d["id"] for d in self.reg["decision"]], order)

    def test_a_failed_test_shows_on_the_node_it_bears_on(self):
        nodes = {d["id"]: d for d in self.reg["decision"]}
        for test in self.reg["evidence"]:
            for fid in test["bears_on"]:
                self.assertTrue(set(test["assumptions"]) & {a["id"] for a in nodes[fid]["assumptions"]}, test["id"])
                if test["outcome"] == "CONTRADICTED":
                    self.assertEqual(nodes[fid]["assumption_label"], "ASSUMPTION_CONTRADICTED", fid)

    def test_unclear_tests_are_named_on_a_supported_node(self):
        for node in self.reg["decision"]:
            if node["unclear_tests"] and "SUPPORTED" in node["assumption_label"]:
                self.assertIn("no clear answer", node["assumption_label_text"], node["id"])

    def test_n4_no_label_claims_validation(self):
        for text in [*LABELS.values(), self.reg["boundary"]]:
            self.assertNotRegex(text.lower().replace("not field validation", ""), r"validated|field validation|certif")
        for path in ROOT.glob("research/*/function.json"):
            self.assertEqual(json.loads(path.read_text())["empirical_validation"], "NOT_VALIDATED", path)

    def test_n5_a_held_or_waiting_statement_is_never_a_node(self):
        nodes = {s for d in self.reg["decision"] for s in d["statements"]} | {b["id"] for b in self.reg["building_block"]}
        for row in self.reg["waiting"] + self.reg["held"]:
            self.assertNotIn(row["statement"], nodes)
            self.assertTrue(row["reason"])


class Labels(unittest.TestCase):
    def test_n3_order_of_labels(self):
        for want, statements in (
                ("NOT_REVIEWED", []),
                ("NOT_REVIEWED", [{"contradicted": False, "assumptions": None}]),
                ("NO_OPEN_ASSUMPTIONS", [stmt()]),
                ("UNTESTED", [stmt("UNTESTED")]),
                ("ASSUMPTIONS_SUPPORTED", [stmt("SUPPORTED"), stmt("SUPPORTED")]),
                ("PARTLY_SUPPORTED", [stmt("SUPPORTED", "UNTESTED")]),
                ("ASSUMPTION_CONTRADICTED", [stmt("SUPPORTED", "SUPPORTED", "CONTRADICTED")]),
                ("ASSUMPTION_CONTRADICTED", [stmt("UNTESTED", contradicted=True)])):
            self.assertEqual(label(statements), want)


class Snapshot(unittest.TestCase):
    def test_n2_copies_the_index_and_check_fails_when_behind(self):
        with tempfile.TemporaryDirectory() as tmp:
            idx = Path(tmp) / "certified.json"
            idx.write_text(json.dumps(index()))
            (Path(tmp) / "os").mkdir()
            run = lambda: subprocess.run([sys.executable, "-m", "canon_core", "nodes", "check", "--root", tmp,
                                          "--index", str(idx)], cwd=ROOT, capture_output=True, text=True).returncode
            self.assertEqual(run(), 1)
            from canon_core.nodes import _dump
            (Path(tmp) / "os/evidence.json").write_text(_dump(snapshot(index())))
            self.assertEqual(run(), 0)
            changed = index()
            changed["epistemic"]["statements"]["P1.X"]["premises"][0]["evidence"] = "CONTRADICTED"
            idx.write_text(json.dumps(changed))
            self.assertEqual(run(), 1)

    def test_a_test_carries_its_assumption_and_its_words(self):
        test = snapshot(index())["tests"]["2026-01-02_P1.C1"]
        self.assertEqual((test["assumptions"], test["claim"], test["registered_before_the_data"]), (["M-A"], "words", True))

    def test_a_review_still_under_way_reads_not_reviewed(self):
        """From 2 January 2027: this word stopped the nightly refresh two nights running."""
        data = index()
        data["epistemic"]["statements"]["P1.X"]["premises"] = "UNCLASSIFIED"
        rec = snapshot(data)["statements"]["P1.X"]
        self.assertIsNone(rec["assumptions"])
        self.assertEqual(label([rec]), "NOT_REVIEWED")

    def test_any_other_word_for_premises_stops_the_refresh(self):
        data = index()
        data["epistemic"]["statements"]["P1.X"]["premises"] = "NONE"
        with self.assertRaises(NodeError):
            snapshot(data)

    def test_an_unknown_outcome_stops_the_refresh(self):
        bad = copy.deepcopy(index())
        bad["epistemic"]["tested_claims"][0]["empirical"] = "GREAT"
        with self.assertRaises(NodeError):
            snapshot(bad)


class Recertifies(unittest.TestCase):
    def test_only_a_recert_may_name_an_existing_kernel(self):
        idx = {"statements": {"P0.New": {"sha256": "x"}}}
        for klass, fid in (("C", "tempo"), ("RECERT", "no-such-kernel")):
            with self.assertRaises(IntakeError):
                decide(ROOT, idx, "P0.New", klass, "a reason long enough", recertifies=fid)


if __name__ == "__main__":
    unittest.main()
