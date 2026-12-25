# Repairs for outside reports

Outside readers told us that several certified theorems said less than the papers
they were attached to. In most cases they were right. This folder holds the missing
theorems and records every report, with credit to the person who filed it.

**What was wrong.** The certified Lean theorems are correct as stated. The gap was
between those statements and the papers: a step the paper derives was assumed, a
clause was left out, or a witness did not use the definitions it was meant to test.
Proof checkers do not catch that. These readers did.

**What this folder is.** Each file imports the exact certified source, unchanged, and
proves the missing statement on the same definitions. The files compile on the pinned
toolchain with no `sorry` and only the three standard axioms. Every theorem has also been
through [comparator](https://github.com/leanprover/comparator), which confirmed its statement
and replayed its proof in both the Lean and nanoda kernels. That check runs in public:
[`two_kernel_check.py`](./two_kernel_check.py), [workflow](../.github/workflows/repairs-two-kernel.yml),
[recorded result](./two_kernel_results.json).

**What that does not show.** No one outside the project has reviewed whether these statements
say what the papers say. The existing certificates are not altered, and these are not new
versions of them. Those are in [`certificates/v2/`](../certificates/v2/README.md), dated 2026-12-25.

```
lake exe cache get
python3 repairs/check.py
```

## Every report

Everyone listed here is credited by name. "Confirmed" reports are also in the
[bounty ledger](../BOUNTY.md#ledger). "Repaired" means the missing theorem is now
here. What is left is tracked in
[#270](https://github.com/jdhart81/viridis-canon/issues/270).

| Report | Reporter | Run | What the report found | Repair | Status |
|---|---|---|---|---|---|
| [#121](https://github.com/jdhart81/viridis-canon/issues/121) | @mak777uh | Run-129 | C4 assumes a two-sided bound on the increments; the paper stated only an upper bound. | Paper v0.2.2 states the two-sided bound; result page corrected. | Confirmed, corrected |
| [#145](https://github.com/jdhart81/viridis-canon/issues/145) | @ub3dqy | [Run-122](./Run122.lean) | Proposition 3 omits Θ > 0. | `not_strictConcave_at_zero`; paper corrected in [version 0.1.1](https://doi.org/10.5281/zenodo.25629634). | Confirmed, corrected |
| [#146](https://github.com/jdhart81/viridis-canon/issues/146) | @ub3dqy | Run-127 | The abstract reverses the event. | No Lean change needed; abstract corrected in [version 0.2.2](https://doi.org/10.5281/zenodo.25629569). | Confirmed, corrected |
| [#147](https://github.com/jdhart81/viridis-canon/issues/147) | @2022117144 | [Run-139](./Run139.lean) | Budget predicate not explicit. | Covered by the #155 repair. | Withdrawn by reporter |
| [#148](https://github.com/jdhart81/viridis-canon/issues/148) | @garethlin188 |  | A question about terms. |  | Answered |
| [#149](https://github.com/jdhart81/viridis-canon/issues/149) | @linkinsider-work | [Run-123](./Run123.lean) | The KL split was a definition over four real numbers, not a statement about laws. | `kl_chain_rule` | Repaired |
| [#150](https://github.com/jdhart81/viridis-canon/issues/150) | @radov23-source | [Run-131](./Run131.lean) | Thresholds were definitions, not derived from the objective. | `thresholds_from_objective` | Repaired |
| [#151](https://github.com/jdhart81/viridis-canon/issues/151) | @radov23-source | [Run-138](./Run138.lean) | No theorem showed that the residual bound is attained. | `residual_budget_sharp` | Repaired |
| [#152](https://github.com/jdhart81/viridis-canon/issues/152) | @BeakDo | [Run-133](./Run133.lean) | C1 assumed the finite-path factorization. | `finite_path_factorization` (supplied by the reporter) | Confirmed, repaired |
| [#153](https://github.com/jdhart81/viridis-canon/issues/153) | @ashariftikhar | Run-130 | The mapped target covers the intersection clause only. | The union clause is certified separately, as `Witnesses.C4_witness`; [corrected map](./CLAIM_MAPS.md). | Map corrected |
| [#154](https://github.com/jdhart81/viridis-canon/issues/154) | @radov23-source | [Run-135](./Run135.lean) | The fair-bit witness supplied entropy values instead of a law. | `fair_bit_witness` | Repaired |
| [#155](https://github.com/jdhart81/viridis-canon/issues/155) | @radov23-source | [Run-139](./Run139.lean) | No theorem stated the box-and-budget optimum. | `clipped_is_global_max`, `box_budget_solution_exists` | Repaired |
| [#157](https://github.com/jdhart81/viridis-canon/issues/157) | @whhhh1500 | [Run-137](./Run137.lean) | Attainment did not show that the allocation is feasible or supports the rate. | `allocation_feasible_and_optimal` | Repaired |
| [#158](https://github.com/jdhart81/viridis-canon/issues/158) | @whhhh1500 | [Run-133](./Run133.lean) | C5 assumed its own conclusion, rearranged. | `finite_edge_cost_saving` | Confirmed, repaired |
| [#159](https://github.com/jdhart81/viridis-canon/issues/159) | @Agwstin | [Run-132](./Run132.lean) | The witness applied none of the three theorems. | `charter_witness` | Repaired |
| [#160](https://github.com/jdhart81/viridis-canon/issues/160) | @Agwstin | [Run-125](./Run125.lean) | Two witnesses dropped a conclusion. | `mean_cost_witness`, `deadline_witness` | Repaired |
| [#161](https://github.com/jdhart81/viridis-canon/issues/161) | @Agwstin | Run-129 | The C3 target omits the crossing equivalence and the asymptotic penalty; the C4 bound is two-sided. | The omitted C3 parts are proved in the same file (`component_crossing_iff_evidence`, `late_change_penalty_sub_tendsto_zero`); [corrected map](./CLAIM_MAPS.md). C4 is #121. | Map corrected; other points under review |
| [#162](https://github.com/jdhart81/viridis-canon/issues/162) | @Agwstin | [Run-124](./Run124.lean) | The two-terminal section named in the comments was missing; one witness left [0, 1]; another used a constant residual. | `connected_monotone`, `two_terminal_derivative`, `budget_witness`, `residual_edge_witness` | Repaired |
| [#163](https://github.com/jdhart81/viridis-canon/issues/163) | @Agwstin | [Run-120](./Run120.lean) | The lattice form named in a docstring was not proved. | `portfolio_lattice_supermodular` | Repaired |
| [#164](https://github.com/jdhart81/viridis-canon/issues/164) | @Agwstin | [Run-121](./Run121.lean) | The C4 witness compared three constants; the C3 witness did not apply C3. | `control_balances_distinct`, `cost_criterion_witness` | Repaired |
| [#165](https://github.com/jdhart81/viridis-canon/issues/165) | @Agwstin | [Run-128](./Run128.lean) | No witness for the share theorem; shares were not shown to lie in (0, 1). | `corridor_share_is_split`, `nash_share_is_split`, `share_witness`, `bandwidth_witness` | Repaired |
| [#166](https://github.com/jdhart81/viridis-canon/issues/166) | @Agwstin | [Run-126](./Run126.lean) | The ceiling witness used zero leakage and zero task information. | `ceiling_nondegenerate_witness` | Repaired |
| [#168](https://github.com/jdhart81/viridis-canon/issues/168) | @MinjaeW | [Run-131](./Run131.lean) | The loop area was a formula, not an integral along the sweep. | `loop_integral`, `loop_witness` | Repaired |
| [#169](https://github.com/jdhart81/viridis-canon/issues/169) | @tylerratley88-dev | [Run-122](./Run122.lean) | The asymptotic was for stationary points, not the optimizer. | `optimizer_asymptotic` | Repaired |
| [#170](https://github.com/jdhart81/viridis-canon/issues/170) | @HSX37-exe | [Run-123](./Run123.lean) | The endpoint q = 1 was not covered. | `monotone_endpoint`, `free_energy_floor_endpoint` | Repaired |
| [#171](https://github.com/jdhart81/viridis-canon/issues/171) | @fit11-agent | [Run-122](./Run122.lean) | The integer optimum was not stated for the success probability; Eq. 5 had no theorem. | `noisySuccess_integer_optimum`, `ideal_success_monotone` | Scope note, repaired |
| [#172](https://github.com/jdhart81/viridis-canon/issues/172) | @fit11-agent | [Run-138](./Run138.lean) | The masking witness was arithmetic on constants. | `masking_family_witness`, `subsystem_family_witness` | Confirmed, repaired |
| [#173](https://github.com/jdhart81/viridis-canon/issues/173) | @fit11-agent | [Run-137](./Run137.lean) | The witness used none of the run's definitions. | `two_partner_witness` | Confirmed, repaired |
| [#174](https://github.com/jdhart81/viridis-canon/issues/174) | @fit11-agent | [Run-123](./Run123.lean) | The C2 and C5 targets were crossed. | `kl_ge_binary_with_equality` states both parts for finite laws; [corrected map](./CLAIM_MAPS.md). | Repaired; map corrected |
| [#175](https://github.com/jdhart81/viridis-canon/issues/175) | @fit11-agent | [Run-131](./Run131.lean) | No theorem gave a strictly positive band width. | `strict_band`, `band_centre_translates` | Repaired |
| [#178](https://github.com/jdhart81/viridis-canon/issues/178) | @fit11-agent | [Run-133](./Run133.lean) | C4 omitted disjoint paths; the witness omitted the 1/16 dividend. | `finite_path_tradeoff`, `finite_path_dividend`, `two_path_witness` | Repaired |
| [#179](https://github.com/jdhart81/viridis-canon/issues/179) | @fit11-agent | Run-127 | Parameter ranges omitted from an identity. |  | Answered: not a defect |
| [#180](https://github.com/jdhart81/viridis-canon/issues/180) | @fit11-agent | [Run-135](./Run135.lean) | Nonnegativity of I(Y;X given S) was assumed. | `residual_nonneg`, `finite_law_relevance_accounting` | Confirmed, repaired |

## Still to do

- Carry the repaired statements into the next version of each paper. The certificates are done:
  all 15 runs with a repair file have a [version 2 certificate](../certificates/v2/README.md).
- Carry the [corrected claim maps](./CLAIM_MAPS.md) into the next versions of Run-129 and Run-130.
  Run-123's is corrected in its version 2 certificate.

If a repair still misses your point, say so on your issue.
