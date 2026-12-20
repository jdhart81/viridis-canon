import Mathlib
import ViridisStatements.P12.StoichiometricCeiling

namespace Candidate

open ViridisStatements.P12.StoichiometricCeiling

/-- The gain is capped by both limits. -/
lemma gain_le (r N Cpot : ℝ) : gain r N Cpot ≤ r * N ∧ gain r N Cpot ≤ Cpot :=
  ⟨min_le_right _ _, min_le_left _ _⟩

/-- Adding `d ≥ 0` of nitrogen raises the gain by between `0` and `r * d`. -/
lemma gain_marginal (r N Cpot d : ℝ) (hr : 0 < r) (hd : 0 ≤ d) :
    0 ≤ gain r (N + d) Cpot - gain r N Cpot ∧
      gain r (N + d) Cpot - gain r N Cpot ≤ r * d := by
  have hrd : 0 ≤ r * d := mul_nonneg hr.le hd
  unfold gain
  constructor
  · have : min Cpot (r * N) ≤ min Cpot (r * (N + d)) :=
      min_le_min le_rfl (by nlinarith)
    linarith
  · rcases le_total Cpot (r * N) with h | h
    · rw [min_eq_left h, min_eq_left (by nlinarith)]; linarith
    · rw [min_eq_right h]
      have := min_le_right Cpot (r * (N + d))
      nlinarith

theorem main : Statement := by
  refine ⟨?_, ?_, ?_, ?_⟩
  · intro r N Cpot _ _ _
    exact gain_le r N Cpot
  · intro r N Cpot d hr _ _ hd
    exact gain_marginal r N Cpot d hr hd
  · intro r N Cpot d hr _ _ hd h
    have hrd : 0 ≤ r * d := mul_nonneg hr.le hd
    unfold gain
    rw [min_eq_right h, min_eq_right (by nlinarith)]
    ring
  · intro r N Cpot d hr _ _ hd h
    have hrd : 0 ≤ r * d := mul_nonneg hr.le hd
    unfold gain
    rw [min_eq_left h, min_eq_left (by nlinarith)]

end Candidate
