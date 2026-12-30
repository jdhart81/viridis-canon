import Mathlib
import ViridisStatements.P13.ProportionalShare

namespace Candidate

open ViridisStatements.P13.ProportionalShare

/-- Part 1: the shares add up to `V`. -/
theorem budget_balance {n : ℕ} (c : Fin n → ℝ) (V : ℝ) (hC : 0 < ∑ j, c j) :
    ∑ i, share V c i = V := by
  unfold share
  rw [← Finset.sum_div, ← Finset.mul_sum]
  field_simp

/-- Part 2: a larger contribution never earns a smaller share. -/
theorem monotone_share {n : ℕ} (c : Fin n → ℝ) (V : ℝ) (hC : 0 < ∑ j, c j) (hV : 0 ≤ V)
    (i j : Fin n) (hij : c i ≤ c j) : share V c i ≤ share V c j := by
  unfold share
  exact div_le_div_of_nonneg_right (mul_le_mul_of_nonneg_left hij hV) hC.le

/-- Part 3: if the co-op earns at least the total contribution, nobody loses. -/
theorem nobody_loses {n : ℕ} (c : Fin n → ℝ) (V : ℝ) (hc : ∀ j, 0 ≤ c j)
    (hC : 0 < ∑ j, c j) (hCV : ∑ j, c j ≤ V) (i : Fin n) : c i ≤ share V c i := by
  unfold share
  rw [le_div_iff₀ hC]
  exact mul_le_mul_of_nonneg_left hCV (hc i) |>.trans_eq (mul_comm _ _)

/-- Converse of part 3 (not part of the sealed statement): if no member loses, then the
co-op's value covers the total contribution. Sum the inequalities and use budget balance. -/
theorem covers_of_nobody_loses {n : ℕ} (c : Fin n → ℝ) (V : ℝ) (hC : 0 < ∑ j, c j)
    (h : ∀ i, c i ≤ share V c i) : ∑ j, c j ≤ V := by
  calc ∑ j, c j ≤ ∑ j, share V c j := Finset.sum_le_sum fun j _ => h j
    _ = V := budget_balance c V hC

/-- Negative control: `0 ≤ c j` is needed for part 3. With contributions `-1` and `3`
(total `2`) and `V = 4 ≥ 2`, the first member's share is `-2 < -1`. -/
example : share (n := 2) 4 ![-1, 3] 0 < -1 := by
  norm_num [share, Fin.sum_univ_two]

theorem main : ViridisStatements.P13.ProportionalShare.Statement := by
  intro n c V hc hC hV
  exact ⟨budget_balance c V hC, monotone_share c V hC hV,
    fun hCV i => nobody_loses c V hc hC hCV i⟩

end Candidate
