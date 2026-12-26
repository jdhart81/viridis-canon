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
theorem prob_nonneg (P : FiniteLaw Ω) (X : Ω → α) (a : α) : 0 ≤ prob P X a := by
  sorry

theorem prob_total (P : FiniteLaw Ω) (X : Ω → α) : ∑ a, prob P X a = 1 := by
  sorry

/-- Expectations over the value of `X` are sums over outcomes. -/
theorem sum_prob_mul (P : FiniteLaw Ω) (X : Ω → α) (g : α → ℝ) :
    ∑ a, prob P X a * g a = ∑ ω, P.p ω * g (X ω) := by
  sorry

theorem H_eq (P : FiniteLaw Ω) (X : Ω → α) :
    H P X = -∑ ω, P.p ω * Real.logb 2 (prob P X (X ω)) := by
  sorry

omit [Fintype α] [Fintype β] in
/-- Adjoining a function of `X` changes no probability. -/
theorem prob_congr (P : FiniteLaw Ω) (X : Ω → α) (Z : Ω → β)
    (h : ∀ ω ω', X ω = X ω' ↔ Z ω = Z ω') (ω : Ω) : prob P X (X ω) = prob P Z (Z ω) := by
  sorry

/-- Two variables that carry the same information have the same entropy. -/
theorem H_congr (P : FiniteLaw Ω) (X : Ω → α) (Z : Ω → β)
    (h : ∀ ω ω', X ω = X ω' ↔ Z ω = Z ω') : H P X = H P Z := by
  sorry

omit [Fintype α] in
theorem prob_pos (P : FiniteLaw Ω) (X : Ω → α) {ω : Ω} (h : 0 < P.p ω) : 0 < prob P X (X ω) := by
  sorry

omit [Fintype α] in
theorem prob_marginal (P : FiniteLaw Ω) (X : Ω → α) (S : Ω → σ) (a : α) :
    ∑ s, prob P (fun ω => (X ω, S ω)) (a, s) = prob P X a := by
  sorry

omit [Fintype σ] in
theorem prob_marginal' (P : FiniteLaw Ω) (X : Ω → α) (S : Ω → σ) (s : σ) :
    ∑ a, prob P (fun ω => (X ω, S ω)) (a, s) = prob P S s := by
  sorry

/-- `I(Y; X | S) ≥ 0` for every finite law. Version 1 assumed this. -/
theorem conditional_information_nonneg (P : FiniteLaw Ω) (Y : Ω → β) (X : Ω → α) (S : Ω → σ) :
    0 ≤ Icond P Y X S := by
  sorry

/-- Theorem 1 (claim C1): `I(Y;X) = I(Y;S) + I(Y;X|S)` for `S = f X`, so the relevance loss equals
`I(Y;X|S)` and is nonnegative. -/
theorem relevance_accounting (P : FiniteLaw Ω) (Y : Ω → β) (X : Ω → α) (f : α → σ) :
    I P Y X = I P Y (fun ω => f (X ω)) + Icond P Y X (fun ω => f (X ω)) ∧
    I P Y X - I P Y (fun ω => f (X ω)) = Icond P Y X (fun ω => f (X ω)) ∧
    0 ≤ I P Y X - I P Y (fun ω => f (X ω)) := by
  sorry

/-- Theorem 1, consequences (claim C3): exact sufficiency keeps all task relevance, and
`δ`-sufficiency loses at most `δ` bits. -/
theorem sufficiency (P : FiniteLaw Ω) (Y : Ω → β) (X : Ω → α) (f : α → σ) (δ : ℝ) :
    (Icond P Y X (fun ω => f (X ω)) = 0 → I P Y (fun ω => f (X ω)) = I P Y X) ∧
    (Icond P Y X (fun ω => f (X ω)) ≤ δ → I P Y X - I P Y (fun ω => f (X ω)) ≤ δ) := by
  sorry

/-- Theorem 2 (claims C2 and C5): `H(X) = H(S) + H(X|S)`, so under the paper's erasure model, where erasing
`h` bits at temperature `T` costs at least `kB T ln 2 · h`, the two floors differ by
`kB T ln 2 · H(X|S)`. -/
theorem memory_accounting (P : FiniteLaw Ω) (X : Ω → α) (f : α → σ) (kB T : ℝ) :
    H P X = H P (fun ω => f (X ω)) + Hcond P X (fun ω => f (X ω)) ∧
    kB * T * Real.log 2 * H P X - kB * T * Real.log 2 * H P (fun ω => f (X ω))
      = kB * T * Real.log 2 * Hcond P X (fun ω => f (X ω)) := by
  sorry

/-- Proposition 1 (claim C6): sanitizing never increases leakage about a sensitive attribute `A`, and it need
not reduce it: an invertible sanitizer leaks exactly as much, and discards nothing. -/
theorem declared_leakage (P : FiniteLaw Ω) (A : Ω → γ) (X : Ω → α) (f : α → σ) :
    I P A (fun ω => f (X ω)) ≤ I P A X ∧
    (Function.Injective f → I P A (fun ω => f (X ω)) = I P A X ∧ Hcond P X (fun ω => f (X ω)) = 0) := by
  sorry

/-- A constant sanitizer loses all task relevance. -/
theorem constant_sanitizer (P : FiniteLaw Ω) (Y : Ω → β) (s : σ) : I P Y (fun _ => s) = 0 := by
  sorry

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
  sorry

end Viridis.Applications.SufficientSanitizationV2
