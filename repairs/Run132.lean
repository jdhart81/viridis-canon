import certificates.«Run-132».VERIFICATION_CANDIDATE_ATTEMPT_3

/-! Supplement for outside report #159 (Agwstin) on Run-132: a witness that satisfies the hypotheses
of the three certified theorems and applies each of them. -/

namespace Viridis.DScore.WeightCharter.Repair

noncomputable def w : Fin 2 → ℝ := ![3 / 10, 7 / 10]
noncomputable def v : Fin 2 → ℝ := ![6 / 10, 4 / 10]
noncomputable def z : Fin 2 → ℝ := ![4, 5]

theorem facts : (∀ i, 0 ≤ w i) ∧ (∀ i, 0 ≤ v i) ∧ ∑ i, w i = 1 ∧ ∑ i, v i = 1 ∧
    tv w v = 3 / 10 ∧ span z = 1 := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩
  · intro i; fin_cases i <;> norm_num [w]
  · intro i; fin_cases i <;> norm_num [v]
  · simp [w, Fin.sum_univ_two]; norm_num
  · simp [v, Fin.sum_univ_two]; norm_num
  · simp only [tv, w, v, Fin.sum_univ_two, Matrix.cons_val_zero, Matrix.cons_val_one]
    rw [abs_of_neg (by norm_num), abs_of_pos (by norm_num)]; norm_num
  · have hs : Finset.univ.sup' univ_nonempty_fin z = 5 := by
      refine le_antisymm (Finset.sup'_le _ _ fun i _ => ?_) (le_span_sup z 1)
      fin_cases i <;> simp [z]; norm_num
    have hi : Finset.univ.inf' univ_nonempty_fin z = 4 := by
      refine le_antisymm (span_inf_le z 0) (Finset.le_inf' _ _ fun i _ => ?_)
      fin_cases i <;> simp [z]; norm_num
    have : span z = Finset.univ.sup' univ_nonempty_fin z - Finset.univ.inf' univ_nonempty_fin z := rfl
    rw [this, hs, hi]; norm_num

/-- All three theorems applied: the change is within the certificate, the sign is preserved at
charter radius `3/10`, and the best simplex score is `max z`. -/
theorem charter_witness :
    |score w z - score v z| ≤ 3 / 10 ∧ 0 < score w z ∧
    (⨆ i, z i) = ⨆ u : SimplexWeights 2, score u.1 z := by
  obtain ⟨hw, hv, sw, sv, ht, hs⟩ := facts
  refine ⟨?_, ?_, unrestricted_simplex_optimum z⟩
  · have := tv_range_certificate w v z hw hv sw sv
    rwa [ht, hs, mul_one] at this
  · refine strict_rank_stability w v z (3 / 10) hw hv sw sv ht.le ?_
    rw [hs]
    simp [score, v, z, Fin.sum_univ_two]; norm_num

end Viridis.DScore.WeightCharter.Repair
