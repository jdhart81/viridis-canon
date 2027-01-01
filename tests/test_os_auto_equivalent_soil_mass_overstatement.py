"""Conformance of equivalent-soil-mass-overstatement with viridis-research P9.EquivalentSoilMass.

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

PACKAGE = ROOT / "research" / "equivalent-soil-mass-overstatement"


def _inputs(c0, c1, rho0, rho1, d):
    return {"carbon_baseline": c0, "carbon_later": c1, "bulk_density_baseline": rho0,
            "bulk_density_later": rho1, "depth": d}


class EquivalentSoilMassConformance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.kernel = staticmethod(_load_runner(PACKAGE, ROOT))
        cls.V = load_runtime(ROOT)

    def test_every_statement_part_holds(self):
        self.assertEqual(conformance_problems(ROOT, PACKAGE), [])

    def test_lean_witnesses(self):
        gain = self.kernel(_inputs(2, 2, 1.2, 1.5, 30))
        self.assertEqual((gain["fixed_depth_stock_baseline"], gain["fixed_depth_stock_later"]), (72.0, 90.0))
        self.assertEqual((gain["fixed_depth_change"], gain["equivalent_mass_change"]), (18.0, 0.0))
        self.assertEqual((gain["overstatement"], gain["overstatement_sign"]), (18.0, 1))
        loss = self.kernel(_inputs(2, 2, 1.5, 1.2, 30))
        self.assertEqual((loss["overstatement"], loss["overstatement_sign"]), (-18.0, -1))
        tenths = self.kernel(_inputs(2, 2, 12, 15, 30))
        self.assertEqual((tenths["fixed_depth_stock_baseline"], tenths["fixed_depth_stock_later"]), (720.0, 900.0))
        self.assertEqual(tenths["overstatement"], 180.0)

    def test_unchanged_density_is_exact(self):
        out = self.kernel(_inputs(1.8, 2.1, 1.3, 1.3, 30))
        self.assertEqual((out["overstatement"], out["overstatement_sign"]), (0.0, 0))
        self.assertEqual(out["fixed_depth_change"], out["equivalent_mass_change"])

    def test_inputs_outside_the_hypotheses_are_refused(self):
        for bad in (_inputs(2, 0, 1.2, 1.5, 30), _inputs(2, -1, 1.2, 1.5, 30), _inputs(2, 2, 1.2, 1.5, 0),
                    _inputs(2, 2, 1.2, 1.5, -30), _inputs(2, "2", 1.2, 1.5, 30), _inputs(2, 2, 1.2, True, 30),
                    _inputs(2, 2, 1.2, float("nan"), 30), {"carbon_baseline": 2, "carbon_later": 2}):
            with self.assertRaises(self.V.InputError):
                self.kernel(bad)

    def test_manifest_binds_the_sealed_statement(self):
        manifest = json.loads((PACKAGE / "function.json").read_text(encoding="utf-8"))
        prov = manifest["provenance"]
        self.assertEqual(prov["research_statement"], "P9.EquivalentSoilMass")
        self.assertEqual(prov["statement_sha256"], "ab8bcc32bfd755f8c33b907a8892191f2213994523c305f9c45ad20de366fa58")
        self.assertEqual(prov["candidate_sha256"], "82ccf61c017a5d6fd34c72077ce6647a854cb8088eea2cae077a97ce51c87d8c")
        self.assertEqual(prov["epistemic"]["status"], "CONDITIONALLY_PROVED")
        self.assertFalse(prov["epistemic"]["promote"])


if __name__ == "__main__":
    unittest.main()
