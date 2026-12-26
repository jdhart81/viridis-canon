import Mathlib
import ViridisStatements.P29.KindSeparatedCover

namespace Candidate

open ViridisStatements.P29.KindSeparatedCover

/-- Part 1: an economic source never changes an ecological target or itself. -/
theorem econ_refused (H r : ℕ) (s d : Acct) (amt : ℕ) (hd : d.kind = 0) (hs : s.kind ≠ 0) :
    applyCover H r s d amt = (s, d) := by
  unfold applyCover
  rw [if_neg]
  rintro ⟨hk, -⟩
  rcases hk with h | h
  · exact h hd
  · exact hs h

/-- The static fields of every node survive one attempt. -/
theorem attempt_static (H r : ℕ) (L : Ledger) (t : ℕ × ℕ × ℕ) (k : ℕ) :
    (attempt H r L t k).kind = (L k).kind ∧ (attempt H r L t k).cls = (L k).cls ∧
      (attempt H r L t k).basin = (L k).basin := by
  unfold attempt
  split_ifs with h0
  · exact ⟨rfl, rfl, rfl⟩
  · simp only [upd, applyCover]
    by_cases hk2 : k = t.2.1
    · subst hk2
      split_ifs <;> simp_all
    · by_cases hk1 : k = t.1
      · subst hk1
        split_ifs <;> simp_all
      · simp [hk1, hk2]

/-- Part 3: kind is fixed over any history. -/
theorem kind_fixed (H r : ℕ) (ts : List (ℕ × ℕ × ℕ)) :
    ∀ (L : Ledger) (k : ℕ), (attempts H r L ts k).kind = (L k).kind := by
  induction ts with
  | nil => intro L k; rfl
  | cons t ts ih =>
    intro L k
    show (attempts H r (attempt H r L t) ts k).kind = (L k).kind
    rw [ih (attempt H r L t) k, (attempt_static H r L t k).1]

/-- If one attempt changes node `j`'s cover, then `j` was the target of an accepted cover
from a different node. -/
theorem attempt_cover (H r : ℕ) (L : Ledger) (t : ℕ × ℕ × ℕ) (j : ℕ)
    (hch : (attempt H r L t j).cover ≠ (L j).cover) :
    t.2.1 = j ∧ t.1 ≠ j ∧ coverOK H r (L t.1) (L j) t.2.2 := by
  unfold attempt at hch
  split_ifs at hch with h0
  · exact absurd rfl hch
  · by_cases hj : j = t.2.1
    · subst hj
      refine ⟨rfl, h0, ?_⟩
      by_contra hc
      apply hch
      simp [upd, applyCover, hc, h0]
    · exfalso
      apply hch
      by_cases hj1 : j = t.1
      · subst hj1
        simp only [upd, applyCover, if_neg hj, if_pos rfl]
        split_ifs <;> rfl
      · simp [upd, hj, hj1]

/-- Part 2: an ecological node whose other nodes are all economic, of a lower class, or in
another basin keeps its cover over any history. -/
theorem eco_isolated (H r : ℕ) (ts : List (ℕ × ℕ × ℕ)) :
    ∀ (L : Ledger) (j : ℕ), (L j).kind = 0 →
      (∀ i, i ≠ j → (L i).kind ≠ 0 ∨ (L i).cls < (L j).cls ∨ (L i).basin ≠ (L j).basin) →
        (attempts H r L ts j).cover = (L j).cover := by
  induction ts with
  | nil => intro L j _ _; rfl
  | cons t ts ih =>
    intro L j hj hL
    have hj' : (attempt H r L t j).kind = 0 := by
      rw [(attempt_static H r L t j).1]; exact hj
    have hL' : ∀ i, i ≠ j → (attempt H r L t i).kind ≠ 0 ∨
        (attempt H r L t i).cls < (attempt H r L t j).cls ∨
        (attempt H r L t i).basin ≠ (attempt H r L t j).basin := by
      intro i hi
      rw [(attempt_static H r L t i).1, (attempt_static H r L t i).2.1,
        (attempt_static H r L t i).2.2, (attempt_static H r L t j).2.1,
        (attempt_static H r L t j).2.2]
      exact hL i hi
    have h1 := ih (attempt H r L t) j hj' hL'
    show (attempts H r (attempt H r L t) ts j).cover = (L j).cover
    rw [h1]
    by_contra hne
    obtain ⟨-, hij, hc⟩ := attempt_cover H r L t j hne
    obtain ⟨hk, hb, hcl, -⟩ := hc
    rcases hL t.1 hij with h | h | h
    · rcases hk with hk | hk
      · exact hk hj
      · exact h hk
    · omega
    · exact h hb

