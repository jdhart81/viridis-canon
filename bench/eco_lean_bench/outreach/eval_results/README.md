# Ready `.eval_results` files for the baseline runs

One file per verified baseline run (issues #241, #242 and #243), built by
`leaderboard/eval_results.py` from each run's entry and credit record, which come from the
leaderboard workflow's own kernel results. The test `test_outreach_files_are_built_by_the_same_code`
rebuilds them and fails on any difference.

Each file goes into the model's own Hugging Face repository as `.eval_results/eco-lean-bench.yaml`,
by a pull request that a person opens on that repository. Nothing in this repository opens those
pull requests.
