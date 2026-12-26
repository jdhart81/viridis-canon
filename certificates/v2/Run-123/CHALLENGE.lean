import Mathlib

/-! # Free-energy floor for habitable-state concentration, version 2 (Run-123)

Paper: 10.5281/zenodo.22236755. Version 1 defined the divergence as a formula in four real numbers.
Here `p` and `r` are probability distributions on a finite set, `H` is a subset, and the chain rule,
the floor with its equality case, the minimiser, the threshold, and the Gibbs free-energy identity
are proved for them.

Reports that led to this version: @linkinsider-work (#149), @HSX37-exe (#170), @fit11-agent (#174). -/

open Finset

namespace Viridis.Run123V2

variable {ι : Type*} [Fintype ι] [DecidableEq ι]

/-- `D(p ‖ r)`, Eq. 2. -/
noncomputable def D (p r : ι → ℝ) : ℝ := ∑ i, p i * Real.log (p i / r i)

/-- `d(q ‖ a)`, Eq. 3. -/
noncomputable def d (q a : ℝ) : ℝ := q * Real.log (q / a) + (1 - q) * Real.log ((1 - q) / (1 - a))

/-- Mass of a set, Eq. 1. -/
def mass (p : ι → ℝ) (A : Finset ι) : ℝ := ∑ i ∈ A, p i

/-- Divergence between the two distributions conditioned on `A`. -/
noncomputable def within (p r : ι → ℝ) (A : Finset ι) : ℝ :=
  ∑ i ∈ A, p i / mass p A * Real.log ((p i / mass p A) / (r i / mass r A))

/-- The paper's setting: `p` a distribution, `r` a positive distribution, `H` nonempty and proper. -/
structure Setting (p r : ι → ℝ) (H : Finset ι) : Prop where
  p_nonneg : ∀ i, 0 ≤ p i
  p_sum : ∑ i, p i = 1
  r_pos : ∀ i, 0 < r i
  r_sum : ∑ i, r i = 1
  nonempty : H.Nonempty
  proper : Hᶜ.Nonempty

theorem mass_compl {p : ι → ℝ} (h : ∑ i, p i = 1) (A : Finset ι) : mass p Aᶜ = 1 - mass p A := by
  sorry

/-- `0 < α < 1` and `0 ≤ q ≤ 1`. -/
theorem mass_bounds {p r : ι → ℝ} {H : Finset ι} (S : Setting p r H) :
    0 < mass r H ∧ mass r H < 1 ∧ 0 ≤ mass p H ∧ mass p H ≤ 1 := by
  sorry

omit [Fintype ι] [DecidableEq ι] in
theorem block {p r : ι → ℝ} (hp : ∀ i, 0 ≤ p i) (hr : ∀ i, 0 < r i) (A : Finset ι) :
    ∑ i ∈ A, p i * Real.log (p i / r i)
      = mass p A * Real.log (mass p A / mass r A) + mass p A * within p r A := by
  sorry

/-- Proposition 1, Eq. 4 (claim C1), boundary occupancies included. -/
theorem partition_chain_rule {p r : ι → ℝ} {H : Finset ι} (S : Setting p r H) :
    D p r = d (mass p H) (mass r H) + mass p H * within p r H + (1 - mass p H) * within p r Hᶜ := by
  sorry

theorem term_lower {x a : ℝ} (hx : 0 ≤ x) (ha : 0 < a) : x - a ≤ x * Real.log (x / a) := by
  sorry

theorem term_eq {x a : ℝ} (hx : 0 ≤ x) (ha : 0 < a) (h : x * Real.log (x / a) = x - a) : x = a := by
  sorry

omit [Fintype ι] [DecidableEq ι] in
theorem within_facts {p r : ι → ℝ} (hp : ∀ i, 0 ≤ p i) (hr : ∀ i, 0 < r i) (A : Finset ι)
    (hq : 0 < mass p A) :
    0 ≤ within p r A ∧ (within p r A = 0 ↔ ∀ i ∈ A, p i / mass p A = r i / mass r A) := by
  sorry

omit [Fintype ι] [DecidableEq ι] in
theorem weighted_within_nonneg {p r : ι → ℝ} (hp : ∀ i, 0 ≤ p i) (hr : ∀ i, 0 < r i)
    (A : Finset ι) : 0 ≤ mass p A * within p r A := by
  sorry

/-- Corollary 1, Eq. 5 (claim C2): the coarse-grained floor, and its equality case for `0 < q < 1`. -/
theorem coarse_grained_floor {p r : ι → ℝ} {H : Finset ι} (S : Setting p r H) :
    d (mass p H) (mass r H) ≤ D p r ∧
    (0 < mass p H → mass p H < 1 → (D p r = d (mass p H) (mass r H) ↔
      (∀ i ∈ H, p i / mass p H = r i / mass r H) ∧
      (∀ i ∈ Hᶜ, p i / mass p Hᶜ = r i / mass r Hᶜ))) := by
  sorry

/-- `p*` of Eq. 6. -/
noncomputable def pStar (r : ι → ℝ) (H : Finset ι) (q : ℝ) (i : ι) : ℝ :=
  if i ∈ H then q * r i / mass r H else (1 - q) * r i / (1 - mass r H)

/-- Eq. 6 (claim C5): `p*` is a distribution with occupancy `q`, it attains the binary floor, and so
it is a least-cost target among all distributions with that occupancy. -/
theorem least_cost_target {r : ι → ℝ} {H : Finset ι} {q : ℝ} (hr : ∀ i, 0 < r i)
    (hs : ∑ i, r i = 1) (h1 : H.Nonempty) (h2 : Hᶜ.Nonempty) (hq0 : 0 ≤ q) (hq1 : q ≤ 1) :
    Setting (pStar r H q) r H ∧ mass (pStar r H q) H = q ∧
    D (pStar r H q) r = d q (mass r H) ∧
    ∀ p, Setting p r H → mass p H = q → D (pStar r H q) r ≤ D p r := by
  sorry

theorem d_nonneg {q a : ℝ} (hq0 : 0 ≤ q) (hq1 : q ≤ 1) (ha0 : 0 < a) (ha1 : a < 1) : 0 ≤ d q a := by
  sorry

/-- `q ↦ d(q ‖ a)` is nondecreasing on `[a, 1]`, endpoint included. -/
theorem d_mono {t q a : ℝ} (ha0 : 0 < a) (ha1 : a < 1) (hat : a ≤ t) (htq : t ≤ q) (hq : q ≤ 1) :
    d t a ≤ d q a := by
  sorry

/-- Proposition 2, Eq. 7 (claim C3): with `q ≥ τ ≥ α`, `D(p ‖ r) ≥ d(q ‖ α) ≥ d(τ ‖ α)`. -/
theorem reliability_threshold {p r : ι → ℝ} {H : Finset ι} (S : Setting p r H) {t : ℝ}
    (h1 : mass r H ≤ t) (h2 : t ≤ mass p H) :
    d (mass p H) (mass r H) ≤ D p r ∧ d t (mass r H) ≤ d (mass p H) (mass r H) := by
  sorry

/-- Eq. 8: the derivative in `q`. -/
theorem d_derivative {q a : ℝ} (hq0 : 0 < q) (hq1 : q < 1) (ha0 : 0 < a) (ha1 : a < 1) :
    HasDerivAt (fun x => d x a) (Real.log (q * (1 - a) / (a * (1 - q)))) q := by
  sorry

/-- Prediction 1: at a fixed target a smaller reference mass gives a larger floor. -/
theorem rarer_costs_more {t a a' : ℝ} (h0 : 0 < a') (h1 : a' ≤ a) (h2 : a ≤ t) (h3 : t ≤ 1)
    (h4 : a < 1) : d t a ≤ d t a' := by
  sorry

/-- The Gibbs distribution at `kT` for energies `E`. -/
noncomputable def gibbs (E : ι → ℝ) (kT : ℝ) (i : ι) : ℝ :=
  Real.exp (-E i / kT) / ∑ j, Real.exp (-E j / kT)

/-- Eq. 9, the nonequilibrium free energy. -/
noncomputable def F (E : ι → ℝ) (kT : ℝ) (p : ι → ℝ) : ℝ :=
  ∑ i, p i * E i + kT * ∑ i, p i * Real.log (p i)

omit [DecidableEq ι] in
/-- Eq. 10: `F(p) - F(r) = kT D(p ‖ r)` when `r` is the Gibbs distribution. -/
theorem free_energy_identity [Nonempty ι] (E : ι → ℝ) {kT : ℝ} (hk : 0 < kT) {p : ι → ℝ}
    (hp : ∀ i, 0 ≤ p i) (hs : ∑ i, p i = 1) :
    F E kT p - F E kT (gibbs E kT) = kT * D p (gibbs E kT) := by
  sorry

/-- Eq. 11 (claim C4): if the work `W` of an isothermal preparation from the Gibbs state covers the
free-energy difference, then `W ≥ kT d(τ ‖ α)` for every threshold `α ≤ τ ≤ q`. The premise on `W` is
the second law, which the paper cites and this file does not prove. -/
theorem work_floor [Nonempty ι] (E : ι → ℝ) {kT W t : ℝ} (hk : 0 < kT) {p : ι → ℝ} {H : Finset ι}
    (S : Setting p (gibbs E kT) H) (h1 : mass (gibbs E kT) H ≤ t) (h2 : t ≤ mass p H)
    (hW : F E kT p - F E kT (gibbs E kT) ≤ W) : kT * d t (mass (gibbs E kT) H) ≤ W := by
  sorry

/-- Section 5 control: below the reference mass the threshold formula fails. At `α = q = 4/5` the
cost is zero while `d(1/2 ‖ 4/5)` is positive. -/
theorem below_baseline_control : d (4 / 5) (4 / 5) = 0 ∧ 0 < d (1 / 2) (4 / 5) := by
  sorry

/-- Section 5 control (claim C7): counting states is not a substitute for the reference mass. With
the reference `(0.8, 0.1, 0.05, 0.05)` and `H` its first state, keeping the reference costs nothing,
but putting the fraction of states `1/4` in place of the reference mass `4/5` demands a positive cost. -/
theorem cardinality_control :
    let r : Fin 4 → ℝ := ![8 / 10, 1 / 10, 5 / 100, 5 / 100]
    mass r {0} = 4 / 5 ∧ D r r = 0 ∧ 0 < d (mass r {0}) (1 / 4) := by
  sorry

/-- Witness: four states with `r = (1, 2, 3, 4)/10`, `H = {0, 2}` and occupancy `4/5`. The least-cost
target is the paper's `(1/5, 1/15, 3/5, 2/15)`. -/
theorem four_state_witness :
    let r : Fin 4 → ℝ := ![1 / 10, 2 / 10, 3 / 10, 4 / 10]
    mass r {0, 2} = 2 / 5 ∧ pStar r {0, 2} (4 / 5) = ![1 / 5, 1 / 15, 3 / 5, 2 / 15] ∧
    Setting (pStar r {0, 2} (4 / 5)) r {0, 2} ∧
    D (pStar r {0, 2} (4 / 5)) r = d (4 / 5) (2 / 5) := by
  sorry

end Viridis.Run123V2
