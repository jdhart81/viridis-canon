import certificates.«Run-124».VERIFICATION_CANDIDATE_V6

/-! Repairs for outside report #162 (Agwstin) on Run-124: the two-terminal connectivity section that
the file's own comments promised and did not contain, a budget witness that stays inside `[0, 1]`,
and a series/parallel witness with a residual edge that can fail. -/

namespace Viridis.Run124.PaperFormalization.Repair
open Finset Classical

variable {ι V : Type*}

/-- Undirected step along a working edge; `ends e` are the endpoints of edge `e`. -/
def Step (ends : ι → V × V) (ω : ι → Bool) (u v : V) : Prop :=
  ∃ e, ω e = true ∧ (ends e = (u, v) ∨ ends e = (v, u))

/-- Two-terminal structure function: `s` and `t` are joined by working edges. -/
noncomputable def connected (ends : ι → V × V) (s t : V) (ω : ι → Bool) : Bool :=
  decide (Relation.ReflTransGen (Step ends ω) s t)

theorem connected_monotone (ends : ι → V × V) (s t : V) : Monotone (connected ends s t) := by
  intro ω ω' h
  rw [Bool.le_iff_imp]
  intro hc
  have hc := of_decide_eq_true hc
  refine decide_eq_true (hc.mono ?_)
  rintro u v ⟨e, he, hends⟩
  exact ⟨e, Bool.le_iff_imp.mp (h e) he, hends⟩

/-- C1 for actual `s`-`t` reliability of any finite network. -/
theorem two_terminal_derivative [Fintype ι] [DecidableEq ι] (ends : ι → V × V) (s t : V)
    (p : ι → ℝ) (e : ι) :
    HasDerivAt (fun x : ℝ => reliability (connected ends s t) (Function.update p e x))
      (pivotalProb (connected ends s t) p e) (p e) :=
  (reliability_derivative_eq_pivotal_probability _ (connected_monotone ends s t) p e).2

/-- C3 with budget `1/4`: the upgraded probabilities stay in `[0, 1]`, and the upgrade attains the
maximum gain `1/12`. -/
theorem budget_witness :
    ∃ d : Fin 2 → ℝ, (∀ f, 0 ≤ d f ∧ 0 ≤ pEx f + d f ∧ pEx f + d f ≤ 1) ∧
      ∑ f, cEx f * d f ≤ 1 / 4 ∧ firstOrderGain series2 pEx d = 1 / 12 ∧
      IsGreatest (feasibleGains series2 pEx cEx (1 / 4)) (1 / 12) := by
  refine ⟨![1 / 4, 0], ?_, ?_, ?_, ?_⟩
  · intro f; fin_cases f <;> norm_num [pEx]
  · simp [Fin.sum_univ_two, cEx]
  · rw [firstOrderGain, Fin.sum_univ_two, pivotalProb_series2_pEx_zero]; norm_num
  · have h := local_linear_budget_gain_le_best_ratio series2 pEx pEx_mem_Icc cEx cEx_pos (1 / 4)
      (by norm_num)
    rw [bestRatio_series2_pEx] at h
    norm_num at h ⊢
    exact h

/-- C4 with a third edge as the residual structure, itself working with probability `1/2`. -/
theorem residual_edge_witness :
    0 < mixedDifference (fun ω : Fin 3 → Bool => ω 0 && ω 1 && ω 2) (fun _ => 1 / 2) 0 1 ∧
    mixedDifference (fun ω : Fin 3 → Bool => (ω 0 || ω 1) && ω 2) (fun _ => 1 / 2) 0 1 < 0 :=
  series_parallel_mixed_difference_signs 0 1 (by decide) (fun ω => ω 2)
    (fun ω b => Function.update_of_ne (by decide) b ω)
    (fun ω b => Function.update_of_ne (by decide) b ω)
    (fun _ => 1 / 2) (fun _ => by norm_num) (fun _ => true) rfl _ _ (fun _ => rfl) (fun _ => rfl)

end Viridis.Run124.PaperFormalization.Repair
