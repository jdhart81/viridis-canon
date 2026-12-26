"""Conformance of catchment-water-balance with viridis-research P11.WaterBalance.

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

PACKAGE = ROOT / "research" / "catchment-water-balance"
WORKED = {"precipitation": [10, 8, 6], "evaporation": [4, 4, 4], "runoff": [5, 4, 3], "initial_storage": 20}


class WaterBalanceConformance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.kernel = staticmethod(_load_runner(PACKAGE, ROOT))
        cls.V = load_runtime(ROOT)

    def test_every_statement_part_holds(self):
        self.assertEqual(conformance_problems(ROOT, PACKAGE), [])

    def test_lean_witness_closes(self):
        out = self.kernel(dict(WORKED))
        self.assertEqual(out["storage_path"], [20.0, 21.0, 21.0, 20.0])
        self.assertTrue(out["storage_unchanged"])
        self.assertEqual((out["total_runoff"], out["total_precipitation"], out["total_evaporation"]), (12.0, 24.0, 12.0))
        self.assertTrue(out["runoff_bound_applies"])
        self.assertEqual(out["runoff_ratio"], 0.5)

    def test_lean_witness_extended_by_zero_fluxes(self):
        out = self.kernel({"precipitation": [10, 8, 6, 0, 0], "evaporation": [4, 4, 4, 0, 0],
                           "runoff": [5, 4, 3, 0, 0], "initial_storage": 20})
        self.assertEqual(out["storage_path"][3:], [20.0, 20.0, 20.0])
        self.assertTrue(out["storage_unchanged"])

    def test_falling_storage_loses_the_runoff_bound(self):
        out = self.kernel({"precipitation": [5], "evaporation": [0], "runoff": [8], "initial_storage": 10})
        self.assertEqual(out["storage_path"], [10.0, 7.0])
        self.assertGreater(out["total_runoff"], out["total_precipitation"])
        self.assertFalse(out["runoff_bound_applies"])
        self.assertFalse(out["runoff_ratio_bound_applies"])

    def test_inputs_outside_the_statement_are_refused(self):
        for bad in (
            {**WORKED, "evaporation": [4, 4]},
            {**WORKED, "runoff": [5, 4, 3, 2]},
            {**WORKED, "precipitation": [10, "8", 6]},
            {**WORKED, "precipitation": [10, True, 6]},
            {**WORKED, "initial_storage": float("nan")},
            {k: v for k, v in WORKED.items() if k != "initial_storage"},
        ):
            with self.assertRaises(self.V.InputError):
                self.kernel(bad)

    def test_manifest_binds_the_sealed_statement(self):
        manifest = json.loads((PACKAGE / "function.json").read_text(encoding="utf-8"))
        prov = manifest["provenance"]
        self.assertEqual(prov["research_statement"], "P11.WaterBalance")
        self.assertEqual(prov["statement_sha256"], "ae3985eef6d9f020cb88dae069befadf18490b054073e8069aa3c18464a6357c")
        self.assertEqual(prov["candidate_sha256"], "6ee1497366be4e4ee0da4595530ee852972bcc6e0f7c855faedd935a167e75ce")
        self.assertEqual(prov["epistemic"]["status"], "CONDITIONALLY_PROVED")
        self.assertFalse(prov["epistemic"]["promote"])

    def test_the_premise_tests_are_stated_wherever_users_read_the_kernel(self):
        # runs/2026-12-23_P13 C3 supports M-ClosedCatchment; it does not prove it.
        manifest = json.loads((PACKAGE / "function.json").read_text(encoding="utf-8"))
        intake = json.loads((PACKAGE / "intake.json").read_text(encoding="utf-8"))
        ledger = json.loads((ROOT / "os" / "research_statements.json").read_text(encoding="utf-8"))
        entry = next(e for e in ledger["entries"] if e["statement"] == "P11.WaterBalance")
        self.assertEqual(entry["assumed"], intake["assumed"])
        for text in (manifest["boundary"], entry["assumed"]):
            for needle in ("runs/2026-12-23_P13", "all but 6 of 670 US catchments", "not every period"):
                self.assertIn(needle, text)
            self.assertRegex(text, r"[Nn]ot proved|Neither is proved")
            self.assertNotRegex(text, r"untested|not tested")
        self.assertEqual(entry["epistemic"]["status"], "CONDITIONALLY_PROVED")


if __name__ == "__main__":
    unittest.main()
