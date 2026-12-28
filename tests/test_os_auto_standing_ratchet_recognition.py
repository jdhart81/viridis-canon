"""Conformance of standing-ratchet-recognition with viridis-research P29.StandingRatchet.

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

PACKAGE = ROOT / "research" / "standing-ratchet-recognition"


class StandingRatchetConformance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.kernel = staticmethod(_load_runner(PACKAGE, ROOT))
        cls.V = load_runtime(ROOT)

    def hwx(self, V, b, readings, ceiling=None):
        inputs = {"baseline": b, "persistence_periods": V, "readings": readings}
        if ceiling is not None:
            inputs["ceiling"] = ceiling
        out = self.kernel(inputs)
        return out["high_water_mark"], out["recognised_level"], out["latest_reading"]

    def test_every_statement_part_holds(self):
        self.assertEqual(conformance_problems(ROOT, PACKAGE), [])

    def test_lean_steady_growth(self):
        self.assertEqual(self.hwx(2, 100, [110, 120, 130, 130, 130]), (130, 130, 130))

    def test_lean_degrade_then_restore_earns_nothing(self):
        self.assertEqual(self.hwx(1, 100, [40, 70, 100, 100, 100]), (100, 100, 100))

    def test_lean_spike_does_not_persist(self):
        self.assertEqual(self.hwx(2, 100, [150, 100, 100, 100]), (150, 100, 100))

    def test_lean_ceiling_clips(self):
        self.assertEqual(self.hwx(1, 100, [500, 500, 500], ceiling=10), (130, 120, 130))

    def test_lean_missing_readings_do_not_vest(self):
        self.assertEqual(self.hwx(1, 100, [120, None, None, 120, 120]), (120, 120, 120))
        _, w, x = self.hwx(1, 100, [120, None])
        self.assertEqual((w, x), (100, 100))

    def test_lean_part2_control(self):
        _, w, _ = self.hwx(1, 100, [120, 120])
        self.assertEqual(w, 120)
        self.assertNotEqual(w, 100)

    def test_inputs_outside_the_hypotheses_are_refused(self):
        bad_cases = [
            {"baseline": 100, "persistence_periods": -1, "readings": [120]},
            {"baseline": 2.5, "persistence_periods": 1, "readings": [120]},
            {"baseline": True, "persistence_periods": 1, "readings": [120]},
            {"baseline": 100, "persistence_periods": 1, "readings": [120, -5]},
            {"baseline": 100, "persistence_periods": 1, "readings": [120, 0.5]},
            {"baseline": 100, "persistence_periods": 1, "readings": [120, "high"]},
            {"baseline": 100, "persistence_periods": 1, "readings": [120], "ceiling": -1},
            {"baseline": 100, "persistence_periods": 1, "readings": 120},
        ]
        for bad in bad_cases:
            with self.assertRaises(self.V.InputError):
                self.kernel(bad)

    def test_manifest_binds_the_sealed_statement(self):
        manifest = json.loads((PACKAGE / "function.json").read_text(encoding="utf-8"))
        prov = manifest["provenance"]
        self.assertEqual(prov["research_statement"], "P29.StandingRatchet")
        self.assertEqual(prov["statement_sha256"], "22fa411f3e75fc1118704cbbbbb6e65f6b54a016617cff300bff652e983a7c5b")
        self.assertEqual(prov["candidate_sha256"], "4d659c54901ae69c0c387653d6c14ab22e2ab8ac33ecba5130b46d3b73af9be4")
        self.assertEqual(prov["epistemic"], {"status": "FORMALLY_PROVED", "premises": [], "promote": True})


if __name__ == "__main__":
    unittest.main()
