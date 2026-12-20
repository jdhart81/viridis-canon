import Mathlib

/-!
# P12 · Stoichiometric ceiling on carbon gain

Model: new biomass is built at a fixed carbon-to-nitrogen ratio `r > 0`. With available nitrogen
`N ≥ 0` and a carbon potential `Cpot ≥ 0` (the carbon gain that the other limits, such as light,
water and the growing season, would allow), the carbon gain is the sharp minimum
`gain r N Cpot = min Cpot (r * N)` (Liebig's law of the minimum with two limits).

`Statement`: for all real `r`, `N`, `Cpot`, `d` with `0 < r`, `0 ≤ N`, `0 ≤ Cpot`, `0 ≤ d`,
1. ceiling: `gain r N Cpot ≤ r * N` and `gain r N Cpot ≤ Cpot`;
2. marginal bound: adding nitrogen `d` raises the gain by at least `0` and at most `r * d`;
3. nitrogen-limited: if `r * (N + d) ≤ Cpot`, adding `d` raises the gain by exactly `r * d`;
4. saturated: if `Cpot ≤ r * N`, adding `d` leaves the gain unchanged.

This is arithmetic about the definition below. A fixed C:N ratio and a sharp minimum are model
assumptions; `r`, `N` and `Cpot` are field inputs, and no ratio, nitrogen stock, carbon potential,
delivery or carbon outcome is certified.
-/

namespace ViridisStatements.P12.StoichiometricCeiling

/-- Carbon gain from nitrogen `N` built at C:N ratio `r`, capped by the carbon potential `Cpot`. -/
def gain (r N Cpot : ℝ) : ℝ := min Cpot (r * N)

/-- **Proposed sealed target `P12.StoichiometricCeiling`.** -/
def Statement : Prop :=
  -- (1) ceiling
  (∀ r N Cpot : ℝ, 0 < r → 0 ≤ N → 0 ≤ Cpot →
      gain r N Cpot ≤ r * N ∧ gain r N Cpot ≤ Cpot) ∧
  -- (2) marginal bound
  (∀ r N Cpot d : ℝ, 0 < r → 0 ≤ N → 0 ≤ Cpot → 0 ≤ d →
      0 ≤ gain r (N + d) Cpot - gain r N Cpot ∧
      gain r (N + d) Cpot - gain r N Cpot ≤ r * d) ∧
  -- (3) nitrogen-limited: every unit of added nitrogen carries `r` units of carbon
  (∀ r N Cpot d : ℝ, 0 < r → 0 ≤ N → 0 ≤ Cpot → 0 ≤ d →
      r * (N + d) ≤ Cpot → gain r (N + d) Cpot - gain r N Cpot = r * d) ∧
  -- (4) saturated: once the carbon potential binds, added nitrogen gives nothing
  (∀ r N Cpot d : ℝ, 0 < r → 0 ≤ N → 0 ≤ Cpot → 0 ≤ d →
      Cpot ≤ r * N → gain r (N + d) Cpot = gain r N Cpot)

/-! ## Sanity checks -/

/-- Witness: `r = 30`, `N = 2`, `Cpot = 100` gives a gain of `60` (nitrogen-limited). -/
example : gain 30 2 100 = 60 := by
  norm_num [gain]

/-- Adding `d = 1` gives `90`, exactly `r * d = 30` more (part 3 applies: `30 * 3 ≤ 100`). -/
example : gain 30 (2 + 1) 100 = 90 ∧ gain 30 (2 + 1) 100 - gain 30 2 100 = 30 * 1 := by
  norm_num [gain]

/-- Adding `d = 3` gives `100`: capped, a rise of `40 < r * d = 90`. -/
example : gain 30 (2 + 3) 100 = 100 ∧
    gain 30 (2 + 3) 100 - gain 30 2 100 = 40 ∧ (40 : ℝ) < 30 * 3 := by
  norm_num [gain]

/-- Saturated (part 4): with `N = 4` the cap `100 ≤ 120` binds, and adding `d = 1` gives nothing. -/
example : gain 30 (4 + 1) 100 = gain 30 4 100 := by
  norm_num [gain]

/-- Negative control for the hypothesis `0 ≤ d` in part 2: removing nitrogen (`d = -1`) lowers
the gain from `60` to `30`, so the lower bound `0 ≤ gain r (N + d) Cpot - gain r N Cpot` fails. -/
example : gain 30 (2 + (-1)) 100 - gain 30 2 100 < 0 := by
  norm_num [gain]

end ViridisStatements.P12.StoichiometricCeiling
