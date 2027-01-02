import Mathlib

/-!
# P9 · Soil turnover: steady state and geometric approach of a one-pool model

Model (an assumption about soils, not a result): the soil carbon stock `C` of a site changes once
a year by `C' = C + I - k * C`, with a constant yearly carbon input `I ≥ 0` and a constant
fraction `k` of the stock decomposed each year, `0 < k ≤ 1` (single pool, first-order decay; Jenny
1941, Olson 1963). The input `I` and the rate `k` are field quantities supplied from outside; the
module says nothing about their values. It is about the yearly recursion only, not a
continuous-time model.

Definitions:
* `step k I C = C + I - k * C`, one year of the model;
* `stock k I n C = (step k I)^[n] C`, the stock after `n` years from the initial stock `C`;
* `steady k I = I / k`, the candidate steady state.

`Statement`, each part for all real `k`, `I` with `0 < k`, `k ≤ 1` and `0 ≤ I`:
1. steady state: `step k I (steady k I) = steady k I`;
2. closed form: `stock k I n C - steady k I = (1 - k) ^ n * (C - steady k I)`;
3. monotone approach: `|stock k I n C - steady k I| ≤ |C - steady k I|`, and if
   `C ≤ steady k I` then `stock k I n C ≤ stock k I (n + 1) C ≤ steady k I`;
4. sensitivity: the steady state rises strictly with the input, and for `0 < I` falls strictly
   with the turnover rate.
-/

namespace ViridisStatements.P9.SoilTurnover

/-- One year of the one-pool model: input `I` added, a fraction `k` of the stock `C` decomposed. -/
def step (k I C : ℝ) : ℝ :=
  C + I - k * C

/-- The stock after `n` years starting from the stock `C`. -/
def stock (k I : ℝ) (n : ℕ) (C : ℝ) : ℝ :=
  (step k I)^[n] C

/-- The steady state `I / k`. -/
noncomputable def steady (k I : ℝ) : ℝ :=
  I / k

