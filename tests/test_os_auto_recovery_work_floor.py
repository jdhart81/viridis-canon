"""Conformance of recovery-work-floor with viridis-research P3.RecoveryWorkFloor.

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

PACKAGE = ROOT / "research" / "recovery-work-floor"


def _inputs(target, recovered, cap, fresh, ef, er):
    return {"target": target, "recovered_supply": recovered, "efficiency_cap": cap,
            "fresh_supply": fresh, "fresh_efficiency": ef, "recovered_efficiency": er}


class RecoveryWorkFloorConformance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.kernel = staticmethod(_load_runner(PACKAGE, ROOT))
        cls.V = load_runtime(ROOT)

    def test_every_statement_part_holds(self):
        self.assertEqual(conformance_problems(ROOT, PACKAGE), [])

    def test_lean_witnesses(self):
        run163 = self.kernel(_inputs(8, 4, 0.75, 8, 0.75, 0.5))
        self.assertEqual((run163["useful_work"], run163["fresh_floor"]), (8.0, 6.666666666667))
        self.assertTrue(run163["fresh_supply_at_or_above_floor"])
        attain = self.kernel(_inputs(8, 4, 0.5, 12, 0.5, 0.5))
        self.assertEqual((attain["fresh_floor"], attain["useful_work"], attain["useful_at_floor"]),
                         (12.0, 8.0, 8.0))
        self.assertEqual(attain["floor_without_recovery"], 16.0)
        self.assertEqual(self.kernel(_inputs(8, 0, 0.5, 16, 0.5, 0.5))["fresh_floor"], 16.0)

    def test_below_floor_misses_the_target(self):
        short = self.kernel(_inputs(8, 4, 0.5, 11, 0.5, 0.5))
        self.assertEqual(short["useful_work"], 7.5)
        self.assertFalse(short["meets_target"])
        self.assertFalse(short["fresh_supply_at_or_above_floor"])

    def test_recovery_alone_covers_target(self):
        out = self.kernel(_inputs(1, 4, 0.5, 0, 0.5, 0.5))
        self.assertEqual(out["fresh_floor"], -2.0)
        self.assertFalse(out["floor_attainable"])
        self.assertIsNone(out["useful_at_floor"])

    def test_out_of_hypothesis_inputs_are_refused(self):
        for bad in (_inputs(8, 4, 0.5, 4, 1, 1), _inputs(8, 4, 0, 8, 0, 0),
                    _inputs(8, -1, 0.5, 12, 0.5, 0.5), _inputs(8, 4, 0.5, -1, 0.5, 0.5),
                    _inputs(8, 4, 0.5, 12, 0.5, 0.6), _inputs(True, 4, 0.5, 12, 0.5, 0.5),
                    _inputs(float("inf"), 4, 0.5, 12, 0.5, 0.5)):
            with self.assertRaises(self.V.InputError):
                self.kernel(bad)

    def test_manifest_binds_the_sealed_statement(self):
        manifest = json.loads((PACKAGE / "function.json").read_text(encoding="utf-8"))
        prov = manifest["provenance"]
        self.assertEqual(prov["research_statement"], "P3.RecoveryWorkFloor")
        self.assertEqual(prov["statement_sha256"], "5f5a53efa57459cfd1bd276db7c9ceb96886c8d3f54a66b87b907311f7a7252c")
        self.assertEqual(prov["candidate_sha256"], "cc32f316cea84d47a13a8a80ca3d48534befd045436a9bebb97a74d626ee438d")


if __name__ == "__main__":
    unittest.main()
