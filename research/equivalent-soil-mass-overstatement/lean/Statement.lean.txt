import Mathlib

/-!
# P9 · Equivalent soil mass: the overstatement of a fixed-depth stock comparison

Model (an assumption about soils, not a result): a soil profile sampled to depth `d` is uniform,
with carbon concentration `c` (mass of carbon per mass of soil) and bulk density `ρ` (mass of soil
per volume) constant over the depth. Its carbon stock per unit area is then `c * ρ * d`.

A baseline survey measures concentration `c0` and bulk density `ρ0`; a later survey measures `c1`
and `ρ1`. Comparing stocks to the same depth `d` (fixed depth) counts soil mass `ρ1 * d` at the
second survey and `ρ0 * d` at the first. Comparing the same soil mass `ρ0 * d` at both surveys
(equivalent soil mass; Ellert and Bettany 1995) removes the effect of the density change. Under
uniformity the equivalent-mass stock at the new concentration is `c1 * ρ0 * d`.

Definitions:
* `stockFD c ρ d = c * ρ * d`, the fixed-depth stock;
* `stockESM c ρ0 d = c * ρ0 * d`, the stock of the baseline soil mass `ρ0 * d`;
* `overstatement c0 c1 ρ0 ρ1 d`, the fixed-depth change minus the equivalent-mass change.

`Statement`, each part for all real `c0`, `c1`, `ρ0`, `ρ1`, `d`:
1. exact overstatement: the difference is `c1 * d * (ρ1 - ρ0)`;
2. compaction overstates: if `0 < c1` and `0 < d`, it is positive iff `ρ0 < ρ1` and zero iff
   `ρ1 = ρ0`;
3. loosening understates: if `0 < c1`, `0 < d` and `ρ1 < ρ0`, it is negative.

Nothing here computes an equivalent-soil-mass correction for measured cores: real profiles vary
with depth, and the correction for them needs the cumulative mass and concentration by layer.
-/

namespace ViridisStatements.P9.EquivalentSoilMass

/-- Fixed-depth stock: concentration × bulk density × depth. -/
def stockFD (c ρ d : ℝ) : ℝ :=
  c * ρ * d

/-- Equivalent-soil-mass stock: concentration `c` over the baseline soil mass `ρ0 * d`. -/
def stockESM (c ρ0 d : ℝ) : ℝ :=
  c * ρ0 * d

/-- The fixed-depth stock change minus the equivalent-soil-mass stock change. -/
def overstatement (c0 c1 ρ0 ρ1 d : ℝ) : ℝ :=
  (stockFD c1 ρ1 d - stockFD c0 ρ0 d) - (stockESM c1 ρ0 d - stockESM c0 ρ0 d)

/-- **Proposed sealed target `P9.EquivalentSoilMass`.** For a uniform profile, (1) the
fixed-depth comparison exceeds the equivalent-mass comparison by exactly `c1 * d * (ρ1 - ρ0)`;
(2) with positive concentration and depth this excess is positive exactly when density rose and
zero exactly when it is unchanged; (3) it is negative when density fell. -/
def Statement : Prop :=
  -- (1) exact overstatement
  (∀ c0 c1 ρ0 ρ1 d : ℝ,
      (stockFD c1 ρ1 d - stockFD c0 ρ0 d) - (stockESM c1 ρ0 d - stockESM c0 ρ0 d) =
        c1 * d * (ρ1 - ρ0)) ∧
  -- (2) compaction overstates
  (∀ c0 c1 ρ0 ρ1 d : ℝ, 0 < c1 → 0 < d →
      (0 < overstatement c0 c1 ρ0 ρ1 d ↔ ρ0 < ρ1) ∧
      (overstatement c0 c1 ρ0 ρ1 d = 0 ↔ ρ1 = ρ0)) ∧
  -- (3) loosening understates
  (∀ c0 c1 ρ0 ρ1 d : ℝ, 0 < c1 → 0 < d → ρ1 < ρ0 →
      overstatement c0 c1 ρ0 ρ1 d < 0)

/-! ## Sanity checks

Over `ℝ` equality is not decidable, so the checks on the definitions are closed by `norm_num`
after unfolding. The same arithmetic is then repeated over `ℤ`, with the densities scaled by `10`,
and closed by `decide`. -/

/-- Witness: `c0 = c1 = 2` (percent), `ρ0 = 6/5`, `ρ1 = 3/2`, `d = 30`. The fixed-depth stocks
are `72` and `90`, a "gain" of `18`, while the equivalent-mass change is `0`: all of the gain is
overstatement, and it equals `c1 * d * (ρ1 - ρ0) = 2 * 30 * (3/10) = 18`. -/
example : stockFD 2 (6 / 5) 30 = 72 ∧ stockFD 2 (3 / 2) 30 = 90 ∧
    stockFD 2 (3 / 2) 30 - stockFD 2 (6 / 5) 30 = 18 ∧
    stockESM 2 (6 / 5) 30 - stockESM 2 (6 / 5) 30 = 0 ∧
    overstatement 2 2 (6 / 5) (3 / 2) 30 = 18 ∧
    overstatement 2 2 (6 / 5) (3 / 2) 30 = 2 * 30 * (3 / 2 - 6 / 5) := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩ <;> norm_num [stockFD, stockESM, overstatement]

/-- Witness for part 3: the reverse change (`ρ0 = 3/2` to `ρ1 = 6/5`, loosening) gives a
fixed-depth "loss" of `18` with no change in concentration, an overstatement of `-18`. -/
example : overstatement 2 2 (3 / 2) (6 / 5) 30 = -18 := by
  norm_num [overstatement, stockFD, stockESM]

/-- Negative control: part 2 needs `0 < c1`. With `c1 = 0` the overstatement is `0` although the
density rose from `6/5` to `3/2`, so "positive iff `ρ0 < ρ1`" and "zero iff `ρ1 = ρ0`" both fail. -/
example : overstatement 2 0 (6 / 5) (3 / 2) 30 = 0 ∧ (6 / 5 : ℝ) < 3 / 2 ∧
    (3 / 2 : ℝ) ≠ 6 / 5 := by
  refine ⟨?_, ?_, ?_⟩ <;> norm_num [overstatement, stockFD, stockESM]

/-- Integer mirror of the witness, closed by `decide`, with densities in tenths
(`ρ0 = 12`, `ρ1 = 15`): fixed-depth stocks `2 * 12 * 30 = 720` and `2 * 15 * 30 = 900` (ten times
`72` and `90`), a difference of `180 = 2 * 30 * (15 - 12)`, and zero equivalent-mass change. -/
example : (2 : ℤ) * 12 * 30 = 720 ∧ (2 : ℤ) * 15 * 30 = 900 ∧
    ((2 : ℤ) * 15 * 30 - 2 * 12 * 30) - (2 * 12 * 30 - 2 * 12 * 30) = 2 * 30 * (15 - 12) ∧
    (2 : ℤ) * 30 * (15 - 12) = 180 := by
  decide

/-- Integer mirror of the negative control, closed by `decide`: with `c1 = 0` the overstatement
`(0 * 15 * 30 - 2 * 12 * 30) - (0 * 12 * 30 - 2 * 12 * 30)` is `0` although `12 < 15`. -/
example : ((0 : ℤ) * 15 * 30 - 2 * 12 * 30) - (0 * 12 * 30 - 2 * 12 * 30) = 0 ∧ (12 : ℤ) < 15 := by
  decide

end ViridisStatements.P9.EquivalentSoilMass
