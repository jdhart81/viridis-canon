"""Conformance of proportional-benefit-share with viridis-research P13.ProportionalShare.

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

PACKAGE = ROOT / "research" / "proportional-benefit-share"


class ProportionalShareConformance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.kernel = staticmethod(_load_runner(PACKAGE, ROOT))
        cls.V = load_runtime(ROOT)

    def test_every_statement_part_holds(self):
        self.assertEqual(conformance_problems(ROOT, PACKAGE), [])

    def test_lean_witnesses(self):
        # contributions 1 and 3 with V = 8 give shares 2 and 6, adding up to 8
        eight = self.kernel({"contributions": [1, 3], "value": 8})
        self.assertEqual(eight["shares"], [2, 6])
        self.assertEqual(eight["share_sum"], 8)
        self.assertTrue(eight["value_covers_contributions"])
        self.assertEqual(eight["net_returns"], [1, 3])
        # V = 4.4 gives 1.1 and 3.3, each at least the contribution
        tight = self.kernel({"contributions": [1, 3], "value": 4.4})
        self.assertEqual(tight["shares"], [1.1, 3.3])
        self.assertTrue(tight["value_covers_contributions"])
        # V = 2 < C = 4: the member who put in 3 gets back only 1.5
        short = self.kernel({"contributions": [1, 3], "value": 2})
        self.assertEqual(short["shares"][1], 1.5)
        self.assertFalse(short["value_covers_contributions"])

    def test_outside_the_statement_is_refused(self):
        # Lean negative control: c = (-1, 3), V = 4 gives member 0 a share of -2 < -1
        for bad in ({"contributions": [-1, 3], "value": 4},
                    {"contributions": [0, 0], "value": 5},
                    {"contributions": [1, 3], "value": -1},
                    {"contributions": [], "value": 1},
                    {"contributions": [1, 3]},
                    {"value": 8},
                    {"contributions": [1, 3], "value": "8"},
                    {"contributions": [True, 3], "value": 8},
                    {"contributions": "1,3", "value": 8},
                    {"contributions": [1, 3], "value": float("inf")}):
            with self.assertRaises(self.V.InputError):
                self.kernel(bad)

    def test_manifest_binds_the_sealed_statement(self):
        manifest = json.loads((PACKAGE / "function.json").read_text(encoding="utf-8"))
        prov = manifest["provenance"]
        self.assertEqual(prov["research_statement"], "P13.ProportionalShare")
        self.assertEqual(prov["statement_sha256"], "1e3b491bbbef9988d2d47dae8be2cbddfebe51aa6240812cc15e8637cead80de")
        self.assertEqual(prov["candidate_sha256"], "14d1236188ad80c42792ac2aaf6c71dde6ad8253475dc87c2998fb938eeb75b8")


if __name__ == "__main__":
    unittest.main()
