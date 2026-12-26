import certificates.«Run-122».VERIFICATION_CANDIDATE_ATTEMPT_5

/-! Repairs for outside reports #145 (ub3dqy), #169 (tylerratley88-dev) and #171 (fit11-agent) on Run-122: why
Proposition 3 needs `Θ > 0`, the high-quality asymptotic for the optimizer itself, the integer optimum
stated for `noisySuccess`, and monotonicity of the ideal success in the number of steps. -/

namespace Viridis.Run122.PaperFormalization.Repair
open Real Set Filter Topology

/-- #145: at `Θ = 0` the objective is linear, so strict concavity fails. The paper's Proposition 3
must assume `Θ > 0`, as the certified Lean theorem already does. -/
theorem not_strictConcave_at_zero (q : ℝ) :
    ¬ StrictConcaveOn ℝ (admissibleCount 0) (noisyLogObjective q 0) := by
  intro h
  have m1 : (1 : ℝ) ∈ admissibleCount 0 := by simp [admissibleCount]
  have m3 : (3 : ℝ) ∈ admissibleCount 0 := by simp [admissibleCount]
  have := h.2 m1 m3 (by norm_num) (show (0 : ℝ) < 1 / 2 by norm_num)
    (show (0 : ℝ) < 1 / 2 by norm_num) (by norm_num)
  simp only [noisyLogObjective, zero_div, Real.cos_zero, Real.log_one, smul_eq_mul] at this
  linarith

theorem max_unique {q Θ a b : ℝ} (hq0 : 0 < q) (hq1 : q < 1) (hΘ0 : 0 < Θ) (hΘ : Θ < π / 2)
    (ha : 1 ≤ a) (hb : 1 ≤ b) (hma : IsMaxOn (noisyLogObjective q Θ) (Ici 1) a)
    (hmb : IsMaxOn (noisyLogObjective q Θ) (Ici 1) b) : a = b :=
  ((noisy_zeno_log_objective_strictConcave hq0 hq1 hΘ0).subset (Ici_one_subset hΘ)
    (convex_Ici 1)).eq_of_isMaxOn hma hmb ha hb

/-- #169: any maximisers `n k` of the noisy objective over real counts `≥ 1` satisfy
`n k ~ Θ / sqrt (-log (q k))` as `q k → 1`. The certified theorem spoke of stationary points. -/
theorem optimizer_asymptotic {Θ : ℝ} (hΘ0 : 0 < Θ) (hΘ : Θ < π / 2) (q n : ℕ → ℝ)
    (hq : ∀ k, q k ∈ Ioo (0 : ℝ) 1) (hqlim : Tendsto q atTop (𝓝 1)) (hn : ∀ k, 1 ≤ n k)
    (hmax : ∀ k, IsMaxOn (noisyLogObjective (q k) Θ) (Ici 1) (n k)) :
    Tendsto (fun k => n k * Real.sqrt (-Real.log (q k)) / Θ) atTop (𝓝 1) := by
  have hg : Θ ^ 2 ≤ zenoAngularGain Θ := zenoAngularGain_ge_sq ⟨hΘ0.le, hΘ⟩
  have hlog : Tendsto (fun k => Real.log (q k)) atTop (𝓝 0) := by
    have := (Real.continuousAt_log one_ne_zero).tendsto.comp hqlim
    simpa using this
  have hev : ∀ᶠ k in atTop, -(Θ ^ 2) < Real.log (q k) :=
    hlog.eventually (lt_mem_nhds (by nlinarith [sq_pos_of_pos hΘ0]))
  obtain ⟨K, hK⟩ := eventually_atTop.mp hev
  have hfoc : ∀ k, K ≤ k → zenoFirstOrderCondition Θ (q k) (n k) := by
    intro k hk
    rcases noisy_zeno_boundary_or_unique_interior_optimizer (hq k).1 (hq k).2 hΘ0 hΘ with
      ⟨h, _⟩ | ⟨_, ns, h1, _, hf, _, hm⟩
    · rw [noisyLogDeriv_eq, div_one] at h
      have := hK k hk
      linarith
    · rw [max_unique (hq k).1 (hq k).2 hΘ0 hΘ (hn k) h1.le (hmax k) hm]
      exact hf
  have hs := noisy_zeno_high_quality_asymptotic hΘ0 (fun k => q (k + K)) (fun k => n (k + K))
    (fun k => hq _) ((tendsto_add_atTop_iff_nat K).mpr hqlim)
    (fun k => Ici_one_subset hΘ (hn _)) (fun k => hfoc _ (Nat.le_add_left K k))
  exact (tendsto_add_atTop_iff_nat (f := fun k => n k * Real.sqrt (-Real.log (q k)) / Θ) K).mp hs

