# Ideas

## Candidates

1. Fixed versus resampled embedding network. Condense with one random ConvNet held fixed for every iteration and compare against the paper's per-iteration resampling, paired by seed. Cheap: same cost per iteration as the baseline.
2. Augmentation in the matching loss. Condense with DSA augmentation turned off in the matching step only (evaluation unchanged), to measure how much of the gain over random images comes from Siamese augmentation. Same cost as candidate 1.
3. Matching higher moments. Add the per-class embedding variance to the mean-matching loss. More design choices (weighting) than fits the time box.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is the DM paper itself (arXiv 2110.04181v3): its ablation pages 7 to 13 were skimmed and may include a comparison of embedding network choices; that was not checked. The gradient matching paper (arXiv 2006.05929) samples networks inside a bi-level loop and is the next closest. Either could already contain candidate 1 or 2.

## Chosen hypothesis

Candidate 1. Mechanism: a fresh random network per iteration makes the synthetic images match the real class means under many feature maps, so they keep the class information that any randomly initialised ConvNet extracts; one fixed network lets the images fit that single network's features and drift from the real distribution as seen by other networks.

Predictions that can be told apart:

- If resampling is the mechanism, the fresh arm has higher test accuracy than the fixed arm (paired by seed), and the fixed arm shows a larger mean-embedding distance to real data under 5 held-out random networks, even if its loss under its own network is as low or lower.
- If resampling does not matter at this scale, accuracy differs by less than the equivalence margin and held-out distances are similar.
- If the fixed arm wins on accuracy while its held-out distance is larger, the held-out distance is not the operating mechanism and the hypothesis is rejected as stated.
