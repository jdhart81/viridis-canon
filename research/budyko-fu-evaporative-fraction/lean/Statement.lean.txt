import Mathlib

/-!
# P11 · Fu's form of the Budyko curve and its supply and energy limits

Model: over the long term a catchment's mean annual evaporation `E` is set by its mean annual
precipitation `P` (the water supply) and its potential evaporation `E₀` (the energy supply).
Budyko's framework writes the evaporative fraction `E / P` as a function of the aridity index
`φ = E₀ / P`. Fu's form (Fu 1981; Zhang et al. 2004) is

  `fu φ w = 1 + φ - (1 + φ ^ w) ^ (1 / w)`,   `φ ≥ 0`, `w ≥ 1`,

with `^` the real power `Real.rpow` and `w` a catchment parameter. The two limits of the Budyko
framework are the supply limit `E / P ≤ 1` (a catchment cannot evaporate more than it receives,
over the long term) and the energy limit `E / P ≤ φ`, that is `E ≤ E₀`.

`Statement` (each part for all real `φ, w` with `0 ≤ φ` and `1 ≤ w`):
1. non-negative: `0 ≤ fu φ w`;
2. energy limit: `fu φ w ≤ φ`;
3. supply limit: `fu φ w ≤ 1`;
4. no evaporation at `w = 1`: `fu φ 1 = 0`.

This is real analysis of one formula. Fu's curve is an assumed empirical form; `φ` and `w` are
catchment inputs. No claim is made that any catchment follows the curve, about any value of `φ`
or `w`, or about how land cover (forest or otherwise) changes `w`.
-/

namespace ViridisStatements.P11.BudykoFu

/-- Fu's evaporative fraction `E / P` at aridity index `φ` and parameter `w`. -/
noncomputable def fu (φ w : ℝ) : ℝ := 1 + φ - (1 + φ ^ w) ^ (1 / w)

/-- **Proposed sealed target `P11.BudykoFu`.** -/
def Statement : Prop :=
  -- 1. non-negative
  (∀ φ w : ℝ, 0 ≤ φ → 1 ≤ w → 0 ≤ fu φ w) ∧
  -- 2. energy limit
  (∀ φ w : ℝ, 0 ≤ φ → 1 ≤ w → fu φ w ≤ φ) ∧
  -- 3. supply limit
  (∀ φ w : ℝ, 0 ≤ φ → 1 ≤ w → fu φ w ≤ 1) ∧
  -- 4. no evaporation at `w = 1`
  (∀ φ : ℝ, 0 ≤ φ → fu φ 1 = 0)

/-! ## Sanity checks -/

/-- Witness. `φ = 1`, `w = 2`: `fu = 2 - √2`. -/
example : fu 1 2 = 2 - Real.sqrt 2 := by
  rw [fu, Real.sqrt_eq_rpow, Real.one_rpow]
  norm_num

/-- The witness `2 - √2` lies in `[0, 1]`, as parts 1 and 3 require (and below `φ = 1`). -/
example : 0 ≤ 2 - Real.sqrt 2 ∧ 2 - Real.sqrt 2 ≤ 1 := by
  have h1 : 1 ≤ Real.sqrt 2 := by
    rw [show (1 : ℝ) = Real.sqrt 1 by simp]
    exact Real.sqrt_le_sqrt (by norm_num)
  have h2 : Real.sqrt 2 ≤ 2 := by
    rw [Real.sqrt_le_left (by norm_num)]
    norm_num
  constructor <;> linarith

/-- The same witness, squared out and checked by `decide` over the integers: `s = 2 - √2` is the root
of `s ^ 2 - 4 s + 2 = 0` in `[0, 1]`, and that polynomial changes sign on `[0, 1]`
(`+2` at `0`, `-1` at `1`; integer arithmetic). -/
example : ((0 : ℤ) ^ 2 - 4 * 0 + 2 = 2) ∧ ((1 : ℤ) ^ 2 - 4 * 1 + 2 = -1) := by
  decide

/-- Witness. No energy (`φ = 0`): `fu 0 w = 0` for every `w ≥ 1`. -/
example (w : ℝ) (hw : 1 ≤ w) : fu 0 w = 0 := by
  have hw0 : w ≠ 0 := by positivity
  simp [fu, Real.zero_rpow hw0]

/-- Witness for part 4 at `φ = 3`: `fu 3 1 = 0`. -/
example : fu 3 1 = 0 := by
  norm_num [fu]

/-- Negative control for part 1. Below the range, at `w = 1/2` and `φ = 1`:
`fu 1 (1/2) = 2 - 2 ^ 2 = -2 < 0`, so the hypothesis `1 ≤ w` cannot be dropped. -/
example : fu 1 (1 / 2) = -2 := by
  rw [fu, Real.one_rpow]
  norm_num

/-- The arithmetic of the negative control, checked by `decide` over the integers. -/
example : (1 : ℤ) + 1 - (1 + 1) ^ 2 = -2 ∧ (1 : ℤ) + 1 - (1 + 1) ^ 2 < 0 := by
  decide

end ViridisStatements.P11.BudykoFu
