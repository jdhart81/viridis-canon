import certificates.«Run-125».VERIFICATION_CANDIDATE_V2

/-! Supplement for outside report #160 (Agwstin) on Run-125: the two conclusions the certified
witnesses dropped. -/

namespace Viridis.Run125.PaperFormalization.Repair
open Matrix

/-- C5: for `C = diag(2,1)` the top eigenprojector minimises the mean cost among rank-one
orthogonal projectors. -/
theorem mean_cost_witness (P : Matrix (Fin 2) (Fin 2) ℝ) (hP : IsOrthProjector P)
    (hr : P.rank = 1) :
    meanCostTau (4.5 : ℝ) ((1 : Matrix (Fin 2) (Fin 2) ℝ) * topIndicator 2 1 *
        (1 : Matrix (Fin 2) (Fin 2) ℝ)ᵀ) (Matrix.diagonal lam₂)
      ≤ meanCostTau (4.5 : ℝ) P (Matrix.diagonal lam₂) :=
  ((top_subspace_mean_cost (m := 2) (r := 1) (U := 1) (by norm_num) (by simp) lam₂_antitone
    (by simp) (κ := (4.5 : ℝ)) (by norm_num)).2.2.2.2 P hP hr).2

/-- C4: under dissipation budget `B = 2`, every schedule within budget respects the deadline bound. -/
theorem deadline_witness (u : Fin 2 → ℝ) (τ : ℝ) (hτ : 0 < τ)
    (h : channelCost (4.5 : ℝ) P₂ u τ ≤ 2) : deadlineBound (4.5 : ℝ) P₂ 2 u ≤ τ :=
  (worstcase_deadline P₂_isOrthProjector (κ := (4.5 : ℝ)) (by norm_num) P₂_rank (by norm_num)
    (B := 2) (by norm_num)).1 u τ hτ h

end Viridis.Run125.PaperFormalization.Repair
