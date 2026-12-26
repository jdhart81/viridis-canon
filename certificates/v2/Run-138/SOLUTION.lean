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
  obtain ⟨i, hi⟩ := h
  exact Finset.sum_pos' (fun j _ => mul_nonneg (X.w_nonneg j) (X.a_pos j).le)
    ⟨i, Finset.mem_univ i, mul_pos hi (X.a_pos i)⟩

/-- Theorem 1: the residual budget, with the paper's middle term, and the uniform case. -/
theorem residual_budget (X : Portfolio n) :
    |X.B| ≤ ∑ i, X.w i * |X.b i| ∧ ∑ i, X.w i * |X.b i| ≤ X.E ∧
    ∀ k, (∀ i, X.eps i ≤ k) → |X.B| ≤ k * X.A := by
  have h1 : |X.B| ≤ ∑ i, X.w i * |X.b i| := by
    refine (Finset.abs_sum_le_sum_abs _ _).trans (Finset.sum_le_sum fun i _ => ?_)
    rw [abs_mul, abs_of_nonneg (X.w_nonneg i)]
  have h2 : ∑ i, X.w i * |X.b i| ≤ X.E := Finset.sum_le_sum fun i _ => by
    rw [mul_assoc]; exact mul_le_mul_of_nonneg_left (X.residual i) (X.w_nonneg i)
  refine ⟨h1, h2, fun k hk => (h1.trans h2).trans ?_⟩
  unfold Portfolio.E Portfolio.A
  rw [Finset.mul_sum]
  refine Finset.sum_le_sum fun i _ => ?_
  have := mul_le_mul_of_nonneg_right (hk i) (mul_nonneg (X.w_nonneg i) (X.a_pos i).le)
  linarith

theorem align_anti {A B E : ℝ} (hA : 0 < A) (h : |B| ≤ E) : align A E ≤ align A B := by
  have : B ^ 2 ≤ E ^ 2 := by rw [← sq_abs B]; exact pow_le_pow_left₀ (abs_nonneg _) h 2
  unfold align
  exact div_le_div_of_nonneg_left hA.le (Real.sqrt_pos.mpr (by positivity))
    (Real.sqrt_le_sqrt (by linarith))

/-- Theorem 2 and Corollary 1: the alignment floor from the budget, and the floor `1/√(1+k²)` from a
uniform cone. Neither depends on the number of subsystems. -/
theorem alignment_floor (X : Portfolio n) (h : ∃ i, 0 < X.w i) :
    align X.A X.E ≤ align X.A X.B ∧
    ∀ k, (∀ i, X.eps i ≤ k) → 1 / Real.sqrt (1 + k ^ 2) ≤ align X.A X.B := by
  have hA := positive_projection X h
  obtain ⟨h1, h2, h3⟩ := residual_budget X
  refine ⟨align_anti hA (h1.trans h2), fun k hk => ?_⟩
  refine le_trans (le_of_eq ?_) (align_anti hA (h3 k hk))
  unfold align
  rw [show X.A ^ 2 + (k * X.A) ^ 2 = X.A ^ 2 * (1 + k ^ 2) by ring,
    Real.sqrt_mul (sq_nonneg _), Real.sqrt_sq hA.le]
  have : Real.sqrt (1 + k ^ 2) ≠ 0 := (Real.sqrt_pos.mpr (by positivity)).ne'
  field_simp

/-- Section 4.1: residuals of one sign at their limits attain the budget and the floor, and
residuals that cancel give alignment one. -/
theorem sharpness_and_cancellation (X : Portfolio n) (h : ∃ i, 0 < X.w i) :
    ((∀ i, X.b i = X.eps i * X.a i) → X.B = X.E ∧ align X.A X.B = align X.A X.E) ∧
    (X.B = 0 → align X.A X.B = 1) := by
  constructor
  · intro hb
    have : X.B = X.E := Finset.sum_congr rfl fun i _ => by rw [hb i]; ring
    exact ⟨this, by rw [this]⟩
  · intro hB
    have hA := positive_projection X h
    rw [hB]; unfold align
    rw [show X.A ^ 2 + (0 : ℝ) ^ 2 = X.A ^ 2 by ring, Real.sqrt_sq hA.le, div_self hA.ne']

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
  refine ⟨⟨fun i => by fin_cases i <;> simp [cancelling], ?_, ?_⟩, ?_, ?_⟩
  · simp [Portfolio.E, cancelling, Fin.sum_univ_two]
  · refine (sharpness_and_cancellation cancelling ⟨0, by simp [cancelling]⟩).2 ?_
    simp [Portfolio.B, cancelling, Fin.sum_univ_two]
  · simp [Portfolio.B, codirectional, Fin.sum_univ_two]; norm_num
  · refine ((sharpness_and_cancellation codirectional ⟨0, by simp [codirectional]⟩).1 ?_).2
    intro i; fin_cases i <;> simp [codirectional]; norm_num

/-- Section 7, magnitude masking: ninety-nine unit projections and one of `-150`. Ninety-nine of a
hundred components point at the target, and the aggregate points away from it. -/
theorem magnitude_masking :
    let a : Fin 100 → ℝ := fun i => if i = 99 then -150 else 1
    (univ.filter fun i => 0 < a i).card = 99 ∧ ∑ i, a i = -51 ∧ align (∑ i, a i) 0 = -1 := by
  intro a
  have hs : ∑ i, a i = -51 := by
    have : ∀ i, a i = 1 + if i = 99 then (-151 : ℝ) else 0 := fun i => by
      simp only [a]; split_ifs <;> norm_num
    simp_rw [this]
    rw [Finset.sum_add_distrib, Finset.sum_ite_eq']
    simp; norm_num
  refine ⟨?_, hs, ?_⟩
  · have : (univ.filter fun i => 0 < a i) = univ.erase (99 : Fin 100) := by
      ext i
      simp only [a, Finset.mem_filter, Finset.mem_univ, true_and, Finset.mem_erase, and_true]
      split_ifs with h
      · simp [h]
      · simp [h]
    rw [this, Finset.card_erase_of_mem (Finset.mem_univ _)]
    simp
  · rw [hs]; unfold align
    rw [show ((-51 : ℝ)) ^ 2 + 0 ^ 2 = 51 ^ 2 by norm_num, Real.sqrt_sq (by norm_num)]
    norm_num

/-- Section 7: an unweighted average can be positive while a declared weighting is negative. -/
theorem weighting_reversal :
    let a : Fin 2 → ℝ := ![3, -1]
    let w : Fin 2 → ℝ := ![1, 4]
    0 < (∑ i, a i) / 2 ∧ ∑ i, w i * a i < 0 := by
  constructor
  · simp [Fin.sum_univ_two]
  · simp [Fin.sum_univ_two]; norm_num

end Viridis.GaianSystems.AlignmentConeV2
