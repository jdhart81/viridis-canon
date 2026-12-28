import Mathlib

/-!
# P29 · The Standing Ledger: only gain that persists is recognised

Model: one node of the Standing Ledger (a woodland, a wetland, a farm) is read once per period.
It keeps a high-water mark `h`, a recognised level `w`, its latest effective reading `x` and a
window `win` of its last `V + 1` effective readings, newest first. A period with no reading
(`none`) counts as a reading of `min x w`, so a missing period never shows a level above the
recognised one. With a ceiling `cap = some c`, a reading is clipped to `h + c`. The recognised
level rises to the window minimum only when the window is full (`V + 1` readings, spanning `V`
periods).

`Statement` (a conjunction of five parts):
1. bounds: after any history from baseline `b`, `b ≤ w ≤ h`;
2. no gain below the baseline: if no reading exceeds `b`, then `w = b` and `h = b`, whatever
   the path (drawing a node down and restoring it earns nothing);
3. persistence: if one period raises `w`, the new window is full and every reading in it is at
   or above the new `w`;
4. completeness: whenever the window is full, its minimum is recognised (`listMin win ≤ w`);
5. ceiling: with a ceiling `c` per period, `h ≤ b + t * c` after `t` periods.

All quantities are natural numbers (whole complexity units). Readings, baselines, `V` and the
ceiling are inputs the statement takes as given and does not check. The statement is about the
recursion only: it makes no claim that any reading is true, about any ecosystem, or about any
measure of complexity. The rule and a core-only proof are from viridis-eco-funding
(`proofs/StandingLedger.lean`, Hart 2026, working paper).
-/

namespace ViridisStatements.P29.StandingRatchet

/-- State of one node: high-water mark `h`, recognised level `w`, latest effective reading `x`,
and the window `win` of the most recent effective readings, newest first. -/
structure Node where
  h : ℕ
  w : ℕ
  x : ℕ
  win : List ℕ

/-- Minimum of a list; `0` for the empty list (a window is never empty after a step). -/
def listMin : List ℕ → ℕ
  | [] => 0
  | [a] => a
  | a :: b :: t => min a (listMin (b :: t))

/-- A node starts at its baseline `b`, which is recognised from the outset. -/
def init (b : ℕ) : Node := { h := b, w := b, x := b, win := [b] }

/-- Effective reading. With no reading, `min x w` (nothing above the recognised level counts as
observed); a reading `v` is clipped to `h + c` under a ceiling `some c`. -/
def effReading (n : Node) (cap r : Option ℕ) : ℕ :=
  match r, cap with
  | none, _ => min n.x n.w
  | some v, none => v
  | some v, some c => min v (n.h + c)

/-- One period. `V` is the number of periods a level must persist before it is recognised. -/
def step (V : ℕ) (cap : Option ℕ) (n : Node) (r : Option ℕ) : Node :=
  let x' := effReading n cap r
  let win' := (x' :: n.win).take (V + 1)
  { h := max n.h x'
    w := if win'.length = V + 1 then max n.w (listMin win') else n.w
    x := x'
    win := win' }

/-- A whole history of readings (oldest first) from baseline `b`. -/
def run (V : ℕ) (cap : Option ℕ) (b : ℕ) (rs : List (Option ℕ)) : Node :=
  rs.foldl (step V cap) (init b)

