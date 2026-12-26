import Mathlib

/-!
# P29 · The Standing Ledger: economic gain never covers an ecological shortfall

This module extends the sealed `P29.LikeForLikeCover`. It does not restate that statement's five
parts. The ledger model is the same, with two changes:

* each account carries a `kind` code (`0` ecological, any other code economic);
* a cover is accepted only if, in addition to the like-for-like conditions of
  `P29.LikeForLikeCover`, the kind condition `d.kind ≠ 0 ∨ s.kind = 0` holds. In words, an
  ecological target may be covered only from an ecological source.

The rule is one-directional by design. Ecological gain may still answer for an economic
shortfall under the other conditions. Economic gain may answer for an economic shortfall.
Economic gain never answers for an ecological shortfall.

The definitions copy `P29.LikeForLikeCover` into this namespace. They are self-contained over
Mathlib, so the statement does not depend on the sealed module's `Acct` type. All subtraction is
truncated subtraction on `ℕ`.

`Statement` (for all `H` and `r`, a conjunction of four parts):
1. one attempt: an economic source never changes an ecological target or itself;
2. over any history: an ecological node whose every other node is economic, of a lower class, or
   in another basin keeps exactly the cover it had;
3. kind is fixed: no sequence of attempts changes any node's kind;
4. double entry still holds under the kind rule.

Kinds, classes, basins, replacement times and readings are inputs the statement does not check.
The statement certifies the bookkeeping. It does not certify that any economic reading measures
complexity, or that any economy behaves as the ledger describes. Source rule:
viridis-eco-funding 0.4.0, rule L5 (`proofs/StandingLedger.lean`, Hart 2026, working paper).
-/

namespace ViridisStatements.P29.KindSeparatedCover

/-- A node's ledger account, as in `P29.LikeForLikeCover`, with a kind code
(`0` ecological, any other code economic). -/
structure Acct where
  w : ℕ
  x : ℕ
  base : ℕ
  cls : ℕ
  basin : ℕ
  repl : ℕ
  kind : ℕ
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

/-- When may `amt` units of `s`'s gain cover `d`'s shortfall? The first conjunct is the kind
rule: the target is economic, or the source is ecological. -/
def coverOK (H r : ℕ) (s d : Acct) (amt : ℕ) : Prop :=
  (d.kind ≠ 0 ∨ s.kind = 0) ∧ s.basin = d.basin ∧ d.cls ≤ s.cls ∧ d.repl ≤ H ∧ 0 < amt ∧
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

/-- **Proposed sealed target `P29.KindSeparatedCover`.** -/
def Statement : Prop :=
  ∀ H r : ℕ,
    -- 1. one attempt: economic gain is refused against an ecological shortfall
    (∀ (s d : Acct) (amt : ℕ),
      d.kind = 0 → s.kind ≠ 0 → applyCover H r s d amt = (s, d)) ∧
    -- 2. over any history: an ecological node whose eligible neighbours are all economic
    (∀ (ts : List (ℕ × ℕ × ℕ)) (L : Ledger) (j : ℕ),
      (L j).kind = 0 →
      (∀ i, i ≠ j → (L i).kind ≠ 0 ∨ (L i).cls < (L j).cls ∨ (L i).basin ≠ (L j).basin) →
        (attempts H r L ts j).cover = (L j).cover) ∧
    -- 3. kind is fixed
    (∀ (ts : List (ℕ × ℕ × ℕ)) (L : Ledger) (k : ℕ),
      (attempts H r L ts k).kind = (L k).kind) ∧
    -- 4. double entry over the first `n` nodes still holds
    (∀ (n : ℕ) (ts : List (ℕ × ℕ × ℕ)) (L : Ledger),
      (∀ t ∈ ts, t.1 < n ∧ t.2.1 < n) →
        sumOut (attempts H r L ts) n + sumCover L n = sumOut L n + sumCover (attempts H r L ts) n)

/-! ## Sanity checks

