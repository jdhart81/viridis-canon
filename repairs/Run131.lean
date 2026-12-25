import certificates.«Run-131».VERIFICATION_CANDIDATE

/-! Repairs for outside reports #150 (radov23-source), #168 (MinjaeW) and #175 (fit11-agent) on
Run-131: thresholds derived from the two-state objective, and the loop area from real integrals. -/

namespace Viridis.Cognition.CognitiveSwitchingHysteresis.Repair
open MeasureTheory intervalIntegral

/-- Payoff of moving to state `s'` (`1` or `-1`) at evidence `h`, minus a switching penalty. -/
def payoff (bias h s' penalty : ℝ) : ℝ := s' * (h + bias) - penalty

/-- C131-01, derived: from `+` the switch pays exactly below `hDown`; from `-` exactly above `hUp`. -/
theorem thresholds_from_objective (bias cpm cmp h : ℝ) :
    (payoff bias h 1 0 < payoff bias h (-1) cpm ↔ h < hDown bias cpm) ∧
    (payoff bias h (-1) 0 < payoff bias h 1 cmp ↔ hUp bias cmp < h) := by
  unfold payoff hDown hUp
  constructor <;> constructor <;> intro H <;> linarith

/-- C131-02, strict: the band has positive width as soon as one penalty is positive, and bias
leaves the width unchanged. -/
theorem strict_band (bias delta cpm cmp : ℝ) (h : 0 < cpm + cmp) :
    hDown bias cpm < hUp bias cmp ∧ 0 < bandWidth bias cpm cmp ∧
    bandWidth (bias + delta) cpm cmp = bandWidth bias cpm cmp := by
  unfold bandWidth hDown hUp
  refine ⟨by linarith, by linarith, by ring⟩

/-- C131-02, last clause: adding `delta` to the bias moves the centre of the band by `-delta`. -/
theorem band_centre_translates (bias delta cpm cmp : ℝ) :
    (hDown (bias + delta) cpm + hUp (bias + delta) cmp) / 2
      = (hDown bias cpm + hUp bias cmp) / 2 - delta := by
  unfold hDown hUp
  ring

/-- State along a sweep that flips from `-1` to `+1` at threshold `t`. -/
noncomputable def step (t h : ℝ) : ℝ := if h ≤ t then -1 else 1

theorem step_monotone (t : ℝ) : Monotone (step t) := by
  intro a b hab
  unfold step
  split_ifs with h1 h2 h2
  · exact le_rfl
  · norm_num
  · exact absurd (hab.trans h2) h1
  · exact le_rfl

theorem integral_step (L H t : ℝ) (h1 : L ≤ t) (h2 : t ≤ H) :
    ∫ h in L..H, step t h = (H - t) - (t - L) := by
  have hi : ∀ a b, IntervalIntegrable (step t) volume a b := fun a b =>
    (step_monotone t).intervalIntegrable
  rw [← integral_add_adjacent_intervals (hi L t) (hi t H)]
  have e1 : ∫ h in L..t, step t h = ∫ _ in L..t, (-1 : ℝ) := by
    refine integral_congr_ae (Filter.Eventually.of_forall fun x hx => ?_)
    rw [Set.uIoc_of_le h1] at hx
    simp [step, hx.2]
  have e2 : ∫ h in t..H, step t h = ∫ _ in t..H, (1 : ℝ) := by
    refine integral_congr_ae (Filter.Eventually.of_forall fun x hx => ?_)
    rw [Set.uIoc_of_le h2] at hx
    simp [step, not_le.mpr hx.1]
  rw [e1, e2]
  simp
  ring

/-- C131-03, derived: sweep up from `L` to `H` (flip at `hUp`), then down (flip at `hDown`). The
state-evidence integral round the loop is `signedLoopIntegral`, with absolute value the sum of the
two penalties. -/
theorem loop_integral (bias cpm cmp L H : ℝ) (h1 : 0 ≤ cpm) (h2 : 0 ≤ cmp)
    (hL : L ≤ hDown bias cpm) (hH : hUp bias cmp ≤ H) :
    (∫ h in L..H, step (hUp bias cmp) h) + (∫ h in H..L, step (hDown bias cpm) h)
      = signedLoopIntegral bias cpm cmp ∧
    |(∫ h in L..H, step (hUp bias cmp) h) + (∫ h in H..L, step (hDown bias cpm) h)| = cpm + cmp := by
  have ho := threshold_order bias cpm cmp h1 h2
  have e : (∫ h in L..H, step (hUp bias cmp) h) + (∫ h in H..L, step (hDown bias cpm) h)
      = signedLoopIntegral bias cpm cmp := by
    rw [integral_symm L H, integral_step L H _ (hL.trans ho) hH, integral_step L H _ hL (ho.trans hH)]
    unfold signedLoopIntegral
    ring
  exact ⟨e, by rw [e]; exact closed_loop_area_identity bias cpm cmp h1 h2⟩

/-- Witness: bias `0`, both penalties `2`, sweep over `[-3, 3]`. The loop area is `4`. -/
theorem loop_witness :
    |(∫ h in (-3 : ℝ)..3, step (hUp 0 2) h) + (∫ h in (3 : ℝ)..(-3), step (hDown 0 2) h)| = 4 := by
  rw [(loop_integral 0 2 2 (-3) 3 (by norm_num) (by norm_num) (by unfold hDown; norm_num)
    (by unfold hUp; norm_num)).2]
  norm_num

end Viridis.Cognition.CognitiveSwitchingHysteresis.Repair
