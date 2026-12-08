# Baseline fidelity: distribution matching on MNIST, 1 image per class

## Reported

Table 1 of Zhao and Bilen (WACV 2023, arXiv 2110.04181v3, page 6): MNIST with 1 synthetic image per class, test accuracy of a ConvNet trained on the synthetic set. Random real images 64.9 +/- 3.5 %; DM 89.7 +/- 0.6 %. Each figure is the mean and standard deviation over 100 evaluation networks (5 condensation runs x 20 networks). Paper settings: 20,000 condensation iterations, 256 real images per class per iteration, image learning rate 1, evaluation training for 1000 epochs in the released code. The authors release code but no condensed images, logs or checkpoints for this setting, so this is a reduced run, not a replay of released outputs.

## Ours

Written before the run on 2026-12-05.

- Code: our seeded runner src/dm_core.py around the upstream ConvNet and DSA augmentation (commit 53f63a6, MIT). Two torch 2.x compatibility changes, both in memory only: the 10 Siamese `x[:] = x[0]` assignments clone x[0] first, and the embedding uses reshape instead of view. Upstream seeds come from the wall clock; ours come from one run seed.
- CPU only, torch 2.5.1.
- Condensation: 200 iterations (paper 20,000, so 1 %), 64 real images per class per iteration (paper 256).
- Evaluation: 5 networks per synthetic set (paper 20), 300 training epochs (paper code default 1000), first 2,000 of the 10,000 MNIST test images.
- Development slice: run seeds 0 and 1 only. Random baseline = the real-image initialisation of the same run, as the upstream code evaluates at iteration 0.
- Flip augmentation is kept, as in the released code on MNIST; whether the paper's MNIST number used it is an open question from the reading.

## Tolerance

Stated before running. The reduced run passes if, on both development seeds, the DM set's mean accuracy over 5 networks exceeds the random initialisation's mean by at least 10 points (the paper's gap is 24.8 points), and DM's pooled mean lies in 75 to 95 %. Matching the paper's 89.7 % exactly is not expected at 1 % of the iterations; a DM mean below 75 % or a gap under 10 points on either seed is a discrepancy that must be explained before any extension.

## Verdict

Filled after the run on 2026-12-05 (actual local execution; receipt results/baseline/receipt-baseline.json.gz, return code 0, 243.5 s; per-seed records results/baseline/seed0.json and seed1.json).

| Seed | Random initialisation, mean of 5 nets | DM after 200 iterations, mean of 5 nets | Gap |
|---|---|---|---|
| 0 | 54.6 % | 81.8 % | 27.2 points |
| 1 | 57.0 % | 83.2 % | 26.2 points |

Pooled over 10 networks: random 55.8 %, DM 82.5 %. Within tolerance: both gaps exceed 10 points and the DM mean lies in 75 to 95 %. The ordering matches the paper (DM above random by 24.8 points in Table 1). Our DM figure sits 7.2 points under the paper's 89.7 % and our random figure 9.1 points under 64.9 %; both are expected directions for 1 % of the iterations, a quarter of the real batch and 300 instead of 1000 evaluation epochs, and neither was tested separately. This is a reduced run on 2 seeds and 2,000 test images, not a reproduction of the paper's number.