Accounts are written `(w, x, base, cls, basin, repl, kind)` with `cover = out = 0`. Each check
reports `(source.out, target.cover)` after one attempt with horizon `H = 50` and reserve
`r = 1000` basis points (10%). -/

/-- An account with nothing assigned and nothing covered. -/
def acct (w x base cls basin repl kind : ℕ) : Acct :=
  { w := w, x := x, base := base, cls := cls, basin := basin, repl := repl, kind := kind,
    cover := 0, out := 0 }

/-- Accepted: ecological gain covers an ecological shortfall (same class and basin). -/
example :
    (applyCover 50 1000 (acct 200 200 100 3 1 10 0) (acct 100 60 100 3 1 10 0) 40).1.out = 40 ∧
    (applyCover 50 1000 (acct 200 200 100 3 1 10 0) (acct 100 60 100 3 1 10 0) 40).2.cover = 40 := by
  decide

/-- Refused: economic gain of a higher class against an ecological shortfall. -/
example :
    (applyCover 50 1000 (acct 200 200 100 5 1 10 1) (acct 100 60 100 3 1 10 0) 40).1.out = 0 ∧
    (applyCover 50 1000 (acct 200 200 100 5 1 10 1) (acct 100 60 100 3 1 10 0) 40).2.cover = 0 := by
  decide

/-- Accepted (one-directional rule): ecological gain answers for an economic shortfall. This is
also the negative control for part 1: here the source is ecological and the target economic, so
part 1's hypothesis fails, and the attempt changes both accounts. -/
example :
    (applyCover 50 1000 (acct 200 200 100 3 1 10 0) (acct 100 60 100 3 1 10 1) 40).1.out = 40 ∧
    (applyCover 50 1000 (acct 200 200 100 3 1 10 0) (acct 100 60 100 3 1 10 1) 40).2.cover = 40 := by
  decide

/-- Accepted: economic gain covers an economic shortfall. -/
example :
    (applyCover 50 1000 (acct 200 200 100 3 1 10 1) (acct 100 60 100 3 1 10 1) 40).1.out = 40 ∧
    (applyCover 50 1000 (acct 200 200 100 3 1 10 1) (acct 100 60 100 3 1 10 1) 40).2.cover = 40 := by
  decide

/-- The kind code is not just `1`: any nonzero code (here `7`) is economic and is refused against
an ecological target. -/
example :
    (applyCover 50 1000 (acct 200 200 100 5 1 10 7) (acct 100 60 100 3 1 10 0) 40).2.cover = 0 := by
  decide

/-- Over a history (part 2 with `j = 1`): node 0 is economic, node 2 is ecological but in another
basin. No attempt into node 1 is accepted, while the economic node 0 still receives ecological
cover from node 1 (the rule is one-directional). Kinds stay as they were (part 3), and the totals
balance (part 4 with `n = 3`). -/
example :
    let L : Ledger := fun k =>
      if k = 0 then acct 200 60 100 3 1 10 1
      else if k = 1 then acct 200 60 100 3 1 10 0
      else acct 200 60 100 9 2 10 0
    let ts : List (ℕ × ℕ × ℕ) := [(0, 1, 40), (2, 1, 40), (1, 0, 30)]
    (attempts 50 1000 L ts 1).cover = 0 ∧
    (attempts 50 1000 L ts 0).cover = 30 ∧
    (attempts 50 1000 L ts 0).kind = 1 ∧ (attempts 50 1000 L ts 1).kind = 0 ∧
    sumOut (attempts 50 1000 L ts) 3 = 30 ∧ sumCover (attempts 50 1000 L ts) 3 = 30 := by
  decide

/-- Negative control for part 2: if node 0 is ecological rather than economic (part 2's
hypothesis fails for `j = 1`), the same first attempt is accepted and node 1's cover rises from
`0` to `40`. -/
example :
    (attempts 50 1000
      (fun k => if k = 0 then acct 200 60 100 5 1 10 0 else acct 200 60 100 3 1 10 0)
      [(0, 1, 40)] 1).cover = 40 := by
  decide

end ViridisStatements.P29.KindSeparatedCover
