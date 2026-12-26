"""Conformance of ghg-inventory-scope-partition with viridis-research P10.InventoryPartition.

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

PACKAGE = ROOT / "research" / "ghg-inventory-scope-partition"
WORKED = {"amounts": [1000, 100], "factors": [0.4, 2.7], "scopes": [2, 1]}


class InventoryPartitionConformance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.kernel = staticmethod(_load_runner(PACKAGE, ROOT))
        cls.V = load_runtime(ROOT)

    def test_every_statement_part_holds(self):
        self.assertEqual(conformance_problems(ROOT, PACKAGE), [])

    def test_lean_worked_inventory(self):
        out = self.kernel({**WORKED, "unit_scale": 1})
        self.assertEqual(out["total"], 670.0)
        self.assertEqual((out["scope_1_total"], out["scope_2_total"], out["scope_3_total"]), (270.0, 400.0, 0.0))
        self.assertTrue(out["nonnegative_guaranteed"])

    def test_lean_unit_scaling_to_tonnes(self):
        self.assertEqual(self.kernel({**WORKED, "unit_scale": 0.001})["scaled_total"], 0.67)

    def test_negative_amount_loses_monotonicity(self):
        low = self.kernel({"amounts": [-1], "factors": [1], "scopes": [1], "unit_scale": 1})
        high = self.kernel({"amounts": [-1], "factors": [2], "scopes": [1], "unit_scale": 1})
        self.assertEqual((low["total"], high["total"]), (-1.0, -2.0))
        self.assertFalse(low["monotone_in_factors"])
        self.assertFalse(high["nonnegative_guaranteed"])

    def test_inputs_outside_the_statement_are_refused(self):
        for bad in (
            {**WORKED, "scopes": [2, 4], "unit_scale": 1},
            {**WORKED, "scopes": [0, 1], "unit_scale": 1},
            {**WORKED, "scopes": [True, 1], "unit_scale": 1},
            {**WORKED, "factors": [0.4], "unit_scale": 1},
            {**WORKED, "amounts": ["x", 100], "unit_scale": 1},
            {**WORKED, "unit_scale": float("nan")},
            dict(WORKED),
        ):
            with self.assertRaises(self.V.InputError):
                self.kernel(bad)

    def test_manifest_binds_the_sealed_statement(self):
        manifest = json.loads((PACKAGE / "function.json").read_text(encoding="utf-8"))
        prov = manifest["provenance"]
        self.assertEqual(prov["research_statement"], "P10.InventoryPartition")
        self.assertEqual(prov["statement_sha256"], "84bb6f0fe49f2ebfa87e722c3627bdca2721ea5923e61e4965e0a2865f9931ff")
        self.assertEqual(prov["candidate_sha256"], "be3d1d0f1690c15ea539ce87ae8fc3c28b83860bf107ed44e49e0a9da333e2c9")
        self.assertEqual(prov["epistemic"]["status"], "CONDITIONALLY_PROVED")
        self.assertFalse(prov["epistemic"]["promote"])

    def test_the_failed_premise_test_is_stated_wherever_users_read_the_kernel(self):
        # Owner decision 2026-12-21: the kernel stays live and says that its fixed-factor
        # assumption (M-LinearEmissionFactor) narrowly failed one test, runs/2026-12-21_P12 C2.
        manifest = json.loads((PACKAGE / "function.json").read_text(encoding="utf-8"))
        intake = json.loads((PACKAGE / "intake.json").read_text(encoding="utf-8"))
        ledger = json.loads((ROOT / "os" / "research_statements.json").read_text(encoding="utf-8"))
        entry = next(e for e in ledger["entries"] if e["statement"] == "P10.InventoryPartition")
        self.assertEqual(entry["assumed"], intake["assumed"])
        for text in (manifest["summary"], manifest["boundary"], entry["assumed"]):
            self.assertIn("narrowly failed one", text)
            self.assertIn("54 Indiana", text)
            self.assertNotRegex(text, r"untested|not tested")
        for text in (manifest["summary"], entry["assumed"]):
            self.assertIn("still holds", text)
        for text in (manifest["boundary"], entry["assumed"]):
            self.assertIn("runs/2026-12-21_P12", text)
        # The site refuses these words in a summary (its scripts/verify_customer_flow.mjs).
        self.assertNotRegex(manifest["summary"], r"(?i)guarantee|certified|proven in the field|validated")


if __name__ == "__main__":
    unittest.main()
