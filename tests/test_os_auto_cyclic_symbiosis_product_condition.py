"""Conformance of cyclic-symbiosis-product-condition with viridis-research P3.CyclicSymbiosis.

Entered by auto-intake (docs/auto_intake/README.md). The exact values are the Lean sanity
examples in the sealed statement; the generic checks replay every statement part.
"""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from canon_core.auto_intake import _load_runner, conformance_problems  # noqa: E402
from canon_core.function_schema import load_runtime  # noqa: E402

PACKAGE = ROOT / "research" / "cyclic-symbiosis-product-condition"
C3 = [1, 1, 1]
V3 = [4, 0.5, 1]


class CyclicSymbiosisConformance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.kernel = staticmethod(_load_runner(PACKAGE, ROOT))
        cls.V = load_runtime(ROOT)

    def test_every_statement_part_holds(self):
        self.assertEqual(conformance_problems(ROOT, PACKAGE), [])

    def test_lean_three_partner_witness(self):
        out = self.kernel({"costs": C3, "values": V3})
        self.assertEqual((out["cost_product"], out["value_product"]), (1.0, 2.0))
        self.assertTrue(out["product_condition"])
        self.assertTrue(out["beneficial_flow_exists"])
        self.assertTrue(all(x > 0 for x in out["witness_flow"]))
        self.assertTrue(all(n > 0 for n in out["witness_nets"]))

    def test_reported_witness_survives_rounding(self):
        # Review finding on PR 224: near equality, rounding to floats could erase a partner's
        # benefit while the reported nets still described the unrounded flow. A reported witness
        # must be strictly beneficial when submitted back exactly as returned.
        cases = [
            ([1, 1], [1, 1.0000000000000002]),
            ([1, 1, 1], [1, 1, 1.0000000000000002]),
            (C3, V3),
            ([2, 3, 5, 7], [3, 4, 6, 8]),
            ([0.1, 0.2], [0.3, 0.7]),
        ]
        for costs, values in cases:
            with self.subTest(costs=costs, values=values):
                out = self.kernel({"costs": costs, "values": values})
                self.assertTrue(out["beneficial_flow_exists"])
                if out["witness_flow"] is None:
                    self.assertIsNone(out["witness_nets"])
                    continue
                self.assertTrue(all(n > 0 for n in out["witness_nets"]))
                back = self.kernel({"costs": costs, "values": values, "flow": out["witness_flow"]})
                self.assertTrue(back["proposed_flow_beneficial"])
                self.assertEqual(back["proposed_nets"], out["witness_nets"])

    def test_lean_flow_must_be_tuned(self):
        uniform = self.kernel({"costs": C3, "values": V3, "flow": [1, 1, 1]})
        self.assertEqual(uniform["proposed_nets"][1], -0.5)
        self.assertFalse(uniform["proposed_flow_beneficial"])
        tuned = self.kernel({"costs": C3, "values": V3, "flow": [1, 9 / 20, 2 / 5]})
        self.assertTrue(tuned["proposed_flow_beneficial"])
        for got, want in zip(tuned["proposed_nets"], [3 / 5, 1 / 20, 1 / 20]):
            self.assertAlmostEqual(got, want, places=12)

    def test_lean_negative_controls(self):
        out = self.kernel({"costs": [2, 2, 2], "values": [1, 1, 1], "flow": [1, 1, 1]})
        self.assertFalse(out["product_condition"])
        self.assertEqual(out["proposed_nets"], [-1.0, -1.0, -1.0])
        self.assertIsNone(out["witness_flow"])
        equal = self.kernel({"costs": [1, 1], "values": [1, 1]})
        self.assertFalse(equal["product_condition"])
        self.assertFalse(equal["beneficial_flow_exists"])

    def test_two_partners_match_reciprocity_corridor(self):
        out = self.kernel({"costs": [1, 1], "values": [4, 4], "flow": [5, 5]})
        self.assertTrue(out["product_condition"])
        self.assertEqual(out["proposed_nets"], [15.0, 15.0])
        self.assertFalse(self.kernel({"costs": [3, 2], "values": [1, 5]})["product_condition"])

    def test_inputs_outside_the_hypotheses_are_refused(self):
        for bad in (
            {"costs": [1], "values": [2]},
            {"costs": [0, 1], "values": [1, 1]},
            {"costs": [1, 1], "values": [1, -1]},
            {"costs": [1, 1, 1], "values": [1, 1]},
            {"costs": [1, True], "values": [1, 1]},
            {"costs": [1, 1], "values": [1, 1], "flow": [1]},
            {"costs": [1, 1], "values": [1, 1], "flow": [1, "x"]},
        ):
            with self.assertRaises(self.V.InputError):
                self.kernel(bad)

    def test_manifest_binds_the_sealed_statement(self):
        manifest = json.loads((PACKAGE / "function.json").read_text(encoding="utf-8"))
        prov = manifest["provenance"]
        self.assertEqual(prov["research_statement"], "P3.CyclicSymbiosis")
        self.assertEqual(prov["statement_sha256"], "a6825700fb4c21d12ba330c739d321dd105da3b21c394338cda11ef5a67667c4")
        self.assertEqual(prov["candidate_sha256"], "1ca1065a18f2125164357eee756b3c48626dd7188a58baf22606466da8f57903")


if __name__ == "__main__":
    unittest.main()
