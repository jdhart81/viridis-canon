"""Conformance of forest-pool-carbon-nitrogen with viridis-research P12.PoolStoichiometry.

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

PACKAGE = ROOT / "research" / "forest-pool-carbon-nitrogen"
WORKED = {"nitrogen": [1, 10], "cn_ratios": [300, 12], "from_pool": 1, "to_pool": 0, "transfer_amount": 0.1}


class PoolStoichiometryConformance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.kernel = staticmethod(_load_runner(PACKAGE, ROOT))
        cls.V = load_runtime(ROOT)

    def test_every_statement_part_holds(self):
        self.assertEqual(conformance_problems(ROOT, PACKAGE), [])

    def test_lean_witness_carbon_held(self):
        out = self.kernel(dict(WORKED))
        self.assertEqual(out["pool_carbon"], [300.0, 120.0])
        self.assertEqual(out["carbon_held"], 420.0)

    def test_lean_witness_bound(self):
        out = self.kernel(dict(WORKED))
        self.assertEqual((out["max_ratio"], out["total_nitrogen"], out["carbon_bound"]), (300.0, 11.0, 3300.0))
        self.assertLessEqual(out["carbon_held"], out["carbon_bound"])

    def test_lean_witness_transfer_soil_to_wood(self):
        out = self.kernel(dict(WORKED))
        self.assertEqual(out["nitrogen_after"], [1.1, 9.9])
        self.assertEqual(out["carbon_change"], 28.8)  # (300 - 12) * 1/10 = 144/5
        self.assertEqual(out["carbon_per_nitrogen_moved"], 288.0)

    def test_inputs_outside_the_statement_are_refused(self):
        for bad in (
            {**WORKED, "nitrogen": [-1, 1], "cn_ratios": [0, 1], "from_pool": 0, "to_pool": 1},  # Lean control
            {**WORKED, "cn_ratios": [-300, 12]},
            {**WORKED, "to_pool": 1},
            {**WORKED, "to_pool": 2},
            {**WORKED, "from_pool": -1},
            {**WORKED, "from_pool": 1.0},
            {**WORKED, "from_pool": True},
            {**WORKED, "cn_ratios": [300]},
            {**WORKED, "nitrogen": [1], "cn_ratios": [300], "from_pool": 0, "to_pool": 0},
            {**WORKED, "nitrogen": [1, "10"]},
            {**WORKED, "transfer_amount": float("nan")},
            {k: v for k, v in WORKED.items() if k != "transfer_amount"},
        ):
            with self.assertRaises(self.V.InputError):
                self.kernel(bad)

    def test_manifest_binds_the_sealed_statement(self):
        manifest = json.loads((PACKAGE / "function.json").read_text(encoding="utf-8"))
        prov = manifest["provenance"]
        self.assertEqual(prov["research_statement"], "P12.PoolStoichiometry")
        self.assertEqual(prov["statement_sha256"], "1e0206883300b3eb7e8b452167f764e5f75df0fcf8fdd3fa7acb27d65e5303aa")
        self.assertEqual(prov["candidate_sha256"], "739b9596d600bf6d238f6a0297ebc9eaa35ee1c85780c9df0e1b0df681940a51")
        self.assertEqual(prov["epistemic"]["status"], "CONDITIONALLY_PROVED")
        self.assertFalse(prov["epistemic"]["promote"])


if __name__ == "__main__":
    unittest.main()
