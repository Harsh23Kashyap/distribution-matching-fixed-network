# scripts

- run_baseline.py: reduced baseline on development seeds 0 and 1.
- power_check.py: seed count for the registered effect size.
- run_extension.py: sealed two-arm run on cohort seeds 100 to 107; refuses to start if a sealed file changed.
- analyze_extension.py: applies the PROTOCOL.md analysis plan to the saved per-seed results.
- rerun_seed.py: clean rerun of one cohort seed into results/rerun/.

Run scripts refuse to overwrite saved results.
