import Mathlib

/-! # Retrofit water-filling allocation, version 2 (Run-139)

Paper: 10.5281/zenodo.22236785. Version 1 proved one-coordinate algebra and never stated the
optimisation problem. Here the paper's program is stated in full, and its solution is proved to
exist, to be unique, and to have the clipped form with the two budget regimes. The benefit integral
is evaluated from the integral itself.

The report that led to this version: @radov23-source (#155). -/

open Finset

namespace Viridis.ThermodynamicEconomics.RetrofitWaterFillingV2

/-- Eq. 1 for the paper's price path `p0 e^{g t}` and constant avoided burden `de`. -/
noncomputable def benefit (p0 g r de H s : ℝ) : ℝ :=
  (∫ t in (0 : ℝ)..H, Real.exp (-r * t) * (p0 * Real.exp (g * t)) * de) - s

/-- The objective of Eq. 3. -/
noncomputable def objective {n : ℕ} (b q x : Fin n → ℝ) : ℝ := ∑ i, (b i * x i - q i / 2 * x i ^ 2)

/-- Capital used by an allocation. -/
def cost {n : ℕ} (c x : Fin n → ℝ) : ℝ := ∑ i, c i * x i

/-- The constraints of Eq. 3: the box and the shared budget. -/
def Feasible {n : ℕ} (c : Fin n → ℝ) (B : ℝ) (x : Fin n → ℝ) : Prop :=
  cost c x ≤ B ∧ ∀ i, 0 ≤ x i ∧ x i ≤ 1

/-- `[z]` clipped to `[0, 1]`. -/
noncomputable def clip (z : ℝ) : ℝ := min 1 (max 0 z)

/-- Eq. 4: the clipped response to a shadow price `l`. -/
noncomputable def allocation {n : ℕ} (b c q : Fin n → ℝ) (l : ℝ) : Fin n → ℝ :=
  fun i => clip ((b i - l * c i) / q i)

theorem clip_bounds (z : ℝ) : 0 ≤ clip z ∧ clip z ≤ 1 :=
  ⟨le_min zero_le_one (le_max_left _ _), min_le_left _ _⟩

/-- Clipping is projection onto `[0, 1]`. -/
theorem clip_projection (t y : ℝ) (hy0 : 0 ≤ y) (hy1 : y ≤ 1) :
    (clip t - t) ^ 2 + (y - clip t) ^ 2 ≤ (y - t) ^ 2 := by
  unfold clip
  rcases le_total t 0 with h | h
  · rw [max_eq_left h, min_eq_right zero_le_one]; nlinarith
  · rw [max_eq_right h]
    rcases le_total t 1 with h' | h'
    · rw [min_eq_right h']; nlinarith
    · rw [min_eq_left h']; nlinarith

/-- One asset at price `l`: every other choice is worse by at least `q/2` times its squared distance. -/
theorem coordinate_gap (b c q l y : ℝ) (hq : 0 < q) (hy0 : 0 ≤ y) (hy1 : y ≤ 1) :
    b * y - q / 2 * y ^ 2 - l * (c * y) + q / 2 * (y - clip ((b - l * c) / q)) ^ 2 ≤
      b * clip ((b - l * c) / q) - q / 2 * clip ((b - l * c) / q) ^ 2
        - l * (c * clip ((b - l * c) / q)) := by
  set t := (b - l * c) / q with ht
  have hb : b - l * c = q * t := by rw [ht]; field_simp
  have key : ∀ z : ℝ, b * z - q / 2 * z ^ 2 - l * (c * z) = q / 2 * t ^ 2 - q / 2 * (z - t) ^ 2 := by
    intro z
    have : b * z - q / 2 * z ^ 2 - l * (c * z) = (b - l * c) * z - q / 2 * z ^ 2 := by ring
    rw [this, hb]; ring
  rw [key, key]
  nlinarith [clip_projection t y hy0 hy1]

/-- Sufficiency with uniqueness: at a price `l ≥ 0` with complementary slackness, the clipped
allocation beats every other feasible allocation strictly. -/
theorem clipped_is_unique_max {n : ℕ} (b c q : Fin n → ℝ) (B l : ℝ) (hq : ∀ i, 0 < q i)
    (hl : 0 ≤ l) (hf : cost c (allocation b c q l) ≤ B)
    (hs : l * (B - cost c (allocation b c q l)) = 0) :
    Feasible c B (allocation b c q l) ∧
    ∀ y, Feasible c B y → y ≠ allocation b c q l →
      objective b q y < objective b q (allocation b c q l) := by
  refine ⟨⟨hf, fun i => clip_bounds _⟩, fun y hy hne => ?_⟩
  have h : ∑ i, (b i * y i - q i / 2 * y i ^ 2 - l * (c i * y i)
        + q i / 2 * (y i - allocation b c q l i) ^ 2) ≤
      ∑ i, (b i * allocation b c q l i - q i / 2 * allocation b c q l i ^ 2
        - l * (c i * allocation b c q l i)) :=
    Finset.sum_le_sum fun i _ => coordinate_gap _ _ _ _ _ (hq i) (hy.2 i).1 (hy.2 i).2
  have hpos : 0 < ∑ i, q i / 2 * (y i - allocation b c q l i) ^ 2 := by
    obtain ⟨i, hi⟩ := Function.ne_iff.mp hne
    refine Finset.sum_pos' (fun j _ => by have := hq j; positivity) ⟨i, Finset.mem_univ i, ?_⟩
    have h1 := hq i
    have h2 : y i - allocation b c q l i ≠ 0 := sub_ne_zero.mpr hi
    positivity
  rw [Finset.sum_add_distrib, Finset.sum_sub_distrib, ← Finset.mul_sum,
    Finset.sum_sub_distrib (s := univ)
      (f := fun i => b i * allocation b c q l i - q i / 2 * allocation b c q l i ^ 2),
    ← Finset.mul_sum] at h
  have := mul_le_mul_of_nonneg_left hy.1 hl
  unfold objective
  unfold cost at *
  nlinarith

theorem continuous_cost {n : ℕ} (b c q : Fin n → ℝ) :
    Continuous fun l => cost c (allocation b c q l) := by
  unfold cost allocation clip
  fun_prop

/-- The allocation result (claim C2). The program has exactly one maximiser. It is the clipped
allocation at some `l ≥ 0`; if the unpriced allocation is affordable then `l = 0`; otherwise `l > 0`
and the budget is spent exactly. -/
theorem allocation_result {n : ℕ} (b c q : Fin n → ℝ) (B : ℝ) (hq : ∀ i, 0 < q i)
    (hc : ∀ i, 0 < c i) (hB : 0 ≤ B) :
    ∃ l, 0 ≤ l ∧ Feasible c B (allocation b c q l) ∧
      (∀ y, Feasible c B y → y ≠ allocation b c q l →
        objective b q y < objective b q (allocation b c q l)) ∧
      (cost c (allocation b c q 0) ≤ B → l = 0) ∧
      (B < cost c (allocation b c q 0) → 0 < l ∧ cost c (allocation b c q l) = B) := by
  by_cases h0 : cost c (allocation b c q 0) ≤ B
  · obtain ⟨h1, h2⟩ := clipped_is_unique_max b c q B 0 hq le_rfl h0 (by ring)
    exact ⟨0, le_rfl, h1, h2, fun _ => rfl, fun h => absurd h0 (not_le.mpr h)⟩
  · push_neg at h0
    set L := ∑ i, |b i| / c i with hL
    have hL0 : 0 ≤ L := Finset.sum_nonneg fun i _ => div_nonneg (abs_nonneg _) (hc i).le
    have hzero : cost c (allocation b c q L) = 0 := by
      refine Finset.sum_eq_zero fun i _ => ?_
      have h1 : |b i| / c i ≤ L :=
        Finset.single_le_sum (f := fun j => |b j| / c j)
          (fun j _ => div_nonneg (abs_nonneg _) (hc j).le) (Finset.mem_univ i)
      have h2 : b i - L * c i ≤ 0 := by
        have := (div_le_iff₀ (hc i)).mp h1
        linarith [le_abs_self (b i)]
      have h3 : (b i - L * c i) / q i ≤ 0 := div_nonpos_of_nonpos_of_nonneg h2 (hq i).le
      simp [allocation, clip, max_eq_left h3]
    obtain ⟨l, hl, hle⟩ := intermediate_value_Icc' hL0 (continuous_cost b c q).continuousOn
      (show B ∈ Set.Icc (cost c (allocation b c q L)) (cost c (allocation b c q 0)) from
        ⟨by rw [hzero]; exact hB, h0.le⟩)
    have hle' : cost c (allocation b c q l) = B := hle
    obtain ⟨h1, h2⟩ := clipped_is_unique_max b c q B l hq hl.1 hle'.le (by rw [hle']; ring)
    refine ⟨l, hl.1, h1, h2, fun h => absurd h (not_le.mpr h0), fun _ => ⟨?_, hle'⟩⟩
    refine lt_of_le_of_ne hl.1 fun h => ?_
    rw [← h] at hle'
    exact absurd hle' h0.ne'

/-- Eq. 2 (claim C1): the closed form when `g ≠ r`, and the value at `g = r`. -/
theorem benefit_closed_form (p0 g r de H s : ℝ) :
    (g ≠ r → benefit p0 g r de H s = p0 * de * ((Real.exp ((g - r) * H) - 1) / (g - r)) - s) ∧
    (g = r → benefit p0 g r de H s = p0 * de * H - s) := by
  have e : ∀ t : ℝ, Real.exp (-r * t) * (p0 * Real.exp (g * t)) * de
      = p0 * de * Real.exp ((g - r) * t) := by
    intro t
    have : Real.exp ((g - r) * t) = Real.exp (-r * t) * Real.exp (g * t) := by
      rw [← Real.exp_add]; congr 1; ring
    rw [this]; ring
  unfold benefit
  simp only [e, intervalIntegral.integral_const_mul]
  constructor
  · intro h
    have h' : g - r ≠ 0 := sub_ne_zero.mpr h
    rw [intervalIntegral.integral_comp_mul_left (fun x => Real.exp x) h', integral_exp]
    simp only [mul_zero, Real.exp_zero, smul_eq_mul]
    ring
  · rintro rfl
    simp

/-- The value at `g = r` is the limit of the closed form (the paper's "continuous limit"). -/
theorem benefit_continuous_limit (p0 r de H s : ℝ) :
    Filter.Tendsto (fun g => p0 * de * ((Real.exp ((g - r) * H) - 1) / (g - r)) - s)
      (nhdsWithin r {r}ᶜ) (nhds (p0 * de * H - s)) := by
  have h : HasDerivAt (fun g : ℝ => Real.exp ((g - r) * H)) H r := by
    have := (((hasDerivAt_id r).sub_const r).mul_const H).exp
    simpa using this
  have h2 := h.tendsto_slope
  have h3 : (fun g => p0 * de * ((Real.exp ((g - r) * H) - 1) / (g - r)) - s)
      = fun g => p0 * de * slope (fun g : ℝ => Real.exp ((g - r) * H)) r g - s := by
    ext g; simp [slope_def_field]
  rw [h3]
  exact (h2.const_mul _).sub_const _

/-- Claim C3: a larger embodied transition burden lowers the benefit coefficient. -/
theorem embodied_burden_lowers_benefit (p0 g r de H : ℝ) {s₁ s₂ : ℝ} (h : s₁ < s₂) :
    benefit p0 g r de H s₂ < benefit p0 g r de H s₁ := by
  unfold benefit; linarith

theorem clip_mono {u v : ℝ} (h : u ≤ v) : clip u ≤ clip v :=
  min_le_min le_rfl (max_le_max le_rfl h)

/-- Section 4, at a fixed multiplier: the response rises with `b`, falls with `c`, moves toward zero
as `q` grows with the numerator held fixed, and is unchanged when `b`, `q` and the multiplier are
rescaled together. -/
theorem response_at_fixed_price {b b' c c' q q' l k z : ℝ} (hq : 0 < q) (hl : 0 ≤ l) (hk : 0 < k) :
    (b ≤ b' → clip ((b - l * c) / q) ≤ clip ((b' - l * c) / q)) ∧
    (c ≤ c' → clip ((b - l * c') / q) ≤ clip ((b - l * c) / q)) ∧
    (q ≤ q' → clip (z / q') ≤ clip (z / q)) ∧
    clip ((k * b - k * l * c) / (k * q)) = clip ((b - l * c) / q) := by
  refine ⟨fun h => clip_mono ?_, fun h => clip_mono ?_, fun h => ?_, ?_⟩
  · gcongr
  · gcongr
  · rcases le_total 0 z with hz | hz
    · exact clip_mono (div_le_div_of_nonneg_left hz hq h)
    · have h1 : z / q' ≤ 0 := div_nonpos_of_nonpos_of_nonneg hz (hq.le.trans h)
      have h2 : clip (z / q') = 0 := by unfold clip; rw [max_eq_left h1]; norm_num
      rw [h2]; exact (clip_bounds _).1
  · rw [mul_assoc, ← mul_sub, mul_div_mul_left _ _ hk.ne']

/-- Claim C4: two assets with `b = 2`, `c = 1`, `q = 2` and budget `1`. The unpriced allocation is
unaffordable, and at price `1` both assets get exactly `1/2`, the budget is spent, and no other
feasible allocation does as well. -/
theorem two_asset_witness :
    let b : Fin 2 → ℝ := fun _ => 2
    let c : Fin 2 → ℝ := fun _ => 1
    let q : Fin 2 → ℝ := fun _ => 2
    (1 : ℝ) < cost c (allocation b c q 0) ∧ allocation b c q 1 = (fun _ => 1 / 2) ∧
    cost c (allocation b c q 1) = 1 ∧
    ∀ y, Feasible c 1 y → y ≠ allocation b c q 1 →
      objective b q y < objective b q (allocation b c q 1) := by
  intro b c q
  have h1 : allocation b c q 1 = fun _ => 1 / 2 := by
    ext i; simp only [allocation, clip, b, c, q]; norm_num
  have h0 : allocation b c q 0 = fun _ => 1 := by
    ext i; simp only [allocation, clip, b, c, q]; norm_num
  have hc : cost c (allocation b c q 1) = 1 := by rw [h1]; simp [cost, c]
  refine ⟨by rw [h0]; simp [cost, c], h1, hc, ?_⟩
  exact (clipped_is_unique_max b c q 1 1 (fun _ => by norm_num [q]) zero_le_one hc.le
    (by rw [hc]; ring)).2

end Viridis.ThermodynamicEconomics.RetrofitWaterFillingV2
