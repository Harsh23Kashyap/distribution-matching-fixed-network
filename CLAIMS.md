# Claims

Every sentence and number intended for the site or the email, with its evidence label and source.

## C1

Across 8 condensation seeds, a new random network at every iteration beat one fixed random network by a mean of 0.86 accuracy points (95 % interval 0.55 to 1.17).

- Label: actual local execution
- Evidence: results/extension-summary.json#/primary/mean, results/extension-summary.json#/primary/ci95, results/extension-validation.json#/recomputed
- Display values: 8, 0.86, 95, 0.55, 1.17

## C2

The fresh arm scored higher on 8 of 8 seeds.

- Label: actual local execution
- Evidence: results/extension-summary.json#/primary/seeds_d_positive
- Display values: 8

## C3

The registered target was a gap of at least 3.0 points; it was missed, and the interval lies inside the plus or minus 2.5 point equivalence margin, so the registered verdict is a tie.

- Label: actual local execution
- Evidence: PROTOCOL.md, results/extension-summary.json#/primary/verdict
- Display values: 3.0, 2.5

## C4

The paper's method under our reduced budget reached 86.69 % mean accuracy; the fixed-network arm reached 85.83 %, on 8,000 MNIST test images with 5 evaluation networks per seed.

- Label: actual local execution
- Evidence: results/extension-summary.json#/control_fresh_mean_acc, results/extension-summary.json#/fixed_mean_acc
- Display values: 86.69, 85.83, 8,000, 5

## C5

Under 5 held-out probe networks, the fixed arm's images sat further from real class means by 3.46 (95 % interval 3.11 to 3.81).

- Label: actual local execution
- Evidence: results/extension-summary.json#/mechanism
- Display values: 5, 3.46, 95, 3.11, 3.81

## C6

The fixed arm reached the lower matching loss on its own network on 8 of 8 seeds.

- Label: actual local execution
- Evidence: results/extension-summary.json#/per_seed
- Display values: 8

## C7

A reduced replication gave distribution matching 81.8 % and 83.2 % against 54.6 % and 57.0 % for random real images, on 2 seeds and 2,000 test images; the paper reports 89.7 % against 64.9 %.

- Label: actual local execution
- Evidence: results/baseline/power-check.json, BASELINE_FIDELITY.md
- Display values: 81.8, 83.2, 54.6, 57.0, 2, 2,000, 89.7, 64.9

## C8

A separately written validator passed 65 of 65 checks and rejected 8 of 8 planted corruptions.

- Label: separately implemented local validation
- Evidence: results/extension-validation.json#/passed, results/extension-validation.json#/corruption_tests
- Display values: 65, 8

## C9

A clean rerun of 1 of 8 cohort seeds matched the original bit for bit on 10 of 10 accuracies.

- Label: clean rerun
- Evidence: results/rerun.json#/bit_exact
- Display values: 1, 8, 10

## C10

The budget was reduced: 200 of 20,000 iterations, 64 of 256 real images per class, 5 of 20 evaluation networks, 300 of 1000 epochs, MNIST with 1 image per class only.

- Label: actual local execution
- Evidence: PROTOCOL.md, BASELINE_FIDELITY.md
- Display values: 200, 20,000, 64, 256, 5, 20, 300, 1000, 1

## C11

Not run: the paper's full settings, 10 and 50 images per class, CIFAR10, and a rerun of the other 7 seeds.

- Label: unrun
- Evidence: PROTOCOL.md, results/rerun.json#/scope
- Display values: 10, 50, 7
