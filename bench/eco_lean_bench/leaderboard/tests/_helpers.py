"""Shared test helpers: put the leaderboard scripts on sys.path; find the scorer."""
from __future__ import annotations

import os
import sys
import tempfile
import unittest
from pathlib import Path

LB = Path(__file__).resolve().parent.parent
BENCH = LB.parent                      # bench/eco_lean_bench: holds an identical copy of lean_text.py
ROOT = BENCH.parent.parent
sys.path.insert(0, str(LB))

import _common  # noqa: E402

NETWORK = os.environ.get("ELB_NETWORK") == "1"
network = unittest.skipUnless(NETWORK, "network test: set ELB_NETWORK=1 (runs in the PR workflow)")

_LT_SC = None


def scorer():
    """(lean_text, score) from the repository's copy in bench/eco_lean_bench."""
    global _LT_SC
    if _LT_SC is None:
        _LT_SC = _common.load_scorer(BENCH)
    return _LT_SC


_ELB = None


def dataset() -> Path:
    """Download the dataset at main once per test run (network tests only)."""
    global _ELB
    if _ELB is None:
        import _hf
        d = Path(tempfile.mkdtemp(prefix="elb-test-"))
        _hf.download(_hf.resolve("main"), d / "elb")
        _ELB = d / "elb"
    return _ELB


CHALLENGE = """import Mathlib.Data.Real.Basic

set_option autoImplicit false

namespace Demo

/-- A definition the statement uses. -/
def double (x : ℝ) : ℝ := 2 * x

theorem double_add (x y : ℝ) : double (x + y) = double x + double y := by
  sorry

theorem double_zero : double 0 = 0 := by
  sorry

end Demo
"""

TASK = {"task_id": "ELB-900", "challenge": CHALLENGE, "targets": ["Demo.double_add", "Demo.double_zero"],
        "target_count": 2, "toolchain": "leanprover/lean4:v4.28.0", "mathlib_rev": "a" * 40,
        "permitted_axioms": ["propext", "Classical.choice", "Quot.sound"], "depth": "elementary",
        "public_since": "2026-08-01"}

SOLVED = CHALLENGE.replace("""theorem double_add (x y : ℝ) : double (x + y) = double x + double y := by
  sorry""", """theorem double_add (x y : ℝ) : double (x + y) = double x + double y := by
  unfold double
  ring""").replace("""theorem double_zero : double 0 = 0 := by
  sorry""", """theorem double_zero : double 0 = 0 := by
  simp [double]""")
