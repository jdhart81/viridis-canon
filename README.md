# Viridis Canon

**Part of [Viridis Conservation](https://viridisconservation.com).** Read the research findings at [viridisconservation.com/findings](https://viridisconservation.com/findings). Viridis's [paid services](https://viridisconservation.com/services) are separate from this open project.

**Machine-checked mathematics for ecological decisions, released in the open with the receipts.**

[![CI](https://github.com/jdhart81/viridis-canon/actions/workflows/ci.yml/badge.svg)](https://github.com/jdhart81/viridis-canon/actions/workflows/ci.yml) [![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE) [![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/jdhart81/viridis-canon/badge)](https://scorecard.dev/viewer/?uri=github.com/jdhart81/viridis-canon) [![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/jdhart81/viridis-canon)

**Working papers, not peer reviewed. No result here is field-validated.**

Viridis is an independent research program led by Justin D. Hart (Viridis North LLC).
It uses AI systems to propose and prove results about decisions in ecology and
conservation. Typical questions:

- Can this seed supply network meet planting demand, and where is the bottleneck?
- Has this monitoring signal really changed, at a controlled false-alarm rate?
- How much capacity can a precautionary rule safely claim?

Each result is released in three linked forms:

- **Lean 4 proofs**, built against a pinned Mathlib.
- **A paper**, with a Zenodo DOI.
- **A decision function** you can run.

A named human answers for every result. Nothing in this repository claims field
validation. Every function says `empirical_validation: NOT_VALIDATED` until field
evidence exists.

> **Direction.** Viridis studies intelligence and living complexity as physical
> processes: they run on energy, information and memory, and they can be lost. The
> program's working conjecture, the Intelligence Bound, says that the rate at which
> any system can learn is limited by its power and by the information its
> surroundings hold. If that is right, protecting ecological complexity protects the
> capacity to learn, for ecosystems, people and machines. This is the program's
> direction, not its evidence: each result here is released on its own proof or
> test, and a result depends on the conjecture only where its record says so.

> **Intelligence Bound status.** The Intelligence Bound, dI/dt ≤ P·D/(k_B T ln 2),
> is a **conjecture**, not a theorem. What is machine-checked is the algebra from
> named premises: given K = k_B T ln 2 > 0, **PL** (R_obs·K ≤ P) and **PD**
> (rate ≤ R_obs·D), the rate is at most P·D/K
> ([foundation release 10.5281/zenodo.23141592](https://doi.org/10.5281/zenodo.23141592)).
> In the historical P0 source the thermodynamic arm is the assumed predicate
> `SatisfiesLandauerLimit`; there `intelligence_bound` is **Conditional** and
> `thermodynamic_bound_lemma` is a **Definition-expansion**
> ([`CLAIMS_MATRIX.md`](./CLAIMS_MATRIX.md)). Neither premise is derived from
> physics. Landauer's principle prices erasing a bit, not acquiring one, so PL is an
> open physical question. Any record here described as an Intelligence Bound
> "application", "ceiling", "floor" or "self-application" is conditional on the same
> premises.

> **What is now proven, and what is not (2026-12-28).** A narrower statement is a
> machine-checked theorem: the **Finite-Memory Intelligence Bound**
> ([`FiniteMemoryIntelligenceBound.lean`](./FiniteMemoryIntelligenceBound.lean)). A
> learner with a finite memory, at one temperature, that reads its world without
> altering it, cannot on average add to what its memory holds faster than
> P/(k_B T ln 2) bits per second, where P is the heat it gives off, and never
> faster than the news it takes in. No energy price per bit is assumed. The product
> form with D holds when every input is new and D is the share of information the
> sensor passes on; it is false for a world that stays put. The physics was published
> in 2014; the finite-memory statement and its Lean proof are what is added. It does
> not show that this kind of learning is intelligence, that the biosphere sets D, or
> that an AI would protect living systems. Those remain conjectures, each with a
> stated test in
> [`FiniteMemoryIntelligenceBound_FOUNDATION_MAP.md`](./FiniteMemoryIntelligenceBound_FOUNDATION_MAP.md).
> The 2025 Intelligence Bound above keeps its conjecture status.

## What is machine-checked today

| Evidence | Count | What it means |
|---|---|---|
| Published comparator certificates | **31 runs, 217 theorems** | Each certificate records that the theorems are proved with zero `sorry`. It also records that they use only `propext`, `Quot.sound` and `Classical.choice`, that their statements match a challenge file, and that both the Lean kernel and the independent nanoda kernel accept them. The files and hashes are in [`certificates/`](./certificates/). |
| … labelled *substantial* | **11 runs** | Formalizations of at least 200 lines with multi-step proofs. The other 20 are labelled *elementary* and are not oversold. See the [depth rule](./certificates/README.md). |
| Decision functions tied to Lean theorems | **62** | Each [manifest](./os/) names its Lean module, theorems, DOI and verifier. They are listed in [`formalization.yaml`](./formalization.yaml). |
| Rebuilt on every push | CI | `lake build` with an axiom audit (see [`REPRODUCE.md`](./REPRODUCE.md)). |
| Legacy catalog records | 215 | Labelled UNCERTIFIED until re-certified (see [below](#legacy-catalog-status)). |

How we release AI-assisted results, measured against the mathematics community's
recommendations and including our known gaps, is set out in
[**`RESPONSIBLE_RELEASE.md`**](./RESPONSIBLE_RELEASE.md).

## Three results worth your time

**1. Anytime-valid change detection for ecological monitoring.**
[`series/ACC`](./series/ACC/) · [certificate](./certificates/Run-129/) · [paper](https://doi.org/10.5281/zenodo.21971041) · function `anytime-change` · [plain-language page](https://jdhart81.github.io/viridis-canon/results/anytime-change/)

- Ville's inequality for non-negative martingales: P(∃n, c ≤ Mₙ) ≤ E[M₀]/c.
- A mixture likelihood-ratio martingale.
- The resulting false-alarm guarantee, P(∃n, Mₙ ≥ 1/α) ≤ α, valid at every sample size.
- A Wald-type bound on expected detection delay, certified for uniformly bounded increments ([corrected 2026-11-13](https://jdhart81.github.io/viridis-canon/results/anytime-change/)).

As of 2026-10-17 we could not find Ville's inequality in Mathlib, which has
Doob's finite-horizon `maximal_ineq`. If it would be welcome there, we would like
to contribute it upstream.

**2. When a seed supply network can meet restoration demand.**
[`series/SSBC`](./series/SSBC/) · [certificate](./certificates/Run-130/) · [paper](https://doi.org/10.5281/zenodo.21971057) · function `seed-source-bottleneck` · [plain-language page](https://jdhart81.github.io/viridis-canon/results/seed-supply-bottleneck/)

- The largest fraction of every site's demand that can be met equals min{1, min over site sets U of S(N(U))/D(U)}.
- Full demand is feasible exactly when every site set passes a capacitated Hall condition.
- Adding capacity outside the bottleneck cannot help.

**3. A precautionary capacity rule that is provably safe and provably tight.**
[`series/PCR`](./series/PCR/) · [certificate](./certificates/Run-127/) · [paper](https://doi.org/10.5281/zenodo.21971046) · function `precautionary-capacity` · [plain-language page](https://jdhart81.github.io/viridis-canon/results/precautionary-capacity/)

- From the mean and variance alone, a Cantelli-based ceiling keeps the violation probability at or below α.
- A two-point distribution shows that no mean-and-variance rule can do better.
- A rule that uses only the mean can be violated with probability above 0.999.

On 2026-10-17 we re-elaborated all three certified solutions on a fresh machine
against the pinned toolchain and Mathlib, without the Viridis pipeline. All 98
listed theorems depend only on the three standard axioms.

**Theorem bounty.** Found a vacuous, trivial or misstated theorem among the certified
runs? Confirmed findings are credited in the ledger and acknowledged in the papers. The
cash bounty is closed to new reports. See [`BOUNTY.md`](./BOUNTY.md).

## Check it yourself

| Time | What you check | Command |
|---|---|---|
| 1 second | Every certificate still binds its files | `python3 certificates/verify_bundle.py` |
| Minutes | Elaborate a certified proof on your machine and audit its axioms | `certificates/rerun.sh Run-129 --axioms-only` |
| Full | The same check our service ran, with [comparator](https://github.com/leanprover/comparator) | `COMPARATOR=/path/to/comparator certificates/rerun.sh Run-129` |
| Whole repo | Every module in this repository | `lake exe cache get && lake build` ([`REPRODUCE.md`](./REPRODUCE.md)), or open it in Codespaces |

A failed or inconclusive reproduction is as useful to us as a clean one.
Please file it as an
[external-validation report](https://github.com/jdhart81/viridis-canon/issues/new?template=external-validation.yml).

## Use it

- **Run a decision function locally,** with the Python standard library only:

  ```bash
  python3 -m canon_core build-os --out os-bundle
  echo '{"id":"seed-source-bottleneck","inputs":{"demands":[4,4],"edges":[[0,0],[1,1]],"supplies":[3,10]}}' | python3 os-bundle/run.py
  # {"ok": true, "output": {"common_fulfillment_fraction": 0.75, "bottleneck_site_indices": [0], ...}}
  ```

- **Agents** can list and run the same functions over MCP at
  `https://viridisconservation.com/api/viridisos/mcp`, using the
  `viridis_list_functions` and `viridis_run_unsigned_preview` tools. See
  [`llms.txt`](./llms.txt).
- **People** can use them through the [Viridis Ecological OS](https://viridisconservation.com/research).

## Cite, question, contribute

- **Cite** a specific result by the DOI in [`formalization.yaml`](./formalization.yaml), or the whole collection by [`CITATION.cff`](./CITATION.cff).
- **Ask** in [Discussions](https://github.com/jdhart81/viridis-canon/discussions).
- **Challenge** a statement, assumption or proof through an [external-validation report](https://github.com/jdhart81/viridis-canon/issues/new?template=external-validation.yml).
- **Contribute**: see [`CONTRIBUTING.md`](./CONTRIBUTING.md).
- **Agents**: start with [`llms.txt`](./llms.txt) and [`AGENTS.md`](./AGENTS.md), which also says how to file a report a maintainer can check quickly.

## Part of the Viridis open-source commons

Want to run a result instead of reading it? [ViridisOS](https://github.com/jdhart81/viridisos) is the open runtime for DOI-backed decision modules, and [ProofLens](https://github.com/jdhart81/prooflens) shows what a Lean statement says in plain terms.

This project is one of a connected set of open tools from Viridis. Each stands on its own; together they run from field evidence to checked decisions.

**Conservation commons**

- [VergeCommon](https://github.com/jdhart81/verge-common): community conservation co-ops with consent-based land mapping, field evidence and group decisions
- [Dendritic Forest Management (DFM)](https://github.com/jdhart81/hdfm-framework): compare forest-retention options around roads and waterways, with traceable inputs and portable reports
- [Global Soil Intelligence Project (GSIP)](https://github.com/global-soil-intelligence/gsip): contribute soil observations and explore open soil maps with explicit uncertainty

**Verifiable science**

- **Viridis Canon** (this repository): machine-checked Lean 4 mathematics for ecological decisions, with a DOI for every result
- [ViridisOS](https://github.com/jdhart81/viridisos): open reference runtime for DOI-backed decision modules and recomputable results
- [Viridis Research](https://github.com/jdhart81/viridis-research): the nightly public research record, each claim labeled by what a verifier actually checked
- [ProofLens](https://github.com/jdhart81/prooflens): see what a Lean statement means before reading the proof

**Agent tools**

- [Viridis Agent Fleet](https://github.com/jdhart81/viridis-agent-fleet): open-source MCP agents with deterministic, auditable cores
- [EnergyAI MCP](https://github.com/jdhart81/energyai-mcp): energy-planning estimates and incentive sources for AI agents

Browse every project on the [Viridis profile](https://github.com/jdhart81). If this one is useful to you, a star helps other people find it.

---

<a id="legacy-catalog-status"></a>
## Legacy catalog status and history

**UNCERTIFIED — the 215 legacy source records in the public catalog
are not admitted as Comparator-certified claims.** Historical compilation, an Aristotle
identifier, a zero-sorry count, and membership in `SPINE_MANIFEST.txt` do not
establish current certification. The Viridis Comparator remains the sole
verifier of record. A certified public scope requires its exact candidate,
statement, certificate, reviewed claim map, and manuscript publication binding.

Certification means **logical validity given the model, not empirical validation of its assumptions**.
Physical premises and empirical identifications remain explicit assumptions.
Read [`CLAIMS_MATRIX.md`](./CLAIMS_MATRIX.md) and
[`THEOREM_STATUS_TAXONOMY.md`](./THEOREM_STATUS_TAXONOMY.md) for historical claim
classifications. Integrity Release **v9.1.0** (2026-06-21) quarantined P9 and
de-escalated several overstated claims; see
[`CHANGELOG_v9.1.0.md`](./CHANGELOG_v9.1.0.md).

## Current coverage and scoped publications

The [public catalog](https://jdhart81.github.io/viridis-canon/data/catalog.json)
lists, in this 2026-10-05 labeling review, **215 legacy source records, 0
verified source records, and 0 admitted spine records**. These source counts are separate from published
release pointers and the nightly paper-run denominator. Current status comes
from `corpus_ledger.json` and the existing certificate, claim, and publication
binding consumers. A copied status or successful CI build cannot clear a HOLD.

Two publications have completed their own strict public readbacks:

- [Foundation scoped release — 10.5281/zenodo.23141592](https://doi.org/10.5281/zenodo.23141592).
- [BCAN corrected scalar scope — 10.5281/zenodo.23141980](https://doi.org/10.5281/zenodo.23141980).

These links identify the exact published releases. Their certification applies
only to their reviewed bound claims and named premises. It does not promote the
older P0, BCAN, or other repository sources, establish a broader matrix claim,
or certify the whole historical Canon collection. The
[scoped-publications section](https://jdhart81.github.io/viridis-canon/#scoped-publications)
shows these two receipt-bound claim scopes separately from the 215 legacy source
records. The catalog pins each publication's public readback, certificate, and
manuscript binding by SHA-256. The 25 other registered publications remain
`HOLD_NO_CLAIM_MAP` with an explicit public UNCERTIFIED banner; their certificates
do not certify their deposited claims. See the
[coverage-gate documentation](./00_lab_infrastructure/gates/README.md) for the
evidence and admission requirements.

## Start here

Viridis is an independent research program studying conditional mathematical
connections among information, thermodynamics, learning, and living systems.
The repository is the reproducible source, not a claim that every model
assumption has been established in nature.

- **Read the overview:** [the current release on one page](https://jdhart81.github.io/viridis-canon/overview/), built by [`tools/build_overview.py`](./tools/build_overview.py) from the certificate index, `formalization.yaml` and the bounty ledger
- **Inspect the exact claims:** [`CLAIMS_MATRIX.md`](./CLAIMS_MATRIX.md)
- **Reproduce current and historical builds:** [`REPRODUCE.md`](./REPRODUCE.md)
- **Cite the collection:** concept DOI [10.5281/zenodo.19317982](https://doi.org/10.5281/zenodo.19317982), which always resolves to the latest hub release (currently v2026.11.14, git tag `canon-v2026.11.14`)
- **Licenses:** Lean sources and code are Apache-2.0 ([`LICENSE`](./LICENSE)); papers and documentation in the Zenodo records are CC BY 4.0 ([`NOTICE`](./NOTICE))
- **Report a reproduction, critique, citation, or field test:** [external-validation issue](https://github.com/jdhart81/viridis-canon/issues/new?template=external-validation.yml)
- **Understand AI use and human responsibility:** [`AI_USE_AND_AUTHORSHIP.md`](./AI_USE_AND_AUTHORSHIP.md)
- **See the current validation boundary:** [`EXTERNAL_VALIDATION.md`](./EXTERNAL_VALIDATION.md)

## Weekly research release — 2026-08-08

The historical 2026-08-08 release added five research packages to the existing
module layout. Its compilation and review records are retained as provenance;
they do not supply current hash-bound certification for the deposited claims:

- **[Carbon Continuity After Wildfire](https://doi.org/10.5281/zenodo.21855690)** — weekly public feature and Natural Carbon research-pillar release.
- **[Robustness Before Performance v1](https://doi.org/10.5281/zenodo.21855705)** — Viridis Security Core Research Flagship v1.
- **[The Ecopoietic Hedge](https://doi.org/10.5281/zenodo.21855726)** — Restoration Reliability and Symbiosis working corpus.
- **[The D-Score Snapshot Alignment Theorem](https://doi.org/10.5281/zenodo.21855724)** — Biodiversity Measurement Assurance working corpus.
- **[The Scheduler Free-Energy Certificate](https://doi.org/10.5281/zenodo.21855731)** — Research Operations method; its policy proposal remains explicitly unadopted.

The archived package inventory, including papers, Lean sources, environment
pins, numerical checks, review records, provenance, licensing, and checksums, is
under [`releases/2026-08-08/`](./releases/2026-08-08/). The historical collection
version is v10.2.0; a version number does not establish certification.

## Viridis research portal

This repository now includes **Viridis Canon Core**, a standard-library Python
package that converts the checked-in research artifacts into a deterministic,
machine-readable catalog. The GitHub Pages explorer exposes the
historical module layout, selected flagships, working corpus, quarantine state, caveats,
source hashes, and record hashes inspectable without reading the repository
tree by hand. Every public record includes a readable abstract and a full-paper
or full-source action, and the research map exposes tier, import, and topic
relationships as an interactive graph. Scoped publication pointers do not
change the certification status or canon eligibility of the legacy sources.

- Public explorer: `https://jdhart81.github.io/viridis-canon/`
- Machine interface: `https://jdhart81.github.io/viridis-canon/data/catalog.json`
- Build and architecture: [`RESEARCH_PORTAL.md`](./RESEARCH_PORTAL.md)
- Public/private product boundary: [`OPEN_SOURCE_BOUNDARY.md`](./OPEN_SOURCE_BOUNDARY.md)

The portal never publishes a result automatically. GitHub submission and pull
request templates collect the evidence; canon admission and Zenodo publication
remain explicit human decisions.

After a successful catalog build on `main`, the `sync-canon-cloud` workflow can
also update a private Canon Cloud reader. It is dormant unless
`CANON_CLOUD_URL` and the `CANON_CLOUD_SYNC_SECRET` Actions secret are
configured. Synchronization only imports the deterministic catalog; it does not
approve records or publish research.

Coverage labeling updated: 2026-10-05. The historical 2026-08-08 release and
v10.2.0 module layout are retained below for navigation.
Lean toolchain: leanprover/lean4:v4.28.0
API: https://aristotle.harmonic.fun

---

## Historical module inventory

The table preserves earlier reported compilation and sorry counts as archive
metadata. Every legacy source below remains UNCERTIFIED for public claims; P9
is additionally quarantined. Manuscript names and mathematical declaration
counts are navigation, not a certificate or proof of physical assumptions.

| Module | File | Historical sorry count | Historical build record | Current claim status | Research topic / historical target |
|--------|------|------------------------|-------------------------|----------------------|------------------------------------|
| **P0** | `P0_IntelligenceBound_COMPILED.lean` | **0** | COMPILED under its pinned Lean 4.24 / Mathlib environment and checked by required CI | UNCERTIFIED | Intelligence Bound flagship: Conditional on the assumed `SatisfiesLandauerLimit` premise; the physical bound is a conjecture |
| **P0 (4.28 port)** | `P0_IntelligenceBound/Current.lean` | **0** | COMPILED under the current Lean 4.28 / Mathlib `8f9d9cf` spine build and audited by `AxiomAudit` | UNCERTIFIED | Same statements as P0; one proof repaired for the newer Mathlib. Same status: conditional on `SatisfiesLandauerLimit`; the physical bound is a conjecture |
| **P1** | `P1_DScore.lean` | **0** | COMPILED | UNCERTIFIED | Physical Review E (draft) |
| **TCC L2** | `TreesCannotCut/Insertion.lean` (statement `ViridisStatements/P1/Insertion.lean`) | **0** | COMPILED under the current Lean 4.28 / Mathlib `8f9d9cf` spine build and audited by `AxiomAudit`; both files byte-identical to engine run `2026-11-09_P1` | UNCERTIFIED | Trees Cannot Cut, rung L2: adding one barrier pixel to any finite raster leaves `enclosed − C8 + χ` unchanged under (8,4) connectivity. Pure raster topology; no ecological or fire claim |
| **P2** | `P2_HDFM_POC.lean` | **0** | COMPILED | UNCERTIFIED | HDFM resubmission |
| **P3** | `P3_Impossibility.lean` | **0** | COMPILED | UNCERTIFIED | 2nd canon paper (Goodhart impossibility / alignment-as-feasibility) |
| **P4** | `P4_ThermodynamicEconomics.lean` | **0** | COMPILED | UNCERTIFIED | Nature Sustainability |
| **P5** | `P5_SLSPT/` (5 files: IntelligenceBound, InverseSquare, ShadowPrice, ShadowPriceLevelCurves, SLSPTTowerOrdering) | **0** | COMPILED | UNCERTIFIED | Speed Limit Shadow Price Tower (24 thms; promoted from Zenodo v3 deposit 10.5281/zenodo.20006414) |
| **P7** | `P7_PlasmaNFix/` (3 files: Foundations, Energy, Integration) | **0** | COMPILED | UNCERTIFIED | Plasma-mediated N₂ fixation for forest C-sequestration (16 thms — Hart 2026; Nature Energy track) |
| ~~P9~~ | `P9_AI_Safety.lean` | 0 | ⚠ **EXPLORATORY — QUARANTINED v9.1.0** — vacuous `ai_conservation_alignment` (T₀=⊤); excluded from `defaultTargets` and public admission (see CLAIMS_MATRIX.md) | QUARANTINED | AI Safety (non-vacuous reconstruction queued) |
| **PSIT** | `PSIT_Symplectic.lean` | **0** | COMPILED | UNCERTIFIED | Symplectic-conjugation theorem — Nature Physics (Hart 2026, Run-035; 8 thms) |
| **BMD** | `BoundedMemoryDissipation.lean` | **0** | COMPILED (Aristotle `6483ae65`, 2026-06-21) | UNCERTIFIED | **v9.1.0 INV-4 fix** — honest bounded-memory dissipation floor (`hmem` load-bearing); replaces P0's dead-`h_mem` `finite_memory_dissipation` (→ `landauer_dissipation_bound`) |
| **EcoChain** | `EcoChain_DendriticCorridor.lean` | **0** | COMPILED | UNCERTIFIED | Dendritic corridor formation — *Methods in Ecology & Evolution* (4 thms + 3 lemmas; Aristotle c23eab22, 2026-05-30) |
| **Book** | `Book_HeatAndDisorder.lean` | **0** | COMPILED | UNCERTIFIED | Model collection for *Heat and Disorder* book — 12 thms. Foundation (7): entropy monotonicity, feedback dichotomy, saddle-node tipping threshold, energy-balance uniqueness. Conditional model layer (5): strict Clausius production + gap-monotonicity, Planck climate sensitivity (Stefan–Boltzmann), **Intelligence-Bound restoration speed limit** (dI/dt ≤ P/(k_B T ln2), conditional on the Landauer premise) + time lower bound. Aristotle a9312b60, 2026-05-31 |
| **MRAB** | `MRAB.lean` | **0** | COMPILED — **IB core-extension, included in the historical v10 layout** | UNCERTIFIED | Multi-Ring Alignment Bound (Thm 1; the Polymath Paradox + wu-wei saturation + UAIB reduction). 10 thms; Aristotle `65347d17`, 2026-06-21. Published standalone on Zenodo 2026-06-22; queued for a future curated v10 release (historical layout frozen at v9). |
| **SIB** | `SymbioticIntelligenceBound.lean` | **0** | COMPILED — **IB core-extension, included in the historical v10 layout** | UNCERTIFIED | Symbiotic Intelligence Bound (two-body generalization of the IB, taking each partner's IB as a premise; Good-Regulator rate law). 5 thms; Aristotle `a0660ac8`. Standalone DOI 10.5281/zenodo.20764638; included in the historical v10 layout. |
| **UWMT** | `UniversalWaterfilling.lean` | **0** | COMPILED — **historical layout v10.1.0 ("the Keystone")** | UNCERTIFIED | Universal Water-Filling Meta-Theorem — unifies the 9-member shadow-price/water-filling family into one variational object (curvature + temperature control knobs; lambda = water level = shadow price = free energy). 8 thms; Aristotle `da92404c`, Run-084. |
| **GST** | `GeodesicSaturation.lean` | **0** | COMPILED — **historical layout v10.1.0 ("the Sage")** | UNCERTIFIED | Geodesic Saturation Theorem — the equality/saturation condition of the IB's formula, given its premises: dI/dt=(P-F)c, saturates iff F=0 (constant-speed Fisher-Rao geodesic). 6 thms; Aristotle `f864600a`, Run-086. |
| **EET** | `EffortlessEquilibrium.lean` | **0** | COMPILED — **historical layout v10.2.0 ("the Steersman")** | UNCERTIFIED | Effortless Equilibrium Theorem — wu-wei rest states exist, rest iff grad(Phi)=0, and holding power P_hold=gamma^-1\|\|grad(Phi)\|\|^2 is minimized (zero) exactly at rest; harmonization is strictly cheaper than forcing. 11 thms; Aristotle `65ae007a`, Run-097. |
| **PCT** | `PerennialCorridor.lean` | **0** | COMPILED — **historical layout v10.2.0 ("the Gardener")** | UNCERTIFIED | Perennial Corridor Theorem — Whittle-index corridor urgency ranking, band-convexity of the unimodal superlevel set, stewardship-dividend nonnegativity, and a conditional IB floor on maintenance holding power. 15 thms; Run-098. |
| **DST** | `DecoherentSelection.lean` | **0** | COMPILED — **historical layout v10.2.0 ("the Chooser")** | UNCERTIFIED | Decoherent Selection Theorem — decision cost vanishes iff the pointer-basis eigenstate is selected, is bounded by ln N, and the einselected basis is the unique zero-waste choice; conditional IB throughput speed limit on collapse. 12 thms; Run-099. |
| **MAT** | `MutualisticAttestation.lean` | **0** | COMPILED — **historical layout v10.2.0 ("the Attester")** | UNCERTIFIED | Mutualistic Attestation Theorem — attestation cost = kBT·ln2·(residual entropy); certification feedback has fold bistability (trap/mutualism stable states); optimal confidence is interior. 19 thms; Run-100 (100th nightly-run milestone). |
| **TAT** | `ThermodynamicAttention.lean` | **0** | COMPILED — **historical layout v10.2.0 ("the Attuner")** | UNCERTIFIED | Thermodynamic Attention Theorem — the rational-inattention shadow price equals the Landauer quantum kBT; attention water-fills the einselected slow basis per KKT; Inattention Trap below a resolvability threshold C_crit. 12 thms; Run-101. |
| **SST** | `StewardshipSetpoint.lean` | **0** | COMPILED — **historical layout v10.2.0 ("the Steward")** | UNCERTIFIED | Stewardship Setpoint Theorem — golden-rule sustainable ceiling for a living renewable stock (dD/dt=g(D)-phi*H); Tragedy collapse for phi*Omega>rho; act-budget twin of TAT. 13 thms; Run-102. |

The protected `main` branch requires the repository hygiene check, the current
Lean build and axiom audit, the pinned historical P0 build and audit, and the
deterministic catalog check. P9 remains **EXPLORATORY — quarantined** and is not
included in the current default compilation targets or admitted as a certified source.

### Historical bridge modules

| Module | File | Historical sorry count | Historical build record | Current claim status | Historical headline |
|--------|------|------------------------|-------------------------|----------------------|------------------------------------|
| **B1** | `Bridge_MissionFeasibility.lean` | **0** | COMPILED | UNCERTIFIED | `Feasible e m ↔ target_rate ≤ P_max / (k_B T ln 2)` — a **self-contained mission-feasibility analogue** motivated by P0/P1/P3/P4 (imports only Mathlib; the rate ceiling and D-range are built into its local predicates — see CLAIMS_MATRIX.md). Aristotle 054d616c. |

---

## Directory Structure

```
Aristotle-Pipeline/
├── P0_IntelligenceBound_COMPILED.lean   # Historical P0 model source
├── P0_IntelligenceBound/Current.lean     # P0 ported to the current toolchain
├── P1_DScore.lean                        # D-Score biodiversity metric
├── ViridisStatements/P1/Insertion.lean  # Frozen TCC L2 statement (engine seal)
├── TreesCannotCut/Insertion.lean        # TCC L2 proof: single-pixel insertion
├── P2_HDFM_POC.lean                      # HDFM graph models
├── P3_Impossibility.lean                 # Conditional feasibility model
├── P4_ThermodynamicEconomics.lean        # Thermodynamic economics models
├── P7_PlasmaNFix/                        # Plasma N₂ fixation models
├── P9_AI_Safety.lean                     # Quarantined; excluded from defaultTargets
├── lakefile.toml                         # Current compilation targets
├── lean-toolchain                        # v4.28.0
├── lake-manifest.json                    # Mathlib dependency lock
├── README.md                             # This file
└── _pre-aristotle-drafts/                # Archive of sorry versions + Aristotle summaries
    ├── P2_HDFM_POC_sorry.lean
    ├── P4_ThermodynamicEconomics_sorry.lean
    ├── ARISTOTLE_SUMMARY_P2.md
    └── ARISTOTLE_SUMMARY_P4.md
```

---

## Historical dependency sketch

```
P0 (Intelligence Bound) ──┬──> P2 (HDFM)
                           ├──> P4 (Thermodynamic Economics)
                           ├──> P1 (D-Score)
                           ├──> P5 (SLSPT — shadow-price tower)
                           └──> P9 (AI Safety) [EXPLORATORY — quarantined v9.1.0, not built]
```

This is a historical conceptual sketch. Consult each file's imports for actual
Lean dependencies. Shared definitions, matching names, and this diagram do not
establish physical premises or bind a published claim to a certified statement.

---

## Build audits and Comparator certification

The permitted certificate axiom set is exactly:

- `propext` — propositional extensionality
- `Classical.choice` — axiom of choice
- `Quot.sound` — quotient soundness

`AxiomAudit.lean` and `P0AxiomAudit.lean` inspect their declared build
environments and fail on an axiom outside this set or on `sorryAx`. GitHub
Actions runs `verify`, `lean-build-current`, `lean-build-p0`, `deposit-verify`,
and `verify-catalog`, as defined in [the build workflow](./.github/workflows/ci.yml)
and [the catalog workflow](./.github/workflows/research-portal.yml). Required
checks must pass before merge. Their compilation, hygiene, and catalog results
are build evidence; they neither issue Comparator certificates nor establish
that every repository claim has a non-vacuity witness.

Comparator certification uses the pinned Lean 4.28.0 / Mathlib
`8f9d9cff6bd728b17a24e163c9402775d9e6a365` environment. Historical P0
reproduction keeps its separately declared Lean 4.24 environment. Reproduction
instructions remain in [`REPRODUCE.md`](./REPRODUCE.md). A missing or invalid
certificate, unsupported axiom, trivial bound claim, failed witness, drift, or
missing manuscript binding leaves the public claim UNCERTIFIED or HOLD.

---

## Workflow: Adding New Aristotle Outputs

1. Preserve the exact Aristotle output and project identifier.
2. Reconcile the paper to the final proof and separate formal, numeric, assumed,
   and empirical claims.
3. Preserve the historical admission review, and apply the current static,
   trivial-theorem, premise, witness, and claim-binding gates. Obtain an exact
   hash-bound certificate through the approved Comparator pipeline; a build or
   Aristotle response cannot substitute for it. Complete the reviewed
   `PUBLICATION_BINDING` before publication.
4. Open a pull request containing the Lean source, Aristotle summary, DOI map,
   series index, and regenerated catalog.
5. Merge only after the protected checks pass. Zenodo publication remains a
   separate explicit human decision and must close in the same release receipt.

---

## Historical research scope and quarantine

The historical research program connects these model families:

**Landauer premises → information-theoretic models → Intelligence Bound models
(P0) → D-Score models (P1) → HDFM graph models (P2) → thermodynamic economics
models (P4).**

This is a research outline, not a certificate for the chain or a derivation of
physical assumptions. P9 remains EXPLORATORY and quarantined.

P9 note (corrected v9.1.0): `ai_conservation_alignment` is **vacuous** — it is proved with the existential witness T₀ = ⊤, so the hypothesis `T > T₀` can never hold and the ∀ is empty. This is not an "edge case"; the theorem establishes nothing. Two further P9 results are also weaker than their names: `deception_power_cost` proves only `0 < ΔI·kBT_ln2` (no deceptive-power term), and `complete_alignment_framework` proves only `a ≤ b`. P9 is therefore **quarantined as EXPLORATORY** pending a non-vacuous reconstruction. The historical discussion points to P0 `conditional_conservation` (NNReal). That reference does not certify its public conservation claims; current certificate, premise, witness, and claim-binding evidence is still required. See CLAIMS_MATRIX.md → P9.

---

## Cross-References

- **Formal Invariant Structure:** `Viridis_Formal_Invariant_Structure_v1.0.docx` (workspace root)
- **Zenodo DOI:** 10.5281/zenodo.19317983 (P0 formalization)
- **Historical submission record:** NJP-119954 (current venue status is not inferred here)
- **Obsidian Log:** Inbox/Intelligence Bound/2026-04-05_Viridis-Formal-Invariant-Structure-v10-Day-One.md
