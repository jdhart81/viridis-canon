import Mathlib
import ViridisStatements.P11.WaterBalance

namespace Candidate

open ViridisStatements.P11.WaterBalance

/-- Telescoping: the storage change over `n` periods is the sum of the net fluxes. -/
theorem telescope (P E Q S : ℕ → ℝ) (h : Balance P E Q S) (n : ℕ) :
    S n - S 0 = ∑ i ∈ Finset.range n, (P i - E i - Q i) := by
  induction n with
  | zero => simp
  | succ k ih =>
    rw [Finset.sum_range_succ, ← ih, h k]
    ring

/-- The telescoped balance split into the three flux sums. -/
theorem split (P E Q S : ℕ → ℝ) (h : Balance P E Q S) (n : ℕ) :
    S n - S 0 = ∑ i ∈ Finset.range n, P i - ∑ i ∈ Finset.range n, E i
      - ∑ i ∈ Finset.range n, Q i := by
  rw [telescope P E Q S h n, Finset.sum_sub_distrib, Finset.sum_sub_distrib]

/-- Runoff bound: with storage not falling and evaporation nonnegative, `∑ Q ≤ ∑ P`. -/
theorem runoff_le (P E Q S : ℕ → ℝ) (h : Balance P E Q S) (n : ℕ)
    (hS : S 0 ≤ S n) (hE : ∀ i < n, 0 ≤ E i) :
    ∑ i ∈ Finset.range n, Q i ≤ ∑ i ∈ Finset.range n, P i := by
  have hs := split P E Q S h n
  have hEsum : 0 ≤ ∑ i ∈ Finset.range n, E i :=
    Finset.sum_nonneg fun i hi => hE i (Finset.mem_range.mp hi)
  linarith

theorem main : ViridisStatements.P11.WaterBalance.Statement := by
  intro P E Q S h n
  refine ⟨telescope P E Q S h n, ?_, runoff_le P E Q S h n, ?_⟩
  · intro hS
    have hs := split P E Q S h n
    linarith
  · intro hS hE hP
    rw [div_le_one hP]
    exact runoff_le P E Q S h n hS hE

end Candidate
