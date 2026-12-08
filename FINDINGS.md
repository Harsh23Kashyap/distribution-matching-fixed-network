# Findings: does resampling the embedding network drive distribution matching?

Paper: Zhao and Bilen, Dataset Condensation with Distribution Matching (WACV 2023, arXiv 2110.04181v3). Setting: MNIST, 1 synthetic image per class, reduced budget on CPU.

## Primary result

Across 8 of 8 condensation seeds (100 to 107), drawing a new random network at every iteration beat holding one random network fixed by a mean of 0.86 accuracy points (95 % t interval 0.55 to 1.17). Each seed's accuracy is the mean of 5 evaluation networks scored on 8,000 MNIST test images (indices 2,000 to 9,999). The fresh arm scored higher than the fixed arm on 8 of 8 seeds.

The registered target was a gap of at least 3.0 points. It was missed. The whole interval lies inside the registered equivalence margin of plus or minus 2.5 points, so under the protocol's rules this is a tie: at this budget, resampling adds less than 2.5 points over one fixed network. The gap is small and in the same direction on every seed, but it is not the large effect the hypothesis predicted.

## Control

The control is the fresh arm, the paper's own method run under the same reduced budget, seeds, initial images and evaluation networks: mean accuracy 86.69 %. The fixed arm reached 85.83 %. The two arms differ only in whether the network seed changes per iteration.

## Mechanism and secondary measures

- Held-out embedding distance (fixed arm minus fresh arm, under 5 probe networks never used in condensation): mean 3.46, 95 % t interval 3.11 to 3.81, n = 8 seeds. The fixed arm's images sit further from real class means under unseen networks, as predicted.
- The fixed arm ended with the lower matching loss under its own condensation network on 8 of 8 seeds. It fits its one network better and generalises to unseen networks worse, yet loses less than 1 point of test accuracy.

## Baseline check

Before the extension, a reduced replication on development seeds 0 and 1 (test images 0 to 1,999) gave distribution matching 81.8 % and 83.2 % against 54.6 % and 57.0 % for the random real-image initialisation. The paper reports 89.7 +/- 0.6 % against 64.9 +/- 3.5 % (Table 1). Our run keeps the paper's ordering, with both numbers lower, as expected at 1 % of the iterations.

## Checks

- A separately written validator recomputed the primary endpoint and passed 65 of 65 checks; it rejected 8 of 8 planted corruptions.
- A clean rerun of cohort seed 100, both arms, matched the original bit for bit (10 of 10 accuracies; d 1.16 in both).

## What failed

The hypothesis of a gap of at least 3 points failed. No run crashed, no seed was dropped and the protocol needed no amendment.

## Limits

- Reduced budget: 200 of the paper's 20,000 iterations, 64 of 256 real images per class, 5 of 20 evaluation networks, 300 of 1000 training epochs. The fixed network's cost could be larger or smaller at full scale.
- MNIST with 1 image per class only. Nothing here speaks to 10 or 50 images per class or to CIFAR.
- The paper's ablation pages (7 to 13) were only skimmed and no search of citing work was made, so this comparison may already exist.
- 8 seeds; the interval treats the seed as the independent unit.

## Unrun

- Rerun of the other 7 cohort seeds (101 to 107), about 25 minutes; command in results/rerun.json with the seed changed.
- The paper's full settings (20,000 iterations, 256 real images per class, 20 networks, 1000 epochs).
- 10 and 50 images per class, and CIFAR10.
- Novelty search of citing work.
