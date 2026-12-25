import Mathlib

/-! # Sufficient sanitization, version 2 (Run-135)

Paper: 10.5281/zenodo.22236775. Version 1 worked with seven real numbers standing in for entropies
and assumed that the residual information is nonnegative. Here `X`, `Y` and `A` are random variables
on a finite probability space, `S = f X`, every entropy is computed from the law, and
nonnegativity is proved.

Reports that led to this version: @radov23-source (#154) and @fit11-agent (#180). -/

open Finset

namespace Viridis.Applications.SufficientSanitizationV2

/-- A finite probability space. -/
structure FiniteLaw (Ω : Type*) [Fintype Ω] where
  p : Ω → ℝ
  nonneg : ∀ ω, 0 ≤ p ω
  total : ∑ ω, p ω = 1

variable {Ω α β γ σ : Type*} [Fintype Ω] [Fintype α] [Fintype β] [Fintype γ] [Fintype σ]
  [DecidableEq α] [DecidableEq β] [DecidableEq γ] [DecidableEq σ]

/-- `P(X = a)`. -/
def prob (P : FiniteLaw Ω) (X : Ω → α) (a : α) : ℝ := ∑ ω with X ω = a, P.p ω

/-- Shannon entropy of `X`, in bits. -/
noncomputable def H (P : FiniteLaw Ω) (X : Ω → α) : ℝ := -∑ a, prob P X a * Real.logb 2 (prob P X a)

/-- `H(X | S)`. -/
noncomputable def Hcond (P : FiniteLaw Ω) (X : Ω → α) (S : Ω → σ) : ℝ :=
  H P (fun ω => (X ω, S ω)) - H P S

/-- `I(Y; X)`. -/
noncomputable def I (P : FiniteLaw Ω) (Y : Ω → β) (X : Ω → α) : ℝ :=
  H P Y + H P X - H P (fun ω => (Y ω, X ω))

/-- `I(Y; X | S)`. -/
noncomputable def Icond (P : FiniteLaw Ω) (Y : Ω → β) (X : Ω → α) (S : Ω → σ) : ℝ :=
  H P (fun ω => (Y ω, S ω)) + H P (fun ω => (X ω, S ω)) - H P S - H P (fun ω => (Y ω, X ω, S ω))

omit [Fintype α] in
theorem prob_nonneg (P : FiniteLaw Ω) (X : Ω → α) (a : α) : 0 ≤ prob P X a :=
  Finset.sum_nonneg fun ω _ => P.nonneg ω

theorem prob_total (P : FiniteLaw Ω) (X : Ω → α) : ∑ a, prob P X a = 1 := by
  unfold prob; rw [Finset.sum_fiberwise]; exact P.total

/-- Expectations over the value of `X` are sums over outcomes. -/
theorem sum_prob_mul (P : FiniteLaw Ω) (X : Ω → α) (g : α → ℝ) :
    ∑ a, prob P X a * g a = ∑ ω, P.p ω * g (X ω) := by
  unfold prob
  simp_rw [Finset.sum_mul]
  rw [← Finset.sum_fiberwise (s := univ) (g := X) (f := fun ω => P.p ω * g (X ω))]
  refine Finset.sum_congr rfl fun a _ => Finset.sum_congr rfl fun ω h => ?_
  rw [(Finset.mem_filter.mp h).2]

theorem H_eq (P : FiniteLaw Ω) (X : Ω → α) :
    H P X = -∑ ω, P.p ω * Real.logb 2 (prob P X (X ω)) := by
  unfold H; rw [sum_prob_mul P X fun a => Real.logb 2 (prob P X a)]

omit [Fintype α] [Fintype β] in
/-- Adjoining a function of `X` changes no probability. -/
theorem prob_congr (P : FiniteLaw Ω) (X : Ω → α) (Z : Ω → β)
    (h : ∀ ω ω', X ω = X ω' ↔ Z ω = Z ω') (ω : Ω) : prob P X (X ω) = prob P Z (Z ω) := by
  unfold prob
  exact Finset.sum_congr (Finset.filter_congr fun ω' _ => h ω' ω) fun _ _ => rfl

/-- Two variables that carry the same information have the same entropy. -/
theorem H_congr (P : FiniteLaw Ω) (X : Ω → α) (Z : Ω → β)
    (h : ∀ ω ω', X ω = X ω' ↔ Z ω = Z ω') : H P X = H P Z := by
  rw [H_eq, H_eq]
  simp_rw [prob_congr P X Z h]

omit [Fintype α] in
theorem prob_pos (P : FiniteLaw Ω) (X : Ω → α) {ω : Ω} (h : 0 < P.p ω) : 0 < prob P X (X ω) :=
  lt_of_lt_of_le h (Finset.single_le_sum (f := P.p) (fun ω _ => P.nonneg ω) (by simp))

omit [Fintype α] in
theorem prob_marginal (P : FiniteLaw Ω) (X : Ω → α) (S : Ω → σ) (a : α) :
    ∑ s, prob P (fun ω => (X ω, S ω)) (a, s) = prob P X a := by
  unfold prob
  rw [← Finset.sum_fiberwise (s := univ.filter fun ω => X ω = a) (g := S)]
  refine Finset.sum_congr rfl fun s _ => Finset.sum_congr ?_ fun _ _ => rfl
  ext ω; simp

omit [Fintype σ] in
theorem prob_marginal' (P : FiniteLaw Ω) (X : Ω → α) (S : Ω → σ) (s : σ) :
    ∑ a, prob P (fun ω => (X ω, S ω)) (a, s) = prob P S s := by
  unfold prob
  rw [← Finset.sum_fiberwise (s := univ.filter fun ω => S ω = s) (g := X)]
  refine Finset.sum_congr rfl fun a _ => Finset.sum_congr ?_ fun _ _ => rfl
  ext ω; simp [and_comm]

/-- `I(Y; X | S) ≥ 0` for every finite law. Version 1 assumed this. -/
theorem conditional_information_nonneg (P : FiniteLaw Ω) (Y : Ω → β) (X : Ω → α) (S : Ω → σ) :
    0 ≤ Icond P Y X S := by
  set T : Ω → β × α × σ := fun ω => (Y ω, X ω, S ω) with hT
  set r : β × α × σ → ℝ := fun t =>
    prob P (fun ω => (Y ω, S ω)) (t.1, t.2.2) * prob P (fun ω => (X ω, S ω)) t.2 / prob P S t.2.2 with hr
  have hr0 : ∀ t, 0 ≤ r t := fun t =>
    div_nonneg (mul_nonneg (prob_nonneg _ _ _) (prob_nonneg _ _ _)) (prob_nonneg _ _ _)
  -- the comparison law has total mass at most one
  have hmass : ∑ t, r t ≤ 1 := by
    rw [Fintype.sum_prod_type]
    simp_rw [Fintype.sum_prod_type]
    rw [Finset.sum_comm]
    have : ∀ a : α, ∑ y : β, ∑ s : σ, r (y, a, s)
        = ∑ s : σ, prob P S s * prob P (fun ω => (X ω, S ω)) (a, s) / prob P S s := by
      intro a
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun s _ => ?_
      simp only [hr]
      rw [← Finset.sum_div, ← Finset.sum_mul, prob_marginal']
    simp_rw [this]
    calc ∑ a : α, ∑ s : σ, prob P S s * prob P (fun ω => (X ω, S ω)) (a, s) / prob P S s
        ≤ ∑ a : α, ∑ s : σ, prob P (fun ω => (X ω, S ω)) (a, s) := by
          refine Finset.sum_le_sum fun a _ => Finset.sum_le_sum fun s _ => ?_
          rcases eq_or_ne (prob P S s) 0 with h | h
          · rw [h]; simp [prob_nonneg]
          · rw [mul_div_cancel_left₀ _ h]
      _ = 1 := by simp_rw [prob_marginal]; exact prob_total P X
  have hlog : (0 : ℝ) < Real.log 2 := Real.log_pos one_lt_two
  -- pointwise `log u ≤ u - 1`
  have hpt : ∀ ω, P.p ω * (Real.logb 2 (r (T ω)) - Real.logb 2 (prob P T (T ω)))
      ≤ P.p ω * ((r (T ω) / prob P T (T ω) - 1) / Real.log 2) := by
    intro ω
    rcases (P.nonneg ω).eq_or_lt with h | h
    · rw [← h]; simp
    · refine mul_le_mul_of_nonneg_left ?_ h.le
      have h1 := prob_pos P T h
      have h2 : 0 < r (T ω) := div_pos (mul_pos (prob_pos P (fun ω => (Y ω, S ω)) h)
        (prob_pos P (fun ω => (X ω, S ω)) h)) (prob_pos P S h)
      rw [Real.logb, Real.logb, ← sub_div, ← Real.log_div h2.ne' h1.ne']
      exact div_le_div_of_nonneg_right (Real.log_le_sub_one_of_pos (div_pos h2 h1)) hlog.le
  have hsum := Finset.sum_le_sum fun ω (_ : ω ∈ univ) => hpt ω
  have hright : ∑ ω, P.p ω * ((r (T ω) / prob P T (T ω) - 1) / Real.log 2) ≤ 0 := by
    rw [← sum_prob_mul P T fun t => (r t / prob P T t - 1) / Real.log 2]
    have : ∀ t, prob P T t * ((r t / prob P T t - 1) / Real.log 2)
        ≤ (r t - prob P T t) / Real.log 2 := by
      intro t
      rw [← mul_div_assoc]
      refine div_le_div_of_nonneg_right ?_ hlog.le
      rcases eq_or_ne (prob P T t) 0 with h | h
      · rw [h]; simp [hr0]
      · rw [mul_sub, mul_div_cancel₀ _ h, mul_one]
    refine (Finset.sum_le_sum fun t _ => this t).trans ?_
    rw [← Finset.sum_div, Finset.sum_sub_distrib, prob_total]
    exact div_nonpos_of_nonpos_of_nonneg (by linarith) hlog.le
  have hleft : ∑ ω, P.p ω * (Real.logb 2 (r (T ω)) - Real.logb 2 (prob P T (T ω)))
      = -Icond P Y X S := by
    unfold Icond
    rw [H_eq, H_eq, H_eq, H_eq]
    rw [show ∀ a b c d : ℝ, -(-a + -b - -c - -d) = a + b - c - d by intros; ring]
    rw [← Finset.sum_add_distrib, ← Finset.sum_sub_distrib, ← Finset.sum_sub_distrib]
    refine Finset.sum_congr rfl fun ω _ => ?_
    rcases (P.nonneg ω).eq_or_lt with h | h
    · rw [← h]; simp
    · have a := prob_pos P (fun ω => (Y ω, S ω)) h
      have b := prob_pos P (fun ω => (X ω, S ω)) h
      have c := prob_pos P S h
      simp only [hr, hT]
      rw [Real.logb_div (mul_pos a b).ne' c.ne', Real.logb_mul a.ne' b.ne']
      ring
  linarith

/-- Theorem 1 (claim C1): `I(Y;X) = I(Y;S) + I(Y;X|S)` for `S = f X`, so the relevance loss equals
`I(Y;X|S)` and is nonnegative. -/
theorem relevance_accounting (P : FiniteLaw Ω) (Y : Ω → β) (X : Ω → α) (f : α → σ) :
    I P Y X = I P Y (fun ω => f (X ω)) + Icond P Y X (fun ω => f (X ω)) ∧
    I P Y X - I P Y (fun ω => f (X ω)) = Icond P Y X (fun ω => f (X ω)) ∧
    0 ≤ I P Y X - I P Y (fun ω => f (X ω)) := by
  have h1 : H P (fun ω => (X ω, f (X ω))) = H P X :=
    H_congr P _ _ fun ω ω' => by simp only [Prod.mk.injEq]; exact ⟨fun h => h.1, fun h => ⟨h, by rw [h]⟩⟩
  have h2 : H P (fun ω => (Y ω, X ω, f (X ω))) = H P (fun ω => (Y ω, X ω)) :=
    H_congr P _ _ fun ω ω' => by
      simp only [Prod.mk.injEq]; exact ⟨fun h => ⟨h.1, h.2.1⟩, fun h => ⟨h.1, h.2, by rw [h.2]⟩⟩
  have h3 : I P Y X = I P Y (fun ω => f (X ω)) + Icond P Y X (fun ω => f (X ω)) := by
    unfold I Icond; rw [h1, h2]; ring
  have h4 := conditional_information_nonneg P Y X (fun ω => f (X ω))
  exact ⟨h3, by linarith, by linarith⟩

/-- Theorem 1, consequences (claim C3): exact sufficiency keeps all task relevance, and
`δ`-sufficiency loses at most `δ` bits. -/
theorem sufficiency (P : FiniteLaw Ω) (Y : Ω → β) (X : Ω → α) (f : α → σ) (δ : ℝ) :
    (Icond P Y X (fun ω => f (X ω)) = 0 → I P Y (fun ω => f (X ω)) = I P Y X) ∧
    (Icond P Y X (fun ω => f (X ω)) ≤ δ → I P Y X - I P Y (fun ω => f (X ω)) ≤ δ) := by
  have h := (relevance_accounting P Y X f).2.1
  exact ⟨fun h0 => by linarith, fun h0 => by linarith⟩

/-- Theorem 2 (claims C2 and C5): `H(X) = H(S) + H(X|S)`, so under the paper's erasure model, where erasing
`h` bits at temperature `T` costs at least `kB T ln 2 · h`, the two floors differ by
`kB T ln 2 · H(X|S)`. -/
theorem memory_accounting (P : FiniteLaw Ω) (X : Ω → α) (f : α → σ) (kB T : ℝ) :
    H P X = H P (fun ω => f (X ω)) + Hcond P X (fun ω => f (X ω)) ∧
    kB * T * Real.log 2 * H P X - kB * T * Real.log 2 * H P (fun ω => f (X ω))
      = kB * T * Real.log 2 * Hcond P X (fun ω => f (X ω)) := by
  have h1 : H P (fun ω => (X ω, f (X ω))) = H P X :=
    H_congr P _ _ fun ω ω' => by simp only [Prod.mk.injEq]; exact ⟨fun h => h.1, fun h => ⟨h, by rw [h]⟩⟩
  constructor
  · unfold Hcond; rw [h1]; ring
  · unfold Hcond; rw [h1]; ring

/-- Proposition 1 (claim C6): sanitizing never increases leakage about a sensitive attribute `A`, and it need
not reduce it: an invertible sanitizer leaks exactly as much, and discards nothing. -/
theorem declared_leakage (P : FiniteLaw Ω) (A : Ω → γ) (X : Ω → α) (f : α → σ) :
    I P A (fun ω => f (X ω)) ≤ I P A X ∧
    (Function.Injective f → I P A (fun ω => f (X ω)) = I P A X ∧ Hcond P X (fun ω => f (X ω)) = 0) := by
  refine ⟨by linarith [(relevance_accounting P A X f).2.2], fun hf => ?_⟩
  have h1 : H P (fun ω => f (X ω)) = H P X := H_congr P _ _ fun ω ω' => hf.eq_iff
  have h2 : H P (fun ω => (A ω, f (X ω))) = H P (fun ω => (A ω, X ω)) :=
    H_congr P _ _ fun ω ω' => by simp only [Prod.mk.injEq, hf.eq_iff]
  have h3 := (memory_accounting P X f 0 0).1
  exact ⟨by unfold I; rw [h1, h2], by linarith⟩

/-- A constant sanitizer loses all task relevance. -/
theorem constant_sanitizer (P : FiniteLaw Ω) (Y : Ω → β) (s : σ) : I P Y (fun _ => s) = 0 := by
  have h1 : H P (fun ω => (Y ω, s)) = H P Y := H_congr P _ _ fun ω ω' => by simp
  have h2 : H P (fun _ : Ω => s) = 0 := by
    rw [H_eq]
    have : prob P (fun _ : Ω => s) s = 1 := by simp [prob, P.total]
    simp [this]
  unfold I; rw [h1, h2]; ring

/-- Two independent fair bits `(Y, N)`. -/
noncomputable def fairBits : FiniteLaw (Bool × Bool) where
  p _ := 1 / 4
  nonneg _ := by norm_num
  total := by simp

/-- The witness (claim C4): `X = (Y, N)` and `S = Y` keep the one task bit and discard one raw bit. -/
theorem fair_bit_witness :
    I fairBits Prod.fst id = 1 ∧ I fairBits Prod.fst (fun ω => Prod.fst (id ω)) = 1 ∧
    Icond fairBits Prod.fst id (fun ω => Prod.fst (id ω)) = 0 ∧
    Hcond fairBits id (fun ω => Prod.fst (id ω)) = 1 := by
  have l4 : Real.logb 2 (1 / 4 : ℝ) = -2 := by
    rw [show (1 / 4 : ℝ) = (2 : ℝ) ^ (-2 : ℝ) by rw [Real.rpow_neg (by norm_num)]; norm_num]
    exact Real.logb_rpow (by norm_num) (by norm_num)
  have l2 : Real.logb 2 (1 / 2 : ℝ) = -1 := by
    rw [show (1 / 2 : ℝ) = (2 : ℝ) ^ (-1 : ℝ) by rw [Real.rpow_neg (by norm_num)]; norm_num]
    exact Real.logb_rpow (by norm_num) (by norm_num)
  have hX : H fairBits (id : Bool × Bool → Bool × Bool) = 2 := by
    rw [H_eq]
    have : ∀ ω : Bool × Bool, prob fairBits id (id ω) = 1 / 4 := fun ω => by
      simp [prob, fairBits, Finset.filter_eq']
    simp only [this, l4]
    simp [fairBits]
  have hY : H fairBits (Prod.fst : Bool × Bool → Bool) = 1 := by
    rw [H_eq]
    have : ∀ ω : Bool × Bool, prob fairBits Prod.fst (Prod.fst ω) = 1 / 2 := by
      rintro ⟨a, b⟩
      have : (univ.filter fun x : Bool × Bool => x.1 = a).card = 2 := by revert a; decide
      simp only [prob, fairBits, Finset.sum_const, this]
      norm_num
    simp only [this, l2]
    simp [fairBits]
  have hYX : H fairBits (fun ω : Bool × Bool => (Prod.fst ω, id ω)) = 2 := by
    rw [← hX]; exact H_congr _ _ _ fun ω ω' => by simp [Prod.ext_iff]
  have hYY : H fairBits (fun ω : Bool × Bool => (Prod.fst ω, Prod.fst (id ω))) = 1 := by
    rw [← hY]; exact H_congr _ _ _ fun ω ω' => by simp
  obtain ⟨r1, r2, -⟩ := relevance_accounting fairBits Prod.fst id (Prod.fst : Bool × Bool → Bool)
  have m := (memory_accounting fairBits id (Prod.fst : Bool × Bool → Bool) 0 0).1
  have hS : H fairBits (fun ω : Bool × Bool => Prod.fst (id ω)) = 1 := hY
  have e1 : I fairBits Prod.fst (id : Bool × Bool → Bool × Bool) = 1 := by
    unfold I; rw [hY, hX, hYX]; norm_num
  have e2 : I fairBits Prod.fst (fun ω : Bool × Bool => Prod.fst (id ω)) = 1 := by
    unfold I; rw [hY, hS, hYY]; norm_num
  exact ⟨e1, e2, by linarith, by linarith⟩

end Viridis.Applications.SufficientSanitizationV2
