# Eco-Lean Bench leaderboard

Kernel-checked results on [Eco-Lean Bench](https://huggingface.co/datasets/viridis-research/eco-lean-bench). Every row was scored by this repository's GitHub Actions workflow with the dataset's own `scorer/score.py --kernel`; submitted result files are never listed.

**[Submit a run](https://github.com/jdhart81/viridis-canon/issues/new?template=eco-lean-bench-submission.yml)** · [Findings from Viridis Research](https://viridisconservation.com/findings?utm_source=github&utm_medium=leaderboard&utm_campaign=eco-lean-bench)

| Rank | System | Affiliation | Date | Bench | Default solved | Extracted solved | Substantial / elementary | k | Training cutoff | Solved after cutoff |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | [Goedel-Prover-V2-8B \(baseline, pass@8\)](https://github.com/jdhart81/viridis-canon/issues/242) | Viridis Research | 2026-12-14 | 0.19.0 | 241/340 | 39/108 | 4/47 / 237/293 | 8 | unknown | — |
| 2 | [Kimina-Prover-Distill-8B \(baseline, pass@8\)](https://github.com/jdhart81/viridis-canon/issues/243) | Viridis Research | 2026-12-14 | 0.19.0 | 235/340 | 27/108 | 0/47 / 235/293 | 8 | unknown | — |
| 3 | [DeepSeek-Prover-V2-7B \(baseline, pass@8\)](https://github.com/jdhart81/viridis-canon/issues/241) | Viridis Research | 2026-12-14 | 0.19.0 | 216/340 | 27/108 | 7/47 / 209/293 | 8 | unknown | — |
| — | [One-tactic probe \(baseline\)](https://github.com/jdhart81/viridis-canon/issues/238) | Viridis Research | 2026-12-13 | 0.18.0 (older version) | 20/339 | 3/108 | 0/46 / 20/293 | 1 | unknown | — |

Default solved counts theorems of the default (frozen) config; substantial / elementary splits it by certificate depth. Solved after cutoff counts solved theorems from tasks made public after the stated training cutoff. A solved theorem is a machine-checked proof of a fixed formal statement; it does not show that the statement captures a real ecosystem.

Findings from Viridis Research: https://viridisconservation.com/findings?utm_source=github&utm_medium=leaderboard&utm_campaign=eco-lean-bench
