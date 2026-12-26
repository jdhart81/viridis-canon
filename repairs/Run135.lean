import certificates.«Run-126».VERIFICATION_CANDIDATE
import certificates.«Run-135».VERIFICATION_CANDIDATE

/-! Repairs for outside reports #154 (radov23-source) and #180 (fit11-agent) on Run-135. The
certified theorem took seven real numbers and assumed `0 ≤ I(Y;X|S)`. Here `X, Y` have an actual finite law,
`S = f X`, every entropy is computed from that law, and the nonnegativity is proved. The entropy
library is the one certified in Run-126. -/

namespace Viridis.Applications.SufficientSanitization.Repair
open Finset Viridis.Run126.PaperFormalization

section General
variable {ρ η σ : Type*} [Fintype ρ] [Fintype η] [Fintype σ] [DecidableEq σ]

/-- The joint law of `(X, Y, S)` with `S = f X`. -/
def detLaw (P : ρ → η → ℝ) (f : ρ → σ) (h0 : ∀ x y, 0 ≤ P x y) (h1 : ∑ x, ∑ y, P x y = 1) :
    JointLaw ρ η σ where
  p x y s := if s = f x then P x y else 0
  nonneg := by intro x y s; split_ifs <;> simp [h0]
  total := by simpa using h1

/-- The Run-135 coordinates read off a joint law. -/
noncomputable def coords (J : JointLaw ρ η σ) : EntropyCoordinates where
  hX := J.H_R
  hS := J.H_S
  hY := J.H_Y
  hYX := J.H_RY
  hYS := J.H_YS
  hXS := J.H_RS
  hYXS := J.H_RYS

def swap (J : JointLaw ρ η σ) : JointLaw ρ σ η where
  p r s y := J.p r y s
  nonneg r s y := J.nonneg r y s
  total := by
    rw [← J.total]
    exact Finset.sum_congr rfl fun r _ => Finset.sum_comm

omit [DecidableEq σ] in
/-- `I(Y;X|S) ≥ 0` for every finite law: the premise the certified theorem assumed. -/
theorem residual_nonneg (J : JointLaw ρ η σ) : 0 ≤ iYXgivenS (coords J) := by
  have h := (swap J).I_RS_given_Y_nonneg
  rw [JointLaw.I_RS_given_Y_eq] at h
  have e1 : (swap J).H_RY = J.H_RS := rfl
  have e2 : (swap J).H_YS = J.H_YS := by
    simp only [JointLaw.H_YS_eq_sum]
    rw [Finset.sum_comm]
    rfl
  have e3 : (swap J).H_RYS = J.H_RYS := by
    simp only [JointLaw.H_RYS_eq_sum]
    congr 1
    exact Finset.sum_congr rfl fun r _ => Finset.sum_comm
  have e4 : (swap J).H_Y = J.H_S := by
    simp only [JointLaw.H_Y_eq_sum, JointLaw.H_S_eq_sum]
    have : ∀ s, (swap J).pY s = J.pS s := fun s => rfl
    simp only [this]
  rw [e1, e2, e3, e4] at h
  unfold iYXgivenS coords
  simp only
  linarith

variable (P : ρ → η → ℝ) (f : ρ → σ) (h0 : ∀ x y, 0 ≤ P x y) (h1 : ∑ x, ∑ y, P x y = 1)

theorem det_joint : (coords (detLaw P f h0 h1)).hXS = (coords (detLaw P f h0 h1)).hX := by
  show (detLaw P f h0 h1).H_RS = (detLaw P f h0 h1).H_R
  rw [JointLaw.H_RS_eq_sum, JointLaw.H_R_eq_sum]
  congr 1
  refine Finset.sum_congr rfl fun r _ => ?_
  have hp : ∀ s, (detLaw P f h0 h1).pRS (r, s) = if s = f r then ∑ y, P r y else 0 := by
    intro s; simp only [JointLaw.pRS, detLaw]; split_ifs <;> simp
  have hr : (detLaw P f h0 h1).pR r = ∑ y, P r y := by simp [JointLaw.pR, detLaw]
  simp [hp, hr, ite_mul]