/-- **Proposed sealed target `P9.SoilTurnover`.** Four parts, each for all real `k`, `I` with
`0 < k ≤ 1` and `0 ≤ I`: (1) `I / k` is a fixed point of the yearly step; (2) the gap to it
after `n` years is `(1 - k) ^ n` times the initial gap; (3) the gap never grows, and a stock at
or below the steady state rises every year without passing it; (4) the steady state rises with
the input and, for positive input, falls with the turnover rate. -/
def Statement : Prop :=
  -- (1) steady state
  (∀ k I : ℝ, 0 < k → k ≤ 1 → 0 ≤ I →
      step k I (steady k I) = steady k I) ∧
  -- (2) closed form
  (∀ k I : ℝ, 0 < k → k ≤ 1 → 0 ≤ I →
      ∀ (n : ℕ) (C : ℝ), stock k I n C - steady k I = (1 - k) ^ n * (C - steady k I)) ∧
  -- (3) monotone approach
  (∀ k I : ℝ, 0 < k → k ≤ 1 → 0 ≤ I →
      ∀ (n : ℕ) (C : ℝ),
        |stock k I n C - steady k I| ≤ |C - steady k I| ∧
        (C ≤ steady k I →
          stock k I n C ≤ stock k I (n + 1) C ∧ stock k I (n + 1) C ≤ steady k I)) ∧
  -- (4) sensitivity
  (∀ k I : ℝ, 0 < k → k ≤ 1 → 0 ≤ I →
      (∀ I' : ℝ, I < I' → steady k I < steady k I') ∧
      (∀ k' : ℝ, k < k' → 0 < I → steady k' I < steady k I))

/-! ## Sanity checks

Over `ℝ` equality is not decidable, so the checks on the definitions are closed by `norm_num`
after unfolding, as in the other sealed modules over `ℝ`. The same arithmetic is then repeated
over `ℤ`, with denominators cleared, and closed by `decide`. -/

/-- Witness: `k = 1/2`, `I = 1` gives the steady state `1 / (1/2) = 2`. -/
example : steady (1 / 2) 1 = 2 := by
  norm_num [steady]

/-- Witness: from `C = 0` with `k = 1/2`, `I = 1` the stocks after one and two years are `1`
and `3/2`. -/
example : stock (1 / 2) 1 1 0 = 1 ∧ stock (1 / 2) 1 2 0 = 3 / 2 := by
  refine ⟨?_, ?_⟩ <;> norm_num [stock, step]

/-- Witness for the closed form at `n = 1`: `1 - 2 = (1/2) * (0 - 2)`. -/
example : stock (1 / 2) 1 1 0 - steady (1 / 2) 1 = (1 - 1 / 2) ^ 1 * (0 - steady (1 / 2) 1) := by
  norm_num [stock, step, steady]

/-- Witness for part 3: from `C = 0 ≤ 2` the stocks `0, 1, 3/2` rise and stay at most `2`. -/
example : stock (1 / 2) 1 0 0 ≤ stock (1 / 2) 1 1 0 ∧ stock (1 / 2) 1 1 0 ≤ stock (1 / 2) 1 2 0 ∧
    stock (1 / 2) 1 2 0 ≤ steady (1 / 2) 1 := by
  refine ⟨?_, ?_, ?_⟩ <;> norm_num [stock, step, steady]

/-- Negative control: part 3 needs `k ≤ 1`. With `k = 2`, `I = 1` the steady state is `1/2`, and
from `C = 0 ≤ 1/2` the stocks are `1`, then `0`: the first year overshoots the steady state and
the second year falls, so the approach is not monotone. -/
example : steady 2 1 = 1 / 2 ∧ stock 2 1 1 0 = 1 ∧ stock 2 1 2 0 = 0 ∧
    steady 2 1 < stock 2 1 1 0 ∧ stock 2 1 2 0 < stock 2 1 1 0 := by
  refine ⟨?_, ?_, ?_, ?_, ?_⟩ <;> norm_num [stock, step, steady]

/-- Negative control: the second half of part 4 needs `0 < I`. With `I = 0` the steady state is
`0` for every rate, so it does not fall strictly from `k = 1/2` to `k = 1`. -/
example : steady 1 0 = steady (1 / 2) 0 := by
  simp [steady]

/-- Integer mirror of the witnesses, closed by `decide` (rational `decide` does not reduce in
the kernel, so the stock is counted in half-units `D = 2 * C`, the input is `2` half-units and the
step is `D + 2 - D / 2`, exact on the even values used). The steady state `4` half-units (`= 2`) is
a fixed point, and from `D = 0` the stocks are `2` and `3` half-units (`1` and `3/2`), with gap
`2 - 4 = (0 - 4) / 2` after one year. -/
example : (4 : ℤ) + 2 - 4 / 2 = 4 ∧ (0 : ℤ) + 2 - 0 / 2 = 2 ∧ (2 : ℤ) + 2 - 2 / 2 = 3 ∧
    (2 : ℤ) - 4 = (0 - 4) / 2 ∧ (0 : ℤ) ≤ 2 ∧ (2 : ℤ) ≤ 3 ∧ (3 : ℤ) ≤ 4 := by
  decide

/-- Integer mirror of the negative control, closed by `decide`: with `k = 2`, `I = 1` the step is
`C + 1 - 2 * C`; from `0` the stocks are `1` and `0`. The first is above the steady state `1/2`
(that is, `1 < 2 * 1`) and the second is below the first. -/
example : (0 : ℤ) + 1 - 2 * 0 = 1 ∧ (1 : ℤ) + 1 - 2 * 1 = 0 ∧ (1 : ℤ) < 2 * 1 ∧ (0 : ℤ) < 1 := by
  decide

end ViridisStatements.P9.SoilTurnover
