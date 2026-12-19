# Eco-Lean Bench leaderboard

Kernel-checked results on [Eco-Lean Bench](https://huggingface.co/datasets/viridis-research/eco-lean-bench). Every row was scored by this repository's GitHub Actions workflow with the dataset's own `scorer/score.py --kernel`; submitted result files are never listed.

**[Submit a run](https://github.com/jdhart81/viridis-canon/issues/new?template=eco-lean-bench-submission.yml)** · [Findings from Viridis Research](https://viridisconservation.com/findings?utm_source=github&utm_medium=leaderboard&utm_campaign=eco-lean-bench)

| Rank | System | Affiliation | Date | Bench | Default solved | Extracted solved | Substantial / elementary | k | Training cutoff | Solved after cutoff |
|---|---|---|---|---|---|---|---|---|---|---|
| — | [Goedel-Prover-V2-8B \(baseline, pass@8\)](https://github.com/jdhart81/viridis-canon/issues/242) | Viridis Research | 2026-12-14 | 0.19.0 (older version) | 241/340 | 39/108 | 4/47 / 237/293 | 8 | unknown | — |
| — | [Kimina-Prover-Distill-8B \(baseline, pass@8\)](https://github.com/jdhart81/viridis-canon/issues/243) | Viridis Research | 2026-12-14 | 0.19.0 (older version) | 235/340 | 27/108 | 0/47 / 235/293 | 8 | unknown | — |
| — | [DeepSeek-Prover-V2-7B \(baseline, pass@8\)](https://github.com/jdhart81/viridis-canon/issues/241) | Viridis Research | 2026-12-14 | 0.19.0 (older version) | 216/340 | 27/108 | 7/47 / 209/293 | 8 | unknown | — |
| — | [One-tactic probe \(baseline\)](https://github.com/jdhart81/viridis-canon/issues/238) | Viridis Research | 2026-12-13 | 0.18.0 (older version) | 20/339 | 3/108 | 0/46 / 20/293 | 1 | unknown | — |

**Open targets:** 87 of 345 `default` and 59 of 108 `extracted` theorems in bench 0.24.0 have not been closed by any verified run, and the first run to close one is named as its first prover in the list.

| Task | Open | Depth |
|---|---|---|
| ELB-X-IB | 19 | substantial |
| ELB-X-FHT | 18 | substantial |
| ELB-X-PLASMA | 11 | elementary |
| ELB-124 | 8 | substantial |
| ELB-X-HDFM | 8 | substantial |
| ELB-125 | 5 | substantial |
| ELB-132 | 5 | substantial |
| ELB-137 | 5 | elementary |
| ELB-126 | 4 | substantial |
| ELB-127 | 4 | substantial |
| ELB-128 | 4 | substantial |
| ELB-129 | 4 | substantial |
| ELB-136 | 3 | elementary |
| ELB-138 | 3 | elementary |
| ELB-152 | 3 | elementary |

Full list, with each closed target's first prover: [open_targets.json](https://raw.githubusercontent.com/jdhart81/viridis-canon/leaderboard/open_targets.json) (37 more tasks)

Default solved counts theorems of the default (frozen) config; substantial / elementary splits it by certificate depth. Solved after cutoff counts solved theorems from tasks made public after the stated training cutoff. A solved theorem is a machine-checked proof of a fixed formal statement; it does not show that the statement captures a real ecosystem.

Findings from Viridis Research: https://viridisconservation.com/findings?utm_source=github&utm_medium=leaderboard&utm_campaign=eco-lean-bench
