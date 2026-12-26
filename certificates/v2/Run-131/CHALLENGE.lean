import Mathlib

/-! # Directional switching hysteresis, version 2 (Run-131)

Paper: 10.5281/zenodo.21971042. Version 1 defined the switching thresholds and the loop area by
formula. Here the agent is the paper's: it compares the two incremental costs of Eq. 1 and keeps its
state on a tie. The thresholds, the history-dependent band and the state-evidence integral around a
completed sweep are derived from that rule.

Reports that led to this version: @radov23-source (#150), @MinjaeW (#168), @fit11-agent (#175). -/

open MeasureTheory intervalIntegral

namespace Viridis.Cognition.CognitiveSwitchingHysteresisV2

/-- The two states: `true` is `+1` and `false` is `-1`. -/
def val (s : Bool) : ℝ := if s then 1 else -1

/-- The switching penalty for leaving state `s`: `cpm` from `+1`, `cmp` from `-1`. -/
def penalty (cpm cmp : ℝ) (s : Bool) : ℝ := if s then cpm else cmp

/-- Eq. 1: the incremental objective for moving from `s` to `s'` at evidence `h` with bias `b`. -/
noncomputable def C (b cpm cmp h : ℝ) (s s' : Bool) : ℝ :=
  -(h + b) * val s' + if s' = s then 0 else penalty cpm cmp s

/-- The agent switches only if the other state is strictly cheaper. -/
def Switches (b cpm cmp h : ℝ) (s : Bool) : Prop := C b cpm cmp h s (!s) < C b cpm cmp h s s

/-- Eq. 2. -/
noncomputable def hDown (b cpm : ℝ) : ℝ := -b - cpm / 2

/-- Eq. 3. -/
noncomputable def hUp (b cmp : ℝ) : ℝ := -b + cmp / 2

/-- State at evidence `h` on a sweep that starts at `H` in state `+1` and decreases: `-1` exactly if
some evidence value already met made the agent switch down. -/
noncomputable def descending (b cpm cmp H h : ℝ) : ℝ :=
  open Classical in if ∃ x, h ≤ x ∧ x ≤ H ∧ Switches b cpm cmp x true then -1 else 1

/-- State at evidence `h` on a sweep that starts at `L` in state `-1` and increases. -/
noncomputable def ascending (b cpm cmp L h : ℝ) : ℝ :=
  open Classical in if ∃ x, L ≤ x ∧ x ≤ h ∧ Switches b cpm cmp x false then 1 else -1

/-- Claim C131-01: the thresholds of Eqs. 2 and 3 follow from the objective, and are ordered. -/
theorem thresholds_from_objective (b cpm cmp h : ℝ) :
    (Switches b cpm cmp h true ↔ h < hDown b cpm) ∧
    (Switches b cpm cmp h false ↔ hUp b cmp < h) ∧
    (0 ≤ cpm → 0 ≤ cmp → hDown b cpm ≤ hUp b cmp) := by
  sorry

/-- Between the thresholds either state persists, so the same evidence gives different choices from
opposite histories. -/
theorem history_dependence (b cpm cmp h : ℝ) (h1 : hDown b cpm ≤ h) (h2 : h ≤ hUp b cmp) :
    ¬ Switches b cpm cmp h true ∧ ¬ Switches b cpm cmp h false := by
  sorry

/-- Eqs. 4 and 5 (claim C131-02): width and centre of the band. The width is positive as soon as one
penalty is; a change `d` in bias moves the centre by `-d` and leaves the width alone. -/
theorem band_geometry (b d cpm cmp : ℝ) :
    hUp b cmp - hDown b cpm = (cpm + cmp) / 2 ∧
    (hUp b cmp + hDown b cpm) / 2 = -b + (cmp - cpm) / 4 ∧
    (0 < cpm + cmp → hDown b cpm < hUp b cmp) ∧
    hUp (b + d) cmp - hDown (b + d) cpm = hUp b cmp - hDown b cpm ∧
    (hUp (b + d) cmp + hDown (b + d) cpm) / 2 = (hUp b cmp + hDown b cpm) / 2 - d := by
  sorry

/-- Each branch of the sweep flips once, at its own threshold, and never flips back: on the way down
no evidence below `hDown` triggers a switch up, and on the way up none above `hUp` a switch down. -/
theorem sweep_states (b cpm cmp L H : ℝ) (h1 : 0 ≤ cpm) (h2 : 0 ≤ cmp) :
    (∀ h ≤ H, descending b cpm cmp H h = if h < hDown b cpm then -1 else 1) ∧
    (∀ h, L ≤ h → ascending b cpm cmp L h = if hUp b cmp < h then 1 else -1) ∧
    (∀ h < hDown b cpm, ¬ Switches b cpm cmp h false) ∧
    (∀ h > hUp b cmp, ¬ Switches b cpm cmp h true) := by
  sorry

theorem integral_down (L H t : ℝ) (h1 : L ≤ t) (h2 : t ≤ H) :
    ∫ h in L..H, (if h < t then (-1 : ℝ) else 1) = (H - t) - (t - L) := by
  sorry

theorem integral_up (L H t : ℝ) (h1 : L ≤ t) (h2 : t ≤ H) :
    ∫ h in L..H, (if t < h then (1 : ℝ) else -1) = (H - t) - (t - L) := by
  sorry

/-- Proposition 1, Eq. 6 (claim C131-03): sweep down from `H` to `L` and back up, crossing both
thresholds. The integral of the state against the evidence is `-(cpm + cmp)`, so the loop area is the
sum of the two penalties. -/
theorem closed_loop (b cpm cmp L H : ℝ) (h1 : 0 ≤ cpm) (h2 : 0 ≤ cmp)
    (hL : L ≤ hDown b cpm) (hH : hUp b cmp ≤ H) :
    (∫ h in H..L, descending b cpm cmp H h) + (∫ h in L..H, ascending b cpm cmp L h) = -(cpm + cmp) ∧
    |(∫ h in H..L, descending b cpm cmp H h) + (∫ h in L..H, ascending b cpm cmp L h)| = cpm + cmp := by
  sorry

/-- Eq. 7 (claim C131-04): the penalties are recovered from the bias and the thresholds. -/
theorem directional_cost_recovery (b cpm cmp : ℝ) :
    cpm = -2 * (hDown b cpm + b) ∧ cmp = 2 * (hUp b cmp + b) := by
  sorry

/-- Section 6 control: with zero penalties the thresholds coincide at `-b`. -/
theorem zero_cost_control (b : ℝ) : hDown b 0 = -b ∧ hUp b 0 = -b := by
  sorry

/-- Witness: no bias, both penalties `2`, sweep over `[-3, 3]`. The loop area is `4`, and at evidence
`0` neither state switches. -/
theorem loop_witness :
    |(∫ h in (3 : ℝ)..(-3), descending 0 2 2 3 h) + (∫ h in (-3 : ℝ)..3, ascending 0 2 2 (-3) h)| = 4 ∧
    ¬ Switches 0 2 2 0 true ∧ ¬ Switches 0 2 2 0 false := by
  sorry

end Viridis.Cognition.CognitiveSwitchingHysteresisV2
