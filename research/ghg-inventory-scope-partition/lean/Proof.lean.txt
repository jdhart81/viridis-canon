import Mathlib
import ViridisStatements.P10.InventoryPartition

namespace Candidate

open ViridisStatements.P10.InventoryPartition

/-- Scope partition: the total splits into the three scope totals. -/
theorem scope_partition {ι : Type} [DecidableEq ι] (s : Finset ι) (a f : ι → ℝ)
    (scope : ι → Fin 3) :
    total s a f = ∑ j : Fin 3, total (s.filter (fun i => scope i = j)) a f := by
  unfold total
  exact (Finset.sum_fiberwise_of_maps_to (s := s) (t := Finset.univ) (g := scope)
    (fun _ _ => Finset.mem_univ _) (fun i => a i * f i)).symm

/-- Additivity over disjoint activity sets. -/
theorem additivity {ι : Type} [DecidableEq ι] (s t : Finset ι) (a f : ι → ℝ)
    (h : Disjoint s t) : total (s ∪ t) a f = total s a f + total t a f := by
  unfold total
  exact Finset.sum_union h

/-- Nonnegative amounts and factors give a nonnegative total. -/
theorem nonneg {ι : Type} (s : Finset ι) (a f : ι → ℝ)
    (ha : ∀ i ∈ s, 0 ≤ a i) (hf : ∀ i ∈ s, 0 ≤ f i) : 0 ≤ total s a f := by
  unfold total
  exact Finset.sum_nonneg fun i hi => mul_nonneg (ha i hi) (hf i hi)

/-- With nonnegative amounts, the total is monotone in the factors. -/
theorem mono {ι : Type} (s : Finset ι) (a f f' : ι → ℝ)
    (ha : ∀ i ∈ s, 0 ≤ a i) (hf : ∀ i ∈ s, f i ≤ f' i) : total s a f ≤ total s a f' := by
  unfold total
  exact Finset.sum_le_sum fun i hi => mul_le_mul_of_nonneg_left (hf i hi) (ha i hi)

/-- Scaling every factor by `u` scales the total by `u`. -/
theorem scaling {ι : Type} (s : Finset ι) (a f : ι → ℝ) (u : ℝ) :
    total s a (fun i => u * f i) = u * total s a f := by
  unfold total
  rw [Finset.mul_sum]
  exact Finset.sum_congr rfl fun i _ => by ring

theorem main : ViridisStatements.P10.InventoryPartition.Statement := by
  intro ι _
  exact ⟨scope_partition, additivity, ⟨nonneg, mono⟩, scaling⟩

end Candidate
