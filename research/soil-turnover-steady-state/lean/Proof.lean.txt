import Mathlib
import ViridisStatements.P9.SoilTurnover

namespace Candidate

open ViridisStatements.P9.SoilTurnover

/-- One step shrinks the gap to the steady state by the factor `1 - k`. -/
lemma step_gap (k I C : ℝ) (hk : 0 < k) :
    step k I C - steady k I = (1 - k) * (C - steady k I) := by
  unfold step steady
  field_simp
  ring

/-- Closed form of the gap after `n` years. -/
lemma stock_gap (k I : ℝ) (hk : 0 < k) :
    ∀ (n : ℕ) (C : ℝ), stock k I n C - steady k I = (1 - k) ^ n * (C - steady k I) := by
  intro n
  induction n with
  | zero => intro C; simp [stock]
  | succ n ih =>
    intro C
    have h : stock k I (n + 1) C = stock k I n (step k I C) := by
      simp only [stock, Function.iterate_succ_apply]
    rw [h, ih, step_gap k I C hk]
    ring

theorem main : ViridisStatements.P9.SoilTurnover.Statement := by
  refine ⟨?_, ?_, ?_, ?_⟩
  · intro k I hk _ _
    have := step_gap k I (steady k I) hk
    linarith [this]
  · intro k I hk _ _
    exact stock_gap k I hk
  · intro k I hk hk1 _ n C
    have h0 : 0 ≤ 1 - k := by linarith
    have h1 : 1 - k ≤ 1 := by linarith
    have hp0 : 0 ≤ (1 - k) ^ n := pow_nonneg h0 n
    have hp1 : (1 - k) ^ n ≤ 1 := pow_le_one₀ h0 h1
    have gn := stock_gap k I hk n C
    have gn1 := stock_gap k I hk (n + 1) C
    refine ⟨?_, ?_⟩
    · rw [gn, abs_mul, abs_of_nonneg hp0]
      exact mul_le_of_le_one_left (abs_nonneg _) hp1
    · intro hC
      have hd : C - steady k I ≤ 0 := by linarith
      rw [pow_succ] at gn1
      constructor
      · -- stock (n+1) - stock n = (1-k)^n * (C - s) * ((1-k) - 1) = (1-k)^n * k * (s - C) ≥ 0
        have : stock k I (n + 1) C - stock k I n C
            = (1 - k) ^ n * k * (steady k I - C) := by
          linarith [gn, gn1]
        have : 0 ≤ (1 - k) ^ n * k * (steady k I - C) :=
          mul_nonneg (mul_nonneg hp0 hk.le) (by linarith)
        linarith
      · have : (1 - k) ^ n * (1 - k) * (C - steady k I) ≤ 0 :=
          mul_nonpos_of_nonneg_of_nonpos (mul_nonneg hp0 h0) hd
        linarith
  · intro k I hk _ _
    refine ⟨?_, ?_⟩
    · intro I' hI
      unfold steady
      exact div_lt_div_of_pos_right hI hk
    · intro k' hk' hI
      unfold steady
      exact div_lt_div_of_pos_left hI hk hk'

end Candidate