theorem det_triple : (coords (detLaw P f h0 h1)).hYXS = (coords (detLaw P f h0 h1)).hYX := by
  show (detLaw P f h0 h1).H_RYS = (detLaw P f h0 h1).H_RY
  rw [JointLaw.H_RYS_eq_sum, JointLaw.H_RY_eq_sum]
  congr 1
  refine Finset.sum_congr rfl fun r _ => Finset.sum_congr rfl fun y _ => ?_
  have hr : (detLaw P f h0 h1).pRY (r, y) = P r y := by simp [JointLaw.pRY, detLaw]
  rw [hr]
  simp [detLaw, ite_mul]

/-- Theorem 1 for actual finite variables: the loss `I(Y;X) - I(Y;S)` equals `I(Y;X|S)`, is
nonnegative, and is at most `δ` under `δ`-sufficiency. Nothing about entropy is assumed. -/
theorem finite_law_relevance_accounting (δ : ℝ)
    (hδ : iYXgivenS (coords (detLaw P f h0 h1)) ≤ δ) :
    iYX (coords (detLaw P f h0 h1)) - iYS (coords (detLaw P f h0 h1))
      = iYXgivenS (coords (detLaw P f h0 h1)) ∧
    0 ≤ iYX (coords (detLaw P f h0 h1)) - iYS (coords (detLaw P f h0 h1)) ∧
    iYX (coords (detLaw P f h0 h1)) - iYS (coords (detLaw P f h0 h1)) ≤ δ := by
  refine ⟨?_, approximate_sufficiency_loss_bound _ δ (det_joint P f h0 h1) (det_triple P f h0 h1)
    (residual_nonneg _) hδ⟩
  rw [relevance_chain_identity _ (det_joint P f h0 h1) (det_triple P f h0 h1)]
  ring

end General

theorem logb2_four : Real.logb 2 (4 : ℝ) = 2 := by
  have h := logb2_quarter
  rw [one_div, Real.logb_inv] at h
  linarith

/-- `X = (Y, N)`: two independent fair bits, with the task equal to the first. -/
noncomputable def fairP : Bool × Bool → Bool → ℝ := fun x y => if y = x.1 then 1 / 4 else 0

noncomputable def fairLaw : JointLaw (Bool × Bool) Bool Bool :=
  detLaw fairP Prod.fst (by intro x y; unfold fairP; split_ifs <;> norm_num)
    (by simp [fairP])

/-- C4 from the law itself: `S = Y` keeps the one task bit and leaves one raw bit. -/
theorem fair_bit_witness :
    iYX (coords fairLaw) = 1 ∧ iYS (coords fairLaw) = 1 ∧
    iYXgivenS (coords fairLaw) = 0 ∧ hXgivenS (coords fairLaw) = 1 := by
  have hR : fairLaw.H_R = 2 := by
    simp [JointLaw.H_R_eq_sum, JointLaw.pR, fairLaw, detLaw, fairP]
    exact logb2_four
  have hS : fairLaw.H_S = 1 := by
    simp [JointLaw.H_S_eq_sum, JointLaw.pS, fairLaw, detLaw, fairP, Fintype.sum_prod_type]
    rw [show ((4 : ℝ)⁻¹ + 4⁻¹) = 1 / 2 by norm_num, logb2_half]; norm_num
  have hY : fairLaw.H_Y = 1 := by
    simp [JointLaw.H_Y_eq_sum, JointLaw.pY, fairLaw, detLaw, fairP, Fintype.sum_prod_type]
    rw [show ((4 : ℝ)⁻¹ + 4⁻¹) = 1 / 2 by norm_num, logb2_half]; norm_num
  have hRY : fairLaw.H_RY = 2 := by
    simp [JointLaw.H_RY_eq_sum, JointLaw.pRY, fairLaw, detLaw, fairP]
    exact logb2_four
  have hYS : fairLaw.H_YS = 1 := by
    simp [JointLaw.H_YS_eq_sum, JointLaw.pYS, fairLaw, detLaw, fairP, Fintype.sum_prod_type]
    rw [show ((4 : ℝ)⁻¹ + 4⁻¹) = 1 / 2 by norm_num, logb2_half]; norm_num
  have hRS : fairLaw.H_RS = 2 := (det_joint _ _ _ _).trans hR
  have hRYS : fairLaw.H_RYS = 2 := (det_triple _ _ _ _).trans hRY
  simp only [iYX, iYS, iYXgivenS, hXgivenS, coords, hR, hS, hY, hRY, hYS, hRS, hRYS]
  norm_num

end Viridis.Applications.SufficientSanitization.Repair
