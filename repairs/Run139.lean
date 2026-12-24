import certificates.«Run-139».VERIFICATION_CANDIDATE

/-! Repair for outside report #155 (radov23-source) on Run-139. The certified lemmas never stated
the optimisation problem. Here the clipped allocation is proved optimal for the budgeted program,
and a nonnegative multiplier is shown to exist. -/

namespace Viridis.ThermodynamicEconomics.RetrofitWaterFilling.Repair
open Finset

noncomputable def objective {n : ℕ} (b q x : Fin n → ℝ) : ℝ := ∑ i, (b i * x i - q i / 2 * x i ^ 2)
def cost {n : ℕ} (c x : Fin n → ℝ) : ℝ := ∑ i, c i * x i
def Feasible {n : ℕ} (c : Fin n → ℝ) (B : ℝ) (x : Fin n → ℝ) : Prop :=
  (∀ i, 0 ≤ x i ∧ x i ≤ 1) ∧ cost c x ≤ B
noncomputable def clipped {n : ℕ} (b c q : Fin n → ℝ) (l : ℝ) : Fin n → ℝ :=
  fun i => clippedAllocation (b i) (c i) (q i) l

/-- One asset: the clipped point maximises the priced quadratic over `[0, 1]`. -/
theorem coordinate_optimal (b c q l y : ℝ) (hq : 0 < q) (hy0 : 0 ≤ y) (hy1 : y ≤ 1) :
    b * y - q / 2 * y ^ 2 - l * (c * y) ≤
      b * clippedAllocation b c q l - q / 2 * clippedAllocation b c q l ^ 2
        - l * (c * clippedAllocation b c q l) := by
  set t := (b - l * c) / q with ht
  have hb : b - l * c = q * t := by rw [ht]; field_simp
  have key : ∀ z : ℝ, b * z - q / 2 * z ^ 2 - l * (c * z) = q / 2 * t ^ 2 - q / 2 * (z - t) ^ 2 := by
    intro z
    have : b * z - q / 2 * z ^ 2 - l * (c * z) = (b - l * c) * z - q / 2 * z ^ 2 := by ring
    rw [this, hb]; ring
  rw [key, key]
  have hx : clippedAllocation b c q l = min 1 (max 0 t) := rfl
  rw [hx]
  have : (min 1 (max 0 t) - t) ^ 2 ≤ (y - t) ^ 2 := by
    rcases le_total t 0 with h | h
    · rw [max_eq_left h, min_eq_right zero_le_one]; nlinarith
    · rw [max_eq_right h]
      rcases le_total t 1 with h' | h'
      · rw [min_eq_right h']; nlinarith [sq_nonneg (y - t)]
      · rw [min_eq_left h']; nlinarith
  nlinarith

/-- C2, sufficiency: a nonnegative multiplier with complementary slackness makes the clipped
allocation a global maximiser of the box-and-budget program. -/
theorem clipped_is_global_max {n : ℕ} (b c q : Fin n → ℝ) (B l : ℝ) (hq : ∀ i, 0 < q i)
    (hl : 0 ≤ l) (hf : cost c (clipped b c q l) ≤ B)
    (hs : l * (B - cost c (clipped b c q l)) = 0) :
    Feasible c B (clipped b c q l) ∧
    ∀ y, Feasible c B y → objective b q y ≤ objective b q (clipped b c q l) := by
  refine ⟨⟨fun i => ⟨clippedAllocation_nonnegative _ _ _ _, clippedAllocation_le_one _ _ _ _⟩, hf⟩, ?_⟩
  intro y hy
  have h : ∑ i, (b i * y i - q i / 2 * y i ^ 2 - l * (c i * y i)) ≤
      ∑ i, (b i * clipped b c q l i - q i / 2 * clipped b c q l i ^ 2
        - l * (c i * clipped b c q l i)) :=
    Finset.sum_le_sum fun i _ => coordinate_optimal _ _ _ _ _ (hq i) (hy.1 i).1 (hy.1 i).2
  rw [Finset.sum_sub_distrib, ← Finset.mul_sum, Finset.sum_sub_distrib (s := univ)
    (f := fun i => b i * clipped b c q l i - q i / 2 * clipped b c q l i ^ 2), ← Finset.mul_sum] at h
  have hy2 : cost c y ≤ B := hy.2
  have := mul_le_mul_of_nonneg_left hy2 hl
  unfold objective
  unfold cost at *
  nlinarith

theorem continuous_cost {n : ℕ} (b c q : Fin n → ℝ) :
    Continuous fun l => cost c (clipped b c q l) := by
  unfold cost clipped clippedAllocation
  fun_prop

/-- C2, existence: with positive costs and curvature and `B ≥ 0`, some multiplier `l ≥ 0` gives a
clipped allocation that solves the program. -/
theorem box_budget_solution_exists {n : ℕ} (b c q : Fin n → ℝ) (B : ℝ) (hq : ∀ i, 0 < q i)
    (hc : ∀ i, 0 < c i) (hB : 0 ≤ B) :
    ∃ l, 0 ≤ l ∧ Feasible c B (clipped b c q l) ∧
      ∀ y, Feasible c B y → objective b q y ≤ objective b q (clipped b c q l) := by
  by_cases h0 : cost c (clipped b c q 0) ≤ B
  · exact ⟨0, le_rfl, clipped_is_global_max b c q B 0 hq le_rfl h0 (by ring)⟩
  · push_neg at h0
    set L := ∑ i, |b i| / c i with hL
    have hL0 : 0 ≤ L := Finset.sum_nonneg fun i _ => div_nonneg (abs_nonneg _) (hc i).le
    have hzero : cost c (clipped b c q L) = 0 := by
      refine Finset.sum_eq_zero fun i _ => ?_
      have h1 : |b i| / c i ≤ L :=
        Finset.single_le_sum (f := fun j => |b j| / c j)
          (fun j _ => div_nonneg (abs_nonneg _) (hc j).le) (Finset.mem_univ i)
      have h2 : b i - L * c i ≤ 0 := by
        have := (div_le_iff₀ (hc i)).mp h1
        linarith [le_abs_self (b i)]
      have h3 : (b i - L * c i) / q i ≤ 0 := div_nonpos_of_nonpos_of_nonneg h2 (hq i).le
      simp [clipped, clippedAllocation, max_eq_left h3]
    obtain ⟨l, hl, hle⟩ := intermediate_value_Icc' hL0 (continuous_cost b c q).continuousOn
      (show B ∈ Set.Icc (cost c (clipped b c q L)) (cost c (clipped b c q 0)) from
        ⟨by rw [hzero]; exact hB, h0.le⟩)
    have hle' : cost c (clipped b c q l) = B := hle
    exact ⟨l, hl.1, clipped_is_global_max b c q B l hq hl.1 hle'.le (by rw [hle']; ring)⟩

end Viridis.ThermodynamicEconomics.RetrofitWaterFilling.Repair