/-- Pair conservation for one cover between two accounts. -/
theorem pair_conservation (H r : ℕ) (s d : Acct) (amt : ℕ) :
    (applyCover H r s d amt).1.out + d.cover = s.out + (applyCover H r s d amt).2.cover := by
  unfold applyCover
  split_ifs <;> simp <;> omega

/-- Replacing one account inside the range shifts any additive total by the difference. -/
theorem sum_upd (f : Acct → ℕ) (L : Ledger) (i : ℕ) (a : Acct) (n : ℕ) (hi : i < n) :
    (∑ k ∈ Finset.range n, f (upd L i a k)) + f (L i) =
      (∑ k ∈ Finset.range n, f (L k)) + f a := by
  have hm : i ∈ Finset.range n := Finset.mem_range.mpr hi
  rw [← Finset.add_sum_erase _ _ hm, ← Finset.add_sum_erase _ (fun k => f (L k)) hm]
  have hrest : (∑ k ∈ (Finset.range n).erase i, f (upd L i a k)) =
      ∑ k ∈ (Finset.range n).erase i, f (L k) := by
    apply Finset.sum_congr rfl
    intro k hk
    have : k ≠ i := Finset.ne_of_mem_erase hk
    simp [upd, this]
  rw [hrest]
  simp only [upd, if_true]
  omega

theorem attempt_double_entry (H r : ℕ) (L : Ledger) (t : ℕ × ℕ × ℕ) (n : ℕ)
    (h1 : t.1 < n) (h2 : t.2.1 < n) :
    sumOut (attempt H r L t) n + sumCover L n = sumOut L n + sumCover (attempt H r L t) n := by
  unfold attempt
  split_ifs with h0
  · rfl
  · simp only [sumOut, sumCover]
    set p := applyCover H r (L t.1) (L t.2.1) t.2.2 with hp
    have hpc := pair_conservation H r (L t.1) (L t.2.1) t.2.2
    rw [← hp] at hpc
    have hp1c : p.1.cover = (L t.1).cover := by
      rw [hp]; unfold applyCover; split_ifs <;> rfl
    have hp2o : p.2.out = (L t.2.1).out := by
      rw [hp]; unfold applyCover; split_ifs <;> rfl
    have hd : upd L t.1 p.1 t.2.1 = L t.2.1 := by
      simp [upd, Ne.symm h0]
    have o2 := sum_upd (fun a => a.out) (upd L t.1 p.1) t.2.1 p.2 n h2
    have o1 := sum_upd (fun a => a.out) L t.1 p.1 n h1
    have c2 := sum_upd (fun a => a.cover) (upd L t.1 p.1) t.2.1 p.2 n h2
    have c1 := sum_upd (fun a => a.cover) L t.1 p.1 n h1
    simp only [hd] at o2 c2
    dsimp only at o1 o2 c1 c2
    omega

/-- Part 4: double entry over the first `n` nodes. -/
theorem double_entry (H r n : ℕ) (ts : List (ℕ × ℕ × ℕ)) :
    ∀ (L : Ledger), (∀ t ∈ ts, t.1 < n ∧ t.2.1 < n) →
      sumOut (attempts H r L ts) n + sumCover L n = sumOut L n + sumCover (attempts H r L ts) n := by
  induction ts with
  | nil => intro L _; rfl
  | cons t ts ih =>
    intro L hts
    have ht := hts t List.mem_cons_self
    have hrest : ∀ u ∈ ts, u.1 < n ∧ u.2.1 < n := fun u hu => hts u (List.mem_cons_of_mem _ hu)
    have hA := ih (attempt H r L t) hrest
    have hB := attempt_double_entry H r L t n ht.1 ht.2
    show sumOut (attempts H r (attempt H r L t) ts) n + sumCover L n =
      sumOut L n + sumCover (attempts H r (attempt H r L t) ts) n
    omega

theorem main : ViridisStatements.P29.KindSeparatedCover.Statement := by
  intro H r
  refine ⟨fun s d amt hd hs => econ_refused H r s d amt hd hs,
    fun ts L j hj h => eco_isolated H r ts L j hj h,
    fun ts L k => kind_fixed H r ts L k,
    fun n ts L h => double_entry H r n ts L h⟩

end Candidate
