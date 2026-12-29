import Mathlib
import ViridisStatements.P12.PoolStoichiometry

namespace Candidate

open ViridisStatements.P12.PoolStoichiometry

/-- Part 1: carbon is bounded by `rmax` times total nitrogen and is nonnegative. -/
theorem bound {ι : Type} (s : Finset ι) (N r : ι → ℝ) (rmax : ℝ)
    (hN : ∀ i ∈ s, 0 ≤ N i) (hr : ∀ i ∈ s, 0 ≤ r i ∧ r i ≤ rmax) :
    carbon s N r ≤ rmax * ∑ i ∈ s, N i ∧ 0 ≤ carbon s N r := by
  unfold carbon
  refine ⟨?_, ?_⟩
  · rw [Finset.mul_sum]
    exact Finset.sum_le_sum fun i hi =>
      mul_le_mul_of_nonneg_right (hr i hi).2 (hN i hi)
  · exact Finset.sum_nonneg fun i hi => mul_nonneg (hr i hi).1 (hN i hi)

/-- Part 2: moving `δ` of nitrogen from `lo` to `hi` changes carbon by `(r hi - r lo) * δ`. -/
theorem transfer_change {ι : Type} [DecidableEq ι] (s : Finset ι) (N r : ι → ℝ)
    (lo hi : ι) (δ : ℝ) (hlo : lo ∈ s) (hhi : hi ∈ s) (hne : lo ≠ hi) :
    carbon s (transfer N lo hi δ) r - carbon s N r = (r hi - r lo) * δ := by
  unfold carbon
  rw [← Finset.sum_sub_distrib]
  have key : ∀ i ∈ s, r i * transfer N lo hi δ i - r i * N i =
      (if i = hi then r hi * δ else 0) - (if i = lo then r lo * δ else 0) := by
    intro i _
    unfold transfer
    by_cases h1 : i = hi
    · subst h1
      have : i ≠ lo := fun h => hne h.symm
      simp [Function.update_apply, this]
      ring
    · by_cases h2 : i = lo
      · subst h2
        simp [Function.update_apply, h1]
        ring
      · simp [Function.update_apply, h1, h2]
  rw [Finset.sum_congr rfl key, Finset.sum_sub_distrib, Finset.sum_ite_eq' s hi,
    Finset.sum_ite_eq' s lo, if_pos hhi, if_pos hlo]
  ring

theorem main : ViridisStatements.P12.PoolStoichiometry.Statement := by
  intro ι _
  exact ⟨fun s N r rmax hN hr => bound s N r rmax hN hr,
    fun s N r lo hi δ hlo hhi hne => transfer_change s N r lo hi δ hlo hhi hne⟩

end Candidate
