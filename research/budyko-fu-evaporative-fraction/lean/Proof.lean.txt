import Mathlib
import ViridisStatements.P11.BudykoFu

namespace Candidate

open ViridisStatements.P11.BudykoFu

/-- `(x ^ w) ^ (1 / w) = x` for `x ≥ 0` and `w ≥ 1`. -/
lemma rpow_rpow_inv' {x w : ℝ} (hx : 0 ≤ x) (hw : 1 ≤ w) : (x ^ w) ^ (1 / w) = x := by
  have hw0 : w ≠ 0 := by positivity
  rw [← Real.rpow_mul hx, mul_one_div_cancel hw0, Real.rpow_one]

/-- Lower bound by the water supply: `1 ≤ (1 + φ ^ w) ^ (1 / w)`. -/
lemma one_le_root {φ w : ℝ} (hφ : 0 ≤ φ) (hw : 1 ≤ w) : 1 ≤ (1 + φ ^ w) ^ (1 / w) := by
  have h1 : 1 ≤ 1 + φ ^ w := by have := Real.rpow_nonneg hφ w; linarith
  exact Real.one_le_rpow h1 (by positivity)

/-- Lower bound by the energy supply: `φ ≤ (1 + φ ^ w) ^ (1 / w)`. -/
lemma phi_le_root {φ w : ℝ} (hφ : 0 ≤ φ) (hw : 1 ≤ w) : φ ≤ (1 + φ ^ w) ^ (1 / w) := by
  have hle : φ ^ w ≤ 1 + φ ^ w := by linarith
  calc φ = (φ ^ w) ^ (1 / w) := (rpow_rpow_inv' hφ hw).symm
    _ ≤ (1 + φ ^ w) ^ (1 / w) :=
        Real.rpow_le_rpow (Real.rpow_nonneg hφ w) hle (by positivity)

/-- Superadditivity of `x ↦ x ^ w` at `1` and `φ`: `1 + φ ^ w ≤ (1 + φ) ^ w`. -/
lemma one_add_rpow_le {φ w : ℝ} (hφ : 0 ≤ φ) (hw : 1 ≤ w) : 1 + φ ^ w ≤ (1 + φ) ^ w := by
  have hpos : 0 < 1 + φ := by linarith
  have hw1 : 0 ≤ w - 1 := by linarith
  have hsplit : ∀ x : ℝ, 0 < x → x ^ w = x ^ (w - 1) * x := by
    intro x hx
    rw [← Real.rpow_add_one hx.ne', sub_add_cancel]
  have hA : 1 ≤ (1 + φ) ^ (w - 1) := Real.one_le_rpow (by linarith) hw1
  have hB : φ ^ (w - 1) ≤ (1 + φ) ^ (w - 1) := Real.rpow_le_rpow hφ (by linarith) hw1
  have hφw : φ ^ w ≤ (1 + φ) ^ (w - 1) * φ := by
    rcases hφ.lt_or_eq with h | h
    · rw [hsplit φ h]
      exact mul_le_mul_of_nonneg_right hB hφ
    · subst h
      rw [Real.zero_rpow (by positivity)]
      simp
  rw [hsplit _ hpos]
  nlinarith

/-- Upper bound: `(1 + φ ^ w) ^ (1 / w) ≤ 1 + φ`. -/
lemma root_le {φ w : ℝ} (hφ : 0 ≤ φ) (hw : 1 ≤ w) : (1 + φ ^ w) ^ (1 / w) ≤ 1 + φ := by
  have h0 : 0 ≤ 1 + φ ^ w := by have := Real.rpow_nonneg hφ w; linarith
  calc (1 + φ ^ w) ^ (1 / w) ≤ ((1 + φ) ^ w) ^ (1 / w) :=
        Real.rpow_le_rpow h0 (one_add_rpow_le hφ hw) (by positivity)
    _ = 1 + φ := rpow_rpow_inv' (by linarith) hw

theorem main : ViridisStatements.P11.BudykoFu.Statement := by
  refine ⟨?_, ?_, ?_, ?_⟩
  · intro φ w hφ hw
    have := root_le hφ hw
    unfold fu; linarith
  · intro φ w hφ hw
    have := one_le_root hφ hw
    unfold fu; linarith
  · intro φ w hφ hw
    have := phi_le_root hφ hw
    unfold fu; linarith
  · intro φ _
    simp [fu]

end Candidate
