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
  have := Finset.sum_add_sum_compl A p; unfold mass; linarith

/-- `0 < α < 1` and `0 ≤ q ≤ 1`. -/
theorem mass_bounds {p r : ι → ℝ} {H : Finset ι} (S : Setting p r H) :
    0 < mass r H ∧ mass r H < 1 ∧ 0 ≤ mass p H ∧ mass p H ≤ 1 := by
  have a : 0 < mass r H := Finset.sum_pos (fun i _ => S.r_pos i) S.nonempty
  have b : 0 < mass r Hᶜ := Finset.sum_pos (fun i _ => S.r_pos i) S.proper
  have c : 0 ≤ mass p H := Finset.sum_nonneg fun i _ => S.p_nonneg i
  have e : 0 ≤ mass p Hᶜ := Finset.sum_nonneg fun i _ => S.p_nonneg i
  rw [mass_compl S.r_sum] at b
  rw [mass_compl S.p_sum] at e
  exact ⟨a, by linarith, c, by linarith⟩

omit [Fintype ι] [DecidableEq ι] in
theorem block {p r : ι → ℝ} (hp : ∀ i, 0 ≤ p i) (hr : ∀ i, 0 < r i) (A : Finset ι) :
    ∑ i ∈ A, p i * Real.log (p i / r i)
      = mass p A * Real.log (mass p A / mass r A) + mass p A * within p r A := by
  by_cases hm : mass p A = 0
  · rw [hm, zero_mul, zero_mul, add_zero]
    refine Finset.sum_eq_zero fun i hi => ?_
    rw [(Finset.sum_eq_zero_iff_of_nonneg fun i _ => hp i).mp hm i hi, zero_mul]
  · have hq : 0 < mass p A := lt_of_le_of_ne (Finset.sum_nonneg fun i _ => hp i) (Ne.symm hm)
    have hne : A.Nonempty := by
      by_contra h; rw [Finset.not_nonempty_iff_eq_empty] at h; simp [mass, h] at hm
    have ha : 0 < mass r A := Finset.sum_pos (fun i _ => hr i) hne
    have e : mass p A * Real.log (mass p A / mass r A)
        = ∑ i ∈ A, p i * Real.log (mass p A / mass r A) := by rw [← Finset.sum_mul]; rfl
    rw [e, within, Finset.mul_sum, ← Finset.sum_add_distrib]
    refine Finset.sum_congr rfl fun i _ => ?_
    rcases (hp i).eq_or_lt with h | h
    · simp [← h]
    · have hx : (p i / mass p A) / (r i / mass r A) = (p i / r i) / (mass p A / mass r A) := by
        have := (hr i).ne'; field_simp
      rw [hx, Real.log_div (div_pos h (hr i)).ne' (div_pos hq ha).ne']
      field_simp
      ring

/-- Proposition 1, Eq. 4 (claim C1), boundary occupancies included. -/
theorem partition_chain_rule {p r : ι → ℝ} {H : Finset ι} (S : Setting p r H) :
    D p r = d (mass p H) (mass r H) + mass p H * within p r H + (1 - mass p H) * within p r Hᶜ := by
  unfold D d
  rw [← Finset.sum_add_sum_compl H, block S.p_nonneg S.r_pos H, block S.p_nonneg S.r_pos Hᶜ,
    mass_compl S.p_sum, mass_compl S.r_sum]
  ring

theorem term_lower {x a : ℝ} (hx : 0 ≤ x) (ha : 0 < a) : x - a ≤ x * Real.log (x / a) := by
  rcases hx.eq_or_lt with h | h
  · simp [← h, ha.le]
  · have h1 := Real.one_sub_inv_le_log_of_pos (div_pos h ha)
    have h2 := mul_le_mul_of_nonneg_left h1 h.le
    have h3 : x * (1 - (x / a)⁻¹) = x - a := by field_simp
    linarith

