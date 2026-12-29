import Mathlib

/-!
# P12 · Pool stoichiometry: carbon held in pools of different C:N ratios

Model: an ecosystem is split into pools indexed by a finite set `s` (wood, foliage, litter, soil).
Pool `i` holds nitrogen `N i` and carbon at C:N ratio `r i`, so the carbon it holds is `r i * N i`
and the ecosystem holds `carbon s N r = ∑ i ∈ s, r i * N i`.

`Statement`: for every type of pools `ι` with decidable equality, a conjunction of two parts.
1. Bound. If `0 ≤ N i` and `0 ≤ r i ≤ rmax` for every `i ∈ s`, then
   `carbon s N r ≤ rmax * ∑ i ∈ s, N i` and `0 ≤ carbon s N r`.
2. Transfer. For `lo ≠ hi` in `s` and every real `δ`, moving `δ` of nitrogen from pool `lo` to
   pool `hi` (written with `Function.update`) changes the carbon held by exactly
   `(r hi - r lo) * δ`.

This is bookkeeping in the model. Moving nitrogen between pools is an operation on the numbers
`N i`; the statement says nothing about how fast, or whether, nitrogen moves between pools in a
real forest, and it certifies no C:N ratio and no pool size.
-/

namespace ViridisStatements.P12.PoolStoichiometry

/-- Carbon held in the pools `s`, pool `i` holding nitrogen `N i` at C:N ratio `r i`. -/
def carbon {ι : Type} (s : Finset ι) (N r : ι → ℝ) : ℝ :=
  ∑ i ∈ s, r i * N i

/-- Nitrogen after moving `δ` from pool `lo` to pool `hi`. -/
def transfer {ι : Type} [DecidableEq ι] (N : ι → ℝ) (lo hi : ι) (δ : ℝ) : ι → ℝ :=
  Function.update (Function.update N lo (N lo - δ)) hi (N hi + δ)

/-- **Proposed sealed target `P12.PoolStoichiometry`.** -/
def Statement : Prop :=
  ∀ (ι : Type) [DecidableEq ι],
    -- (1) bound: carbon is at most the largest ratio times total nitrogen, and nonnegative
    (∀ (s : Finset ι) (N r : ι → ℝ) (rmax : ℝ),
        (∀ i ∈ s, 0 ≤ N i) → (∀ i ∈ s, 0 ≤ r i ∧ r i ≤ rmax) →
        carbon s N r ≤ rmax * ∑ i ∈ s, N i ∧ 0 ≤ carbon s N r) ∧
    -- (2) transfer: moving `δ` from ratio `r lo` to ratio `r hi` changes carbon by `(r hi - r lo) * δ`
    (∀ (s : Finset ι) (N r : ι → ℝ) (lo hi : ι) (δ : ℝ), lo ∈ s → hi ∈ s → lo ≠ hi →
        carbon s (transfer N lo hi δ) r - carbon s N r = (r hi - r lo) * δ)

/-! ## Sanity checks -/

/-- Witness: wood (ratio `300`, `N = 1`) and soil (ratio `12`, `N = 10`) hold
`300 + 120 = 420`. Index `0` is wood, `1` is soil. -/
example : carbon Finset.univ ![(1 : ℝ), 10] ![(300 : ℝ), 12] = 420 := by
  norm_num [carbon, Fin.sum_univ_two]

/-- The bound of part 1 at `rmax = 300`: `420 ≤ 300 * 11 = 3300`. -/
example : carbon Finset.univ ![(1 : ℝ), 10] ![(300 : ℝ), 12] ≤
    300 * ∑ i : Fin 2, ![(1 : ℝ), 10] i := by
  norm_num [carbon, Fin.sum_univ_two]

/-- Transfer: moving `1/10` of nitrogen from soil to wood adds `(300 - 12) * (1/10) = 144/5`. -/
example : carbon Finset.univ (transfer ![(1 : ℝ), 10] 1 0 (1/10)) ![(300 : ℝ), 12] -
    carbon Finset.univ ![(1 : ℝ), 10] ![(300 : ℝ), 12] = 144/5 := by
  norm_num [carbon, transfer, Fin.sum_univ_two, Function.update_apply]

/-- Negative control for the hypothesis `0 ≤ N i` in part 1: one pool with `N = -1`, `r = 0` and
another with `N = 1`, `r = rmax = 1` hold carbon `1`, but `rmax` times the total nitrogen is `0`. -/
example : ¬ (carbon Finset.univ ![(-1 : ℝ), 1] ![(0 : ℝ), 1] ≤
    1 * ∑ i : Fin 2, ![(-1 : ℝ), 1] i) := by
  norm_num [carbon, Fin.sum_univ_two]

end ViridisStatements.P12.PoolStoichiometry
