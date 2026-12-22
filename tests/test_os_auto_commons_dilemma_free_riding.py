"""Conformance of commons-dilemma-free-riding with viridis-research P13.CommonsDilemma.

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

PACKAGE = ROOT / "research" / "commons-dilemma-free-riding"


class CommonsDilemmaConformance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.kernel = staticmethod(_load_runner(PACKAGE, ROOT))
        cls.V = load_runtime(ROOT)

    def test_every_statement_part_holds(self):
        self.assertEqual(conformance_problems(ROOT, PACKAGE), [])

    def test_lean_witnesses(self):
        # n = 4, r = 2, e = 10: everyone contributing gives each 20, nobody gives each 10
        full = self.kernel({"multiplier": 2, "endowment": 10, "contributions": [10, 10, 10, 10]})
        self.assertEqual(full["payoffs"], [20, 20, 20, 20])
        self.assertEqual(full["all_contribute_payoff"], 20)
        self.assertEqual(full["none_contribute_payoff"], 10)
        # each unit contributed costs its contributor 1 - 2/4 = 1/2
        self.assertEqual(full["per_unit_private_loss"], 0.5)
        none = self.kernel({"multiplier": 2, "endowment": 10, "contributions": [0, 0, 0, 0]})
        self.assertEqual(none["payoffs"], [10, 10, 10, 10])
        # member 0 keeps everything while the others contribute 10: 25 > 20
        rider = self.kernel({"multiplier": 2, "endowment": 10, "contributions": [0, 10, 10, 10]})
        self.assertEqual(rider["payoffs"][0], 25)
        self.assertEqual(full["free_ride_payoffs"][0], 25)
        self.assertEqual(rider["free_riding_pays"], [False, True, True, True])

    def test_outside_the_statement_is_refused(self):
        # Lean negative controls: r = 3 > n = 2 and r = n = 2 break part 2
        for bad in ({"multiplier": 3, "endowment": 1, "contributions": [1, 0]},
                    {"multiplier": 2, "endowment": 1, "contributions": [1, 0]},
                    {"multiplier": 1, "endowment": 10, "contributions": [10, 10, 10, 10]},
                    {"multiplier": 2, "endowment": 0, "contributions": [0, 0, 0, 0]},
                    {"multiplier": 2, "endowment": 10, "contributions": [11, 10, 10, 10]},
                    {"multiplier": 2, "endowment": 10, "contributions": [-1, 10, 10, 10]},
                    {"multiplier": 1.5, "endowment": 10, "contributions": [5]},
                    {"multiplier": 2, "endowment": 10, "contributions": "10"},
                    {"multiplier": True, "endowment": 10, "contributions": [10, 10, 10]},
                    {"multiplier": 2, "endowment": float("inf"), "contributions": [1, 1, 1]}):
            with self.assertRaises(self.V.InputError):
                self.kernel(bad)

    def test_manifest_binds_the_sealed_statement(self):
        manifest = json.loads((PACKAGE / "function.json").read_text(encoding="utf-8"))
        prov = manifest["provenance"]
        self.assertEqual(prov["research_statement"], "P13.CommonsDilemma")
        self.assertEqual(prov["statement_sha256"], "b699668e53a073a85f38ea98377ae89a8e4314839731931f27c76d7e21fbad9a")
        self.assertEqual(prov["candidate_sha256"], "f8b87a0b6cbcef9cb9d889116d9ea36092109170b99fd3f29e4c3755b75d33d3")


if __name__ == "__main__":
    unittest.main()
