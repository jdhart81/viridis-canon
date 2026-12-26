"""Conformance of nitrogen-carbon-ceiling with viridis-research P12.StoichiometricCeiling.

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

PACKAGE = ROOT / "research" / "nitrogen-carbon-ceiling"
WORKED = {"cn_ratio": 30, "nitrogen": 2, "carbon_potential": 100, "added_nitrogen": 1}


class StoichiometricCeilingConformance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.kernel = staticmethod(_load_runner(PACKAGE, ROOT))
        cls.V = load_runtime(ROOT)

    def test_every_statement_part_holds(self):
        self.assertEqual(conformance_problems(ROOT, PACKAGE), [])

    def test_lean_witness_nitrogen_limited(self):
        out = self.kernel(dict(WORKED))
        self.assertEqual((out["carbon_gain"], out["carbon_gain_with_added"]), (60.0, 90.0))
        self.assertEqual((out["added_carbon"], out["added_carbon_bound"]), (30.0, 30.0))
        self.assertTrue(out["nitrogen_limited"])
        self.assertFalse(out["saturated"])

    def test_lean_witness_capped(self):
        out = self.kernel({**WORKED, "added_nitrogen": 3})
        self.assertEqual(out["carbon_gain_with_added"], 100.0)
        self.assertEqual((out["added_carbon"], out["added_carbon_bound"]), (40.0, 90.0))
        self.assertFalse(out["nitrogen_limited"])

    def test_lean_witness_saturated(self):
        out = self.kernel({**WORKED, "nitrogen": 4})
        self.assertTrue(out["saturated"])
        self.assertEqual((out["carbon_gain"], out["carbon_gain_with_added"]), (100.0, 100.0))
        self.assertEqual(out["added_carbon"], 0.0)

    def test_inputs_outside_the_statement_are_refused(self):
        for bad in (
            {**WORKED, "added_nitrogen": -1},
            {**WORKED, "cn_ratio": 0},
            {**WORKED, "nitrogen": -1},
            {**WORKED, "carbon_potential": -5},
            {**WORKED, "nitrogen": "2"},
            {**WORKED, "nitrogen": True},
            {**WORKED, "carbon_potential": float("nan")},
            {k: v for k, v in WORKED.items() if k != "added_nitrogen"},
        ):
            with self.assertRaises(self.V.InputError):
                self.kernel(bad)

    def test_manifest_binds_the_sealed_statement(self):
        manifest = json.loads((PACKAGE / "function.json").read_text(encoding="utf-8"))
        prov = manifest["provenance"]
        self.assertEqual(prov["research_statement"], "P12.StoichiometricCeiling")
        self.assertEqual(prov["statement_sha256"], "9568fea86f0864df3d97287d12d42110631ca8da78b9f67c1595dbed4cc07197")
        self.assertEqual(prov["candidate_sha256"], "f1c20b7fbeb6e8bff9497066051bc6a037d747f50373299251158fcbe385ba0d")
        self.assertEqual(prov["epistemic"]["status"], "CONDITIONALLY_PROVED")
        self.assertFalse(prov["epistemic"]["promote"])


if __name__ == "__main__":
    unittest.main()
