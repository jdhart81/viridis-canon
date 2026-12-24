import certificates.«Run-120».VERIFICATION_CANDIDATE_V4

/-! Repair for outside report #163 (Agwstin) on Run-120: the lattice form of supermodularity that a
docstring mentioned but no theorem proved. -/

namespace Viridis.Run120.Repair
open Finset
variable {ι κ : Type*} [DecidableEq ι]

theorem block_marginals {p : ι → ℝ} (hp0 : ∀ i, 0 < p i) (hp1 : ∀ i, p i ≤ 1)
    {F : Finset κ} {C : κ → Finset ι} {w : κ → ℝ} (hw : ∀ c ∈ F, 0 ≤ w c)
    {A B : Finset ι} (hAB : A ⊆ B) (D : Finset ι) (hD : Disjoint D B) :
    portfolioValue p F C w (D ∪ A) - portfolioValue p F C w A
      ≤ portfolioValue p F C w (D ∪ B) - portfolioValue p F C w B := by
  induction D using Finset.induction_on with
  | empty => simp
  | insert i D hi ih =>
    rw [Finset.disjoint_insert_left] at hD
    have h1 := ih hD.2
    have h2 := conjunctive_portfolio_increasing_marginals (C := C) hp0 hp1 hw
      (S := D ∪ A) (T := D ∪ B) (i := i) (Finset.union_subset_union_right hAB)
      (by simp [hi, hD.1])
    rw [Finset.insert_union, Finset.insert_union]
    linarith

/-- `F(S) + F(T) ≤ F(S ∪ T) + F(S ∩ T)` for every pair of audit sets. -/
theorem portfolio_lattice_supermodular {p : ι → ℝ} (hp0 : ∀ i, 0 < p i) (hp1 : ∀ i, p i ≤ 1)
    {F : Finset κ} {C : κ → Finset ι} {w : κ → ℝ} (hw : ∀ c ∈ F, 0 ≤ w c) (S T : Finset ι) :
    portfolioValue p F C w S + portfolioValue p F C w T
      ≤ portfolioValue p F C w (S ∪ T) + portfolioValue p F C w (S ∩ T) := by
  have h := block_marginals (C := C) hp0 hp1 hw (Finset.inter_subset_left (s₁ := S) (s₂ := T)) (T \ S)
    Finset.sdiff_disjoint
  have e1 : T \ S ∪ S ∩ T = T := by ext x; simp; tauto
  have e2 : T \ S ∪ S = S ∪ T := by ext x; simp; tauto
  rw [e1, e2] at h
  linarith

end Viridis.Run120.Repair
