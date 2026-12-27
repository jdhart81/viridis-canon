import Mathlib

/-!
# P29 · The Standing Ledger: cover is like for like, and the books balance

Model: each node of the Standing Ledger has an account with recognised level `w`, latest
reading `x`, baseline `base`, condition class `cls` (higher is better), basin id `basin`,
replacement time `repl` (periods), cover received `cover` and gain assigned out `out`. Its
recognised gain is `w - base`; a reserve of `r` basis points of the gain is held back; the rest,
less what is already assigned, is assignable. Its shortfall is `w - x`, and the part not yet
covered is its open obligation. All subtraction is truncated subtraction on `ℕ`.

A cover attempt `(i, j, amt)` moves `amt` units of node `i`'s assignable gain to node `j`'s open
obligation, and is accepted only if `i` and `j` are in the same basin, `i`'s class is at least
`j`'s, `j` is replaceable within the restoration horizon `H`, and `0 < amt` fits both the
source's assignable gain and the target's open obligation. Otherwise nothing changes.
Self-cover (`i = j`) is ignored.

`Statement` (for all `H` and `r`, a conjunction of five parts):
1. pair conservation: the units leaving the source equal the units arriving at the target;
2. no overspend and no over-cover: one attempt never pushes `out` above the gain net of
   reserve, nor `cover` above the shortfall, if they were not above before;
3. like for like over any history: a node whose every other node is of a lower class or in
   another basin keeps exactly the cover it had;
4. irreversibles over any history: a node with `H < repl` keeps exactly the cover it had;
5. double entry: over any sequence of attempts among the first `n` nodes, total `out` and
   total `cover` change by the same amount (stated additively, without subtraction).

Classes, basins, replacement times and readings are inputs the statement does not check.
"Like for like" means only "same basin and no lower class", a coarse stand-in for ecological
equivalence. The statement certifies the bookkeeping, not any site, any reading, or any
arrangement in which cover carries money. Rule and core-only proof: viridis-eco-funding
(`proofs/StandingLedger.lean`, Hart 2026, working paper).
-/

namespace ViridisStatements.P29.LikeForLikeCover

/-- A node's ledger account. -/
structure Acct where
  w : ℕ
  x : ℕ
  base : ℕ
  cls : ℕ
  basin : ℕ
  repl : ℕ
  cover : ℕ
  out : ℕ

/-- Recognised gain above baseline (truncated). -/
def gain (a : Acct) : ℕ := a.w - a.base

/-- Reserve held back: `r` basis points of the gain, rounded down. -/
def reserve (r : ℕ) (a : Acct) : ℕ := gain a * r / 10000

/-- Gain still free to assign as cover (truncated). -/
def assignable (r : ℕ) (a : Acct) : ℕ := gain a - reserve r a - a.out

/-- Standing complexity below the recognised level (truncated). -/
def shortfall (a : Acct) : ℕ := a.w - a.x

/-- Shortfall not yet covered (truncated). -/
def openOb (a : Acct) : ℕ := shortfall a - a.cover

/-- When may `amt` units of `s`'s gain cover `d`'s shortfall? -/
def coverOK (H r : ℕ) (s d : Acct) (amt : ℕ) : Prop :=
  s.basin = d.basin ∧ d.cls ≤ s.cls ∧ d.repl ≤ H ∧ 0 < amt ∧
    amt ≤ assignable r s ∧ amt ≤ openOb d

instance (H r : ℕ) (s d : Acct) (amt : ℕ) : Decidable (coverOK H r s d amt) := by
  unfold coverOK; infer_instance

/-- Apply one cover between a source and a target account, or change nothing. -/
def applyCover (H r : ℕ) (s d : Acct) (amt : ℕ) : Acct × Acct :=
  if coverOK H r s d amt then ({ s with out := s.out + amt }, { d with cover := d.cover + amt })
  else (s, d)

/-- A ledger is a total map from node index to account. -/
abbrev Ledger := ℕ → Acct

/-- Replace account `i`. -/
def upd (L : Ledger) (i : ℕ) (a : Acct) : Ledger := fun k => if k = i then a else L k

/-- One cover attempt `(source, target, amount)`. Self-cover is ignored. -/
def attempt (H r : ℕ) (L : Ledger) (t : ℕ × ℕ × ℕ) : Ledger :=
  if t.1 = t.2.1 then L
  else
    let p := applyCover H r (L t.1) (L t.2.1) t.2.2
    upd (upd L t.1 p.1) t.2.1 p.2

/-- A sequence of cover attempts, applied in order. -/
def attempts (H r : ℕ) (L : Ledger) (ts : List (ℕ × ℕ × ℕ)) : Ledger :=
  ts.foldl (attempt H r) L

/-- Total gain assigned out by nodes `0, …, n - 1`. -/
def sumOut (L : Ledger) (n : ℕ) : ℕ := ∑ k ∈ Finset.range n, (L k).out

/-- Total cover applied to nodes `0, …, n - 1`. -/
def sumCover (L : Ledger) (n : ℕ) : ℕ := ∑ k ∈ Finset.range n, (L k).cover

