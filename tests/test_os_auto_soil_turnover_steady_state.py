"""Conformance of soil-turnover-steady-state with viridis-research P9.SoilTurnover.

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

PACKAGE = ROOT / "research" / "soil-turnover-steady-state"


def _inputs(k, i, c, n):
    return {"turnover_rate": k, "carbon_input": i, "initial_stock": c, "years": n}


class SoilTurnoverConformance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.kernel = staticmethod(_load_runner(PACKAGE, ROOT))
        cls.V = load_runtime(ROOT)

    def test_every_statement_part_holds(self):
        self.assertEqual(conformance_problems(ROOT, PACKAGE), [])

    def test_lean_witnesses(self):
        start = self.kernel(_inputs(0.5, 1, 0, 0))
        self.assertEqual((start["steady_state"], start["stock_after"]), (2.0, 0.0))
        one = self.kernel(_inputs(0.5, 1, 0, 1))
        self.assertEqual(one["stock_after"], 1.0)
        self.assertEqual((one["gap_after"], one["gap_factor"], one["initial_gap"]), (-1.0, 0.5, -2.0))
        two = self.kernel(_inputs(0.5, 1, 0, 2))
        self.assertEqual(two["stock_after"], 1.5)
        self.assertTrue(two["at_or_below_steady_state"])
        self.assertTrue(start["stock_after"] <= one["stock_after"] <= two["stock_after"] <= two["steady_state"])

    def test_zero_input_steady_state_does_not_depend_on_rate(self):
        self.assertEqual(self.kernel(_inputs(1, 0, 0, 0))["steady_state"], 0.0)
        self.assertEqual(self.kernel(_inputs(0.5, 0, 0, 0))["steady_state"], 0.0)

    def test_stock_above_steady_state_falls_towards_it(self):
        out = self.kernel(_inputs(0.05, 3, 80, 10))
        self.assertEqual(out["steady_state"], 60.0)
        self.assertFalse(out["at_or_below_steady_state"])
        self.assertTrue(60.0 < out["stock_after"] < 80.0)

    def test_inputs_outside_the_hypotheses_are_refused(self):
        for bad in (_inputs(2, 1, 0, 2), _inputs(0, 1, 0, 2), _inputs(-0.1, 1, 0, 2), _inputs(0.5, -1, 0, 2),
                    _inputs(0.5, 1, 0, -1), _inputs(0.5, 1, 0, 1.5), _inputs("0.5", 1, 0, 2),
                    _inputs(0.5, True, 0, 2), _inputs(0.5, 1, float("nan"), 2), _inputs(0.5, 1, 0, 1001),
                    {"turnover_rate": 0.5, "carbon_input": 1, "initial_stock": 0}):
            with self.assertRaises(self.V.InputError):
                self.kernel(bad)

    def test_manifest_binds_the_sealed_statement(self):
        manifest = json.loads((PACKAGE / "function.json").read_text(encoding="utf-8"))
        prov = manifest["provenance"]
        self.assertEqual(prov["research_statement"], "P9.SoilTurnover")
        self.assertEqual(prov["statement_sha256"], "5c1866574106f51028a343f9a7e8ea4cfd544faa933417c17ba66dd86cf7ac0d")
        self.assertEqual(prov["candidate_sha256"], "9110331fa9d070c2115d630eb2625dcf3b59501400522284f454f7686963b7d0")
        self.assertEqual(prov["epistemic"]["status"], "CONDITIONALLY_PROVED")
        self.assertFalse(prov["epistemic"]["promote"])


if __name__ == "__main__":
    unittest.main()
