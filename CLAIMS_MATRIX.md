# CLAIMS MATRIX — Viridis Canon

**Purpose.** Lean type-checking guarantees exactly one thing: *the proof term
inhabits the stated type.* It does **not** guarantee that the stated type means
what the theorem's name suggests, that the hypotheses are physically realizable,
or that the assumptions describe nature. This file separates those layers for
every headline result so that no reader mistakes "Lean-checked" for "empirically
established."

For each result: the **informal claim** (what the name/paper suggests), the
**exact Lean conclusion** (what is actually proved), the **required
assumptions**, what is **NOT established**, and a **status label** from
[`THEOREM_STATUS_TAXONOMY.md`](./THEOREM_STATUS_TAXONOMY.md).

> Reading guide for the labels: **Derived** = substantive and self-contained ·
> **Conditional** = true given stated regime assumptions · **Definition-expansion**
> = follows by unfolding a definition · **Bridge-assumption** = the load-bearing
> step is an assumed hypothesis, not a derived fact · **Empirical-hypothesis** =
> requires data to validate · **Conjecture** = stated, not proved · **Exploratory**
> = quarantined, not part of the verified spine.

Last updated: 2026-11-15 (UWMT, SST and SIB rows and the research-scope map added;
earlier rows unchanged since 2026-07-26 except where dated). Module/line references
are to the public repository.

**Coverage boundary.** This matrix audits the headline foundation, flagship,
bridge, and quarantined results listed below. It is not yet a row-by-row audit
of every record in the 76-record catalog. A record absent from this matrix does
not inherit a stronger claim status by omission.

---

## P1 — D-Score (information-theoretic)

| Result | Exact Lean conclusion | Required assumptions | NOT established | Status |
|---|---|---|---|---|
| `mutualInfo_le_entropy_left` | `I(X;Y) ≤ H(X)` for finite discrete `X,Y` on a probability space | `IsProbabilityMeasure μ`, measurability | nothing beyond the inequality | **Derived** |
| `dScore_mem_Icc` | `dScore μ X Y ∈ [0,1]` | probability measure, measurability | that the normalized ratio is a *validated biodiversity / landscape* metric | **Derived** (math) / **Empirical-hypothesis** (as an ecology metric) |

**Note.** P1 is the strongest module: it *constructs* entropy and mutual
information and proves a real bound, then derives a genuinely normalized score.
The only caveat is interpretive — turning this into a field biodiversity index is
an empirical-modeling problem, not a theorem.

---

## P0 — Intelligence Bound (erasure-side footing, post-Wolpert)

