import Mathlib
import ViridisStatements.P9.EquivalentSoilMass

namespace Candidate

open ViridisStatements.P9.EquivalentSoilMass

/-- The overstatement in closed form. -/
theorem overstatement_eq (c0 c1 ρ0 ρ1 d : ℝ) :
    overstatement c0 c1 ρ0 ρ1 d = c1 * d * (ρ1 - ρ0) := by
  unfold overstatement stockFD stockESM
  ring

theorem main : ViridisStatements.P9.EquivalentSoilMass.Statement := by
  refine ⟨?_, ?_, ?_⟩
  · intro c0 c1 ρ0 ρ1 d
    exact overstatement_eq c0 c1 ρ0 ρ1 d
  · intro c0 c1 ρ0 ρ1 d hc hd
    have hcd : 0 < c1 * d := mul_pos hc hd
    rw [overstatement_eq]
    constructor
    · constructor
      · intro h
        have := (pos_iff_pos_of_mul_pos h).mp hcd
        linarith
      · intro h
        exact mul_pos hcd (by linarith)
    · constructor
      · intro h
        rcases mul_eq_zero.mp h with h | h
        · exact absurd h hcd.ne'
        · linarith
      · intro h
        rw [h, sub_self, mul_zero]
  · intro c0 c1 ρ0 ρ1 d hc hd hlt
    rw [overstatement_eq]
    exact mul_neg_of_pos_of_neg (mul_pos hc hd) (by linarith)

end Candidate
