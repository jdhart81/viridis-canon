import Mathlib

/-! # Corridor Overlap Duality, version 2 (Run-133)

Paper: 10.5281/zenodo.22665525. Version 1 took the path-product factorization and the cost identity
as hypotheses. Here nothing is assumed beyond the paper's model: finitely many edges that survive
independently, edge `e` with probability `q e`. Every probability below is the probability of an
event, not a formula standing in for one.

Reports that led to this version: @BeakDo (#152, who also supplied the factorization repair,
integrated by @tim777z in #167), @whhhh1500 (#158) and @fit11-agent (#178). -/

open MeasureTheory ProbabilityTheory Finset

namespace Viridis.HDFM.CorridorOverlapDualityV2

variable {Ω E : Type*} [MeasurableSpace Ω] [DecidableEq E]

/-- `Q_S = ∏ e ∈ S, q e`, with `Q_∅ = 1`. -/
noncomputable def Q (q : E → ℝ) (S : Finset E) : ℝ := ∏ e ∈ S, q e

/-- The event that every edge of `S` survives. `up e` is the event that edge `e` survives. -/
def survives (up : E → Set Ω) (S : Finset E) : Set Ω := ⋂ e ∈ S, up e

/-- The paper's model: edges survive independently, edge `e` with probability `q e`. -/
structure EdgeModel (μ : Measure Ω) (up : E → Set Ω) (q : E → ℝ) : Prop where
  measurable : ∀ e, MeasurableSet (up e)
  indep : iIndepSet up μ
  marginal : ∀ e, μ.real (up e) = q e

/-- Shared design: each edge is one physical object, so both paths read the same outcome. -/
noncomputable def sharedBoth (μ : Measure Ω) (up : E → Set Ω) (A B : Finset E) : ℝ :=
  μ.real {ω | ω ∈ survives up A ∧ ω ∈ survives up B}

/-- Shared design: at least one path survives. -/
noncomputable def sharedAny (μ : Measure Ω) (up : E → Set Ω) (A B : Finset E) : ℝ :=
  μ.real {ω | ω ∈ survives up A ∨ ω ∈ survives up B}

/-- Duplicated design: path `B` reads its edges from an independent copy with the same marginals. -/
noncomputable def dupBoth (μ : Measure Ω) (up : E → Set Ω) (A B : Finset E) : ℝ :=
  (μ.prod μ).real {ω | ω.1 ∈ survives up A ∧ ω.2 ∈ survives up B}

/-- Duplicated design: at least one path survives. -/
noncomputable def dupAny (μ : Measure Ω) (up : E → Set Ω) (A B : Finset E) : ℝ :=
  (μ.prod μ).real {ω | ω.1 ∈ survives up A ∨ ω.2 ∈ survives up B}

omit [DecidableEq E] in
/-- Section 2: a path's survival probability is the product of its edge reliabilities. -/
theorem path_reliability {μ : Measure Ω} {up : E → Set Ω} {q : E → ℝ}
    (h : EdgeModel μ up q) (S : Finset E) : μ.real (survives up S) = Q q S := by
  unfold survives Q Measure.real
  rw [h.indep.meas_biInter S, ENNReal.toReal_prod]
  exact Finset.prod_congr rfl fun e _ => h.marginal e

/-- Proposition 1, Eq. 1 (claim C1): `Q_A Q_B = Q_U Q_I`. -/
theorem path_product_factorization (q : E → ℝ) (A B : Finset E) :
    Q q A * Q q B = Q q (A ∪ B) * Q q (A ∩ B) :=
  (Finset.prod_union_inter (s₁ := A) (s₂ := B) (f := q)).symm

/-- The four event probabilities in terms of path reliabilities (Eqs. 3 and 5). -/
theorem design_probabilities {μ : Measure Ω} [IsProbabilityMeasure μ] {up : E → Set Ω}
    {q : E → ℝ} (h : EdgeModel μ up q) (A B : Finset E) :
    sharedBoth μ up A B = Q q (A ∪ B) ∧
    dupBoth μ up A B = Q q A * Q q B ∧
    sharedAny μ up A B = Q q A + Q q B - Q q (A ∪ B) ∧
    dupAny μ up A B = Q q A + Q q B - Q q A * Q q B := by
  have hm : ∀ S : Finset E, MeasurableSet (survives up S) := fun S =>
    Finset.measurableSet_biInter S fun e _ => h.measurable e
  have h1 : sharedBoth μ up A B = Q q (A ∪ B) := by
    rw [← path_reliability h]
    unfold sharedBoth survives
    congr 1
    ext ω
    simp only [Set.mem_setOf_eq, Set.mem_iInter, Finset.mem_union]
    exact ⟨fun ⟨a, b⟩ e he => he.elim (a e) (b e), fun k => ⟨fun e he => k e (.inl he), fun e he => k e (.inr he)⟩⟩
  have h2 : dupBoth μ up A B = Q q A * Q q B := by
    rw [← path_reliability h, ← path_reliability h, ← measureReal_prod_prod]
    rfl
  refine ⟨h1, h2, ?_, ?_⟩
  · have k := measureReal_union_add_inter (μ := μ) (s := survives up A) (hm B)
    rw [path_reliability h, path_reliability h] at k
    have e1 : sharedAny μ up A B = μ.real (survives up A ∪ survives up B) := rfl
    have e2 : sharedBoth μ up A B = μ.real (survives up A ∩ survives up B) := rfl
    linarith
  · have hB : MeasurableSet ((Set.univ : Set Ω) ×ˢ survives up B) := MeasurableSet.univ.prod (hm B)
    have k := measureReal_union_add_inter (μ := μ.prod μ) (s := survives up A ×ˢ (Set.univ : Set Ω)) hB
    rw [measureReal_prod_prod, measureReal_prod_prod, path_reliability h, path_reliability h] at k
    have e1 : dupAny μ up A B
        = (μ.prod μ).real (survives up A ×ˢ (Set.univ : Set Ω) ∪ (Set.univ : Set Ω) ×ˢ survives up B) := by
      unfold dupAny
      congr 1
      ext ω
      simp
    have e2 : dupBoth μ up A B
        = (μ.prod μ).real (survives up A ×ˢ (Set.univ : Set Ω) ∩ (Set.univ : Set Ω) ×ˢ survives up B) := by
      unfold dupBoth
      congr 1
      ext ω
      simp
    simp only [probReal_univ, mul_one, one_mul] at k
    linarith

/-- Theorem 1, Eqs. 2 to 6 (claims C2 and C3): sharing raises the probability that both paths
survive, and lowers the probability that at least one does, by the same `Q_U (1 - Q_I)`. -/
theorem corridor_overlap_duality {μ : Measure Ω} [IsProbabilityMeasure μ] {up : E → Set Ω}
    {q : E → ℝ} (h : EdgeModel μ up q) (A B : Finset E) :
    sharedBoth μ up A B - dupBoth μ up A B = Q q (A ∪ B) * (1 - Q q (A ∩ B)) ∧
    dupAny μ up A B - sharedAny μ up A B = Q q (A ∪ B) * (1 - Q q (A ∩ B)) := by
  obtain ⟨h1, h2, h3, h4⟩ := design_probabilities h A B
  have k := path_product_factorization q A B
  constructor
  · rw [h1, h2, k]; ring
  · rw [h3, h4, k]; ring

/-- Eq. 7: the same quantity is the covariance of the path-success indicators in the shared design. -/
theorem success_covariance {μ : Measure Ω} [IsProbabilityMeasure μ] {up : E → Set Ω}
    {q : E → ℝ} (h : EdgeModel μ up q) (A B : Finset E) :
    cov[(survives up A).indicator 1, (survives up B).indicator 1; μ]
      = Q q (A ∪ B) * (1 - Q q (A ∩ B)) := by
  have hm : ∀ S : Finset E, MeasurableSet (survives up S) := fun S =>
    Finset.measurableSet_biInter S fun e _ => h.measurable e
  have hL : ∀ S : Finset E, MemLp ((survives up S).indicator (1 : Ω → ℝ)) 2 μ := fun S =>
    (memLp_const (1 : ℝ)).indicator (hm S)
  have hx : (survives up A).indicator (1 : Ω → ℝ) * (survives up B).indicator 1
      = (survives up A ∩ survives up B).indicator 1 := by
    ext ω
    by_cases a : ω ∈ survives up A <;> by_cases b : ω ∈ survives up B <;> simp [a, b]
  rw [covariance_eq_sub (hL A) (hL B), hx]
  have hs := (design_probabilities h A B).1
  have e : sharedBoth μ up A B = μ.real (survives up A ∩ survives up B) := rfl
  rw [integral_indicator_one ((hm A).inter (hm B)), integral_indicator_one (hm A),
    integral_indicator_one (hm B), path_reliability h, path_reliability h, ← e, hs,
    path_product_factorization]
  ring

/-- Claim C4 and the boundary cases after Eq. 7: the tradeoff is nonnegative; strictly positive when
`Q_U > 0` and `Q_I < 1`; and zero for disjoint paths, when union success is impossible, and when
every shared edge is perfect. -/
theorem tradeoff_sign {μ : Measure Ω} [IsProbabilityMeasure μ] {up : E → Set Ω}
    {q : E → ℝ} (h : EdgeModel μ up q) (A B : Finset E) :
    0 ≤ sharedBoth μ up A B - dupBoth μ up A B ∧
    (0 < Q q (A ∪ B) → Q q (A ∩ B) < 1 → 0 < sharedBoth μ up A B - dupBoth μ up A B) ∧
    (Disjoint A B → sharedBoth μ up A B - dupBoth μ up A B = 0) ∧
    (Q q (A ∪ B) = 0 → sharedBoth μ up A B - dupBoth μ up A B = 0) ∧
    ((∀ e ∈ A ∩ B, q e = 1) → sharedBoth μ up A B - dupBoth μ up A B = 0) := by
  rw [(corridor_overlap_duality h A B).1]
  have hU : 0 ≤ Q q (A ∪ B) := by rw [← path_reliability h]; exact measureReal_nonneg
  have hI : Q q (A ∩ B) ≤ 1 := by rw [← path_reliability h]; exact measureReal_le_one
  refine ⟨mul_nonneg hU (by linarith), fun a b => mul_pos a (by linarith), fun d => ?_,
    fun z => by rw [z, zero_mul], fun p => ?_⟩
  · rw [Finset.disjoint_iff_inter_eq_empty.mp d]
    simp [Q]
  · have : Q q (A ∩ B) = 1 := Finset.prod_eq_one p
    rw [this]; ring

/-- Proposition 2, Eq. 8 (claim C5): the additive cost saving is the cost of the shared edges, and
it is nonnegative when edge costs are. -/
theorem additive_cost_dividend (c : E → ℝ) (A B : Finset E) :
    (∑ e ∈ A, c e) + (∑ e ∈ B, c e) - (∑ e ∈ A ∪ B, c e) = ∑ e ∈ A ∩ B, c e ∧
    ((∀ e, 0 ≤ c e) → 0 ≤ ∑ e ∈ A ∩ B, c e) := by
  refine ⟨?_, fun h => Finset.sum_nonneg fun e _ => h e⟩
  have := Finset.sum_union_inter (s₁ := A) (s₂ := B) (f := c)
  linarith

/-- The model is never vacuous: any reliabilities in `[0, 1]` on finitely many edges are realized. -/
theorem edge_model_exists {F : Type} [Fintype F] [DecidableEq F] (q : F → ℝ)
    (h0 : ∀ e, 0 ≤ q e) (h1 : ∀ e, q e ≤ 1) :
    ∃ μ : Measure (F → Bool), IsProbabilityMeasure μ ∧
      EdgeModel μ (fun e => {ω | ω e = true}) q := by
  let ν : F → Measure Bool := fun e =>
    (PMF.bernoulli (⟨q e, h0 e⟩ : NNReal) (by exact_mod_cast h1 e)).toMeasure
  have hm : ∀ e : F, MeasurableSet {ω : F → Bool | ω e = true} := fun e =>
    measurableSet_eq_fun (measurable_pi_apply e) measurable_const
  refine ⟨Measure.pi ν, inferInstance, hm, ?_, fun e => ?_⟩
  · rw [iIndepSet_iff_meas_biInter hm]
    intro S
    have hS : (⋂ e ∈ S, {ω : F → Bool | ω e = true})
        = Set.pi Set.univ (fun e => if e ∈ S then {true} else Set.univ) := by
      ext ω
      simp only [Set.mem_iInter, Set.mem_setOf_eq, Set.mem_pi, Set.mem_univ, true_implies]
      refine forall_congr' fun e => ?_
      by_cases he : e ∈ S <;> simp [he]
    have h1' : ∀ e, Measure.pi ν {ω : F → Bool | ω e = true} = ν e {true} := fun e => by
      have := (measurePreserving_eval ν e).measure_preimage (s := {true})
        (MeasurableSet.singleton true).nullMeasurableSet
      simpa [Set.preimage, Function.eval] using this
    rw [hS, Measure.pi_pi]
    simp only [h1']
    rw [← Finset.prod_subset (Finset.subset_univ S) (fun e _ he => by
      rw [if_neg he]; exact measure_univ)]
    exact Finset.prod_congr rfl fun e he => by simp [he]
  · have := (measurePreserving_eval ν e).measure_preimage (s := {true})
      (MeasurableSet.singleton true).nullMeasurableSet
    have h2 : Measure.pi ν {ω : F → Bool | ω e = true} = ν e {true} := by
      simpa [Set.preimage, Function.eval] using this
    rw [Measure.real, h2, PMF.toMeasure_apply_singleton _ _ (MeasurableSet.singleton true)]
    simp [PMF.bernoulli_apply]

/-- Section 3.1 (claim C6): one shared edge and one unique edge per path, each of reliability `1/2`.
In every such model both-success rises from `1/16` to `1/8` and at-least-one falls by `1/16`; and
such a model exists. -/
theorem worked_witness :
    (∃ μ : Measure (Fin 3 → Bool), IsProbabilityMeasure μ ∧
      EdgeModel μ (fun e => {ω | ω e = true}) (fun _ : Fin 3 => (1 / 2 : ℝ))) ∧
    ∀ μ : Measure (Fin 3 → Bool), IsProbabilityMeasure μ →
      EdgeModel μ (fun e => {ω | ω e = true}) (fun _ : Fin 3 => (1 / 2 : ℝ)) →
      μ.real (survives (fun e => {ω : Fin 3 → Bool | ω e = true}) {0, 1}) = 1 / 4 ∧
      μ.real (survives (fun e => {ω : Fin 3 → Bool | ω e = true}) {0, 2}) = 1 / 4 ∧
      sharedBoth μ (fun e => {ω | ω e = true}) {0, 1} {0, 2} = 1 / 8 ∧
      dupBoth μ (fun e => {ω | ω e = true}) {0, 1} {0, 2} = 1 / 16 ∧
      dupAny μ (fun e => {ω | ω e = true}) {0, 1} {0, 2}
        - sharedAny μ (fun e => {ω | ω e = true}) {0, 1} {0, 2} = 1 / 16 := by
  refine ⟨edge_model_exists _ (fun _ => by norm_num) (fun _ => by norm_num), fun μ _ h => ?_⟩
  obtain ⟨h1, h2, h3, h4⟩ := design_probabilities h {0, 1} {0, 2}
  have hu : ({0, 1} ∪ {0, 2} : Finset (Fin 3)).card = 3 := by decide
  have ha : ({0, 1} : Finset (Fin 3)).card = 2 := by decide
  have hb : ({0, 2} : Finset (Fin 3)).card = 2 := by decide
  rw [path_reliability h, path_reliability h, h1, h2, h3, h4]
  simp only [Q, Finset.prod_const, hu, ha, hb]
  norm_num

end Viridis.HDFM.CorridorOverlapDualityV2
