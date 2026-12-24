import Mathlib
import certificates.«Run-123».VERIFICATION_CANDIDATE_ATTEMPT_4

/-! Repairs for outside reports #149 (linkinsider-work), #170 (HSX37-exe) and #174 (fit11-agent) on
Run-123. The certified ledger was a definition over four real numbers. Here `p` and `r` are finite
laws, the four numbers are computed from them, and the KL chain rule is proved. -/

namespace Viridis.Run123.Repair
open Finset Viridis.Run123

variable {ι : Type*} [Fintype ι] [DecidableEq ι]

noncomputable def KL (p r : ι → ℝ) : ℝ := ∑ i, p i * Real.log (p i / r i)
def mass (p : ι → ℝ) (A : Finset ι) : ℝ := ∑ i ∈ A, p i
/-- KL divergence between the laws conditioned on `A`. -/
noncomputable def within (p r : ι → ℝ) (A : Finset ι) : ℝ :=
  ∑ i ∈ A, p i / mass p A * Real.log ((p i / mass p A) / (r i / mass r A))

omit [Fintype ι] [DecidableEq ι] in
theorem mass_eq_zero {p : ι → ℝ} (hp : ∀ i, 0 ≤ p i) {A : Finset ι} (h : mass p A = 0) :
    ∀ i ∈ A, p i = 0 :=
  (Finset.sum_eq_zero_iff_of_nonneg fun i _ => hp i).mp h

omit [Fintype ι] [DecidableEq ι] in
theorem block (p r : ι → ℝ) (hp : ∀ i, 0 ≤ p i) (hr : ∀ i, 0 < r i) (A : Finset ι) :
    ∑ i ∈ A, p i * Real.log (p i / r i)
      = mass p A * Real.log (mass p A / mass r A) + mass p A * within p r A := by
  by_cases hm : mass p A = 0
  · rw [hm, zero_mul, zero_mul, add_zero]
    exact Finset.sum_eq_zero fun i hi => by rw [mass_eq_zero hp hm i hi, zero_mul]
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

/-- C1 for finite laws: KL splits into the binary divergence of the partition and the two
conditional divergences. The case `q = 1` (or `q = 0`) is included. -/
theorem kl_chain_rule (p r : ι → ℝ) (hp : ∀ i, 0 ≤ p i) (hr : ∀ i, 0 < r i)
    (hps : ∑ i, p i = 1) (hrs : ∑ i, r i = 1) (H : Finset ι) :
    KL p r = partitionLedger (mass p H) (mass r H) (within p r H) (within p r Hᶜ) := by
  have cp : mass p Hᶜ = 1 - mass p H := by
    have := Finset.sum_add_sum_compl H p; unfold mass; linarith
  have cr : mass r Hᶜ = 1 - mass r H := by
    have := Finset.sum_add_sum_compl H r; unfold mass; linarith
  unfold KL partitionLedger binaryKL
  rw [← Finset.sum_add_sum_compl H, block p r hp hr H, block p r hp hr Hᶜ, cp, cr]
  ring

theorem term_lower (x a : ℝ) (hx : 0 ≤ x) (ha : 0 < a) : x - a ≤ x * Real.log (x / a) := by
  rcases hx.eq_or_lt with h | h
  · simp [← h, ha.le]
  · have h1 := Real.one_sub_inv_le_log_of_pos (div_pos h ha)
    have h2 := mul_le_mul_of_nonneg_left h1 h.le
    have h3 : x * (1 - (x / a)⁻¹) = x - a := by field_simp
    linarith

