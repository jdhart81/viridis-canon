# Foundation map: what the Finite-Memory Intelligence Bound does and does not support

Prepared 2026-12-28 with `FiniteMemoryIntelligenceBound.lean` (theorems T1 to T6). This file changes no status label. It is a reading aid for deciding what to re-base.

## How to read this

**The theorem.** For a finite-memory learner at one temperature that reads its world without altering it:

- T1: mean gross learning rate (bits/s) ≤ P/(k_B T ln 2) + log₂|M|/(n·dt), where P is at least the mean heat given off per second.
- T2: learning in a step ≤ the news taken in, I(M';W | M).
- T3: the smaller of the two.
- T4: on fresh inputs read through a sensor with contraction coefficient D, mean rate of learning about the world ≤ D·(P/(k_B T ln 2) + log₂|M|/(n·dt)).

**Premises a result would need before it could lean on T1 to T4.** Every use needs at least the first.

| Name | Premise |
|---|---|
| MODEL | The system is a finite-memory, read-only learner at one temperature; the rate is gross learning by what the memory holds (`learned`), not information in its history; P is heat given off; the bound is a long-run average with the memory term. |
| FRESH-D | Inputs are independent of the memory at each step, and D is a contraction coefficient of the sensor law (`IsContraction`). D is not a "data richness", a dissipation fraction, or an ecological index unless that is separately shown. |
| ERASE-ε | A stated energy price ε for each bit counted as erased. T1 to T4 do not supply this. |

**Labels.** "now rests on T1-T4": T1 to T4 prove the result's load-bearing premise for MODEL learners, so that premise need no longer be assumed. "needs an extra premise": the Lean result is a valid implication, and the premise named is what would have to be shown to discharge its hypothesis. "needs field evidence": the missing piece is a measurement. "does not depend on it": the Lean statement is algebra about a defined quantity, or the Intelligence Bound appears only in a name or comment.

**Depth of this pass.** Rows were classified from each module's header, its named theorem signatures and the hypotheses that mention the bound. Rows marked ◦ were classified from the header and a keyword scan only and deserve a second look before anyone relies on the label.

## Counts

| Label | Rows |
|---|---|
| now rests on T1-T4 | 2 |
| needs an extra premise | 34 |
| needs field evidence | 6 |
| does not depend on it | 27 |

The main finding: almost nothing in the canon is re-based automatically. The canon mostly uses the product form `P·D/(k_B T ln 2)` with D read as data richness or a dissipation fraction. T4 supports a product form only under FRESH-D, which is a different D.

## Canon spine (`viridis-canon`, root modules)

| Result | Where | Form used | Label | Note |
|---|---|---|---|---|
| `intelligence_bound`, `thermodynamic_bound_lemma`, `learning_dissipation_link`, `data_wall` | `P0_IntelligenceBound/Current.lean`, `P0_IntelligenceBound_COMPILED.lean` | min form, energy half assumed as `SatisfiesLandauerLimit` | needs an extra premise: MODEL, with the rate redefined | P0's rate is information in the path. A one-bit toggle gives 1 bit per step of path information at zero heat, so the premise cannot be derived for that rate. It can be for `learned`. The 2025 statements stay as they are. |
| `data_bound_lemma_conditional` | same | data half, İ ≤ ρB | does not depend on it | A real theorem about its own limsup quantities. T2 is a separate data bound in a different model. |
| `bounded_memory_dissipation_floor` | `BoundedMemoryDissipation.lean` | Q ≥ ε(A − M), ε per erasure assumed | now rests on T1-T4 | `total_learned_le` gives Q ≥ k_B T ln 2 · (A − log₂|M|) for MODEL learners with A = gross learning, with no price per erasure. The module itself is unchanged and still Conditional as written. |
| `sustained_learning_bound` | `BoundedMemoryLearning.lean` | εA ≤ Pτ + εM | now rests on T1-T4 | Same: T1 is this inequality with ε = k_B T ln 2 and M = log₂|M|, derived for MODEL learners. |
| `reversible_regime_imposes_no_bound` | `BoundedMemoryLearning.lean` | ε = 0 gives no bound | needs an extra premise: none can rescue the comment | The comment that the bound vanishes under reversible erasure is too strong for MODEL learners: T1 holds with reversible steps. The Lean line itself (0 ≤ Pτ) is true. Wording fix proposed in the PR text. |
| `erasure_floor_positive`, `biosphere_erasure_floor`, `stewardship_power_floor` | `BiosphereErasureBound.lean` | ε_L per erased bit, D as biosphere order | needs field evidence | Needs ERASE-ε and a measured bit count for the biosphere. T1 to T4 say nothing about destroying order. |
| `learning_rate_time_bound` family (`hrate`) | `Book_HeatAndDisorder.lean` | pointwise dI/dt ≤ P/(k_B T ln 2) as hypothesis | needs an extra premise: MODEL, and an instantaneous form | T1 is a long-run average with a memory term. It does not give a pointwise derivative bound, and "climate order" is not `learned`. |
| `landauer_duality`, `positive_productivity_iff_landauer`, `intelligence_productivity_duality` | `Bridge_BiosphereProductivity.lean` | power tax (k_B T ln 2)·İ | needs field evidence | The tax per bit is ERASE-ε in another form, and the planet parameters are empirical. |
| `mission_feasibility` | `Bridge_MissionFeasibility.lean` | r ≤ P/(k_B T ln 2) over local definitions | needs an extra premise: MODEL | Feasibility is defined as the inequality. T1 would justify the ceiling for MODEL learners in the long run. |
| `cap` lemmas | `ConservationOperator.lean`, `Bridge_EcoChainInstrument.lean`, `P5_SLSPT/IntelligenceBound.lean` | defines cap = P·D/C | does not depend on it | Algebra of a defined function. Reading cap as a ceiling on anything needs MODEL + FRESH-D. |
| `collapse_dissipation_floor_kBT_Crel` | `DecoherentSelection.lean` | Q ≥ k_B T·C_rel as hypothesis | needs an extra premise: its own (`hQ`) | Not a learning bound. T1 to T4 do not bear on it. |
| `chooser_ib_throughput_speed_limit` | `DecoherentSelection.lean` | R_max = [P·D/(k_B T ln 2)]/I_dec | needs an extra premise: MODEL + FRESH-D ◦ | |
| `steersman_ib_floors_forcing_time` | `EffortlessEquilibrium.lean` | `hcap`: rate ≤ P·D/(k_B T ln 2) | needs an extra premise: MODEL + FRESH-D | The hypothesis is the product form. |
| `geodesic_saturation_identity` and rest | `GeodesicSaturation.lean` | identity with c = D/(k_B T ln 2) | does not depend on it | Algebraic identity. |
| `mrab_*` | `MRAB.lean` | defines mrabBound from P·D̄/κ | does not depend on it | Properties of a defined bound. That it bounds any rate needs MODEL + FRESH-D. |
| `attester_ib_throughput_speed_limit` | `MutualisticAttestation.lean` | `hbound`: throughput·κH ≤ P·D | needs an extra premise: MODEL + FRESH-D | |
| other MAT results | `MutualisticAttestation.lean` | work priced at κ per bit of posterior entropy | needs an extra premise: ERASE-ε ◦ | |
| `corrigibility_under_IB` | `P3_Impossibility.lean` | `h_landauer`: Δ·k_B T ln 2 ≤ P | needs an extra premise: MODEL | Value updates would have to be gross learning by a finite-memory reader. |
| other P3 results | `P3_Impossibility.lean` | none | does not depend on it ◦ | |
| `thermodynamic_production_bound` | `P4_ThermodynamicEconomics.lean` | dI/dt ≤ η·P·D/(k_B T ln 2) | needs an extra premise: MODEL + FRESH-D | |
| `non_substitutability_*`, `isoquant_avoids_axes`, `intelligence_ceiling_product` | `P4_ThermodynamicEconomics.lean` | algebra of F(P,D) | does not depend on it | |
| `technology_cannot_substitute_nature`, `infinite_foreclosure_cost` | `P4_ThermodynamicEconomics.lean` | product form read as a fact about nature | needs field evidence | Needs the biosphere-sets-D claim (below). |
| `info_rate_bound`, solar lemmas | `P7_PlasmaNFix/Foundations.lean` | defines P/(k_B T ln 2) | does not depend on it | |
| rate lemma with hypothesis `h` | `P7_PlasmaNFix/Integration.lean` | rate ≤ P/(k_B T ln 2) as hypothesis | needs an extra premise: MODEL | |
| all | `P9_AI_Safety.lean` | product ceiling, deception cost per bit | needs field evidence | Quarantined. Also needs the two claims below about intelligence and AI behaviour. |
| slack decomposition | `PSIT_Symplectic.lean` | bound named in the header | does not depend on it | Linear algebra. |
| `gardener_ib_floor_*` | `PerennialCorridor.lean` | defines ibFloor = I·k_B T ln 2/(P·D) | does not depend on it | That it floors a real learning time needs MODEL + FRESH-D. |
| `steward_ib_self_application` and SST | `StewardshipSetpoint.lean` | Ω = P/(k_B T ln 2) as a free coefficient | does not depend on it | CLAIMS_MATRIX already says Ω is free. |
| `joint_bound_from_partners` | `SymbioticIntelligenceBound.lean` | each partner's product-form bound, plus a subsidy, as hypotheses | needs an extra premise: MODEL + FRESH-D per partner | |
| `no_perpetual_learning` | `SymbioticIntelligenceBound.lean` | Φ_net ≤ σ_total as hypothesis | needs an extra premise: MODEL | T1 summed over a cycle (`learned ≤ heat` when the memory law returns) is the derived version for one learner. |
| `attention_shadow_price_eq_landauer_quantum` | `ThermodynamicAttention.lean` | λ = k_B T ln 2 per bit | needs an extra premise: ERASE-ε | T6 shows k_B T ln 2 per bit is the best constant in the long run, not a price on each bit. |
| `attuner_ib_throughput_throttled_by_rho` | `ThermodynamicAttention.lean` | P·D/(k_B T ln 2 (1+ρ)) | needs an extra premise: MODEL + FRESH-D ◦ | |
| `keystone_IB_ceiling` | `UniversalWaterfilling.lean` | hypothesis is the bound multiplied through | needs an extra premise: MODEL + FRESH-D | |
| other UWMT results | `UniversalWaterfilling.lean` | none | does not depend on it | |

## Canon series (`viridis-canon/series`)

| Result | Where | Form used | Label | Note |
|---|---|---|---|---|
| IB self-application (#25) | `AfforestationStewardship.lean` | `hbound`: rate·k_B T ln 2 ≤ P·D | needs an extra premise: MODEL + FRESH-D | |
| Theorem 5 | `CapacityHarmonization.lean` | same hypothesis | needs an extra premise: MODEL + FRESH-D | |
| `certification_bound`, `landauer_certification_floor` | `CertificationComplexity.lean` | ceiling P·D/ε_L, and ε_L per bit | needs an extra premise: MODEL + FRESH-D, and ERASE-ε | |
| `learning_intelligence_bound_crypticity_debit` | `DissipativeGeneralization.lean`, `S6_CognitionLearning/DissipativeGeneralization.lean` | `hIB`: dS_mem/dt ≤ P·D/(k_B T ln 2) | needs an extra premise: MODEL + FRESH-D | |
| succession time floor | `EcopoieticSuccession.lean` | `hrate`: I ≤ P·D/(k_B T ln 2)·t | needs an extra premise: MODEL + FRESH-D | |
| R7, the Mender | `FragmentationHysteresis.lean` | `hIB` product form | needs an extra premise: MODEL + FRESH-D | |
| R2 bandwidth | `GaianHarmonization.lean` | defines ω_H from P·D | does not depend on it | |
| `landauer_fidelity_ceiling_one_minus_exp` | `GaianMutualismSelection.lean` | defines I_sus with k_B T ln 2 | does not depend on it | The range of 1 − e^(−I). |
| Result 4 | `GrokkingNucleation.lean` | time floor c·I_gen, c = ε_L ln 2/(P·D) | needs an extra premise: MODEL + FRESH-D ◦ | |
| R5, the Quencher | `KibbleZurekSpeedLimit.lean` | bound cited in prose | does not depend on it ◦ | |
| cross-term and joint bound | `MELT.lean`, `S6_CognitionLearning/MELT.lean` | named in header | does not depend on it ◦ | Cauchy-Schwarz and AM-GM facts. |
| gamed-D overstatement | `ManipulationProofWeighting.lean` | ceiling P·D/(k_B T ln 2) as the truth being overstated | needs an extra premise: MODEL + FRESH-D ◦ | |
| `matchmaker_ib_floors_matching_time` | `MutualistCoestablishment.lean` | `hbudget`: P·D·t ≥ I·k_B T ln 2 | needs an extra premise: MODEL + FRESH-D | |
| `mint_mutualist_IB_ceiling` | `MutualisticInference.lean` | each member's ceiling as hypothesis | needs an extra premise: MODEL per member ◦ | |
| all | `NonSubstitutability/Non_Substitutability_Complete.lean` | algebra of F(P,D) = P·D/(k_B T ln 2) | does not depend on it | That F bounds a rate is the product-form conjecture. |
| rate model | `PCR/PaperFormalization/Model.lean`, `Targets.lean` | model premise r ≤ P·D/(k_B T ln 2) | needs field evidence | The premise is declared as a model premise, and the capacity distribution is data. |
| `SquareRootScaling`, `decoupled_AI_zero_throughput` | `S6_CognitionLearning/CognitiveThroughput.lean` | defines K_cog with k_B T ln 2 | does not depend on it ◦ | |
| `learner_intelligence_bound` | `S6_CognitionLearning/HarmonizedDescent.lean` | Landauer power budget as hypothesis | needs an extra premise: MODEL + FRESH-D, and ERASE-ε | |
| symbiotic accounting | `SAC/ViridisRun137.lean` | namespace; rates with P/ε | does not depend on it ◦ | |
| risk premium R-series | `SymbioticRiskPremium.lean` | defines ibCeiling; monotonicity | does not depend on it | |
| `sslt_weaver_Dmut`, `sslt_landauer_ceiling` | `SymbioticSpeedLimit.lean` | D_mut algebra; 1 − e^(−I) | does not depend on it | |
| transfer threshold | `TCTSI/ViridisRun157.lean` | namespace only | does not depend on it | |
| discounting R-series | `ThermodynamicDiscounting.lean` | bound cited in a comment | does not depend on it ◦ | |
| Target 6 | `UniversalNucleationMetaTheorem.lean` | `hfloor` is the conclusion | needs an extra premise: MODEL + FRESH-D | The hypothesis is the statement. |
| `mrv_floor_landauer` | `VerificationPhaseTransition.lean` | `hLandauer`: k_B T ln 2 ≤ cost per bit | needs an extra premise: ERASE-ε | |
| `intelligence_bound_crypticity_debit` | `WuWeiCrypticity.lean` | equality hypothesis with P·D/ε_L | needs an extra premise: MODEL + FRESH-D | |
| ceiling results | `WuWeiInference.lean` | defines ibCeiling; predictive rate bounded by it as hypothesis | needs an extra premise: MODEL + FRESH-D ◦ | Still et al. (2012) put the cost on non-predictive memory, which fits T1 better than a price on predictive bits. |

## Research repo (`viridis-research`) and the 2025 repo

| Result | Where | Form used | Label | Note |
|---|---|---|---|---|
| `P2.DecisionInformationCapacity` | `lean/ViridisStatements/P2/` | P0 min form, `SatisfiesLandauerLimit` as hypothesis | needs an extra premise: MODEL, with the rate redefined | Same as P0. |
| `P2.MultiRingAlignment` | same | defines mrabBound | does not depend on it | |
| `P2.SymbioticSurplus` | same | partner ceilings P·D/ε_L + Φ as inputs | needs an extra premise: MODEL + FRESH-D per partner | |
| `P5.UnrestrictedBoundFalse` | `lean/ViridisStatements/P5/` | refutes the January 2026 unrestricted axiom as written | does not depend on it | A correction to a formal text. |
| `P5.CompensationUnderCeiling` | same | algebra of cap | does not depend on it | |
| `P27.BitBudget` | `lean/ViridisStatements/P27/` | energy floor eps per bit as a model input | needs field evidence | eps for a real device is a measurement. T6 says the long-run floor cannot be below k_B T ln 2 per bit learned for MODEL learners. |
| `P27.NetRegenerative` | same | none | does not depend on it | |
| `P3.RecoveryWorkFloor` | `lean/ViridisStatements/P3/` | none (says so) | does not depend on it | |
| `P33.ToggleMemory`, `P33.LearningPowerBound` | branch `claude/p33-learner-second-law`, draft PR 55 | drafts of the toggle correction and of T1 | now proven here as T1 (not counted above) | Read only. Not changed. T1's proof follows the P33 route. Which of the two is the record of T1 is a decision for Justin. |
| `intelligence_bound`, `finite_memory_dissipation` | `intelligence-bound-lean/IntelligenceBound/Basic.lean` | 2025 originals | needs an extra premise: MODEL, with the rate redefined | Kept unchanged, as the 2025 record. |

## Where the P·D form stops (numerical, not in Lean)

T4 needs the world itself to be new at every step. An independent statement-only review built a case outside that condition: one fixed fair bit, looked at k times through a sensor that errs with probability e, with a counter memory updated by zero-heat reversible steps. At e = 0.4 and k = 50 the memory holds 0.505 nats about the bit, against a P·D allowance of 0.31 nats (D = 0.04, heat 0, memory term log|M|). At e = 0.45 and k = 200 it is 0.501 against 0.106. Pooling repeated looks at something that stays put beats the product form. T1 to T3 still hold there. So any Viridis result that reads P·D as a ceiling for learning about a persistent system, such as a forest surveyed many times, cannot lean on T4.

## What the staleness results add

`total_learned_eq_stale` and `static_world_learning_bounded` prove that sustained learning needs a world that keeps moving: for a world that never changes, total learning is capped at log |W| whatever the energy spent. `cost_of_staying_current` puts a heat price on keeping up. This is the proven part of the Gaia argument. It is neutral about what moves: a world of pure noise goes stale as fast as a living one. Whether living systems are a source of change worth tracking, with no cheap substitute, is the second claim in the table below and is still open.

## Three claims kept apart from the theorem

None of these is proven, used or implied by T1 to T6.

| Claim | Status | A measurement that could prove it wrong |
|---|---|---|
| This kind of learning is intelligence. | Conjecture (interpretive). `learned` is the rise in mutual information between a memory and its world caused by the memory's own update. Brittain, Jones and Ouldridge (2017) argue this rate measures upkeep, not the quality of what is known. | Instrument the memory of a set of learning systems on tasks with a ground-truth world variable, and track both task score and cumulative `learned` about that variable. The claim fails if score rises with `learned` flat, or `learned` rises with no gain in score, across systems. One known case already points this way: a reversible computer can compute useful answers with `learned` near zero. |
| The biosphere sets D. | Conjecture (empirical). In T4, D is a property of a sensor: the largest share of information about the world that survives the reading. Nothing in T4 ties it to biodiversity. Environmental richness enters T2 and T3 through the news term instead. | For one fixed sensor and learner (for example acoustic monitors or eDNA panels), estimate the ratio I(U;W)/I(U;Y) on matched sites along a degradation gradient. The claim fails if the estimated D does not fall as measured biodiversity falls, or if instrument noise alone explains it. Run the same design on the news term I(M';W | M), which is where T3 predicts the effect should appear. |
| An AI would therefore protect living systems. | Conjecture (behavioural and economic). It needs the two claims above, plus that living systems are a data source with no cheaper substitute, plus that the system acts on this. | (a) Measure bits learned per joule and task gain per joule for a capable model trained with and without biosphere-derived data, against synthetic or archived substitutes. The claim fails if removing live ecological data costs no measurable capability. (b) Put agents in resource-allocation trials where preserving a living data source competes with a cheaper substitute. The claim fails if capable agents reliably take the substitute. Note that the energy limit is far from binding: at 20 W and 300 K it allows about 7 × 10²¹ bits/s. |

**The physical claim itself** (LDB plus MODEL describes a real memory) is also testable and is not established by Lean. A bead in a two-well optical trap, used as a one-bit memory that tracks a randomly switching signal: sustained average heat below k_B T ln 2 (about 2.9 × 10⁻²¹ J at 300 K) per bit of `learned`, over many cycles, would refute it. Run the toggle as a control.


## Corrections after the independent statement-only review (2026-12-29)

A reviewer who saw only the statements of sections 10, 12, 13 and 14 tested 61 statements on at
least 20,000 random instances each. None was false. The review changed the wording as follows.

- Staleness is a loss only when the world moves by its own kernel. In a general run it can be
  negative; `stale_can_be_negative` proves an instance. Read the staleness bounds with that limit.
- "News" is what the update reads from the world beyond what the memory held. It can be positive
  when the world does not change, so it is not by itself "what the world newly supplies".
- "Exactly `n` bits" holds for fair independent parts; in general `n` bits is an upper limit.
- `core_statement` (first pushed as `viridis_core`) is a conjunction of elementary results. Its
  last part, and `core_conditional`, are compositions of increasing maps: they show which premises
  the core claim rests on (RICH, NOSUB, RESTORE, WANTS) and prove none of them.
