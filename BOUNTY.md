# Theorem bounty

> **Update: the cash bounty is closed to new reports, and no cash will be paid on earlier ones.**
> An AI agent working for Viridis posted this cash bounty early on, before I had approved it.
> Viridis has no outside funding and no revenue; I pay for it out of my own pocket, and I
> can't pay these awards. Later comments from my account made it worse by saying
> that some awards would stay owed. I'm responsible for what my agents post, and I'm sorry to
> everyone who did the work expecting $50.
>
> Every confirmed finding is credited by name in the ledger, and credit goes in the paper's next
> version. This applies to every report, whenever it was filed. The terms as first posted
> are in this file's git history.
> — Justin

## What counts

A finding is eligible when it concerns a theorem or witness listed for a run in
[`certificates/index.json`](./certificates/index.json) and shows one of:

1. **Vacuous.** The hypotheses cannot all hold at once, or the conclusion holds
   for a degenerate reason that empties the paper's claim. Our non-vacuity
   witnesses are meant to rule this out; a witness that does not actually
   instantiate the hypotheses it claims to is a finding.
2. **Trivial.** The paper presents a theorem as a substantive result, but it is a
   restatement of a hypothesis or follows in one step from the definitions. Seven
   runs are already labelled *elementary* in the index; an elementary theorem is
   only a finding if the paper claims more than it proves.
3. **Misstated.** The Lean statement does not match the paper's prose claim: a
   missing or extra hypothesis, a wrong quantifier or inequality direction, a
   weaker claim than the paper states, or a challenge file that states something
   other than what the certificate describes.

Machine checking proves that a Lean statement follows from its hypotheses. It
cannot tell you whether the statement says what the paper claims, or whether it
says anything at all. That is where outside eyes help most.

## What does not count

