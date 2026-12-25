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
  unfold Switches C penalty val hDown hUp
  simp only [Bool.not_true, Bool.not_false, if_true, if_false, Bool.false_eq_true, reduceCtorEq]
  refine ⟨⟨fun H => by linarith, fun H => by linarith⟩, ⟨fun H => by linarith, fun H => by linarith⟩,
    fun _ _ => by linarith⟩

/-- Between the thresholds either state persists, so the same evidence gives different choices from
opposite histories. -/
theorem history_dependence (b cpm cmp h : ℝ) (h1 : hDown b cpm ≤ h) (h2 : h ≤ hUp b cmp) :
    ¬ Switches b cpm cmp h true ∧ ¬ Switches b cpm cmp h false := by
  obtain ⟨a, c, -⟩ := thresholds_from_objective b cpm cmp h
  exact ⟨fun H => absurd (a.mp H) (not_lt.mpr h1), fun H => absurd (c.mp H) (not_lt.mpr h2)⟩

/-- Eqs. 4 and 5 (claim C131-02): width and centre of the band. The width is positive as soon as one
penalty is; a change `d` in bias moves the centre by `-d` and leaves the width alone. -/
theorem band_geometry (b d cpm cmp : ℝ) :
    hUp b cmp - hDown b cpm = (cpm + cmp) / 2 ∧
    (hUp b cmp + hDown b cpm) / 2 = -b + (cmp - cpm) / 4 ∧
    (0 < cpm + cmp → hDown b cpm < hUp b cmp) ∧
    hUp (b + d) cmp - hDown (b + d) cpm = hUp b cmp - hDown b cpm ∧
    (hUp (b + d) cmp + hDown (b + d) cpm) / 2 = (hUp b cmp + hDown b cpm) / 2 - d := by
  unfold hDown hUp
  exact ⟨by ring, by ring, fun h => by linarith, by ring, by ring⟩

/-- Each branch of the sweep flips once, at its own threshold, and never flips back: on the way down
no evidence below `hDown` triggers a switch up, and on the way up none above `hUp` a switch down. -/
theorem sweep_states (b cpm cmp L H : ℝ) (h1 : 0 ≤ cpm) (h2 : 0 ≤ cmp) :
    (∀ h ≤ H, descending b cpm cmp H h = if h < hDown b cpm then -1 else 1) ∧
    (∀ h, L ≤ h → ascending b cpm cmp L h = if hUp b cmp < h then 1 else -1) ∧
    (∀ h < hDown b cpm, ¬ Switches b cpm cmp h false) ∧
    (∀ h > hUp b cmp, ¬ Switches b cpm cmp h true) := by
  have t := fun h => thresholds_from_objective b cpm cmp h
  have o := (t 0).2.2 h1 h2
  refine ⟨fun h hh => ?_, fun h hh => ?_, fun h hh H => ?_, fun h hh H => ?_⟩
  · classical
    unfold descending
    refine if_congr ⟨fun ⟨x, a, _, c⟩ => ?_, fun a => ⟨h, le_rfl, hh, (t h).1.mpr a⟩⟩ rfl rfl
    exact a.trans_lt ((t x).1.mp c)
  · classical
    unfold ascending
    refine if_congr ⟨fun ⟨x, _, a, c⟩ => ?_, fun a => ⟨h, hh, le_rfl, (t h).2.1.mpr a⟩⟩ rfl rfl
    exact ((t x).2.1.mp c).trans_le a
  · have := (t h).2.1.mp H; linarith
  · have := (t h).1.mp H; linarith

