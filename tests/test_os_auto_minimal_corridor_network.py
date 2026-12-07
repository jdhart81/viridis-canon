"""Conformance of minimal-corridor-network with viridis-research P6.MinimalNetwork.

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

PACKAGE = ROOT / "research" / "minimal-corridor-network"


class MinimalCorridorNetworkConformance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.kernel = staticmethod(_load_runner(PACKAGE, ROOT))
        cls.V = load_runtime(ROOT)

    def test_every_statement_part_holds(self):
        self.assertEqual(conformance_problems(ROOT, PACKAGE), [])

    def test_lean_witnesses(self):
        path3 = self.kernel({"patch_count": 3, "corridors": [[0, 1], [1, 2]]})
        self.assertTrue(path3["connected"])
        self.assertEqual((path3["corridor_count"], path3["corridor_count"] + 1), (2, 3))
        self.assertTrue(path3["is_tree"])
        self.assertEqual(path3["disconnecting_corridors"], [0, 1])
        cut = self.kernel({"patch_count": 3, "corridors": [[1, 2]]})
        self.assertFalse(cut["connected"])

    def test_count_alone_does_not_make_a_tree(self):
        out = self.kernel({"patch_count": 4, "corridors": [[0, 1], [1, 2], [0, 2]]})
        self.assertEqual(out["corridor_count"] + 1, out["patch_count_n"])
        self.assertFalse(out["connected"])
        self.assertFalse(out["is_tree"])
        self.assertIsNone(out["corridors_above_minimum"])

    def test_spare_corridors_are_not_critical(self):
        out = self.kernel({"patch_count": 4, "corridors": [[0, 1], [1, 2], [2, 0], [2, 3]]})
        self.assertTrue(out["connected"])
        self.assertFalse(out["is_tree"])
        self.assertEqual(out["corridors_above_minimum"], 1)
        self.assertEqual(out["disconnecting_corridors"], [3])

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
        self.assertEqual(prov["research_statement"], "P6.MinimalNetwork")
        self.assertEqual(prov["statement_sha256"], "972f34a0c90aca5f0fe9574e5710692567582c77383ef8cc9ebf3c5fa5d7564b")
        self.assertEqual(prov["candidate_sha256"], "0abae9d216e36ed19f17cff01e65eabaa23aa06ff299b21b171e7b2d5a2ee5e9")


if __name__ == "__main__":
    unittest.main()
