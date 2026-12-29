/-
Copyright (c) 2026 Justin Hart, Viridis LLC. All rights reserved.
Released under Apache 2.0 license as described in the file LICENSE.
Authors: Justin Hart
AI use: proofs drafted with Claude (Anthropic) in a session directed by the author, then checked
by the Lean kernel. An independent agent that saw only the statements reviewed them.

# Finite-Memory Intelligence Bound

A learner with a finite memory, at one temperature `T`, that reads its world without altering
it. This module proves, with no energy price per bit assumed, how fast such a learner can add
to what its memory holds about the world.

This is a new, separately named result. It does not change, prove or replace the 2025
Intelligence Bound statements in `P0_IntelligenceBound`, which keep their own labels.

## Model and definitions

* Memory `M` and world `W` are finite sets. A joint law is a function `j : M → W → ℝ`.
* An update is a stochastic matrix on the memory for each world state, `K w m m'`. The world
  state is read and not changed.
* **Learning** in a step is `learned = I(M';W) - I(M;W)` (nats): the change in the information
  the memory holds about the world that the learner's own update causes, with the world fixed.
  It counts what the memory holds, not what its history shows. What is lost when the world moves
  on between updates is not subtracted, so the total is gross learning.
* **Heat** is read off the kernel: a jump `m → m'` gives the bath `log (K w m m' / K w m' m)`
  in units of `k_B T`.
* **News** is `news = I(M';W | M)` (nats).

## Physical assumptions, by name

* **LDB (local detailed balance / microscopic reversibility).** The heat of a jump is `k_B T`
  times the log ratio of its probability to that of the reverse jump under the same kernel. This
  is the definition `heat`. It is an input from physics and is not derived here.
* **ISO (one isothermal bath).** All heat goes to surroundings at one fixed temperature `T`.
* **READ (read-only).** During an update the world state does not change (`push`).
* **REV (bidirectional support).** A jump that can happen can also happen in reverse
  (`Update.rev`), so every heat is finite.
* **STEP.** Finite state sets, discrete steps; a step is one jump under fixed conditions. A slowly
  driven operation is a sequence of steps.
* **KEEP.** Between updates the world may change in any way, even depending on the memory, as
  long as the law of the memory alone is left alone (`Run.memory_kept`).
* **BUDGET.** `P` is any number at least the mean heat given off per second. It is not the power
  supplied, and the world's own energy costs are not counted.
* For T4 only: **FRESH** (at each step the pair (reading, world) is independent of the memory,
  `FreshRun`), **SENSOR** (the update reads only the reading `Y`), and **CONTRACT** (`D` is a
  contraction coefficient of the sensor law, `IsContraction`).

None of these mentions a cost per bit, and none restates a conclusion.

## Results

* **T1** `energy_bound`: mean learning rate (bits/s) `≤ P / (k_B T ln 2) + log₂|M| / (n dt)`.
* **T2** `learned_le_news`: `learned ≤ news` in each step.
* **T3** `two_part_bound`: the mean rate is at most the smaller of the T1 and T2 limits.
* **T4** `pd_bound`: on fresh inputs, mean rate of learning about the world
  `≤ D · (P / (k_B T ln 2) + log₂|M| / (n dt))`. `fresh_inputs_needed` shows FRESH cannot be
  dropped. `isContraction_one` shows `D = 1` always qualifies. SCOPE: FRESH makes the world
  itself, not only the sensor noise, new at every step. For a world that persists and is read
  many times the `P·D` form is false (repeated noisy looks at one fixed bit can be pooled at
  zero heat); only T1 to T3 apply there. That case is checked numerically, not in Lean.
* **T5** `bsc_contraction`: for a fair bit read wrongly with probability `e`, `D = (1 - 2e)²`.
* **T6** `energy_constant_optimal`: the constant `k_B T ln 2` cannot be improved.
* **Staleness** (`stale`: the information the memory loses when the world moves on after an
  update). `total_learned_eq_stale`: total learning = total staleness + change in what the memory
  holds. `total_learned_le_stale`: so learning lasts only as long as staleness does.
  `static_world_learning_bounded`: for a world that never changes, total learning `≤ log |W|`.
  `stale_nonneg_of_autonomous`: a world that moves by itself can only erase knowledge.
  `cost_of_staying_current`: staleness rate (bits/s) `≤ P / (k_B T ln 2) + log₂|M| / (n dt)`.
  Staleness is not value: a world of pure noise makes knowledge stale as fast as a living one.

Non-vacuity: `sustained_learning_exists`, `sustained_world_learning_exists`.
Negative controls: `blank_memory_learns_free`, `reversible_support_needed`, `fresh_inputs_needed`.
Sharpness checks: `news_bound_sharp`, `bsc_zero_sharp`, `energy_constant_optimal`.
Non-vacuity with `D < 1`: `noisy_bit_learning_exists`.

## Prior work

The physics is published. The second law for a system that learns about a changing environment:
A. C. Barato, D. Hartich, U. Seifert, New J. Phys. 16, 103024 (2014), arXiv:1405.7241;
J. M. Horowitz, M. Esposito, Phys. Rev. X 4, 031015 (2014), arXiv:1402.3276. For learning in
neural networks: S. Goldt, U. Seifert, Phys. Rev. Lett. 118, 010601 (2017), arXiv:1611.09428.
Thermodynamic limits of physical intelligence: K. Takahashi, Y. Hayashi (2026),
arXiv:2602.05463. Strong subadditivity and data processing are textbook information theory. The
contraction coefficient `(1 - 2e)²` of the binary symmetric channel is due to R. Ahlswede and
P. Gács, Ann. Probab. 4, 925 (1976); its mutual-information form is in V. Anantharam, A. Gohari,
S. Kamath, C. Nair (2013), arXiv:1304.6133. What this module adds is a discrete-time,
finite-memory statement of these with a machine-checked proof. No claim of new physics is made.

The route for T1 (steps `sub_le_mul_log`, `second_law`, `learned_le_heat_add_memory`,
`total_learned_le`) follows the draft in `viridis-research`, project P33
(`DRAFT_LearningPowerBound.lean`, written 2026-12-28). P33 is not changed by this module.

## What this module does not establish

That `P` is power supplied (it is heat given off; work exchanged with the world, the controller
that switches updates, and the cost of refreshing the world are not counted); that the sum of
`learned` is knowledge held (it is gross gain, the memory never holds more than `log₂|M|` bits,
and for a static world the mean rate tends to zero); that T2 is an outside limit on data (`news`
is computed from the same update); that `(1 - 2e)²` is the least coefficient for `0 < e < 1/2`
(sharpness is shown only at `e = 0`); that any real learner, brain, computer or ecosystem fits
the model; that this kind of learning
is intelligence; that the biosphere sets `D`; anything about how an AI would treat living
systems. The 2025 Intelligence Bound remains a conjecture.

Section 12 (richness lemmas, added 2026-12-28): a world of `n` fair independent two-state parts holds
exactly `n` bits to be known (at most `n` in general) while its state count is `2 ^ n` (`rich_world_capacity`,
`states_double`); locked parts hold one bit (`locked_parts_hold_one_bit`); the ceiling rises with
power and scales as `T / T'` under cooling (`ceiling_mono_power`, `ceiling_ratio`); effective
modes lie between 1 and the number of parts (`one_le_modes`, `modes_le_card`); a memory that
fully knows a world is at least as large (`memory_must_match_world`). These are mathematics about
the model. They do not show that any real ecosystem has more independent parts, or captures more
power, when it has more species; that is an empirical question.

Section 13 (core statement, added 2026-12-29): `core_statement` gathers six proven parts (learning
at most the news read; `n` two-state parts hold at most `n` bits, exactly `n` when fair and
independent; parts gained are bits gained; an independent reading teaches nothing; an unchanged
joint law yields a finite total; a value increasing in knowledge is larger for a richer world).
Each part is elementary; an independent statement-only review (2026-12-29) found no statement
false and led to the present wording, and to `stale_can_be_negative`. Three premises it needs to say anything
about ecosystems are empirical and are NOT proven here: RICH, NOSUB, RESTORE. WANTS is a premise
about the learner. See `core_statement` for their wording.

Section 14 (foundation lemmas, added 2026-12-29): merging world states never raises what is known
(`coarse_graining_loses`); information adds over independent (memory, world) pairs of any size
(`info_prodLaw`); a memory holding `I` nats has at least `exp I` states (`memory_states_ge_exp`);
`core_conditional` states the core claim with RICH, WANTS and RESTORE as explicit hypotheses.

Toolchain: leanprover/lean4:v4.28.0
Mathlib pin: 8f9d9cff6bd728b17a24e163c9402775d9e6a365
-/

import Mathlib

set_option autoImplicit false

namespace Viridis.FiniteMemoryIntelligenceBound

open Finset Real

/-! ## 1. Definitions -/

/-- Shannon entropy (nats) of a finite mass function. -/
noncomputable def H {A : Type} [Fintype A] (p : A → ℝ) : ℝ := -∑ a, p a * log (p a)

/-- Entropy (nats) of a mass function of two variables. -/
noncomputable def H₂ {A B : Type} [Fintype A] [Fintype B] (f : A → B → ℝ) : ℝ :=
  -∑ a, ∑ b, f a b * log (f a b)

/-- Entropy (nats) of a mass function of three variables. -/
noncomputable def H₃ {A B C : Type} [Fintype A] [Fintype B] [Fintype C]
    (f : A → B → C → ℝ) : ℝ :=
  -∑ a, ∑ b, ∑ c, f a b c * log (f a b c)

/-- `p` is a probability mass function. -/
def IsPMF {A : Type} [Fintype A] (p : A → ℝ) : Prop := (∀ a, 0 ≤ p a) ∧ ∑ a, p a = 1

/-- `j a b` is a joint probability mass function. -/
def IsLaw {A B : Type} [Fintype A] [Fintype B] (j : A → B → ℝ) : Prop :=
  (∀ a b, 0 ≤ j a b) ∧ ∑ a, ∑ b, j a b = 1

/-- Law of the first variable. -/
def marg₁ {A B : Type} [Fintype B] (j : A → B → ℝ) : A → ℝ := fun a => ∑ b, j a b

/-- Law of the second variable. -/
def marg₂ {A B : Type} [Fintype A] (j : A → B → ℝ) : B → ℝ := fun b => ∑ a, j a b

/-- Mutual information (nats) of a joint law: `H(A) + H(B) - H(A,B)`. -/
noncomputable def info {A B : Type} [Fintype A] [Fintype B] (j : A → B → ℝ) : ℝ :=
  H (marg₁ j) + H (marg₂ j) - H₂ j

section Model

variable {M W : Type} [Fintype M] [Fintype W]

/-- Joint law of (memory, world) after the learner applies the kernel `K`. The world state `w` is
read and left as it was. -/
def push (K : W → M → M → ℝ) (j : M → W → ℝ) : M → W → ℝ :=
  fun m' w => ∑ m, j m w * K w m m'

/-- Mean heat given to the bath in one update, in units of `k_B T`. PHYSICAL INPUT (local detailed
balance, also called microscopic reversibility): a jump `m → m'` made while the world is in state
`w` gives the bath `log (K w m m' / K w m' m)`. -/
noncomputable def heat (K : W → M → M → ℝ) (j : M → W → ℝ) : ℝ :=
  ∑ w, ∑ m, ∑ m', j m w * K w m m' * log (K w m m' / K w m' m)

/-- Learning in one update (nats): `I(M';W) - I(M;W)`, the change in the information the memory
holds about the world that the learner's own update causes, with the world held fixed. -/
noncomputable def learned (K : W → M → M → ℝ) (j : M → W → ℝ) : ℝ := info (push K j) - info j

/-- The news an update takes in (nats): the conditional mutual information `I(M';W | M)`, written
`H(M,M') + H(M,W) - H(M,W,M') - H(M)` for the joint law `j m w * K w m m'` of `(M, W, M')`. -/
noncomputable def news (K : W → M → M → ℝ) (j : M → W → ℝ) : ℝ :=
  H₂ (fun m m' => ∑ w, j m w * K w m m') + H₂ j
    - H₃ (fun m w m' => j m w * K w m m') - H (marg₁ j)

/-- A read-only update: for each world state `w`, a stochastic matrix on the memory.
`rev` (bidirectional support): any jump that can happen can also happen in reverse, so its heat
is finite. No field mentions information, energy or a price per bit. -/
structure Update (M W : Type) [Fintype M] where
  K : W → M → M → ℝ
  nonneg : ∀ w m m', 0 ≤ K w m m'
  total : ∀ w m, ∑ m', K w m m' = 1
  rev : ∀ w m m', 0 < K w m m' → 0 < K w m' m

/-- A run. At step `t` the pair (memory, world) has joint law `j t` and the learner applies `U t`.
Then the world may change in any way, even one that depends on the memory, as long as the law of
the memory alone is left as the update made it (`memory_kept`). -/
structure Run (M W : Type) [Fintype M] [Fintype W] where
  U : ℕ → Update M W
  j : ℕ → M → W → ℝ
  law : ∀ t, IsLaw (j t)
  memory_kept : ∀ t, marg₁ (j (t + 1)) = marg₁ (push (U t).K (j t))

end Model

/-! ## 2. General lemmas -/

/-- The one analytic input: `a - b ≤ a log (a / b)` for positive `a`, `b`. -/
lemma sub_le_mul_log {a b : ℝ} (ha : 0 < a) (hb : 0 < b) : a - b ≤ a * log (a / b) := by
  have h := log_le_sub_one_of_pos (div_pos hb ha)
  have e : log (a / b) = -log (b / a) := by rw [← log_inv, inv_div]
  have h2 : a * log (b / a) ≤ a * (b / a - 1) := mul_le_mul_of_nonneg_left h ha.le
  have h3 : a * (b / a - 1) = b - a := by field_simp
  rw [e]; linarith

lemma H_nonneg {A : Type} [Fintype A] {p : A → ℝ} (hp : IsPMF p) : 0 ≤ H p := by
  unfold H
  rw [neg_nonneg]
  refine sum_nonpos fun a _ => mul_nonpos_of_nonneg_of_nonpos (hp.1 a) (log_nonpos (hp.1 a) ?_)
  rw [← hp.2]; exact single_le_sum (fun x _ => hp.1 x) (mem_univ a)

