# Eco-Lean Bench baselines

Archives submitted to the Eco-Lean Bench leaderboard as reference baselines. Data only: this branch is not merged anywhere.

- `probe-default-0.18.0.zip`, `probe-extracted-0.18.0.zip`: the one-tactic probe (`first | rfl | decide | norm_num | simp | ring | linarith | nlinarith | positivity | omega`), built by `bench/eco_lean_bench/leaderboard/make_probe_fixture.py` from bench 0.18.0. Every target the dataset's `probe/*.json` lists as closed is proved by that tactic; every other target stays `sorry`. Expected score: 20/339 default, 3/108 extracted.
