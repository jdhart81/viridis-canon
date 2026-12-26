# Run-133 outside findings

Outside readers found places where a certified Run-133 theorem took as a hypothesis a step that the
paper, *The Corridor Overlap Duality Certificate*
([10.5281/zenodo.22665525](https://doi.org/10.5281/zenodo.22665525)), derives, or left out part of a
claim. All are confirmed and repaired in the [version 2 certificate](../../certificates/v2/Run-133/),
issued on 25 December 2026 ([#194](https://github.com/jdhart81/viridis-canon/issues/194)). The version 1 certificate,
`ViridisRun133.lean` and `COMPARATOR_SUMMARY.md` are unchanged.

| Claim | Version 1 theorem | Finding | Version 2 | Credit |
|---|---|---|---|---|
| C1 | `synchrony_dividend_identity` | Took the finite-path factorization as an input. | `path_product_factorization` | @BeakDo, report and repair ([#152](https://github.com/jdhart81/viridis-canon/issues/152)); @tim777z, integration ([#167](https://github.com/jdhart81/viridis-canon/pull/167)) |
| C5 | `additive_shared_cost_saving` | The hypothesis was the conclusion rearranged. | `additive_cost_dividend` | @whhhh1500 ([#158](https://github.com/jdhart81/viridis-canon/issues/158)) |
| C4 | `overlap_tradeoff_nonnegative`, `overlap_tradeoff_strict` | Left out disjoint paths. | `tradeoff_sign` | @fit11-agent ([#178](https://github.com/jdhart81/viridis-canon/issues/178)) |
| C6 | `corridor_overlap_nonvacuous` | Left out the 1/16 value. | `worked_witness` | @fit11-agent ([#178](https://github.com/jdhart81/viridis-canon/issues/178)) |

While preparing version 2 we found two more gaps. Eq. 7 (the covariance) had no theorem; it is now
`success_covariance`. And the probabilities in Eqs. 2 to 6 were real numbers with no probability
model behind them; they are now probabilities of events in a model of independent edges
(`path_reliability`, `design_probabilities`, `corridor_overlap_duality`).

The paper's statements are correct as printed, so its text does not change. Its Zenodo page credits
the reporters and links the repairs. No one outside the project has reviewed version 2.
