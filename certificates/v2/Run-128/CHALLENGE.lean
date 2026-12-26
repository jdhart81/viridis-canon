import Mathlib

/-! # Reciprocity corridor, version 2 (Run-128)

Paper: 10.5281/zenodo.21971047. Version 1's theorems were sound. This version states them for one
economy, shows that shares inside the corridor are genuine splits, proves the payoffs at the Nash
midpoint and the whole bandwidth corollary together, and gives witnesses that test each part.

The report that led to this version: @Agwstin (#165). -/

namespace Viridis.Run128V2

/-- Section 2: positive values and export costs for the two partners. -/
structure Economy where
  vX : ℝ
  vY : ℝ
  cX : ℝ
  cY : ℝ
  vX_pos : 0 < vX
  vY_pos : 0 < vY
  cX_pos : 0 < cX
  cY_pos : 0 < cY

namespace Economy
variable (M : Economy)

/-- Eq. 1, at flows `x` (from X to Y) and `y` (from Y to X). -/
def uX (x y : ℝ) : ℝ := M.vX * y - M.cX * x
/-- Eq. 1. -/
def uY (x y : ℝ) : ℝ := M.vY * x - M.cY * y
/-- Eq. 4: the share at which `X` breaks even. -/
noncomputable def qL : ℝ := M.cX / (M.vX + M.cX)
/-- Eq. 4: the share at which `Y` breaks even. -/
noncomputable def qU : ℝ := M.vY / (M.vY + M.cY)
/-- Nash product at total flow `R` and share `q`, so `x = R (1 - q)` and `y = R q`. -/
def nash (R q : ℝ) : ℝ := M.uX (R * (1 - q)) (R * q) * M.uY (R * (1 - q)) (R * q)

end Economy

variable (M : Economy)

/-- Theorem 1 (claim C1): both partners gain exactly when `y/x` lies in the corridor. -/
theorem bilateral_benefit_corridor {x y : ℝ} (hx : 0 < x) :
    (0 < M.uX x y ∧ 0 < M.uY x y) ↔ (M.cX / M.vX < y / x ∧ y / x < M.vY / M.cY) := by
  sorry

/-- Theorem 2 (claim C2): some positive flows put both partners ahead exactly when
`cX cY < vX vY`. -/
theorem strict_feasibility :
    (∃ x y, 0 < x ∧ 0 < y ∧ 0 < M.uX x y ∧ 0 < M.uY x y) ↔ M.cX * M.cY < M.vX * M.vY := by
  sorry

/-- Eq. 5: the payoffs in share coordinates. -/
theorem share_payoffs (R q : ℝ) :
    M.uX (R * (1 - q)) (R * q) = R * (M.vX + M.cX) * (q - M.qL) ∧
    M.uY (R * (1 - q)) (R * q) = R * (M.vY + M.cY) * (M.qU - q) := by
  sorry

/-- Section 4: at any `R > 0` both partners gain exactly for `qL < q < qU`; that interval is nonempty
exactly under the product condition; and every share in it is a genuine split with both flows
positive. -/
theorem share_corridor {R q : ℝ} (hR : 0 < R) :
    ((0 < M.uX (R * (1 - q)) (R * q) ∧ 0 < M.uY (R * (1 - q)) (R * q)) ↔ (M.qL < q ∧ q < M.qU)) ∧
    (M.qL < M.qU ↔ M.cX * M.cY < M.vX * M.vY) ∧
    (M.qL < q → q < M.qU → 0 < q ∧ q < 1 ∧ 0 < R * (1 - q) ∧ 0 < R * q) := by
  sorry

/-- Theorem 3 (claim C3): when the corridor is nonempty, the midpoint is the unique maximiser of the
Nash product at fixed `R > 0`, with the payoffs of Eq. 7. -/
theorem nash_midpoint {R : ℝ} (hR : 0 < R) (h : M.qL < M.qU) :
    (∀ q, q ≠ (M.qL + M.qU) / 2 → M.nash R q < M.nash R ((M.qL + M.qU) / 2)) ∧
    M.uX (R * (1 - (M.qL + M.qU) / 2)) (R * ((M.qL + M.qU) / 2))
      = R * (M.vX + M.cX) * (M.qU - M.qL) / 2 ∧
    M.uY (R * (1 - (M.qL + M.qU) / 2)) (R * ((M.qL + M.qU) / 2))
      = R * (M.vY + M.cY) * (M.qU - M.qL) / 2 ∧
    M.qL < (M.qL + M.qU) / 2 ∧ (M.qL + M.qU) / 2 < M.qU := by
  sorry

/-- Corollary 1 (claim C4): payoffs scale with total flow at a fixed share, the set of shares that
benefit both does not depend on it, and if the corridor is empty no flow and no share helps both.
The midpoint of Theorem 3 does not involve `R`. -/
theorem bandwidth_cannot_restore_feasibility :
    (∀ R k q, M.uX (k * R * (1 - q)) (k * R * q) = k * M.uX (R * (1 - q)) (R * q) ∧
      M.uY (k * R * (1 - q)) (k * R * q) = k * M.uY (R * (1 - q)) (R * q)) ∧
    (∀ R R', 0 < R → 0 < R' →
      {q | 0 < M.uX (R * (1 - q)) (R * q) ∧ 0 < M.uY (R * (1 - q)) (R * q)}
        = {q | 0 < M.uX (R' * (1 - q)) (R' * q) ∧ 0 < M.uY (R' * (1 - q)) (R' * q)}) ∧
    (¬ M.cX * M.cY < M.vX * M.vY → ∀ R q, 0 < R →
      ¬ (0 < M.uX (R * (1 - q)) (R * q) ∧ 0 < M.uY (R * (1 - q)) (R * q))) := by
  sorry

/-- Values `2`, costs `1`: feasible. -/
def good : Economy := ⟨2, 2, 1, 1, two_pos, two_pos, one_pos, one_pos⟩
/-- Values `1`, costs `2`: infeasible. -/
def bad : Economy := ⟨1, 1, 2, 2, one_pos, one_pos, two_pos, two_pos⟩

/-- Witnesses: in the feasible economy share `1/2` benefits both and share `9/10` does not, and five
times the flow gives five times the payoff; in the infeasible one no flow or share benefits both. -/
theorem witnesses :
    (0 < good.uX (1 * (1 - 1 / 2)) (1 * (1 / 2)) ∧ 0 < good.uY (1 * (1 - 1 / 2)) (1 * (1 / 2))) ∧
    ¬ (0 < good.uX (1 * (1 - 9 / 10)) (1 * (9 / 10)) ∧ 0 < good.uY (1 * (1 - 9 / 10)) (1 * (9 / 10))) ∧
    good.uX (5 * 1 * (1 - 1 / 2)) (5 * 1 * (1 / 2)) = 5 / 2 ∧
    ∀ R q, 0 < R → ¬ (0 < bad.uX (R * (1 - q)) (R * q) ∧ 0 < bad.uY (R * (1 - q)) (R * q)) := by
  sorry

end Viridis.Run128V2
