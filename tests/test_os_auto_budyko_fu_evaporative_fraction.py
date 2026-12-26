"""Conformance of budyko-fu-evaporative-fraction with viridis-research P11.BudykoFu.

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

PACKAGE = ROOT / "research" / "budyko-fu-evaporative-fraction"


class BudykoFuConformance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.kernel = staticmethod(_load_runner(PACKAGE, ROOT))
        cls.V = load_runtime(ROOT)

    def test_every_statement_part_holds(self):
        self.assertEqual(conformance_problems(ROOT, PACKAGE), [])

    def test_lean_witnesses(self):
        # fu 1 2 = 2 - sqrt 2, inside [0, 1]
        out = self.kernel({"aridity_index": 1, "fu_parameter": 2})
        self.assertEqual(out["evaporative_fraction"], 0.585786437627)
        self.assertEqual(out["runoff_fraction"], 0.414213562373)
        self.assertEqual(out["budyko_limit"], 1.0)
        # fu 0 w = 0 for every w >= 1
        for w in (1, 2.5, 7):
            self.assertEqual(self.kernel({"aridity_index": 0, "fu_parameter": w})["evaporative_fraction"], 0.0)
        # fu 3 1 = 0
        self.assertEqual(self.kernel({"aridity_index": 3, "fu_parameter": 1})["evaporative_fraction"], 0.0)

    def test_below_range_parameter_is_refused(self):
        # Lean negative control: fu 1 (1/2) = -2 < 0, so w < 1 is outside the statement
        for bad in ({"aridity_index": 1, "fu_parameter": 0.5},
                    {"aridity_index": -0.2, "fu_parameter": 2},
                    {"aridity_index": 1},
                    {"aridity_index": "1", "fu_parameter": 2},
                    {"aridity_index": True, "fu_parameter": 2},
                    {"aridity_index": float("inf"), "fu_parameter": 2}):
            with self.assertRaises(self.V.InputError):
                self.kernel(bad)

    def test_manifest_binds_the_sealed_statement(self):
        manifest = json.loads((PACKAGE / "function.json").read_text(encoding="utf-8"))
        prov = manifest["provenance"]
        self.assertEqual(prov["research_statement"], "P11.BudykoFu")
        self.assertEqual(prov["statement_sha256"], "3713c5ac3642ea713f3c4fafdd963a4520f0330d5d5f263ab1d3b08a8c56e58d")
        self.assertEqual(prov["candidate_sha256"], "f616a1d2ca3389f870e449d3c233057c5ff8d6dfd573d03785bd34a273377b4e")

    def test_the_premise_tests_are_stated_wherever_users_read_the_kernel(self):
        # runs/2026-12-25_P2 C2 and runs/2026-12-23_P13 C3 support the two premises; neither proves one.
        manifest = json.loads((PACKAGE / "function.json").read_text(encoding="utf-8"))
        intake = json.loads((PACKAGE / "intake.json").read_text(encoding="utf-8"))
        ledger = json.loads((ROOT / "os" / "research_statements.json").read_text(encoding="utf-8"))
        entry = next(e for e in ledger["entries"] if e["statement"] == "P11.BudykoFu")
        self.assertEqual(entry["assumed"], intake["assumed"])
        for text in (manifest["boundary"], entry["assumed"]):
            for needle in ("runs/2026-12-25_P2", "runs/2026-12-23_P13", "670 US catchments", "2.08 predicted"):
                self.assertIn(needle, text)
            self.assertRegex(text, r"[Nn]ot proved|Neither is proved")
            self.assertNotRegex(text, r"untested|not tested")
        self.assertEqual(entry["epistemic"]["status"], "CONDITIONALLY_PROVED")


if __name__ == "__main__":
    unittest.main()
