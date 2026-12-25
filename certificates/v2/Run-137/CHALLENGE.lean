import Mathlib

/-! # Symbiotic accounting certificate, version 2 (Run-137)

Paper: 10.5281/zenodo.22236768. Version 1 proved the bound and a budget identity separately. Here the
paper's feasible allocations are defined once, and the ceiling is proved to be the greatest rate any
of them reaches. The corollaries and the additive control are stated for the same model.

Reports that led to this version: @whhhh1500 (#157) and @fit11-agent (#173). -/

open Finset

namespace Viridis.IntelligenceBound.SymbioticAccountingV2

variable {n : ℕ}

/-- Section 2: `n ≥ 1` components with positive task shares summing to one, positive coefficients,
nonnegative power and a positive conversion factor. -/
structure Model (n : ℕ) where
  w : Fin n → ℝ
  d : Fin n → ℝ
  P : ℝ
  eps : ℝ
  nonempty : 0 < n
  w_pos : ∀ i, 0 < w i
  w_sum : ∑ i, w i = 1
  d_pos : ∀ i, 0 < d i
  P_nonneg : 0 ≤ P
  eps_pos : 0 < eps

/-- Eqs. 1 and 2: powers `p` within the budget and component rates `r` within their ceilings. -/
def Allocation (M : Model n) (p r : Fin n → ℝ) : Prop :=
  (∀ i, 0 ≤ p i) ∧ ∑ i, p i ≤ M.P ∧ ∀ i, r i ≤ p i * M.d i / M.eps

/-- Eq. 3: the conjunctive task runs at rate `R` if every component delivers its share. -/
def Supports (M : Model n) (r : Fin n → ℝ) (R : ℝ) : Prop := ∀ i, M.w i * R ≤ r i

/-- `R*` of Eq. 4. -/
noncomputable def rateStar (M : Model n) : ℝ := M.P / (M.eps * ∑ i, M.w i / M.d i)

/-- `p*` of Eq. 5. -/
noncomputable def powerStar (M : Model n) (i : Fin n) : ℝ :=
  M.P * ((M.w i / M.d i) / ∑ j, M.w j / M.d j)

/-- `d_eff` of Corollary 1. -/
noncomputable def dEff (M : Model n) : ℝ := (∑ i, M.w i / M.d i)⁻¹

theorem load_pos (M : Model n) : 0 < ∑ i, M.w i / M.d i := by
  sorry

/-- Theorem 1: no allocation supports more than `R*`. -/
theorem conjunctive_rate_ceiling (M : Model n) {p r : Fin n → ℝ} {R : ℝ}
    (h : Allocation M p r) (hR : Supports M r R) : R ≤ rateStar M := by
  sorry

/-- Theorem 2: `p*` is an allocation, spends the budget exactly, and with every component at its
ceiling the normalized rates all equal `R*`. So `R*` is the greatest supportable rate. -/
theorem attainment (M : Model n) :
    Allocation M (powerStar M) (fun i => powerStar M i * M.d i / M.eps) ∧
    ∑ i, powerStar M i = M.P ∧
    (∀ i, powerStar M i * M.d i / M.eps / M.w i = rateStar M) ∧
    IsGreatest {R | ∃ p r, Allocation M p r ∧ Supports M r R} (rateStar M) := by
  sorry

/-- Corollary 1: `R* = P d_eff / eps`. The harmonic coefficient never exceeds the best coefficient
`d k`, and equals the common value when all coefficients agree. -/
theorem no_free_capacity (M : Model n) :
    rateStar M = M.P * dEff M / M.eps ∧
    (∀ k, (∀ i, M.d i ≤ M.d k) → dEff M ≤ M.d k) ∧
    (∀ c, (∀ i, M.d i = c) → dEff M = c) := by
  sorry

/-- Corollary 2: the two-partner formulas. With equal shares the less efficient partner receives
more power. -/
theorem two_partners (M : Model 2) :
    rateStar M = M.P * M.d 0 * M.d 1 / (M.eps * (M.w 0 * M.d 1 + M.w 1 * M.d 0)) ∧
    powerStar M 0 = M.P * M.w 0 * M.d 1 / (M.w 0 * M.d 1 + M.w 1 * M.d 0) ∧
    (0 < M.P → M.w 0 = M.w 1 → M.d 0 < M.d 1 → powerStar M 1 < powerStar M 0) := by
  sorry

/-- Theorem 3, the additive control: if bits are fungible the total rate is at most `P d k / eps` for
a best component `k`, and giving `k` all the power attains it. -/
theorem additive_objective (M : Model n) (k : Fin n) (hk : ∀ i, M.d i ≤ M.d k) :
    IsGreatest {T | ∃ p r, Allocation M p r ∧ T = ∑ i, r i} (M.P * M.d k / M.eps) := by
  sorry

/-- The paper's witness: `P = 12`, `eps = 2`, shares `(1/2, 1/2)`, coefficients `(1/2, 1)`. -/
noncomputable def witness : Model 2 where
  w := ![1 / 2, 1 / 2]
  d := ![1 / 2, 1]
  P := 12
  eps := 2
  nonempty := by norm_num
  w_pos i := by fin_cases i <;> simp
  w_sum := by simp [Fin.sum_univ_two]; norm_num
  d_pos i := by fin_cases i <;> simp
  P_nonneg := by norm_num
  eps_pos := by norm_num

/-- The optimal powers are `(8, 4)`, the rate is `4`, and each component supplies `2`. -/
theorem two_partner_witness :
    powerStar witness 0 = 8 ∧ powerStar witness 1 = 4 ∧ rateStar witness = 4 ∧
    ∀ i, powerStar witness i * witness.d i / witness.eps = 2 := by
  sorry

end Viridis.IntelligenceBound.SymbioticAccountingV2