lemma H_le_log_card {A : Type} [Fintype A] [Nonempty A] {p : A → ℝ} (hp : IsPMF p) :
    H p ≤ log (Fintype.card A) := by
  obtain ⟨h0, h1⟩ := hp
  have hc : (0 : ℝ) < Fintype.card A := by exact_mod_cast Fintype.card_pos
  have hterm : ∀ a, p a - (Fintype.card A : ℝ)⁻¹ ≤ p a * log (p a) + p a * log (Fintype.card A) := by
    intro a
    rcases (h0 a).eq_or_lt with h | h
    · rw [← h]; simp only [zero_mul, add_zero, zero_sub]
      have := inv_pos.mpr hc; linarith
    · have := sub_le_mul_log h (inv_pos.mpr hc)
      rw [div_inv_eq_mul, log_mul h.ne' hc.ne'] at this
      linarith
  have hs := sum_le_sum fun a (_ : a ∈ univ) => hterm a
  rw [sum_sub_distrib, sum_add_distrib, ← sum_mul, h1, one_mul] at hs
  simp only [sum_const, card_univ, nsmul_eq_mul] at hs
  rw [mul_inv_cancel₀ hc.ne'] at hs
  unfold H; linarith

lemma marg₁_pmf {A B : Type} [Fintype A] [Fintype B] {j : A → B → ℝ} (hj : IsLaw j) :
    IsPMF (marg₁ j) :=
  ⟨fun a => sum_nonneg fun b _ => hj.1 a b, hj.2⟩

/-- **Conditional mutual information is non-negative** (strong subadditivity, finite case):
`H(A,B,C) + H(C) ≤ H(A,C) + H(B,C)` for any non-negative mass function. -/
theorem strong_subadditivity {A B C : Type} [Fintype A] [Fintype B] [Fintype C]
    (r : A → B → C → ℝ) (hr : ∀ a b c, 0 ≤ r a b c) :
    H₃ r + H (fun c => ∑ a, ∑ b, r a b c) ≤
      H₂ (fun a c => ∑ b, r a b c) + H₂ (fun b c => ∑ a, r a b c) := by
  set rac : A → C → ℝ := fun a c => ∑ b, r a b c with hrac
  set rbc : B → C → ℝ := fun b c => ∑ a, r a b c with hrbc
  set rc : C → ℝ := fun c => ∑ a, ∑ b, r a b c with hrc
  have hac0 : ∀ a c, 0 ≤ rac a c := fun a c => sum_nonneg fun b _ => hr a b c
  have hbc0 : ∀ b c, 0 ≤ rbc b c := fun b c => sum_nonneg fun a _ => hr a b c
  have hc0 : ∀ c, 0 ≤ rc c := fun c => sum_nonneg fun a _ => hac0 a c
  have hterm : ∀ a b c, r a b c - rac a c * rbc b c / rc c ≤
      r a b c * log (r a b c) - r a b c * log (rac a c) - r a b c * log (rbc b c)
        + r a b c * log (rc c) := by
    intro a b c
    rcases (hr a b c).eq_or_lt with h0 | hpos
    · rw [← h0]; simp only [zero_mul, sub_zero, add_zero, zero_sub]
      have := div_nonneg (mul_nonneg (hac0 a c) (hbc0 b c)) (hc0 c); linarith
    · have h1 : 0 < rac a c := lt_of_lt_of_le hpos
        (single_le_sum (f := fun b => r a b c) (fun x _ => hr a x c) (mem_univ b))
      have h2 : 0 < rbc b c := lt_of_lt_of_le hpos
        (single_le_sum (f := fun a => r a b c) (fun x _ => hr x b c) (mem_univ a))
      have h3 : 0 < rc c := lt_of_lt_of_le h1
        (single_le_sum (f := fun a => rac a c) (fun x _ => hac0 x c) (mem_univ a))
      have h := sub_le_mul_log hpos (div_pos (mul_pos h1 h2) h3)
      have e : log (r a b c / (rac a c * rbc b c / rc c)) =
          log (r a b c) - log (rac a c) - log (rbc b c) + log (rc c) := by
        rw [log_div hpos.ne' (div_pos (mul_pos h1 h2) h3).ne', log_div (mul_pos h1 h2).ne' h3.ne',
          log_mul h1.ne' h2.ne']; ring
      rw [e] at h
      calc _ ≤ _ := h
        _ = _ := by ring
  have hsum := sum_le_sum fun a (_ : a ∈ univ) => sum_le_sum fun b (_ : b ∈ univ) =>
    sum_le_sum fun c (_ : c ∈ univ) => hterm a b c
  -- move `c` outermost
  have swap : ∀ f : A → B → C → ℝ, ∑ a, ∑ b, ∑ c, f a b c = ∑ c, ∑ a, ∑ b, f a b c := by
    intro f
    rw [show ∑ a, ∑ b, ∑ c, f a b c = ∑ a, ∑ c, ∑ b, f a b c from
      sum_congr rfl fun a _ => sum_comm]
    exact sum_comm
  have hbc_sum : ∀ c, ∑ b, rbc b c = rc c := fun c => sum_comm
  have hz : ∑ a, ∑ b, ∑ c, (r a b c - rac a c * rbc b c / rc c) = 0 := by
    rw [swap]
    refine sum_eq_zero fun c _ => ?_
    simp only [sum_sub_distrib]
    have : ∑ a, ∑ b, rac a c * rbc b c / rc c = rc c := by
      simp_rw [← sum_div, ← mul_sum, hbc_sum, ← sum_mul]
      change rc c * rc c / rc c = rc c
      rcases (hc0 c).eq_or_lt with h | h
      · rw [← h]; simp
      · field_simp
    rw [this]; simp [hrc]
  rw [hz] at hsum
  simp only [sum_add_distrib, sum_sub_distrib] at hsum
  have e1 : ∑ a, ∑ b, ∑ c, r a b c * log (rac a c) = -H₂ rac := by
    unfold H₂; rw [neg_neg]
    refine sum_congr rfl fun a _ => ?_
    rw [sum_comm]
    refine sum_congr rfl fun c _ => ?_
    rw [← sum_mul]
  have e2 : ∑ a, ∑ b, ∑ c, r a b c * log (rbc b c) = -H₂ rbc := by
    unfold H₂; rw [neg_neg, sum_comm]
    refine sum_congr rfl fun b _ => ?_
    rw [sum_comm]
    refine sum_congr rfl fun c _ => ?_
    rw [← sum_mul]
  have e3 : ∑ a, ∑ b, ∑ c, r a b c * log (rc c) = -H rc := by
    unfold H; rw [neg_neg, swap]
    refine sum_congr rfl fun c _ => ?_
    simp_rw [← sum_mul]
    rfl
  have e0 : ∑ a, ∑ b, ∑ c, r a b c * log (r a b c) = -H₃ r := by unfold H₃; rw [neg_neg]
  rw [e0, e1, e2, e3] at hsum
  linarith

/-! ## 3. T1 · Energy -/

section Energy

variable {M W : Type} [Fintype M] [Fintype W]

omit [Fintype W] in
lemma marg₂_push (U : Update M W) (j : M → W → ℝ) : marg₂ (push U.K j) = marg₂ j := by
  funext w
  simp only [marg₂, push]
  rw [sum_comm]
  refine sum_congr rfl fun m _ => ?_
  rw [← mul_sum, U.total, mul_one]

lemma push_law (U : Update M W) {j : M → W → ℝ} (hj : IsLaw j) : IsLaw (push U.K j) := by
  refine ⟨fun m' w => sum_nonneg fun m _ => mul_nonneg (hj.1 _ _) (U.nonneg _ _ _), ?_⟩
  have h := congrArg (fun f => ∑ w, f w) (marg₂_push U j)
  simp only [marg₂] at h
  rw [sum_comm, h, sum_comm]; exact hj.2

/-- **Second law for one read-only update, derived from local detailed balance.** The heat given
off is at least the drop in the joint entropy of memory and world. -/
theorem second_law (U : Update M W) {j : M → W → ℝ} (hj : IsLaw j) :
    H₂ j - H₂ (push U.K j) ≤ heat U.K j := by
  have key : ∀ w, 0 ≤ ∑ m, ∑ m', (j m w * U.K w m m' * log (U.K w m m' / U.K w m' m)
      + j m w * U.K w m m' * log (j m w)
      - j m w * U.K w m m' * log (push U.K j m' w)) := by
    intro w
    have hterm : ∀ m m', j m w * U.K w m m' - push U.K j m' w * U.K w m' m ≤
        j m w * U.K w m m' * log (U.K w m m' / U.K w m' m)
        + j m w * U.K w m m' * log (j m w)
        - j m w * U.K w m m' * log (push U.K j m' w) := by
      intro m m'
      have hp' : 0 ≤ push U.K j m' w := (push_law U hj).1 m' w
      rcases (mul_nonneg (hj.1 m w) (U.nonneg w m m')).eq_or_lt with h0 | hpos
      · rw [← h0]; simp only [zero_mul, add_zero, sub_zero, zero_sub]
        have := mul_nonneg hp' (U.nonneg w m' m); linarith
      · have hjp : 0 < j m w := lt_of_le_of_ne (hj.1 m w)
          (fun h => by rw [← h, zero_mul] at hpos; exact lt_irrefl _ hpos)
        have hK : 0 < U.K w m m' := lt_of_le_of_ne (U.nonneg w m m')
          (fun h => by rw [← h, mul_zero] at hpos; exact lt_irrefl _ hpos)
        have hKr := U.rev w m m' hK
        have hpp : 0 < push U.K j m' w := lt_of_lt_of_le hpos
          (single_le_sum (f := fun m => j m w * U.K w m m')
            (fun x _ => mul_nonneg (hj.1 x w) (U.nonneg w x m')) (mem_univ m))
        have h := sub_le_mul_log hpos (mul_pos hpp hKr)
        have e : log (j m w * U.K w m m' / (push U.K j m' w * U.K w m' m)) =
            log (U.K w m m' / U.K w m' m) + log (j m w) - log (push U.K j m' w) := by
          rw [log_div hpos.ne' (mul_pos hpp hKr).ne', log_mul hjp.ne' hK.ne',
            log_mul hpp.ne' hKr.ne', log_div hK.ne' hKr.ne']; ring
        rw [e] at h
        calc _ ≤ _ := h
          _ = _ := by ring
    have hsum := sum_le_sum fun m (_ : m ∈ univ) => sum_le_sum fun m' (_ : m' ∈ univ) => hterm m m'
    have hz : ∑ m, ∑ m', (j m w * U.K w m m' - push U.K j m' w * U.K w m' m) = 0 := by
      simp only [sum_sub_distrib]
      have h1 : ∑ m, ∑ m', j m w * U.K w m m' = ∑ m, j m w := by
        refine sum_congr rfl fun m _ => ?_
        rw [← mul_sum, U.total, mul_one]
      have h2 : ∑ m, ∑ m', push U.K j m' w * U.K w m' m = ∑ m', push U.K j m' w := by
        rw [sum_comm]
        refine sum_congr rfl fun m _ => ?_
        rw [← mul_sum, U.total, mul_one]
      have h3 := congrFun (marg₂_push U j) w
      simp only [marg₂] at h3
      rw [h1, h2, h3, sub_self]
    rw [hz] at hsum
    exact hsum
  have tot := sum_nonneg fun w (_ : w ∈ univ) => key w
  simp only [sum_add_distrib, sum_sub_distrib] at tot
  have e1 : ∑ w, ∑ m, ∑ m', j m w * U.K w m m' * log (j m w) = -H₂ j := by
    unfold H₂; rw [neg_neg]
    rw [show ∑ m, ∑ w, j m w * log (j m w) = ∑ w, ∑ m, j m w * log (j m w) from sum_comm]
    refine sum_congr rfl fun w _ => sum_congr rfl fun m _ => ?_
    rw [← sum_mul, ← mul_sum, U.total, mul_one]
  have e2 : ∑ w, ∑ m, ∑ m', j m w * U.K w m m' * log (push U.K j m' w) = -H₂ (push U.K j) := by
    unfold H₂; rw [neg_neg]
    rw [show ∑ m', ∑ w, push U.K j m' w * log (push U.K j m' w) =
      ∑ w, ∑ m', push U.K j m' w * log (push U.K j m' w) from sum_comm]
    refine sum_congr rfl fun w _ => ?_
    rw [sum_comm]
    refine sum_congr rfl fun m' _ => ?_
    rw [← sum_mul]; rfl
  rw [e1, e2] at tot
  unfold heat; linarith

/-- **T1, one step.** Learning is at most the heat given off plus the growth of the memory's own
entropy (nats; heat in units of `k_B T`). -/
theorem learned_le_heat_add_memory (U : Update M W) {j : M → W → ℝ} (hj : IsLaw j) :
    learned U.K j ≤ heat U.K j + (H (marg₁ (push U.K j)) - H (marg₁ j)) := by
  have h := second_law U hj
  unfold learned info
  rw [marg₂_push]; linarith

/-- **T1, summed.** Over any `n` steps of a run, total learning is at most total heat plus
`log |M|` (nats; heat in units of `k_B T`). -/
theorem total_learned_le (R : Run M W) (n : ℕ) :
    ∑ t ∈ range n, learned (R.U t).K (R.j t) ≤
      ∑ t ∈ range n, heat (R.U t).K (R.j t) + log (Fintype.card M) := by
  have hne : Nonempty M := by
    by_contra h
    rw [not_nonempty_iff] at h
    have := (R.law 0).2
    simp at this
  have h : ∑ t ∈ range n, learned (R.U t).K (R.j t) ≤
      ∑ t ∈ range n, heat (R.U t).K (R.j t) + (H (marg₁ (R.j n)) - H (marg₁ (R.j 0))) := by
    induction n with
    | zero => simp
    | succ n ih =>
      rw [sum_range_succ, sum_range_succ]
      have := learned_le_heat_add_memory (R.U n) (R.law n)
      rw [← R.memory_kept n] at this; linarith
  have h0 := H_nonneg (marg₁_pmf (R.law 0))
  have h1 := H_le_log_card (marg₁_pmf (R.law n))
  linarith

/-- Unit conversion used by T1, T3 and T4: nats and `k_B T` to bits per second and watts. -/
lemma rate_of_total {L Q c kB T dt P : ℝ} {n : ℕ} (hn : 1 ≤ n) (hkB : 0 < kB) (hT : 0 < T)
    (hdt : 0 < dt) (hL : L ≤ Q + c) (hP : kB * T * Q ≤ P * (n * dt)) :
    L / log 2 / (n * dt) ≤ P / (kB * T * log 2) + c / log 2 / (n * dt) := by
  have hl : 0 < log 2 := log_pos one_lt_two
  have hn' : (0 : ℝ) < n := by exact_mod_cast hn
  have hτ : 0 < (n : ℝ) * dt := mul_pos hn' hdt
  have hk : 0 < kB * T := mul_pos hkB hT
  have h2 : Q ≤ P * (n * dt) / (kB * T) := by rw [le_div_iff₀ hk]; linarith
  have h3 : L ≤ P * (n * dt) / (kB * T) + c := by linarith
  have h4 : L / log 2 / (n * dt) ≤ (P * (n * dt) / (kB * T) + c) / log 2 / (n * dt) := by gcongr
  refine h4.trans (le_of_eq ?_)
  field_simp

/-- **T1 · Finite-Memory Intelligence Bound, energy half.** For `n ≥ 1` steps of length `dt`
at temperature `T`: if `P` is at least the mean heat given off per second, the mean learning rate
in bits per second is at most `P / (k_B T ln 2) + log₂|M| / (n dt)`. -/
theorem energy_bound (R : Run M W) (n : ℕ) (kB T dt P : ℝ)
    (hn : 1 ≤ n) (hkB : 0 < kB) (hT : 0 < T) (hdt : 0 < dt)
    (hP : kB * T * ∑ t ∈ range n, heat (R.U t).K (R.j t) ≤ P * (n * dt)) :
    (∑ t ∈ range n, learned (R.U t).K (R.j t)) / log 2 / (n * dt) ≤
      P / (kB * T * log 2) + log (Fintype.card M) / log 2 / (n * dt) :=
  rate_of_total hn hkB hT hdt (total_learned_le R n) hP

end Energy

/-! ## 4. T2 · Data, and T3 · the two-part bound -/

section Data

variable {M W : Type} [Fintype M] [Fintype W]

/-- **T2 · Data.** In each step, learning is at most the news the update takes in:
`I(M';W) - I(M;W) ≤ I(M';W | M)`. -/
theorem learned_le_news (U : Update M W) {j : M → W → ℝ} (hj : IsLaw j) :
    learned U.K j ≤ news U.K j := by
  have h := strong_subadditivity (fun m w m' => j m w * U.K w m m')
    (fun m w m' => mul_nonneg (hj.1 m w) (U.nonneg w m m'))
  have e1 : H (fun m' => ∑ m, ∑ w, j m w * U.K w m m') = H (marg₁ (push U.K j)) := by
    congr 1; funext m'; simp only [marg₁, push]; exact sum_comm
  have e2 : H₂ (fun w m' => ∑ m, j m w * U.K w m m') = H₂ (push U.K j) := by
    unfold H₂ push; rw [sum_comm]
  rw [e1, e2] at h
  unfold learned news info
  rw [marg₂_push]; linarith

/-- **T2, summed.** -/
theorem total_learned_le_news (R : Run M W) (n : ℕ) :
    ∑ t ∈ range n, learned (R.U t).K (R.j t) ≤ ∑ t ∈ range n, news (R.U t).K (R.j t) :=
  sum_le_sum fun t _ => learned_le_news (R.U t) (R.law t)

/-- **T3 · Two-part Finite-Memory Intelligence Bound.** The mean learning rate in bits per second
is at most the smaller of the energy limit (T1) and the data limit (T2). -/
theorem two_part_bound (R : Run M W) (n : ℕ) (kB T dt P : ℝ)
    (hn : 1 ≤ n) (hkB : 0 < kB) (hT : 0 < T) (hdt : 0 < dt)
    (hP : kB * T * ∑ t ∈ range n, heat (R.U t).K (R.j t) ≤ P * (n * dt)) :
    (∑ t ∈ range n, learned (R.U t).K (R.j t)) / log 2 / (n * dt) ≤
      min (P / (kB * T * log 2) + log (Fintype.card M) / log 2 / (n * dt))
        ((∑ t ∈ range n, news (R.U t).K (R.j t)) / log 2 / (n * dt)) := by
  have hl : 0 < log 2 := log_pos one_lt_two
  have hn' : (0 : ℝ) < n := by exact_mod_cast hn
  have hτ : 0 < (n : ℝ) * dt := mul_pos hn' hdt
  refine le_min (energy_bound R n kB T dt P hn hkB hT hdt hP) ?_
  have := total_learned_le_news R n
  gcongr

end Data

/-! ## 5. T4 · the `P·D` form for fresh inputs -/

section Sensor

/-- Law of two independent variables. -/
def indep {A B : Type} (p : A → ℝ) (q : B → ℝ) : A → B → ℝ := fun a b => p a * q b

lemma marg₂_pmf {A B : Type} [Fintype A] [Fintype B] {j : A → B → ℝ} (hj : IsLaw j) :
    IsPMF (marg₂ j) :=
  ⟨fun b => sum_nonneg fun a _ => hj.1 a b, by simp only [marg₂]; rw [sum_comm]; exact hj.2⟩

lemma indep_law {A B : Type} [Fintype A] [Fintype B] {p : A → ℝ} {q : B → ℝ}
    (hp : IsPMF p) (hq : IsPMF q) : IsLaw (indep p q) :=
  ⟨fun a b => mul_nonneg (hp.1 a) (hq.1 b), by
    simp only [indep]; simp_rw [← mul_sum, hq.2, mul_one]; exact hp.2⟩

lemma marg₁_indep {A B : Type} [Fintype B] {p : A → ℝ} {q : B → ℝ}
    (hq : ∑ b, q b = 1) : marg₁ (indep p q) = p := by
  funext a; simp only [marg₁, indep]; rw [← mul_sum, hq, mul_one]

lemma marg₂_indep {A B : Type} [Fintype A] {p : A → ℝ} {q : B → ℝ}
    (hp : ∑ a, p a = 1) : marg₂ (indep p q) = q := by
  funext b; simp only [marg₂, indep]; rw [← sum_mul, hp, one_mul]

/-- Independent variables share no information. -/
theorem info_indep {A B : Type} [Fintype A] [Fintype B] {p : A → ℝ} {q : B → ℝ}
    (hp : IsPMF p) (hq : IsPMF q) : info (indep p q) = 0 := by
  have hterm : ∀ a b, p a * q b * log (p a * q b) =
      q b * (p a * log (p a)) + p a * (q b * log (q b)) := by
    intro a b
    rcases eq_or_ne (p a) 0 with h | h
    · simp [h]
    rcases eq_or_ne (q b) 0 with h' | h'
    · simp [h']
    rw [log_mul h h']; ring
  have hH : H₂ (indep p q) = H p + H q := by
    unfold H₂ H indep
    simp_rw [hterm, sum_add_distrib, ← sum_mul, ← mul_sum, hq.2, one_mul]
    rw [← sum_mul, hp.2, one_mul]; ring
  unfold info
  rw [marg₁_indep hq.2, marg₂_indep hp.2, hH]; ring

variable {M Y W : Type} [Fintype M] [Fintype Y] [Fintype W]

/-- **Contraction coefficient of a sensor.** `q y w` is the joint law of the reading `Y` and the
world `W`. `D` is a contraction coefficient for it when every finite variable `U` produced from
the reading alone (a stochastic kernel `c y u`, so `U - Y - W` is a Markov chain) satisfies
`I(U;W) ≤ D · I(U;Y)`. This is a property of the sensor law only. It does not mention a memory,
an update, heat or energy. -/
def IsContraction (q : Y → W → ℝ) (D : ℝ) : Prop :=
  ∀ (U : Type) [Fintype U] (c : Y → U → ℝ), (∀ y u, 0 ≤ c y u) → (∀ y, ∑ u, c y u = 1) →
    info (fun u w => ∑ y, q y w * c y u) ≤ D * info (fun u y => marg₁ q y * c y u)

/-- A run on fresh inputs. At step `t` the memory has law `pM t`, the pair (reading, world) has
joint law `q t` and is independent of the memory, and the learner applies `U t`, which reads only
the reading `Y`. Afterwards a new pair arrives, again independent of the memory. -/
structure FreshRun (M Y W : Type) [Fintype M] [Fintype Y] [Fintype W] where
  U : ℕ → Update M Y
  pM : ℕ → M → ℝ
  q : ℕ → Y → W → ℝ
  lawM : ∀ t, IsPMF (pM t)
  lawQ : ∀ t, IsLaw (q t)
  memory_kept : ∀ t, pM (t + 1) = marg₁ (push (U t).K (indep (pM t) (marg₁ (q t))))

/-- Joint law of (new memory, world) when the memory, with law `p`, is independent of the pair
(reading, world) with law `q`, and the update reads only the reading. -/
def pushW (K : Y → M → M → ℝ) (p : M → ℝ) (q : Y → W → ℝ) : M → W → ℝ :=
  fun m' w => ∑ y, q y w * ∑ m, p m * K y m m'

/-- Learning about the world `W` in one update on a fresh input (nats): `I(M';W) - I(M;W)`. -/
noncomputable def learnedW (K : Y → M → M → ℝ) (p : M → ℝ) (q : Y → W → ℝ) : ℝ :=
  info (pushW K p q) - info (indep p (marg₂ q))

/-- The same run seen as a run whose world is the reading. -/
def FreshRun.toRun (R : FreshRun M Y W) : Run M Y where
  U := R.U
  j t := indep (R.pM t) (marg₁ (R.q t))
  law t := indep_law (R.lawM t) (marg₁_pmf (R.lawQ t))
  memory_kept t := by rw [marg₁_indep (marg₁_pmf (R.lawQ (t + 1))).2]; exact R.memory_kept t

/-- One step on a fresh input: learning about the world is at most `D` times learning about the
reading. -/
theorem learnedW_le (U : Update M Y) {p : M → ℝ} {q : Y → W → ℝ} (hp : IsPMF p) (hq : IsLaw q)
    {D : ℝ} (hD : IsContraction q D) :
    learnedW U.K p q ≤ D * learned U.K (indep p (marg₁ q)) := by
  have h := hD M (fun y m' => ∑ m, p m * U.K y m m')
    (fun y m' => sum_nonneg fun m _ => mul_nonneg (hp.1 m) (U.nonneg y m m'))
    (fun y => by rw [sum_comm]; simp_rw [← mul_sum, U.total, mul_one]; exact hp.2)
  have e : (fun m' y => marg₁ q y * ∑ m, p m * U.K y m m') = push U.K (indep p (marg₁ q)) := by
    funext m' y; simp only [push, indep]; rw [mul_sum]
    exact sum_congr rfl fun m _ => by ring
  rw [e] at h
  unfold learnedW learned
  rw [info_indep hp (marg₂_pmf hq), info_indep hp (marg₁_pmf hq)]
  simpa [pushW] using h

/-- **T4, summed.** On fresh inputs, total learning about the world is at most `D` times
(total heat plus `log |M|`) (nats; heat in units of `k_B T`). -/
theorem total_learnedW_le (R : FreshRun M Y W) {D : ℝ} (hD0 : 0 ≤ D)
    (hD : ∀ t, IsContraction (R.q t) D) (n : ℕ) :
    ∑ t ∈ range n, learnedW (R.U t).K (R.pM t) (R.q t) ≤
      D * (∑ t ∈ range n, heat (R.U t).K (indep (R.pM t) (marg₁ (R.q t)))
        + log (Fintype.card M)) := by
  have h1 : ∑ t ∈ range n, learnedW (R.U t).K (R.pM t) (R.q t) ≤
      D * ∑ t ∈ range n, learned (R.U t).K (indep (R.pM t) (marg₁ (R.q t))) := by
    rw [mul_sum]
    exact sum_le_sum fun t _ => learnedW_le (R.U t) (R.lawM t) (R.lawQ t) (hD t)
  exact h1.trans (mul_le_mul_of_nonneg_left (total_learned_le R.toRun n) hD0)

/-- **T4 · the `P·D` form of the Finite-Memory Intelligence Bound.** On fresh inputs read through
a sensor with contraction coefficient `D`, for `n ≥ 1` steps of length `dt` at temperature `T`:
if `P` is at least the mean heat given off per second, the mean rate of learning about the world,
in bits per second, is at most `D · (P / (k_B T ln 2) + log₂|M| / (n dt))`. Fresh means the
world itself is new at each step. The form does not hold for a persistent world read many
times. -/
theorem pd_bound (R : FreshRun M Y W) {D : ℝ} (hD0 : 0 ≤ D)
    (hD : ∀ t, IsContraction (R.q t) D) (n : ℕ) (kB T dt P : ℝ)
    (hn : 1 ≤ n) (hkB : 0 < kB) (hT : 0 < T) (hdt : 0 < dt)
    (hP : kB * T * ∑ t ∈ range n, heat (R.U t).K (indep (R.pM t) (marg₁ (R.q t)))
      ≤ P * (n * dt)) :
    (∑ t ∈ range n, learnedW (R.U t).K (R.pM t) (R.q t)) / log 2 / (n * dt) ≤
      D * (P / (kB * T * log 2) + log (Fintype.card M) / log 2 / (n * dt)) := by
  have hl : 0 < log 2 := log_pos one_lt_two
  have hn' : (0 : ℝ) < n := by exact_mod_cast hn
  have hτ : 0 < (n : ℝ) * dt := mul_pos hn' hdt
  have h1 : ∑ t ∈ range n, learnedW (R.U t).K (R.pM t) (R.q t) ≤
      D * ∑ t ∈ range n, learned (R.U t).K (indep (R.pM t) (marg₁ (R.q t))) := by
    rw [mul_sum]
    exact sum_le_sum fun t _ => learnedW_le (R.U t) (R.lawM t) (R.lawQ t) (hD t)
  have h2 := energy_bound R.toRun n kB T dt P hn hkB hT hdt hP
  have h3 : (∑ t ∈ range n, learnedW (R.U t).K (R.pM t) (R.q t)) / log 2 / (n * dt) ≤
      (D * ∑ t ∈ range n, learned (R.U t).K (indep (R.pM t) (marg₁ (R.q t)))) / log 2 / (n * dt) := by
    gcongr
  refine h3.trans ?_
  have h4 := mul_le_mul_of_nonneg_left h2 hD0
  refine le_trans (le_of_eq ?_) h4
  simp only [FreshRun.toRun]; ring

/-- A sensor whose reading is independent of the world has contraction coefficient `0`. -/
theorem isContraction_zero_of_indep {a : Y → ℝ} {b : W → ℝ} (ha : IsPMF a) (hb : IsPMF b) :
    IsContraction (indep a b) 0 := by
  intro U _ c hc0 hc1
  have e : (fun u w => ∑ y, indep a b y w * c y u) = indep (fun u => ∑ y, a y * c y u) b := by
    funext u w; simp only [indep]; rw [sum_mul]
    exact sum_congr rfl fun y _ => by ring
  have hpm : IsPMF (fun u => ∑ y, a y * c y u) :=
    ⟨fun u => sum_nonneg fun y _ => mul_nonneg (ha.1 y) (hc0 y u), by
      rw [sum_comm]; simp_rw [← mul_sum, hc1, mul_one]; exact ha.2⟩
  rw [e, info_indep hpm hb, zero_mul]

end Sensor

/-! ## 6. Non-vacuity examples and negative controls for T1 to T4 -/

section Examples

/-- A memory bit that flips when it reads `true`. Every jump is its own reverse. -/
def toggle : Update Bool Bool where
  K b m m' := if m' = xor m b then 1 else 0
  nonneg _ _ _ := by split <;> norm_num
  total b m := by cases b <;> cases m <;> simp
  rev b m m' := by cases b <;> cases m <;> cases m' <;> simp

/-- A noisy copier: the memory bit is set to the bit read with probability `3/4`. -/
noncomputable def copier : Update Bool Bool where
  K b _ m' := if m' = b then 3 / 4 else 1 / 4
  nonneg _ _ _ := by split <;> norm_num
  total b _ := by cases b <;> norm_num
  rev b m m' := by cases b <;> cases m <;> cases m' <;> norm_num

lemma log_half : log (1 / 2 : ℝ) = -log 2 := by
  rw [log_div (by norm_num) (by norm_num), log_one]; ring

lemma log_quarter : log (1 / 4 : ℝ) = -(2 * log 2) := by
  rw [log_div (by norm_num) (by norm_num), show (4 : ℝ) = 2 ^ 2 by norm_num, log_pow, log_one]
  push_cast; ring

lemma uniform_pmf : IsPMF (fun _ : Bool => (1 / 2 : ℝ)) :=
  ⟨fun _ => by norm_num, by norm_num [Fintype.sum_bool]⟩

lemma uniform_law : IsLaw (fun _ _ : Bool => (1 / 4 : ℝ)) :=
  ⟨fun _ _ => by norm_num, by norm_num [Fintype.sum_bool]⟩

/-- Two perfectly correlated fair bits share one bit. -/
lemma info_diag : info (fun a b : Bool => if a = b then (1 / 2 : ℝ) else 0) = log 2 := by
  simp only [info, H, H₂, marg₁, marg₂, Fintype.sum_bool]
  norm_num [log_half, -one_div]
  ring

/-- The toggle gives off no heat, whatever the law. -/
lemma heat_toggle (j : Bool → Bool → ℝ) : heat toggle.K j = 0 := by
  simp [heat, toggle]

/-- **Negative control for T1 (the memory term cannot be dropped).** Starting from a blank
memory, the toggle learns one full bit and gives off no heat. -/
theorem blank_memory_learns_free :
    IsLaw (fun m _ : Bool => if m then (0 : ℝ) else 1 / 2) ∧
    heat toggle.K (fun m _ : Bool => if m then (0 : ℝ) else 1 / 2) = 0 ∧
    learned toggle.K (fun m _ : Bool => if m then (0 : ℝ) else 1 / 2) = log 2 := by
  refine ⟨⟨fun m _ => by cases m <;> norm_num, by norm_num [Fintype.sum_bool]⟩,
    heat_toggle _, ?_⟩
  simp only [learned, info, H, H₂, marg₁, marg₂, push, toggle, Fintype.sum_bool]
  norm_num [log_half, -one_div]
  try ring

/-- On a fresh fair bit the copier learns a positive amount. -/
theorem copier_learns : 0 < learned copier.K (fun _ _ => (1 / 4 : ℝ)) := by
  have h27 : log 2 * 4 < log 3 * 3 := by
    have : log ((2 : ℝ) ^ 4) < log ((3 : ℝ) ^ 3) := log_lt_log (by norm_num) (by norm_num)
    rw [log_pow, log_pow] at this; push_cast at this; linarith
  have e38 : log (3 / 8 : ℝ) = log 3 - 3 * log 2 := by
    rw [log_div (by norm_num) (by norm_num), show (8 : ℝ) = 2 ^ 3 by norm_num, log_pow]
    push_cast; ring
  have e18 : log (1 / 8 : ℝ) = -(3 * log 2) := by
    rw [log_div (by norm_num) (by norm_num), show (8 : ℝ) = 2 ^ 3 by norm_num, log_pow, log_one]
    push_cast; ring
  simp only [learned, info, H, H₂, marg₁, marg₂, push, copier, Fintype.sum_bool]
  norm_num [-one_div]
  norm_num [e38, e18, log_half, log_quarter, -one_div]
  linarith

/-- A run in which a fresh fair bit arrives at every step and the copier reads it. -/
noncomputable def copierRun : Run Bool Bool where
  U _ := copier
  j _ _ _ := 1 / 4
  law _ := uniform_law
  memory_kept _ := by
    funext m; cases m <;> norm_num [marg₁, push, copier, Fintype.sum_bool]

/-- **Non-vacuity for T1 to T3.** There is a run that learns at least a fixed positive amount in
every step, for ever, with bounded heat per step. So the hypotheses of `energy_bound` and
`two_part_bound` can be met while learning never stops. -/
theorem sustained_learning_exists :
    ∃ (R : Run Bool Bool) (c C : ℝ), 0 < c ∧
      ∀ t, c ≤ learned (R.U t).K (R.j t) ∧ heat (R.U t).K (R.j t) ≤ C :=
  ⟨copierRun, _, heat copier.K (fun _ _ => 1 / 4), copier_learns,
    fun _ => ⟨le_refl _, le_refl _⟩⟩

/-- Overwrite the memory with the bit read. A stochastic matrix, but the jump `m → w` has no
reverse, so it is not an `Update`. -/
def overwrite : Bool → Bool → Bool → ℝ := fun w _ m' => if m' = w then 1 else 0

/-- **Negative control for T1 (`rev` cannot be dropped).** The one-way overwrite is non-negative
and stochastic. On a fair memory bit and a fair world bit it learns one bit, leaves the memory's
entropy unchanged, and the heat formula returns `0`. The one-step bound fails for it. -/
theorem reversible_support_needed :
    (∀ w m m', 0 ≤ overwrite w m m') ∧ (∀ w m, ∑ m', overwrite w m m' = 1) ∧
    ¬ (learned overwrite (fun _ _ => (1 / 4 : ℝ)) ≤ heat overwrite (fun _ _ => (1 / 4 : ℝ))
      + (H (marg₁ (push overwrite (fun _ _ => (1 / 4 : ℝ)))) - H (marg₁ (fun _ _ : Bool => (1 / 4 : ℝ))))) := by
  have hl : 0 < log 2 := log_pos one_lt_two
  refine ⟨fun w m m' => by unfold overwrite; split <;> norm_num,
    fun w m => by cases w <;> simp [overwrite], ?_⟩
  have h1 : learned overwrite (fun _ _ => (1 / 4 : ℝ)) = log 2 := by
    simp only [learned, info, H, H₂, marg₁, marg₂, push, overwrite, Fintype.sum_bool]
    norm_num [log_half, log_quarter, -one_div]
    try ring
  have h2 : heat overwrite (fun _ _ => (1 / 4 : ℝ)) = 0 := by
    simp [heat, overwrite]
  have h3 : H (marg₁ (push overwrite (fun _ _ => (1 / 4 : ℝ)))) =
      H (marg₁ (fun _ _ : Bool => (1 / 4 : ℝ))) := by
    simp only [H, marg₁, push, overwrite, Fintype.sum_bool]
    norm_num
  rw [h1, h2, h3]; linarith

/-- **Sharpness check for T2 and T3.** T2 has no physical hypothesis to drop, so its control is
sharpness. Filling a blank memory with the
toggle learns exactly the news taken in, so no constant below `1` can stand in front of `news`. -/
theorem news_bound_sharp :
    learned toggle.K (fun m _ : Bool => if m then (0 : ℝ) else 1 / 2) =
      news toggle.K (fun m _ : Bool => if m then (0 : ℝ) else 1 / 2) := by
  rw [blank_memory_learns_free.2.2]
  simp only [news, H, H₂, H₃, marg₁, toggle, Fintype.sum_bool]
  norm_num [log_half, -one_div]
  try ring

/-- A perfect sensor on a fair bit: the reading is the world. -/
noncomputable def perfect : Bool → Bool → ℝ := fun y w => if y = w then 1 / 2 else 0

lemma perfect_law : IsLaw perfect :=
  ⟨fun y w => by unfold perfect; split <;> norm_num, by simp [perfect]⟩

lemma perfect_contraction : IsContraction perfect 1 := by
  intro U _ c _ _
  have e : (fun u w => ∑ y, perfect y w * c y u) = fun u y => marg₁ perfect y * c y u := by
    funext u w; cases w <;> simp [perfect, marg₁]
  rw [e, one_mul]

/-- The copier fed fresh fair bits through the perfect sensor. -/
noncomputable def copierFreshRun : FreshRun Bool Bool Bool where
  U _ := copier
  pM _ _ := 1 / 2
  q _ := perfect
  lawM _ := uniform_pmf
  lawQ _ := perfect_law
  memory_kept _ := by
    funext m; cases m <;>
      norm_num [marg₁, push, indep, perfect, copier, Fintype.sum_bool]

/-- **Non-vacuity for T4.** There is a fresh-input run, with a sensor that has a contraction
coefficient, that learns about the world at least a fixed positive amount in every step. -/
theorem sustained_world_learning_exists :
    ∃ (R : FreshRun Bool Bool Bool) (D c : ℝ), 0 ≤ D ∧ (∀ t, IsContraction (R.q t) D) ∧ 0 < c ∧
      ∀ t, c ≤ learnedW (R.U t).K (R.pM t) (R.q t) := by
  refine ⟨copierFreshRun, 1, _, zero_le_one, fun _ => perfect_contraction, copier_learns,
    fun t => le_of_eq ?_⟩
  have e1 : pushW copier.K (fun _ => (1 / 2 : ℝ)) perfect = push copier.K (fun _ _ => 1 / 4) := by
    funext m' w; cases m' <;> cases w <;>
      norm_num [pushW, push, perfect, copier, Fintype.sum_bool]
  have e2 : indep (fun _ : Bool => (1 / 2 : ℝ)) (marg₂ perfect) = fun _ _ => 1 / 4 := by
    funext m w; cases w <;> norm_num [indep, marg₂, perfect, Fintype.sum_bool]
  simp only [copierFreshRun, learnedW, learned]
  rw [e1, e2]

/-- **Negative control for T4 (fresh inputs are needed).** The reading `Y` and the world `W` are
independent fair bits, so the sensor has contraction coefficient `0` and on fresh inputs nothing
can be learned about `W`. But let the memory start out holding `Y xor W`, a bit that is correlated
with the input pair although independent of each of `Y` and `W` alone. The toggle then turns the
memory into `W`: one full bit learned about the world, at zero heat. The summed bound of
`total_learnedW_le` fails for this input. -/
theorem fresh_inputs_needed :
    ∃ (U : Update Bool Bool) (j : Bool → Bool → Bool → ℝ) (D : ℝ),
      (∀ m y w, 0 ≤ j m y w) ∧ ∑ m, ∑ y, ∑ w, j m y w = 1 ∧ 0 ≤ D ∧
      IsContraction (fun y w => ∑ m, j m y w) D ∧
      D * (heat U.K (fun m y => ∑ w, j m y w) + log (Fintype.card Bool)) <
        info (fun m' w => ∑ y, ∑ m, j m y w * U.K y m m') - info (fun m w => ∑ y, j m y w) := by
  refine ⟨toggle, fun m y w => if m = xor y w then 1 / 4 else 0, 0,
    fun m y w => by dsimp only; split <;> norm_num, by simp; norm_num, le_refl _, ?_, ?_⟩
  · have e : (fun y w : Bool => ∑ m, (if m = xor y w then (1 / 4 : ℝ) else 0)) =
        indep (fun _ => 1 / 2) (fun _ => 1 / 2) := by
      funext y w; cases y <;> cases w <;> norm_num [indep, Fintype.sum_bool]
    rw [e]; exact isContraction_zero_of_indep uniform_pmf uniform_pmf
  · have e1 : (fun m' w : Bool => ∑ y, ∑ m, (if m = xor y w then (1 / 4 : ℝ) else 0)
        * toggle.K y m m') = fun a b => if a = b then 1 / 2 else 0 := by
      funext m' w; cases m' <;> cases w <;> norm_num [toggle, Fintype.sum_bool]
    have e2 : (fun m w : Bool => ∑ y, (if m = xor y w then (1 / 4 : ℝ) else 0)) =
        indep (fun _ => 1 / 2) (fun _ => 1 / 2) := by
      funext m w; cases m <;> cases w <;> norm_num [indep, Fintype.sum_bool]
    rw [e1, e2, info_diag, info_indep uniform_pmf uniform_pmf, zero_mul, sub_zero]
    exact log_pos one_lt_two

end Examples

/-! ## 7. Data processing: `D = 1` always qualifies -/

section DPI

variable {Y W : Type} [Fintype Y] [Fintype W]

/-- **Data-processing inequality.** `D = 1` is a contraction coefficient for every sensor law, so
the hypothesis of `pd_bound` can always be met, and `D ≤ 1` costs nothing. -/
theorem isContraction_one {q : Y → W → ℝ} (hq : IsLaw q) : IsContraction q 1 := by
  intro U _ c hc0 hc1
  have hY := marg₁_pmf hq
  have ssa := strong_subadditivity (fun u y w => q y w * c y u)
    (fun u y w => mul_nonneg (hq.1 y w) (hc0 y u))
  -- the `(Y, W)` marginal of the triple is `q`
  have e1 : H₂ (fun y w => ∑ u, q y w * c y u) = H₂ q := by
    congr 1; funext y w; rw [← mul_sum, hc1, mul_one]
  rw [e1] at ssa
  -- Markov identity: `H(U,Y,W) = H(U,Y) + H(Y,W) - H(Y)`
  have hterm : ∀ u y w, q y w * c y u * log (q y w * c y u) =
      c y u * (q y w * log (q y w)) + q y w * (c y u * log (c y u)) := by
    intro u y w
    rcases eq_or_ne (q y w) 0 with h | h
    · simp [h]
    rcases eq_or_ne (c y u) 0 with h' | h'
    · simp [h']
    rw [log_mul h h']; ring
  have hterm2 : ∀ u y, marg₁ q y * c y u * log (marg₁ q y * c y u) =
      c y u * (marg₁ q y * log (marg₁ q y)) + marg₁ q y * (c y u * log (c y u)) := by
    intro u y
    rcases eq_or_ne (marg₁ q y) 0 with h | h
    · simp [h]
    rcases eq_or_ne (c y u) 0 with h' | h'
    · simp [h']
    rw [log_mul h h']; ring
  have m3 : H₃ (fun u y w => q y w * c y u) =
      H₂ q - ∑ u, ∑ y, marg₁ q y * (c y u * log (c y u)) := by
    unfold H₃ H₂
    simp_rw [hterm, sum_add_distrib, ← mul_sum, ← sum_mul]
    rw [sum_comm]
    simp_rw [← sum_mul, hc1, one_mul]
    simp only [marg₁]; ring
  have m2 : H₂ (fun u y => marg₁ q y * c y u) =
      H (marg₁ q) - ∑ u, ∑ y, marg₁ q y * (c y u * log (c y u)) := by
    unfold H₂ H
    simp_rw [hterm2, sum_add_distrib]
    rw [sum_comm]
    simp_rw [← sum_mul, hc1, one_mul]; ring
  have eU : marg₁ (fun u w => ∑ y, q y w * c y u) = marg₁ (fun u y => marg₁ q y * c y u) := by
    funext u; simp only [marg₁]; rw [sum_comm]
    exact sum_congr rfl fun y _ => by rw [sum_mul]
  have eW : marg₂ (fun u w => ∑ y, q y w * c y u) = fun w => ∑ u, ∑ y, q y w * c y u := rfl
  have eY : marg₂ (fun u y => marg₁ q y * c y u) = marg₁ q := by
    funext y; simp only [marg₂]; rw [← mul_sum, hc1, mul_one]
  unfold info
  rw [one_mul, eU, eW, eY, m2]
  rw [m3] at ssa
  linarith

end DPI

/-! ## 8. T5 · a fair bit read through a noisy sensor -/

section BSC

/-- `ψ(x) = (1+x) log (1+x) + (1-x) log (1-x)`: twice the information (nats) that a bit with
bias `x` carries beyond a fair bit. -/
noncomputable def psi (x : ℝ) : ℝ := (1 + x) * log (1 + x) + (1 - x) * log (1 - x)

lemma psi_neg (x : ℝ) : psi (-x) = psi x := by
  unfold psi; rw [sub_neg_eq_add, ← sub_eq_add_neg]; ring

lemma psi_abs (x : ℝ) : psi |x| = psi x := by
  rcases abs_cases x with ⟨h, _⟩ | ⟨h, _⟩ <;> rw [h]
  exact psi_neg x

lemma psi_continuous : Continuous psi := by
  unfold psi
  have h1 : Continuous fun x : ℝ => (1 + x) * log (1 + x) :=
    continuous_mul_log.comp (continuous_const.add continuous_id)
  have h2 : Continuous fun x : ℝ => (1 - x) * log (1 - x) :=
    continuous_mul_log.comp (continuous_const.sub continuous_id)
  exact h1.add h2

lemma psi_hasDerivAt {x : ℝ} (h1 : -1 < x) (h2 : x < 1) :
    HasDerivAt psi (log (1 + x) - log (1 - x)) x := by
  have ha : HasDerivAt (fun x : ℝ => 1 + x) 1 x := by simpa using (hasDerivAt_id x).const_add 1
  have hb : HasDerivAt (fun x : ℝ => 1 - x) (-1) x := by simpa using (hasDerivAt_id x).const_sub 1
  have hp : (1 + x) ≠ 0 := by linarith
  have hm : (1 - x) ≠ 0 := by linarith
  have h := (ha.mul (ha.log hp)).add (hb.mul (hb.log hm))
  convert h using 1
  field_simp
  ring

/-- `artanh` is star-shaped: `ψ'(ρx) ≤ ρ ψ'(x)` on `[0,1)`. -/
lemma dpsi_contract {ρ : ℝ} (hρ0 : 0 ≤ ρ) (hρ1 : ρ ≤ 1) {x : ℝ} (hx0 : 0 ≤ x) (hx1 : x < 1) :
    log (1 + ρ * x) - log (1 - ρ * x) ≤ ρ * (log (1 + x) - log (1 - x)) := by
  set k : ℝ → ℝ := fun x => ρ * (log (1 + x) - log (1 - x)) - (log (1 + ρ * x) - log (1 - ρ * x))
    with hk
  have hd : ∀ y : ℝ, -1 < y → y < 1 → HasDerivAt k
      (ρ * (1 / (1 + y) - (-1) / (1 - y)) - (ρ / (1 + ρ * y) - (-ρ) / (1 - ρ * y))) y := by
    intro y hy1 hy2
    have hy : |ρ * y| < 1 := by
      rw [abs_mul, abs_of_nonneg hρ0]
      have : |y| < 1 := abs_lt.mpr ⟨hy1, hy2⟩
      nlinarith [abs_nonneg y]
    obtain ⟨hy3, hy4⟩ := abs_lt.mp hy
    have ha : HasDerivAt (fun x : ℝ => 1 + x) 1 y := by simpa using (hasDerivAt_id y).const_add 1
    have hb : HasDerivAt (fun x : ℝ => 1 - x) (-1) y := by simpa using (hasDerivAt_id y).const_sub 1
    have hc : HasDerivAt (fun x : ℝ => 1 + ρ * x) ρ y := by
      simpa using ((hasDerivAt_id y).const_mul ρ).const_add 1
    have he : HasDerivAt (fun x : ℝ => 1 - ρ * x) (-ρ) y := by
      simpa using ((hasDerivAt_id y).const_mul ρ).const_sub 1
    exact (((ha.log (by linarith)).sub (hb.log (by linarith))).const_mul ρ).sub
      ((hc.log (by linarith)).sub (he.log (by linarith)))
  have hmono : MonotoneOn k (Set.Ico 0 1) := by
    refine monotoneOn_of_deriv_nonneg (convex_Ico 0 1)
      (fun y hy => (hd y (by linarith [hy.1]) hy.2).continuousAt.continuousWithinAt)
      (fun y hy => ?_) (fun y hy => ?_)
    · rw [interior_Ico] at hy
      exact (hd y (by linarith [hy.1]) hy.2).differentiableAt.differentiableWithinAt
    · rw [interior_Ico] at hy
      obtain ⟨hy0, hy1⟩ := hy
      rw [(hd y (by linarith) hy1).deriv]
      have hρy : ρ * y < 1 := by nlinarith
      have hρy0 : 0 ≤ ρ * y := mul_nonneg hρ0 hy0.le
      have key : ∀ z : ℝ, -1 < z → z < 1 → 1 / (1 + z) - (-1) / (1 - z) = 2 / (1 - z ^ 2) := by
        intro z hz1 hz2
        have : (1 + z) ≠ 0 := by linarith
        have : (1 - z) ≠ 0 := by linarith
        have : (1 - z ^ 2) ≠ 0 := by nlinarith
        field_simp; ring
      have e1 := key y (by linarith) hy1
      have e2 : ρ / (1 + ρ * y) - (-ρ) / (1 - ρ * y) = ρ * (2 / (1 - (ρ * y) ^ 2)) := by
        rw [← key (ρ * y) (by linarith) hρy]; ring
      rw [e1, e2, ← mul_sub]
      refine mul_nonneg hρ0 (sub_nonneg.mpr ?_)
      have h1 : 0 < 1 - y ^ 2 := by nlinarith
      have h2 : 1 - y ^ 2 ≤ 1 - (ρ * y) ^ 2 := by nlinarith [mul_le_of_le_one_left hy0.le hρ1]
      exact div_le_div_of_nonneg_left (by norm_num) h1 h2
  have h := hmono (Set.left_mem_Ico.mpr one_pos) ⟨hx0, hx1⟩ hx0
  simp only [hk, mul_zero, add_zero, sub_zero, log_one, sub_self] at h
  linarith

/-- **The analytic core of T5.** `ψ(ρx) ≤ ρ² ψ(x)` for `|ρ| ≤ 1`, `|x| ≤ 1`. -/
lemma psi_contract {ρ x : ℝ} (hρ : |ρ| ≤ 1) (hx : |x| ≤ 1) : psi (ρ * x) ≤ ρ ^ 2 * psi x := by
  suffices h : ∀ ρ x : ℝ, 0 ≤ ρ → ρ ≤ 1 → 0 ≤ x → x ≤ 1 → psi (ρ * x) ≤ ρ ^ 2 * psi x by
    have := h |ρ| |x| (abs_nonneg _) hρ (abs_nonneg _) hx
    rwa [← abs_mul, psi_abs, psi_abs, sq_abs] at this
  intro ρ x hρ0 hρ1 hx0 hx1
  set F : ℝ → ℝ := fun x => ρ ^ 2 * psi x - psi (ρ * x) with hF
  have hd : ∀ y : ℝ, 0 < y → y < 1 → HasDerivAt F
      (ρ ^ 2 * (log (1 + y) - log (1 - y)) - (log (1 + ρ * y) - log (1 - ρ * y)) * ρ) y := by
    intro y hy0 hy1
    have hρy : ρ * y < 1 := by nlinarith
    have hρy0 : 0 ≤ ρ * y := mul_nonneg hρ0 hy0.le
    have h1 := (psi_hasDerivAt (by linarith) hy1).const_mul (ρ ^ 2)
    have hin : HasDerivAt (fun x : ℝ => ρ * x) ρ y := by
      simpa using (hasDerivAt_id y).const_mul ρ
    have h2 := (psi_hasDerivAt (x := ρ * y) (by linarith) hρy).comp y hin
    exact h1.sub h2
  have hmono : MonotoneOn F (Set.Icc 0 1) := by
    refine monotoneOn_of_deriv_nonneg (convex_Icc 0 1) ?_ (fun y hy => ?_) (fun y hy => ?_)
    · exact ((continuous_const.mul psi_continuous).sub
        (psi_continuous.comp (continuous_const.mul continuous_id))).continuousOn
    · rw [interior_Icc] at hy
      exact (hd y hy.1 hy.2).differentiableAt.differentiableWithinAt
    · rw [interior_Icc] at hy
      rw [(hd y hy.1 hy.2).deriv]
      have := dpsi_contract hρ0 hρ1 hy.1.le hy.2
      nlinarith
  have h := hmono (Set.left_mem_Icc.mpr zero_le_one) ⟨hx0, hx1⟩ hx0
  simp only [hF, mul_zero, psi, add_zero, sub_zero, log_one, sub_self] at h
  simp only [psi]
  linarith

/-- Information (nats) that a binary variable with masses `a`, `b` carries beyond a fair bit of
the same total mass. -/
noncomputable def G (a b : ℝ) : ℝ :=
  a * log a + b * log b - (a + b) * log (a + b) + (a + b) * log 2

lemma G_eq {s x : ℝ} (hs : 0 < s) : G (s * (1 + x) / 2) (s * (1 - x) / 2) = s / 2 * psi x := by
  have hA : s * (1 + x) / 2 * log (s * (1 + x) / 2) =
      s * (1 + x) / 2 * (log s + log (1 + x) - log 2) := by
    rcases eq_or_ne (1 + x) 0 with h | h
    · simp [h]
    · rw [log_div (mul_ne_zero hs.ne' h) two_ne_zero, log_mul hs.ne' h]
  have hB : s * (1 - x) / 2 * log (s * (1 - x) / 2) =
      s * (1 - x) / 2 * (log s + log (1 - x) - log 2) := by
    rcases eq_or_ne (1 - x) 0 with h | h
    · simp [h]
    · rw [log_div (mul_ne_zero hs.ne' h) two_ne_zero, log_mul hs.ne' h]
  have hsum : s * (1 + x) / 2 + s * (1 - x) / 2 = s := by ring
  unfold G psi; rw [hA, hB, hsum]; ring

/-- Passing a binary variable through a symmetric channel with error `e` multiplies its
information beyond a fair bit by at most `(1 - 2e)²`. -/
lemma G_contract {a b e : ℝ} (ha : 0 ≤ a) (hb : 0 ≤ b) (he0 : 0 ≤ e) (he1 : e ≤ 1) :
    G ((1 - e) * a + e * b) (e * a + (1 - e) * b) ≤ (1 - 2 * e) ^ 2 * G a b := by
  rcases (add_nonneg ha hb).eq_or_lt with h | hs
  · have ha0 : a = 0 := by linarith
    have hb0 : b = 0 := by linarith
    simp [G, ha0, hb0]
  · have hx : |(a - b) / (a + b)| ≤ 1 := by
      rw [abs_le]; constructor
      · rw [le_div_iff₀ hs]; linarith
      · rw [div_le_iff₀ hs]; linarith
    have hρ : |1 - 2 * e| ≤ 1 := by rw [abs_le]; constructor <;> linarith
    have ea : a = (a + b) * (1 + (a - b) / (a + b)) / 2 := by field_simp; ring
    have eb : b = (a + b) * (1 - (a - b) / (a + b)) / 2 := by field_simp; ring
    have ea' : (1 - e) * a + e * b = (a + b) * (1 + (1 - 2 * e) * ((a - b) / (a + b))) / 2 := by
      field_simp; ring
    have eb' : e * a + (1 - e) * b = (a + b) * (1 - (1 - 2 * e) * ((a - b) / (a + b))) / 2 := by
      field_simp; ring
    rw [ea', eb', G_eq hs, congrArg₂ G ea eb, G_eq hs]
    have := mul_le_mul_of_nonneg_left (psi_contract hρ hx) (div_nonneg hs.le two_pos.le)
    linarith

/-- Mutual information with a fair bit, as a sum of `G` terms. -/
lemma info_fair {U : Type} [Fintype U] (r : U → Bool → ℝ)
    (ht : ∑ u, r u true = 1 / 2) (hf : ∑ u, r u false = 1 / 2) :
    info r = ∑ u, G (r u true) (r u false) := by
  have hP : ∑ u, (r u true + r u false) = 1 := by rw [sum_add_distrib, ht, hf]; norm_num
  simp only [info, H, H₂, marg₁, marg₂, G, Fintype.sum_bool, ht, hf, sum_add_distrib,
    sum_sub_distrib, ← sum_mul, hP, log_half]
  ring

/-- The reading `Y` is a fair world bit `W` flipped with probability `e`. -/
noncomputable def bsc (e : ℝ) : Bool → Bool → ℝ := fun y w => if y = w then (1 - e) / 2 else e / 2

lemma bsc_law {e : ℝ} (he0 : 0 ≤ e) (he1 : e ≤ 1) : IsLaw (bsc e) :=
  ⟨fun y w => by unfold bsc; split <;> linarith, by simp [bsc]; ring⟩

/-- **T5.** For a fair bit read wrongly with probability `e`, `D = (1 - 2e)²` is a contraction
coefficient. -/
theorem bsc_contraction {e : ℝ} (he0 : 0 ≤ e) (he1 : e ≤ 1) :
    IsContraction (bsc e) ((1 - 2 * e) ^ 2) := by
  intro U _ c hc0 hc1
  have hm : ∀ y, marg₁ (bsc e) y = 1 / 2 := by
    intro y; cases y <;> simp [marg₁, bsc] <;> ring
  rw [info_fair (fun u w => ∑ y, bsc e y w * c y u)
      (by simp only [Fintype.sum_bool, bsc, sum_add_distrib, ← mul_sum, hc1]; simp; ring)
      (by simp only [Fintype.sum_bool, bsc, sum_add_distrib, ← mul_sum, hc1]; simp; ring),
    info_fair (fun u y => marg₁ (bsc e) y * c y u)
      (by simp only [hm, ← mul_sum, hc1]; norm_num)
      (by simp only [hm, ← mul_sum, hc1]; norm_num), mul_sum]
  refine sum_le_sum fun u _ => ?_
  have h := G_contract (a := 1 / 2 * c true u) (b := 1 / 2 * c false u) (e := e)
    (mul_nonneg (by norm_num) (hc0 _ _)) (mul_nonneg (by norm_num) (hc0 _ _)) he0 he1
  have e1 : ∑ y, bsc e y true * c y u = (1 - e) * (1 / 2 * c true u) + e * (1 / 2 * c false u) := by
    simp [bsc]; ring
  have e2 : ∑ y, bsc e y false * c y u = e * (1 / 2 * c true u) + (1 - e) * (1 / 2 * c false u) := by
    simp [bsc]; ring
  simp only [hm]
  rw [e1, e2]; exact h

/-- **Sharpness check for T5 at `e = 0`.** With no noise (`e = 0`) the coefficient `(1 - 2e)² = 1` cannot
be lowered: a copy of the reading knows the world exactly. -/
theorem bsc_zero_sharp {D : ℝ} (hD : D < 1) : ¬ IsContraction (bsc 0) D := by
  intro h
  have h1 := h Bool (fun y u => if u = y then 1 else 0) (fun y u => by dsimp only; split <;> norm_num)
    (fun y => by simp)
  have e1 : (fun u w : Bool => ∑ y, bsc 0 y w * (if u = y then (1 : ℝ) else 0)) =
      fun a b => if a = b then 1 / 2 else 0 := by
    funext u w; cases u <;> cases w <;> simp [bsc]
  have e2 : (fun u y : Bool => marg₁ (bsc 0) y * (if u = y then (1 : ℝ) else 0)) =
      fun a b => if a = b then 1 / 2 else 0 := by
    funext u y; cases u <;> cases y <;> simp [bsc, marg₁]
  rw [e1, e2, info_diag] at h1
  have := log_pos one_lt_two
  nlinarith

/-- Sanity: a coin-flip reading (`e = 1/2`) carries nothing: `D = 0`. -/
example : IsContraction (bsc (1 / 2)) 0 := by
  have := bsc_contraction (e := 1 / 2) (by norm_num) (by norm_num)
  norm_num at this; exact this

end BSC

/-- **T4 with T5.** A learner that reads fresh fair bits through a sensor that errs with
probability `e` learns about those bits at a mean rate of at most
`(1 - 2e)² · (P / (k_B T ln 2) + log₂|M| / (n dt))` bits per second. -/
theorem pd_bound_noisy_bit {M : Type} [Fintype M] (R : FreshRun M Bool Bool) {e : ℝ}
    (he0 : 0 ≤ e) (he1 : e ≤ 1) (hq : ∀ t, R.q t = bsc e) (n : ℕ) (kB T dt P : ℝ)
    (hn : 1 ≤ n) (hkB : 0 < kB) (hT : 0 < T) (hdt : 0 < dt)
    (hP : kB * T * ∑ t ∈ range n, heat (R.U t).K (indep (R.pM t) (marg₁ (R.q t)))
      ≤ P * (n * dt)) :
    (∑ t ∈ range n, learnedW (R.U t).K (R.pM t) (R.q t)) / log 2 / (n * dt) ≤
      (1 - 2 * e) ^ 2 * (P / (kB * T * log 2) + log (Fintype.card M) / log 2 / (n * dt)) :=
  pd_bound R (sq_nonneg _) (fun t => by rw [hq t]; exact bsc_contraction he0 he1)
    n kB T dt P hn hkB hT hdt hP

lemma log_five_sixteenths : log (5 / 16 : ℝ) = log 5 - 4 * log 2 := by
  rw [log_div (by norm_num) (by norm_num), show (16 : ℝ) = 2 ^ 4 by norm_num, log_pow]
  push_cast; ring

lemma log_three_sixteenths : log (3 / 16 : ℝ) = log 3 - 4 * log 2 := by
  rw [log_div (by norm_num) (by norm_num), show (16 : ℝ) = 2 ^ 4 by norm_num, log_pow]
  push_cast; ring

/-- The copier fed fresh fair bits through a sensor that errs one time in four. -/
noncomputable def noisyCopierRun : FreshRun Bool Bool Bool where
  U _ := copier
  pM _ _ := 1 / 2
  q _ := bsc (1 / 4)
  lawM _ := uniform_pmf
  lawQ _ := bsc_law (by norm_num) (by norm_num)
  memory_kept _ := by
    funext m; cases m <;>
      norm_num [marg₁, push, indep, bsc, copier, Fintype.sum_bool]

/-- **Non-vacuity for T4 and T5 with `D < 1`.** Through a sensor that errs one time in four
(`D = 1/4`), the copier still learns about the world a fixed positive amount in every step. -/
theorem noisy_bit_learning_exists :
    ∃ (R : FreshRun Bool Bool Bool) (c : ℝ), (∀ t, R.q t = bsc (1 / 4)) ∧
      (1 - 2 * (1 / 4 : ℝ)) ^ 2 < 1 ∧ 0 < c ∧
      ∀ t, c ≤ learnedW (R.U t).K (R.pM t) (R.q t) := by
  have h5 : 16 * log 2 < 5 * log 5 + 3 * log 3 := by
    have : log ((2 : ℝ) ^ 16) < log ((5 : ℝ) ^ 5 * (3 : ℝ) ^ 3) :=
      log_lt_log (by norm_num) (by norm_num)
    rw [log_mul (by norm_num) (by norm_num), log_pow, log_pow, log_pow] at this
    push_cast at this; linarith
  have e1 : pushW copier.K (fun _ => (1 / 2 : ℝ)) (bsc (1 / 4)) =
      fun a b => if a = b then 5 / 16 else 3 / 16 := by
    funext m' w; cases m' <;> cases w <;>
      norm_num [pushW, bsc, copier, Fintype.sum_bool]
  have e2 : indep (fun _ : Bool => (1 / 2 : ℝ)) (marg₂ (bsc (1 / 4))) = fun _ _ => 1 / 4 := by
    funext m w; cases w <;> norm_num [indep, marg₂, bsc, Fintype.sum_bool]
  have val : learnedW copier.K (fun _ => (1 / 2 : ℝ)) (bsc (1 / 4)) =
      5 / 8 * log 5 + 3 / 8 * log 3 - 2 * log 2 := by
    unfold learnedW
    rw [e1, e2]
    simp only [info, H, H₂, marg₁, marg₂, Fintype.sum_bool]
    norm_num [log_half, log_quarter, log_five_sixteenths, log_three_sixteenths, -one_div]
    ring
  refine ⟨noisyCopierRun, 5 / 8 * log 5 + 3 / 8 * log 3 - 2 * log 2, fun _ => rfl,
    by norm_num, by linarith, fun t => le_of_eq val.symm⟩

/-! ## 9. T6 · the constant cannot be improved -/

section Tight

/-- A bit that is `true` with probability `1/2 - x`. -/
noncomputable def bern (x : ℝ) : Bool → ℝ := fun b => if b then 1 / 2 - x else 1 / 2 + x

/-- A fair bit. -/
noncomputable def half : Bool → ℝ := fun _ => 1 / 2

lemma half_pmf : IsPMF half := uniform_pmf

lemma bern_pos {x : ℝ} (h0 : 0 ≤ x) (h1 : x ≤ 1 / 4) (b : Bool) : 0 < bern x b := by
  cases b <;> simp only [bern] <;> norm_num <;> linarith

lemma bern_pmf {x : ℝ} (h0 : 0 ≤ x) (h1 : x ≤ 1 / 4) : IsPMF (bern x) :=
  ⟨fun b => (bern_pos h0 h1 b).le, by simp [bern]; ring⟩

/-- Let the memory bit relax to the law `bern x`, whatever the world shows. Local detailed balance
holds for the energy landscape whose equilibrium law is `bern x`. -/
noncomputable def resample (x : ℝ) (h0 : 0 ≤ x) (h1 : x ≤ 1 / 4) : Update Bool Bool where
  K _ _ m' := bern x m'
  nonneg _ _ m' := (bern_pos h0 h1 m').le
  total _ _ := (bern_pmf h0 h1).2
  rev _ m _ _ := bern_pos h0 h1 m

/-- Heat of one relaxation step, from law `bern x'` to law `bern x`: the entropy drop plus a
second-order excess. -/
lemma heat_resample_le {x' x : ℝ} (h0 : 0 ≤ x') (hxx : x' ≤ x) (h1 : x ≤ 1 / 4) :
    heat (fun _ _ m' => bern x m') (indep (bern x') half) ≤
      H (bern x') - H (bern x) + 6 * (x - x') ^ 2 := by
  have hq := bern_pos (h0.trans hxx) h1
  have hp := bern_pos h0 (hxx.trans h1)
  have hps : bern x' true + bern x' false = 1 := by simp [bern]; ring
  have hqs : bern x true + bern x false = 1 := by simp [bern]; ring
  have e : heat (fun _ _ m' => bern x m') (indep (bern x') half) =
      (bern x true * log (bern x true) + bern x false * log (bern x false))
      - (bern x' true * log (bern x true) + bern x' false * log (bern x false)) := by
    unfold heat indep half
    simp_rw [log_div (hq _).ne' (hq _).ne']
    simp only [Fintype.sum_bool]
    linear_combination
      (bern x true * log (bern x true) + bern x false * log (bern x false)) * hps
      - (bern x' true * log (bern x true) + bern x' false * log (bern x false)) * hqs
  have hH : ∀ y : ℝ, H (bern y) =
      -(bern y true * log (bern y true) + bern y false * log (bern y false)) := by
    intro y; simp [H]
  have kl : ∀ b, bern x' b * (log (bern x' b) - log (bern x b)) ≤
      (bern x' b - bern x b) ^ 2 / bern x b + (bern x' b - bern x b) := by
    intro b
    have h := log_le_sub_one_of_pos (div_pos (hp b) (hq b))
    rw [log_div (hp b).ne' (hq b).ne'] at h
    have h2 := mul_le_mul_of_nonneg_left h (hp b).le
    have e2 : bern x' b * (bern x' b / bern x b - 1) =
        (bern x' b - bern x b) ^ 2 / bern x b + (bern x' b - bern x b) := by
      have := (hq b).ne'
      field_simp; ring
    linarith
  have kt := kl true
  have kf := kl false
  have dt : bern x' true - bern x true = x - x' := by simp [bern]
  have df : bern x' false - bern x false = -(x - x') := by simp [bern]
  have qt : (x - x') ^ 2 / bern x true ≤ 4 * (x - x') ^ 2 := by
    rw [div_le_iff₀ (hq true)]
    have : (1 / 4 : ℝ) ≤ bern x true := by simp [bern]; linarith
    nlinarith [sq_nonneg (x - x')]
  have qf : (x - x') ^ 2 / bern x false ≤ 2 * (x - x') ^ 2 := by
    rw [div_le_iff₀ (hq false)]
    have : (1 / 2 : ℝ) ≤ bern x false := by simp [bern]; linarith
    nlinarith [sq_nonneg (x - x')]
  rw [dt] at kt
  rw [df, neg_sq] at kf
  rw [e, hH, hH]
  linarith

/-- The toggle, applied to a memory independent of a fair world bit, leaves the memory fair. -/
lemma marg₁_push_toggle {p : Bool → ℝ} (hp : IsPMF p) :
    marg₁ (push toggle.K (indep p half)) = bern 0 := by
  have := hp.2; rw [Fintype.sum_bool] at this
  funext m'; cases m' <;> simp [marg₁, push, toggle, indep, half, bern] <;> linarith

lemma push_resample {x : ℝ} {p : Bool → ℝ} (hp : IsPMF p) :
    push (fun _ _ m' => bern x m') (indep p half) = indep (bern x) half := by
  funext m' w; simp only [push, indep]
  rw [← sum_mul, ← sum_mul, hp.2]; ring

/-- Relaxing a memory that is independent of the world teaches it nothing. -/
lemma learned_resample {x : ℝ} (h0 : 0 ≤ x) (h1 : x ≤ 1 / 4) {p : Bool → ℝ} (hp : IsPMF p) :
    learned (fun _ _ m' => bern x m') (indep p half) = 0 := by
  unfold learned
  rw [push_resample hp, info_indep (bern_pmf h0 h1) half_pmf, info_indep hp half_pmf, sub_zero]

/-- The amount learned per cycle, in nats: `(3/4) log 3 - log 2 > 0`. -/
noncomputable def cycleGain : ℝ := 3 / 4 * log 3 - log 2

lemma cycleGain_pos : 0 < cycleGain := by
  have : log ((2 : ℝ) ^ 4) < log ((3 : ℝ) ^ 3) := log_lt_log (by norm_num) (by norm_num)
  rw [log_pow, log_pow] at this; push_cast at this
  unfold cycleGain; linarith

lemma log_three_quarters : log (3 / 4 : ℝ) = log 3 - 2 * log 2 := by
  rw [log_div (by norm_num) (by norm_num), show (4 : ℝ) = 2 ^ 2 by norm_num, log_pow]
  push_cast; ring

lemma H_bern_zero : H (bern 0) = log 2 := by
  simp only [H, bern, Fintype.sum_bool]; norm_num [log_half]; ring

lemma H_bern_quarter : H (bern (1 / 4)) = log 2 - cycleGain := by
  simp only [H, bern, Fintype.sum_bool, cycleGain]
  norm_num [log_quarter, log_three_quarters]
  ring

/-- Reading a fair bit with the toggle into a memory with law `bern (1/4)` learns `cycleGain`. -/
lemma learned_toggle_quarter : learned toggle.K (indep (bern (1 / 4)) half) = cycleGain := by
  have e38 : log (3 / 8 : ℝ) = log 3 - 3 * log 2 := by
    rw [log_div (by norm_num) (by norm_num), show (8 : ℝ) = 2 ^ 3 by norm_num, log_pow]
    push_cast; ring
  have e18 : log (1 / 8 : ℝ) = -(3 * log 2) := by
    rw [log_div (by norm_num) (by norm_num), show (8 : ℝ) = 2 ^ 3 by norm_num, log_pow, log_one]
    push_cast; ring
  simp only [learned, info, H, H₂, marg₁, marg₂, push, toggle, indep, half, bern, cycleGain,
    Fintype.sum_bool]
  norm_num [-one_div]
  norm_num [e38, e18, log_half, log_quarter, log_three_quarters, -one_div]
  ring

/-- Erasure level after `k` of `N` equal relaxation steps: from `0` (fair) to `1/4`. -/
noncomputable def lvl (N k : ℕ) : ℝ := ((min k N : ℕ) : ℝ) / (4 * N)

lemma lvl_nonneg (N k : ℕ) : 0 ≤ lvl N k := by unfold lvl; positivity

lemma lvl_le (N k : ℕ) : lvl N k ≤ 1 / 4 := by
  unfold lvl
  rcases Nat.eq_zero_or_pos N with h | h
  · simp [h]
  · have hN : (0 : ℝ) < N := by exact_mod_cast h
    rw [div_le_iff₀ (by positivity)]
    have : ((min k N : ℕ) : ℝ) ≤ N := by exact_mod_cast min_le_right k N
    linarith

lemma lvl_zero (N : ℕ) : lvl N 0 = 0 := by simp [lvl]

lemma lvl_last {N : ℕ} (hN : 1 ≤ N) : lvl N N = 1 / 4 := by
  have : (0 : ℝ) < N := by exact_mod_cast hN
  unfold lvl; rw [min_self]; field_simp

lemma lvl_step {N k : ℕ} (hk : k < N) : lvl N (k + 1) - lvl N k = 1 / (4 * N) := by
  have hN : (0 : ℝ) < N := by exact_mod_cast (Nat.zero_lt_of_lt hk)
  unfold lvl
  rw [min_eq_left (by omega : k + 1 ≤ N), min_eq_left hk.le]
  push_cast; field_simp; ring

/-- The phase before `φ` in a cycle of length `N + 1`. -/
def prevPhase (N φ : ℕ) : ℕ := if φ = 0 then N else φ - 1

lemma prevPhase_succ_mod (N t : ℕ) : prevPhase N ((t + 1) % (N + 1)) = t % (N + 1) := by
  have hr : t % (N + 1) < N + 1 := Nat.mod_lt _ (Nat.succ_pos N)
  have e : (t + 1) % (N + 1) = (t % (N + 1) + 1) % (N + 1) := by simp [Nat.add_mod]
  rw [e]
  rcases Nat.lt_or_ge (t % (N + 1)) N with h | h
  · rw [Nat.mod_eq_of_lt (by omega)]; simp [prevPhase]
  · have : t % (N + 1) = N := by omega
    rw [this, Nat.mod_self]; simp [prevPhase]

/-- Update applied in phase `φ`: read with the toggle in phase `0`, then relax step by step. -/
noncomputable def cycleU (N φ : ℕ) : Update Bool Bool :=
  if φ = 0 then toggle else resample (lvl N φ) (lvl_nonneg N φ) (lvl_le N φ)

/-- Joint law in phase `φ`: the memory, at the level the previous phase left it, is independent
of a fresh fair world bit. -/
noncomputable def cycleJ (N φ : ℕ) : Bool → Bool → ℝ :=
  indep (bern (lvl N (prevPhase N φ))) half

/-- **The learn-and-clear cycle.** One step reads a fresh fair bit with the toggle (no heat); the
next `N` steps relax the memory from a fair bit back to the law `bern (1/4)`, slowly. Then a new
bit arrives and the cycle repeats. -/
noncomputable def cycleRun (N : ℕ) : Run Bool Bool where
  U t := cycleU N (t % (N + 1))
  j t := cycleJ N (t % (N + 1))
  law t := indep_law (bern_pmf (lvl_nonneg _ _) (lvl_le _ _)) half_pmf
  memory_kept t := by
    simp only [cycleJ]
    rw [marg₁_indep half_pmf.2, prevPhase_succ_mod]
    have hp := bern_pmf (lvl_nonneg N (prevPhase N (t % (N + 1)))) (lvl_le N _)
    unfold cycleU
    split
    · next h => rw [marg₁_push_toggle hp, h, lvl_zero]
    · show _ = marg₁ (push (fun _ _ m' => bern (lvl N (t % (N + 1))) m') _)
      rw [push_resample hp, marg₁_indep half_pmf.2]

/-- Sum of a function of the phase over `m` whole cycles. -/
lemma sum_cycles (F : ℕ → ℝ) (L m : ℕ) :
    ∑ t ∈ range (m * L), F (t % L) = m * ∑ i ∈ range L, F i := by
  induction m with
  | zero => simp
  | succ m ih =>
    rw [Nat.succ_mul, sum_range_add, ih]
    have : ∑ x ∈ range L, F ((m * L + x) % L) = ∑ i ∈ range L, F i :=
      sum_congr rfl fun x hx => by
        rw [Nat.mul_add_mod_self_right, Nat.mod_eq_of_lt (mem_range.mp hx)]
    rw [this]; push_cast; ring

/-- Learning over one cycle is exactly `cycleGain`. -/
lemma cycle_learned {N : ℕ} (hN : 1 ≤ N) :
    ∑ i ∈ range (N + 1), learned (cycleU N i).K (cycleJ N i) = cycleGain := by
  rw [sum_range_succ']
  have h0 : learned (cycleU N 0).K (cycleJ N 0) = cycleGain := by
    simp only [cycleU, cycleJ, prevPhase, if_true]
    rw [lvl_last hN]; exact learned_toggle_quarter
  have hk : ∀ k ∈ range N, learned (cycleU N (k + 1)).K (cycleJ N (k + 1)) = 0 := by
    intro k _
    simp only [cycleU, cycleJ, Nat.succ_ne_zero, if_false]
    exact learned_resample (lvl_nonneg _ _) (lvl_le _ _) (bern_pmf (lvl_nonneg _ _) (lvl_le _ _))
  rw [sum_congr rfl hk, h0]; simp

/-- Heat over one cycle is at most `cycleGain + 3 / (8 N)`. -/
lemma cycle_heat {N : ℕ} (hN : 1 ≤ N) :
    ∑ i ∈ range (N + 1), heat (cycleU N i).K (cycleJ N i) ≤ cycleGain + 3 / (8 * N) := by
  have hN' : (0 : ℝ) < N := by exact_mod_cast hN
  rw [sum_range_succ']
  have h0 : heat (cycleU N 0).K (cycleJ N 0) = 0 := by
    simp only [cycleU, if_true]; exact heat_toggle _
  have hk : ∀ k ∈ range N, heat (cycleU N (k + 1)).K (cycleJ N (k + 1)) ≤
      (H (bern (lvl N k)) - H (bern (lvl N (k + 1)))) + 6 * (1 / (4 * N)) ^ 2 := by
    intro k hk
    have hlt := mem_range.mp hk
    have hs := lvl_step hlt
    simp only [cycleU, cycleJ, prevPhase, Nat.succ_ne_zero, if_false, Nat.add_sub_cancel]
    have := heat_resample_le (lvl_nonneg N k) (by linarith [show (0:ℝ) < 1 / (4 * N) by positivity])
      (lvl_le N (k + 1))
    rw [hs] at this
    exact this
  have hsum := sum_le_sum hk
  rw [sum_add_distrib, sum_range_sub', sum_const, card_range, nsmul_eq_mul, lvl_zero,
    lvl_last hN, H_bern_zero, H_bern_quarter] at hsum
  have e : (N : ℝ) * (6 * (1 / (4 * N)) ^ 2) = 3 / (8 * N) := by field_simp; ring
  rw [e] at hsum
  rw [h0]; linarith

/-- **T6 · The constant cannot be improved.** `total_learned_le` says: learning (nats) is at most
`1 ×` heat (in `k_B T`) plus a constant. For every `c < 1` there is a one-bit learner for which
no bound `learning ≤ c × heat + B` holds, whatever the constant `B`. In bits per second: the
`k_B T ln 2` in `energy_bound` cannot be replaced by anything smaller. -/
theorem energy_constant_optimal {c : ℝ} (hc0 : 0 ≤ c) (hc1 : c < 1) :
    ∃ R : Run Bool Bool, ∀ B : ℝ, ∃ n : ℕ,
      c * ∑ t ∈ range n, heat (R.U t).K (R.j t) + B < ∑ t ∈ range n, learned (R.U t).K (R.j t) := by
  have hg := cycleGain_pos
  obtain ⟨N, hN⟩ := exists_nat_gt (max 1 (3 * c / (8 * ((1 - c) * cycleGain))))
  have hN1 : (1 : ℝ) < N := lt_of_le_of_lt (le_max_left _ _) hN
  have hNpos : (0 : ℝ) < N := by linarith
  have hNnat : 1 ≤ N := by exact_mod_cast hN1.le
  have hN2 : 3 * c / (8 * ((1 - c) * cycleGain)) < N := lt_of_le_of_lt (le_max_right _ _) hN
  have hden : 0 < 8 * ((1 - c) * cycleGain) := by
    have := mul_pos (sub_pos.mpr hc1) hg; linarith
  have hgap : 0 < cycleGain - c * (cycleGain + 3 / (8 * N)) := by
    rw [div_lt_iff₀ hden] at hN2
    have e : c * (3 / (8 * N)) = 3 * c / (8 * N) := by ring
    have h3 : 3 * c / (8 * N) < (1 - c) * cycleGain := by
      rw [div_lt_iff₀ (by positivity)]; nlinarith
    nlinarith
  refine ⟨cycleRun N, fun B => ?_⟩
  obtain ⟨m, hm⟩ := exists_nat_gt (B / (cycleGain - c * (cycleGain + 3 / (8 * N))))
  rw [div_lt_iff₀ hgap] at hm
  refine ⟨m * (N + 1), ?_⟩
  have hL : ∑ t ∈ range (m * (N + 1)), learned ((cycleRun N).U t).K ((cycleRun N).j t) =
      m * cycleGain := by
    rw [← cycle_learned hNnat]
    exact sum_cycles (fun i => learned (cycleU N i).K (cycleJ N i)) (N + 1) m
  have hH : ∑ t ∈ range (m * (N + 1)), heat ((cycleRun N).U t).K ((cycleRun N).j t) ≤
      m * (cycleGain + 3 / (8 * N)) := by
    have := sum_cycles (fun i => heat (cycleU N i).K (cycleJ N i)) (N + 1) m
    have h2 := mul_le_mul_of_nonneg_left (cycle_heat hNnat) (Nat.cast_nonneg m)
    calc _ = _ := this
      _ ≤ _ := h2
  rw [hL]
  have := mul_le_mul_of_nonneg_left hH hc0
  nlinarith

end Tight

/-! ## 10. Staleness: learning lasts only while the world keeps moving -/

section Staleness

/-- Mutual information is non-negative. -/
theorem info_nonneg {A B : Type} [Fintype A] [Fintype B] {j : A → B → ℝ} (hj : IsLaw j) :
    0 ≤ info j := by
  have h := strong_subadditivity (fun a b (_ : Unit) => j a b) (fun a b _ => hj.1 a b)
  simp only [H₃, H₂, H, Finset.univ_unique, Finset.sum_singleton] at h
  rw [hj.2] at h
  simp only [log_one, mul_zero, neg_zero, add_zero] at h
  unfold info H H₂ marg₁ marg₂
  linarith

/-- A pair is at least as uncertain as its second member. -/
lemma H_marg₂_le {A B : Type} [Fintype A] [Fintype B] {j : A → B → ℝ} (hj : IsLaw j) :
    H (marg₂ j) ≤ H₂ j := by
  unfold H H₂ marg₂
  rw [neg_le_neg_iff, sum_comm]
  refine sum_le_sum fun b _ => ?_
  rw [sum_mul]
  refine sum_le_sum fun a _ => ?_
  rcases (hj.1 a b).eq_or_lt with h | h
  · rw [← h]; simp
  · exact mul_le_mul_of_nonneg_left (log_le_log h
      (single_le_sum (f := fun a => j a b) (fun x _ => hj.1 x b) (mem_univ a))) h.le

/-- A pair is at least as uncertain as its first member. -/
lemma H_marg₁_le {A B : Type} [Fintype A] [Fintype B] {j : A → B → ℝ} (hj : IsLaw j) :
    H (marg₁ j) ≤ H₂ j := by
  unfold H H₂ marg₁
  rw [neg_le_neg_iff]
  refine sum_le_sum fun a _ => ?_
  rw [sum_mul]
  refine sum_le_sum fun b _ => ?_
  rcases (hj.1 a b).eq_or_lt with h | h
  · rw [← h]; simp
  · exact mul_le_mul_of_nonneg_left (log_le_log h
      (single_le_sum (f := fun b => j a b) (fun x _ => hj.1 a x) (mem_univ b))) h.le

lemma info_le_H₁ {A B : Type} [Fintype A] [Fintype B] {j : A → B → ℝ} (hj : IsLaw j) :
    info j ≤ H (marg₁ j) := by
  have := H_marg₂_le hj; unfold info; linarith

lemma info_le_H₂ {A B : Type} [Fintype A] [Fintype B] {j : A → B → ℝ} (hj : IsLaw j) :
    info j ≤ H (marg₂ j) := by
  have := H_marg₁_le hj; unfold info; linarith

/-- **Data processing for the world's own motion.** If the second variable is passed through a
stochastic kernel `T` that does not look at the first, the information they share cannot rise. -/
theorem info_postprocess_le {A B C : Type} [Fintype A] [Fintype B] [Fintype C]
    {j : A → B → ℝ} (hj : IsLaw j) (T : B → C → ℝ) (hT0 : ∀ b c, 0 ≤ T b c)
    (hT1 : ∀ b, ∑ c, T b c = 1) :
    info (fun a c => ∑ b, j a b * T b c) ≤ info j := by
  have ssa := strong_subadditivity (fun a b c => j a b * T b c)
    (fun a b c => mul_nonneg (hj.1 a b) (hT0 b c))
  have hterm : ∀ a b c, j a b * T b c * log (j a b * T b c) =
      T b c * (j a b * log (j a b)) + j a b * (T b c * log (T b c)) := by
    intro a b c
    rcases eq_or_ne (j a b) 0 with h | h
    · simp [h]
    rcases eq_or_ne (T b c) 0 with h' | h'
    · simp [h']
    rw [log_mul h h']; ring
  have hterm2 : ∀ b c, marg₂ j b * T b c * log (marg₂ j b * T b c) =
      T b c * (marg₂ j b * log (marg₂ j b)) + marg₂ j b * (T b c * log (T b c)) := by
    intro b c
    rcases eq_or_ne (marg₂ j b) 0 with h | h
    · simp [h]
    rcases eq_or_ne (T b c) 0 with h' | h'
    · simp [h']
    rw [log_mul h h']; ring
  -- `H(A,B,C) = H(A,B) + S` and `H(B,C) = H(B) + S`, with `S` the mean entropy of `T`
  have m3 : H₃ (fun a b c => j a b * T b c) =
      H₂ j - ∑ b, marg₂ j b * ∑ c, T b c * log (T b c) := by
    unfold H₃ H₂
    simp_rw [hterm, sum_add_distrib, ← sum_mul, ← mul_sum, hT1, one_mul]
    rw [show ∑ a, ∑ b, j a b * ∑ c, T b c * log (T b c) =
      ∑ b, ∑ a, j a b * ∑ c, T b c * log (T b c) from sum_comm]
    simp_rw [← sum_mul]
    simp only [marg₂]; ring
  have m2 : H₂ (fun b c => ∑ a, j a b * T b c) =
      H (marg₂ j) - ∑ b, marg₂ j b * ∑ c, T b c * log (T b c) := by
    have e : (fun b c => ∑ a, j a b * T b c) = fun b c => marg₂ j b * T b c := by
      funext b c; simp only [marg₂]; rw [sum_mul]
    rw [e]
    unfold H₂ H
    simp_rw [hterm2, sum_add_distrib, ← sum_mul, ← mul_sum, hT1, one_mul]
    ring
  have eA : marg₁ (fun a c => ∑ b, j a b * T b c) = marg₁ j := by
    funext a; simp only [marg₁]; rw [sum_comm]
    exact sum_congr rfl fun b _ => by rw [← mul_sum, hT1, mul_one]
  have eC : marg₂ (fun a c => ∑ b, j a b * T b c) = fun c => ∑ a, ∑ b, j a b * T b c := rfl
  rw [m3, m2] at ssa
  unfold info
  rw [eA, eC]
  linarith

variable {M W : Type} [Fintype M] [Fintype W]

/-- **Staleness** in step `t` (nats): the drop in information between the law just after the
update and the law at the next step, `I(M';W) - I(M';W_next)`. It is a loss (never negative) when
the world moves by its own kernel (`stale_nonneg_of_autonomous`). A `Run` does not force that: if
the world moves in a way that depends on the memory, staleness can be negative
(`stale_can_be_negative`). -/
noncomputable def stale (R : Run M W) (t : ℕ) : ℝ :=
  info (push (R.U t).K (R.j t)) - info (R.j (t + 1))

/-- **Bookkeeping identity (definitional).** Over any run, total learning equals total staleness
plus the change in what the memory holds. This is a telescoping sum of the definitions. -/
theorem total_learned_eq_stale (R : Run M W) (n : ℕ) :
    ∑ t ∈ range n, learned (R.U t).K (R.j t) =
      ∑ t ∈ range n, stale R t + (info (R.j n) - info (R.j 0)) := by
  induction n with
  | zero => simp
  | succ n ih => rw [sum_range_succ, sum_range_succ, ih]; unfold learned stale; ring

lemma nonempty_of_run (R : Run M W) : Nonempty M ∧ Nonempty W := by
  have h := (R.law 0).2
  constructor
  · by_contra hne; rw [not_nonempty_iff] at hne; simp at h
  · by_contra hne; rw [not_nonempty_iff] at hne; simp at h

/-- Total learning is at most total staleness plus what one memory, or one world state, can
hold. Read with care: staleness is a loss only when the world moves by its own kernel
(`stale_nonneg_of_autonomous`); otherwise the sum can contain negative terms. -/
theorem total_learned_le_stale (R : Run M W) (n : ℕ) :
    ∑ t ∈ range n, learned (R.U t).K (R.j t) ≤
      ∑ t ∈ range n, stale R t + min (log (Fintype.card M)) (log (Fintype.card W)) := by
  obtain ⟨hM, hW⟩ := nonempty_of_run R
  have h0 := info_nonneg (R.law 0)
  have h1 := (info_le_H₁ (R.law n)).trans (H_le_log_card (marg₁_pmf (R.law n)))
  have h2 := (info_le_H₂ (R.law n)).trans (H_le_log_card (marg₂_pmf (R.law n)))
  rw [total_learned_eq_stale]
  have := le_min h1 h2
  linarith

/-- **A joint law that is carried forward unchanged.** If from step 0 on the joint law after each
update is carried to the next step as it is (the world does nothing between updates), total
learning is at most `log |W|` however long the run. No energy appears in the statement: the
bound holds for every update sequence. -/
theorem static_world_learning_bounded (R : Run M W)
    (hstatic : ∀ t, R.j (t + 1) = push (R.U t).K (R.j t)) (n : ℕ) :
    ∑ t ∈ range n, learned (R.U t).K (R.j t) ≤ log (Fintype.card W) := by
  have h := total_learned_le_stale R n
  have hz : ∑ t ∈ range n, stale R t = 0 :=
    sum_eq_zero fun t _ => by unfold stale; rw [hstatic t, sub_self]
  rw [hz, zero_add] at h
  exact h.trans (min_le_right _ _)

/-- **A world that moves by itself.** If the world's next state depends only on its present
state, through a stochastic kernel `T` that does not look at the memory, staleness is never
negative: the world's own motion can only erase what the memory knows about it. -/
theorem stale_nonneg_of_autonomous (R : Run M W) (t : ℕ) (T : W → W → ℝ)
    (hT0 : ∀ w w', 0 ≤ T w w') (hT1 : ∀ w, ∑ w', T w w' = 1)
    (hmove : R.j (t + 1) = fun m w' => ∑ w, push (R.U t).K (R.j t) m w * T w w') :
    0 ≤ stale R t := by
  unfold stale
  rw [hmove]
  have := info_postprocess_le (push_law (R.U t) (R.law t)) T hT0 hT1
  linarith

/-- T1 with the memory entropies kept. -/
lemma total_learned_le_entropy (R : Run M W) (n : ℕ) :
    ∑ t ∈ range n, learned (R.U t).K (R.j t) ≤
      ∑ t ∈ range n, heat (R.U t).K (R.j t) + (H (marg₁ (R.j n)) - H (marg₁ (R.j 0))) := by
  induction n with
  | zero => simp
  | succ n ih =>
    rw [sum_range_succ, sum_range_succ]
    have := learned_le_heat_add_memory (R.U n) (R.law n)
    rw [← R.memory_kept n] at this; linarith

/-- Total staleness is at most total heat plus `log |M|` (nats; heat in units of `k_B T`, by the
local-detailed-balance reading of `heat` stated in the header). -/
theorem total_stale_le_heat (R : Run M W) (n : ℕ) :
    ∑ t ∈ range n, stale R t ≤
      ∑ t ∈ range n, heat (R.U t).K (R.j t) + log (Fintype.card M) := by
  obtain ⟨hM, _⟩ := nonempty_of_run R
  have h1 := total_learned_le_entropy R n
  have h2 := total_learned_eq_stale R n
  have h3 := info_nonneg (R.law n)
  have h4 := info_le_H₁ (R.law 0)
  have h5 := H_le_log_card (marg₁_pmf (R.law n))
  linarith

/-- **Staleness rate against heat rate.** Staleness rate (bits per second)
`≤ P / (k_B T ln 2) + log₂|M| / (n dt)`, a rescaling of `total_stale_le_heat`. It reads as a cost
of staying current only for a world that moves by its own kernel, where staleness is a loss. -/
theorem cost_of_staying_current (R : Run M W) (n : ℕ) (kB T dt P : ℝ)
    (hn : 1 ≤ n) (hkB : 0 < kB) (hT : 0 < T) (hdt : 0 < dt)
    (hP : kB * T * ∑ t ∈ range n, heat (R.U t).K (R.j t) ≤ P * (n * dt)) :
    (∑ t ∈ range n, stale R t) / log 2 / (n * dt) ≤
      P / (kB * T * log 2) + log (Fintype.card M) / log 2 / (n * dt) :=
  rate_of_total hn hkB hT hdt (total_stale_le_heat R n) hP

/-- An update that does nothing. -/
def idUpdate : Update Bool Bool where
  K := fun _ m m' => if m = m' then 1 else 0
  nonneg := fun _ m m' => by split_ifs <;> norm_num
  total := fun _ m => by cases m <;> simp
  rev := fun _ m m' h => by
    by_cases e : m = m'
    · subst e; simp
    · simp [e] at h

/-- **Counterexample to "staleness is always a loss".** A run in which the memory starts
independent of the world, the update does nothing, and the world then copies the memory. All
fields of `Run` hold, and staleness in step 0 is `-log 2`: information rose because the world
moved toward the memory. So staleness is a loss only under a further condition, such as the one
in `stale_nonneg_of_autonomous`. -/
theorem stale_can_be_negative : ∃ R : Run Bool Bool, stale R 0 < 0 := by
  have hp : push idUpdate.K (fun _ _ : Bool => (1 / 4 : ℝ)) = fun _ _ => (1 / 4 : ℝ) := by
    funext m w; cases m <;> simp [push, idUpdate]
  have hd : push idUpdate.K (fun a b : Bool => if a = b then (1 / 2 : ℝ) else 0)
      = fun a b => if a = b then (1 / 2 : ℝ) else 0 := by
    funext m w; cases m <;> cases w <;> simp [push, idUpdate]
  have e0 : info (fun _ _ : Bool => (1 / 4 : ℝ)) = 0 := by
    have : (fun _ _ : Bool => (1 / 4 : ℝ)) = indep (fun _ => 1 / 2) (fun _ => 1 / 2) := by
      funext a b; norm_num [indep]
    rw [this]; exact info_indep uniform_pmf uniform_pmf
  refine ⟨{ U := fun _ => idUpdate
            j := fun t => if t = 0 then (fun _ _ => 1 / 4) else
              (fun a b => if a = b then 1 / 2 else 0)
            law := fun t => by
              split_ifs
              · exact uniform_law
              · exact ⟨fun a b => by dsimp only; split_ifs <;> norm_num, by norm_num [Fintype.sum_bool]⟩
            memory_kept := fun t => by
              by_cases h : t = 0
              · subst h; simp only [if_true, if_false, zero_add, one_ne_zero]
                rw [hp]; funext m; cases m <;> norm_num [marg₁, Fintype.sum_bool]
              · simp only [h, Nat.succ_ne_zero, if_false]; rw [hd] }, ?_⟩
  simp only [stale, if_true, zero_add, one_ne_zero, if_false]
  rw [hp, e0, info_diag]
  have := log_pos (by norm_num : (1 : ℝ) < 2); linarith

/-- Non-vacuity: there is a run on bits whose staleness is the same positive amount in every
step (the witness is the copier run). -/
theorem staleness_exists :
    ∃ (R : Run Bool Bool) (c : ℝ), 0 < c ∧ ∀ t, stale R t = c := by
  refine ⟨copierRun, learned copier.K (fun _ _ => 1 / 4), copier_learns, fun t => ?_⟩
  have e : info (fun _ _ : Bool => (1 / 4 : ℝ)) = 0 := by
    have : (fun _ _ : Bool => (1 / 4 : ℝ)) = indep (fun _ => 1 / 2) (fun _ => 1 / 2) := by
      funext a b; norm_num [indep]
    rw [this]; exact info_indep uniform_pmf uniform_pmf
  simp only [stale, learned, copierRun, e, sub_zero]

end Staleness

/-! ## 11. Sanity checks -/

/-- Heat is not zero by definition: a memory bit that settles to `false` with probability `3/4`
and to `true` with probability `1/4`, started in `true`, gives off `(3/4) log 3 > 0`. -/
example (K : Unit → Bool → Bool → ℝ) (h : ∀ m m', K () m m' = if m' then 1 / 4 else 3 / 4) :
    heat K (fun m _ => if m then 1 else 0) = 3 / 4 * log 3 := by
  norm_num [heat, h, Fintype.sum_bool]

/-- Worked numbers: one watt at 300 K, `k_B = 1.380649e-23`, allows less than `3.5e20` bits per
second, using `log 2 > 0.69`. An upper limit, not a prediction. -/
example (h : (0.69 : ℝ) < log 2) : 1 / (1.380649e-23 * 300 * log 2) < (3.5e20 : ℝ) := by
  rw [div_lt_iff₀ (by positivity)]; nlinarith

/-! ## 12. Richness: what there is to know, the ceiling, and effective modes -/

section Richness


/-- **R1.** No memory can hold more about a world than the log of the number of states the world
can be in. -/
theorem info_le_log_card_world {M W : Type} [Fintype M] [Fintype W] [Nonempty W]
    {j : M → W → ℝ} (hj : IsLaw j) : info j ≤ log (Fintype.card W) :=
  (info_le_H₂ hj).trans (H_le_log_card (marg₂_pmf hj))

/-- A world of `n` two-state parts has `2 ^ n` states, so its log-count is `n log 2`. -/
lemma log_card_parts (n : ℕ) : log (Fintype.card (Fin n → Bool) : ℝ) = n * log 2 := by
  have h : (Fintype.card (Fin n → Bool) : ℝ) = 2 ^ n := by simp
  rw [h, log_pow]

/-- Each added part doubles the number of world states: the state count is exponential in the
number of parts. -/
theorem states_double (n : ℕ) :
    Fintype.card (Fin (n + 1) → Bool) = 2 * Fintype.card (Fin n → Bool) := by
  simp [pow_succ, mul_comm]

/-- **R2.** What can be known about a world of `n` two-state parts is at most `n` bits
(`n log 2` nats). -/
theorem info_le_parts {M : Type} [Fintype M] (n : ℕ) {j : M → (Fin n → Bool) → ℝ}
    (hj : IsLaw j) : info j ≤ n * log 2 := by
  have := info_le_log_card_world hj
  rwa [log_card_parts] at this

/-- A memory that is a perfect copy of a uniformly distributed world. -/
noncomputable def copyLaw (A : Type) [Fintype A] [DecidableEq A] : A → A → ℝ :=
  fun a b => if a = b then (Fintype.card A : ℝ)⁻¹ else 0

/-- The perfect copy is a joint law. -/
lemma copyLaw_law (A : Type) [Fintype A] [DecidableEq A] [Nonempty A] : IsLaw (copyLaw A) := by
  have hc : (Fintype.card A : ℝ) ≠ 0 := by exact_mod_cast Fintype.card_ne_zero
  refine ⟨fun a b => ?_, ?_⟩
  · unfold copyLaw; split_ifs <;> positivity
  · simp [copyLaw, hc]

/-- A perfect copy of a uniform world holds exactly `log |A|`. -/
theorem info_copyLaw (A : Type) [Fintype A] [DecidableEq A] [Nonempty A] :
    info (copyLaw A) = log (Fintype.card A) := by
  have hc : (Fintype.card A : ℝ) ≠ 0 := by exact_mod_cast Fintype.card_ne_zero
  have m1 : marg₁ (copyLaw A) = fun _ => (Fintype.card A : ℝ)⁻¹ := by
    funext a; simp [marg₁, copyLaw]
  have m2 : marg₂ (copyLaw A) = fun _ => (Fintype.card A : ℝ)⁻¹ := by
    funext b; simp [marg₂, copyLaw]
  have hH : H (fun _ : A => (Fintype.card A : ℝ)⁻¹) = log (Fintype.card A) := by
    simp [H, log_inv, hc]
  have h2 : H₂ (copyLaw A) = log (Fintype.card A) := by
    have e : ∀ a : A, ∑ b, copyLaw A a b * log (copyLaw A a b)
        = (Fintype.card A : ℝ)⁻¹ * log ((Fintype.card A : ℝ)⁻¹) := by
      intro a
      rw [Finset.sum_eq_single a]
      · simp [copyLaw]
      · intro b _ hb; simp [copyLaw, Ne.symm hb]
      · simp
    simp [H₂, e, log_inv, hc]
  rw [info, m1, m2, hH, h2]; ring

/-- **R3.** For a world of `n` two-state parts, every memory holds at most `n` bits about it; a
perfect copy of the uniform world (fair, independent parts) holds exactly `n` bits. The upper
limit grows linearly with the number of parts while the number of states grows exponentially
(`states_double`). Equality needs fair independent parts: see `locked_parts_hold_one_bit`. -/
theorem rich_world_capacity (n : ℕ) :
    (∀ (M : Type) [Fintype M] (j : M → (Fin n → Bool) → ℝ), IsLaw j → info j ≤ n * log 2) ∧
    info (copyLaw (Fin n → Bool)) = n * log 2 := by
  refine ⟨fun M _ j hj => info_le_parts n hj, ?_⟩
  rw [info_copyLaw, log_card_parts]

/-- For fair independent parts, one more part adds exactly one bit to what a perfect copy holds. -/
theorem one_more_part_one_more_bit (n : ℕ) :
    info (copyLaw (Fin (n + 1) → Bool)) = info (copyLaw (Fin n → Bool)) + log 2 := by
  rw [(rich_world_capacity (n + 1)).2, (rich_world_capacity n).2]; push_cast; ring

/-- The energy ceiling of T1, in bits per unit time, as a function of power and temperature. -/
noncomputable def ceiling (kB T P : ℝ) : ℝ := P / (kB * T * log 2)

/-- **R4.** More power raises the ceiling. -/
theorem ceiling_mono_power {kB T P P' : ℝ} (hkB : 0 < kB) (hT : 0 < T) (h : P ≤ P') :
    ceiling kB T P ≤ ceiling kB T P' := by
  have := log_pos (by norm_num : (1 : ℝ) < 2)
  unfold ceiling; gcongr

/-- **R5.** A lower temperature raises the ceiling. -/
theorem ceiling_anti_temp {kB T T' P : ℝ} (hkB : 0 < kB) (hT : 0 < T) (hTT : T ≤ T')
    (hP : 0 ≤ P) : ceiling kB T' P ≤ ceiling kB T P := by
  have := log_pos (by norm_num : (1 : ℝ) < 2)
  unfold ceiling; gcongr

/-- **R6.** Cooling from `T` to `T'` at fixed power multiplies the ceiling by exactly `T / T'`.
Near 300 K a few kelvin is about one percent (example below). Large factors need large relative
cooling. -/
theorem ceiling_ratio {kB T T' P : ℝ} (hkB : 0 < kB) (hT : 0 < T) (hT' : 0 < T') (hP : P ≠ 0) :
    ceiling kB T' P / ceiling kB T P = T / T' := by
  have := (log_pos (by norm_num : (1 : ℝ) < 2)).ne'
  unfold ceiling; field_simp

/-- Worked number: cooling from 300 K to 297 K raises the ceiling by less than 1.1 percent. -/
example : (300 : ℝ) / 297 < 1.011 := by norm_num

/-- Effective number of independently varying parts (participation ratio) of non-negative
variances `v`: `(Σ v)² / Σ v²`. -/
noncomputable def modes {ι : Type} [Fintype ι] (v : ι → ℝ) : ℝ := (∑ i, v i) ^ 2 / ∑ i, v i ^ 2

/-- **R7.** The effective number of modes never exceeds the number of parts. -/
theorem modes_le_card {ι : Type} [Fintype ι] (v : ι → ℝ) (h : 0 < ∑ i, v i ^ 2) :
    modes v ≤ Fintype.card ι := by
  unfold modes; rw [div_le_iff₀ h]
  simpa using sq_sum_le_card_mul_sum_sq (s := (univ : Finset ι)) (f := v)

/-- The effective number of modes is at least one. -/
theorem one_le_modes {ι : Type} [Fintype ι] (v : ι → ℝ) (hv : ∀ i, 0 ≤ v i)
    (h : 0 < ∑ i, v i ^ 2) : 1 ≤ modes v := by
  unfold modes; rw [le_div_iff₀ h, one_mul]
  calc ∑ i, v i ^ 2 ≤ ∑ i, v i * ∑ k, v k := sum_le_sum fun i _ => by
        rw [sq]; exact mul_le_mul_of_nonneg_left
          (single_le_sum (fun k _ => hv k) (mem_univ i)) (hv i)
    _ = (∑ i, v i) ^ 2 := by rw [← sum_mul, sq]

/-- Non-vacuity for R7: when every part varies equally, modes equal the number of parts. -/
theorem modes_const {ι : Type} [Fintype ι] [Nonempty ι] {c : ℝ} (hc : 0 < c) :
    modes (fun _ : ι => c) = Fintype.card ι := by
  have hn : (Fintype.card ι : ℝ) ≠ 0 := by exact_mod_cast Fintype.card_ne_zero
  simp [modes]; field_simp

/-- If one part carries all the variation there is one mode, however many parts there are. So a
larger number of parts does not by itself give more modes. -/
theorem modes_single {ι : Type} [Fintype ι] [DecidableEq ι] (i₀ : ι) {c : ℝ} (hc : c ≠ 0) :
    modes (fun i => if i = i₀ then c else 0) = 1 := by
  simp [modes, hc]

/-- No memory can hold more than the log of its own number of states. -/
theorem info_le_log_card_memory {M W : Type} [Fintype M] [Fintype W] [Nonempty M]
    {j : M → W → ℝ} (hj : IsLaw j) : info j ≤ log (Fintype.card M) :=
  (info_le_H₁ hj).trans (H_le_log_card (marg₁_pmf hj))

/-- **R8 · A learner must be as rich as what it fully knows.** A memory that holds everything
about a world (`log |W|`) has at least as many states as the world. -/
theorem memory_must_match_world {M W : Type} [Fintype M] [Fintype W] [Nonempty M] [Nonempty W]
    {j : M → W → ℝ} (hj : IsLaw j) (hfull : info j = log (Fintype.card W)) :
    Fintype.card W ≤ Fintype.card M := by
  have h := info_le_log_card_memory hj
  rw [hfull] at h
  have := (log_le_log_iff (by exact_mod_cast Fintype.card_pos)
    (by exact_mod_cast Fintype.card_pos)).mp h
  exact_mod_cast this

/-- **R9.** With the joint law carried forward unchanged, a world of `n` two-state parts yields at
most `n` bits in total, however long the run. -/
theorem static_rich_world_total {M : Type} [Fintype M] (n : ℕ) (R : Run M (Fin n → Bool))
    (hstatic : ∀ t, R.j (t + 1) = push (R.U t).K (R.j t)) (k : ℕ) :
    ∑ t ∈ range k, learned (R.U t).K (R.j t) ≤ n * log 2 := by
  have := static_world_learning_bounded R hstatic k
  rwa [log_card_parts] at this

/-- A law carried by two points has entropy at most one bit. -/
lemma H_le_log_two_of_two_point {A : Type} [Fintype A] [DecidableEq A] {p : A → ℝ}
    (hp : IsPMF p) {c₁ c₂ : A} (hne : c₁ ≠ c₂) (hsupp : ∀ a, a ≠ c₁ → a ≠ c₂ → p a = 0) :
    H p ≤ log 2 := by
  have hsum : ∀ f : A → ℝ, (∀ a, a ≠ c₁ → a ≠ c₂ → f a = 0) → ∑ a, f a = f c₁ + f c₂ := by
    intro f hf
    rw [← Finset.sum_subset (Finset.subset_univ ({c₁, c₂} : Finset A)) (fun a _ ha => by
      simp only [Finset.mem_insert, Finset.mem_singleton, not_or] at ha
      exact hf a ha.1 ha.2), Finset.sum_pair hne]
  let q : Bool → ℝ := fun b => if b then p c₁ else p c₂
  have hq : IsPMF q := ⟨fun b => by cases b <;> simp [q, hp.1], by
    have := hsum p hsupp
    simp only [Fintype.sum_bool, q]; simp only [if_true, Bool.false_eq_true, if_false]
    rw [← this]; exact hp.2⟩
  have hHq := H_le_log_card hq
  have e : H p = H q := by
    unfold H
    rw [hsum (fun a => p a * log (p a)) (fun a h1 h2 => by simp [hsupp a h1 h2])]
    simp [q]
  rw [e]; simpa using hHq

/-- **Negative control for R3: the parts must vary independently.** If the `n + 1` parts are
locked together (the world is always all-true or all-false), no memory holds more than one bit
about it, however many parts there are. Counting parts is not enough. -/
theorem locked_parts_hold_one_bit (n : ℕ) {M : Type} [Fintype M]
    {j : M → (Fin (n + 1) → Bool) → ℝ} (hj : IsLaw j)
    (hlock : ∀ w, w ≠ (fun _ => true) → w ≠ (fun _ => false) → marg₂ j w = 0) :
    info j ≤ log 2 :=
  (info_le_H₂ hj).trans (H_le_log_two_of_two_point (marg₂_pmf hj)
    (by intro h; have := congrFun h 0; simp at this) hlock)

/-- The locked-world hypothesis can be met. -/
example (n : ℕ) : ∃ j : Unit → (Fin (n + 1) → Bool) → ℝ, IsLaw j ∧
    ∀ w, w ≠ (fun _ => true) → w ≠ (fun _ => false) → marg₂ j w = 0 := by
  classical
  refine ⟨fun _ w => if w = (fun _ => true) then 1 else 0, ⟨fun _ w => by dsimp only; split_ifs <;> norm_num,
    by simp⟩, fun w h _ => by simp [marg₂, h]⟩

end Richness

/-! ## 13. The core statement: what the theorems establish and which premises remain -/

section Core


/-- **C1.** On fresh inputs (the memory is independent of each new reading and world), if the
reading is independent of the world at every step, learning about the world is at most zero in
total. Simple by design: it is T4 with coefficient `D = 0`. Contrast:
`sustained_world_learning_exists`, where the reading carries the world. -/
theorem substitute_teaches_nothing {M Y W : Type} [Fintype M] [Fintype Y] [Fintype W]
    (R : FreshRun M Y W) (a : ℕ → Y → ℝ) (b : ℕ → W → ℝ)
    (ha : ∀ t, IsPMF (a t)) (hb : ∀ t, IsPMF (b t)) (hsub : ∀ t, R.q t = indep (a t) (b t))
    (n : ℕ) : ∑ t ∈ range n, learnedW (R.U t).K (R.pM t) (R.q t) ≤ 0 := by
  have h := total_learnedW_le R le_rfl
    (fun t => by rw [hsub t]; exact isContraction_zero_of_indep (ha t) (hb t)) n
  simpa using h

/-- **C2.** The `n log 2` held by a perfect copy of `n` fair independent parts strictly grows with
`n`. -/
theorem capacity_strictMono : StrictMono (fun n : ℕ => info (copyLaw (Fin n → Bool))) := by
  intro a b h
  simp only [(rich_world_capacity _).2]
  exact mul_lt_mul_of_pos_right (by exact_mod_cast h) (log_pos one_lt_two)

/-- **C3.** For fair independent parts, `k` more parts are exactly `k` more bits in a perfect
copy. -/
theorem parts_gained_bits_gained (n k : ℕ) :
    info (copyLaw (Fin (n + k) → Bool)) - info (copyLaw (Fin n → Bool)) = k * log 2 := by
  rw [(rich_world_capacity (n + k)).2, (rich_world_capacity n).2]; push_cast; ring

/-- **C4 (composition of increasing maps).** WANTS: a value `V` that strictly increases with the
knowledge a perfect copy would hold. Then `V` is strictly larger for more fair independent parts.
The premise is an assumption about the learner, and `V` is applied to an upper limit, not to
what any learner in fact knows. -/
theorem learner_prefers_richer_world {V : ℝ → ℝ} (hV : StrictMono V) {n m : ℕ} (h : n < m) :
    V (info (copyLaw (Fin n → Bool))) < V (info (copyLaw (Fin m → Bool))) :=
  hV (capacity_strictMono h)

/-- WANTS can be met: valuing knowledge itself. -/
example : StrictMono (fun x : ℝ => x) := strictMono_id

/-- Remark (true by definition): a constant value does not distinguish worlds. Shown only to mark
that C4 depends on WANTS. -/
theorem indifferent_learner_has_no_stake (c : ℝ) (n m : ℕ) :
    (fun _ : ℝ => c) (info (copyLaw (Fin n → Bool))) =
      (fun _ : ℝ => c) (info (copyLaw (Fin m → Bool))) := rfl

/-- **Core statement, gathered.** A conjunction of results proved above; each part is elementary.

1. learning is at most the news read, `I(M';W | M)`. News is what the update takes from the
   world beyond what the memory held; it can be positive even when the world does not change
   (re-reading), so it is not by itself "what the world newly supplies". Part 5 covers that.
2. about `n` two-state parts at most `n` bits can be held, with equality for fair independent
   parts;
3. for fair independent parts, `k` more parts are exactly `k` more bits;
4. on fresh inputs, a reading independent of the world teaches nothing about it;
5. with the joint law carried forward unchanged, total learning is at most `log |W|`;
6. under WANTS, the value is strictly larger for more fair independent parts.

Not proven here, because they are facts about the world: RICH (ecosystems with more species have
more independently varying parts), NOSUB (what a living place supplies cannot be had from another
source), RESTORE (restoration adds independent parts). WANTS is a premise about the learner. The
2025 Intelligence Bound remains a conjecture. -/
theorem core_statement :
    (∀ (M W : Type) [Fintype M] [Fintype W] (R : Run M W) (n : ℕ),
      ∑ t ∈ range n, learned (R.U t).K (R.j t) ≤ ∑ t ∈ range n, news (R.U t).K (R.j t)) ∧
    (∀ n : ℕ, (∀ (M : Type) [Fintype M] (j : M → (Fin n → Bool) → ℝ), IsLaw j →
        info j ≤ n * log 2) ∧ info (copyLaw (Fin n → Bool)) = n * log 2) ∧
    (∀ n k : ℕ, info (copyLaw (Fin (n + k) → Bool)) - info (copyLaw (Fin n → Bool))
        = k * log 2) ∧
    (∀ (M Y W : Type) [Fintype M] [Fintype Y] [Fintype W] (R : FreshRun M Y W)
        (a : ℕ → Y → ℝ) (b : ℕ → W → ℝ), (∀ t, IsPMF (a t)) → (∀ t, IsPMF (b t)) →
        (∀ t, R.q t = indep (a t) (b t)) → ∀ n : ℕ,
        ∑ t ∈ range n, learnedW (R.U t).K (R.pM t) (R.q t) ≤ 0) ∧
    (∀ (M W : Type) [Fintype M] [Fintype W] (R : Run M W),
        (∀ t, R.j (t + 1) = push (R.U t).K (R.j t)) → ∀ n : ℕ,
        ∑ t ∈ range n, learned (R.U t).K (R.j t) ≤ log (Fintype.card W)) ∧
    (∀ V : ℝ → ℝ, StrictMono V → ∀ n m : ℕ, n < m →
        V (info (copyLaw (Fin n → Bool))) < V (info (copyLaw (Fin m → Bool)))) :=
  ⟨fun _ _ _ _ R n => total_learned_le_news R n, rich_world_capacity, parts_gained_bits_gained,
   fun _ _ _ _ _ _ R a b ha hb hsub n => substitute_teaches_nothing R a b ha hb hsub n,
   fun _ _ _ _ R hs n => static_world_learning_bounded R hs n,
   fun _ hV _ _ h => learner_prefers_richer_world hV h⟩

end Core

/-! ## 14. Foundation lemmas: loss by simplification, additivity, memory size, the conditional core -/

section Foundation


/-- **F1.** For a given joint law, merging world states by any map `f` never raises the
information the memory holds about the world (data processing with a deterministic map).
Strictness: `collapse_loses_all`. -/
theorem coarse_graining_loses {A B C : Type} [Fintype A] [Fintype B] [Fintype C] [DecidableEq C]
    {j : A → B → ℝ} (hj : IsLaw j) (f : B → C) :
    info (fun a c => ∑ b, if f b = c then j a b else 0) ≤ info j := by
  have h := info_postprocess_le hj (fun b c => if f b = c then 1 else 0)
    (fun b c => by dsimp only; split_ifs <;> norm_num) (fun b => by simp)
  have e : (fun a c => ∑ b, j a b * (if f b = c then (1 : ℝ) else 0))
      = fun a c => ∑ b, if f b = c then j a b else 0 := by
    funext a c; exact sum_congr rfl fun b _ => by split_ifs <;> simp
  rwa [e] at h

/-- Merging the two states of a fair bit into one loses the whole bit: information falls from
`log 2` to `0`. So the loss in F1 can be total. -/
theorem collapse_loses_all :
    info (fun a (c : Unit) => ∑ b : Bool, if (fun _ : Bool => ()) b = c
      then (if a = b then (1 / 2 : ℝ) else 0) else 0) = 0 ∧
    info (fun a b : Bool => if a = b then (1 / 2 : ℝ) else 0) = log 2 := by
  refine ⟨?_, info_diag⟩
  simp only [info, H, H₂, marg₁, marg₂, Fintype.sum_bool, Finset.univ_unique, sum_singleton]
  norm_num

/-- Entropy adds over independent variables. -/
lemma H_prod {A B : Type} [Fintype A] [Fintype B] {p : A → ℝ} {q : B → ℝ}
    (hp : ∑ a, p a = 1) (hq : ∑ b, q b = 1) :
    H (fun x : A × B => p x.1 * q x.2) = H p + H q := by
  unfold H
  rw [Fintype.sum_prod_type]
  have t : ∀ a b, p a * q b * log (p a * q b)
      = q b * (p a * log (p a)) + p a * (q b * log (q b)) := by
    intro a b
    rcases eq_or_ne (p a) 0 with h | h
    · simp [h]
    rcases eq_or_ne (q b) 0 with h' | h'
    · simp [h']
    rw [log_mul h h']; ring
  have e : ∀ a, ∑ b, p a * q b * log (p a * q b)
      = p a * log (p a) + p a * ∑ b, q b * log (q b) := by
    intro a
    simp_rw [t, sum_add_distrib, ← sum_mul, ← mul_sum, hq, one_mul]
  simp_rw [e, sum_add_distrib, ← sum_mul, hp, one_mul]
  ring

/-- Joint entropy as the entropy of the pair. -/
lemma H₂_eq_H {A B : Type} [Fintype A] [Fintype B] (f : A → B → ℝ) :
    H₂ f = H (fun x : A × B => f x.1 x.2) := by
  unfold H₂ H; rw [Fintype.sum_prod_type]

/-- Two (memory, world) pairs side by side, independent of each other. -/
def prodLaw {M₁ M₂ W₁ W₂ : Type} (j₁ : M₁ → W₁ → ℝ) (j₂ : M₂ → W₂ → ℝ) :
    M₁ × M₂ → W₁ × W₂ → ℝ := fun m w => j₁ m.1 w.1 * j₂ m.2 w.2

variable {M₁ M₂ W₁ W₂ : Type} [Fintype M₁] [Fintype M₂] [Fintype W₁] [Fintype W₂]

/-- Two independent pairs form a joint law. -/
lemma prodLaw_law {j₁ : M₁ → W₁ → ℝ} {j₂ : M₂ → W₂ → ℝ} (h₁ : IsLaw j₁) (h₂ : IsLaw j₂) :
    IsLaw (prodLaw j₁ j₂) := by
  refine ⟨fun m w => mul_nonneg (h₁.1 _ _) (h₂.1 _ _), ?_⟩
  simp only [prodLaw, Fintype.sum_prod_type]
  have : ∀ m₁ m₂, ∑ w₁, ∑ w₂, j₁ m₁ w₁ * j₂ m₂ w₂ = (∑ w₁, j₁ m₁ w₁) * ∑ w₂, j₂ m₂ w₂ :=
    fun m₁ m₂ => (Finset.sum_mul_sum _ _ _ _).symm
  simp_rw [this]
  rw [← Finset.sum_mul_sum, h₁.2, h₂.2, mul_one]

omit [Fintype M₁] [Fintype M₂] in
/-- The memory law of two independent pairs is the product of the memory laws. -/
lemma marg₁_prodLaw (j₁ : M₁ → W₁ → ℝ) (j₂ : M₂ → W₂ → ℝ) :
    marg₁ (prodLaw j₁ j₂) = fun m => marg₁ j₁ m.1 * marg₁ j₂ m.2 := by
  funext m; simp only [marg₁, prodLaw, Fintype.sum_prod_type]; exact (Finset.sum_mul_sum _ _ _ _).symm

omit [Fintype W₁] [Fintype W₂] in
/-- The world law of two independent pairs is the product of the world laws. -/
lemma marg₂_prodLaw (j₁ : M₁ → W₁ → ℝ) (j₂ : M₂ → W₂ → ℝ) :
    marg₂ (prodLaw j₁ j₂) = fun w => marg₂ j₁ w.1 * marg₂ j₂ w.2 := by
  funext w; simp only [marg₂, prodLaw, Fintype.sum_prod_type]; exact (Finset.sum_mul_sum _ _ _ _).symm

/-- Joint entropy adds over two independent pairs. -/
lemma H₂_prodLaw {j₁ : M₁ → W₁ → ℝ} {j₂ : M₂ → W₂ → ℝ} (h₁ : IsLaw j₁) (h₂ : IsLaw j₂) :
    H₂ (prodLaw j₁ j₂) = H₂ j₁ + H₂ j₂ := by
  rw [H₂_eq_H, H₂_eq_H j₁, H₂_eq_H j₂,
    ← H_prod (p := fun x : M₁ × W₁ => j₁ x.1 x.2) (q := fun x : M₂ × W₂ => j₂ x.1 x.2)
      (by rw [Fintype.sum_prod_type]; exact h₁.2) (by rw [Fintype.sum_prod_type]; exact h₂.2)]
  unfold H
  rw [neg_inj]
  exact Fintype.sum_equiv (Equiv.prodProdProdComm M₁ M₂ W₁ W₂) _ _ (fun x => by simp [prodLaw])

/-- **F2 · Additivity.** For two independent (memory, world) pairs of any finite kind, the
information in the combined pair is the sum of the two. Controls: `unknown_part_adds_nothing`
and `locked_parts_hold_one_bit`. -/
theorem info_prodLaw {j₁ : M₁ → W₁ → ℝ} {j₂ : M₂ → W₂ → ℝ} (h₁ : IsLaw j₁) (h₂ : IsLaw j₂) :
    info (prodLaw j₁ j₂) = info j₁ + info j₂ := by
  unfold info
  rw [marg₁_prodLaw, marg₂_prodLaw, H_prod (marg₁_pmf h₁).2 (marg₁_pmf h₂).2,
    H_prod (marg₂_pmf h₁).2 (marg₂_pmf h₂).2, H₂_prodLaw h₁ h₂]
  ring

/-- A further independent part that the memory knows something about strictly raises the total. -/
theorem independent_part_adds {j₁ : M₁ → W₁ → ℝ} {j₂ : M₂ → W₂ → ℝ} (h₁ : IsLaw j₁)
    (h₂ : IsLaw j₂) (hpos : 0 < info j₂) : info j₁ < info (prodLaw j₁ j₂) := by
  rw [info_prodLaw h₁ h₂]; linarith

/-- Negative control for F2: a part the memory is independent of adds nothing. A part has to be
read to count. -/
theorem unknown_part_adds_nothing {j₁ : M₁ → W₁ → ℝ} {p : M₂ → ℝ} {q : W₂ → ℝ} (h₁ : IsLaw j₁)
    (hp : IsPMF p) (hq : IsPMF q) : info (prodLaw j₁ (indep p q)) = info j₁ := by
  rw [info_prodLaw h₁ (indep_law hp hq), info_indep hp hq, add_zero]

/-- **F3.** A memory holding `I` nats has at least `exp I` states (so `b` bits need `2 ^ b`). -/
theorem memory_states_ge_exp {M W : Type} [Fintype M] [Fintype W] [Nonempty M]
    {j : M → W → ℝ} (hj : IsLaw j) : exp (info j) ≤ Fintype.card M := by
  have h := info_le_log_card_memory hj
  have hc : (0 : ℝ) < Fintype.card M := by exact_mod_cast Fintype.card_pos
  calc exp (info j) ≤ exp (log (Fintype.card M)) := exp_le_exp.mpr h
    _ = Fintype.card M := exp_log hc

/-- **F4 (composition of increasing maps).** RICH: the number of fair independent parts strictly
increases with species count `s`. WANTS: as in C4. RESTORE: `s < s'`. Then `V` is strictly larger
for `s'`. All three are hypotheses; none is proven. The mathematical content is small: the point
of the statement is to show exactly which premises the core claim rests on. -/
theorem core_conditional (parts : ℕ → ℕ) (hRICH : StrictMono parts) {V : ℝ → ℝ}
    (hWANTS : StrictMono V) {s s' : ℕ} (hRESTORE : s < s') :
    V (info (copyLaw (Fin (parts s) → Bool))) < V (info (copyLaw (Fin (parts s') → Bool))) :=
  learner_prefers_richer_world hWANTS (hRICH hRESTORE)

/-- RICH can be met. -/
example : StrictMono (fun s : ℕ => s) := strictMono_id

/-- Remark (true by definition): if the number of parts does not depend on species count, the
value is the same for every species count. Shown only to mark that F4 depends on RICH. -/
theorem no_gain_without_RICH (c : ℕ) (V : ℝ → ℝ) (s s' : ℕ) :
    V (info (copyLaw (Fin ((fun _ : ℕ => c) s) → Bool)))
      = V (info (copyLaw (Fin ((fun _ : ℕ => c) s') → Bool))) := rfl

end Foundation

end Viridis.FiniteMemoryIntelligenceBound
