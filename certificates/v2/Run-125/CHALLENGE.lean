import Mathlib

/-! # Shared-channel coverage, version 2 (Run-125)

Paper: 10.5281/zenodo.21971052. The first part is version 1's development, unchanged apart from its
namespace. The last part adds what version 1 left out: expected cost of an actual task ensemble, the
strong-channel limit, the two negative controls, and two witness conclusions.

The report that led to this version: @Agwstin (#160). -/

namespace Viridis.Run125V2

open Matrix

variable {m : ℕ}

/-- `sqNorm u = ‖u‖²`, written as a dot product (see `sqNorm_eq_euclideanNorm_sq`). -/
noncomputable def sqNorm (u : Fin m → ℝ) : ℝ := u ⬝ᵥ u

/-- `P` is an orthogonal projector: `P = Pᵀ = P²` (paper Eq. 2). -/
structure IsOrthProjector (P : Matrix (Fin m) (Fin m) ℝ) : Prop where
  /-- `P` is symmetric. -/
  isSymm : Pᵀ = P
  /-- `P` is idempotent. -/
  isIdem : P * P = P

/-- The shared-channel mobility `M_P = I + κ P` (paper Eq. 2). -/
def mobility (κ : ℝ) (P : Matrix (Fin m) (Fin m) ℝ) : Matrix (Fin m) (Fin m) ℝ :=
  1 + κ • P

/-- The baseline (independent-mobility) dissipation `Σ₀(u,τ) = ‖u‖²/τ` (paper Eq. 1). -/
noncomputable def baselineCost (u : Fin m → ℝ) (τ : ℝ) : ℝ := sqNorm u / τ

/-- The coupled dissipation `Σ_P(u,τ) = uᵀ M_P⁻¹ u / τ` (paper Eq. 3). -/
noncomputable def channelCost (κ : ℝ) (P : Matrix (Fin m) (Fin m) ℝ) (u : Fin m → ℝ) (τ : ℝ) : ℝ :=
  (u ⬝ᵥ (mobility κ P)⁻¹ *ᵥ u) / τ

/-- The captured fraction `a(u;P) = ‖Pu‖²/‖u‖²` (paper, Theorem 1). -/
noncomputable def capturedFraction (P : Matrix (Fin m) (Fin m) ℝ) (u : Fin m → ℝ) : ℝ :=
  sqNorm (P *ᵥ u) / sqNorm u

/-- The directional gain `G(u;P) = Σ₀/Σ_P` (paper Eq. 6); it does not depend on `τ`,
see `gain_eq_cost_ratio`. -/
noncomputable def gain (κ : ℝ) (P : Matrix (Fin m) (Fin m) ℝ) (u : Fin m → ℝ) : ℝ :=
  sqNorm u / (u ⬝ᵥ (mobility κ P)⁻¹ *ᵥ u)

/-- The mean cost `𝔼[Σ_P] τ = tr (M_P⁻¹ C)` for a task ensemble with second moment `C`
(paper Eq. 8, left-hand side); `mean_quadratic_eq_trace` certifies that this trace really
is the ensemble average of `uᵀ M_P⁻¹ u`. -/
noncomputable def meanCostTau (κ : ℝ) (P C : Matrix (Fin m) (Fin m) ℝ) : ℝ :=
  Matrix.trace ((mobility κ P)⁻¹ * C)

/-- The deadline lower bound of paper Eq. 7: `uᵀ (I+κP)⁻¹ u / B`. -/
noncomputable def deadlineBound (κ : ℝ) (P : Matrix (Fin m) (Fin m) ℝ) (B : ℝ) (u : Fin m → ℝ) : ℝ :=
  (u ⬝ᵥ (mobility κ P)⁻¹ *ᵥ u) / B

/-! ### Faithfulness bridges -/

/-- `sqNorm` is the squared Euclidean norm. -/
theorem sqNorm_eq_euclideanNorm_sq (u : Fin m → ℝ) :
    sqNorm u = ‖(WithLp.toLp 2 u : EuclideanSpace ℝ (Fin m))‖ ^ 2 := by
  sorry

theorem sqNorm_nonneg (u : Fin m → ℝ) : 0 ≤ sqNorm u := by
  sorry

theorem sqNorm_pos {u : Fin m → ℝ} (hu : u ≠ 0) : 0 < sqNorm u := by
  sorry

/-- For a finite task ensemble with weights `w`, the average of the quadratic cost
`uᵀ A u` is `tr (A C)` with `C = 𝔼[u uᵀ]` (paper Eq. 4).  This justifies the definition
`meanCostTau`. -/
theorem mean_quadratic_eq_trace {ι : Type*} [Fintype ι] (w : ι → ℝ) (u : ι → Fin m → ℝ)
    (A : Matrix (Fin m) (Fin m) ℝ) :
    ∑ k, w k * ((u k) ⬝ᵥ A *ᵥ (u k))
      = Matrix.trace (A * ∑ k, w k • Matrix.vecMulVec (u k) (u k)) := by
  sorry

/-- The gain is the cost ratio `Σ₀/Σ_P` for every positive duration `τ`. -/
theorem gain_eq_cost_ratio (κ : ℝ) (P : Matrix (Fin m) (Fin m) ℝ) (u : Fin m → ℝ)
    {τ : ℝ} (hτ : τ ≠ 0) :
    gain κ P u = baselineCost u τ / channelCost κ P u τ := by
  sorry

end Viridis.Run125V2

/- Engine-3 immutable source unit: Algebra.lean -/

/-!
# Auxiliary algebra for the Run-125 formalization

Projector algebra, the exact inverse of `I + κ P`, the quadratic form of that inverse,
the identity `trace P = rank P` for idempotent matrices, existence of unit kernel
vectors in the rank-deficient case, and the combinatorial core of the Ky Fan bound.
-/

namespace Viridis.Run125V2

open Matrix

variable {m : ℕ}

section Projector

variable {P : Matrix (Fin m) (Fin m) ℝ} {κ : ℝ}

theorem one_add_kappa_pos (hκ : 0 ≤ κ) : (0:ℝ) < 1 + κ := by
  sorry

theorem one_add_kappa_ne_zero (hκ : 0 ≤ κ) : (1:ℝ) + κ ≠ 0 := by
  sorry

theorem sqNorm_smul (c : ℝ) (v : Fin m → ℝ) : sqNorm (c • v) = c ^ 2 * sqNorm v := by
  sorry

/-- The candidate inverse of `I + κP` is a right inverse. -/
theorem mobility_mul_inv_candidate (hPP : P * P = P) (hκ : 0 ≤ κ) :
    mobility κ P * (1 - (κ / (1 + κ)) • P) = 1 := by
  sorry

/-- The exact inverse of the shared-channel mobility (paper Eq. 5). -/
theorem inv_mobility (hPP : P * P = P) (hκ : 0 ≤ κ) :
    (mobility κ P)⁻¹ = 1 - (κ / (1 + κ)) • P := by
  sorry

/-- For an orthogonal projector, `uᵀPu = ‖Pu‖²`. -/
theorem proj_quadratic (hP : IsOrthProjector P) (u : Fin m → ℝ) :
    u ⬝ᵥ P *ᵥ u = sqNorm (P *ᵥ u) := by
  sorry

/-- Pythagoras for an orthogonal projector: `‖u‖² = ‖Pu‖² + ‖u-Pu‖²`. -/
theorem sqNorm_split (hP : IsOrthProjector P) (u : Fin m → ℝ) :
    sqNorm u = sqNorm (P *ᵥ u) + sqNorm (u - P *ᵥ u) := by
  sorry

theorem sqNorm_proj_le (hP : IsOrthProjector P) (u : Fin m → ℝ) :
    sqNorm (P *ᵥ u) ≤ sqNorm u := by
  sorry

/-- The captured fraction lies in `[0,1]`. -/
theorem capturedFraction_nonneg (P : Matrix (Fin m) (Fin m) ℝ) (u : Fin m → ℝ) :
    0 ≤ capturedFraction P u := by
  sorry

theorem capturedFraction_le_one (hP : IsOrthProjector P) (u : Fin m → ℝ) :
    capturedFraction P u ≤ 1 := by
  sorry

/-- The quadratic form of the inverse mobility. -/
theorem quadForm_inv (hP : IsOrthProjector P) (hκ : 0 ≤ κ) (u : Fin m → ℝ) :
    u ⬝ᵥ (mobility κ P)⁻¹ *ᵥ u = sqNorm u - (κ / (1 + κ)) * sqNorm (P *ᵥ u) := by
  sorry

theorem quadForm_inv_pos (hP : IsOrthProjector P) (hκ : 0 ≤ κ) {u : Fin m → ℝ} (hu : u ≠ 0) :
    0 < u ⬝ᵥ (mobility κ P)⁻¹ *ᵥ u := by
  sorry

end Projector

section TraceRank

/-- For an idempotent real matrix, the trace equals the rank. -/
theorem trace_eq_rank_of_idem {P : Matrix (Fin m) (Fin m) ℝ} (hPP : P * P = P) :
    P.trace = (P.rank : ℝ) := by
  sorry

/-- A rank-deficient matrix kills a unit vector. -/
theorem exists_unit_mem_ker {P : Matrix (Fin m) (Fin m) ℝ} (hr : P.rank < m) :
    ∃ v : Fin m → ℝ, sqNorm v = 1 ∧ P *ᵥ v = 0 := by
  sorry

end TraceRank

section KyFan

/-- The combinatorial core of the Ky Fan maximum principle: if `lam` is antitone and the
weights `p` lie in `[0,1]` with total mass `r`, then `∑ lam i * p i ≤ ∑_{i < r} lam i`. -/
theorem sum_le_top_sum {lam p : Fin m → ℝ} {r : ℕ} (hr : r ≤ m) (hlam : Antitone lam)
    (hp0 : ∀ i, 0 ≤ p i) (hp1 : ∀ i, p i ≤ 1) (hsum : ∑ i, p i = r) :
    ∑ i, lam i * p i ≤ ∑ i ∈ Finset.univ.filter (fun i : Fin m => (i : ℕ) < r), lam i := by
  sorry

end KyFan

end Viridis.Run125V2

/- Engine-3 immutable source unit: Ensemble.lean -/

/-!
# Auxiliary results for the ensemble design claims (C5, C6)
-/

namespace Viridis.Run125V2

open Matrix

variable {m : ℕ}

/-- Paper Eq. 8: the mean cost splits as `tr C - (κ/(1+κ)) tr(PC)`. -/
theorem meanCostTau_eq {P : Matrix (Fin m) (Fin m) ℝ} (hPP : P * P = P) {κ : ℝ} (hκ : 0 ≤ κ)
    (C : Matrix (Fin m) (Fin m) ℝ) :
    meanCostTau κ P C = Matrix.trace C - (κ / (1 + κ)) * Matrix.trace (P * C) := by
  sorry

/-- Diagonal entries of a symmetric idempotent matrix lie in `[0,1]`. -/
theorem diag_mem_Icc_of_symm_idem {W : Matrix (Fin m) (Fin m) ℝ} (hs : Wᵀ = W)
    (hi : W * W = W) (i : Fin m) : 0 ≤ W i i ∧ W i i ≤ 1 := by
  sorry

section Conjugation

variable {U : Matrix (Fin m) (Fin m) ℝ}

theorem mul_transpose_eq_one (hU : Uᵀ * U = 1) : U * Uᵀ = 1 := by
  sorry

/-- Conjugation by an orthogonal matrix preserves the orthogonal-projector property. -/
theorem isOrthProjector_conj (hU : Uᵀ * U = 1) {E : Matrix (Fin m) (Fin m) ℝ}
    (hEs : Eᵀ = E) (hEi : E * E = E) : IsOrthProjector (U * E * Uᵀ) := by
  sorry

theorem trace_conj (hU : Uᵀ * U = 1) (A : Matrix (Fin m) (Fin m) ℝ) :
    Matrix.trace (U * A * Uᵀ) = Matrix.trace A := by
  sorry

/-- Conjugating by `Uᵀ` : `Uᵀ P U` is an orthogonal projector when `P` is. -/
theorem isOrthProjector_conj' (hU : Uᵀ * U = 1) {P : Matrix (Fin m) (Fin m) ℝ}
    (hP : IsOrthProjector P) : IsOrthProjector (Uᵀ * P * U) := by
  sorry

theorem trace_conj' (hU : Uᵀ * U = 1) (A : Matrix (Fin m) (Fin m) ℝ) :
    Matrix.trace (Uᵀ * A * U) = Matrix.trace A := by
  sorry

/-- Cyclic rearrangement used for `tr (P C)` with `C = U D Uᵀ`. -/
theorem trace_mul_conj (U D P : Matrix (Fin m) (Fin m) ℝ) :
    Matrix.trace (P * (U * D * Uᵀ)) = Matrix.trace ((Uᵀ * P * U) * D) := by
  sorry

theorem trace_mul_diagonal (W : Matrix (Fin m) (Fin m) ℝ) (d : Fin m → ℝ) :
    Matrix.trace (W * Matrix.diagonal d) = ∑ i, W i i * d i := by
  sorry

end Conjugation

/-- The indicator diagonal matrix of the first `r` coordinates. -/
noncomputable def topIndicator (m r : ℕ) : Matrix (Fin m) (Fin m) ℝ :=
  Matrix.diagonal (fun i => if (i : ℕ) < r then (1:ℝ) else 0)

theorem topIndicator_symm (m r : ℕ) : (topIndicator m r)ᵀ = topIndicator m r := by
  sorry

theorem topIndicator_idem (m r : ℕ) : topIndicator m r * topIndicator m r = topIndicator m r := by
  sorry

theorem trace_topIndicator {r : ℕ} (hr : r ≤ m) :
    Matrix.trace (topIndicator m r) = (r : ℝ) := by
  sorry

/-- Cardinality of the top-`r` index set. -/
theorem card_top_filter {r : ℕ} (hr : r ≤ m) :
    (Finset.univ.filter (fun i : Fin m => (i : ℕ) < r)).card = r := by
  sorry

/-! ### Existence of a sorted spectral decomposition

The hypotheses of C5 (`top_subspace_mean_cost`) ask for an orthogonal `U` and an antitone
`lam` with `C = U diag(lam) Uᵀ`.  The next theorem shows that this data exists for *every*
symmetric `C`, so those hypotheses restrict nothing. -/

/-- Permuting the columns of an orthogonal matrix keeps it orthogonal. -/
theorem submatrix_perm_orthogonal {U : Matrix (Fin m) (Fin m) ℝ} (hU : Uᵀ * U = 1)
    (σ : Equiv.Perm (Fin m)) : (U.submatrix id σ)ᵀ * (U.submatrix id σ) = 1 := by
  sorry

/-- Permuting eigenvalues and the matching eigenvectors leaves the matrix unchanged. -/
theorem spectral_permute (U : Matrix (Fin m) (Fin m) ℝ) (lam : Fin m → ℝ)
    (σ : Equiv.Perm (Fin m)) :
    U * Matrix.diagonal lam * Uᵀ
      = (U.submatrix id σ) * Matrix.diagonal (lam ∘ σ) * (U.submatrix id σ)ᵀ := by
  sorry

/-- Every symmetric real matrix admits a spectral decomposition with an orthogonal matrix
and *sorted* (antitone) eigenvalues. -/
theorem exists_sorted_spectral_decomposition {C : Matrix (Fin m) (Fin m) ℝ} (hCs : Cᵀ = C) :
    ∃ (U : Matrix (Fin m) (Fin m) ℝ) (lam : Fin m → ℝ),
      Uᵀ * U = 1 ∧ Antitone lam ∧ C = U * Matrix.diagonal lam * Uᵀ := by
  sorry

end Viridis.Run125V2

/- Engine-3 immutable source unit: PaperFormalization.lean -/

/-!
# Run-125 — "The Symbiotic Bandwidth Bound": Lean formalization of the frozen claims

This module contains the six formal targets named in `STATEMENT_CONTRACT.md`:

* `shared_channel_inverse`     (C1, paper Theorem 1 / Eq. 5)
* `directional_gain_bounds`    (C2, paper Theorem 1 / Eq. 6)
* `rank_deficient_unit_gain`   (C3, paper Theorem 2)
* `worstcase_deadline`         (C4, paper Theorem 2 / Eq. 7)
* `top_subspace_mean_cost`     (C5, paper Theorem 3 / Eq. 8)
* `isotropic_rank_fraction`    (C6, paper Eq. 9)

All model notions (`mobility`, `baselineCost`, `channelCost`, `capturedFraction`, `gain`,
`meanCostTau`, `deadlineBound`, `IsOrthProjector`) are defined in `PaperFormalization/Defs.lean`,
together with the bridges certifying that `sqNorm` is the squared Euclidean norm and that
`meanCostTau` is the ensemble average of the quadratic cost.

Non-vacuity witnesses for every target are in `PaperFormalization/Witnesses.lean`.
Toolchain and mathlib revision are recorded in `TOOLCHAIN.md`.
-/

namespace Viridis.Run125V2

open Matrix

variable {m : ℕ}

/-! ## C1 — `shared_channel_inverse` (Theorem 1, Eq. 5) -/

/-- **C1.** For every orthogonal projector `P` and every `κ ≥ 0`,
`(I + κP)⁻¹ = I - (κ/(1+κ)) P`. -/
theorem shared_channel_inverse {P : Matrix (Fin m) (Fin m) ℝ} (hP : IsOrthProjector P)
    {κ : ℝ} (hκ : 0 ≤ κ) :
    (mobility κ P)⁻¹ = 1 - (κ / (1 + κ)) • P := by
  sorry

/-! ## C2 — `directional_gain_bounds` (Theorem 1, Eq. 6) -/

/-- **C2.** For an orthogonal projector `P`, `κ ≥ 0` and a nonzero displacement `u`:
the captured fraction `a = ‖Pu‖²/‖u‖²` lies in `[0,1]`; the cost ratio is
`Σ_P/Σ₀ = 1 - (κ/(1+κ)) a`; the gain is `G = (1+κ)/(1+κ(1-a))`; `1 ≤ G ≤ 1+κ`;
`G = 1+κ` on `range P` and `G = 1` on `ker P`. -/
theorem directional_gain_bounds {P : Matrix (Fin m) (Fin m) ℝ} (hP : IsOrthProjector P)
    {κ : ℝ} (hκ : 0 ≤ κ) {u : Fin m → ℝ} (hu : u ≠ 0) (τ : ℝ) :
    capturedFraction P u ∈ Set.Icc (0:ℝ) 1 ∧
      channelCost κ P u τ
        = (1 - (κ / (1 + κ)) * capturedFraction P u) * baselineCost u τ ∧
      gain κ P u = (1 + κ) / (1 + κ * (1 - capturedFraction P u)) ∧
      1 ≤ gain κ P u ∧
      gain κ P u ≤ 1 + κ ∧
      (P *ᵥ u = u → gain κ P u = 1 + κ) ∧
      (P *ᵥ u = 0 → gain κ P u = 1) := by
  sorry

/-! ## C3 — `rank_deficient_unit_gain` (Theorem 2) -/

/-- **C3.** If `rank P = r < m`, then there is a nonzero unit displacement in `ker P`,
whose captured fraction is `0` and whose gain is exactly `1`. -/
theorem rank_deficient_unit_gain {P : Matrix (Fin m) (Fin m) ℝ} (hP : IsOrthProjector P)
    {κ : ℝ} (hκ : 0 ≤ κ) {r : ℕ} (hrank : P.rank = r) (hr : r < m) :
    ∃ v : Fin m → ℝ, v ≠ 0 ∧ sqNorm v = 1 ∧ P *ᵥ v = 0 ∧
      capturedFraction P v = 0 ∧ gain κ P v = 1 := by
  sorry

/-! ## C4 — `worstcase_deadline` (Theorem 2, Eq. 7) -/

/-- **C4.** Under the declared dissipation-budget model with budget `B > 0`:
every schedule meeting the budget obeys the deadline bound `τ ≥ uᵀ(I+κP)⁻¹u/B`, and over
unit displacements the greatest such bound is exactly `1/B` — the independent baseline —
whenever `rank P = r < m`.  Hence a rank-deficient shared channel does not improve the
worst-case unit-displacement deadline, for any finite `κ ≥ 0`. -/
theorem worstcase_deadline {P : Matrix (Fin m) (Fin m) ℝ} (hP : IsOrthProjector P)
    {κ : ℝ} (hκ : 0 ≤ κ) {r : ℕ} (hrank : P.rank = r) (hr : r < m) {B : ℝ} (hB : 0 < B) :
    (∀ (u : Fin m → ℝ) (τ : ℝ), 0 < τ → channelCost κ P u τ ≤ B →
        deadlineBound κ P B u ≤ τ) ∧
      IsGreatest {t : ℝ | ∃ u : Fin m → ℝ, sqNorm u = 1 ∧ t = deadlineBound κ P B u}
        (1 / B) := by
  sorry

/-! ## C5 — `top_subspace_mean_cost` (Theorem 3, Eq. 8) -/

/-- **C5.** Let `C = U diag(lam) Uᵀ` be a spectral decomposition of the task second moment
with an orthogonal `U` and *sorted* (antitone) eigenvalues `lam₁ ≥ ⋯ ≥ lamₘ`, and let
`Q = U diag(𝟙_{i<r}) Uᵀ` be the orthogonal projector onto the corresponding top-`r`
eigenspace.  Then `Q` is a rank-`r` orthogonal projector, the mean cost obeys paper Eq. 8,
`Q` captures the mass `∑_{i<r} lam i`, and no rank-`r` orthogonal projector captures more
mass or achieves a smaller expected cost. -/
theorem top_subspace_mean_cost {r : ℕ} (hr : r ≤ m)
    {C U : Matrix (Fin m) (Fin m) ℝ} {lam : Fin m → ℝ}
    (hU : Uᵀ * U = 1) (hlam : Antitone lam) (hC : C = U * Matrix.diagonal lam * Uᵀ)
    {κ : ℝ} (hκ : 0 ≤ κ) :
    IsOrthProjector (U * topIndicator m r * Uᵀ) ∧
      (U * topIndicator m r * Uᵀ).rank = r ∧
      (∀ P : Matrix (Fin m) (Fin m) ℝ, IsOrthProjector P →
        meanCostTau κ P C = Matrix.trace C - (κ / (1 + κ)) * Matrix.trace (P * C)) ∧
      Matrix.trace ((U * topIndicator m r * Uᵀ) * C)
        = ∑ i ∈ Finset.univ.filter (fun i : Fin m => (i : ℕ) < r), lam i ∧
      (∀ P : Matrix (Fin m) (Fin m) ℝ, IsOrthProjector P → P.rank = r →
        Matrix.trace (P * C) ≤ Matrix.trace ((U * topIndicator m r * Uᵀ) * C) ∧
        meanCostTau κ (U * topIndicator m r * Uᵀ) C ≤ meanCostTau κ P C) := by
  sorry

/-- Unconditional corollary of C5: for *every* symmetric task second moment `C` a
minimizing rank-`r` orthogonal projector exists and is the projector onto a top-`r`
eigenspace.  Together with `exists_sorted_spectral_decomposition` this shows that the
spectral hypotheses of `top_subspace_mean_cost` restrict nothing. -/
theorem top_subspace_mean_cost_of_isSymm {r : ℕ} (hr : r ≤ m)
    {C : Matrix (Fin m) (Fin m) ℝ} (hCs : Cᵀ = C) {κ : ℝ} (hκ : 0 ≤ κ) :
    ∃ Q : Matrix (Fin m) (Fin m) ℝ, IsOrthProjector Q ∧ Q.rank = r ∧
      ∀ P : Matrix (Fin m) (Fin m) ℝ, IsOrthProjector P → P.rank = r →
        Matrix.trace (P * C) ≤ Matrix.trace (Q * C) ∧
          meanCostTau κ Q C ≤ meanCostTau κ P C := by
  sorry

/-! ## C6 — `isotropic_rank_fraction` (Eq. 9) -/

/-- **C6.** For an isotropic task second moment `C = I/m`, every rank-`r` orthogonal
projector captures exactly the fraction `r/m`, and the mean cost is
`1 - (κ/(1+κ)) (r/m)` (paper Eq. 9). -/
theorem isotropic_rank_fraction (hm : 0 < m) {r : ℕ} {P : Matrix (Fin m) (Fin m) ℝ}
    (hP : IsOrthProjector P) (hPrank : P.rank = r) {κ : ℝ} (hκ : 0 ≤ κ) :
    Matrix.trace (P * ((m : ℝ)⁻¹ • (1 : Matrix (Fin m) (Fin m) ℝ))) = (r : ℝ) / m ∧
      meanCostTau κ P ((m : ℝ)⁻¹ • (1 : Matrix (Fin m) (Fin m) ℝ))
        = 1 - (κ / (1 + κ)) * ((r : ℝ) / m) := by
  sorry

end Viridis.Run125V2

/- Engine-3 immutable source unit: Witnesses.lean -/

/-!
# Non-vacuity witnesses

For every formal target of `STATEMENT_CONTRACT.md` this file exhibits explicit data
satisfying *all* hypotheses of the corresponding theorem, together with the concrete
numerical conclusion obtained by instantiating the theorem at that data.  This rules out
vacuous formalizations.

The running witness is the two-dimensional model `m = 2` with the rank-one orthogonal
projector `P₂ = diag(1,0)`, mirroring the paper's own aligned / null-space controls
(`κ = 4.5` gives the aligned gain `5.5` and the orthogonal gain `1.0`).
-/

namespace Viridis.Run125V2

open Matrix

/-- The rank-one orthogonal projector `diag(1,0)` in dimension two. -/
def P₂ : Matrix (Fin 2) (Fin 2) ℝ := !![1, 0; 0, 0]

theorem P₂_isOrthProjector : IsOrthProjector P₂ := by
  sorry

theorem P₂_trace : Matrix.trace P₂ = 1 := by
  sorry

theorem P₂_rank : P₂.rank = 1 := by
  sorry

/-! ### C1 — `shared_channel_inverse` is non-vacuous -/

/-- Witness for C1: `(I + 3P₂)⁻¹ = I - (3/4) P₂`. -/
theorem witness_shared_channel_inverse :
    (mobility (3 : ℝ) P₂)⁻¹ = 1 - ((3:ℝ) / 4) • P₂ := by
  sorry

/-! ### C2 — `directional_gain_bounds` is non-vacuous -/

/-- Witness for C2, aligned direction: with `κ = 4.5`, a displacement inside `range P₂`
has gain exactly `5.5`. -/
theorem witness_directional_gain_aligned :
    gain (4.5 : ℝ) P₂ ![1, 0] = 5.5 := by
  sorry

/-- Witness for C2, orthogonal direction: with `κ = 4.5`, a displacement in `ker P₂`
has gain exactly `1`. -/
theorem witness_directional_gain_orthogonal :
    gain (4.5 : ℝ) P₂ ![0, 1] = 1 := by
  sorry

/-! ### C3 — `rank_deficient_unit_gain` is non-vacuous -/

/-- Witness for C3: the hypotheses `rank P₂ = 1 < 2` are met, so a unit direction of
gain one exists. -/
theorem witness_rank_deficient_unit_gain :
    ∃ v : Fin 2 → ℝ, v ≠ 0 ∧ sqNorm v = 1 ∧ P₂ *ᵥ v = 0 ∧
      capturedFraction P₂ v = 0 ∧ gain (4.5 : ℝ) P₂ v = 1 := by
  sorry

/-! ### C4 — `worstcase_deadline` is non-vacuous -/

/-- Witness for C4: with budget `B = 2`, the worst-case unit-displacement deadline is
exactly `1/2`, the independent baseline. -/
theorem witness_worstcase_deadline :
    IsGreatest {t : ℝ | ∃ u : Fin 2 → ℝ, sqNorm u = 1 ∧ t = deadlineBound (4.5 : ℝ) P₂ 2 u}
      (1 / 2) := by
  sorry

/-! ### C5 — `top_subspace_mean_cost` is non-vacuous -/

/-- The sorted spectrum `(2,1)` of the two-dimensional witness ensemble. -/
def lam₂ : Fin 2 → ℝ := ![2, 1]

theorem lam₂_antitone : Antitone lam₂ := by
  sorry

/-- Witness for C5: with `U = I`, `C = diag(2,1)` and `r = 1`, the top-`1` eigenprojector
`Q = diag(1,0)` is a rank-one orthogonal projector capturing the mass `2`, and no rank-one
orthogonal projector captures more. -/
theorem witness_top_subspace_mean_cost :
    IsOrthProjector ((1 : Matrix (Fin 2) (Fin 2) ℝ) * topIndicator 2 1 * (1 : Matrix (Fin 2) (Fin 2) ℝ)ᵀ) ∧
      ((1 : Matrix (Fin 2) (Fin 2) ℝ) * topIndicator 2 1 * (1 : Matrix (Fin 2) (Fin 2) ℝ)ᵀ).rank = 1 ∧
      Matrix.trace (((1 : Matrix (Fin 2) (Fin 2) ℝ) * topIndicator 2 1 *
        (1 : Matrix (Fin 2) (Fin 2) ℝ)ᵀ) * Matrix.diagonal lam₂) = 2 ∧
      ∀ P : Matrix (Fin 2) (Fin 2) ℝ, IsOrthProjector P → P.rank = 1 →
        Matrix.trace (P * Matrix.diagonal lam₂) ≤ 2 := by
  sorry

/-! ### C6 — `isotropic_rank_fraction` is non-vacuous -/

/-- Witness for C6: in dimension two the rank-one projector `P₂` captures exactly the
isotropic fraction `1/2`. -/
theorem witness_isotropic_rank_fraction :
    Matrix.trace (P₂ * ((2 : ℝ)⁻¹ • (1 : Matrix (Fin 2) (Fin 2) ℝ))) = 1 / 2 ∧
      meanCostTau (4.5 : ℝ) P₂ ((2 : ℝ)⁻¹ • (1 : Matrix (Fin 2) (Fin 2) ℝ))
        = 1 - (4.5 / (1 + 4.5) : ℝ) * (1 / 2) := by
  sorry

end Viridis.Run125V2

namespace Viridis.Run125V2

open Matrix

/-! ## Claims version 1 left out

Report #160 (@Agwstin) found two witnesses that dropped a conclusion. The rest was found while
preparing this version. -/

/-- C5 witness: for `C = diag(2,1)` the top eigenprojector minimises the mean cost among rank-one
orthogonal projectors. -/
theorem mean_cost_witness (P : Matrix (Fin 2) (Fin 2) ℝ) (hP : IsOrthProjector P)
    (hr : P.rank = 1) :
    meanCostTau (4.5 : ℝ) ((1 : Matrix (Fin 2) (Fin 2) ℝ) * topIndicator 2 1 *
        (1 : Matrix (Fin 2) (Fin 2) ℝ)ᵀ) (Matrix.diagonal lam₂)
      ≤ meanCostTau (4.5 : ℝ) P (Matrix.diagonal lam₂) := by
  sorry

/-- C4 witness: under dissipation budget `2`, every schedule within budget respects the deadline. -/
theorem deadline_witness (u : Fin 2 → ℝ) (τ : ℝ) (hτ : 0 < τ)
    (h : channelCost (4.5 : ℝ) P₂ u τ ≤ 2) : deadlineBound (4.5 : ℝ) P₂ 2 u ≤ τ := by
  sorry

/-- Eq. 9 for an actual finite ensemble of tasks `u k` with weights `w k`: the expected cost times
`τ` is `tr C - κ/(1+κ) tr (P C)`, where `C` is the ensemble's second moment. -/
theorem ensemble_mean_cost {m : ℕ} {ι : Type*} [Fintype ι] (w : ι → ℝ) (u : ι → Fin m → ℝ)
    {P : Matrix (Fin m) (Fin m) ℝ} (hP : IsOrthProjector P) {κ τ : ℝ} (hκ : 0 ≤ κ) (hτ : τ ≠ 0) :
    (∑ k, w k * channelCost κ P (u k) τ) * τ
      = Matrix.trace (∑ k, w k • Matrix.vecMulVec (u k) (u k))
        - (κ / (1 + κ)) * Matrix.trace (P * ∑ k, w k • Matrix.vecMulVec (u k) (u k)) := by
  sorry

/-- After Eq. 10: as the channel strength grows without bound, the isotropic mean cost tends to
`1 - r/m`. Missing rank stays visible. -/
theorem isotropic_strong_channel_limit {m : ℕ} (hm : 0 < m) {r : ℕ} {P : Matrix (Fin m) (Fin m) ℝ}
    (hP : IsOrthProjector P) (hPrank : P.rank = r) :
    Filter.Tendsto (fun κ : ℝ => meanCostTau κ P ((m : ℝ)⁻¹ • (1 : Matrix (Fin m) (Fin m) ℝ)))
      Filter.atTop (nhds (1 - (r : ℝ) / m)) := by
  sorry

/-- Negative control: with `P = I` there is no missing direction and every task gains `1 + κ`. -/
theorem full_rank_control {m : ℕ} {κ : ℝ} (hκ : 0 ≤ κ) {u : Fin m → ℝ} (hu : u ≠ 0) :
    gain κ (1 : Matrix (Fin m) (Fin m) ℝ) u = 1 + κ := by
  sorry

/-- Negative control: a channel that removes mobility, `I - 0.6 P`, raises the aligned cost by
exactly `2.5`. -/
theorem negative_channel_control (τ : ℝ) :
    channelCost (-0.6 : ℝ) P₂ ![1, 0] τ = 2.5 * baselineCost ![1, 0] τ := by
  sorry

end Viridis.Run125V2
