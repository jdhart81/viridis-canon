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
  sorry

/-- Proposition 1, Eq. 1 (claim C1): `Q_A Q_B = Q_U Q_I`. -/
theorem path_product_factorization (q : E → ℝ) (A B : Finset E) :
    Q q A * Q q B = Q q (A ∪ B) * Q q (A ∩ B) := by
  sorry

/-- The four event probabilities in terms of path reliabilities (Eqs. 3 and 5). -/
theorem design_probabilities {μ : Measure Ω} [IsProbabilityMeasure μ] {up : E → Set Ω}
    {q : E → ℝ} (h : EdgeModel μ up q) (A B : Finset E) :
    sharedBoth μ up A B = Q q (A ∪ B) ∧
    dupBoth μ up A B = Q q A * Q q B ∧
    sharedAny μ up A B = Q q A + Q q B - Q q (A ∪ B) ∧
    dupAny μ up A B = Q q A + Q q B - Q q A * Q q B := by
  sorry

/-- Theorem 1, Eqs. 2 to 6 (claims C2 and C3): sharing raises the probability that both paths
survive, and lowers the probability that at least one does, by the same `Q_U (1 - Q_I)`. -/
theorem corridor_overlap_duality {μ : Measure Ω} [IsProbabilityMeasure μ] {up : E → Set Ω}
    {q : E → ℝ} (h : EdgeModel μ up q) (A B : Finset E) :
    sharedBoth μ up A B - dupBoth μ up A B = Q q (A ∪ B) * (1 - Q q (A ∩ B)) ∧
    dupAny μ up A B - sharedAny μ up A B = Q q (A ∪ B) * (1 - Q q (A ∩ B)) := by
  sorry

/-- Eq. 7: the same quantity is the covariance of the path-success indicators in the shared design. -/
theorem success_covariance {μ : Measure Ω} [IsProbabilityMeasure μ] {up : E → Set Ω}
    {q : E → ℝ} (h : EdgeModel μ up q) (A B : Finset E) :
    cov[(survives up A).indicator 1, (survives up B).indicator 1; μ]
      = Q q (A ∪ B) * (1 - Q q (A ∩ B)) := by
  sorry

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
  sorry

/-- Proposition 2, Eq. 8 (claim C5): the additive cost saving is the cost of the shared edges, and
it is nonnegative when edge costs are. -/
theorem additive_cost_dividend (c : E → ℝ) (A B : Finset E) :
    (∑ e ∈ A, c e) + (∑ e ∈ B, c e) - (∑ e ∈ A ∪ B, c e) = ∑ e ∈ A ∩ B, c e ∧
    ((∀ e, 0 ≤ c e) → 0 ≤ ∑ e ∈ A ∩ B, c e) := by
  sorry

/-- The model is never vacuous: any reliabilities in `[0, 1]` on finitely many edges are realized. -/
theorem edge_model_exists {F : Type} [Fintype F] [DecidableEq F] (q : F → ℝ)
    (h0 : ∀ e, 0 ≤ q e) (h1 : ∀ e, q e ≤ 1) :
    ∃ μ : Measure (F → Bool), IsProbabilityMeasure μ ∧
      EdgeModel μ (fun e => {ω | ω e = true}) q := by
  sorry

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
  sorry

end Viridis.HDFM.CorridorOverlapDualityV2
