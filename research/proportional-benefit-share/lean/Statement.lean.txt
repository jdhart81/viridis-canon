import Mathlib

/-!
# P13 · Proportional benefit sharing

Model: a co-op of `n` members; member `j` contributes `c j ≥ 0`, with total `C = ∑ j, c j > 0`,
and the co-op earns a value `V ≥ 0` measured in the same unit as the contributions. The
proportional rule pays member `i` the share `share V c i = V * c i / C`.

`Statement` (for every `n`, `c` with `0 ≤ c j`, `0 < ∑ j, c j`, and `0 ≤ V`):
1. budget balance: `∑ i, share V c i = V`;
2. monotone: if `c i ≤ c j` then `share V c i ≤ share V c j`;
3. nobody loses: if `∑ j, c j ≤ V` then `c i ≤ share V c i` for every `i`.

This is the proportional rule of the cost- and surplus-sharing literature (Moulin). It is
arithmetic over real numbers only: the rule ignores need and any effort not counted in `c`, and
no claim is made about any real co-op, payment scheme or social outcome.
-/

namespace ViridisStatements.P13.ProportionalShare

/-- Proportional share of member `i` in value `V` given contributions `c`. -/
noncomputable def share {n : ℕ} (V : ℝ) (c : Fin n → ℝ) (i : Fin n) : ℝ :=
  V * c i / ∑ j, c j

/-- **Proposed sealed target `P13.ProportionalShare`.** -/
def Statement : Prop :=
  ∀ (n : ℕ) (c : Fin n → ℝ) (V : ℝ), (∀ j, 0 ≤ c j) → 0 < ∑ j, c j → 0 ≤ V →
    -- 1. budget balance
    (∑ i, share V c i = V) ∧
    -- 2. monotone
    (∀ i j, c i ≤ c j → share V c i ≤ share V c j) ∧
    -- 3. nobody loses
    (∑ j, c j ≤ V → ∀ i, c i ≤ share V c i)

/-! ## Sanity checks -/

/-- Witness: contributions `1` and `3` with `V = 8` give shares `2` and `6`. -/
example : share (n := 2) 8 ![1, 3] 0 = 2 ∧ share (n := 2) 8 ![1, 3] 1 = 6 := by
  norm_num [share, Fin.sum_univ_two]

/-- Witness: the shares add up to `V = 8` and each member gets back at least what they put in. -/
example : ∑ i, share (n := 2) 8 ![1, 3] i = 8 ∧
    (1 : ℝ) ≤ share (n := 2) 8 ![1, 3] 0 ∧ (3 : ℝ) ≤ share (n := 2) 8 ![1, 3] 1 := by
  norm_num [share, Fin.sum_univ_two]

/-- Negative control: an equal split `V / n` of `V = 4.4` between contributions `1` and `3` pays
`2.2` each, so the second member loses `0.8` even though `V ≥ C = 4`; part 3 fails for the equal
split. -/
example : (4.4 : ℝ) / 2 = 2.2 ∧ (4 : ℝ) ≤ 4.4 ∧ (4.4 : ℝ) / 2 < 3 ∧ 3 - (4.4 : ℝ) / 2 = 0.8 := by
  norm_num

/-- The proportional rule passes the same case: `V = 4.4`, contributions `1` and `3` give shares
`1.1` and `3.3`, each at least the contribution. -/
example : share (n := 2) 4.4 ![1, 3] 0 = 1.1 ∧ share (n := 2) 4.4 ![1, 3] 1 = 3.3 := by
  norm_num [share, Fin.sum_univ_two]

/-- Negative control for part 3's hypothesis: with `V = 2 < C = 4`, the member who put in `3`
gets back only `1.5`. -/
example : share (n := 2) 2 ![1, 3] 1 < 3 := by
  norm_num [share, Fin.sum_univ_two]

end ViridisStatements.P13.ProportionalShare
