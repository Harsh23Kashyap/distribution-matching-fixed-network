# Substance

## What an expert learns

On MNIST with 1 image per class at 1 % of the paper's iterations, resampling the embedding network every iteration buys only 0.86 points (95 % interval 0.55 to 1.17, 8 of 8 seeds positive) over one fixed random network, even though the fixed network's images match unseen networks clearly worse.

## Strongest objection

The budget is 200 of 20,000 iterations: a fixed network may need many iterations to overfit its own features, so the gap could grow at full scale, and MNIST at 1 image per class may be too easy to separate the two arms.

## Auditor verdict

Accept. All 11 claims in claims.json trace to the results files and the numbers match the site text. The finding is narrow (one dataset, 1 image per class, 1 % of the paper's iterations), and the page and FINDINGS.md say so; the tie verdict follows the registered rule, and the failed 3.0 point target is reported. The objection above stands and is the open question in the draft email.
