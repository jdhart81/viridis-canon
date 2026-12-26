import Mathlib

/-! # Zeno alignment budget, version 2 (Run-122)

Paper: 10.5281/zenodo.25629634 (version 0.1.1, which adds the condition `Θ > 0` to Proposition 3).
The first part is version 1's development, unchanged apart from its namespace. The last part adds
what version 1 left out: the asymptotic for the optimizer itself, the integer optimum for the success
probability, monotone ideal success, why `Θ > 0` is needed, and the noise control.

Reports that led to this version: @ub3dqy (#145), @tylerratley88-dev (#169), @fit11-agent (#171). -/

namespace Viridis.Run122V2
open Real Set Finset
def admissibleIncrement : Set ℝ := Set.Ico 0 (π / 2)
noncomputable def geodesicState (θ : ℝ) : ℝ × ℝ := (Real.cos θ, Real.sin θ)
noncomputable def overlap (u v : ℝ × ℝ) : ℝ := u.1 * v.1 + u.2 * v.2
lemma geodesicState_normalized (θ : ℝ) : overlap (geodesicState θ) (geodesicState θ) = 1 := by
  have h := Real.sin_sq_add_cos_sq θ
  simp only [overlap, geodesicState]
  nlinarith [h]
lemma born_overlap_sq (a b : ℝ) :
    overlap (geodesicState a) (geodesicState b) ^ 2 = Real.cos (b - a) ^ 2 := by
  rw [Real.cos_sub]
  simp only [overlap, geodesicState]
  ring
noncomputable def idealSuccess {N : ℕ} (δ : Fin N → ℝ) : ℝ :=
  ∏ i, Real.cos (δ i) ^ 2
theorem idealSuccess_eq_prod_born {N : ℕ} (θ : Fin (N + 1) → ℝ) :
    ∏ i : Fin N, overlap (geodesicState (θ i.castSucc)) (geodesicState (θ i.succ)) ^ 2
      = idealSuccess (fun i : Fin N => θ i.succ - θ i.castSucc) := by
  sorry

noncomputable def uniformSchedule (N : ℕ) (Θ : ℝ) : Fin N → ℝ := fun _ => Θ / N
noncomputable def noisySuccess (q Θ : ℝ) (N : ℕ) : ℝ :=
  q ^ N * Real.cos (Θ / N) ^ (2 * N)
noncomputable def noisyLogObjective (q Θ : ℝ) (n : ℝ) : ℝ :=
  n * Real.log q + 2 * n * Real.log (Real.cos (Θ / n))
noncomputable def noisyLogDeriv (q Θ : ℝ) (n : ℝ) : ℝ :=
  Real.log q + 2 * (Real.log (Real.cos (Θ / n)) + (Θ / n) * Real.tan (Θ / n))
def zenoFirstOrderCondition (Θ q n : ℝ) : Prop := noisyLogDeriv q Θ n = 0
def admissibleCount (Θ : ℝ) : Set ℝ := Set.Ioi (2 * Θ / π)
noncomputable def logCosPlusHalfSq (x : ℝ) : ℝ := Real.log (Real.cos x) + x ^ 2 / 2
noncomputable def zenoAngularGain (x : ℝ) : ℝ :=
  2 * (Real.log (Real.cos x) + x * Real.tan x)
lemma noisyLogDeriv_eq (q Θ n : ℝ) :
    noisyLogDeriv q Θ n = Real.log q + zenoAngularGain (Θ / n) := by
  simp [noisyLogDeriv, zenoAngularGain]
end Viridis.Run122V2
namespace Viridis.Run122V2
open Real Set Finset
theorem concaveOn_logCosPlusHalfSq :
    ConcaveOn ℝ (Set.Ioo (-(π / 2)) (π / 2)) logCosPlusHalfSq := by
  sorry

lemma incr_mem_Ioo {x : ℝ} (hx : x ∈ admissibleIncrement) :
    x ∈ Set.Ioo (-(π / 2)) (π / 2) :=
  ⟨lt_of_lt_of_le (by linarith [Real.pi_pos]) hx.1, hx.2⟩
lemma cos_pos_of_admissible {x : ℝ} (hx : x ∈ admissibleIncrement) : 0 < Real.cos x :=
  Real.cos_pos_of_mem_Ioo (incr_mem_Ioo hx)
theorem mean_increment_mem_Ioo {N : ℕ} (hN : 0 < N) (δ : Fin N → ℝ)
    (hδ : ∀ i, δ i ∈ Set.Ioo (-(π / 2)) (π / 2)) :
    (∑ i, δ i) / N ∈ Set.Ioo (-(π / 2)) (π / 2) := by
  sorry

lemma idealSuccess_pos {N : ℕ} (δ : Fin N → ℝ) (hδ : ∀ i, 0 < Real.cos (δ i)) :
    0 < idealSuccess δ :=
  Finset.prod_pos fun i _ => pow_pos (hδ i) 2
lemma log_idealSuccess {N : ℕ} (δ : Fin N → ℝ) (hδ : ∀ i, 0 < Real.cos (δ i)) :
    Real.log (idealSuccess δ) = 2 * ∑ i, Real.log (Real.cos (δ i)) := by
  rw [idealSuccess, Real.log_prod fun i _ => (pow_pos (hδ i) 2).ne']
  rw [Finset.mul_sum]
  refine Finset.sum_congr rfl fun i _ => ?_
  rw [Real.log_pow]
  push_cast
  ring
lemma log_idealSuccess_uniform {N : ℕ} (Θ : ℝ)
    (hΘ : 0 < Real.cos (Θ / N)) :
    Real.log (idealSuccess (uniformSchedule N Θ)) = 2 * N * Real.log (Real.cos (Θ / N)) := by
  rw [show (uniformSchedule N Θ) = (fun _ : Fin N => Θ / N) from rfl,
    log_idealSuccess _ (fun _ => hΘ)]
  simp [Finset.sum_const, Finset.card_univ]
  ring
theorem sum_log_cos_add_variance_le {N : ℕ} (hN : 0 < N) (δ : Fin N → ℝ)
    (hδ : ∀ i, δ i ∈ Set.Ioo (-(π / 2)) (π / 2)) (Θ : ℝ) (hsum : ∑ i, δ i = Θ) :
    ∑ i, Real.log (Real.cos (δ i)) + (1 / 2) * ∑ i, (δ i - Θ / N) ^ 2
      ≤ N * Real.log (Real.cos (Θ / N)) := by
  sorry

theorem zeno_schedule_log_gap_ge_variance {N : ℕ} (hN : 0 < N) (Θ : ℝ) (δ : Fin N → ℝ)
    (hδ : ∀ i, δ i ∈ admissibleIncrement) (hsum : ∑ i, δ i = Θ) :
    ∑ i, (δ i - Θ / N) ^ 2
      ≤ Real.log (idealSuccess (uniformSchedule N Θ) / idealSuccess δ) := by
  sorry

theorem uniform_zeno_schedule_maximizes_success {N : ℕ} (hN : 0 < N) (Θ : ℝ) (δ : Fin N → ℝ)
    (hδ : ∀ i, δ i ∈ admissibleIncrement) (hsum : ∑ i, δ i = Θ) :
    idealSuccess δ ≤ idealSuccess (uniformSchedule N Θ) ∧
      (idealSuccess δ = idealSuccess (uniformSchedule N Θ) → ∀ i, δ i = Θ / N) := by
  sorry

end Viridis.Run122V2
namespace Viridis.Run122V2
open Real Set Filter Topology
lemma pos_of_admissibleCount {Θ n : ℝ} (hΘ : 0 < Θ) (hn : n ∈ admissibleCount Θ) : 0 < n :=
  lt_of_le_of_lt (by positivity) hn
lemma angle_lt_pi_div_two {Θ n : ℝ} (hΘ : 0 < Θ) (hn : n ∈ admissibleCount Θ) :
    Θ / n < π / 2 := by
  have hpi := Real.pi_pos
  have hn0 : 0 < n := pos_of_admissibleCount hΘ hn
  have hn' : 2 * Θ / π < n := hn
  rw [div_lt_iff₀ hn0]
  rw [div_lt_iff₀ hpi] at hn'
  nlinarith
lemma angle_pos {Θ n : ℝ} (hΘ : 0 < Θ) (hn : n ∈ admissibleCount Θ) : 0 < Θ / n :=
  div_pos hΘ (pos_of_admissibleCount hΘ hn)
lemma cos_angle_pos {Θ n : ℝ} (hΘ : 0 < Θ) (hn : n ∈ admissibleCount Θ) :
    0 < Real.cos (Θ / n) :=
  Real.cos_pos_of_mem_Ioo ⟨by linarith [angle_pos hΘ hn, Real.pi_pos], angle_lt_pi_div_two hΘ hn⟩
lemma isOpen_admissibleCount (Θ : ℝ) : IsOpen (admissibleCount Θ) := isOpen_Ioi
lemma convex_admissibleCount (Θ : ℝ) : Convex ℝ (admissibleCount Θ) := convex_Ioi _
lemma interior_admissibleCount (Θ : ℝ) : interior (admissibleCount Θ) = admissibleCount Θ :=
  (isOpen_admissibleCount Θ).interior_eq
lemma hasDerivAt_div_self {Θ n : ℝ} (hn0 : 0 < n) :
    HasDerivAt (fun m : ℝ => Θ / m) (-(Θ / n ^ 2)) n := by
  have h2 := (hasDerivAt_const n Θ).div (hasDerivAt_id n) hn0.ne'
  convert h2 using 1
  simp
  field_simp
theorem hasDerivAt_noisyLogObjective {q Θ n : ℝ} (hΘ : 0 < Θ) (hn : n ∈ admissibleCount Θ) :
    HasDerivAt (noisyLogObjective q Θ) (noisyLogDeriv q Θ n) n := by
  sorry

theorem hasDerivAt_noisyLogDeriv {q Θ n : ℝ} (hΘ : 0 < Θ) (hn : n ∈ admissibleCount Θ) :
    HasDerivAt (noisyLogDeriv q Θ)
      (-2 * (Θ / n) ^ 2 / (Real.cos (Θ / n) ^ 2 * n)) n := by
  sorry

lemma noisyLogDeriv2_neg {Θ n : ℝ} (hΘ : 0 < Θ) (hn : n ∈ admissibleCount Θ) :
    -2 * (Θ / n) ^ 2 / (Real.cos (Θ / n) ^ 2 * n) < 0 := by
  have hn0 : 0 < n := pos_of_admissibleCount hΘ hn
  have hcos : 0 < Real.cos (Θ / n) := cos_angle_pos hΘ hn
  have hx : 0 < Θ / n := angle_pos hΘ hn
  have : 0 < 2 * (Θ / n) ^ 2 / (Real.cos (Θ / n) ^ 2 * n) := by positivity
  linarith [this, show -2 * (Θ / n) ^ 2 / (Real.cos (Θ / n) ^ 2 * n)
      = -(2 * (Θ / n) ^ 2 / (Real.cos (Θ / n) ^ 2 * n)) by ring]
lemma continuousOn_noisyLogDeriv {q Θ : ℝ} (hΘ : 0 < Θ) :
    ContinuousOn (noisyLogDeriv q Θ) (admissibleCount Θ) := fun _ hn =>
  ((hasDerivAt_noisyLogDeriv (q := q) hΘ hn).continuousAt).continuousWithinAt
lemma continuousOn_noisyLogObjective {q Θ : ℝ} (hΘ : 0 < Θ) :
    ContinuousOn (noisyLogObjective q Θ) (admissibleCount Θ) := fun _ hn =>
  ((hasDerivAt_noisyLogObjective (q := q) hΘ hn).continuousAt).continuousWithinAt
lemma deriv_noisyLogObjective_eq {q Θ n : ℝ} (hΘ : 0 < Θ) (hn : n ∈ admissibleCount Θ) :
    deriv (noisyLogObjective q Θ) n = noisyLogDeriv q Θ n :=
  (hasDerivAt_noisyLogObjective hΘ hn).deriv
theorem strictAntiOn_noisyLogDeriv {q Θ : ℝ} (hΘ : 0 < Θ) :
    StrictAntiOn (noisyLogDeriv q Θ) (admissibleCount Θ) := by
  sorry

theorem noisy_zeno_log_objective_strictConcave {q Θ : ℝ} (hq0 : 0 < q) (hq1 : q < 1)
    (hΘ : 0 < Θ) :
    StrictConcaveOn ℝ (admissibleCount Θ) (noisyLogObjective q Θ) := by
  sorry

lemma one_mem_admissibleCount {Θ : ℝ} (hΘ : Θ < π / 2) :
    (1 : ℝ) ∈ admissibleCount Θ := by
  have hpi := Real.pi_pos
  show 2 * Θ / π < 1
  rw [div_lt_one hpi]
  linarith
lemma Ici_one_subset {Θ : ℝ} (hΘ : Θ < π / 2) :
    Set.Ici (1 : ℝ) ⊆ admissibleCount Θ := by
  intro n hn
  have h1 : 2 * Θ / π < 1 := one_mem_admissibleCount hΘ
  exact lt_of_lt_of_le h1 hn
@[simp] lemma zenoAngularGain_zero : zenoAngularGain 0 = 0 := by simp [zenoAngularGain]
lemma continuousAt_zenoAngularGain_zero : ContinuousAt zenoAngularGain 0 := by
  unfold zenoAngularGain
  have h1 : ContinuousAt (fun x : ℝ => Real.log (Real.cos x)) 0 :=
    (Real.continuousAt_log (by simp)).comp Real.continuous_cos.continuousAt
  have h2 : ContinuousAt (fun x : ℝ => x * Real.tan x) 0 :=
    continuousAt_id.mul (Real.continuousAt_tan.mpr (by simp))
  exact continuousAt_const.mul (h1.add h2)
lemma tendsto_zenoAngularGain_atTop (Θ : ℝ) :
    Tendsto (fun n : ℝ => zenoAngularGain (Θ / n)) atTop (𝓝 0) := by
  have h0 : Tendsto (fun n : ℝ => Θ / n) atTop (𝓝 0) :=
    Filter.Tendsto.div_atTop tendsto_const_nhds tendsto_id
  have h := continuousAt_zenoAngularGain_zero.tendsto.comp h0
  rw [zenoAngularGain_zero] at h
  exact h
theorem noisy_zeno_boundary_or_unique_interior_optimizer {q Θ : ℝ} (hq0 : 0 < q) (hq1 : q < 1)
    (hΘ0 : 0 < Θ) (hΘ : Θ < π / 2) :
    (noisyLogDeriv q Θ 1 ≤ 0 ∧ IsMaxOn (noisyLogObjective q Θ) (Set.Ici 1) 1) ∨
      (0 < noisyLogDeriv q Θ 1 ∧ ∃ nstar : ℝ, 1 < nstar ∧ nstar ∈ admissibleCount Θ ∧
        zenoFirstOrderCondition Θ q nstar ∧
        (∀ m ∈ admissibleCount Θ, zenoFirstOrderCondition Θ q m → m = nstar) ∧
        IsMaxOn (noisyLogObjective q Θ) (Set.Ici 1) nstar) := by
  sorry

theorem exists_optimal_count {q Θ : ℝ} (hq0 : 0 < q) (hq1 : q < 1)
    (hΘ0 : 0 < Θ) (hΘ : Θ < π / 2) :
    ∃ nstar : ℝ, 1 ≤ nstar ∧ IsMaxOn (noisyLogObjective q Θ) (Set.Ici 1) nstar := by
  sorry

lemma concaveOn_le_of_left {s : Set ℝ} {f : ℝ → ℝ} (hf : ConcaveOn ℝ s f)
    {c a b : ℝ} (hmax : IsMaxOn f s c) (ha : a ∈ s) (hc : c ∈ s)
    (hab : a ≤ b) (hbc : b ≤ c) : f a ≤ f b := by
  rcases eq_or_lt_of_le (hab.trans hbc) with h | h
  · have hba : b = a := le_antisymm (h ▸ hbc) hab
    rw [hba]
  · have hca : 0 < c - a := by linarith
    set t : ℝ := (c - b) / (c - a) with ht
    set u : ℝ := (b - a) / (c - a) with hu
    have ht0 : 0 ≤ t := div_nonneg (by linarith) hca.le
    have hu0 : 0 ≤ u := div_nonneg (by linarith) hca.le
    have htu : t + u = 1 := by rw [ht, hu]; field_simp; ring
    have hcomb : t • a + u • c = b := by
      simp only [ht, hu, smul_eq_mul]; field_simp; ring
    have h1 := hf.2 ha hc ht0 hu0 htu
    rw [hcomb] at h1
    have h2 : f a ≤ f c := hmax ha
    simp only [smul_eq_mul] at h1
    have e : f a = t * f a + u * f a := by rw [← add_mul, htu, one_mul]
    have hmul : u * f a ≤ u * f c := mul_le_mul_of_nonneg_left h2 hu0
    linarith
lemma concaveOn_le_of_right {s : Set ℝ} {f : ℝ → ℝ} (hf : ConcaveOn ℝ s f)
    {c a b : ℝ} (hmax : IsMaxOn f s c) (ha : a ∈ s) (hc : c ∈ s)
    (hcb : c ≤ b) (hba : b ≤ a) : f a ≤ f b := by
  rcases eq_or_lt_of_le (hcb.trans hba) with h | h
  · have hba' : b = a := le_antisymm hba (h ▸ hcb)
    rw [hba']
  · have hac : 0 < a - c := by linarith
    set t : ℝ := (b - c) / (a - c) with ht
    set u : ℝ := (a - b) / (a - c) with hu
    have ht0 : 0 ≤ t := div_nonneg (by linarith) hac.le
    have hu0 : 0 ≤ u := div_nonneg (by linarith) hac.le
    have htu : t + u = 1 := by rw [ht, hu]; field_simp; ring
    have hcomb : t • a + u • c = b := by
      simp only [ht, hu, smul_eq_mul]; field_simp; ring
    have h1 := hf.2 ha hc ht0 hu0 htu
    rw [hcomb] at h1
    have h2 : f a ≤ f c := hmax ha
    simp only [smul_eq_mul] at h1
    have e : f a = t * f a + u * f a := by rw [← add_mul, htu, one_mul]
    have hmul : u * f a ≤ u * f c := mul_le_mul_of_nonneg_left h2 hu0
    linarith
theorem noisy_zeno_integer_optimum_floor_or_ceil {q Θ : ℝ} (hq0 : 0 < q) (hq1 : q < 1)
    (hΘ0 : 0 < Θ) (hΘ : Θ < π / 2) {nstar : ℝ} (h1 : 1 ≤ nstar)
    (hmax : IsMaxOn (noisyLogObjective q Θ) (Set.Ici 1) nstar) {N : ℕ} (hN : 1 ≤ N) :
    noisyLogObjective q Θ N ≤
      max (noisyLogObjective q Θ ⌊nstar⌋₊) (noisyLogObjective q Θ ⌈nstar⌉₊) := by
  sorry

end Viridis.Run122V2
namespace Viridis.Run122V2
open Real Set Filter Topology
theorem hasDerivAt_zenoAngularGain {x : ℝ} (hx : x ∈ Set.Ioo (-(π / 2)) (π / 2)) :
    HasDerivAt zenoAngularGain (2 * x / Real.cos x ^ 2) x := by
  sorry

theorem zenoAngularGain_ge_sq {x : ℝ} (hx : x ∈ Set.Ico 0 (π / 2)) :
    x ^ 2 ≤ zenoAngularGain x := by
  sorry

theorem tendsto_zenoAngularGain_div_sq :
    Tendsto (fun x : ℝ => zenoAngularGain x / x ^ 2) (𝓝[>] 0) (𝓝 1) := by
  sorry

theorem noisy_zeno_high_quality_asymptotic {Θ : ℝ} (hΘ : 0 < Θ)
    (q n : ℕ → ℝ) (hq : ∀ k, q k ∈ Set.Ioo (0 : ℝ) 1)
    (hqlim : Tendsto q atTop (𝓝 1))
    (hn : ∀ k, n k ∈ admissibleCount Θ)
    (hfoc : ∀ k, zenoFirstOrderCondition Θ (q k) (n k)) :
    Tendsto (fun k => n k * Real.sqrt (-Real.log (q k)) / Θ) atTop (𝓝 1) := by
  sorry

end Viridis.Run122V2
namespace Viridis.Run122V2
open Real Set Finset Filter Topology
lemma idealSuccess_uniform_eq (N : ℕ) (Θ : ℝ) :
    idealSuccess (uniformSchedule N Θ) = (Real.cos (Θ / N) ^ 2) ^ N := by
  simp [idealSuccess, uniformSchedule]
theorem ideal_zeno_uniform_success_tendsto_one (Θ : ℝ) :
    Tendsto (fun N : ℕ => idealSuccess (uniformSchedule N Θ)) atTop (nhds 1) := by
  sorry

end Viridis.Run122V2
namespace Viridis.Run122V2
open Real Set Filter Topology
theorem witness_C1 :
    idealSuccess ![(0.2 : ℝ), 0.6] < idealSuccess (uniformSchedule 2 (0.8 : ℝ)) := by
  sorry

theorem witness_C2 :
    (0.08 : ℝ) ≤
      Real.log (idealSuccess (uniformSchedule 2 (0.8 : ℝ)) / idealSuccess ![(0.2 : ℝ), 0.6]) := by
  sorry

lemma witness_half_pos : (0 : ℝ) < 1 / 2 := by norm_num
lemma witness_half_lt_one : (1 : ℝ) / 2 < 1 := by norm_num
lemma witness_theta_lt : (1 : ℝ) < π / 2 := by linarith [Real.pi_gt_three]
theorem witness_C3_strictConcave :
    (1 : ℝ) ∈ admissibleCount 1 ∧ (2 : ℝ) ∈ admissibleCount 1 ∧
      StrictConcaveOn ℝ (admissibleCount 1) (noisyLogObjective (1 / 2) 1) := by
  sorry

theorem witness_C3_optimizer :
    (noisyLogDeriv (1 / 2) 1 1 ≤ 0 ∧
        IsMaxOn (noisyLogObjective (1 / 2) 1) (Set.Ici 1) 1) ∨
      (0 < noisyLogDeriv (1 / 2) 1 1 ∧ ∃ nstar : ℝ, 1 < nstar ∧ nstar ∈ admissibleCount 1 ∧
        zenoFirstOrderCondition 1 (1 / 2) nstar ∧
        (∀ m ∈ admissibleCount 1, zenoFirstOrderCondition 1 (1 / 2) m → m = nstar) ∧
        IsMaxOn (noisyLogObjective (1 / 2) 1) (Set.Ici 1) nstar) := by
  sorry

theorem witness_C4 :
    ∃ nstar : ℝ, 1 ≤ nstar ∧ IsMaxOn (noisyLogObjective (1 / 2) 1) (Set.Ici 1) nstar ∧
      ∀ N : ℕ, 1 ≤ N → noisyLogObjective (1 / 2) 1 N ≤
        max (noisyLogObjective (1 / 2) 1 ⌊nstar⌋₊) (noisyLogObjective (1 / 2) 1 ⌈nstar⌉₊) := by
  sorry

noncomputable def witnessQ : ℕ → ℝ := fun k => Real.exp (-(zenoAngularGain (1 / ((k : ℝ) + 1))))
noncomputable def witnessN : ℕ → ℝ := fun k => (k : ℝ) + 1
lemma witness_x_mem (k : ℕ) : (1 : ℝ) / ((k : ℝ) + 1) ∈ Set.Ico 0 (π / 2) := by
  have hpi : (3 : ℝ) < π := Real.pi_gt_three
  have hk : (0 : ℝ) < (k : ℝ) + 1 := by positivity
  refine ⟨by positivity, ?_⟩
  have h1 : (1 : ℝ) / ((k : ℝ) + 1) ≤ 1 := by
    rw [div_le_one hk]
    have : (0 : ℝ) ≤ (k : ℝ) := Nat.cast_nonneg k
    linarith
  linarith
lemma witness_gain_pos (k : ℕ) : 0 < zenoAngularGain (1 / ((k : ℝ) + 1)) := by
  have h1 := zenoAngularGain_ge_sq (witness_x_mem k)
  have h2 : (0 : ℝ) < (1 / ((k : ℝ) + 1)) ^ 2 := by positivity
  linarith
lemma witnessQ_mem (k : ℕ) : witnessQ k ∈ Set.Ioo (0 : ℝ) 1 :=
  ⟨Real.exp_pos _, Real.exp_lt_one_iff.mpr (by linarith [witness_gain_pos k])⟩
lemma witnessN_mem (k : ℕ) : witnessN k ∈ admissibleCount 1 := by
  have hpi : (3 : ℝ) < π := Real.pi_gt_three
  show 2 * 1 / π < witnessN k
  have h1 : 2 * (1 : ℝ) / π < 1 := by
    rw [div_lt_one (by linarith)]
    linarith
  have h2 : (1 : ℝ) ≤ witnessN k := by simp [witnessN]
  linarith
lemma witness_foc (k : ℕ) : zenoFirstOrderCondition 1 (witnessQ k) (witnessN k) := by
  rw [zenoFirstOrderCondition, noisyLogDeriv_eq, witnessQ, Real.log_exp]
  have h : (1 : ℝ) / witnessN k = 1 / ((k : ℝ) + 1) := by simp [witnessN]
  rw [h]
  ring
lemma witnessQ_tendsto : Tendsto witnessQ atTop (𝓝 1) := by
  have h0 : Tendsto (fun k : ℕ => (1 : ℝ) / ((k : ℝ) + 1)) atTop (𝓝 0) :=
    tendsto_one_div_add_atTop_nhds_zero_nat
  have h1 := continuousAt_zenoAngularGain_zero.tendsto.comp h0
  rw [zenoAngularGain_zero] at h1
  have h1n := h1.neg
  rw [neg_zero] at h1n
  have h2 := (Real.continuous_exp.tendsto 0).comp h1n
  rw [Real.exp_zero] at h2
  exact h2
theorem witness_C5 :
    Tendsto (fun k => witnessN k * Real.sqrt (-Real.log (witnessQ k)) / 1) atTop (𝓝 1) := by
  sorry

end Viridis.Run122V2

namespace Viridis.Run122V2

/-! ## Claims version 1 left out

Reports #145 (@ub3dqy), #169 (@tylerratley88-dev) and #171 (@fit11-agent). The noise control was found
while preparing this version. -/

open Real Set Filter Topology

/-- #145: at `Θ = 0` the objective is linear, so strict concavity fails. The paper's Proposition 3
must assume `Θ > 0`, as the certified Lean theorem already does. -/
theorem not_strictConcave_at_zero (q : ℝ) :
    ¬ StrictConcaveOn ℝ (admissibleCount 0) (noisyLogObjective q 0) := by
  sorry

theorem max_unique {q Θ a b : ℝ} (hq0 : 0 < q) (hq1 : q < 1) (hΘ0 : 0 < Θ) (hΘ : Θ < π / 2)
    (ha : 1 ≤ a) (hb : 1 ≤ b) (hma : IsMaxOn (noisyLogObjective q Θ) (Ici 1) a)
    (hmb : IsMaxOn (noisyLogObjective q Θ) (Ici 1) b) : a = b := by
  sorry

/-- #169: any maximisers `n k` of the noisy objective over real counts `≥ 1` satisfy
`n k ~ Θ / sqrt (-log (q k))` as `q k → 1`. The certified theorem spoke of stationary points. -/
theorem optimizer_asymptotic {Θ : ℝ} (hΘ0 : 0 < Θ) (hΘ : Θ < π / 2) (q n : ℕ → ℝ)
    (hq : ∀ k, q k ∈ Ioo (0 : ℝ) 1) (hqlim : Tendsto q atTop (𝓝 1)) (hn : ∀ k, 1 ≤ n k)
    (hmax : ∀ k, IsMaxOn (noisyLogObjective (q k) Θ) (Ici 1) (n k)) :
    Tendsto (fun k => n k * Real.sqrt (-Real.log (q k)) / Θ) atTop (𝓝 1) := by
  sorry

theorem log_noisySuccess {q Θ : ℝ} (hq0 : 0 < q) (hΘ0 : 0 < Θ) (hΘ : Θ < π / 2) {N : ℕ}
    (hN : 1 ≤ N) : 0 < noisySuccess q Θ N ∧
      Real.log (noisySuccess q Θ N) = noisyLogObjective q Θ N := by
  sorry

/-- #171, C4 for the success probability itself: the best integer count is one of the two integers
next to the real optimizer. -/
theorem noisySuccess_integer_optimum {q Θ : ℝ} (hq0 : 0 < q) (hq1 : q < 1) (hΘ0 : 0 < Θ)
    (hΘ : Θ < π / 2) {nstar : ℝ} (h1 : 1 ≤ nstar)
    (hmax : IsMaxOn (noisyLogObjective q Θ) (Ici 1) nstar) {N : ℕ} (hN : 1 ≤ N) :
    noisySuccess q Θ N ≤ max (noisySuccess q Θ ⌊nstar⌋₊) (noisySuccess q Θ ⌈nstar⌉₊) := by
  sorry

/-- #171, Eq. 5: without noise, one more uniform step never lowers the success probability. -/
theorem ideal_success_monotone {Θ : ℝ} (hΘ0 : 0 ≤ Θ) (hΘ : Θ < π / 2) {N : ℕ} (hN : 0 < N) :
    idealSuccess (uniformSchedule N Θ) ≤ idealSuccess (uniformSchedule (N + 1) Θ) := by
  sorry

/-- Section 5 control (claim C7): constant quality is load-bearing. For two steps and total angle
`0.8`, the uniform schedule wins when both share one quality, and loses when its step-quality product
is `0.25` against `1` for the uneven schedule. -/
theorem schedule_dependent_noise_reverses :
    idealSuccess ![(0.2 : ℝ), 0.6] < idealSuccess (uniformSchedule 2 (0.8 : ℝ)) ∧
    0.25 * idealSuccess (uniformSchedule 2 (0.8 : ℝ)) < 1 * idealSuccess ![(0.2 : ℝ), 0.6] := by
  sorry

end Viridis.Run122V2
