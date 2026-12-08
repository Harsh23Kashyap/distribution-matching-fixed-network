# Gap: Dataset Condensation with Distribution Matching

## Demonstrated

Zhao and Bilen (WACV 2023, arXiv 2110.04181v3) learn a small synthetic training set by matching, class by class, the mean embedding of augmented real images and augmented synthetic images under a randomly initialised ConvNet. A new random network is drawn at every one of the 20,000 iterations, and no network is trained during condensation. On MNIST with 1 image per class, a ConvNet trained on the 10 synthetic images reaches 89.7 +/- 0.6 % test accuracy against 64.9 +/- 3.5 % for 10 random real images (Table 1, 100 evaluation networks each). The same table covers 10 and 50 images per class on MNIST, and CIFAR10, CIFAR100 and others. The assumptions: images initialised from real samples, Siamese DSA augmentation shared between real and synthetic batches, evaluation on the same ConvNet family.

## Reproducible here

The MNIST 1 image per class ordering (DM above the random initialisation) on CPU, at reduced scale: 200 condensation iterations instead of 20,000, 64 real images per class instead of 256, 5 evaluation networks of 300 epochs instead of 20 of 1000. The released code is MIT licensed and runs on torch 2.5.1 after two in-memory compatibility changes described in BASELINE_FIDELITY.md. CIFAR-scale and 10 or 50 image settings are out of the time budget.

## Weakness

The method's central design choice is that the embedding network is resampled at every iteration, so the synthetic set matches the real class distribution under a family of random feature maps instead of one. The sections read (2, 3.1, 3.2 and the conclusion) motivate this choice but report no comparison against matching under one fixed random network. Without that comparison the reader cannot tell how much of the 24.8 point gain over random images comes from resampling and how much from matching mean embeddings at all. The ablation pages (7 to 13) were only skimmed, so an existing comparison there is possible and not ruled out.

## Prior work

The paper's own ablations were skimmed, not read; they may already test the number or kind of embedding networks. The gradient matching method by the same group (Zhao, Mopuri and Bilen, arXiv 2006.05929) also samples networks, but inside a bi-level loop. No search of citing work was made at quick depth.

## Outcomes

- Useful: matching under one fixed network loses to resampling at 1 image per class by at least the minimum detectable effect in PROTOCOL.md (3 points, paired by seed), and the held-out embedding distance shows why (the fixed arm fits its own network but not unseen ones).
- Tie: the paired gap lies inside the equivalence margin, which would mean resampling adds little at this reduced scale.
- Failure: the reduced baseline does not show DM above random within the stated tolerance, or the cohort cannot resolve the gap; then the extension is not interpretable and stays unrun.
