import Mathlib

/-! # D-Score weight charter, version 2 (Run-132)

Paper: 10.5281/zenodo.22236741. Version 1 proved the bound, the rank corollary and the simplex
optimum. This version adds the claims it had no theorem for: sharpness under the paper's conditions,
the exact selection premium, the unit-width case, and why the margin must be strict.

The report that led to this version: @Agwstin (#159), on a witness that applied none of the
theorems. -/

open Finset

namespace Viridis.DScore.WeightCharterV2

variable {n : ℕ} [NeZero n]

/-- The weight simplex. -/
def Simplex (n : ℕ) : Set (Fin n → ℝ) := {w | (∀ i, 0 ≤ w i) ∧ ∑ i, w i = 1}

/-- The composite score. -/
def score (w z : Fin n → ℝ) : ℝ := ∑ i, w i * z i

/-- Total variation between weight vectors. -/
noncomputable def tv (w v : Fin n → ℝ) : ℝ := 1 / 2 * ∑ i, |w i - v i|

/-- `max z`. -/
noncomputable def top (z : Fin n → ℝ) : ℝ := univ.sup' univ_nonempty z
/-- `min z`. -/
noncomputable def bot (z : Fin n → ℝ) : ℝ := univ.inf' univ_nonempty z
/-- `range z = max z - min z`. -/
noncomputable def range (z : Fin n → ℝ) : ℝ := top z - bot z

theorem le_top (z : Fin n → ℝ) (i : Fin n) : z i ≤ top z := by
  sorry

theorem bot_le (z : Fin n → ℝ) (i : Fin n) : bot z ≤ z i := by
  sorry

theorem range_nonneg (z : Fin n → ℝ) : 0 ≤ range z := by
  sorry

/-- Proposition 1 (claim C1): `|S_w(z) - S_w0(z)| ≤ TV(w, w0) range(z)`. -/
theorem tv_range_certificate (w w0 z : Fin n → ℝ) (hw : w ∈ Simplex n) (h0 : w0 ∈ Simplex n) :
    |score w z - score w0 z| ≤ tv w w0 * range z := by
  sorry

/-- Corollary 1 (claim C2), for projects `x` and `y`: a charter margin above `rho * range (x - y)`
cannot be reversed by any weights within `rho` of the charter. -/
theorem rank_stability (w w0 x y : Fin n → ℝ) (rho : ℝ) (hw : w ∈ Simplex n) (h0 : w0 ∈ Simplex n)
    (hr : tv w w0 ≤ rho) (hm : rho * range (x - y) < score w0 x - score w0 y) :
    score w y < score w x := by
  sorry

/-- When the contrasts lie in an interval of width one, scores move by at most `rho`, whatever `n`. -/
theorem unit_width (w w0 z : Fin n → ℝ) (rho : ℝ) (hw : w ∈ Simplex n) (h0 : w0 ∈ Simplex n)
    (hr : tv w w0 ≤ rho) (hz : range z ≤ 1) : |score w z - score w0 z| ≤ rho := by
  sorry

/-- Section 3.2, sharpness: if `a` minimises `z`, `b` maximises it, and the charter has mass at least
`rho` on `a`, then moving `rho` from `a` to `b` stays in the simplex, costs exactly `rho` in total
variation and moves the score by exactly `rho * range z`. The paper's condition `w0 b ≤ 1 - rho`
follows from the others when `a ≠ b`. -/
theorem certificate_sharp (w0 z : Fin n → ℝ) (rho : ℝ) (a b : Fin n) (h0 : w0 ∈ Simplex n)
    (hab : a ≠ b) (ha : ∀ i, z a ≤ z i) (hb : ∀ i, z i ≤ z b) (hr : 0 ≤ rho) (hm : rho ≤ w0 a) :
    ∃ w ∈ Simplex n, tv w w0 = rho ∧ score w z - score w0 z = rho * range z := by
  sorry

/-- Eq. 4 (claim C3): over the whole simplex the best score is `max z`, for any signs. So the premium
from choosing weights after the fact is exactly `max z - S_w0(z)`, and it is never negative. -/
theorem simplex_optimum_and_premium (z : Fin n → ℝ) :
    IsGreatest {s | ∃ w ∈ Simplex n, s = score w z} (top z) ∧
    ∀ w0 ∈ Simplex n,
      IsGreatest {g | ∃ w ∈ Simplex n, g = score w z - score w0 z} (top z - score w0 z) ∧
      0 ≤ top z - score w0 z := by
  sorry

omit [NeZero n] in
theorem pair_simplex {p q : ℝ} (hp : 0 ≤ p) (hq : 0 ≤ q) (h : p + q = 1) : ![p, q] ∈ Simplex 2 := by
  sorry

theorem pair_range {p q : ℝ} (h : p ≤ q) : range ![p, q] = q - p := by
  sorry

/-- Section 3.3, the worked example: total variation `0.3`, range `5`, scores `2` and `3.5`. The
change equals the certificate exactly. -/
theorem worked_example :
    ![0.6, 0.4] ∈ Simplex 2 ∧ ![0.3, 0.7] ∈ Simplex 2 ∧
    tv ![0.3, 0.7] ![0.6, 0.4] = 0.3 ∧ range ![(0 : ℝ), 5] = 5 ∧
    score ![0.6, 0.4] ![0, 5] = 2 ∧ score ![0.3, 0.7] ![0, 5] = 3.5 ∧
    score ![0.3, 0.7] ![0, 5] - score ![0.6, 0.4] ![0, 5]
      = tv ![0.3, 0.7] ![0.6, 0.4] * range ![(0 : ℝ), 5] := by
  sorry

/-- The strict margin matters: with the margin exactly `rho * range z`, allowed weights can tie. -/
theorem margin_must_be_strict :
    ∃ w0 ∈ Simplex 2, ∃ w ∈ Simplex 2, ∃ z : Fin 2 → ℝ,
      tv w w0 = 1 / 4 ∧ 1 / 4 * range z = score w0 z ∧ score w z = 0 := by
  sorry

/-- Section 5 control: with the weights fixed, rescaling one component moves the score from `1.5` to
`6`. The certificate does not cover normalization. -/
theorem normalization_control :
    tv ![1 / 2, 1 / 2] ![1 / 2, 1 / 2] = 0 ∧
    score ![1 / 2, 1 / 2] ![1, 2] = 1.5 ∧ score ![1 / 2, 1 / 2] ![10, 2] = 6 := by
  sorry

end Viridis.DScore.WeightCharterV2