/-- **Proposed sealed target `P29.StandingRatchet`.** -/
def Statement : Prop :=
  -- 1. bounds: the baseline stays recognised and `w` never exceeds the high-water mark
  (∀ (V : ℕ) (cap : Option ℕ) (b : ℕ) (rs : List (Option ℕ)),
    b ≤ (run V cap b rs).w ∧ (run V cap b rs).w ≤ (run V cap b rs).h) ∧
  -- 2. no gain below the baseline: degrade-then-restore earns nothing
  (∀ (V : ℕ) (cap : Option ℕ) (b : ℕ) (rs : List (Option ℕ)),
    (∀ v : ℕ, some v ∈ rs → v ≤ b) →
      (run V cap b rs).w = b ∧ (run V cap b rs).h = b) ∧
  -- 3. persistence: a rise in `w` needs a full window standing at or above the new level
  (∀ (V : ℕ) (cap : Option ℕ) (n : Node) (r : Option ℕ),
    n.w < (step V cap n r).w →
      (step V cap n r).win.length = V + 1 ∧ ∀ y ∈ (step V cap n r).win, (step V cap n r).w ≤ y) ∧
  -- 4. completeness: a full window's minimum is always recognised
  (∀ (V : ℕ) (cap : Option ℕ) (n : Node) (r : Option ℕ),
    (step V cap n r).win.length = V + 1 → listMin (step V cap n r).win ≤ (step V cap n r).w) ∧
  -- 5. ceiling: with at most `c` gain per period, `h ≤ b + t * c` after `t` periods
  (∀ (V c b : ℕ) (rs : List (Option ℕ)),
    (run V (some c) b rs).h ≤ b + rs.length * c)

/-! ## Sanity checks (as `(h, w, x)` of the run) -/

/-- Steady growth, `V = 2`: gain is recognised once it has persisted. -/
example : (run 2 none 100 [some 110, some 120, some 130, some 130, some 130]).h = 130 ∧
    (run 2 none 100 [some 110, some 120, some 130, some 130, some 130]).w = 130 ∧
    (run 2 none 100 [some 110, some 120, some 130, some 130, some 130]).x = 130 := by
  decide

/-- Degrade then restore, `V = 1`: nothing is earned. -/
example : (run 1 none 100 [some 40, some 70, some 100, some 100, some 100]).h = 100 ∧
    (run 1 none 100 [some 40, some 70, some 100, some 100, some 100]).w = 100 ∧
    (run 1 none 100 [some 40, some 70, some 100, some 100, some 100]).x = 100 := by
  decide

/-- A spike that does not persist, `V = 2`: the high-water mark records it, `w` does not. -/
example : (run 2 none 100 [some 150, some 100, some 100, some 100]).h = 150 ∧
    (run 2 none 100 [some 150, some 100, some 100, some 100]).w = 100 ∧
    (run 2 none 100 [some 150, some 100, some 100, some 100]).x = 100 := by
  decide

/-- Ceiling of `10` per period, `V = 1`: readings of `500` are clipped to `h + 10`. -/
example : (run 1 (some 10) 100 [some 500, some 500, some 500]).h = 130 ∧
    (run 1 (some 10) 100 [some 500, some 500, some 500]).w = 120 ∧
    (run 1 (some 10) 100 [some 500, some 500, some 500]).x = 130 := by
  decide

/-- Missing readings do not vest, `V = 1`. -/
example : (run 1 none 100 [some 120, none, none, some 120, some 120]).h = 120 ∧
    (run 1 none 100 [some 120, none, none, some 120, some 120]).w = 120 ∧
    (run 1 none 100 [some 120, none, none, some 120, some 120]).x = 120 := by
  decide

/-- Missing readings do not vest: after `120, none` with `V = 1` nothing above `100` is yet
recognised, since the empty period reads as `min 120 100 = 100`. -/
example : (run 1 none 100 [some 120, none]).w = 100 ∧ (run 1 none 100 [some 120, none]).x = 100 := by
  decide

/-- Negative control for part 2: without its hypothesis (readings above the baseline), a gain
that persists is recognised, `V = 1`, `b = 100`, readings `120, 120` give `w = 120`. -/
example : (run 1 none 100 [some 120, some 120]).w = 120 ∧ (run 1 none 100 [some 120, some 120]).w ≠ 100 := by
  decide

/-- `listMin` on small lists. -/
example : listMin [] = 0 ∧ listMin [7] = 7 ∧ listMin [5, 3, 9] = 3 := by
  decide

end ViridisStatements.P29.StandingRatchet
