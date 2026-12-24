import certificates.«Run-126».VERIFICATION_CANDIDATE

/-! Supplement for outside report #166 (Agwstin) on Run-126. The certified theorems stand; the
listed witness for the ceiling used `δ = 0` and `I(R;Y) = 0`. This one has positive leakage and
positive task information, and applies the ceiling theorem. -/

namespace Viridis.Run126.PaperFormalization.Repair

theorem ceiling_nondegenerate_witness :
    ∃ J : JointLaw (Bool × Option Bool) (Bool × Bool) Bool,
      J.I_RS = 1 / 2 ∧ J.H_Y_given_S = 1 ∧ J.I_RY = 3 / 2 ∧ J.I_RY ≤ J.H_Y_given_S + 1 / 2 := by
  have h := erasure_family_tightness (1 / 2) (by norm_num) (by norm_num)
  refine ⟨erasureLaw (1 / 2) (by norm_num) (by norm_num), h.1, h.2.1, ?_, ?_⟩
  · have := h.2.2.1; linarith
  · exact forbidden_proxy_capacity_ceiling _ _ h.1.le

end Viridis.Run126.PaperFormalization.Repair
