"""Conformance of corridor-route-reliability with viridis-research P6.SerialParallel.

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

PACKAGE = ROOT / "research" / "corridor-route-reliability"


class CorridorRouteReliabilityConformance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.kernel = staticmethod(_load_runner(PACKAGE, ROOT))
        cls.V = load_runtime(ROOT)

    def test_every_statement_part_holds(self):
        self.assertEqual(conformance_problems(ROOT, PACKAGE), [])

    def test_lean_witnesses(self):
        half = self.kernel({"link_probabilities": [0.5, 0.5], "route_probabilities": [0.5, 0.5]})
        self.assertEqual(half["route_success"], 0.25)
        self.assertLess(half["route_success"], 0.5)
        self.assertEqual(half["any_route_success"], 0.75)
        self.assertGreater(half["any_route_success"], 0.5)
        self.assertFalse(half["two_route_no_gain"])

    def test_two_route_equality_cases(self):
        dead = self.kernel({"link_probabilities": [0.5], "route_probabilities": [0.5, 0]})
        self.assertTrue(dead["two_route_no_gain"])
        self.assertEqual((dead["any_route_success"], dead["redundancy_gain"]), (0.5, 0.0))
        sure = self.kernel({"link_probabilities": [0.5], "route_probabilities": [1, 0.5]})
        self.assertTrue(sure["two_route_no_gain"])
        self.assertEqual(sure["any_route_success"], 1.0)
        tiny = self.kernel({"link_probabilities": [0.5], "route_probabilities": [1e-7, 1e-7]})
        self.assertFalse(tiny["two_route_no_gain"])
        three = self.kernel({"link_probabilities": [0.5], "route_probabilities": [0.5, 0, 0]})
        self.assertIsNone(three["two_route_no_gain"])

    def test_out_of_range_probabilities_are_refused(self):
        bad_links = ([2, 0.5], [-0.1, 0.5], [], [True], ["x"])
        for bad in bad_links:
            with self.assertRaises(self.V.InputError):
                self.kernel({"link_probabilities": bad, "route_probabilities": [0.5]})
        for bad in ([1.5, 0.5], [-1, 0.5], []):
            with self.assertRaises(self.V.InputError):
                self.kernel({"link_probabilities": [0.5], "route_probabilities": bad})

    def test_manifest_binds_the_sealed_statement(self):
        manifest = json.loads((PACKAGE / "function.json").read_text(encoding="utf-8"))
        prov = manifest["provenance"]
        self.assertEqual(prov["research_statement"], "P6.SerialParallel")
        self.assertEqual(prov["statement_sha256"], "a882c97873aba9a8589b820eb1d894b9ba79489c067a1a05bce8c070b76889e3")
        self.assertEqual(prov["candidate_sha256"], "c128f57f223e46b90007f8511f12a767b18d2e180006f77c691c884b7bf07504")


if __name__ == "__main__":
    unittest.main()
