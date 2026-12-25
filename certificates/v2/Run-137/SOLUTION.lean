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

theorem load_pos (M : Model n) : 0 < ∑ i, M.w i / M.d i :=
  Finset.sum_pos (fun i _ => div_pos (M.w_pos i) (M.d_pos i)) ⟨⟨0, M.nonempty⟩, Finset.mem_univ _⟩

/-- Theorem 1: no allocation supports more than `R*`. -/
theorem conjunctive_rate_ceiling (M : Model n) {p r : Fin n → ℝ} {R : ℝ}
    (h : Allocation M p r) (hR : Supports M r R) : R ≤ rateStar M := by
  have hS := load_pos M
  have h1 : ∀ i, M.eps * R * (M.w i / M.d i) ≤ p i := fun i => by
    have a := (hR i).trans (h.2.2 i)
    rw [le_div_iff₀ M.eps_pos] at a
    rw [← mul_div_assoc, div_le_iff₀ (M.d_pos i)]
    linarith
  have h2 := (Finset.sum_le_sum fun i (_ : i ∈ univ) => h1 i).trans h.2.1
  rw [← Finset.mul_sum] at h2
  unfold rateStar
  rw [le_div_iff₀ (mul_pos M.eps_pos hS)]
  linarith

/-- Theorem 2: `p*` is an allocation, spends the budget exactly, and with every component at its
ceiling the normalized rates all equal `R*`. So `R*` is the greatest supportable rate. -/
theorem attainment (M : Model n) :
    Allocation M (powerStar M) (fun i => powerStar M i * M.d i / M.eps) ∧
    ∑ i, powerStar M i = M.P ∧
    (∀ i, powerStar M i * M.d i / M.eps / M.w i = rateStar M) ∧
    IsGreatest {R | ∃ p r, Allocation M p r ∧ Supports M r R} (rateStar M) := by
  have hS := load_pos M
  have hsum : ∑ i, powerStar M i = M.P := by
    unfold powerStar
    rw [← Finset.mul_sum, ← Finset.sum_div, div_self hS.ne', mul_one]
  have hA : Allocation M (powerStar M) (fun i => powerStar M i * M.d i / M.eps) :=
    ⟨fun i => mul_nonneg M.P_nonneg (div_nonneg (div_pos (M.w_pos i) (M.d_pos i)).le hS.le),
      hsum.le, fun _ => le_rfl⟩
  have hN : ∀ i, powerStar M i * M.d i / M.eps / M.w i = rateStar M := fun i => by
    have a := (M.w_pos i).ne'
    have b := (M.d_pos i).ne'
    have c := M.eps_pos.ne'
    have e := hS.ne'
    unfold powerStar rateStar
    field_simp
  refine ⟨hA, hsum, hN, ⟨_, _, hA, fun i => ?_⟩, fun R ⟨p, r, h, hR⟩ => conjunctive_rate_ceiling M h hR⟩
  rw [← hN i, mul_div_cancel₀ _ (M.w_pos i).ne']

/-- Corollary 1: `R* = P d_eff / eps`. The harmonic coefficient never exceeds the best coefficient
`d k`, and equals the common value when all coefficients agree. -/
theorem no_free_capacity (M : Model n) :
    rateStar M = M.P * dEff M / M.eps ∧
    (∀ k, (∀ i, M.d i ≤ M.d k) → dEff M ≤ M.d k) ∧
    (∀ c, (∀ i, M.d i = c) → dEff M = c) := by
  have hS := load_pos M
  refine ⟨?_, fun k hk => ?_, fun c hc => ?_⟩
  · unfold rateStar dEff
    have := M.eps_pos.ne'
    have := hS.ne'
    field_simp
  · unfold dEff
    rw [inv_le_comm₀ hS (M.d_pos k)]
    calc (M.d k)⁻¹ = ∑ i, M.w i / M.d k := by rw [← Finset.sum_div, M.w_sum, one_div]
      _ ≤ ∑ i, M.w i / M.d i :=
        Finset.sum_le_sum fun i _ => div_le_div_of_nonneg_left (M.w_pos i).le (M.d_pos i) (hk i)
  · unfold dEff
    simp_rw [hc]
    rw [← Finset.sum_div, M.w_sum, one_div, inv_inv]

/-- Corollary 2: the two-partner formulas. With equal shares the less efficient partner receives
more power. -/
theorem two_partners (M : Model 2) :
    rateStar M = M.P * M.d 0 * M.d 1 / (M.eps * (M.w 0 * M.d 1 + M.w 1 * M.d 0)) ∧
    powerStar M 0 = M.P * M.w 0 * M.d 1 / (M.w 0 * M.d 1 + M.w 1 * M.d 0) ∧
    (0 < M.P → M.w 0 = M.w 1 → M.d 0 < M.d 1 → powerStar M 1 < powerStar M 0) := by
  have a := M.d_pos 0
  have b := M.d_pos 1
  have c := M.w_pos 0
  have d := M.w_pos 1
  have e := M.eps_pos
  have hs : 0 < M.w 0 * M.d 1 + M.w 1 * M.d 0 := by positivity
  have hS : ∑ i, M.w i / M.d i = (M.w 0 * M.d 1 + M.w 1 * M.d 0) / (M.d 0 * M.d 1) := by
    rw [Fin.sum_univ_two]; field_simp
  refine ⟨?_, ?_, fun hP hw hd => ?_⟩
  · unfold rateStar; rw [hS]; field_simp
  · unfold powerStar; rw [hS]; field_simp
  · unfold powerStar
    have hL := load_pos M
    refine mul_lt_mul_of_pos_left (div_lt_div_of_pos_right ?_ hL) hP
    rw [hw]
    exact div_lt_div_of_pos_left d a hd

/-- Theorem 3, the additive control: if bits are fungible the total rate is at most `P d k / eps` for
a best component `k`, and giving `k` all the power attains it. -/
theorem additive_objective (M : Model n) (k : Fin n) (hk : ∀ i, M.d i ≤ M.d k) :
    IsGreatest {T | ∃ p r, Allocation M p r ∧ T = ∑ i, r i} (M.P * M.d k / M.eps) := by
  constructor
  · refine ⟨fun i => if i = k then M.P else 0, fun i => (if i = k then M.P else 0) * M.d i / M.eps,
      ⟨fun i => ?_, by simp, fun _ => le_rfl⟩, by simp [ite_mul, ite_div]⟩
    simp only
    split_ifs
    · exact M.P_nonneg
    · exact le_rfl
  · rintro T ⟨p, r, h, rfl⟩
    calc ∑ i, r i ≤ ∑ i, p i * (M.d k / M.eps) := by
          refine Finset.sum_le_sum fun i _ => (h.2.2 i).trans ?_
          rw [mul_div_assoc]
          exact mul_le_mul_of_nonneg_left (div_le_div_of_nonneg_right (hk i) M.eps_pos.le) (h.1 i)
      _ = (∑ i, p i) * (M.d k / M.eps) := by rw [Finset.sum_mul]
      _ ≤ M.P * (M.d k / M.eps) :=
          mul_le_mul_of_nonneg_right h.2.1 (div_pos (M.d_pos k) M.eps_pos).le
      _ = M.P * M.d k / M.eps := by ring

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
  have hs : ∑ i, witness.w i / witness.d i = 3 / 2 := by
    rw [Fin.sum_univ_two]; simp [witness]; norm_num
  have h0 : powerStar witness 0 = 8 := by unfold powerStar; rw [hs]; simp [witness]; norm_num
  have h1 : powerStar witness 1 = 4 := by unfold powerStar; rw [hs]; simp [witness]; norm_num
  refine ⟨h0, h1, by unfold rateStar; rw [hs]; simp [witness]; norm_num, fun i => ?_⟩
  fin_cases i
  · show powerStar witness 0 * _ / _ = _
    rw [h0]; simp [witness]; norm_num
  · show powerStar witness 1 * _ / _ = _
    rw [h1]; simp [witness]; norm_num

end Viridis.IntelligenceBound.SymbioticAccountingV2
