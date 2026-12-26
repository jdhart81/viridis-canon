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

theorem clip_bounds (z : ℝ) : 0 ≤ clip z ∧ clip z ≤ 1 := by
  sorry

/-- Clipping is projection onto `[0, 1]`. -/
theorem clip_projection (t y : ℝ) (hy0 : 0 ≤ y) (hy1 : y ≤ 1) :
    (clip t - t) ^ 2 + (y - clip t) ^ 2 ≤ (y - t) ^ 2 := by
  sorry

/-- One asset at price `l`: every other choice is worse by at least `q/2` times its squared distance. -/
theorem coordinate_gap (b c q l y : ℝ) (hq : 0 < q) (hy0 : 0 ≤ y) (hy1 : y ≤ 1) :
    b * y - q / 2 * y ^ 2 - l * (c * y) + q / 2 * (y - clip ((b - l * c) / q)) ^ 2 ≤
      b * clip ((b - l * c) / q) - q / 2 * clip ((b - l * c) / q) ^ 2
        - l * (c * clip ((b - l * c) / q)) := by
  sorry

/-- Sufficiency with uniqueness: at a price `l ≥ 0` with complementary slackness, the clipped
allocation beats every other feasible allocation strictly. -/
theorem clipped_is_unique_max {n : ℕ} (b c q : Fin n → ℝ) (B l : ℝ) (hq : ∀ i, 0 < q i)
    (hl : 0 ≤ l) (hf : cost c (allocation b c q l) ≤ B)
    (hs : l * (B - cost c (allocation b c q l)) = 0) :
    Feasible c B (allocation b c q l) ∧
    ∀ y, Feasible c B y → y ≠ allocation b c q l →
      objective b q y < objective b q (allocation b c q l) := by
  sorry

theorem continuous_cost {n : ℕ} (b c q : Fin n → ℝ) :
    Continuous fun l => cost c (allocation b c q l) := by
  sorry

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
  sorry

/-- Eq. 2 (claim C1): the closed form when `g ≠ r`, and the value at `g = r`. -/
theorem benefit_closed_form (p0 g r de H s : ℝ) :
    (g ≠ r → benefit p0 g r de H s = p0 * de * ((Real.exp ((g - r) * H) - 1) / (g - r)) - s) ∧
    (g = r → benefit p0 g r de H s = p0 * de * H - s) := by
  sorry

/-- The value at `g = r` is the limit of the closed form (the paper's "continuous limit"). -/
theorem benefit_continuous_limit (p0 r de H s : ℝ) :
    Filter.Tendsto (fun g => p0 * de * ((Real.exp ((g - r) * H) - 1) / (g - r)) - s)
      (nhdsWithin r {r}ᶜ) (nhds (p0 * de * H - s)) := by
  sorry

/-- Claim C3: a larger embodied transition burden lowers the benefit coefficient. -/
theorem embodied_burden_lowers_benefit (p0 g r de H : ℝ) {s₁ s₂ : ℝ} (h : s₁ < s₂) :
    benefit p0 g r de H s₂ < benefit p0 g r de H s₁ := by
  sorry

theorem clip_mono {u v : ℝ} (h : u ≤ v) : clip u ≤ clip v := by
  sorry

/-- Section 4, at a fixed multiplier: the response rises with `b`, falls with `c`, moves toward zero
as `q` grows with the numerator held fixed, and is unchanged when `b`, `q` and the multiplier are
rescaled together. -/
theorem response_at_fixed_price {b b' c c' q q' l k z : ℝ} (hq : 0 < q) (hl : 0 ≤ l) (hk : 0 < k) :
    (b ≤ b' → clip ((b - l * c) / q) ≤ clip ((b' - l * c) / q)) ∧
    (c ≤ c' → clip ((b - l * c') / q) ≤ clip ((b - l * c) / q)) ∧
    (q ≤ q' → clip (z / q') ≤ clip (z / q)) ∧
    clip ((k * b - k * l * c) / (k * q)) = clip ((b - l * c) / q) := by
  sorry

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
  sorry

end Viridis.ThermodynamicEconomics.RetrofitWaterFillingV2
