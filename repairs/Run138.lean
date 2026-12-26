import certificates.«Run-138».VERIFICATION_CANDIDATE

/-! Repairs for outside reports #151 (radov23-source) and #172 (fit11-agent) on Run-138. -/

namespace Viridis.GaianSystems.AlignmentCone.Repair

/-- C5, the missing half: the residual budget is attained whenever every residual is
co-directional at its limit, `b i = eps i * a i`. -/
theorem residual_budget_sharp {n : ℕ} (w a eps : Fin n → ℝ)
    (hw : ∀ i, 0 ≤ w i) (ha : ∀ i, 0 ≤ a i) (heps : ∀ i, 0 ≤ eps i) :
    (∀ i, |eps i * a i| ≤ eps i * a i) ∧
    |sum fun i => w i * (eps i * a i)| = sum fun i => w i * eps i * a i := by
  refine ⟨fun i => (abs_of_nonneg (mul_nonneg (heps i) (ha i))).le, ?_⟩
  have h : (sum fun i => w i * (eps i * a i)) = sum fun i => w i * eps i * a i := by
    simp only [sum, mul_assoc]
  rw [h, abs_of_nonneg]
  exact Finset.sum_nonneg fun i _ => mul_nonneg (mul_nonneg (hw i) (heps i)) (ha i)

/-- C6 on an actual two-subsystem family: 99% of the weight points the right way, yet the
aggregate projection and the alignment score are negative. -/
theorem masking_family_witness :
    let w : Fin 2 → ℝ := ![99, 1]
    let a : Fin 2 → ℝ := ![1, -150]
    w 0 / sum w > 9 / 10 ∧ 0 < a 0 ∧ (sum fun i => w i * a i) = -51 ∧
    alignmentScore (sum fun i => w i * a i) 0 = -1 := by
  have h : (sum fun i : Fin 2 => (![99, 1] : Fin 2 → ℝ) i * (![1, -150] : Fin 2 → ℝ) i) = -51 := by
    simp [sum, Fin.sum_univ_two]; norm_num
  refine ⟨?_, by simp, h, ?_⟩
  · simp [sum, Fin.sum_univ_two]; norm_num
  · simp only [h, alignmentScore]
    rw [show ((-51 : ℝ)) ^ 2 + 0 ^ 2 = 51 ^ 2 by norm_num, Real.sqrt_sq (by norm_num)]
    norm_num

/-- C1 to C4 applied to one explicit family: weights `(1, 2)`, projections `(3, 1)`, residuals
`(1, -1/2)`, cone half-width `1/2`. -/
theorem subsystem_family_witness :
    let w : Fin 2 → ℝ := ![1, 2]
    let a : Fin 2 → ℝ := ![3, 1]
    let b : Fin 2 → ℝ := ![1, -1 / 2]
    0 < (sum fun i => w i * a i) ∧
    |sum fun i => w i * b i| ≤ 1 / 2 * (sum fun i => w i * a i) ∧
    1 / Real.sqrt (1 + (1 / 2 : ℝ) ^ 2) ≤
      alignmentScore (sum fun i => w i * a i) (sum fun i => w i * b i) := by
  intro w a b
  have hw : ∀ i, 0 < w i := by intro i; fin_cases i <;> simp [w]
  have ha : ∀ i, 0 < a i := by intro i; fin_cases i <;> simp [a]
  have hb : ∀ i, |b i| ≤ 1 / 2 * a i := by
    intro i; fin_cases i
    · simp [a, b]; norm_num
    · simp [a, b, abs_div]
  have h1 := aggregate_projection_positive w a hw ha
  have h2 := common_cone_closed_under_weighted_sum w a b (1 / 2) (fun i => (hw i).le)
    (fun i => (ha i).le) (by norm_num) hb
  exact ⟨h1, h2, uniform_cone_alignment_floor _ _ (1 / 2) h1 (by norm_num) h2⟩

end Viridis.GaianSystems.AlignmentCone.Repair