theorem integral_down (L H t : ℝ) (h1 : L ≤ t) (h2 : t ≤ H) :
    ∫ h in L..H, (if h < t then (-1 : ℝ) else 1) = (H - t) - (t - L) := by
  have m : Monotone fun h : ℝ => if h < t then (-1 : ℝ) else 1 := by
    intro a c hac
    simp only
    split_ifs with x y y
    · exact le_rfl
    · norm_num
    · exact absurd (hac.trans_lt y) x
    · exact le_rfl
  rw [← integral_add_adjacent_intervals (m.intervalIntegrable (a := L) (b := t))
    (m.intervalIntegrable (a := t) (b := H))]
  have e1 : ∫ h in L..t, (if h < t then (-1 : ℝ) else 1) = ∫ _ in L..t, (-1 : ℝ) := by
    refine integral_congr_ae ?_
    filter_upwards [compl_mem_ae_iff.mpr (measure_singleton t)] with x hx hx'
    rw [Set.uIoc_of_le h1] at hx'
    exact if_pos (lt_of_le_of_ne hx'.2 hx)
  have e2 : ∫ h in t..H, (if h < t then (-1 : ℝ) else 1) = ∫ _ in t..H, (1 : ℝ) := by
    refine integral_congr_ae (Filter.Eventually.of_forall fun x hx => ?_)
    rw [Set.uIoc_of_le h2] at hx
    exact if_neg (not_lt.mpr hx.1.le)
  rw [e1, e2]
  simp
  ring

theorem integral_up (L H t : ℝ) (h1 : L ≤ t) (h2 : t ≤ H) :
    ∫ h in L..H, (if t < h then (1 : ℝ) else -1) = (H - t) - (t - L) := by
  rw [← integral_down L H t h1 h2]
  refine integral_congr_ae ?_
  filter_upwards [compl_mem_ae_iff.mpr (measure_singleton t)] with x hx _
  rcases lt_trichotomy x t with h | h | h
  · rw [if_neg (not_lt.mpr h.le), if_pos h]
  · exact absurd h hx
  · rw [if_pos h, if_neg (not_lt.mpr h.le)]

/-- Proposition 1, Eq. 6 (claim C131-03): sweep down from `H` to `L` and back up, crossing both
thresholds. The integral of the state against the evidence is `-(cpm + cmp)`, so the loop area is the
sum of the two penalties. -/
theorem closed_loop (b cpm cmp L H : ℝ) (h1 : 0 ≤ cpm) (h2 : 0 ≤ cmp)
    (hL : L ≤ hDown b cpm) (hH : hUp b cmp ≤ H) :
    (∫ h in H..L, descending b cpm cmp H h) + (∫ h in L..H, ascending b cpm cmp L h) = -(cpm + cmp) ∧
    |(∫ h in H..L, descending b cpm cmp H h) + (∫ h in L..H, ascending b cpm cmp L h)| = cpm + cmp := by
  obtain ⟨sd, sa, -, -⟩ := sweep_states b cpm cmp L H h1 h2
  have o := (thresholds_from_objective b cpm cmp 0).2.2 h1 h2
  have hLH : L ≤ H := hL.trans (o.trans hH)
  have e1 : ∫ h in L..H, descending b cpm cmp H h = (H - hDown b cpm) - (hDown b cpm - L) := by
    rw [← integral_down L H _ hL (o.trans hH)]
    refine integral_congr fun x hx => ?_
    rw [Set.uIcc_of_le hLH] at hx
    exact sd x hx.2
  have e2 : ∫ h in L..H, ascending b cpm cmp L h = (H - hUp b cmp) - (hUp b cmp - L) := by
    rw [← integral_up L H _ (hL.trans o) hH]
    refine integral_congr fun x hx => ?_
    rw [Set.uIcc_of_le hLH] at hx
    exact sa x hx.1
  have e : (∫ h in H..L, descending b cpm cmp H h) + (∫ h in L..H, ascending b cpm cmp L h)
      = -(cpm + cmp) := by
    rw [integral_symm L H, e1, e2]
    unfold hDown hUp; ring
  exact ⟨e, by rw [e, abs_neg, abs_of_nonneg (by linarith)]⟩

/-- Eq. 7 (claim C131-04): the penalties are recovered from the bias and the thresholds. -/
theorem directional_cost_recovery (b cpm cmp : ℝ) :
    cpm = -2 * (hDown b cpm + b) ∧ cmp = 2 * (hUp b cmp + b) := by
  unfold hDown hUp
  exact ⟨by ring, by ring⟩

/-- Section 6 control: with zero penalties the thresholds coincide at `-b`. -/
theorem zero_cost_control (b : ℝ) : hDown b 0 = -b ∧ hUp b 0 = -b := by
  unfold hDown hUp
  exact ⟨by ring, by ring⟩

/-- Witness: no bias, both penalties `2`, sweep over `[-3, 3]`. The loop area is `4`, and at evidence
`0` neither state switches. -/
theorem loop_witness :
    |(∫ h in (3 : ℝ)..(-3), descending 0 2 2 3 h) + (∫ h in (-3 : ℝ)..3, ascending 0 2 2 (-3) h)| = 4 ∧
    ¬ Switches 0 2 2 0 true ∧ ¬ Switches 0 2 2 0 false := by
  refine ⟨?_, history_dependence 0 2 2 0 (by unfold hDown; norm_num) (by unfold hUp; norm_num)⟩
  rw [(closed_loop 0 2 2 (-3) 3 (by norm_num) (by norm_num) (by unfold hDown; norm_num)
    (by unfold hUp; norm_num)).2]
  norm_num

end Viridis.Cognition.CognitiveSwitchingHysteresisV2
