# Protocol: does resampling the embedding network drive distribution matching?

## Status at registration

UNRUN; locally frozen on 2026-12-05 by `python3 -m prt seal` (results/freeze.json). Nothing in the evaluation cohort has been run. The reduced baseline in BASELINE_FIDELITY.md used development seeds 0 and 1 and test images 0 to 1,999 only (results/exposure-ledger.md).

## Question

In distribution matching (Zhao and Bilen, WACV 2023) on MNIST with 1 synthetic image per class, how much test accuracy comes from drawing a new random embedding network at every iteration, compared with matching under one random network held fixed for the whole run?

## Hypothesis

Resampling the network makes the synthetic images match real class means under many random feature maps; a single fixed network lets them fit that one network. Prediction: the fresh arm beats the fixed arm on test accuracy by at least 3 points (paired by seed), and the fixed arm has the larger mean-embedding distance to real data under 5 held-out random networks.

## Data

MNIST (60,000 training, 10,000 test images), the four idx files with the sha256 values in FEASIBILITY.md, normalised with mean 0.1307 and SD 0.3081. Condensation draws from the training set only. The primary endpoint uses test images 2,000 to 9,999 (8,000 images), which no earlier run has scored.

## Evaluation cohort

Rule fixed now: condensation seeds 100 to 107 (8 seeds), each run in both arms. The 8 was set by the discriminating-power check below. Development slice used before the seal: seeds 0 and 1, test images 0 to 1,999, fresh arm only. No seed, test image or arm in the cohort was used for development.

## Methods

Runner scripts/run_extension.py with src/dm_core.py (upstream ConvNet and DSA augmentation from commit 53f63a6, MIT, with the two in-memory torch 2.x fixes). Per seed and arm: synthetic images initialised from the same 10 random real training images (one per class, chosen by the seed); 200 iterations of SGD on the images (learning rate 1, momentum 0.5); 64 real images per class per iteration; Siamese DSA augmentation (color, crop, cutout, flip, scale, rotate) in the matching loss.

- Fresh arm (the paper's method): a new randomly initialised ConvNet (3 blocks, width 128, instance norm, ReLU, average pooling) at every iteration.
- Fixed arm: one randomly initialised ConvNet, drawn once from the seed, used for all 200 iterations.

Evaluation per synthetic set: 5 randomly initialised ConvNets (seeds 10,000 x (seed + 1) + 0 to 4, the same nets for both arms), each trained 300 epochs on the 10 images with DSA augmentation, SGD learning rate 0.01, momentum 0.9, weight decay 0.0005, learning rate divided by 10 after half, then scored on the 8,000 test images.

Mechanism check: held-out embedding distance, the mean over 5 probe networks (seeds 900001 to 900005, never used in condensation) of the class-averaged squared distance between mean embeddings of 64 unaugmented real images per class and the synthetic images.

## Control

The fresh arm: the paper's own method under the same reduced budget, same seed, same initial images, same evaluation networks. It is equally informed: the two arms differ only in whether the network seed changes per iteration.

## Primary endpoint

Per seed, d = mean accuracy of the fresh arm's 5 evaluation nets minus that of the fixed arm's 5 nets, in percentage points. The primary endpoint is the mean of d over the 8 seeds, with a 95 % t interval. Numerical target: mean d at least 3.0 points with the interval's lower bound above 0.

## Analysis plan

- Independent unit: the condensation seed (n = 8). The 5 evaluation nets are clustered within a seed and are averaged before analysis; they are never counted as independent.
- Discriminating-power check (development slice, results/baseline/power-check.json, actual local execution): per-seed DM means 81.8 and 83.2 %, between-seed SD 1.03 points, within-seed net SD 0.99 and 1.61 points. Two seeds make the SD estimate unreliable, so the design assumes a per-seed SD of 2.0 points (about twice the observed value) and uncorrelated arms, giving SD of d about 2.83 points. Paired t-test, two-sided alpha 0.05, power 0.80, minimum detectable effect 3.0 points: n = ceil(((1.96 + 0.84) x 2.83 / 3.0)^2) + 1 = 8 seeds. At n = 8 and SD 2.83, the 95 % interval half-width is 2.365 x 2.83 / sqrt(8) = 2.37 points, under the 2.5-point precision floor. The paper's ordering (DM above random) was resolved on both development seeds with gaps of 27.2 and 26.2 points.
- Discordant-pair floor: the direction of d is reported per seed; a claim that fresh beats fixed needs at least 7 of 8 seeds with d > 0 (one-sided sign test p = 0.035) in addition to the interval.
- Equivalence margin for a tie: plus or minus 2.5 points. Tie if the 95 % interval lies inside (-2.5, 2.5).
- Inconclusive: the interval crosses 0 or a margin bound without meeting the target or the tie rule, or fewer than 8 seeds finish.
- Method: paired t interval on d; sign count; no transformation; no seed dropped after seeing results.
- Mechanism outcome: per seed, h = held-out distance of the fixed arm minus the fresh arm. Supported if mean h > 0 with its 95 % t interval above 0. If accuracy favours fresh but h does not, the accuracy result stands and the stated mechanism is not supported.

## Secondary measures

Final matching loss under the condensation network for each arm (the fixed arm is expected to reach a lower own-network loss); per-net accuracy SD within seed; wall time per arm.

## Costs

About 4 to 6 minutes per seed for both arms on CPU (FEASIBILITY.md), 35 to 45 minutes for the cohort, estimated and not timed. One heavy job through `python3 -m prt heavy`; no GPU, no network access after data is in place.

## Rerun tolerance

Runs are seeded end to end, so a clean rerun of one cohort seed on the same machine and library versions should give identical accuracies. Tolerance: every accuracy within 0.5 points and mean d within 0.5 points; larger differences are reported as a reproducibility failure of our runner, not of the paper.

## Failure handling

The runner refuses to start if any sealed file changed and refuses to overwrite any seed's result. A crash, timeout or partial cohort is kept with its receipt and logs; a fix goes into AMENDMENT-1.md and a new run directory, and the cohort is not reseeded. If fewer than 8 seeds finish, the result is inconclusive.

## Validation scope

This tests one component at a reduced budget (1 % of the paper's iterations, a quarter of its real batch, 5 of 20 evaluation nets, 300 of 1000 epochs) on MNIST with 1 image per class. It does not speak to 10 or 50 images per class, CIFAR, or the full 20,000-iteration schedule, where the fixed network's effect could be larger or smaller.

## Unrun

- The extension cohort itself: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python -W ignore ./scripts/run_extension.py`
- Clean rerun of one cohort seed for the rerun tolerance.
- The paper's full settings (20,000 iterations, 256 real images per class, 20 nets, 1000 epochs).
- Novelty search of citing work; the ablation pages 7 to 13 of the paper were only skimmed.
