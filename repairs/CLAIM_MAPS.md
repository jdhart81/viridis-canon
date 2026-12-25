# Corrected claim maps

Three runs have a claim map that points to the wrong theorem, or to only part of
what a claim needs. The sealed maps in `certificates/` are bound by hash and stay as
they are. Use the entries below in their place until each run gets a new version.

"Checked" means the comparator checked that statement by name. "In the file" means the
theorem compiles in the certified source but is not one of the names the comparator
checks. "Repair" means it is in this folder and has no certificate.

| Run | Claim | Sealed map points to | Read it as | Reported by |
|---|---|---|---|---|
| 123 | C2: KL is at least the binary divergence, with equality for reference-shaped conditionals | `kl_ge_binary_habitable_mass` (the inequality only) | Inequality: `kl_ge_binary_habitable_mass` (checked). Equality: `equality_iff_reference_conditionals` (checked). Both parts for finite laws: `kl_ge_binary_with_equality` (repair) | @fit11-agent, [#174](https://github.com/jdhart81/viridis-canon/issues/174) |
| 123 | C5: rearrangement within a class adds a nonnegative cost | `equality_iff_reference_conditionals` (the equality case) | Nonnegative excess: `kl_ge_binary_habitable_mass` (checked). For finite laws: `within_facts` and `kl_ge_binary_with_equality` (repair) | @fit11-agent, [#174](https://github.com/jdhart81/viridis-canon/issues/174) |
| 129 | C129-03: evidence paid by the true change, with a late-change penalty of about 2 log ν | `change_component_dominance_and_penalty` | Dominance and the exact penalty: `change_component_dominance_and_penalty` (checked). When the component crosses: `component_crossing_iff_evidence` (in the file). The 2 log ν limit: `late_change_penalty_sub_tendsto_zero` and `late_change_penalty_ratio_tendsto_one` (in the file) | @Agwstin, [#161](https://github.com/jdhart81/viridis-canon/issues/161) |
| 130 | C130-04: the intersection certificate is at most each scenario's, and the union is not a robust substitute | `scenario_intersection_certificate_le_each_scenario` (the first part only) | First part: `scenario_intersection_certificate_le_each_scenario` (checked). Second part: `Witnesses.C4_witness` (checked), where the union certificate is 1 and the intersection certificate is 1/10 | @ashariftikhar, [#153](https://github.com/jdhart81/viridis-canon/issues/153) |
