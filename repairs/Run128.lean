import certificates.«Run-128».VERIFICATION_CANDIDATE

/-! Supplement for outside report #165 (Agwstin) on Run-128: shares inside the corridor are genuine
splits, and a witness for the share-coordinate theorem and for every clause of C4. -/

namespace Viridis.Run128.PaperFormalization.Repair

/-- Any share in the corridor lies in `(0, 1)`, so both flows `R (1 - q)` and `R q` are positive. -/
theorem corridor_share_is_split {vX vY cX cY R q : ℝ} (hR : 0 < R) (hvX : 0 < vX) (hvY : 0 < vY)
    (hcX : 0 < cX) (hcY : 0 < cY) (h1 : qL vX cX < q) (h2 : q < qU vY cY) :
    0 < q ∧ q < 1 ∧ 0 < R * (1 - q) ∧ 0 < R * q := by
  have a : 0 < q := lt_trans (by unfold qL; positivity) h1
  have b : q < 1 := h2.trans (by unfold qU; rw [div_lt_one (by linarith)]; linarith)
  exact ⟨a, b, mul_pos hR (by linarith), mul_pos hR a⟩

/-- The Nash share is always such a split. -/
theorem nash_share_is_split {vX vY cX cY R : ℝ} (hR : 0 < R) (hvX : 0 < vX) (hvY : 0 < vY)
    (hcX : 0 < cX) (hcY : 0 < cY) (h : ProductCondition vX cX vY cY) :
    0 < R * (1 - (qL vX cX + qU vY cY) / 2) ∧ 0 < R * ((qL vX cX + qU vY cY) / 2) := by
  have hlt := (qL_lt_qU_iff_product_condition hvX hvY hcX hcY).2 h
  exact (corridor_share_is_split hR hvX hvY hcX hcY (by linarith) (by linarith)).2.2

/-- Share theorem on the feasible economy: share `1/2` benefits both, share `9/10` does not. -/
theorem share_witness :
    (0 < uXshare 2 1 1 (1 / 2) ∧ 0 < uYshare 2 1 1 (1 / 2)) ∧
    ¬ (0 < uXshare 2 1 1 (9 / 10) ∧ 0 < uYshare 2 1 1 (9 / 10)) := by
  constructor
  · exact (share_coordinate_corridor_equivalence (R := 1) (q := 1 / 2) one_pos two_pos two_pos
      one_pos one_pos).1.2 (by norm_num [qL, qU])
  · intro h
    have := (share_coordinate_corridor_equivalence (R := 1) (q := 9 / 10) one_pos two_pos two_pos
      one_pos one_pos).1.1 h
    norm_num [qL, qU] at this

/-- C4 (i) and (ii) on the same economy, for both partners. -/
theorem bandwidth_witness :
    {q : ℝ | 0 < uXshare 2 1 1 q ∧ 0 < uYshare 2 1 1 q}
      = {q : ℝ | 0 < uXshare 2 1 5 q ∧ 0 < uYshare 2 1 5 q} ∧
    uXshare 2 1 (5 * 1) (1 / 2) = 5 * uXshare 2 1 1 (1 / 2) ∧
    uYshare 2 1 (5 * 1) (1 / 2) = 5 * uYshare 2 1 1 (1 / 2) := by
  have h := bandwidth_scaling_cannot_restore_feasibility (vX := 2) (vY := 2) (cX := 1) (cY := 1)
    two_pos two_pos one_pos one_pos
  exact ⟨h.1 1 5 one_pos (by norm_num), h.2.1 1 5 (1 / 2)⟩

end Viridis.Run128.PaperFormalization.Repair
