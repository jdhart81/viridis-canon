"""Conformance of like-for-like-cover-ledger with viridis-research P29.LikeForLikeCover.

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

PACKAGE = ROOT / "research" / "like-for-like-cover-ledger"


def acct(w, x, base, cls, basin, repl):
    return {"w": w, "x": x, "base": base, "cls": cls, "basin": basin, "repl": repl,
            "cover": 0, "out": 0}


class LikeForLikeCoverConformance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.kernel = staticmethod(_load_runner(PACKAGE, ROOT))
        cls.V = load_runtime(ROOT)

    def one(self, source, target, amount=40):
        out = self.kernel({"horizon": 50, "reserve_bp": 1000, "accounts": [source, target],
                           "attempts": [[0, 1, amount]]})
        return out["final_accounts"][0]["out"], out["final_accounts"][1]["cover"]

    def test_every_statement_part_holds(self):
        self.assertEqual(conformance_problems(ROOT, PACKAGE), [])

    def test_lean_single_attempts(self):
        self.assertEqual(self.one(acct(200, 200, 100, 3, 1, 10), acct(100, 60, 100, 3, 1, 10)), (40, 40))
        self.assertEqual(self.one(acct(200, 200, 100, 2, 1, 10), acct(100, 60, 100, 5, 1, 10)), (0, 0))
        self.assertEqual(self.one(acct(200, 200, 100, 3, 2, 10), acct(100, 60, 100, 3, 1, 10)), (0, 0))
        self.assertEqual(self.one(acct(200, 200, 100, 3, 1, 10), acct(100, 60, 100, 3, 1, 300)), (0, 0))
        self.assertEqual(self.one(acct(200, 200, 100, 3, 1, 10), acct(300, 100, 100, 3, 1, 10), 91), (0, 0))
        self.assertEqual(self.one(acct(200, 200, 100, 3, 1, 10), acct(100, 60, 100, 3, 1, 10), 41), (0, 0))

    def test_lean_part3_control_and_double_entry(self):
        out = self.kernel({
            "horizon": 50, "reserve_bp": 1000,
            "accounts": [acct(200, 200, 100, 3, 1, 10), acct(100, 60, 100, 3, 1, 10)],
            "attempts": [[0, 1, 40]],
        })
        self.assertEqual(out["final_accounts"][1]["cover"], 40)
        self.assertEqual((out["sum_out_after"], out["sum_cover_after"]), (40, 40))
        self.assertEqual(out["like_for_like_protected_nodes"], [])

    def test_lean_self_cover_ignored(self):
        out = self.kernel({"horizon": 50, "reserve_bp": 1000, "accounts": [acct(200, 60, 100, 3, 1, 10)],
                           "attempts": [[0, 0, 40]]})
        self.assertEqual(out["final_accounts"][0]["cover"], 0)
        self.assertFalse(out["steps"][0]["accepted"])

    def test_irreversible_target_is_listed(self):
        out = self.kernel({
            "horizon": 50, "reserve_bp": 1000,
            "accounts": [acct(200, 200, 100, 3, 1, 10), acct(100, 60, 100, 3, 1, 300)],
            "attempts": [[0, 1, 40]],
        })
        self.assertEqual(out["irreversible_nodes"], [1])

    def test_inputs_outside_the_naturals_are_refused(self):
        good = [acct(200, 200, 100, 3, 1, 10), acct(100, 60, 100, 3, 1, 10)]
        bad_cases = [
            {"horizon": 50, "reserve_bp": 1000, "accounts": good, "attempts": [[0, 2, 40]]},
            {"horizon": 50, "reserve_bp": 1000, "accounts": good, "attempts": [[0, 1, 2.5]]},
            {"horizon": 50, "reserve_bp": 1000, "accounts": good, "attempts": [[0, 1]]},
            {"horizon": -5, "reserve_bp": 1000, "accounts": good, "attempts": []},
            {"horizon": True, "reserve_bp": 1000, "accounts": good, "attempts": []},
            {"horizon": 50, "reserve_bp": 1000, "accounts": [dict(good[0], w=-1)], "attempts": []},
            {"horizon": 50, "reserve_bp": 1000, "accounts": [dict(good[0], kind=0)], "attempts": []},
            {"horizon": 50, "reserve_bp": 1000, "accounts": [{"w": 1}], "attempts": []},
        ]
        for bad in bad_cases:
            with self.assertRaises(self.V.InputError):
                self.kernel(bad)

    def test_manifest_binds_the_sealed_statement(self):
        manifest = json.loads((PACKAGE / "function.json").read_text(encoding="utf-8"))
        prov = manifest["provenance"]
        self.assertEqual(prov["research_statement"], "P29.LikeForLikeCover")
        self.assertEqual(prov["statement_sha256"], "317d16f099d59ab318702fe9ea87caafe2203f4a4140fad28cade375e1193178")
        self.assertEqual(prov["candidate_sha256"], "9a3e4fd509b943a2690d65a8769340a256e03f6ffb083b012ccace445fd048fe")
        self.assertFalse(prov["epistemic"]["promote"])


if __name__ == "__main__":
    unittest.main()
