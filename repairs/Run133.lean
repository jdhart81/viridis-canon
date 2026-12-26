import certificates.«Run-133».VERIFICATION_CANDIDATE

/-! Repairs for outside reports #152 (BeakDo), #158 (whhhh1500) and #178 (fit11-agent) on Run-133.
The certified theorems took the product factorization and the cost identity as inputs. Here both are
derived from finite edge sets, and the witness is an explicit pair of paths. -/

namespace Viridis.HDFM.CorridorOverlapDuality.Repair
open Finset
variable {E : Type*} [DecidableEq E]

/-- C1, derived: for finite paths `A`, `B` with edge reliabilities `q`, `Q_A Q_B = Q_∪ Q_∩`.
Repair supplied by @BeakDo. -/
theorem finite_path_factorization (A B : Finset E) (q : E → ℝ) :
    ProductFactorization (∏ e ∈ A, q e) (∏ e ∈ B, q e) (∏ e ∈ A ∪ B, q e) (∏ e ∈ A ∩ B, q e) :=
  (Finset.prod_union_inter (s₁ := A) (s₂ := B) (f := q)).symm

/-- C2 for finite paths: the dividend is `Q_∪ (1 - Q_∩)`, with no assumed identity. -/
theorem finite_path_dividend (A B : Finset E) (q : E → ℝ) :
    (∏ e ∈ A ∪ B, q e) - (∏ e ∈ A, q e) * (∏ e ∈ B, q e)
      = (∏ e ∈ A ∪ B, q e) * (1 - ∏ e ∈ A ∩ B, q e) :=
  synchrony_dividend_identity _ _ _ _ (finite_path_factorization A B q)

/-- C4, all three clauses: nonnegative, strict under positive union and imperfect shared
reliability, and zero for disjoint paths. -/
theorem finite_path_tradeoff (A B : Finset E) (q : E → ℝ)
    (h0 : ∀ e, 0 ≤ q e) (h1 : ∀ e, q e ≤ 1) :
    0 ≤ (∏ e ∈ A ∪ B, q e) - (∏ e ∈ A, q e) * (∏ e ∈ B, q e) ∧
    (0 < ∏ e ∈ A ∪ B, q e → ∏ e ∈ A ∩ B, q e < 1 →
      0 < (∏ e ∈ A ∪ B, q e) - (∏ e ∈ A, q e) * (∏ e ∈ B, q e)) ∧
    (Disjoint A B → (∏ e ∈ A ∪ B, q e) - (∏ e ∈ A, q e) * (∏ e ∈ B, q e) = 0) := by
  refine ⟨?_, ?_, ?_⟩
  · exact overlap_tradeoff_nonnegative _ _ _ _ (finite_path_factorization A B q)
      (Finset.prod_nonneg fun e _ => h0 e) (Finset.prod_le_one (fun e _ => h0 e) fun e _ => h1 e)
  · exact overlap_tradeoff_strict _ _ _ _ (finite_path_factorization A B q)
  · intro h
    rw [Finset.prod_union h, sub_self]

/-- C5, derived: separate cost minus union cost is the cost of the shared edges. -/
theorem finite_edge_cost_saving (A B : Finset E) (c : E → ℝ) :
    (∑ e ∈ A, c e) + (∑ e ∈ B, c e) - (∑ e ∈ A ∪ B, c e) = ∑ e ∈ A ∩ B, c e :=
  additive_shared_cost_saving _ _ _ _ (Finset.sum_union_inter (s₁ := A) (s₂ := B) (f := c)).symm

/-- C6 on real paths: `A = {0,1}`, `B = {0,2}`, every edge `1/2`. The dividend is exactly `1/16`. -/
theorem two_path_witness :
    let q : Fin 3 → ℝ := fun _ => 1 / 2
    (∏ e ∈ ({0, 1} : Finset (Fin 3)), q e) = 1 / 4 ∧
    (∏ e ∈ ({0, 1} ∪ {0, 2} : Finset (Fin 3)), q e) = 1 / 8 ∧
    (∏ e ∈ ({0, 1} ∩ {0, 2} : Finset (Fin 3)), q e) = 1 / 2 ∧
    (∏ e ∈ ({0, 1} ∪ {0, 2} : Finset (Fin 3)), q e)
      - (∏ e ∈ ({0, 1} : Finset (Fin 3)), q e) * (∏ e ∈ ({0, 2} : Finset (Fin 3)), q e) = 1 / 16 := by
  have hu : ({0, 1} ∪ {0, 2} : Finset (Fin 3)).card = 3 := by decide
  have hi : ({0, 1} ∩ {0, 2} : Finset (Fin 3)).card = 1 := by decide
  have ha : ({0, 1} : Finset (Fin 3)).card = 2 := by decide
  have hb : ({0, 2} : Finset (Fin 3)).card = 2 := by decide
  simp only [Finset.prod_const, hu, hi, ha, hb]
  norm_num

end Viridis.HDFM.CorridorOverlapDuality.Repair
