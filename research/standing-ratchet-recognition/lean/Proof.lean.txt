import Mathlib
import ViridisStatements.P29.StandingRatchet

namespace Candidate

open ViridisStatements.P29.StandingRatchet

/-- The minimum of a list is at most each of its members. -/
theorem listMin_le_of_mem : ∀ (l : List ℕ) (y : ℕ), y ∈ l → listMin l ≤ y := by
  intro l
  induction l with
  | nil => intro y hy; cases hy
  | cons a t ih =>
    intro y hy
    cases t with
    | nil =>
      simp at hy; subst hy; simp [listMin]
    | cons b t =>
      simp only [listMin]
      rcases List.mem_cons.mp hy with h | h
      · subst h; exact min_le_left _ _
      · exact le_trans (min_le_right _ _) (ih y h)

/-- The window minimum never exceeds the newest reading. -/
theorem winMin_le_x (V x : ℕ) (l : List ℕ) :
    listMin ((x :: l).take (V + 1)) ≤ x :=
  listMin_le_of_mem _ x (by simp [List.take_succ_cons])

theorem step_h (V : ℕ) (cap : Option ℕ) (n : Node) (r : Option ℕ) :
    (step V cap n r).h = max n.h (effReading n cap r) := rfl

theorem step_x (V : ℕ) (cap : Option ℕ) (n : Node) (r : Option ℕ) :
    (step V cap n r).x = effReading n cap r := rfl

theorem step_win (V : ℕ) (cap : Option ℕ) (n : Node) (r : Option ℕ) :
    (step V cap n r).win = (effReading n cap r :: n.win).take (V + 1) := rfl

theorem step_w (V : ℕ) (cap : Option ℕ) (n : Node) (r : Option ℕ) :
    (step V cap n r).w =
      if ((effReading n cap r :: n.win).take (V + 1)).length = V + 1 then
        max n.w (listMin ((effReading n cap r :: n.win).take (V + 1))) else n.w := rfl

/-- The recognised level never falls. -/
theorem step_w_mono (V : ℕ) (cap : Option ℕ) (n : Node) (r : Option ℕ) :
    n.w ≤ (step V cap n r).w := by
  rw [step_w]; split_ifs <;> omega

/-- The recognised level after a step is at most `max w x'`. -/
theorem step_backed (V : ℕ) (cap : Option ℕ) (n : Node) (r : Option ℕ) :
    (step V cap n r).w ≤ max n.w (effReading n cap r) := by
  have := winMin_le_x V (effReading n cap r) n.win
  rw [step_w]; split_ifs <;> omega

/-- The node invariant `w ≤ h` is preserved by a step. -/
theorem step_ok (V : ℕ) (cap : Option ℕ) (n : Node) (r : Option ℕ) (hn : n.w ≤ n.h) :
    (step V cap n r).w ≤ (step V cap n r).h := by
  have := step_backed V cap n r
  rw [step_h]; omega

theorem run_aux (V : ℕ) (cap : Option ℕ) (rs : List (Option ℕ)) :
    ∀ n : Node, n.w ≤ n.h →
      (rs.foldl (step V cap) n).w ≤ (rs.foldl (step V cap) n).h ∧
        n.w ≤ (rs.foldl (step V cap) n).w := by
  induction rs with
  | nil => intro n hn; exact ⟨hn, le_rfl⟩
  | cons r rs ih =>
    intro n hn
    obtain ⟨a, b⟩ := ih (step V cap n r) (step_ok V cap n r hn)
    exact ⟨a, le_trans (step_w_mono V cap n r) b⟩

theorem part1 (V : ℕ) (cap : Option ℕ) (b : ℕ) (rs : List (Option ℕ)) :
    b ≤ (run V cap b rs).w ∧ (run V cap b rs).w ≤ (run V cap b rs).h := by
  obtain ⟨a, c⟩ := run_aux V cap rs (init b) (by simp [init])
  exact ⟨by simpa [init] using c, a⟩

theorem part2 (V : ℕ) (cap : Option ℕ) (b : ℕ) (rs : List (Option ℕ))
    (hrs : ∀ v : ℕ, some v ∈ rs → v ≤ b) :
    (run V cap b rs).w = b ∧ (run V cap b rs).h = b := by
  suffices h : ∀ n : Node, n.w = b → n.h = b → n.x ≤ b →
      (rs.foldl (step V cap) n).w = b ∧ (rs.foldl (step V cap) n).h = b by
    exact h (init b) rfl rfl le_rfl
  induction rs with
  | nil => intro n hw hh _; exact ⟨hw, hh⟩
  | cons r rs ih =>
    intro n hw hh hx
    have hrs' : ∀ v, some v ∈ rs → v ≤ b := fun v hv => hrs v (List.mem_cons_of_mem _ hv)
    have hxe : effReading n cap r ≤ b := by
      cases r with
      | none => simp only [effReading]; omega
      | some v =>
        have hv : v ≤ b := hrs v List.mem_cons_self
        cases cap with
        | none => simpa [effReading] using hv
        | some c => simp only [effReading]; omega
    have hmin := winMin_le_x V (effReading n cap r) n.win
    apply ih hrs' (step V cap n r)
    · rw [step_w]; split_ifs <;> omega
    · rw [step_h]; omega
    · rw [step_x]; exact hxe

theorem part3 (V : ℕ) (cap : Option ℕ) (n : Node) (r : Option ℕ)
    (hrise : n.w < (step V cap n r).w) :
    (step V cap n r).win.length = V + 1 ∧ ∀ y ∈ (step V cap n r).win, (step V cap n r).w ≤ y := by
  rw [step_w] at hrise
  split_ifs at hrise with hlen
  · refine ⟨by rw [step_win]; exact hlen, ?_⟩
    intro y hy
    rw [step_win] at hy
    rw [step_w, if_pos hlen]
    have := listMin_le_of_mem _ y hy
    omega
  · omega

theorem part4 (V : ℕ) (cap : Option ℕ) (n : Node) (r : Option ℕ)
    (hlen : (step V cap n r).win.length = V + 1) :
    listMin (step V cap n r).win ≤ (step V cap n r).w := by
  rw [step_win] at hlen ⊢
  rw [step_w, if_pos hlen]
  exact le_max_right _ _

theorem step_ceiling (V c : ℕ) (n : Node) (r : Option ℕ) (hn : n.w ≤ n.h) :
    (step V (some c) n r).h ≤ n.h + c := by
  rw [step_h]
  cases r with
  | none => simp only [effReading]; omega
  | some v => simp only [effReading]; omega

theorem part5 (V c b : ℕ) (rs : List (Option ℕ)) :
    (run V (some c) b rs).h ≤ b + rs.length * c := by
  suffices h : ∀ n : Node, n.w ≤ n.h →
      (rs.foldl (step V (some c)) n).h ≤ n.h + rs.length * c by
    simpa [init, run] using h (init b) (by simp [init])
  induction rs with
  | nil => intro n _; simp
  | cons r rs ih =>
    intro n hn
    have h2 := step_ceiling V c n r hn
    have h3 := ih (step V (some c) n r) (step_ok V (some c) n r hn)
    simp only [List.foldl, List.length_cons]
    have : (rs.length + 1) * c = rs.length * c + c := by rw [Nat.add_mul, one_mul]
    omega

theorem main : ViridisStatements.P29.StandingRatchet.Statement :=
  ⟨part1, part2, part3, part4, part5⟩

end Candidate
