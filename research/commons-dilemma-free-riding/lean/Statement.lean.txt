import Mathlib

/-!
# P13 · Commons dilemma (linear public-goods game)

Model: `n ≥ 2` players each hold an endowment `e > 0` and contribute `x j ∈ [0, e]` to a common
pool. The pool is multiplied by `r` with `1 < r < n` and shared equally, so player `i` receives
`payoff r e x i = e - x i + (r / n) * ∑ j, x j`
(the linear public-goods game of Isaac, Walker and Thomas 1984).

`Statement` (for every `n ≥ 2`, `1 < r < n`, `0 < e`):
1. unit loss: if `y` agrees with a feasible profile `x` except `y i = x i + d` with `d ≥ 0`, then
   `payoff r e y i = payoff r e x i - d * (1 - r / n)`;
2. free-riding pays: for a feasible `x` with `x i > 0`, setting player `i`'s contribution to `0`
   (others unchanged) strictly raises player `i`'s payoff;
3. cooperation pays the group: with everyone contributing `e` each payoff is `r * e`; with nobody
   contributing each payoff is `e`; and `e < r * e`.

This is arithmetic over real numbers only. Payoffs are money-like and linear, play is one-shot,
and `r` and `e` are inputs. No claim is made about how real people behave, or about any co-op,
governance rule or payment scheme.
-/

namespace ViridisStatements.P13.CommonsDilemma

/-- Payoff of player `i` in the linear public-goods game with multiplier `r`, endowment `e` and
contribution profile `x`. -/
noncomputable def payoff {n : ℕ} (r e : ℝ) (x : Fin n → ℝ) (i : Fin n) : ℝ :=
  e - x i + (r / n) * ∑ j, x j

/-- **Proposed sealed target `P13.CommonsDilemma`.** -/
def Statement : Prop :=
  ∀ (n : ℕ) (r e : ℝ), 2 ≤ n → 1 < r → r < n → 0 < e →
    -- 1. unit loss
    (∀ (x y : Fin n → ℝ) (i : Fin n) (d : ℝ), (∀ j, 0 ≤ x j ∧ x j ≤ e) → 0 ≤ d →
        y i = x i + d → (∀ j, j ≠ i → y j = x j) →
        payoff r e y i = payoff r e x i - d * (1 - r / n)) ∧
    -- 2. free-riding pays
    (∀ (x : Fin n → ℝ) (i : Fin n), (∀ j, 0 ≤ x j ∧ x j ≤ e) → 0 < x i →
        payoff r e x i < payoff r e (Function.update x i 0) i) ∧
    -- 3. cooperation pays the group
    ((∀ i : Fin n, payoff r e (fun _ : Fin n => e) i = r * e) ∧
      (∀ i : Fin n, payoff r e (fun _ : Fin n => 0) i = e) ∧
      e < r * e)

/-! ## Sanity checks -/

/-- Witness (`n = 4`, `r = 2`, `e = 10`): when all contribute fully, each player gets `20`. -/
example : ∀ i : Fin 4, payoff (n := 4) 2 10 (fun _ => 10) i = 20 := by
  intro i
  norm_num [payoff, Fin.sum_univ_four]

/-- Witness (`n = 4`, `r = 2`, `e = 10`): when nobody contributes, each player gets `10 < 20`. -/
example : ∀ i : Fin 4, payoff (n := 4) 2 10 (fun _ => 0) i = 10 := by
  intro i
  norm_num [payoff]

/-- Witness: player `0` keeps everything while the other three contribute `10` each; player `0`
gets `10 + (2/4) * 30 = 25 > 20`. -/
example : payoff (n := 4) 2 10 ![0, 10, 10, 10] 0 = 25 ∧
    payoff (n := 4) 2 10 (fun _ => 10) 0 < payoff (n := 4) 2 10 ![0, 10, 10, 10] 0 := by
  simp [payoff, Fin.sum_univ_four]
  norm_num

/-- The free-rider profile is `Function.update` of full contribution at player `0`. -/
example : Function.update (fun _ : Fin 4 => (10 : ℝ)) 0 0 = ![0, 10, 10, 10] := by
  funext j
  fin_cases j <;> simp [Function.update]

/-- Each unit contributed costs the contributor `1 - r/n = 1/2` at `n = 4`, `r = 2`. -/
example : (1 : ℝ) - 2 / (4 : ℕ) = 1 / 2 := by
  norm_num

/-- Negative control (`r ≥ n`): with `n = 2`, `r = 3`, `e = 1`, player `0` contributing `1` gets
`3/2`, but after dropping to `0` gets only `1`, so free-riding no longer pays and part 2 fails
without `r < n`. -/
example : payoff (n := 2) 3 1 (Function.update ![1, 0] 0 0) 0 < payoff (n := 2) 3 1 ![1, 0] 0 := by
  norm_num [payoff, Fin.sum_univ_two, Function.update]

/-- Negative control (`r = n`): with `n = 2`, `r = 2`, `e = 1`, dropping a contribution of `1`
leaves the payoff unchanged, so the strict gain in part 2 fails at `r = n`. -/
example : payoff (n := 2) 2 1 (Function.update ![1, 0] 0 0) 0 = payoff (n := 2) 2 1 ![1, 0] 0 := by
  norm_num [payoff, Fin.sum_univ_two, Function.update]

end ViridisStatements.P13.CommonsDilemma
