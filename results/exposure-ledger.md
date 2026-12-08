# Exposure ledger

What data and seeds have been looked at, so the sealed cohort stays unseen.

| Date | What ran | Seeds | Training data seen | Test data seen | Purpose |
|---|---|---|---|---|---|
| 2026-12-05 | preflight timing probe | 0 (condensation), 1 (evaluation net) | MNIST train, random batches | test images 0 to 1,999 | timing only; accuracy 51.6 % of one net on the random initialisation was printed |
| 2026-12-05 | reduced baseline (scripts/run_baseline.py) | 0, 1 | MNIST train, random batches | test images 0 to 1,999 | baseline fidelity and discriminating-power check |

Never used before the seal: run seeds 100 to 107, the fixed-network arm on any seed, held-out probe seeds 900001 to 900005, and test images 2,000 to 9,999.
