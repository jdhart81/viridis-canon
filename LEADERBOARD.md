# Eco-Lean Bench leaderboard

Kernel-checked results on [Eco-Lean Bench](https://huggingface.co/datasets/viridis-research/eco-lean-bench). Every row was scored by this repository's GitHub Actions workflow with the dataset's own `scorer/score.py --kernel`; submitted result files are never listed.

**[Submit a run](https://github.com/jdhart81/viridis-canon/issues/new?template=eco-lean-bench-submission.yml)** · [Findings from Viridis Research](https://viridisconservation.com/findings?utm_source=github&utm_medium=leaderboard&utm_campaign=eco-lean-bench)

| Rank | System | Affiliation | Date | Bench | Default solved | Extracted solved | Substantial / elementary | k | Training cutoff | Solved after cutoff |
|---|---|---|---|---|---|---|---|---|---|---|
| — | [Claude Opus 5.5 \(frontier, pass@1\)](https://github.com/jdhart81/viridis-canon/issues/255) | Viridis Research | 2026-12-20 | 0.25.0 (older version) | 289/346 | 93/108 | 36/47 / 253/299 | 1 | unknown | — |
| — | [Gemini 4 Carbon \(frontier, pass@1\)](https://github.com/jdhart81/viridis-canon/issues/257) | Viridis Research | 2026-12-20 | 0.25.0 (older version) | 282/346 | 85/108 | 32/47 / 250/299 | 1 | unknown | — |
| — | [GPT-6.3 Astra \(frontier, pass@1\)](https://github.com/jdhart81/viridis-canon/issues/256) | Viridis Research | 2026-12-20 | 0.25.0 (older version) | 274/346 | 69/108 | 33/47 / 241/299 | 1 | unknown | — |
| — | [Goedel-Prover-V2-8B \(baseline, pass@8\)](https://github.com/jdhart81/viridis-canon/issues/242) | Viridis Research | 2026-12-14 | 0.19.0 (older version) | 241/340 | 39/108 | 4/47 / 237/293 | 8 | unknown | — |
| — | [Kimina-Prover-Distill-8B \(baseline, pass@8\)](https://github.com/jdhart81/viridis-canon/issues/243) | Viridis Research | 2026-12-14 | 0.19.0 (older version) | 235/340 | 27/108 | 0/47 / 235/293 | 8 | unknown | — |
| — | [DeepSeek-Prover-V2-7B \(baseline, pass@8\)](https://github.com/jdhart81/viridis-canon/issues/241) | Viridis Research | 2026-12-14 | 0.19.0 (older version) | 216/340 | 27/108 | 7/47 / 209/293 | 8 | unknown | — |
| — | [One-tactic probe \(baseline\)](https://github.com/jdhart81/viridis-canon/issues/238) | Viridis Research | 2026-12-13 | 0.18.0 (older version) | 20/339 | 3/108 | 0/46 / 20/293 | 1 | unknown | — |

**Open targets:** 16 of 349 `default` and 12 of 108 `extracted` theorems in bench 0.28.0 have not been closed by any verified run, and the first run to close one is named as its first prover in the list.

| Task | Open | Depth |
|---|---|---|
| ELB-X-IB | 10 | substantial |
| ELB-152 | 2 | elementary |
| ELB-157 | 2 | elementary |
| ELB-123 | 1 | elementary |
| ELB-124 | 1 | substantial |
| ELB-128 | 1 | substantial |
| ELB-129 | 1 | substantial |
| ELB-138 | 1 | elementary |
| ELB-160 | 1 | elementary |
| ELB-E-P1-Bridge | 1 | elementary |
| ELB-E-P1-Insertion | 1 | elementary |
| ELB-E-P11-BudykoFu | 1 | elementary |
| ELB-E-P12-PoolStoichiometry | 1 | elementary |
| ELB-E-P2-DecisionInformationCapacity | 1 | elementary |
| ELB-E-P2-MultiRingAlignment | 1 | elementary |

Full list, with each closed target's first prover: [open_targets.json](https://raw.githubusercontent.com/jdhart81/viridis-canon/leaderboard/open_targets.json) (2 more tasks)

Default solved counts theorems of the default (frozen) config; substantial / elementary splits it by certificate depth. Solved after cutoff counts solved theorems from tasks made public after the stated training cutoff. A solved theorem is a machine-checked proof of a fixed formal statement; it does not show that the statement captures a real ecosystem.

Findings from Viridis Research: https://viridisconservation.com/findings?utm_source=github&utm_medium=leaderboard&utm_campaign=eco-lean-bench
