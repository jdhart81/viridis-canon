"""Conformance of corridor-single-failure-robustness with viridis-research P6.SingleFailureRobust.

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

PACKAGE = ROOT / "research" / "corridor-single-failure-robustness"


class CorridorSingleFailureRobustnessConformance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.kernel = staticmethod(_load_runner(PACKAGE, ROOT))
        cls.V = load_runtime(ROOT)

    def test_every_statement_part_holds(self):
        self.assertEqual(conformance_problems(ROOT, PACKAGE), [])

    def test_lean_attainment_witnesses(self):
        triangle = self.kernel({"patch_count": 3, "corridors": [[0, 1], [1, 2], [0, 2]]})
        self.assertTrue(triangle["survives_single_failure"])
        self.assertEqual((triangle["corridor_count"], triangle["patch_count_n"]), (3, 3))
        self.assertEqual(triangle["corridor_shortfall"], 0)
        cycle4 = self.kernel({"patch_count": 4, "corridors": [[0, 1], [1, 2], [2, 3], [3, 0]]})
        self.assertTrue(cycle4["survives_single_failure"])
        self.assertEqual((cycle4["corridor_count"], cycle4["patch_count_n"]), (4, 4))
        self.assertEqual(cycle4["critical_corridors"], [])

    def test_lean_single_patch_control(self):
        out = self.kernel({"patch_count": 1, "corridors": []})
        self.assertTrue(out["connected"])
        self.assertTrue(out["survives_single_failure"])
        self.assertLess(out["corridor_count"], out["patch_count_n"])
        self.assertIsNone(out["robust_corridor_floor"])
        self.assertIsNone(out["corridor_shortfall"])

    def test_lean_two_patch_check(self):
        one = self.kernel({"patch_count": 2, "corridors": [[0, 1]]})
        self.assertTrue(one["connected"])
        self.assertFalse(one["survives_single_failure"])
        self.assertEqual(one["critical_corridors"], [0])
        none = self.kernel({"patch_count": 2, "corridors": []})
        self.assertFalse(none["connected"])
        self.assertFalse(none["survives_single_failure"])

    def test_floor_is_necessary_not_sufficient(self):
        out = self.kernel({"patch_count": 6, "corridors": [[0, 1], [1, 2], [2, 0], [3, 4], [4, 5], [5, 3]]})
        self.assertEqual(out["corridor_shortfall"], 0)
        self.assertFalse(out["connected"])
        self.assertFalse(out["survives_single_failure"])
        pendant = self.kernel({"patch_count": 4, "corridors": [[0, 1], [1, 2], [2, 0], [2, 3]]})
        self.assertEqual(pendant["corridor_shortfall"], 0)
        self.assertEqual(pendant["critical_corridors"], [3])
        self.assertFalse(pendant["survives_single_failure"])

    def test_out_of_hypothesis_inputs_are_refused(self):
        for bad in ({"patch_count": 3, "corridors": [[0, 0]]},
                    {"patch_count": 3, "corridors": [[0, 3]]},
                    {"patch_count": 3, "corridors": [[0, 1], [1, 0]]},
                    {"patch_count": -1, "corridors": []},
                    {"patch_count": 3, "corridors": [[0, 1.5]]},
                    {"patch_count": 3, "corridors": [[0, 1, 2]]},
                    {"patch_count": True, "corridors": []},
                    {"patch_count": 3, "corridors": "0-1"}):
            with self.assertRaises(self.V.InputError):
                self.kernel(bad)

    def test_manifest_binds_the_sealed_statement(self):
        manifest = json.loads((PACKAGE / "function.json").read_text(encoding="utf-8"))
        prov = manifest["provenance"]
        self.assertEqual(prov["research_statement"], "P6.SingleFailureRobust")
        self.assertEqual(prov["statement_sha256"], "f7c925574028357c3a83fa7e362b3bc76effd0c355f54bcd57c298bf8bd82c81")
        self.assertEqual(prov["candidate_sha256"], "4ffe72496f95787324cae2be8112af875fccd9a610f20e56ff88f6fd40c185f3")


if __name__ == "__main__":
    unittest.main()