/-- **Proposed sealed target `P29.LikeForLikeCover`.** -/
def Statement : Prop :=
  ∀ H r : ℕ,
    -- 1. pair conservation
    (∀ (s d : Acct) (amt : ℕ),
      (applyCover H r s d amt).1.out + d.cover = s.out + (applyCover H r s d amt).2.cover) ∧
    -- 2. no overspend and no over-cover
    (∀ (s d : Acct) (amt : ℕ),
      (s.out ≤ gain s - reserve r s → (applyCover H r s d amt).1.out ≤ gain s - reserve r s) ∧
      (d.cover ≤ shortfall d → (applyCover H r s d amt).2.cover ≤ shortfall d)) ∧
    -- 3. like for like, over any history
    (∀ (ts : List (ℕ × ℕ × ℕ)) (L : Ledger) (j : ℕ),
      (∀ i, i ≠ j → (L i).cls < (L j).cls ∨ (L i).basin ≠ (L j).basin) →
        (attempts H r L ts j).cover = (L j).cover) ∧
    -- 4. irreversibles, over any history
    (∀ (ts : List (ℕ × ℕ × ℕ)) (L : Ledger) (j : ℕ),
      H < (L j).repl → (attempts H r L ts j).cover = (L j).cover) ∧
    -- 5. double entry over the first `n` nodes
    (∀ (n : ℕ) (ts : List (ℕ × ℕ × ℕ)) (L : Ledger),
      (∀ t ∈ ts, t.1 < n ∧ t.2.1 < n) →
        sumOut (attempts H r L ts) n + sumCover L n = sumOut L n + sumCover (attempts H r L ts) n)

/-! ## Sanity checks

Accounts are written `(w, x, base, cls, basin, repl)` with `cover = out = 0`; each check reports
`(source.out, target.cover)` after one attempt with horizon `H = 50` and reserve `r = 1000`
basis points (10%), so a source with gain 100 has assignable gain 90. -/

/-- An account with nothing assigned and nothing covered. -/
def acct (w x base cls basin repl : ℕ) : Acct :=
  { w := w, x := x, base := base, cls := cls, basin := basin, repl := repl, cover := 0, out := 0 }

/-- Accepted: same class, same basin, replaceable, `40` within both limits. -/
example : (applyCover 50 1000 (acct 200 200 100 3 1 10) (acct 100 60 100 3 1 10) 40).1.out = 40 ∧
    (applyCover 50 1000 (acct 200 200 100 3 1 10) (acct 100 60 100 3 1 10) 40).2.cover = 40 := by
  decide

/-- Refused: a class-2 source cannot cover a class-5 target. -/
example : (applyCover 50 1000 (acct 200 200 100 2 1 10) (acct 100 60 100 5 1 10) 40).1.out = 0 ∧
    (applyCover 50 1000 (acct 200 200 100 2 1 10) (acct 100 60 100 5 1 10) 40).2.cover = 0 := by
  decide

/-- Refused: the source is in another basin. -/
example : (applyCover 50 1000 (acct 200 200 100 3 2 10) (acct 100 60 100 3 1 10) 40).1.out = 0 ∧
    (applyCover 50 1000 (acct 200 200 100 3 2 10) (acct 100 60 100 3 1 10) 40).2.cover = 0 := by
  decide

/-- Refused: the target's replacement time `300` exceeds the horizon `50`. -/
example : (applyCover 50 1000 (acct 200 200 100 3 1 10) (acct 100 60 100 3 1 300) 40).1.out = 0 ∧
    (applyCover 50 1000 (acct 200 200 100 3 1 10) (acct 100 60 100 3 1 300) 40).2.cover = 0 := by
  decide

/-- Refused: `91` exceeds the assignable gain `90` (the target's open obligation is `200`). -/
example : assignable 1000 (acct 200 200 100 3 1 10) = 90 ∧
    openOb (acct 300 100 100 3 1 10) = 200 ∧
    (applyCover 50 1000 (acct 200 200 100 3 1 10) (acct 300 100 100 3 1 10) 91).1.out = 0 ∧
    (applyCover 50 1000 (acct 200 200 100 3 1 10) (acct 300 100 100 3 1 10) 91).2.cover = 0 := by
  decide

/-- Refused: `41` exceeds the open obligation `40`. -/
example : openOb (acct 100 60 100 3 1 10) = 40 ∧
    (applyCover 50 1000 (acct 200 200 100 3 1 10) (acct 100 60 100 3 1 10) 41).1.out = 0 ∧
    (applyCover 50 1000 (acct 200 200 100 3 1 10) (acct 100 60 100 3 1 10) 41).2.cover = 0 := by
  decide

/-- Negative control for part 3: in a two-node ledger where node 0 has the same class and basin
as node 1 (so part 3's hypothesis fails for `j = 1`), one attempt changes node 1's cover from
`0` to `40`; the totals still balance (part 5 with `n = 2`). -/
example :
    (attempts 50 1000 (fun k => if k = 0 then acct 200 200 100 3 1 10 else acct 100 60 100 3 1 10)
      [(0, 1, 40)] 1).cover = 40 ∧
    sumOut (attempts 50 1000
      (fun k => if k = 0 then acct 200 200 100 3 1 10 else acct 100 60 100 3 1 10)
      [(0, 1, 40)]) 2 = 40 ∧
    sumCover (attempts 50 1000
      (fun k => if k = 0 then acct 200 200 100 3 1 10 else acct 100 60 100 3 1 10)
      [(0, 1, 40)]) 2 = 40 := by
  decide

/-- Self-cover is ignored. -/
example :
    (attempts 50 1000 (fun _ => acct 200 60 100 3 1 10) [(0, 0, 40)] 0).cover = 0 := by
  decide

end ViridisStatements.P29.LikeForLikeCover
