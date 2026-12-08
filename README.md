# Fixed versus resampled embedding network in Distribution Matching

A small, pre-registered study on Dataset Condensation with Distribution Matching (Zhao and Bilen, WACV 2023, https://arxiv.org/abs/2110.04181). The method learns a few synthetic images per class by matching their mean embedding to real images under a random ConvNet, and draws a new random network at every iteration. This project measures what that resampling buys.

## Question

On MNIST with 1 synthetic image per class, does drawing a new random embedding network at every iteration beat holding one random network fixed, and by how much?

## Finding

- Across 8 of 8 paired condensation seeds (100 to 107), the fresh arm beat the fixed arm by a mean of 0.86 accuracy points (95 % t interval 0.55 to 1.17). Each seed's accuracy is the mean of 5 evaluation networks on 8,000 MNIST test images (indices 2,000 to 9,999).
- Control: the fresh arm is the paper's own method under the same reduced budget, seeds, initial images and evaluation networks. Fresh 86.69 %, fixed 85.83 %.
- The registered target (a gap of at least 3.0 points) was missed. The interval lies inside the registered margin of plus or minus 2.5 points, so the verdict is a tie.
- Mechanism: under 5 probe networks never used in condensation, the fixed arm's images sit further from real class means (distance gap 3.46, 95 % interval 3.11 to 3.81).

Full detail: FINDINGS.md, CLAIMS.md, claims.json.

## What was reproduced, extended and measured

- Reproduced (reduced): the paper's MNIST 1-image-per-class result on development seeds 0 and 1: DM 81.8 % and 83.2 % against random real images 54.6 % and 57.0 % (paper, Table 1: 89.7 +/- 0.6 % against 64.9 +/- 3.5 %).
- Extended: a fixed-network arm, paired by seed with the paper's fresh-network arm, under a protocol sealed before the run (PROTOCOL.md, results/freeze.json).
- Measured: test accuracy per arm, the paired gap, held-out embedding distance, and own-network matching loss.
- Application: the site in website/ shows the question, the paper's result, our result beside the control, a paired-difference chart, and a seed bench that lets you browse each seed, compare two seeds, step through the loss and export a comparison.

## Install and run

CPU only. Needs uv and Python 3.12.

```
cd environment && uv sync --python 3.12 && cd ..
environment/.venv/bin/python -m pytest -q -W ignore tests
```

Data: put the four MNIST idx files in data/MNIST/raw/ and check their sha256 values against FEASIBILITY.md.

- Sealed extension (about 28 minutes on a 14-core laptop): `environment/.venv/bin/python -W ignore scripts/run_extension.py`, then `environment/.venv/bin/python scripts/analyze_extension.py`.
- Validator (standard library only): `python3 validate/validate_extension.py`.
- Clean rerun of one seed: `environment/.venv/bin/python -B -W ignore scripts/rerun_seed.py 100`, then `python3 -B validate/compare_rerun.py 100`.

The run, validator and rerun scripts refuse to overwrite saved results, so run them on a fresh copy.

## Build and preview the site

```
cd website
npm ci
npm run build
npm run check
npm run preview
```

Set SITE_BASE to the path the host serves the site under before building.

## Evidence labels

- Baseline and extension: actual local execution; protocol locally frozen before the run.
- Validator: separately implemented local validation.
- Seed 100: clean rerun, matched bit for bit. Seeds 101 to 107: unrun.
- Site: locally QA checked; awaiting deployment.

## Limits

- Reduced budget: 200 of the paper's 20,000 iterations, 64 of 256 real images per class, 5 of 20 evaluation networks, 300 of 1000 training epochs.
- MNIST with 1 image per class only.
- The paper's ablation pages were only skimmed and no search of citing work was made, so this comparison may already exist.
- 8 seeds, with the seed as the independent unit.

## Licenses and credits

Our code is MIT (LICENSE). The upstream files in src/third_party/ are copied unchanged from https://github.com/VICO-UoE/DatasetCondensation (MIT). Data and other sources: DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md.

Prepared by Harsh Kashyap with AI assistance; every number comes from the saved results in this repository. Not affiliated with or endorsed by the paper's authors or the University of Edinburgh.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