theorem term_eq (x a : ℝ) (hx : 0 ≤ x) (ha : 0 < a) (h : x * Real.log (x / a) = x - a) : x = a := by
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
theorem within_facts (p r : ι → ℝ) (hp : ∀ i, 0 ≤ p i) (hr : ∀ i, 0 < r i) (A : Finset ι)
    (hq : 0 < mass p A) :
    0 ≤ within p r A ∧
    (within p r A = 0 ↔ ∀ i ∈ A, p i / mass p A = r i / mass r A) := by
  have hne : A.Nonempty := by
    by_contra h; rw [Finset.not_nonempty_iff_eq_empty] at h; simp [mass, h] at hq
  have ha : 0 < mass r A := Finset.sum_pos (fun i _ => hr i) hne
  have hz : ∑ i ∈ A, (p i / mass p A - r i / mass r A) = 0 := by
    rw [Finset.sum_sub_distrib, ← Finset.sum_div, ← Finset.sum_div]
    show mass p A / mass p A - mass r A / mass r A = 0
    rw [div_self hq.ne', div_self ha.ne', sub_self]
  have ht : ∀ i ∈ A, p i / mass p A - r i / mass r A ≤
      p i / mass p A * Real.log ((p i / mass p A) / (r i / mass r A)) := fun i _ =>
    term_lower _ _ (div_nonneg (hp i) hq.le) (div_pos (hr i) ha)
  refine ⟨by rw [← hz]; exact Finset.sum_le_sum ht, fun h => ?_, fun h => ?_⟩
  · intro i hi
    have he := (Finset.sum_eq_sum_iff_of_le ht).mp (hz.trans h.symm) i hi
    exact term_eq _ _ (div_nonneg (hp i) hq.le) (div_pos (hr i) ha) he.symm
  · refine Finset.sum_eq_zero fun i hi => ?_
    rw [h i hi, div_self (div_pos (hr i) ha).ne', Real.log_one, mul_zero]

/-- C2 and C5 for finite laws, inequality and equality case together: `KL` is at least the binary
divergence, with equality exactly when both conditional laws are the reference conditionals. -/
theorem kl_ge_binary_with_equality (p r : ι → ℝ) (hp : ∀ i, 0 ≤ p i) (hr : ∀ i, 0 < r i)
    (hps : ∑ i, p i = 1) (hrs : ∑ i, r i = 1) (H : Finset ι)
    (hq0 : 0 < mass p H) (hq1 : mass p H < 1) :
    binaryKL (mass p H) (mass r H) ≤ KL p r ∧
    (KL p r = binaryKL (mass p H) (mass r H) ↔
      (∀ i ∈ H, p i / mass p H = r i / mass r H) ∧
      (∀ i ∈ Hᶜ, p i / mass p Hᶜ = r i / mass r Hᶜ)) := by
  have cp : 0 < mass p Hᶜ := by
    have := Finset.sum_add_sum_compl H p; unfold mass at *; linarith
  have h1 := within_facts p r hp hr H hq0
  have h2 := within_facts p r hp hr Hᶜ cp
  rw [kl_chain_rule p r hp hr hps hrs H]
  refine ⟨kl_ge_binary_habitable_mass _ _ _ _ hq0.le hq1.le h1.1 h2.1, ?_⟩
  rw [equality_iff_reference_conditionals _ _ _ _ hq0 hq1 h1.1 h2.1, h1.2, h2.2]

/-- C3 at the endpoint `q = 1` that the certified hypotheses left out. -/
theorem monotone_endpoint (tau alpha : ℝ) (ha0 : 0 < alpha) (hat : alpha ≤ tau) (ht : tau < 1) :
    binaryKL tau alpha ≤ binaryKL 1 alpha := by
  have ht0 : 0 < tau := ha0.trans_le hat
  have h1 : 0 ≤ Real.log (tau / alpha) := Real.log_nonneg ((one_le_div ha0).mpr hat)
  have h2 : Real.log (tau / alpha) ≤ Real.log (1 / alpha) :=
    Real.log_le_log (div_pos ht0 ha0) (div_le_div_of_nonneg_right ht.le ha0.le)
  have h3 : Real.log ((1 - tau) / (1 - alpha)) ≤ 0 :=
    Real.log_nonpos (div_nonneg (by linarith) (by linarith))
      ((div_le_one (by linarith)).mpr (by linarith))
  unfold binaryKL
  nlinarith [mul_nonneg (sub_nonneg.mpr ht.le) h1, mul_nonneg (sub_nonneg.mpr ht.le) (neg_nonneg.mpr h3)]

/-- C4 at the same endpoint. -/
theorem free_energy_floor_endpoint (W kBT tau alpha : ℝ) (hk : 0 ≤ kBT) (ha0 : 0 < alpha)
    (hat : alpha ≤ tau) (ht : tau < 1) (hW : kBT * binaryKL 1 alpha ≤ W) :
    kBT * binaryKL tau alpha ≤ W :=
  (mul_le_mul_of_nonneg_left (monotone_endpoint tau alpha ha0 hat ht) hk).trans hW

end Viridis.Run123.Repair
