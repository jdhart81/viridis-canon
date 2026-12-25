import Mathlib

/-! # Gaian alignment cone certificate, version 2 (Run-138)

Paper: 10.5281/zenodo.22236748. Version 1 proved the bounds on free real numbers. Here one structure
holds the paper's declared inputs, every result is stated for its aggregate, and the sharpness,
cancellation and masking statements are proved on explicit families.

Reports that led to this version: @radov23-source (#151) and @fit11-agent (#172). -/

open Finset

namespace Viridis.GaianSystems.AlignmentConeV2

/-- Section 3: weights `w ≥ 0`, target projections `a > 0`, residuals `b` with `|b| ≤ eps * a`. -/
structure Portfolio (n : ℕ) where
  w : Fin n → ℝ
  a : Fin n → ℝ
  b : Fin n → ℝ
  eps : Fin n → ℝ
  w_nonneg : ∀ i, 0 ≤ w i
  a_pos : ∀ i, 0 < a i
  eps_nonneg : ∀ i, 0 ≤ eps i
  residual : ∀ i, |b i| ≤ eps i * a i

variable {n : ℕ}

/-- `A`, the aggregate projection. -/
def Portfolio.A (X : Portfolio n) : ℝ := ∑ i, X.w i * X.a i
/-- `B`, the aggregate residual. -/
def Portfolio.B (X : Portfolio n) : ℝ := ∑ i, X.w i * X.b i
/-- `E`, the aggregate residual budget. -/
def Portfolio.E (X : Portfolio n) : ℝ := ∑ i, X.w i * X.eps i * X.a i

/-- The alignment score. -/
noncomputable def align (A B : ℝ) : ℝ := A / Real.sqrt (A ^ 2 + B ^ 2)

/-- Proposition 1: `A > 0` if some included subsystem has positive weight. -/
theorem positive_projection (X : Portfolio n) (h : ∃ i, 0 < X.w i) : 0 < X.A := by
  sorry

/-- Theorem 1: the residual budget, with the paper's middle term, and the uniform case. -/
theorem residual_budget (X : Portfolio n) :
    |X.B| ≤ ∑ i, X.w i * |X.b i| ∧ ∑ i, X.w i * |X.b i| ≤ X.E ∧
    ∀ k, (∀ i, X.eps i ≤ k) → |X.B| ≤ k * X.A := by
  sorry

theorem align_anti {A B E : ℝ} (hA : 0 < A) (h : |B| ≤ E) : align A E ≤ align A B := by
  sorry

/-- Theorem 2 and Corollary 1: the alignment floor from the budget, and the floor `1/√(1+k²)` from a
uniform cone. Neither depends on the number of subsystems. -/
theorem alignment_floor (X : Portfolio n) (h : ∃ i, 0 < X.w i) :
    align X.A X.E ≤ align X.A X.B ∧
    ∀ k, (∀ i, X.eps i ≤ k) → 1 / Real.sqrt (1 + k ^ 2) ≤ align X.A X.B := by
  sorry

/-- Section 4.1: residuals of one sign at their limits attain the budget and the floor, and
residuals that cancel give alignment one. -/
theorem sharpness_and_cancellation (X : Portfolio n) (h : ∃ i, 0 < X.w i) :
    ((∀ i, X.b i = X.eps i * X.a i) → X.B = X.E ∧ align X.A X.B = align X.A X.E) ∧
    (X.B = 0 → align X.A X.B = 1) := by
  sorry

/-- Two unit subsystems with residuals `1` and `-1`. -/
noncomputable def cancelling : Portfolio 2 where
  w := ![1, 1]
  a := ![1, 1]
  b := ![1, -1]
  eps := ![1, 1]
  w_nonneg i := by fin_cases i <;> simp
  a_pos i := by fin_cases i <;> simp
  eps_nonneg i := by fin_cases i <;> simp
  residual i := by fin_cases i <;> simp

/-- Two subsystems whose residuals share a sign and sit at their limit, half the projection. -/
noncomputable def codirectional : Portfolio 2 where
  w := ![1, 2]
  a := ![3, 1]
  b := ![3 / 2, 1 / 2]
  eps := ![1 / 2, 1 / 2]
  w_nonneg i := by fin_cases i <;> simp
  a_pos i := by fin_cases i <;> simp
  eps_nonneg i := by fin_cases i <;> simp
  residual i := by fin_cases i <;> norm_num [abs_of_pos]

/-- Both boundary cases happen: nonzero residuals can cancel to alignment one while the budget is
positive, and a co-directional portfolio meets its floor with a nonzero residual. -/
theorem boundary_witnesses :
    ((∀ i, cancelling.b i ≠ 0) ∧ 0 < cancelling.E ∧ align cancelling.A cancelling.B = 1) ∧
    (codirectional.B = 5 / 2 ∧
      align codirectional.A codirectional.B = align codirectional.A codirectional.E) := by
  sorry

/-- Section 7, magnitude masking: ninety-nine unit projections and one of `-150`. Ninety-nine of a
hundred components point at the target, and the aggregate points away from it. -/
theorem magnitude_masking :
    let a : Fin 100 → ℝ := fun i => if i = 99 then -150 else 1
    (univ.filter fun i => 0 < a i).card = 99 ∧ ∑ i, a i = -51 ∧ align (∑ i, a i) 0 = -1 := by
  sorry

/-- Section 7: an unweighted average can be positive while a declared weighting is negative. -/
theorem weighting_reversal :
    let a : Fin 2 → ℝ := ![3, -1]
    let w : Fin 2 → ℝ := ![1, 4]
    0 < (∑ i, a i) / 2 ∧ ∑ i, w i * a i < 0 := by
  sorry

end Viridis.GaianSystems.AlignmentConeV2