**Status of the bound itself.** The physical Intelligence Bound,
dI/dt ≤ P·D/(k_B T ln 2) (product form) or İ ≤ min(ρB, P/(k_B T ln 2)) (P0 form), is
a **Conjecture**. The rows below grade what Lean checks *from* its premises. The
foundation release [10.5281/zenodo.23141592](https://doi.org/10.5281/zenodo.23141592)
states the product form as conditional on named premises PL (R_obs·K ≤ P) and PD
(rate ≤ R_obs·D), neither of which is derived. Downstream "IB self-application"
records inherit that conditional status.

**Reproducibility update (2026-07-26).** Aristotle project
`ba3dccd5-5c4d-4845-84f7-46aa24cd835b` independently reconstructed five proof
bodies while preserving all 47 declaration signatures and non-proof content.
The pinned Lean 4.24 / Mathlib `f897ebcf72cd16f89ab4577d0c826cd14afaafc7`
build and the unchanged 72-declaration P0 axiom audit pass in required CI. This
repairs reproducibility; it does not upgrade any interpretive claim below.

| Result | Exact Lean conclusion | Required assumptions | NOT established | Status |
|---|---|---|---|---|
| `intelligence_bound` | `İ ≤ min(ρ · B, P / (k_B T ln 2))` | `SatisfiesLandauerLimit` (assumed predicate), `B ≠ ⊤`, `ρ ≤ 1` | that any *physical* system must satisfy the assumed Landauer predicate; the physical bound is the Intelligence Bound **conjecture** | **Conditional** |
| `data_bound_lemma_conditional` | `İ ≤ ρ · B` (limsup of a product ≤ product of limsups, for the defined rates) | probability measure, `B ≠ ⊤`, `ρ ≠ ⊤` | that the defined `ρ`, `B` are measurable for a real learner | **Derived** (math) / **Empirical-hypothesis** (as a description of learners) |
| `thermodynamic_bound_lemma` | algebraic rearrangement of `SatisfiesLandauerLimit` | the predicate itself | a *derivation* of the predicate from microphysics | **Definition-expansion** |
| `learning_dissipation_link` | `SatisfiesLandauerLimit` | `h_landauer` (power covers assumed erasure cost), `h_erasure_needed` (erasure ≥ İ) | the same statement as `landauer_dissipation_bound`; no bounded-memory content | **Definition-expansion** |
| `phase_transition_regimes`, `prediction1_rho_dependence` | `min(ρB, P/K)` equals `P/K` below `P* = ρBK` and `ρB` above it | `K = k_B T ln 2 > 0` | any physical phase transition; these are facts about `min` | **Definition-expansion** (elementary) |
| `data_wall` | `ρ ≤ ρ_max ⟹ İ ≤ ρ_max · B` | as `intelligence_bound`; `h_data_limited` present but unused | nothing about power; a corollary of the data arm | **Conditional** |
| `landauer_dissipation_bound` (was `finite_memory_dissipation`) | `P ≥ İ · k_B T ln 2` | `h_landauer`, `h_erasure_needed` | nothing beyond Landauer + transitivity (dead `h_mem`/`C` removed v9.1.0) | **Definition-expansion** ✅ resolved |
| `BoundedMemoryDissipation.bounded_memory_dissipation_floor` | `ε>0 ∧ ε·E ≤ Q ∧ A−E ≤ M ⟹ ε·(A−M) ≤ Q` — bounded-memory dissipation floor, **`hmem` load-bearing** | per-erasure floor `ε>0`, budget `ε·E ≤ Q`, bounded memory `A−E ≤ M` | universal `ε = k_BT ln2` (regime param); the process↔ledger identification | **Derived/Conditional** ✅ Aristotle-verified (`6483ae65`, 2026-06-21; non-vacuity + load-bearing machine-checked) |
| `conditional_conservation` | long-horizon preservation dominates exploitation, NNReal, finite case | finite rates, horizon threshold | unconditional convergence | **Conditional** (non-vacuous) |

**✅ RESOLVED (v9.1.0, 2026-06-21).** Dead `h_mem`/`C` removed; theorem renamed
`landauer_dissipation_bound`. The honest, non-vacuous bounded-memory dissipation
floor — bounded memory **load-bearing**, with machine-checked non-vacuity and a
machine-checked proof that `hmem` cannot be dropped — is the new spine module
`BoundedMemoryDissipation` (Aristotle `6483ae65`; axioms ⊆ {propext, Classical.choice,
Quot.sound}). INV-4 closed.

---

## FMIB — Finite-Memory Intelligence Bound (`FiniteMemoryIntelligenceBound.lean`, added 2026-12-28)

A separately named result. It does **not** prove the 2025 Intelligence Bound, which stays a
**Conjecture** in both its P0 form and its product form. The physics is published (Barato,
Hartich and Seifert 2014; Horowitz and Esposito 2014; Goldt and Seifert 2017; Takahashi and
Hayashi 2026). What is added is a discrete-time, finite-memory statement with a machine-checked
proof and no assumed energy price per bit. Model: a finite memory at one temperature that reads
its world without altering it; learning is the gain in what the memory holds about the world,
caused by its own update; heat is defined by local detailed balance.

| Theorem | What Lean establishes | Hypotheses | NOT established | Status |
|---|---|---|---|---|
| `second_law`, `total_learned_le`, `energy_bound` | heat ≥ drop in joint entropy; mean gross learning rate (bits/s) ≤ `P/(k_B T ln 2) + log₂|M|/(n·dt)` | local detailed balance as the definition of heat; one temperature; reversible support; `P` ≥ mean heat rate | that any real system fits the model; a bound on information in a learner's history; that `P` is power supplied; that summed learning is knowledge held | **Formal: Derived. Interpretive: Empirical-hypothesis** |
| `learned_le_news`, `two_part_bound` | per step `I(M';W) − I(M;W) ≤ I(M';W | M)`; the rate is at most the smaller of the two limits | probability laws only | an outside limit on data: the news term is computed from the same update | **Definition-expansion** (chain rule and a minimum) |
| `pd_bound`, `total_learnedW_le` | on fresh inputs, rate of learning about the world ≤ `D·(P/(k_B T ln 2) + log₂|M|/(n·dt))` | world and reading independent of the memory at every step; `D` a contraction coefficient of the sensor law | the product form for a persistent world read many times (**false** there; `fresh_inputs_needed`, and a numerical case in the foundation map); that `D` is data richness, a dissipation fraction, or set by the biosphere | **Formal: Conditional. Interpretive: Empirical-hypothesis** |
| `isContraction_one`, `bsc_contraction` | `D = 1` always qualifies; `D = (1−2e)²` for a fair bit read with error `e` | probability laws; fair bit and symmetric noise | that `(1−2e)²` is the least such `D` for `0 < e < 1/2` (shown sharp only at `e = 0`) | **Derived** (known: data processing; Ahlswede and Gács 1976) |
| `energy_constant_optimal` | for every `c < 1` some one-bit learner beats `learning ≤ c·heat + B` for every `B` | none beyond the model | optimality at finite speed: the constant is approached only by slow steps | **Derived** |
| `total_learned_eq_stale`, `total_learned_le_stale`, `static_world_learning_bounded` | total learning = total staleness + change in information held; for a world that never changes, total learning ≤ `log |W|` | probability laws; the run model | that staleness measures anything of value: pure noise makes knowledge stale as fast as a living system does | **Derived** (a telescoping identity plus `0 ≤ I ≤ log`) |
| `stale_nonneg_of_autonomous`, `cost_of_staying_current` | a world that moves by its own kernel can only lower what the memory knows; staleness rate (bits/s) ≤ `P/(k_B T ln 2) + log₂|M|/(n·dt)` | world's next state depends on its present state only (first result); the T1 hypotheses (second) | a floor on the power any real monitor needs; anything about which changes are worth tracking | **Formal: Derived. Interpretive: Empirical-hypothesis** |
| `stale_can_be_negative` | counterexample: a run in which the world copies the memory has staleness `-log 2`; staleness is a loss only under a further condition | — | — | **Formal: Derived (counterexample)** |
| `rich_world_capacity`, `states_double`, `one_more_part_one_more_bit` | for a world of `n` two-state parts, every memory holds ≤ `n` bits about it; a perfect copy of fair independent parts holds exactly `n`; the state count is `2^n` | finite model; uniform world for the attained half | that a real ecosystem with more species has more independent parts; any exponential growth of information (the count of states is exponential, the information is linear) | **Formal: Derived. Interpretive: Empirical-hypothesis** |
| `locked_parts_hold_one_bit`, `modes_single` | negative controls: parts locked together hold one bit; one dominant part gives one effective mode, however many parts | world carried by two configurations; one non-zero variance | — | **Formal: Derived** |
| `one_le_modes`, `modes_le_card`, `modes_const` | effective modes `(Σv)²/Σv²` lie between 1 and the number of parts, equal to it when all vary equally | non-negative variances, not all zero | that field estimates of modes are unbiased | **Formal: Derived (Definition-expansion)** |
| `ceiling_mono_power`, `ceiling_anti_temp`, `ceiling_ratio` | the T1 ceiling rises with power, falls with temperature, and cooling `T → T'` multiplies it by exactly `T/T'` | `k_B, T, T' > 0` | that cooling by vegetation raises the ceiling materially (3 K near 300 K is about 1%); that richer biomes capture more power | **Formal: Derived (Definition-expansion). Interpretive: Empirical-hypothesis** |
| `memory_must_match_world`, `static_rich_world_total` | a memory that fully knows a world has at least as many states; a static world of `n` parts yields ≤ `n` bits in total | finite model; static world for the second | anything about what an AI should preserve | **Formal: Derived** |
| `core_statement`, `substitute_teaches_nothing`, `capacity_strictMono`, `parts_gained_bits_gained`, `learner_prefers_richer_world` | six-part core statement: learning ≤ news; `n` independent parts hold exactly `n` bits; `k` parts gained or lost are `k` bits; a source independent of the world teaches nothing at any energy; a static world yields a finite total; a learner whose value strictly increases with what it can know values a richer world more | finite model; WANTS (value strictly increasing in knowledge) for the last part | RICH (more species means more independent parts), NOSUB (no other source supplies the same news), RESTORE (restoration adds independent parts): all empirical, none proven; that any AI satisfies WANTS; the 2025 Intelligence Bound | **Formal: Derived. Interpretive: Empirical-hypothesis** |
| `coarse_graining_loses`, `collapse_loses_all` | merging world states by any map never raises what a memory holds about the world; merging a fair bit's two states loses the whole bit | finite model | that a given real loss of species is such a merging; how much is lost in any real case | **Formal: Derived. Interpretive: Empirical-hypothesis** |
| `info_prodLaw`, `independent_part_adds`, `unknown_part_adds_nothing` | information adds over independent (memory, world) pairs of any finite size; a part the memory is independent of adds nothing | the two pairs are independent of each other | that parts of a real ecosystem are independent | **Formal: Derived** |
| `memory_states_ge_exp` | a memory holding `I` nats has at least `exp I` states | finite model | anything about real overseers | **Formal: Derived** |
| `core_conditional`, `no_gain_without_RICH` | with RICH, WANTS and RESTORE as hypotheses, the learner values the restored world strictly more; without RICH nothing changes | RICH, WANTS, RESTORE (all assumed, none proven) | RICH, RESTORE (empirical); WANTS (a premise about the learner) | **Formal: Derived (Definition-expansion). Interpretive: Empirical-hypothesis** |

**How this relates to the rows above and below.** The P0 premise `SatisfiesLandauerLimit` is
about information in a learner's history. It cannot be derived for that measure: a one-bit memory
that flips when it reads a 1 records one bit per step in its history at zero heat. FMIB derives
the corresponding bound for information the memory *holds*. The headline inequalities of
`BoundedMemoryDissipation` and `BoundedMemoryLearning` follow from `total_learned_le` with
`ε = k_B T ln 2` and no assumed price per erasure, for learners that fit the model. No status
label in this file is changed by FMIB. `FiniteMemoryIntelligenceBound_FOUNDATION_MAP.md` lists
every result that uses the Intelligence Bound and what each would need before it could lean on
FMIB: 2 of 69 do today.

---

## BoundedMemoryLearning / BiosphereErasureBound (the recovered footing)

| Result | Exact Lean conclusion | Required assumptions | NOT established | Status |
|---|---|---|---|---|
| `bounded_memory_forces_erasure` | `A − E ≤ M ⟹` erasure `E ≥ A − M` | acquisition `A`, capacity `M` reals | a universal per-bit constant | **Conditional** |
| `erasure_dissipation_floor` | dissipation `≥ ε·(A−M)` | per-erasure cost `ε` as an *operating-regime* assumption | that `ε = k_B T ln 2` universally (reversible-computing loophole explicitly encoded) | **Conditional** |
| `sustained_learning_bound` | finite-horizon inequality on sustained acquisition | bounded memory + ε-regime | infinite-horizon / acquisition-side floor | **Conditional** |
| `reversible_regime_imposes_no_bound` | with `ε = 0`, the budget inequality holds for every `A` | `ε = 0`, `P, τ ≥ 0` | that a reversible learner escapes every bound: FMIB `total_learned_le` still holds with reversible steps, because heat must carry away the entropy the memory loses | **Derived** (about the ε-ledger only) |
| `biosphere_erasure_floor`, `erasure_floor_positive`, `stewardship_power_floor` | positive erasure/power floors given `ε_L, D > 0` | `ε_L`, complexity `D`, rate `r` as positives | empirical values of `ε_L`, `D` | **Conditional** |

**Note.** This is the post-Wolpert reconstruction and it is conducted honestly:
acquisition vs. erasure are distinguished, `ε` is a regime assumption, and the
reversible loophole is a theorem, not a footnote.

---

## P2 — HDFM / dendritic corridors (graph theory)

| Result | Exact Lean conclusion | Required assumptions | NOT established | Status |
|---|---|---|---|---|
| `tree_edge_removal_partition` | `¬ (T.deleteEdges {e}).Connected` — removing an edge **disconnects** the tree | `T` connected & acyclic | the strictly stronger "**exactly two** components" (true for trees, but not proved here) | **Derived** (for the stated `¬Connected` conclusion) |
| `tree_every_edge_is_bridge`, `tree_edge_count` | standard tree facts | finite tree | — | **Derived** |
| `dendritic_minimum_cost`, `dendritic_max_info_efficiency` | cost/efficiency results on the model graph | the model's cost & info definitions | that the model's cost function matches field economics | **Conditional** |

**Fixed in v9.1.0.** The docstring previously said "partitions into exactly two
connected components"; corrected to match the `¬Connected` conclusion.

---

## P3 — Goodhart impossibility / alignment-as-feasibility

| Result | Exact Lean conclusion | Required assumptions | NOT established | Status |
|---|---|---|---|---|
| `proxy_misalignment_implies_dscore_loss` | `∃ a L, proxyAligned a K ∧ (a L).dscore < L.dscore` — there **exists** a landscape on which a proxy-aligned agent loses D-Score | `proxyAligned` defined to **zero every component outside the proxy K** | that **every** partial-objective optimizer Goodharts (the def is strong; the result is existential) | **Conditional** |
| `goodhart_inevitable` | existential form over proxy-aligned agents | same strong `proxyAligned` | universal failure of all bounded-rational optimizers | **Conditional** |

**Note.** The result is valid and useful, but its force comes from the
definition of `proxyAligned` (zero outside `K`). A weaker, more realistic agent
model (down-weights, not zeroes) is the natural next strengthening.

---

## P4 — Thermodynamic economics

| Result | Exact Lean conclusion | Required assumptions | NOT established | Status |
|---|---|---|---|---|
| `thermodynamic_production_bound` | `F ≤ η·P·D/(k_B T ln 2)` | IB structure | — | **Conditional** |
| `non_substitutability_D_essential` / `_P_essential` | `F(P,0)=0` and `F(0,D)=0` — **boundary essentiality** | η,kBT bounded | "perfect complements / Leontief / σ=0" — the isoquant `D=c·F₀/(η·P)` is a **rectangular hyperbola**, so substitution is **positive** for D>0 | **Definition-expansion** (boundary essentiality only) |
| `steady_state_necessity` | `P_max / kBT_min < ⊤` — the rate ceiling is **finite** | finite power, positive min temperature | that material-throughput growth **must** enter a steady state, or that efficiency is the **only** growth source | **Definition-expansion** |
| `infinite_foreclosure_cost` | `∫_{[0,∞)} v_min·rate = ⊤` — an **undiscounted** positive flow diverges | positive flow, **no discounting** | infinite cost under "**any** valuation framework" — discounting/declining valuation gives finite present value | **Conditional** |

**Fixed in v9.1.0.** Leontief / perfect-complements / σ=0 language withdrawn from
P4 docstrings; claims reduced to boundary essentiality and finiteness. A genuine
zero-substitution claim would require switching to a CES/Leontief production form
(deferred; see §Open).

---

## UWMT — Universal Water-Filling (`UniversalWaterfilling.lean`, added 2026-11-15)

| Result | Exact Lean conclusion | Required assumptions | NOT established | Status |
|---|---|---|---|---|
| `uwmt_concave_optimum_is_waterfilling`, `kkt_active_set_equalises_marginal_at_lambda` | for `V = (c₁x − k₁x²/2) + (c₂(R−x) − k₂(R−x)²/2)`, `x* = (c₁−c₂+k₂R)/(k₁+k₂)` equalises the two marginals and maximises `V` over **all real** `x` | `k₁, k₂ > 0` | more than **two** channels; any concave value other than this quadratic; the constraint `0 ≤ x ≤ R` (no active set or corner case is modelled); a "universal" or "meta" theorem over the nine-member family named in the docstring | **Derived** (two-channel quadratic model) |
| `envelope_dVdB_equals_lambda` | `dV*/dB = λ*` for the same model | `k₁ + k₂ > 0` | the envelope identity for a general value function | **Derived** (same model) |
| `entropic_linear_optimum_is_gibbs_softmax` | the softmax weights are positive, sum to 1, and `g_i/τ − ln x_i` is constant in `i` | `n > 0`, `τ > 0` | that the softmax **maximises** the entropy-regularised objective — no objective is defined and no optimality is proved | **Definition-expansion** |
| `maxshare_monotone_decreasing_in_temperature` | `1/(1+e^{−Δ/τ})` is strictly decreasing in `τ` | `Δ > 0`, `0 < τ₁ < τ₂` | any statement about a physical temperature | **Definition-expansion** (elementary) |
| `convexity_crosses_zero_flips_interior_to_corner` | `2(B/2)^p − B^p` is positive for `p < 1`, zero at `p = 1`, negative for `p > 1` | `B > 0` | a phase transition in any system; this compares an even split with no split for a power-law value | **Derived** (elementary) |
| `keystone_IB_ceiling` | `rate·(k_B·T·ln2) ≤ P·D ⟹ rate ≤ P·D/(k_B·T·ln2)` | the hypothesis itself; `ln2` is an arbitrary positive real | that any allocation "obeys the Intelligence Bound" — the hypothesis **is** the bound, multiplied through | **Definition-expansion** |

**Note.** The module proves correct facts about three small models. It does not
prove one theorem that unifies them, and the Intelligence Bound enters only as an
assumed inequality. Allocation results cited from this module apply to the
two-channel quadratic case.

---

## SST — Stewardship Setpoint (`StewardshipSetpoint.lean`, added 2026-11-15)

| Result | Exact Lean conclusion | Required assumptions | NOT established | Status |
|---|---|---|---|---|
| `golden_rule_gprime_eq_r`, `phi_concave_unique_max` | for logistic `g(D) = ρD(1 − D/K)`, `D* = (K/2)(1 − r/ρ)` satisfies `g'(D*) = r` and is the unique maximiser of `g(D) − rD` | `K, ρ > 0` | that `D*` solves a discounted optimal-control problem (none is formalised); that any real stock regenerates logistically | **Derived** (logistic model) — the classical Clark golden rule |
| `sustainable_ratio_le_one_half`, `steward_ib_self_application` | `D*/K = ½(1 − r/ρ) ≤ ½`, with equality iff `r = 0` | `0 ≤ r < ρ` | a "never harvest more than half" rule outside logistic growth; any Intelligence Bound content — `Ω` is a free positive constant and no bound on a rate is used | **Definition-expansion** (of `D*`) |
| `forcing_collapses_capacity_when_phiOmega_gt_rho` | `ρD(1 − D/K) − φΩD < 0` for every `D > 0` | `φΩ > ρ` | convergence `D → 0` of a trajectory (no dynamics are formalised; the sign of the rate is shown) | **Conditional** |
| `setpoint_J_beats_forcing_J` | `0 < g(D*)/r` | `0 < r < ρ` | a comparison of two policies' discounted values — `J_force = 0` is asserted in the docstring, not derived | **Definition-expansion** (name stronger than conclusion) |
| `clark_collapse_threshold_r_ge_rho`, `Dstar_decreasing_in_discount`, `duty_cycle_lt_one` | sign and monotonicity facts about `D*` and `u*` | parameter ranges as stated | — | **Derived** (elementary) |
| `orar_extremum_seeking_converges_to_Dstar` | `g'(D) − r` is positive below `D*` and negative above | `0 ≤ r < ρ` | convergence of any extremum-seeking controller | **Conditional** (name stronger than conclusion) |

**Note.** These are textbook renewable-resource results for logistic growth,
correctly proved. The "at most one half" setpoint is a property of the logistic
curve (maximum sustainable yield at `K/2`), not a general stewardship law and not
a consequence of the Intelligence Bound.

---

## SIB — Symbiotic Intelligence Bound (`SymbioticIntelligenceBound.lean`, added 2026-11-15)

| Result | Exact Lean conclusion | Required assumptions | NOT established | Status |
|---|---|---|---|---|
| `joint_bound_from_partners` | the sum of two rates is at most `(P_A D_A + P_E D_E)/ε_L` | **each partner's Intelligence Bound, with a subsidy term, as a hypothesis**; subsidies cancel | either partner's bound; that subsidies cancel in any real coupled system | **Bridge-assumption** |
| `ness_reciprocity`, `no_perpetual_learning`, `symbiotic_surplus_threshold` | linear-arithmetic consequences of the stated identities | the identities themselves (conservation, stationarity, `Φ_net ≤ σ_total`) | that those identities hold for a learner–environment pair | **Definition-expansion** |
| `cos_sq_extraction_bounded` | `inner² ≤ n_a·n_E ⟹ 0 ≤ inner²/(n_a·n_E) ≤ 1` | Cauchy–Schwarz **assumed** as `hcs` over reals | any Fisher–Rao geometry; no inner-product space appears | **Definition-expansion** |

---

## Trees Cannot Cut — raster topology (rung L2, added 2026-11-11)

| Result | Exact Lean conclusion | Required assumptions | NOT established | Status |
|---|---|---|---|---|
| `Candidate.main` (`TreesCannotCut/Insertion.lean`) : `ViridisStatements.P1.Insertion.Statement` | For every finite raster `B ⊆ ℤ²` and pixel `p ∉ B`, `enclosed (insert p B) − C8 (insert p B) + χ (insert p B) = enclosed B − C8 B + χ B`, with barrier 8-connectivity and complement 4-connectivity | none beyond the definitions (no hypothesis on the 3×3 neighbourhood of `p`) | that real fire spread follows 4-connectivity through unburnable pixels; anything about wildfire, roads or treatment placement; the full TCC identity `enclosed = C8 − χ` as a separate statement (`Candidate.bridge_eq` proves it in the same file but it is not a frozen statement) | **Derived** (math) |

**Note.** Statement and proof were produced by the Viridis engine (run
`2026-11-09_P1`, task P1-T003) and are copied byte-for-byte; hashes are in
`TreesCannotCut/PROVENANCE.md`. The empirical wildfire replication that motivates
the raster result is a separate, **Empirical-hypothesis** layer and is not graded
here.

---

## P9 — AI Safety  ⚠ EXPLORATORY (quarantined v9.1.0)

**Removed from the verified spine and from `defaultTargets`.** Retained for
research. Listed here for full transparency.

| Result | Exact Lean conclusion | What's wrong | Status |
|---|---|---|---|
| `ai_conservation_alignment` | `∃ T₀, ∀ T > T₀, …`, **proved with `T₀ = ⊤`** so `T > ⊤` is unsatisfiable | **VACUOUS** — establishes nothing | **Exploratory** (broken) |
| `deception_power_cost` | `0 < ΔI · kBT_ln2` | no term for deceptive-system power; proves no lower bound on it | **Exploratory** (mislabeled) |
| `complete_alignment_framework` | `a < b ∨ a = b` (i.e. `a ≤ b`) | does not show a rational agent must preserve the biosphere | **Exploratory** (trivial) |
| `misalignment_self_defeat` | `min(ρ₂·B, P/c) ≤ min(ρ₁·B, P/c)` given `ρ₂ ≤ ρ₁` | **assumes** lower ρ; the biological D→ρ link is unformalized (`AISystem.D` unused by `ibCeiling`) | **Exploratory** (assumption-loaded) |
| `data_wall_containment`, `containment_*`, `*_limited_ceiling` | genuine monotonicity/min facts | fine as stated, but they are facts about `min`, not safety guarantees | **Definition-expansion** |

A non-vacuous reconstruction (real `T₀`, a power term for deception, a formal
D→ρ bridge) is queued for a fresh Aristotle pass before P9 can re-enter the spine.

---

## Bridges

| Result | Exact Lean conclusion | Issue | Status |
|---|---|---|---|
| `Bridge_MissionFeasibility.mission_feasibility` | `Feasible e m ↔ r ≤ P/(k_B T ln2)` over **local** definitions | imports only `Mathlib`; rebuilds analogues of P0/P3/P4 rather than importing them | **Bridge-assumption** — ⚠ should import the pillars (INV-5) |
| `Bridge_BiosphereProductivity.*` | IB ⇄ NPP duality, 6 thm | self-contained; genuine | **Conditional** |
| `Bridge_EcoChainInstrument.*` | operator ↔ instrument layer | self-contained | **Conditional** |

**Open.** `Bridge_MissionFeasibility` should `import ViridisCanon.P0 / P1 / P3 /
P4` and bridge the *existing* definitions, so the dependency graph is real rather
than re-declared. Deferred to a forge pass (changes proof content).

---

## Research-scope support map (added 2026-11-15)

What the rows above support for each direction the research program names. "Support"
means machine-checked mathematics exists; it never means field or laboratory evidence.

| Direction | Supported by | Grade | Missing |
|---|---|---|---|
| A learner has a physical resource budget | `BoundedMemoryLearning`, `BoundedMemoryDissipation`, P0 min form | **Conditional** — the strongest footing in the canon | a measured per-erasure cost `ε` for any real system |
| Common information measures across living and engineered systems | P1 D-Score | **Derived** (math) / **Empirical-hypothesis** (as a metric) | field validation of the metric |
| Allocation of a constrained budget | UWMT | **Derived** for the two-channel quadratic model only | `n` channels, general concave value, inequality constraints |
| Stewardship setpoint | SST | **Derived** for logistic growth only | a formalised control problem; any non-logistic stock |
| Physical control surfaces for AI systems | none — P9 is quarantined | **Exploratory** | a non-vacuous reconstruction |
| Ecosystems as information-thermodynamic systems | `BiosphereErasureBound`, `Bridge_BiosphereProductivity` | **Conditional** | empirical `ε_L`, `D`; the process↔ledger identification |
| Universal limits on intelligence | contradicted as a universal: `reversible_regime_imposes_no_bound` | **Derived** negative result | — |

**Foundation.** The statement the canon can carry is the bounded-memory erasure
floor: a learner with memory `M` that acquires `A` bits erases at least `A − M` and
dissipates at least `ε·(A − M)`, with `ε` a stated regime parameter. The product
form `dI/dt ≤ P·D/(k_B T ln 2)` remains a conjecture with premises PL and PD
undischarged.

---

## Open items deferred to a fresh Aristotle pass (not claimed verified in v9.1.0)

1. ~~**P0** — make `h_mem` load-bearing~~ ✅ **DONE v9.1.0** (module `BoundedMemoryDissipation`, Aristotle `6483ae65`).
2. **P4** — optional: replace `F=η·P·D/c` with a CES/Leontief form if a genuine
   zero-substitution claim is wanted (otherwise the boundary-essentiality framing
   here stands).
3. **Bridges** — `Bridge_MissionFeasibility` to import the real pillars.
4. **P9** — full non-vacuous reconstruction before any spine re-entry.
5. **UWMT** — an `n`-channel water-filling theorem for a general strictly concave
   value under `0 ≤ x_i`, `Σ x_i = R`, and an optimality proof for the entropic face,
   if the "universal" title is to stand (added 2026-11-15).
6. **SST** — formalise the discounted control problem and derive `D*` from it; state
   the logistic assumption in every theorem name or docstring that cites the
   one-half ratio (added 2026-11-15).
7. **Docstrings** — `keystone_IB_ceiling`, `steward_ib_self_application`,
   `setpoint_J_beats_forcing_J` and `orar_extremum_seeking_converges_to_Dstar` claim
   more than their conclusions. Rewording changes Lean source and its hashes, so it
   waits for a forge pass (added 2026-11-15).

These are proof-content changes; per the Aristotle-first gate they require a fresh
machine-checked pass and are **not** asserted as verified in this release.