theorem log_noisySuccess {q Θ : ℝ} (hq0 : 0 < q) (hΘ0 : 0 < Θ) (hΘ : Θ < π / 2) {N : ℕ}
    (hN : 1 ≤ N) : 0 < noisySuccess q Θ N ∧
      Real.log (noisySuccess q Θ N) = noisyLogObjective q Θ N := by
  have hm : (N : ℝ) ∈ admissibleCount Θ := Ici_one_subset hΘ (show (1 : ℝ) ≤ N by exact_mod_cast hN)
  have hc := cos_angle_pos hΘ0 hm
  refine ⟨mul_pos (pow_pos hq0 _) (pow_pos hc _), ?_⟩
  rw [noisySuccess, noisyLogObjective, Real.log_mul (pow_pos hq0 _).ne' (pow_pos hc _).ne',
    Real.log_pow, Real.log_pow]
  push_cast
  ring

/-- #171, C4 for the success probability itself: the best integer count is one of the two integers
next to the real optimizer. -/
theorem noisySuccess_integer_optimum {q Θ : ℝ} (hq0 : 0 < q) (hq1 : q < 1) (hΘ0 : 0 < Θ)
    (hΘ : Θ < π / 2) {nstar : ℝ} (h1 : 1 ≤ nstar)
    (hmax : IsMaxOn (noisyLogObjective q Θ) (Ici 1) nstar) {N : ℕ} (hN : 1 ≤ N) :
    noisySuccess q Θ N ≤ max (noisySuccess q Θ ⌊nstar⌋₊) (noisySuccess q Θ ⌈nstar⌉₊) := by
  have hf : 1 ≤ ⌊nstar⌋₊ := Nat.le_floor (by exact_mod_cast h1)
  have hc : 1 ≤ ⌈nstar⌉₊ := hf.trans (Nat.floor_le_ceil _)
  have a := log_noisySuccess hq0 hΘ0 hΘ hN
  have b := log_noisySuccess hq0 hΘ0 hΘ hf
  have c := log_noisySuccess hq0 hΘ0 hΘ hc
  have h := noisy_zeno_integer_optimum_floor_or_ceil hq0 hq1 hΘ0 hΘ h1 hmax hN
  rw [← a.2, ← b.2, ← c.2] at h
  rcases le_max_iff.mp h with h | h
  · exact le_max_of_le_left ((Real.log_le_log_iff a.1 b.1).mp h)
  · exact le_max_of_le_right ((Real.log_le_log_iff a.1 c.1).mp h)

/-- #171, Eq. 5: without noise, one more uniform step never lowers the success probability. -/
theorem ideal_success_monotone {Θ : ℝ} (hΘ0 : 0 ≤ Θ) (hΘ : Θ < π / 2) {N : ℕ} (hN : 0 < N) :
    idealSuccess (uniformSchedule N Θ) ≤ idealSuccess (uniformSchedule (N + 1) Θ) := by
  have hNr : (1 : ℝ) ≤ N := by exact_mod_cast hN
  have hlt : Θ / N < π / 2 := (div_le_self hΘ0 hNr).trans_lt hΘ
  let δ : Fin (N + 1) → ℝ := Fin.cons 0 (uniformSchedule N Θ)
  have hδ : ∀ i, δ i ∈ admissibleIncrement := by
    intro i
    refine Fin.cases ?_ (fun j => ?_) i
    · exact ⟨le_rfl, by simp [δ]; positivity⟩
    · exact ⟨div_nonneg hΘ0 (by linarith), hlt⟩
  have hsum : ∑ i, δ i = Θ := by
    rw [Fin.sum_univ_succ]
    simp only [δ, Fin.cons_zero, Fin.cons_succ, uniformSchedule, Finset.sum_const,
      Finset.card_univ, Fintype.card_fin, nsmul_eq_mul, zero_add]
    field_simp
  have h := (uniform_zeno_schedule_maximizes_success (Nat.succ_pos N) Θ δ hδ hsum).1
  have e : idealSuccess δ = idealSuccess (uniformSchedule N Θ) := by
    unfold idealSuccess
    rw [Fin.prod_univ_succ]
    simp [δ]
  rwa [e] at h

end Viridis.Run122.PaperFormalization.Repair