theorem term_eq {x a : ℝ} (hx : 0 ≤ x) (ha : 0 < a) (h : x * Real.log (x / a) = x - a) : x = a := by
  rcases hx.eq_or_lt with h0 | h0
  · rw [← h0] at h; simp at h; linarith
  · by_contra hne
    have hr : a / x ≠ 1 := fun e => hne ((div_eq_one_iff_eq h0.ne').mp e).symm
    have h1 := Real.log_lt_sub_one_of_pos (div_pos ha h0) hr
    have h2 : Real.log (x / a) = -Real.log (a / x) := by rw [← Real.log_inv, inv_div]
    have h3 := mul_lt_mul_of_pos_left h1 h0
    have h4 : x * (a / x - 1) = a - x := by field_simp
    rw [h2] at h
    linarith

omit [Fintype ι] [DecidableEq ι] in
theorem within_facts {p r : ι → ℝ} (hp : ∀ i, 0 ≤ p i) (hr : ∀ i, 0 < r i) (A : Finset ι)
    (hq : 0 < mass p A) :
    0 ≤ within p r A ∧ (within p r A = 0 ↔ ∀ i ∈ A, p i / mass p A = r i / mass r A) := by
  have hne : A.Nonempty := by
    by_contra h; rw [Finset.not_nonempty_iff_eq_empty] at h; simp [mass, h] at hq
  have ha : 0 < mass r A := Finset.sum_pos (fun i _ => hr i) hne
  have hz : ∑ i ∈ A, (p i / mass p A - r i / mass r A) = 0 := by
    rw [Finset.sum_sub_distrib, ← Finset.sum_div, ← Finset.sum_div]
    show mass p A / mass p A - mass r A / mass r A = 0
    rw [div_self hq.ne', div_self ha.ne', sub_self]
  have ht : ∀ i ∈ A, p i / mass p A - r i / mass r A ≤
      p i / mass p A * Real.log ((p i / mass p A) / (r i / mass r A)) := fun i _ =>
    term_lower (div_nonneg (hp i) hq.le) (div_pos (hr i) ha)
  refine ⟨by rw [← hz]; exact Finset.sum_le_sum ht, fun h => ?_, fun h => ?_⟩
  · intro i hi
    have he := (Finset.sum_eq_sum_iff_of_le ht).mp (hz.trans h.symm) i hi
    exact term_eq (div_nonneg (hp i) hq.le) (div_pos (hr i) ha) he.symm
  · refine Finset.sum_eq_zero fun i hi => ?_
    rw [h i hi, div_self (div_pos (hr i) ha).ne', Real.log_one, mul_zero]

omit [Fintype ι] [DecidableEq ι] in
theorem weighted_within_nonneg {p r : ι → ℝ} (hp : ∀ i, 0 ≤ p i) (hr : ∀ i, 0 < r i)
    (A : Finset ι) : 0 ≤ mass p A * within p r A := by
  rcases (Finset.sum_nonneg fun i (_ : i ∈ A) => hp i).eq_or_lt with h | h
  · have : mass p A = 0 := h.symm
    rw [this, zero_mul]
  · exact mul_nonneg h.le (within_facts hp hr A h).1

/-- Corollary 1, Eq. 5 (claim C2): the coarse-grained floor, and its equality case for `0 < q < 1`. -/
theorem coarse_grained_floor {p r : ι → ℝ} {H : Finset ι} (S : Setting p r H) :
    d (mass p H) (mass r H) ≤ D p r ∧
    (0 < mass p H → mass p H < 1 → (D p r = d (mass p H) (mass r H) ↔
      (∀ i ∈ H, p i / mass p H = r i / mass r H) ∧
      (∀ i ∈ Hᶜ, p i / mass p Hᶜ = r i / mass r Hᶜ))) := by
  have a := weighted_within_nonneg S.p_nonneg S.r_pos H
  have b := weighted_within_nonneg S.p_nonneg S.r_pos Hᶜ
  rw [mass_compl S.p_sum] at b
  rw [partition_chain_rule S]
  refine ⟨by linarith, fun h0 h1 => ?_⟩
  have c : 0 < mass p Hᶜ := by rw [mass_compl S.p_sum]; linarith
  rw [← (within_facts S.p_nonneg S.r_pos H h0).2, ← (within_facts S.p_nonneg S.r_pos Hᶜ c).2]
  constructor
  · intro h
    exact ⟨by have : mass p H * within p r H = 0 := by linarith
              exact (mul_eq_zero.mp this).resolve_left h0.ne',
           by have : (1 - mass p H) * within p r Hᶜ = 0 := by linarith
              exact (mul_eq_zero.mp this).resolve_left (by linarith)⟩
  · rintro ⟨h, h'⟩; rw [h, h']; ring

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
  have a : 0 < mass r H := Finset.sum_pos (fun i _ => hr i) h1
  have b : 0 < 1 - mass r H := by
    rw [← mass_compl hs]; exact Finset.sum_pos (fun i _ => hr i) h2
  have m1 : ∑ i ∈ H, pStar r H q i = q := by
    rw [Finset.sum_congr rfl fun i hi => show pStar r H q i = q * r i / mass r H from if_pos hi]
    rw [← Finset.sum_div, ← Finset.mul_sum]
    exact mul_div_cancel_right₀ q a.ne'
  have m2 : ∑ i ∈ Hᶜ, pStar r H q i = 1 - q := by
    rw [Finset.sum_congr rfl fun i hi =>
      show pStar r H q i = (1 - q) * r i / (1 - mass r H) from if_neg (Finset.mem_compl.mp hi)]
    rw [← Finset.sum_div, ← Finset.mul_sum, show ∑ i ∈ Hᶜ, r i = 1 - mass r H from mass_compl hs H]
    exact mul_div_cancel_right₀ (1 - q) b.ne'
  have S : Setting (pStar r H q) r H := by
    refine ⟨fun i => ?_, ?_, hr, hs, h1, h2⟩
    · unfold pStar
      split_ifs
      · exact div_nonneg (mul_nonneg hq0 (hr i).le) a.le
      · exact div_nonneg (mul_nonneg (by linarith) (hr i).le) b.le
    · rw [← Finset.sum_add_sum_compl H, m1, m2]; ring
  have hD : D (pStar r H q) r = d q (mass r H) := by
    unfold D d
    rw [← Finset.sum_add_sum_compl H]
    congr 1
    · rw [← m1, Finset.sum_mul, m1]
      refine Finset.sum_congr rfl fun i hi => ?_
      have : pStar r H q i / r i = q / mass r H := by
        rw [show pStar r H q i = q * r i / mass r H from if_pos hi]
        have := (hr i).ne'; field_simp
      rw [this]
    · rw [← m2, Finset.sum_mul, m2]
      refine Finset.sum_congr rfl fun i hi => ?_
      have : pStar r H q i / r i = (1 - q) / (1 - mass r H) := by
        rw [show pStar r H q i = (1 - q) * r i / (1 - mass r H) from if_neg (Finset.mem_compl.mp hi)]
        have := (hr i).ne'; field_simp
      rw [this]
  exact ⟨S, m1, hD, fun p hp hm => by rw [hD, ← hm]; exact (coarse_grained_floor hp).1⟩

theorem d_nonneg {q a : ℝ} (hq0 : 0 ≤ q) (hq1 : q ≤ 1) (ha0 : 0 < a) (ha1 : a < 1) : 0 ≤ d q a := by
  have h1 := term_lower hq0 ha0
  have h2 := term_lower (x := 1 - q) (a := 1 - a) (by linarith) (by linarith)
  unfold d; linarith

/-- `q ↦ d(q ‖ a)` is nondecreasing on `[a, 1]`, endpoint included. -/
theorem d_mono {t q a : ℝ} (ha0 : 0 < a) (ha1 : a < 1) (hat : a ≤ t) (htq : t ≤ q) (hq : q ≤ 1) :
    d t a ≤ d q a := by
  rcases (htq.trans hq).eq_or_lt with h | h
  · have : q = t := by linarith
    rw [this]
  · have ht0 : 0 < t := ha0.trans_le hat
    have hkl := d_nonneg (ha0.le.trans (hat.trans htq)) hq ht0 h
    have l1 : 0 ≤ Real.log (t / a) := Real.log_nonneg ((one_le_div ha0).mpr hat)
    have l2 : Real.log ((1 - t) / (1 - a)) ≤ 0 :=
      Real.log_nonpos (div_nonneg (by linarith) (by linarith)) ((div_le_one (by linarith)).mpr (by linarith))
    have e1 : q * Real.log (q / a) = q * Real.log (q / t) + q * Real.log (t / a) := by
      have hq0 : 0 < q := ht0.trans_le htq
      rw [← mul_add, ← Real.log_mul (div_pos hq0 ht0).ne' (div_pos ht0 ha0).ne']
      congr 2; field_simp
    have e2 : (1 - q) * Real.log ((1 - q) / (1 - a))
        = (1 - q) * Real.log ((1 - q) / (1 - t)) + (1 - q) * Real.log ((1 - t) / (1 - a)) := by
      rcases hq.eq_or_lt with h' | h'
      · rw [h']; simp
      · have x : 0 < 1 - q := by linarith
        have y : 0 < 1 - t := by linarith
        have z : 0 < 1 - a := by linarith
        rw [← mul_add, ← Real.log_mul (div_pos x y).ne' (div_pos y z).ne']
        congr 2; field_simp
    unfold d at *
    rw [e1, e2]
    nlinarith [mul_nonneg (sub_nonneg.mpr htq) l1, mul_nonneg (sub_nonneg.mpr htq) (neg_nonneg.mpr l2)]

/-- Proposition 2, Eq. 7 (claim C3): with `q ≥ τ ≥ α`, `D(p ‖ r) ≥ d(q ‖ α) ≥ d(τ ‖ α)`. -/
theorem reliability_threshold {p r : ι → ℝ} {H : Finset ι} (S : Setting p r H) {t : ℝ}
    (h1 : mass r H ≤ t) (h2 : t ≤ mass p H) :
    d (mass p H) (mass r H) ≤ D p r ∧ d t (mass r H) ≤ d (mass p H) (mass r H) := by
  obtain ⟨a, b, -, c⟩ := mass_bounds S
  exact ⟨(coarse_grained_floor S).1, d_mono a b h1 h2 c⟩

/-- Eq. 8: the derivative in `q`. -/
theorem d_derivative {q a : ℝ} (hq0 : 0 < q) (hq1 : q < 1) (ha0 : 0 < a) (ha1 : a < 1) :
    HasDerivAt (fun x => d x a) (Real.log (q * (1 - a) / (a * (1 - q)))) q := by
  have hb : (0 : ℝ) < 1 - a := by linarith
  have hc : (0 : ℝ) < 1 - q := by linarith
  have h1 : HasDerivAt (fun x : ℝ => x * Real.log (x / a)) (1 * Real.log (q / a) + q * (1 / a / (q / a))) q :=
    (hasDerivAt_id q).mul (((hasDerivAt_id q).div_const a).log (div_pos hq0 ha0).ne')
  have h0 : HasDerivAt (fun x : ℝ => 1 - x) (-1) q := by simpa using (hasDerivAt_id q).const_sub 1
  have h2 : HasDerivAt (fun x : ℝ => (1 - x) * Real.log ((1 - x) / (1 - a)))
      (-1 * Real.log ((1 - q) / (1 - a)) + (1 - q) * (-1 / (1 - a) / ((1 - q) / (1 - a)))) q :=
    h0.mul ((h0.div_const (1 - a)).log (div_pos hc hb).ne')
  refine (h1.add h2).congr_deriv ?_
  have e : Real.log (q * (1 - a) / (a * (1 - q)))
      = Real.log (q / a) - Real.log ((1 - q) / (1 - a)) := by
    rw [← Real.log_div (div_pos hq0 ha0).ne' (div_pos hc hb).ne']
    congr 1; field_simp
  rw [e]
  field_simp
  ring

/-- Prediction 1: at a fixed target a smaller reference mass gives a larger floor. -/
theorem rarer_costs_more {t a a' : ℝ} (h0 : 0 < a') (h1 : a' ≤ a) (h2 : a ≤ t) (h3 : t ≤ 1)
    (h4 : a < 1) : d t a ≤ d t a' := by
  have ha : 0 < a := h0.trans_le h1
  have ht : 0 < t := ha.trans_le h2
  have x : 0 < 1 - a := by linarith
  have y : 0 < 1 - a' := by linarith
  have e1 : Real.log (t / a') = Real.log (t / a) + Real.log (a / a') := by
    rw [← Real.log_mul (div_pos ht ha).ne' (div_pos ha h0).ne']; congr 1; field_simp
  have e2 : (1 - t) * Real.log ((1 - t) / (1 - a'))
      = (1 - t) * Real.log ((1 - t) / (1 - a)) + (1 - t) * Real.log ((1 - a) / (1 - a')) := by
    rcases h3.eq_or_lt with h | h
    · rw [h]; simp
    · have z : 0 < 1 - t := by linarith
      rw [← mul_add, ← Real.log_mul (div_pos z x).ne' (div_pos x y).ne']; congr 2; field_simp
  have l1 := mul_le_mul_of_nonneg_left (Real.one_sub_inv_le_log_of_pos (div_pos ha h0)) ht.le
  have l2 := mul_le_mul_of_nonneg_left (Real.one_sub_inv_le_log_of_pos (div_pos x y))
    (show (0 : ℝ) ≤ 1 - t by linarith)
  have l3 : t * (1 - (a / a')⁻¹) + (1 - t) * (1 - ((1 - a) / (1 - a'))⁻¹)
      = (a - a') * (t - a) / (a * (1 - a)) := by field_simp; ring
  have l4 : 0 ≤ (a - a') * (t - a) / (a * (1 - a)) :=
    div_nonneg (mul_nonneg (by linarith) (by linarith)) (mul_pos ha x).le
  unfold d
  rw [e1, e2]
  linarith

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
  set Z := ∑ j, Real.exp (-E j / kT) with hZ
  have Zpos : 0 < Z := Finset.sum_pos (fun j _ => Real.exp_pos _) univ_nonempty
  have gpos : ∀ i, 0 < gibbs E kT i := fun i => div_pos (Real.exp_pos _) Zpos
  have gsum : ∑ i, gibbs E kT i = 1 := by
    unfold gibbs; rw [← Finset.sum_div]; exact div_self Zpos.ne'
  have glog : ∀ i, Real.log (gibbs E kT i) = -E i / kT - Real.log Z := fun i => by
    unfold gibbs; rw [Real.log_div (Real.exp_pos _).ne' Zpos.ne', Real.log_exp]
  have key : ∀ x : ι → ℝ, ∑ i, x i = 1 →
      ∑ i, x i * E i = -kT * (∑ i, x i * Real.log (gibbs E kT i)) - kT * Real.log Z := by
    intro x hx
    have : ∑ i, x i * Real.log (gibbs E kT i) = -(∑ i, x i * E i) / kT - Real.log Z := by
      simp_rw [glog, mul_sub, Finset.sum_sub_distrib, ← Finset.sum_mul, hx, one_mul, neg_div,
        mul_neg, Finset.sum_neg_distrib, ← mul_div_assoc, ← Finset.sum_div]
    rw [this]; field_simp; ring
  have hD : D p (gibbs E kT)
      = ∑ i, p i * Real.log (p i) - ∑ i, p i * Real.log (gibbs E kT i) := by
    unfold D
    rw [← Finset.sum_sub_distrib]
    refine Finset.sum_congr rfl fun i _ => ?_
    rcases (hp i).eq_or_lt with h | h
    · simp [← h]
    · rw [Real.log_div h.ne' (gpos i).ne']; ring
  unfold F
  rw [key p hs, key (gibbs E kT) gsum, hD]
  ring

/-- Eq. 11 (claim C4): if the work `W` of an isothermal preparation from the Gibbs state covers the
free-energy difference, then `W ≥ kT d(τ ‖ α)` for every threshold `α ≤ τ ≤ q`. The premise on `W` is
the second law, which the paper cites and this file does not prove. -/
theorem work_floor [Nonempty ι] (E : ι → ℝ) {kT W t : ℝ} (hk : 0 < kT) {p : ι → ℝ} {H : Finset ι}
    (S : Setting p (gibbs E kT) H) (h1 : mass (gibbs E kT) H ≤ t) (h2 : t ≤ mass p H)
    (hW : F E kT p - F E kT (gibbs E kT) ≤ W) : kT * d t (mass (gibbs E kT) H) ≤ W := by
  rw [free_energy_identity E hk S.p_nonneg S.p_sum] at hW
  obtain ⟨a, b⟩ := reliability_threshold S h1 h2
  exact (mul_le_mul_of_nonneg_left (b.trans a) hk.le).trans hW

/-- Section 5 control: below the reference mass the threshold formula fails. At `α = q = 4/5` the
cost is zero while `d(1/2 ‖ 4/5)` is positive. -/
theorem below_baseline_control : d (4 / 5) (4 / 5) = 0 ∧ 0 < d (1 / 2) (4 / 5) := by
  constructor
  · unfold d; norm_num
  · have h : d (1 / 2) (4 / 5) = 1 / 2 * Real.log (25 / 16) := by
      unfold d
      rw [show (1 : ℝ) - 1 / 2 = 1 / 2 by norm_num, ← mul_add,
        ← Real.log_mul (by norm_num) (by norm_num)]
      norm_num
    rw [h]
    exact mul_pos (by norm_num) (Real.log_pos (by norm_num))

/-- Section 5 control (claim C7): counting states is not a substitute for the reference mass. With
the reference `(0.8, 0.1, 0.05, 0.05)` and `H` its first state, keeping the reference costs nothing,
but putting the fraction of states `1/4` in place of the reference mass `4/5` demands a positive cost. -/
theorem cardinality_control :
    let r : Fin 4 → ℝ := ![8 / 10, 1 / 10, 5 / 100, 5 / 100]
    mass r {0} = 4 / 5 ∧ D r r = 0 ∧ 0 < d (mass r {0}) (1 / 4) := by
  intro r
  have h0 : mass r {0} = 4 / 5 := by simp [mass, r]; norm_num
  refine ⟨h0, ?_, ?_⟩
  · unfold D
    refine Finset.sum_eq_zero fun i _ => ?_
    have : r i ≠ 0 := by fin_cases i <;> simp [r]
    rw [div_self this, Real.log_one, mul_zero]
  · rw [h0]; unfold d
    have a := Real.log_lt_sub_one_of_pos (x := 5 / 16) (by norm_num) (by norm_num)
    have b := Real.log_le_sub_one_of_pos (x := 15 / 4) (by norm_num)
    have a' : Real.log ((4 / 5) / (1 / 4)) = -Real.log (5 / 16) := by
      rw [← Real.log_inv]; norm_num
    have b' : Real.log ((1 - 4 / 5) / (1 - 1 / 4)) = -Real.log (15 / 4) := by
      rw [← Real.log_inv]; norm_num
    rw [a', b']; linarith

/-- Witness: four states with `r = (1, 2, 3, 4)/10`, `H = {0, 2}` and occupancy `4/5`. The least-cost
target is the paper's `(1/5, 1/15, 3/5, 2/15)`. -/
theorem four_state_witness :
    let r : Fin 4 → ℝ := ![1 / 10, 2 / 10, 3 / 10, 4 / 10]
    mass r {0, 2} = 2 / 5 ∧ pStar r {0, 2} (4 / 5) = ![1 / 5, 1 / 15, 3 / 5, 2 / 15] ∧
    Setting (pStar r {0, 2} (4 / 5)) r {0, 2} ∧
    D (pStar r {0, 2} (4 / 5)) r = d (4 / 5) (2 / 5) := by
  intro r
  have hm : mass r {0, 2} = 2 / 5 := by simp [mass, r]; norm_num
  have hl := least_cost_target (r := r) (H := {0, 2}) (q := 4 / 5)
    (fun i => by fin_cases i <;> simp [r]) (by simp [r, Fin.sum_univ_four]; norm_num)
    ⟨0, by simp⟩ ⟨1, by simp⟩ (by norm_num) (by norm_num)
  refine ⟨hm, ?_, hl.1, by rw [hl.2.2.1, hm]⟩
  ext i
  unfold pStar
  rw [hm]
  fin_cases i <;> simp [r] <;> norm_num

end Viridis.Run123V2