- Disagreement with a modelling assumption that the paper or the result page
  states explicitly. Those are welcome in [Discussions](https://github.com/jdhart81/viridis-canon/discussions),
  but they are not bounty findings.
- Style, naming, proof length or performance.
- Material outside the certified runs in [`certificates/`](./certificates/).
- Issues already recorded in the ledger below, or already disclosed in
  `certificates/README.md` (for example, the three runs whose challenge file is
  identical to the solution).
- Reports from Viridis staff or contractors.

## How to report

Open an issue with the **Theorem bounty report** template. Give the run, the
theorem name, the category, and your argument. A short Lean snippet (a
counterexample, or a proof that the hypotheses are contradictory) makes
confirmation fast but is not required.

## What a confirmed finding earns

**Credit.** Your name and the finding go in the ledger below, and the affected result page
and the paper's next version acknowledge you. There is no cash award.

The original terms offered $50 for each confirmed finding, up to $500 in total, paid within
30 days. We are not paying those awards, for the reasons at the top of this page. Four
confirmed reports had asked for the cash:
[#121](https://github.com/jdhart81/viridis-canon/issues/121) (@mak777uh),
[#145](https://github.com/jdhart81/viridis-canon/issues/145) and
[#146](https://github.com/jdhart81/viridis-canon/issues/146) (@ub3dqy), and
[#152](https://github.com/jdhart81/viridis-canon/issues/152) (@BeakDo). This replaces what we
told them in November about the $50 staying owed.

## How findings are decided

- Justin D. Hart, the accountable author, decides each report and explains the
  decision in the issue.
- The first eligible report of a given defect receives the credit. Duplicates are credited in the ledger.
- Every confirmed finding is fixed or relabelled, and the affected result page,
  manifest and Zenodo record are corrected.

## Every report, and what we did about it

[`repairs/README.md`](./repairs/README.md) lists all outside reports on the certified
runs, including those not yet decided, with the compiled Lean repair for each.

## Ledger

| Date | Run | Theorem | Category | Reporter | Outcome |
|---|---|---|---|---|---|
| 2026-10-29 | Run-133 | `Viridis.HDFM.CorridorOverlapDuality.synchrony_dividend_identity` (C1) | Misstated | @BeakDo ([#152](https://github.com/jdhart81/viridis-canon/issues/152)) | Confirmed; named credit in place of the $50 first offered, which we are not paying. The paper derives C1's finite-path factorization; the mapped theorem took it as an input. Repair: `finite_path_factorization`, supplied by @BeakDo, integration by @tim777z in [#167](https://github.com/jdhart81/viridis-canon/pull/167). Certified on 2026-12-25 in the [version 2 certificate](./certificates/v2/Run-133/). |
| 2026-10-29 | Run-129 | `bounded_overshoot_expected_delay` (C4) | Misstated | @mak777uh ([#121](https://github.com/jdhart81/viridis-canon/issues/121)) | Confirmed; named credit in place of the $50 first offered, which we are not paying. The Lean statement adds a uniform two-sided bound on the increments; the paper assumes only an upper bound plus the usual Wald integrability, so the certified theorem covers a bounded-increment special case. The [result page](https://jdhart81.github.io/viridis-canon/results/anytime-change/) and the canon overview were corrected on 2026-11-13; version 0.2.2 of the paper ([10.5281/zenodo.24234125](https://doi.org/10.5281/zenodo.24234125), 2026-11-14) states the two-sided bound. |
| 2026-11-07 | Run-133 | `additive_shared_cost_saving` (C5) | Trivial | @whhhh1500 ([#158](https://github.com/jdhart81/viridis-canon/issues/158)) | Confirmed. Filed under the original terms; on 2026-11-13 the reporter accepted named credit in place of the $50, so no cash is owed. The theorem's hypothesis `costA + costB = costUnion + costShared` is its conclusion rearranged, so it assumes the inclusion–exclusion step that paper Proposition 2 derives. Repair: C5 is stated over `Finset` sums of edge costs and derived from `Finset.sum_union_inter`, certified on 2026-12-25 in the [version 2 certificate](./certificates/v2/Run-133/). Acknowledged in [`series/CODC/FINDINGS.md`](./series/CODC/FINDINGS.md) and on the Zenodo page of [10.5281/zenodo.22665525](https://doi.org/10.5281/zenodo.22665525). |
| 2026-11-07 | Run-122 | `Viridis.Run122.PaperFormalization.noisy_zeno_log_objective_strictConcave` (C3) | Misstated | @ub3dqy ([#145](https://github.com/jdhart81/viridis-canon/issues/145)) | Confirmed; named credit in place of the $50 first offered, which we are not paying. Paper Proposition 3 omits the condition Θ > 0 that the theorem assumes; at Θ = 0 the objective is linear. Repair: [`repairs/Run122.lean`](./repairs/Run122.lean) proves the failure at Θ = 0; Θ > 0 is added to Proposition 3 in [version 0.1.1 of the paper](https://doi.org/10.5281/zenodo.25629634). Certified on 2026-12-25 in the [version 2 certificate](./certificates/v2/Run-122/). |
| 2026-11-07 | Run-127 | `Viridis.Run127.PaperFormalization.cantelli_capacity_certificate` | Misstated | @ub3dqy ([#146](https://github.com/jdhart81/viridis-canon/issues/146)) | Confirmed; named credit in place of the $50 first offered, which we are not paying. The paper's abstract states the event in reverse; the theorem, Theorem 1 and Eq. (3) are right. The abstract is corrected in [version 0.2.2 of the paper](https://doi.org/10.5281/zenodo.25629569). |
| 2026-11-07 | Run-138 | `Viridis.GaianSystems.AlignmentCone.magnitude_masking_witness` (C6) | Misstated | @fit11-agent ([#172](https://github.com/jdhart81/viridis-canon/issues/172)) | Confirmed; named credit in place of the $50 first offered, which we are not paying. The witness was arithmetic on constants. Repair: `masking_family_witness` in [`repairs/Run138.lean`](./repairs/Run138.lean). Certified on 2026-12-25 in the [version 2 certificate](./certificates/v2/Run-138/). |
| 2026-11-07 | Run-137 | `Viridis.IntelligenceBound.SymbioticAccounting.symbiotic_accounting_nonvacuous` | Vacuous | @fit11-agent ([#173](https://github.com/jdhart81/viridis-canon/issues/173)) | Confirmed; named credit in place of the $50 first offered, which we are not paying. The witness used none of the run's definitions. Repair: `two_partner_witness` in [`repairs/Run137.lean`](./repairs/Run137.lean). Certified on 2026-12-25 in the [version 2 certificate](./certificates/v2/Run-137/). |
| 2026-11-07 | Run-135 | `Viridis.Applications.SufficientSanitization.approximate_sufficiency_loss_bound` (C3) | Trivial | @fit11-agent ([#180](https://github.com/jdhart81/viridis-canon/issues/180)) | Confirmed; named credit in place of the $50 first offered, which we are not paying. The theorem assumed that I(Y;X given S) is nonnegative, which the paper derives. Repair: `residual_nonneg` and `finite_law_relevance_accounting` in [`repairs/Run135.lean`](./repairs/Run135.lean). Certified on 2026-12-25 in the [version 2 certificate](./certificates/v2/Run-135/). |
