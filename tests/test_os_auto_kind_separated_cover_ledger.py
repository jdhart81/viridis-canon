"""Conformance of kind-separated-cover-ledger with viridis-research P29.KindSeparatedCover.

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

PACKAGE = ROOT / "research" / "kind-separated-cover-ledger"


def acct(w, x, base, cls, basin, repl, kind):
    return {"w": w, "x": x, "base": base, "cls": cls, "basin": basin, "repl": repl, "kind": kind,
            "cover": 0, "out": 0}


class KindSeparatedCoverConformance(unittest.TestCase):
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
        self.assertEqual(self.one(acct(200, 200, 100, 3, 1, 10, 0), acct(100, 60, 100, 3, 1, 10, 0)), (40, 40))
        self.assertEqual(self.one(acct(200, 200, 100, 5, 1, 10, 1), acct(100, 60, 100, 3, 1, 10, 0)), (0, 0))
        self.assertEqual(self.one(acct(200, 200, 100, 3, 1, 10, 0), acct(100, 60, 100, 3, 1, 10, 1)), (40, 40))
        self.assertEqual(self.one(acct(200, 200, 100, 3, 1, 10, 1), acct(100, 60, 100, 3, 1, 10, 1)), (40, 40))
        self.assertEqual(self.one(acct(200, 200, 100, 5, 1, 10, 7), acct(100, 60, 100, 3, 1, 10, 0))[1], 0)

    def test_lean_history(self):
        out = self.kernel({
            "horizon": 50, "reserve_bp": 1000,
            "accounts": [acct(200, 60, 100, 3, 1, 10, 1), acct(200, 60, 100, 3, 1, 10, 0),
                         acct(200, 60, 100, 9, 2, 10, 0)],
            "attempts": [[0, 1, 40], [2, 1, 40], [1, 0, 30]],
        })
        final = out["final_accounts"]
        self.assertEqual((final[1]["cover"], final[0]["cover"]), (0, 30))
        self.assertEqual((final[0]["kind"], final[1]["kind"]), (1, 0))
        self.assertEqual((out["sum_out_after"], out["sum_cover_after"]), (30, 30))
        self.assertIn(1, out["kind_protected_nodes"])

    def test_lean_part2_control(self):
        out = self.kernel({
            "horizon": 50, "reserve_bp": 1000,
            "accounts": [acct(200, 60, 100, 5, 1, 10, 0), acct(200, 60, 100, 3, 1, 10, 0)],
            "attempts": [[0, 1, 40]],
        })
        self.assertEqual(out["final_accounts"][1]["cover"], 40)
        self.assertNotIn(1, out["kind_protected_nodes"])

    def test_inputs_outside_the_naturals_are_refused(self):
        good = [acct(200, 200, 100, 3, 1, 10, 0), acct(100, 60, 100, 3, 1, 10, 0)]
        bad_cases = [
            {"horizon": 50, "reserve_bp": 1000, "accounts": good, "attempts": [[0, 2, 40]]},
            {"horizon": 50, "reserve_bp": 1000, "accounts": good, "attempts": [[0, 1, 2.5]]},
            {"horizon": 50, "reserve_bp": 1000, "accounts": good, "attempts": [[0, 1]]},
            {"horizon": -5, "reserve_bp": 1000, "accounts": good, "attempts": []},
            {"horizon": True, "reserve_bp": 1000, "accounts": good, "attempts": []},
            {"horizon": 50, "reserve_bp": 1000, "accounts": [dict(good[0], w=-1)], "attempts": []},
            {"horizon": 50, "reserve_bp": 1000, "accounts": [{"w": 1}], "attempts": []},
        ]
        for bad in bad_cases:
            with self.assertRaises(self.V.InputError):
                self.kernel(bad)

    def test_manifest_binds_the_sealed_statement(self):
        manifest = json.loads((PACKAGE / "function.json").read_text(encoding="utf-8"))
        prov = manifest["provenance"]
        self.assertEqual(prov["research_statement"], "P29.KindSeparatedCover")
        self.assertEqual(prov["statement_sha256"], "2dff91bf019c1ad8d596a21ea23049571fcb37b5dc03e2ce62551e85ff733082")
        self.assertEqual(prov["candidate_sha256"], "0b0605d9e2af22e3de3bd2d959d8cd6e7d1bbc4414a93db95a5ecf8ed5f5f0b4")
        self.assertFalse(prov["epistemic"]["promote"])


if __name__ == "__main__":
    unittest.main()
