import Mathlib
import ViridisStatements.P13.CommonsDilemma

namespace Candidate

open ViridisStatements.P13.CommonsDilemma

/-- Raising player `i`'s contribution by `d`, others fixed, raises the total by exactly `d`. -/
lemma sum_eq_add {n : ℕ} (x y : Fin n → ℝ) (i : Fin n) (d : ℝ)
    (hyi : y i = x i + d) (hy : ∀ j, j ≠ i → y j = x j) :
    ∑ j, y j = ∑ j, x j + d := by
  rw [← Finset.add_sum_erase _ _ (Finset.mem_univ i),
    ← Finset.add_sum_erase _ _ (Finset.mem_univ i)]
  rw [Finset.sum_congr rfl (fun j hj => hy j (Finset.ne_of_mem_erase hj)), hyi]
  ring

/-- Unit loss, as an identity: it needs no feasibility or sign hypotheses. -/
lemma unit_loss {n : ℕ} (r e : ℝ) (x y : Fin n → ℝ) (i : Fin n) (d : ℝ)
    (hyi : y i = x i + d) (hy : ∀ j, j ≠ i → y j = x j) :
    payoff r e y i = payoff r e x i - d * (1 - r / n) := by
  unfold payoff
  rw [sum_eq_add x y i d hyi hy, hyi]
  ring

/-- Per-unit private return `r / n` is below one when `r < n`. -/
lemma mpcr_lt_one {n : ℕ} {r : ℝ} (hn : 2 ≤ n) (hrn : r < n) : r / n < 1 := by
  have hpos : (0 : ℝ) < n := by
    have : (2 : ℝ) ≤ n := by exact_mod_cast hn
    linarith
  rw [div_lt_one hpos]
  exact hrn

theorem main : ViridisStatements.P13.CommonsDilemma.Statement := by
  intro n r e hn hr hrn he
  have hpos : (0 : ℝ) < n := by
    have : (2 : ℝ) ≤ n := by exact_mod_cast hn
    linarith
  have hlt := mpcr_lt_one hn hrn
  refine ⟨?_, ?_, ?_, ?_, ?_⟩
  · intro x y i d _ _ hyi hy
    exact unit_loss r e x y i d hyi hy
  · intro x i _ hxi
    -- `x` is the update of `x' := update x i 0` at `i` by `d = x i`
    have h := unit_loss r e (Function.update x i 0) x i (x i)
      (by simp) (fun j hj => by simp [Function.update_of_ne hj])
    rw [h]
    have : 0 < x i * (1 - r / n) := mul_pos hxi (by linarith)
    linarith
  · intro i
    unfold payoff
    simp only [Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul]
    field_simp
    ring
  · intro i
    simp [payoff]
  · nlinarith

end Candidate
