import Mathlib

/-! # D-Score weight charter, version 2 (Run-132)

Paper: 10.5281/zenodo.22236741. Version 1 proved the bound, the rank corollary and the simplex
optimum. This version adds the claims it had no theorem for: sharpness under the paper's conditions,
the exact selection premium, the unit-width case, and why the margin must be strict.

The report that led to this version: @Agwstin (#159), on a witness that applied none of the
theorems. -/

open Finset

namespace Viridis.DScore.WeightCharterV2

variable {n : ℕ} [NeZero n]

/-- The weight simplex. -/
def Simplex (n : ℕ) : Set (Fin n → ℝ) := {w | (∀ i, 0 ≤ w i) ∧ ∑ i, w i = 1}

/-- The composite score. -/
def score (w z : Fin n → ℝ) : ℝ := ∑ i, w i * z i

/-- Total variation between weight vectors. -/
noncomputable def tv (w v : Fin n → ℝ) : ℝ := 1 / 2 * ∑ i, |w i - v i|

/-- `max z`. -/
noncomputable def top (z : Fin n → ℝ) : ℝ := univ.sup' univ_nonempty z
/-- `min z`. -/
noncomputable def bot (z : Fin n → ℝ) : ℝ := univ.inf' univ_nonempty z
/-- `range z = max z - min z`. -/
noncomputable def range (z : Fin n → ℝ) : ℝ := top z - bot z

theorem le_top (z : Fin n → ℝ) (i : Fin n) : z i ≤ top z := le_sup' z (mem_univ i)
theorem bot_le (z : Fin n → ℝ) (i : Fin n) : bot z ≤ z i := inf'_le z (mem_univ i)

theorem range_nonneg (z : Fin n → ℝ) : 0 ≤ range z := by
  have := (bot_le z 0).trans (le_top z 0); unfold range; linarith

/-- Proposition 1 (claim C1): `|S_w(z) - S_w0(z)| ≤ TV(w, w0) range(z)`. -/
theorem tv_range_certificate (w w0 z : Fin n → ℝ) (hw : w ∈ Simplex n) (h0 : w0 ∈ Simplex n) :
    |score w z - score w0 z| ≤ tv w w0 * range z := by
  set c := (top z + bot z) / 2 with hc
  have key : score w z - score w0 z = ∑ i, (w i - w0 i) * (z i - c) := by
    simp only [score, sub_mul, mul_sub, Finset.sum_sub_distrib, ← Finset.sum_mul, hw.2, h0.2]
    ring
  rw [key]
  calc |∑ i, (w i - w0 i) * (z i - c)| ≤ ∑ i, |(w i - w0 i) * (z i - c)| := abs_sum_le_sum_abs _ _
    _ ≤ ∑ i, |w i - w0 i| * (range z / 2) := by
        refine Finset.sum_le_sum fun i _ => ?_
        rw [abs_mul]
        refine mul_le_mul_of_nonneg_left (abs_le.mpr ?_) (abs_nonneg _)
        have a := bot_le z i
        have b := le_top z i
        unfold range
        constructor <;> linarith
    _ = tv w w0 * range z := by rw [← Finset.sum_mul]; unfold tv; ring

/-- Corollary 1 (claim C2), for projects `x` and `y`: a charter margin above `rho * range (x - y)`
cannot be reversed by any weights within `rho` of the charter. -/
theorem rank_stability (w w0 x y : Fin n → ℝ) (rho : ℝ) (hw : w ∈ Simplex n) (h0 : w0 ∈ Simplex n)
    (hr : tv w w0 ≤ rho) (hm : rho * range (x - y) < score w0 x - score w0 y) :
    score w y < score w x := by
  have e : ∀ u : Fin n → ℝ, score u (x - y) = score u x - score u y := fun u => by
    simp [score, mul_sub, Finset.sum_sub_distrib]
  have h1 := abs_le.mp (tv_range_certificate w w0 (x - y) hw h0)
  have h2 := mul_le_mul_of_nonneg_right hr (range_nonneg (x - y))
  rw [e, e] at h1
  linarith [h1.1]

/-- When the contrasts lie in an interval of width one, scores move by at most `rho`, whatever `n`. -/
theorem unit_width (w w0 z : Fin n → ℝ) (rho : ℝ) (hw : w ∈ Simplex n) (h0 : w0 ∈ Simplex n)
    (hr : tv w w0 ≤ rho) (hz : range z ≤ 1) : |score w z - score w0 z| ≤ rho := by
  have h1 := tv_range_certificate w w0 z hw h0
  have h2 : 0 ≤ tv w w0 := by
    unfold tv; have := Finset.sum_nonneg fun i (_ : i ∈ univ) => abs_nonneg (w i - w0 i); linarith
  nlinarith [range_nonneg z]

/-- Section 3.2, sharpness: if `a` minimises `z`, `b` maximises it, and the charter has mass at least
`rho` on `a`, then moving `rho` from `a` to `b` stays in the simplex, costs exactly `rho` in total
variation and moves the score by exactly `rho * range z`. The paper's condition `w0 b ≤ 1 - rho`
follows from the others when `a ≠ b`. -/
theorem certificate_sharp (w0 z : Fin n → ℝ) (rho : ℝ) (a b : Fin n) (h0 : w0 ∈ Simplex n)
    (hab : a ≠ b) (ha : ∀ i, z a ≤ z i) (hb : ∀ i, z i ≤ z b) (hr : 0 ≤ rho) (hm : rho ≤ w0 a) :
    ∃ w ∈ Simplex n, tv w w0 = rho ∧ score w z - score w0 z = rho * range z := by
  set d : Fin n → ℝ := fun i => (if i = b then rho else 0) - if i = a then rho else 0 with hd
  have hda : d a = -rho := by simp [hd, hab]
  have hdb : d b = rho := by simp [hd, hab.symm]
  have hds : ∀ f : Fin n → ℝ, ∑ i, d i * f i = rho * f b - rho * f a := fun f => by
    simp [hd, sub_mul, Finset.sum_sub_distrib, ite_mul]
  have hrange : range z = z b - z a := by
    have h1 : top z = z b := le_antisymm (sup'_le _ _ fun i _ => hb i) (le_top z b)
    have h2 : bot z = z a := le_antisymm (bot_le z a) (le_inf' _ _ fun i _ => ha i)
    unfold range; rw [h1, h2]
  refine ⟨fun i => w0 i + d i, ⟨fun i => ?_, ?_⟩, ?_, ?_⟩
  · have := h0.1 i
    show 0 ≤ w0 i + d i
    by_cases h1 : i = a
    · subst h1; rw [hda]; linarith
    · by_cases h2 : i = b
      · subst h2; rw [hdb]; linarith
      · simp [hd, h1, h2, this]
  · have := hds fun _ => 1
    simp only [mul_one, sub_self] at this
    rw [Finset.sum_add_distrib, h0.2, this, add_zero]
  · have : ∀ i, |w0 i + d i - w0 i| = (if i = b then rho else 0) + if i = a then rho else 0 := by
      intro i
      rw [add_sub_cancel_left]
      by_cases h1 : i = a
      · subst h1; rw [hda, abs_neg, abs_of_nonneg hr]; simp [hab]
      · by_cases h2 : i = b
        · subst h2; rw [hdb, abs_of_nonneg hr]; simp [h1]
        · simp [hd, h1, h2]
    unfold tv
    simp only [this]
    rw [Finset.sum_add_distrib]
    simp
    ring
  · have : score (fun i => w0 i + d i) z - score w0 z = ∑ i, d i * z i := by
      simp [score, add_mul, Finset.sum_add_distrib]
    rw [this, hds, hrange]; ring

/-- Eq. 4 (claim C3): over the whole simplex the best score is `max z`, for any signs. So the premium
from choosing weights after the fact is exactly `max z - S_w0(z)`, and it is never negative. -/
theorem simplex_optimum_and_premium (z : Fin n → ℝ) :
    IsGreatest {s | ∃ w ∈ Simplex n, s = score w z} (top z) ∧
    ∀ w0 ∈ Simplex n,
      IsGreatest {g | ∃ w ∈ Simplex n, g = score w z - score w0 z} (top z - score w0 z) ∧
      0 ≤ top z - score w0 z := by
  have up : ∀ w ∈ Simplex n, score w z ≤ top z := fun w hw => by
    calc score w z ≤ ∑ i, w i * top z :=
          Finset.sum_le_sum fun i _ => mul_le_mul_of_nonneg_left (le_top z i) (hw.1 i)
      _ = top z := by rw [← Finset.sum_mul, hw.2, one_mul]
  obtain ⟨k, -, hk⟩ := exists_mem_eq_sup' (univ_nonempty (α := Fin n)) z
  have hv : (fun i => if i = k then (1 : ℝ) else 0) ∈ Simplex n :=
    ⟨fun i => by simp only; split_ifs <;> norm_num, by simp⟩
  have hs : top z = score (fun i => if i = k then (1 : ℝ) else 0) z := by
    unfold top; rw [hk]; simp [score]
  refine ⟨⟨⟨_, hv, hs⟩, ?_⟩, fun w0 h0 => ⟨⟨⟨_, hv, by rw [hs]⟩, ?_⟩, by linarith [up w0 h0]⟩⟩
  · rintro s ⟨w, hw, rfl⟩; exact up w hw
  · rintro g ⟨w, hw, rfl⟩; linarith [up w hw]

omit [NeZero n] in
theorem pair_simplex {p q : ℝ} (hp : 0 ≤ p) (hq : 0 ≤ q) (h : p + q = 1) : ![p, q] ∈ Simplex 2 :=
  ⟨fun i => by fin_cases i <;> simpa, by simpa [Fin.sum_univ_two] using h⟩

theorem pair_range {p q : ℝ} (h : p ≤ q) : range ![p, q] = q - p := by
  have h1 : top ![p, q] = q :=
    le_antisymm (sup'_le _ _ fun i _ => by fin_cases i <;> simp [h]) (le_top ![p, q] 1)
  have h2 : bot ![p, q] = p :=
    le_antisymm (bot_le ![p, q] 0) (le_inf' _ _ fun i _ => by fin_cases i <;> simp [h])
  unfold range; rw [h1, h2]

/-- Section 3.3, the worked example: total variation `0.3`, range `5`, scores `2` and `3.5`. The
change equals the certificate exactly. -/
theorem worked_example :
    ![0.6, 0.4] ∈ Simplex 2 ∧ ![0.3, 0.7] ∈ Simplex 2 ∧
    tv ![0.3, 0.7] ![0.6, 0.4] = 0.3 ∧ range ![(0 : ℝ), 5] = 5 ∧
    score ![0.6, 0.4] ![0, 5] = 2 ∧ score ![0.3, 0.7] ![0, 5] = 3.5 ∧
    score ![0.3, 0.7] ![0, 5] - score ![0.6, 0.4] ![0, 5]
      = tv ![0.3, 0.7] ![0.6, 0.4] * range ![(0 : ℝ), 5] := by
  have ht : tv ![0.3, 0.7] ![0.6, 0.4] = 0.3 := by
    simp only [tv, Fin.sum_univ_two, Matrix.cons_val_zero, Matrix.cons_val_one]
    rw [abs_of_neg (by norm_num), abs_of_pos (by norm_num)]; norm_num
  have hr : range ![(0 : ℝ), 5] = 5 := by rw [pair_range (by norm_num)]; norm_num
  have h1 : score ![0.6, 0.4] ![0, 5] = 2 := by simp [score, Fin.sum_univ_two]; norm_num
  have h2 : score ![0.3, 0.7] ![0, 5] = 3.5 := by simp [score, Fin.sum_univ_two]; norm_num
  refine ⟨pair_simplex (by norm_num) (by norm_num) (by norm_num),
    pair_simplex (by norm_num) (by norm_num) (by norm_num), ht, hr, h1, h2, ?_⟩
  rw [ht, hr, h1, h2]; norm_num

/-- The strict margin matters: with the margin exactly `rho * range z`, allowed weights can tie. -/
theorem margin_must_be_strict :
    ∃ w0 ∈ Simplex 2, ∃ w ∈ Simplex 2, ∃ z : Fin 2 → ℝ,
      tv w w0 = 1 / 4 ∧ 1 / 4 * range z = score w0 z ∧ score w z = 0 := by
  refine ⟨![1 / 4, 3 / 4], pair_simplex (by norm_num) (by norm_num) (by norm_num),
    ![1 / 2, 1 / 2], pair_simplex (by norm_num) (by norm_num) (by norm_num), ![-1, 1], ?_, ?_, ?_⟩
  · simp only [tv, Fin.sum_univ_two, Matrix.cons_val_zero, Matrix.cons_val_one]
    rw [abs_of_pos (by norm_num), abs_of_neg (by norm_num)]; norm_num
  · rw [pair_range (by norm_num)]; simp [score, Fin.sum_univ_two]; norm_num
  · simp [score, Fin.sum_univ_two]

/-- Section 5 control: with the weights fixed, rescaling one component moves the score from `1.5` to
`6`. The certificate does not cover normalization. -/
theorem normalization_control :
    tv ![1 / 2, 1 / 2] ![1 / 2, 1 / 2] = 0 ∧
    score ![1 / 2, 1 / 2] ![1, 2] = 1.5 ∧ score ![1 / 2, 1 / 2] ![10, 2] = 6 := by
  refine ⟨by simp [tv], ?_, ?_⟩ <;> (simp [score, Fin.sum_univ_two]; norm_num)

end Viridis.DScore.WeightCharterV2
