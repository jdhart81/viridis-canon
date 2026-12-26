import certificates.«Run-137».VERIFICATION_CANDIDATE

/-! Repairs for outside reports #157 (whhhh1500) and #173 (fit11-agent) on Run-137. The certified
attainment theorem proved only the budget identity, and the witness used bare numbers. -/

namespace Viridis.IntelligenceBound.SymbioticAccounting.Repair

theorem powerStar_nonneg {n : ℕ} (w d : Fin n → ℝ) (P : ℝ) (hP : 0 ≤ P)
    (hw : ∀ i, 0 < w i) (hd : ∀ i, 0 < d i) (i : Fin n) : 0 ≤ powerStar w d P i := by
  have hs : 0 ≤ sum fun j => w j / d j :=
    Finset.sum_nonneg fun j _ => (div_pos (hw j) (hd j)).le
  exact div_nonneg (mul_nonneg hP (div_pos (hw i) (hd i)).le) hs

/-- Theorem 2 as the paper states it: `p*` is feasible, spends the budget, and its component
ceilings support exactly the rate `R*`, which no feasible allocation exceeds. -/
theorem allocation_feasible_and_optimal {n : ℕ} (w d : Fin n → ℝ) (P eps : ℝ) (hP : 0 ≤ P)
    (hw : ∀ i, 0 < w i) (hd : ∀ i, 0 < d i) (heps : 0 < eps)
    (hden : 0 < sum fun i => w i / d i) :
    (∀ i, 0 ≤ powerStar w d P i) ∧ sum (powerStar w d P) = P ∧
    (∀ i, w i * rateStar w d P eps = powerStar w d P i * d i / eps) ∧
    (∀ (p r : Fin n → ℝ) (R : ℝ), (∀ i, 0 ≤ p i) → sum p ≤ P →
      (∀ i, r i ≤ p i * d i / eps) → (∀ i, w i * R ≤ r i) → R ≤ rateStar w d P eps) := by
  refine ⟨powerStar_nonneg w d P hP hw hd, symbiotic_allocation_attains w d P eps hw hd hden, ?_, ?_⟩
  · intro i
    rw [← normalized_rates_equal w d P eps hw hd heps hden i, mul_div_cancel₀ _ (hw i).ne']
  · intro p r R hp hsum hr hR
    exact conjunctive_rate_upper_bound w d p r P eps R hw hd hp heps hden hsum hr hR

noncomputable def wW : Fin 2 → ℝ := ![1 / 2, 1 / 2]
noncomputable def dW : Fin 2 → ℝ := ![1 / 2, 1]

/-- Witness on the run's own definitions: two partners, `P = 12`, `eps = 2`. -/
theorem two_partner_witness :
    rateStar wW dW 12 2 = 4 ∧ powerStar wW dW 12 0 = 8 ∧ powerStar wW dW 12 1 = 4 ∧
    harmonicCoeff wW dW = 2 / 3 ∧ sum (powerStar wW dW 12) = 12 := by
  have hs : (sum fun i => wW i / dW i) = 3 / 2 := by
    simp [sum, wW, dW, Fin.sum_univ_two]; norm_num
  have hw : ∀ i, 0 < wW i := by intro i; fin_cases i <;> simp [wW]
  have hd : ∀ i, 0 < dW i := by intro i; fin_cases i <;> simp [dW]
  refine ⟨?_, ?_, ?_, ?_, symbiotic_allocation_attains wW dW 12 2 hw hd (by rw [hs]; norm_num)⟩
  · rw [rateStar, hs]; norm_num
  · rw [powerStar, hs]; simp [wW, dW]; norm_num
  · rw [powerStar, hs]; simp [wW, dW]; norm_num
  · rw [harmonicCoeff, hs]; norm_num

end Viridis.IntelligenceBound.SymbioticAccounting.Repair
