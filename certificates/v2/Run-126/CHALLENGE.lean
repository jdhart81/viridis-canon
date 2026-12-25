import Mathlib

/-! # Forbidden-proxy capacity, version 2 (Run-126)

Paper: 10.5281/zenodo.21971043. The first part is version 1's development, unchanged apart from its
namespace. The last part adds what version 1 left out: the boundary cases of Table 1 and a witness
for the ceiling with positive leakage.

The report that led to this version: @Agwstin (#166). -/

namespace Viridis.Run126V2

open Finset

/-- Shannon entropy, in bits, of a finite mass function `p`.
With Lean's convention `Real.logb 2 0 = 0` this implements `0 log 0 = 0`. -/
noncomputable def Hs {α : Type*} [Fintype α] (p : α → ℝ) : ℝ :=
  -∑ a, p a * Real.logb 2 (p a)

/-! ### A Gibbs (log-sum) inequality -/

/-- **Gibbs' inequality**, in the form needed below: if `p` and `q` are nonnegative,
`q` is absolutely continuous with respect to `p` (`p a ≠ 0 → q a ≠ 0`) and the total mass
of `q` does not exceed that of `p`, then `∑ p log₂ q ≤ ∑ p log₂ p`. -/
theorem sum_mul_logb_le {α : Type*} [Fintype α] (p q : α → ℝ)
    (hp : ∀ a, 0 ≤ p a) (hq : ∀ a, 0 ≤ q a)
    (hac : ∀ a, p a ≠ 0 → q a ≠ 0)
    (hsum : ∑ a, q a ≤ ∑ a, p a) :
    ∑ a, p a * Real.logb 2 (q a) ≤ ∑ a, p a * Real.logb 2 (p a) := by
  sorry

/-! ### Joint laws on finite alphabets -/

/-- A joint probability law of `(R, Y, S)` on the finite alphabets `ρ`, `η`, `σ`.
This is the paper's setting: "`R, Y, S` discrete random variables with finite alphabets",
represented by their joint probability mass function. -/
structure JointLaw (ρ η σ : Type*) [Fintype ρ] [Fintype η] [Fintype σ] where
  /-- The joint probability mass function `p r y s = P(R = r, Y = y, S = s)`. -/
  p : ρ → η → σ → ℝ
  nonneg : ∀ r y s, 0 ≤ p r y s
  total : ∑ r, ∑ y, ∑ s, p r y s = 1

namespace JointLaw

variable {ρ η σ : Type*} [Fintype ρ] [Fintype η] [Fintype σ] (J : JointLaw ρ η σ)

/-- The joint law of `(R, Y, S)`, as a mass function on the product alphabet. -/
def pRYS : ρ × η × σ → ℝ := fun x => J.p x.1 x.2.1 x.2.2

/-- The marginal law of `(R, Y)`. -/
def pRY : ρ × η → ℝ := fun x => ∑ s, J.p x.1 x.2 s

/-- The marginal law of `(R, S)`. -/
def pRS : ρ × σ → ℝ := fun x => ∑ y, J.p x.1 y x.2

/-- The marginal law of `(Y, S)`. -/
def pYS : η × σ → ℝ := fun x => ∑ r, J.p r x.1 x.2

/-- The marginal law of `R`. -/
def pR : ρ → ℝ := fun r => ∑ y, ∑ s, J.p r y s

/-- The marginal law of `Y`. -/
def pY : η → ℝ := fun y => ∑ r, ∑ s, J.p r y s

/-- The marginal law of `S`. -/
def pS : σ → ℝ := fun s => ∑ r, ∑ y, J.p r y s

/-! #### Nonnegativity, comparison and normalisation of the marginals -/

lemma pRYS_nonneg (x : ρ × η × σ) : 0 ≤ J.pRYS x := J.nonneg _ _ _

lemma pRY_nonneg (x : ρ × η) : 0 ≤ J.pRY x :=
  Finset.sum_nonneg fun _ _ => J.nonneg _ _ _

lemma pRS_nonneg (x : ρ × σ) : 0 ≤ J.pRS x :=
  Finset.sum_nonneg fun _ _ => J.nonneg _ _ _

lemma pYS_nonneg (x : η × σ) : 0 ≤ J.pYS x :=
  Finset.sum_nonneg fun _ _ => J.nonneg _ _ _

lemma pR_nonneg (r : ρ) : 0 ≤ J.pR r :=
  Finset.sum_nonneg fun _ _ => Finset.sum_nonneg fun _ _ => J.nonneg _ _ _

lemma pY_nonneg (y : η) : 0 ≤ J.pY y :=
  Finset.sum_nonneg fun _ _ => Finset.sum_nonneg fun _ _ => J.nonneg _ _ _

lemma pS_nonneg (s : σ) : 0 ≤ J.pS s :=
  Finset.sum_nonneg fun _ _ => Finset.sum_nonneg fun _ _ => J.nonneg _ _ _

lemma p_le_pRY (r : ρ) (y : η) (s : σ) : J.p r y s ≤ J.pRY (r, y) :=
  Finset.single_le_sum (f := fun s => J.p r y s) (fun _ _ => J.nonneg _ _ _) (mem_univ s)

lemma p_le_pRS (r : ρ) (y : η) (s : σ) : J.p r y s ≤ J.pRS (r, s) :=
  Finset.single_le_sum (f := fun y => J.p r y s) (fun _ _ => J.nonneg _ _ _) (mem_univ y)

lemma p_le_pYS (r : ρ) (y : η) (s : σ) : J.p r y s ≤ J.pYS (y, s) :=
  Finset.single_le_sum (f := fun r => J.p r y s) (fun _ _ => J.nonneg _ _ _) (mem_univ r)

lemma pRY_le_pR (r : ρ) (y : η) : J.pRY (r, y) ≤ J.pR r :=
  Finset.single_le_sum (f := fun y => ∑ s, J.p r y s)
    (fun _ _ => Finset.sum_nonneg fun _ _ => J.nonneg _ _ _) (mem_univ y)

lemma pRY_le_pY (r : ρ) (y : η) : J.pRY (r, y) ≤ J.pY y :=
  Finset.single_le_sum (f := fun r => ∑ s, J.p r y s)
    (fun _ _ => Finset.sum_nonneg fun _ _ => J.nonneg _ _ _) (mem_univ r)

lemma pRS_le_pR (r : ρ) (s : σ) : J.pRS (r, s) ≤ J.pR r := by
  have h : J.pR r = ∑ s, ∑ y, J.p r y s := by
    simp only [pR]; exact Finset.sum_comm
  rw [h]
  exact Finset.single_le_sum (f := fun s => ∑ y, J.p r y s)
    (fun _ _ => Finset.sum_nonneg fun _ _ => J.nonneg _ _ _) (mem_univ s)

lemma pRS_le_pS (r : ρ) (s : σ) : J.pRS (r, s) ≤ J.pS s :=
  Finset.single_le_sum (f := fun r => ∑ y, J.p r y s)
    (fun _ _ => Finset.sum_nonneg fun _ _ => J.nonneg _ _ _) (mem_univ r)

lemma pYS_le_pY (y : η) (s : σ) : J.pYS (y, s) ≤ J.pY y := by
  have h : J.pY y = ∑ s, ∑ r, J.p r y s := by
    simp only [pY]; exact Finset.sum_comm
  rw [h]
  exact Finset.single_le_sum (f := fun s => ∑ r, J.p r y s)
    (fun _ _ => Finset.sum_nonneg fun _ _ => J.nonneg _ _ _) (mem_univ s)

lemma pYS_le_pS (y : η) (s : σ) : J.pYS (y, s) ≤ J.pS s := by
  have h : J.pS s = ∑ y, ∑ r, J.p r y s := by
    simp only [pS]; exact Finset.sum_comm
  rw [h]
  exact Finset.single_le_sum (f := fun y => ∑ r, J.p r y s)
    (fun _ _ => Finset.sum_nonneg fun _ _ => J.nonneg _ _ _) (mem_univ y)

lemma sum_pRY : ∑ r, ∑ y, J.pRY (r, y) = 1 := J.total

lemma sum_pR : ∑ r, J.pR r = 1 := J.total

lemma sum_pY : ∑ y, J.pY y = 1 := by
  rw [show (∑ y, J.pY y) = ∑ r, ∑ y, ∑ s, J.p r y s by
    simp only [pY]; exact Finset.sum_comm]
  exact J.total

lemma sum_pS : ∑ s, J.pS s = 1 := by
  rw [show (∑ s, J.pS s) = ∑ r, ∑ y, ∑ s, J.p r y s by
    simp only [pS]
    rw [Finset.sum_comm]
    exact Finset.sum_congr rfl fun r _ => Finset.sum_comm]
  exact J.total

/-! #### Entropies -/

/-- Joint entropy `H(R, Y, S)`. -/
noncomputable def H_RYS : ℝ := Hs J.pRYS
/-- Joint entropy `H(R, Y)`. -/
noncomputable def H_RY : ℝ := Hs J.pRY
/-- Joint entropy `H(R, S)`. -/
noncomputable def H_RS : ℝ := Hs J.pRS
/-- Joint entropy `H(Y, S)`. -/
noncomputable def H_YS : ℝ := Hs J.pYS
/-- Entropy `H(R)`. -/
noncomputable def H_R : ℝ := Hs J.pR
/-- Entropy `H(Y)`. -/
noncomputable def H_Y : ℝ := Hs J.pY
/-- Entropy `H(S)`. -/
noncomputable def H_S : ℝ := Hs J.pS

/-! #### Information quantities, in divergence form

Each quantity below is defined directly as an expectation of a log-ratio, i.e. as a
Kullback–Leibler divergence, *not* as a combination of entropies.  The entropy-algebra
formulas are proved as lemmas (`I_RY_eq`, `I_RS_given_Y_eq`, ...), so that the paper's
Theorem 1 is a genuine statement rather than an unfolding of definitions. -/

/-- Mutual information `I(R;Y) = ∑ p(r,y) log₂ (p(r,y) / (p(r) p(y)))`. -/
noncomputable def I_RY : ℝ :=
  ∑ r, ∑ y, J.pRY (r, y) * Real.logb 2 (J.pRY (r, y) / (J.pR r * J.pY y))

/-- Mutual information `I(R;S) = ∑ p(r,s) log₂ (p(r,s) / (p(r) p(s)))`. -/
noncomputable def I_RS : ℝ :=
  ∑ r, ∑ s, J.pRS (r, s) * Real.logb 2 (J.pRS (r, s) / (J.pR r * J.pS s))

/-- Conditional mutual information
`I(R;Y|S) = ∑ p(r,y,s) log₂ (p(r,y,s) p(s) / (p(r,s) p(y,s)))`. -/
noncomputable def I_RY_given_S : ℝ :=
  ∑ r, ∑ y, ∑ s, J.p r y s *
    Real.logb 2 (J.p r y s * J.pS s / (J.pRS (r, s) * J.pYS (y, s)))

/-- Conditional mutual information
`I(R;S|Y) = ∑ p(r,y,s) log₂ (p(r,y,s) p(y) / (p(r,y) p(y,s)))`. -/
noncomputable def I_RS_given_Y : ℝ :=
  ∑ r, ∑ y, ∑ s, J.p r y s *
    Real.logb 2 (J.p r y s * J.pY y / (J.pRY (r, y) * J.pYS (y, s)))

/-- Conditional entropy `H(Y|S) = -∑ p(y,s) log₂ (p(y,s) / p(s))`. -/
noncomputable def H_Y_given_S : ℝ :=
  -∑ y, ∑ s, J.pYS (y, s) * Real.logb 2 (J.pYS (y, s) / J.pS s)

/-- Conditional entropy `H(Y|R,S) = -∑ p(r,y,s) log₂ (p(r,y,s) / p(r,s))`. -/
noncomputable def H_Y_given_RS : ℝ :=
  -∑ r, ∑ y, ∑ s, J.p r y s * Real.logb 2 (J.p r y s / J.pRS (r, s))

end JointLaw

end Viridis.Run126V2

/- Engine-3 immutable source unit: ChainRule.lean -/

/-!
# Chain rules and nonnegativity for the finite-alphabet information measures

The information quantities of `PaperFormalization.Entropy` are defined in divergence form.
Here we prove:

* the marginalisation lemmas relating the six marginals of a `JointLaw`;
* the *entropy-algebra* formulas for each information quantity (`I_RY_eq`, `I_RS_eq`,
  `I_RY_given_S_eq`, `I_RS_given_Y_eq`, `H_Y_given_S_eq`, `H_Y_given_RS_eq`);
* nonnegativity of `I(R;Y)`, `I(R;S|Y)` (Gibbs' inequality) and of `H(Y|R,S)`.
-/

namespace Viridis.Run126V2

open Finset

/-! ### Elementary `x * logb` manipulations, valid with the `0 log 0 = 0` convention -/

lemma mul_logb_two {x c : ℝ} (hx : 0 ≤ x) (hc : x ≠ 0 → 0 < c) :
    x * Real.logb 2 (x / c) = x * (Real.logb 2 x - Real.logb 2 c) := by
  rcases eq_or_lt_of_le hx with h0 | hpos
  · simp [← h0]
  · have hxne : x ≠ 0 := ne_of_gt hpos
    rw [Real.logb_div hxne (ne_of_gt (hc hxne))]

lemma mul_logb_three {x c d : ℝ} (hx : 0 ≤ x) (hc : x ≠ 0 → 0 < c) (hd : x ≠ 0 → 0 < d) :
    x * Real.logb 2 (x / (c * d)) = x * (Real.logb 2 x - Real.logb 2 c - Real.logb 2 d) := by
  rcases eq_or_lt_of_le hx with h0 | hpos
  · simp [← h0]
  · have hxne : x ≠ 0 := ne_of_gt hpos
    have hcp := hc hxne
    have hdp := hd hxne
    rw [Real.logb_div hxne (by positivity), Real.logb_mul (ne_of_gt hcp) (ne_of_gt hdp)]
    ring

lemma mul_logb_four {x b c d : ℝ} (hx : 0 ≤ x) (hb : x ≠ 0 → 0 < b)
    (hc : x ≠ 0 → 0 < c) (hd : x ≠ 0 → 0 < d) :
    x * Real.logb 2 (x * b / (c * d))
      = x * (Real.logb 2 x + Real.logb 2 b - Real.logb 2 c - Real.logb 2 d) := by
  rcases eq_or_lt_of_le hx with h0 | hpos
  · simp [← h0]
  · have hxne : x ≠ 0 := ne_of_gt hpos
    have hbp := hb hxne
    have hcp := hc hxne
    have hdp := hd hxne
    rw [Real.logb_div (by positivity) (by positivity), Real.logb_mul hxne (ne_of_gt hbp),
      Real.logb_mul (ne_of_gt hcp) (ne_of_gt hdp)]
    ring

lemma mul_logb_quot3 {x b c d : ℝ} (hx : 0 ≤ x) (hb : x ≠ 0 → 0 < b)
    (hc : x ≠ 0 → 0 < c) (hd : x ≠ 0 → 0 < d) :
    x * Real.logb 2 (c * d / b)
      = x * (Real.logb 2 c + Real.logb 2 d - Real.logb 2 b) := by
  rcases eq_or_lt_of_le hx with h0 | hpos
  · simp [← h0]
  · have hxne : x ≠ 0 := ne_of_gt hpos
    have hbp := hb hxne
    have hcp := hc hxne
    have hdp := hd hxne
    rw [Real.logb_div (by positivity) (by positivity),
      Real.logb_mul (ne_of_gt hcp) (ne_of_gt hdp)]

namespace JointLaw

variable {ρ η σ : Type*} [Fintype ρ] [Fintype η] [Fintype σ] (J : JointLaw ρ η σ)

/-! ### Marginalisation -/

lemma sum_s_p (r : ρ) (y : η) : ∑ s, J.p r y s = J.pRY (r, y) := rfl
lemma sum_y_p (r : ρ) (s : σ) : ∑ y, J.p r y s = J.pRS (r, s) := rfl
lemma sum_r_p (y : η) (s : σ) : ∑ r, J.p r y s = J.pYS (y, s) := rfl
lemma sum_y_pRY (r : ρ) : ∑ y, J.pRY (r, y) = J.pR r := rfl
lemma sum_r_pRY (y : η) : ∑ r, J.pRY (r, y) = J.pY y := rfl
lemma sum_r_pRS (s : σ) : ∑ r, J.pRS (r, s) = J.pS s := rfl

lemma sum_s_pRS (r : ρ) : ∑ s, J.pRS (r, s) = J.pR r := by
  simp only [pRS, pR]; exact Finset.sum_comm

lemma sum_s_pYS (y : η) : ∑ s, J.pYS (y, s) = J.pY y := by
  simp only [pYS, pY]; exact Finset.sum_comm

lemma sum_y_pYS (s : σ) : ∑ y, J.pYS (y, s) = J.pS s := by
  simp only [pYS, pS]; exact Finset.sum_comm

/-! ### Reduction of triple sums to marginal sums -/

lemma sum3_of_RY (f : ρ → η → ℝ) :
    ∑ r, ∑ y, ∑ s, J.p r y s * f r y = ∑ r, ∑ y, J.pRY (r, y) * f r y :=
  Finset.sum_congr rfl fun r _ => Finset.sum_congr rfl fun y _ => by
    rw [← Finset.sum_mul, sum_s_p]

lemma sum3_of_RS (f : ρ → σ → ℝ) :
    ∑ r, ∑ y, ∑ s, J.p r y s * f r s = ∑ r, ∑ s, J.pRS (r, s) * f r s := by
  refine Finset.sum_congr rfl fun r _ => ?_
  rw [Finset.sum_comm]
  exact Finset.sum_congr rfl fun s _ => by rw [← Finset.sum_mul, sum_y_p]

lemma sum3_of_YS (f : η → σ → ℝ) :
    ∑ r, ∑ y, ∑ s, J.p r y s * f y s = ∑ y, ∑ s, J.pYS (y, s) * f y s := by
  rw [Finset.sum_comm]
  refine Finset.sum_congr rfl fun y _ => ?_
  rw [Finset.sum_comm]
  exact Finset.sum_congr rfl fun s _ => by rw [← Finset.sum_mul, sum_r_p]

lemma sum3_of_R (f : ρ → ℝ) :
    ∑ r, ∑ y, ∑ s, J.p r y s * f r = ∑ r, J.pR r * f r := by
  rw [J.sum3_of_RY (fun r _ => f r)]
  exact Finset.sum_congr rfl fun r _ => by rw [← Finset.sum_mul, sum_y_pRY]

lemma sum3_of_Y (f : η → ℝ) :
    ∑ r, ∑ y, ∑ s, J.p r y s * f y = ∑ y, J.pY y * f y := by
  rw [J.sum3_of_RY (fun _ y => f y), Finset.sum_comm]
  exact Finset.sum_congr rfl fun y _ => by rw [← Finset.sum_mul, sum_r_pRY]

lemma sum3_of_S (f : σ → ℝ) :
    ∑ r, ∑ y, ∑ s, J.p r y s * f s = ∑ s, J.pS s * f s := by
  rw [J.sum3_of_RS (fun _ s => f s), Finset.sum_comm]
  exact Finset.sum_congr rfl fun s _ => by rw [← Finset.sum_mul, sum_r_pRS]

lemma sum2RY_of_R (f : ρ → ℝ) :
    ∑ r, ∑ y, J.pRY (r, y) * f r = ∑ r, J.pR r * f r :=
  Finset.sum_congr rfl fun r _ => by rw [← Finset.sum_mul, sum_y_pRY]

lemma sum2RY_of_Y (f : η → ℝ) :
    ∑ r, ∑ y, J.pRY (r, y) * f y = ∑ y, J.pY y * f y := by
  rw [Finset.sum_comm]
  exact Finset.sum_congr rfl fun y _ => by rw [← Finset.sum_mul, sum_r_pRY]

lemma sum2RS_of_R (f : ρ → ℝ) :
    ∑ r, ∑ s, J.pRS (r, s) * f r = ∑ r, J.pR r * f r :=
  Finset.sum_congr rfl fun r _ => by rw [← Finset.sum_mul, sum_s_pRS]

lemma sum2RS_of_S (f : σ → ℝ) :
    ∑ r, ∑ s, J.pRS (r, s) * f s = ∑ s, J.pS s * f s := by
  rw [Finset.sum_comm]
  exact Finset.sum_congr rfl fun s _ => by rw [← Finset.sum_mul, sum_r_pRS]

lemma sum2YS_of_S (f : σ → ℝ) :
    ∑ y, ∑ s, J.pYS (y, s) * f s = ∑ s, J.pS s * f s := by
  rw [Finset.sum_comm]
  exact Finset.sum_congr rfl fun s _ => by rw [← Finset.sum_mul, sum_y_pYS]

/-! ### Entropies as explicit sums -/

lemma H_RYS_eq_sum :
    J.H_RYS = -∑ r, ∑ y, ∑ s, J.p r y s * Real.logb 2 (J.p r y s) := by
  simp [H_RYS, Hs, pRYS, Fintype.sum_prod_type]

lemma H_RY_eq_sum :
    J.H_RY = -∑ r, ∑ y, J.pRY (r, y) * Real.logb 2 (J.pRY (r, y)) := by
  simp [H_RY, Hs, Fintype.sum_prod_type]

lemma H_RS_eq_sum :
    J.H_RS = -∑ r, ∑ s, J.pRS (r, s) * Real.logb 2 (J.pRS (r, s)) := by
  simp [H_RS, Hs, Fintype.sum_prod_type]

lemma H_YS_eq_sum :
    J.H_YS = -∑ y, ∑ s, J.pYS (y, s) * Real.logb 2 (J.pYS (y, s)) := by
  simp [H_YS, Hs, Fintype.sum_prod_type]

lemma H_R_eq_sum : J.H_R = -∑ r, J.pR r * Real.logb 2 (J.pR r) := rfl
lemma H_Y_eq_sum : J.H_Y = -∑ y, J.pY y * Real.logb 2 (J.pY y) := rfl
lemma H_S_eq_sum : J.H_S = -∑ s, J.pS s * Real.logb 2 (J.pS s) := rfl

/-! ### Chain rules: divergence forms equal entropy combinations -/

/-- `H(Y|S) = H(Y,S) - H(S)`. -/
theorem H_Y_given_S_eq : J.H_Y_given_S = J.H_YS - J.H_S := by
  sorry

/-- `H(Y|R,S) = H(R,Y,S) - H(R,S)`. -/
theorem H_Y_given_RS_eq : J.H_Y_given_RS = J.H_RYS - J.H_RS := by
  sorry

/-- `I(R;Y) = H(R) + H(Y) - H(R,Y)`. -/
theorem I_RY_eq : J.I_RY = J.H_R + J.H_Y - J.H_RY := by
  sorry

/-- `I(R;S) = H(R) + H(S) - H(R,S)`. -/
theorem I_RS_eq : J.I_RS = J.H_R + J.H_S - J.H_RS := by
  sorry

/-- `I(R;Y|S) = H(R,S) + H(Y,S) - H(R,Y,S) - H(S)`. -/
theorem I_RY_given_S_eq : J.I_RY_given_S = J.H_RS + J.H_YS - J.H_RYS - J.H_S := by
  sorry

/-- `I(R;S|Y) = H(R,Y) + H(Y,S) - H(R,Y,S) - H(Y)`. -/
theorem I_RS_given_Y_eq : J.I_RS_given_Y = J.H_RY + J.H_YS - J.H_RYS - J.H_Y := by
  sorry

/-! ### Nonnegativity -/

/-- Conditional entropy is nonnegative: `H(Y|R,S) ≥ 0`. -/
theorem H_Y_given_RS_nonneg : 0 ≤ J.H_Y_given_RS := by
  sorry

/-- Mutual information is nonnegative: `I(R;Y) ≥ 0`. -/
theorem I_RY_nonneg : 0 ≤ J.I_RY := by
  sorry

/-- Conditional mutual information is nonnegative: `I(R;S|Y) ≥ 0`.
This is Gibbs' inequality applied to the joint law against the product-form kernel
`p(r,y) p(y,s) / p(y)`. -/
theorem I_RS_given_Y_nonneg : 0 ≤ J.I_RS_given_Y := by
  sorry

end JointLaw

end Viridis.Run126V2

/- Engine-3 immutable source unit: Claims.lean -/

/-!
# The frozen Run-126 claims C1–C4

This file states and proves the first four named targets of `STATEMENT_CONTRACT.md`:

* `mutual_information_chain_balance`      (C1, Theorem 1, Eq. 1);
* `forbidden_proxy_capacity_ceiling`      (C2, Corollary 1, Eq. 2);
* `capacity_ceiling_slack_decomposition`  (C3, Theorem 1, Eq. 3);
* `perfect_invariance_target_proxy_collapse` (C4, Boundary cases).

Target C5 (`erasure_family_tightness`, Proposition 1) is in
`PaperFormalization.ErasureFamily`.

Each claim is followed by explicit non-vacuity witnesses: concrete finite joint laws for
which the hypotheses hold and all quantities appearing in the statement are computed.
-/

namespace Viridis.Run126V2

open Finset

/-! ### Numerical values of `logb 2` used by the witnesses -/

lemma logb2_two : Real.logb 2 (2 : ℝ) = 1 := Real.logb_self_eq_one (by norm_num)

lemma logb2_half : Real.logb 2 (1 / 2 : ℝ) = -1 := by
  rw [one_div, Real.logb_inv, logb2_two]

lemma logb2_quarter : Real.logb 2 (1 / 4 : ℝ) = -2 := by
  have h : (1 / 4 : ℝ) = (1 / 2) * (1 / 2) := by norm_num
  rw [h, Real.logb_mul (by norm_num) (by norm_num), logb2_half]
  norm_num

lemma logb2_eighth : Real.logb 2 (1 / 8 : ℝ) = -3 := by
  have h : (1 / 8 : ℝ) = (1 / 4) * (1 / 2) := by norm_num
  rw [h, Real.logb_mul (by norm_num) (by norm_num), logb2_half, logb2_quarter]
  norm_num

/-! ### C1 — `mutual_information_chain_balance` (Theorem 1, Eq. 1)

Paper statement: for finite `R, Y, S`, `I(R;Y) = I(R;Y|S) + I(R;S) - I(R;S|Y)`. -/

/-- **C1 (Theorem 1, Eq. 1).** For every finite joint law of `(R, Y, S)`,
`I(R;Y) = I(R;Y|S) + I(R;S) - I(R;S|Y)`. -/
theorem mutual_information_chain_balance {ρ η σ : Type*} [Fintype ρ] [Fintype η] [Fintype σ]
    (J : JointLaw ρ η σ) :
    J.I_RY = J.I_RY_given_S + J.I_RS - J.I_RS_given_Y := by
  sorry

/-! ### C2 — `forbidden_proxy_capacity_ceiling` (Corollary 1, Eq. 2)

Paper statement: if `I(R;S) ≤ δ` then `I(R;Y) ≤ H(Y|S) + δ`. -/

/-- **C2 (Corollary 1, Eq. 2).** A forbidden-proxy leakage budget `I(R;S) ≤ δ` implies the
task-information ceiling `I(R;Y) ≤ H(Y|S) + δ`. -/
theorem forbidden_proxy_capacity_ceiling {ρ η σ : Type*} [Fintype ρ] [Fintype η] [Fintype σ]
    (J : JointLaw ρ η σ) (δ : ℝ) (hδ : J.I_RS ≤ δ) :
    J.I_RY ≤ J.H_Y_given_S + δ := by
  sorry

/-- **C2, Eq. 4 (combined ceiling).** If an independently justified ceiling `C` also holds,
then `I(R;Y) ≤ min C (H(Y|S) + δ)`. -/
theorem forbidden_proxy_capacity_ceiling_combined {ρ η σ : Type*} [Fintype ρ] [Fintype η]
    [Fintype σ] (J : JointLaw ρ η σ) (δ C : ℝ) (hδ : J.I_RS ≤ δ) (hC : J.I_RY ≤ C) :
    J.I_RY ≤ min C (J.H_Y_given_S + δ) := by
  sorry

/-! ### C3 — `capacity_ceiling_slack_decomposition` (Theorem 1, Eq. 3)

Paper statement: `H(Y|S) + I(R;S) - I(R;Y) = H(Y|R,S) + I(R;S|Y) ≥ 0`. -/

/-- **C3 (Theorem 1, Eq. 3).** The ceiling slack decomposes exactly as
`H(Y|S) + I(R;S) - I(R;Y) = H(Y|R,S) + I(R;S|Y)`, and this common value is nonnegative. -/
theorem capacity_ceiling_slack_decomposition {ρ η σ : Type*} [Fintype ρ] [Fintype η] [Fintype σ]
    (J : JointLaw ρ η σ) :
    J.H_Y_given_S + J.I_RS - J.I_RY = J.H_Y_given_RS + J.I_RS_given_Y ∧
      0 ≤ J.H_Y_given_RS + J.I_RS_given_Y := by
  sorry

/-! ### C4 — `perfect_invariance_target_proxy_collapse` (Boundary cases)

Paper statement: when `Y = S`, perfect invariance (`I(R;S) = 0`) forces `I(R;Y) = 0`.

`Y = S` is formalized as: the joint law is supported on the diagonal `y = s`, which is
exactly the statement that the random variables `Y` and `S` are almost surely equal. -/

/-- If the joint law is supported on `y = s`, then `H(Y|S) = 0`. -/
theorem H_Y_given_S_eq_zero_of_diagonal {ρ η : Type*} [Fintype ρ] [Fintype η]
    (J : JointLaw ρ η η) (hdiag : ∀ r y s, y ≠ s → J.p r y s = 0) :
    J.H_Y_given_S = 0 := by
  sorry

/-- **C4 (Boundary cases).** If the task target equals the forbidden proxy (`Y = S`, i.e. the
law is supported on the diagonal) and the representation is perfectly invariant
(`I(R;S) = 0`), then the representation carries no task information: `I(R;Y) = 0`. -/
theorem perfect_invariance_target_proxy_collapse {ρ η : Type*} [Fintype ρ] [Fintype η]
    (J : JointLaw ρ η η) (hdiag : ∀ r y s, y ≠ s → J.p r y s = 0) (hinv : J.I_RS = 0) :
    J.I_RY = 0 := by
  sorry

/-! ## Non-vacuity witnesses

Three explicit finite joint laws on `Bool × Bool × Bool`, with all information quantities
of the claims computed exactly. -/

section Witnesses

/-- Witness law 1: `R`, `Y`, `S` are all equal to one fair bit. -/
noncomputable def diagLaw : JointLaw Bool Bool Bool where
  p r y s := if r = y ∧ y = s then 1 / 2 else 0
  nonneg := by intro r y s; split <;> norm_num
  total := by simp; norm_num

/-- Witness law 2: `Y = S` is a fair bit and `R` is an independent fair bit. -/
noncomputable def indepRLaw : JointLaw Bool Bool Bool where
  p _ y s := if y = s then 1 / 4 else 0
  nonneg := by intro r y s; split <;> norm_num
  total := by simp; norm_num

/-- Witness law 3: `R`, `Y`, `S` are three independent fair bits. -/
noncomputable def uniformLaw : JointLaw Bool Bool Bool where
  p _ _ _ := 1 / 8
  nonneg := by intro r y s; norm_num
  total := by norm_num [Fintype.sum_bool]

/-- Every information quantity of the diagonal witness law. -/
theorem diagLaw_values :
    diagLaw.I_RY = 1 ∧ diagLaw.I_RS = 1 ∧ diagLaw.I_RY_given_S = 0 ∧
      diagLaw.I_RS_given_Y = 0 ∧ diagLaw.H_Y_given_S = 0 ∧ diagLaw.H_Y_given_RS = 0 := by
  sorry

/-- Every information quantity of the independent-`R`, `Y = S` witness law. -/
theorem indepRLaw_values :
    indepRLaw.H_R = 1 ∧ indepRLaw.I_RY = 0 ∧ indepRLaw.I_RS = 0 ∧
      indepRLaw.H_Y_given_S = 0 := by
  sorry

/-- Every information quantity of the three-independent-bits witness law. -/
theorem uniformLaw_values :
    uniformLaw.I_RY = 0 ∧ uniformLaw.I_RS = 0 ∧ uniformLaw.H_Y_given_S = 1 ∧
      uniformLaw.H_Y_given_RS = 1 ∧ uniformLaw.I_RS_given_Y = 0 := by
  sorry

/-- **Non-vacuity for C1.** The chain balance has non-trivial content: for `diagLaw` it reads
`1 = 0 + 1 - 0`, with both sides equal to `1 ≠ 0`. -/
theorem mutual_information_chain_balance_nonvacuity :
    diagLaw.I_RY = 1 ∧ diagLaw.I_RY_given_S + diagLaw.I_RS - diagLaw.I_RS_given_Y = 1 := by
  sorry

/-- **Non-vacuity for C2.** The hypothesis `I(R;S) ≤ δ` is satisfiable with a nonzero
conclusion: for `uniformLaw` and `δ = 0` the ceiling reads `0 = I(R;Y) ≤ H(Y|S) + 0 = 1`. -/
theorem forbidden_proxy_capacity_ceiling_nonvacuity :
    uniformLaw.I_RS ≤ 0 ∧ uniformLaw.I_RY = 0 ∧ uniformLaw.H_Y_given_S = 1 := by
  sorry

/-- **Non-vacuity for C3.** The slack is strictly positive for `uniformLaw`
(`H(Y|S) + I(R;S) - I(R;Y) = 1 > 0`, decomposing as `H(Y|R,S) = 1` plus `I(R;S|Y) = 0`),
and it vanishes for `diagLaw`; so the decomposition is neither always trivial nor
always strict. -/
theorem capacity_ceiling_slack_decomposition_nonvacuity :
    uniformLaw.H_Y_given_S + uniformLaw.I_RS - uniformLaw.I_RY = 1 ∧
      uniformLaw.H_Y_given_RS + uniformLaw.I_RS_given_Y = 1 ∧
      diagLaw.H_Y_given_S + diagLaw.I_RS - diagLaw.I_RY = 0 := by
  sorry

/-- **Non-vacuity for C4.** The hypotheses of C4 are satisfiable by a law whose
representation is *not* degenerate: `indepRLaw` is supported on `Y = S`, has
`I(R;S) = 0`, and its representation carries a full bit of entropy `H(R) = 1`,
yet `I(R;Y) = 0`. -/
theorem perfect_invariance_target_proxy_collapse_nonvacuity :
    (∀ r y s, y ≠ s → indepRLaw.p r y s = 0) ∧ indepRLaw.I_RS = 0 ∧
      indepRLaw.H_R = 1 ∧ indepRLaw.I_RY = 0 := by
  sorry

end Witnesses

end Viridis.Run126V2

/- Engine-3 immutable source unit: ErasureFamily.lean -/

/-!
# C5 — the tight erasure family (Proposition 1)

Paper statement (Proposition 1, Eq. 5): let `S` and `U` be independent fair bits, let
`Y = (S, U)`, and let `L` reveal `S` with probability `q` and otherwise output an erasure
symbol.  For `R = (U, L)`,
`I(R;S) = q`, `H(Y|S) = 1`, `I(R;Y) = 1 + q`,
so the ceiling `I(R;Y) ≤ H(Y|S) + δ` of Corollary 1 is tight for every `q ∈ [0,1]` bit.

Formalization: the alphabets are `ρ = Bool × Option Bool` (the pair `(U, L)`, with `none`
the erasure symbol), `η = Bool × Bool` (the pair `(S, U)`) and `σ = Bool` (the proxy `S`),
and the joint mass function is
`p (u,l) (y₁,y₂) s = ¼ · leak q l s` when `y₁ = s` and `y₂ = u`, and `0` otherwise.
-/

namespace Viridis.Run126V2

open Finset

/-- The binary erasure channel used by Proposition 1: on input `s` it outputs `some s`
with probability `q` and the erasure symbol `none` with probability `1 - q`. -/
noncomputable def leak (q : ℝ) : Option Bool → Bool → ℝ :=
  fun l s => if l = some s then q else if l = none then 1 - q else 0

lemma leak_nonneg {q : ℝ} (hq0 : 0 ≤ q) (hq1 : q ≤ 1) (l : Option Bool) (s : Bool) :
    0 ≤ leak q l s := by
  unfold leak
  split
  · exact hq0
  · split
    · linarith
    · exact le_refl 0

lemma leak_none (q : ℝ) (s : Bool) : leak q none s = 1 - q := by simp [leak]

lemma leak_some_self (q : ℝ) (b : Bool) : leak q (some b) b = q := by simp [leak]

lemma leak_some_tf (q : ℝ) : leak q (some true) false = 0 := by simp [leak]

lemma leak_some_ft (q : ℝ) : leak q (some false) true = 0 := by simp [leak]

/-- The independent-bit plus erasure-leakage family of Proposition 1:
`S, U` independent fair bits, `Y = (S, U)`, `L` the erasure-channel output on `S`,
and `R = (U, L)`. -/
noncomputable def erasureLaw (q : ℝ) (hq0 : 0 ≤ q) (hq1 : q ≤ 1) :
    JointLaw (Bool × Option Bool) (Bool × Bool) Bool where
  p r y s := if y.1 = s ∧ y.2 = r.1 then (1 / 4) * leak q r.2 s else 0
  nonneg := by
    intro r y s
    split
    · have h := leak_nonneg hq0 hq1 r.2 s
      positivity
    · exact le_refl 0
  total := by
    simp [Fintype.sum_prod_type, Fintype.sum_option, leak]
    ring

section
variable {q : ℝ} (hq0 : 0 ≤ q) (hq1 : q ≤ 1)

/-! ### Marginals of the erasure family -/

lemma erasure_pS (s : Bool) : (erasureLaw q hq0 hq1).pS s = 1 / 2 := by
  cases s <;> simp [JointLaw.pS, erasureLaw, Fintype.sum_prod_type, leak] <;> ring

lemma erasure_pY (y : Bool × Bool) : (erasureLaw q hq0 hq1).pY y = 1 / 4 := by
  obtain ⟨y1, y2⟩ := y
  cases y1 <;> cases y2 <;>
    simp [JointLaw.pY, erasureLaw, Fintype.sum_prod_type, leak] <;> ring

lemma erasure_pYS (y1 y2 s : Bool) :
    (erasureLaw q hq0 hq1).pYS ((y1, y2), s) = if y1 = s then 1 / 4 else 0 := by
  cases y1 <;> cases y2 <;> cases s <;>
    simp [JointLaw.pYS, erasureLaw, Fintype.sum_prod_type, leak] <;> ring

lemma erasure_pR_none (u : Bool) : (erasureLaw q hq0 hq1).pR (u, none) = (1 - q) / 2 := by
  cases u <;> simp [JointLaw.pR, erasureLaw, Fintype.sum_prod_type, leak] <;> ring

lemma erasure_pR_some (u b : Bool) : (erasureLaw q hq0 hq1).pR (u, some b) = q / 4 := by
  cases u <;> cases b <;> simp [JointLaw.pR, erasureLaw, Fintype.sum_prod_type, leak] <;> ring

lemma erasure_pRY_diag (u : Bool) (l : Option Bool) (y1 : Bool) :
    (erasureLaw q hq0 hq1).pRY ((u, l), (y1, u)) = leak q l y1 / 4 := by
  cases u <;> cases y1 <;> simp [JointLaw.pRY, erasureLaw] <;> ring

lemma erasure_pRY_tf (l : Option Bool) (y1 : Bool) :
    (erasureLaw q hq0 hq1).pRY ((true, l), (y1, false)) = 0 := by
  cases y1 <;> simp [JointLaw.pRY, erasureLaw]

lemma erasure_pRY_ft (l : Option Bool) (y1 : Bool) :
    (erasureLaw q hq0 hq1).pRY ((false, l), (y1, true)) = 0 := by
  cases y1 <;> simp [JointLaw.pRY, erasureLaw]

lemma erasure_pRS (u : Bool) (l : Option Bool) (s : Bool) :
    (erasureLaw q hq0 hq1).pRS ((u, l), s) = leak q l s / 4 := by
  cases u <;> cases s <;> simp [JointLaw.pRS, erasureLaw, Fintype.sum_prod_type] <;> ring

/-! ### Entropies of the erasure family -/

/-- The binary-entropy shorthand `A q = -q log₂ q - (1-q) log₂ (1-q)`. -/
noncomputable def binEnt (q : ℝ) : ℝ :=
  -(q * Real.logb 2 q) - (1 - q) * Real.logb 2 (1 - q)

private lemma div_mul_logb_div {x c : ℝ} (hx : 0 ≤ x) (hc : 0 < c) :
    x / c * Real.logb 2 (x / c) = (x * Real.logb 2 x - x * Real.logb 2 c) / c := by
  rcases eq_or_lt_of_le hx with h0 | hpos
  · simp [← h0]
  · rw [Real.logb_div (ne_of_gt hpos) (ne_of_gt hc)]
    ring

private lemma logb2_four : Real.logb 2 (4 : ℝ) = 2 := by
  have h : (4 : ℝ) = 2 * 2 := by norm_num
  rw [h, Real.logb_mul (by norm_num) (by norm_num), logb2_two]
  norm_num

private lemma logb_q_div_four (hq0 : 0 ≤ q) :
    q / 4 * Real.logb 2 (q / 4) = (q * Real.logb 2 q - 2 * q) / 4 := by
  rw [div_mul_logb_div hq0 (by norm_num : (0:ℝ) < 4), logb2_four]
  ring

private lemma logb_one_sub_q_div_four (hq1 : q ≤ 1) :
    (1 - q) / 4 * Real.logb 2 ((1 - q) / 4) = ((1 - q) * Real.logb 2 (1 - q) - 2 * (1 - q)) / 4 := by
  rw [div_mul_logb_div (by linarith) (by norm_num : (0:ℝ) < 4), logb2_four]
  ring

private lemma logb_one_sub_q_div_two (hq1 : q ≤ 1) :
    (1 - q) / 2 * Real.logb 2 ((1 - q) / 2) = ((1 - q) * Real.logb 2 (1 - q) - (1 - q)) / 2 := by
  rw [div_mul_logb_div (by linarith) (by norm_num : (0:ℝ) < 2), logb2_two]
  ring

lemma erasure_H_S : (erasureLaw q hq0 hq1).H_S = 1 := by
  rw [JointLaw.H_S_eq_sum]
  simp only [Fintype.sum_bool, erasure_pS]
  norm_num [logb2_half]

lemma erasure_H_Y : (erasureLaw q hq0 hq1).H_Y = 2 := by
  rw [JointLaw.H_Y_eq_sum]
  simp only [Fintype.sum_prod_type, Fintype.sum_bool, erasure_pY]
  norm_num [logb2_quarter]

lemma erasure_H_YS : (erasureLaw q hq0 hq1).H_YS = 2 := by
  rw [JointLaw.H_YS_eq_sum]
  simp only [Fintype.sum_prod_type, Fintype.sum_bool, erasure_pYS]
  norm_num [logb2_quarter]

lemma erasure_H_R : (erasureLaw q hq0 hq1).H_R = binEnt q + 1 + q := by
  rw [JointLaw.H_R_eq_sum]
  simp only [Fintype.sum_prod_type, Fintype.sum_bool, Fintype.sum_option,
    erasure_pR_none, erasure_pR_some]
  rw [logb_q_div_four hq0, logb_one_sub_q_div_two hq1]
  unfold binEnt
  ring

lemma erasure_H_RY : (erasureLaw q hq0 hq1).H_RY = binEnt q + 2 := by
  rw [JointLaw.H_RY_eq_sum]
  simp only [Fintype.sum_prod_type, Fintype.sum_bool, Fintype.sum_option,
    erasure_pRY_diag, erasure_pRY_tf, erasure_pRY_ft, leak_none, leak_some_self, leak_some_tf,
    leak_some_ft, zero_div, zero_mul, add_zero, zero_add]
  rw [logb_q_div_four hq0, logb_one_sub_q_div_four hq1]
  unfold binEnt
  ring

lemma erasure_H_RS : (erasureLaw q hq0 hq1).H_RS = binEnt q + 2 := by
  rw [JointLaw.H_RS_eq_sum]
  simp only [Fintype.sum_prod_type, Fintype.sum_bool, Fintype.sum_option,
    erasure_pRS, leak_none, leak_some_self, leak_some_tf, leak_some_ft, zero_div, zero_mul,
    add_zero, zero_add]
  rw [logb_q_div_four hq0, logb_one_sub_q_div_four hq1]
  unfold binEnt
  ring

/-! ### C5 -/

/-- **C5 (Proposition 1).** For the independent-bit plus erasure-leakage family with
erasure-channel reliability `q ∈ [0,1]`:
`I(R;S) = q`, `H(Y|S) = 1` and `I(R;Y) = 1 + q`; consequently the forbidden-proxy
capacity ceiling `I(R;Y) ≤ H(Y|S) + δ` of Corollary 1 is attained with equality at the
leakage budget `δ = q`, for every `q ∈ [0,1]`. -/
theorem erasure_family_tightness (q : ℝ) (hq0 : 0 ≤ q) (hq1 : q ≤ 1) :
    (erasureLaw q hq0 hq1).I_RS = q ∧
      (erasureLaw q hq0 hq1).H_Y_given_S = 1 ∧
      (erasureLaw q hq0 hq1).I_RY = 1 + q ∧
      (erasureLaw q hq0 hq1).I_RY = (erasureLaw q hq0 hq1).H_Y_given_S + q := by
  sorry

end

/-! ### Non-vacuity witness for C5 -/

/-- **Non-vacuity for C5.** At `q = 1/2` the family is a concrete finite law with
`I(R;S) = 1/2`, `H(Y|S) = 1` and `I(R;Y) = 3/2`: the leakage budget is nonzero, the task
information is nonzero, and the ceiling of C2 is attained. -/
theorem erasure_family_tightness_nonvacuity :
    (erasureLaw (1/2) (by norm_num) (by norm_num)).I_RS = 1/2 ∧
      (erasureLaw (1/2) (by norm_num) (by norm_num)).H_Y_given_S = 1 ∧
      (erasureLaw (1/2) (by norm_num) (by norm_num)).I_RY = 3/2 := by
  sorry

end Viridis.Run126V2

/- Engine-3 immutable source unit: ZeroCovariance.lean -/

/-!
# The nonlinear negative control (paper claim C7)

The paper's negative control (Section "Boundary cases and controls", inventory claim C7,
evidence class NUMERIC) states: let `S` be uniform on `{-1, 0, 1}` and `R = S²`.  Then
`Cov(R, S) = 0` by symmetry, but `R` reveals whether `S = 0`, giving
`I(R;S) = H(R) = 0.918296…` bit.

This claim is *not* one of the five frozen formal targets, but it is formalized here as an
exact statement: the covariance vanishes while the mutual information equals
`log₂ 3 - 2/3 = 0.9182958…` bit, which is strictly positive.
-/

namespace Viridis.Run126V2

open Finset

/-- Covariance of real-valued codings `f ∘ R` and `g ∘ S` under a joint law. -/
noncomputable def JointLaw.cov {ρ η σ : Type*} [Fintype ρ] [Fintype η] [Fintype σ]
    (J : JointLaw ρ η σ) (f : ρ → ℝ) (g : σ → ℝ) : ℝ :=
  (∑ r, ∑ s, J.pRS (r, s) * (f r * g s)) - (∑ r, J.pR r * f r) * (∑ s, J.pS s * g s)

/-- The real value coded by the proxy alphabet `Fin 3`: `-1, 0, 1`. -/
noncomputable def sval : Fin 3 → ℝ := fun s => (s : ℝ) - 1

/-- The real value coded by the representation alphabet `Bool`: `1` and `0`. -/
noncomputable def rval : Bool → ℝ := fun b => if b then 1 else 0

/-- The representation `R = S²`, as a map of alphabets. -/
def rmap : Fin 3 → Bool := fun s => if s = 1 then false else true

/-- `rmap` really codes `R = S²`. -/
lemma rval_rmap (s : Fin 3) : rval (rmap s) = (sval s) ^ 2 := by
  fin_cases s <;> norm_num [rval, rmap, sval]

/-- The negative-control law: `S` uniform on `{-1, 0, 1}`, `R = S²`, `Y` trivial. -/
noncomputable def squareLaw : JointLaw Bool Unit (Fin 3) where
  p r _ s := if r = rmap s then 1 / 3 else 0
  nonneg := by intro r y s; split <;> norm_num
  total := by simp [Fin.sum_univ_three, rmap]; norm_num

private lemma logb2_three_pos : 0 < Real.logb 2 (3 : ℝ) :=
  Real.logb_pos (by norm_num) (by norm_num)

private lemma logb2_third : Real.logb 2 (1 / 3 : ℝ) = -Real.logb 2 3 := by
  rw [one_div, Real.logb_inv]

private lemma logb2_two_thirds : Real.logb 2 (2 / 3 : ℝ) = 1 - Real.logb 2 3 := by
  rw [Real.logb_div (by norm_num) (by norm_num), logb2_two]

lemma squareLaw_pS (s : Fin 3) : squareLaw.pS s = 1 / 3 := by
  fin_cases s <;> simp [JointLaw.pS, squareLaw, rmap]

lemma squareLaw_pR_true : squareLaw.pR true = 2 / 3 := by
  simp [JointLaw.pR, squareLaw, rmap]
  rw [Fin.sum_univ_three]
  norm_num [Fin.ext_iff]

lemma squareLaw_pR_false : squareLaw.pR false = 1 / 3 := by
  simp [JointLaw.pR, squareLaw, rmap]

lemma squareLaw_pRS (r : Bool) (s : Fin 3) :
    squareLaw.pRS (r, s) = if r = rmap s then 1 / 3 else 0 := by
  simp [JointLaw.pRS, squareLaw]

lemma squareLaw_H_S : squareLaw.H_S = Real.logb 2 3 := by
  rw [JointLaw.H_S_eq_sum]
  simp only [Fin.sum_univ_three, squareLaw_pS]
  rw [logb2_third]
  ring

lemma squareLaw_H_RS : squareLaw.H_RS = Real.logb 2 3 := by
  rw [JointLaw.H_RS_eq_sum]
  simp only [Fintype.sum_bool, Fin.sum_univ_three, squareLaw_pRS, rmap, Fin.reduceEq, reduceIte,
    Bool.false_eq_true, Bool.true_eq_false, zero_mul, add_zero, zero_add]
  rw [logb2_third]
  ring

lemma squareLaw_H_R : squareLaw.H_R = Real.logb 2 3 - 2 / 3 := by
  rw [JointLaw.H_R_eq_sum]
  simp only [Fintype.sum_bool, squareLaw_pR_true, squareLaw_pR_false]
  rw [logb2_third, logb2_two_thirds]
  ring

/-- **Paper claim C7 (negative control).** For `S` uniform on `{-1,0,1}` and `R = S²`,
the covariance of `R` and `S` vanishes, yet the mutual information is
`I(R;S) = log₂ 3 - 2/3 = 0.9182958…` bit, which is strictly positive.
Hence zero covariance does not certify representation–proxy independence. -/
theorem zero_covariance_does_not_certify_invariance :
    squareLaw.cov rval sval = 0 ∧
      squareLaw.I_RS = Real.logb 2 3 - 2 / 3 ∧ 0 < squareLaw.I_RS := by
  sorry

end Viridis.Run126V2

namespace Viridis.Run126V2

/-! ## Claims version 1 left out

Report #166 (@Agwstin) found that the ceiling's witness had zero leakage and zero task information.
The boundary cases of Table 1 were found while preparing this version. -/

/-- A witness for the ceiling with positive leakage and positive task information. -/
theorem ceiling_nondegenerate_witness :
    ∃ J : JointLaw (Bool × Option Bool) (Bool × Bool) Bool,
      J.I_RS = 1 / 2 ∧ J.H_Y_given_S = 1 ∧ J.I_RY = 3 / 2 ∧ J.I_RY ≤ J.H_Y_given_S + 1 / 2 := by
  sorry

/-- Table 1, row 3, for any leakage: when the target is the proxy (`Y = S`), task information equals
leakage exactly. The binary symmetric channel is one case. -/
theorem target_is_proxy {ρ η : Type*} [Fintype ρ] [Fintype η] (J : JointLaw ρ η η)
    (hdiag : ∀ r y s, y ≠ s → J.p r y s = 0) : J.I_RY = J.I_RS := by
  sorry

/-- A target `Y` with law `a`, an independent proxy `S` with law `b`, and `R = Y`. -/
def copyLaw {η σ : Type*} [Fintype η] [Fintype σ] [DecidableEq η] (a : η → ℝ) (b : σ → ℝ)
    (ha : ∀ y, 0 ≤ a y) (hb : ∀ s, 0 ≤ b s) (sa : ∑ y, a y = 1) (sb : ∑ s, b s = 1) :
    JointLaw η η σ where
  p r y s := if r = y then a y * b s else 0
  nonneg r y s := by split_ifs; exacts [mul_nonneg (ha y) (hb s), le_rfl]
  total := by
    have : ∀ r : η, ∑ y, ∑ s, (if r = y then a y * b s else 0) = a r := fun r => by
      rw [Finset.sum_eq_single r (fun y _ h => by simp [h.symm]) (by simp)]
      simp [← Finset.mul_sum, sb]
    simp_rw [this, sa]

/-- Table 1, row 1: when the target is independent of the proxy, releasing the target itself leaks
nothing and carries all of `H(Y)`. Perfect invariance is not always costly. -/
theorem free_invariance {η σ : Type*} [Fintype η] [Fintype σ] [DecidableEq η] (a : η → ℝ)
    (b : σ → ℝ) (ha : ∀ y, 0 ≤ a y) (hb : ∀ s, 0 ≤ b s) (sa : ∑ y, a y = 1) (sb : ∑ s, b s = 1) :
    (copyLaw a b ha hb sa sb).I_RS = 0 ∧
    (copyLaw a b ha hb sa sb).I_RY = (copyLaw a b ha hb sa sb).H_Y ∧
    (copyLaw a b ha hb sa sb).H_Y = Hs a := by
  sorry

/-- Table 1, row 5: a representation drawn independently of `(Y, S)`. -/
def noiseLaw {ρ η σ : Type*} [Fintype ρ] [Fintype η] [Fintype σ] (u : ρ → ℝ) (v : η → σ → ℝ)
    (hu : ∀ r, 0 ≤ u r) (hv : ∀ y s, 0 ≤ v y s) (su : ∑ r, u r = 1) (sv : ∑ y, ∑ s, v y s = 1) :
    JointLaw ρ η σ where
  p r y s := u r * v y s
  nonneg r y s := mul_nonneg (hu r) (hv y s)
  total := by simp_rw [← Finset.mul_sum, sv, mul_one, su]

/-- Independent noise leaks nothing and carries no task information, however large its entropy;
three fair noise bits have entropy `3`. -/
theorem independent_noise {ρ η σ : Type*} [Fintype ρ] [Fintype η] [Fintype σ] (u : ρ → ℝ)
    (v : η → σ → ℝ) (hu : ∀ r, 0 ≤ u r) (hv : ∀ y s, 0 ≤ v y s) (su : ∑ r, u r = 1)
    (sv : ∑ y, ∑ s, v y s = 1) :
    (noiseLaw u v hu hv su sv).I_RY = 0 ∧ (noiseLaw u v hu hv su sv).I_RS = 0 ∧
    Hs (fun _ : Fin 8 => (1 / 8 : ℝ)) = 3 := by
  sorry

end Viridis.Run126V2
