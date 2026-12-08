# Paper selection: Hakan Bilen (University of Edinburgh)

Checked 2026-12-05. Quick depth: 2 candidates shortlisted, the first that passes the feasibility gate is chosen. No paper was named or offered by the professor.

## Candidate 1: Dataset Condensation with Distribution Matching

- Venue and year: WACV 2023 (source bundle uses the WACV style with the final-copy flag set); arXiv 2110.04181v3, first posted 2021-10-08, last revised 2022-12-22.
- Authors: Bo Zhao, Hakan Bilen. Bilen is last author. Both listed as "School of Informatics, The University of Edinburgh" in the paper header; arXiv API lists the same two authors.
- Open access: https://arxiv.org/abs/2110.04181
- Code: https://github.com/VICO-UoE/DatasetCondensation (main_DM.py), commit 53f63a672eab9ade02aabe6432706ef56f317d64. LICENSE file read: MIT, "Copyright (c) 2021 Visual Computing (ViCo) Group".
- Data: MNIST (60,000 training and 10,000 test images, 10 classes), fetched by torchvision. The official page http://yann.lecun.com/exdb/mnist/ (756 bytes fetched 2026-12-05) states no license. It is used locally for research and not redistributed.
- Feasibility gate:
  - Authorship: pass (Bilen is an author, Edinburgh affiliation in the paper).
  - Access: pass (arXiv PDF and LaTeX source).
  - Artifact: pass (MIT code, plain PyTorch, pip only, no compiled extensions).
  - Data: pass (public MNIST via torchvision).
  - Compute fit: pass, estimated, not yet timed. The method trains no network weights: each iteration embeds one real batch and the synthetic images per class through a freshly initialised 3-block ConvNet and takes one SGD step on the images. The paper's settings are 20,000 iterations with 256 real images per class. A CPU run at MNIST, 1 image per class, 64 real images per class and a few hundred iterations, with a handful of evaluation networks, is estimated at under 15 minutes per run, so the run plus its clean rerun fits in 30 minutes.
  - Scale: pass. At 1 image per class on MNIST, Table 1 reports DM 89.7 +/- 0.6 % against randomly selected real images 64.9 +/- 3.5 %, a 24.8 point gap; the code evaluates the real-image initialisation at iteration 0, so the random baseline comes from the same run. A gap that large should still show after fewer iterations, which the reproduction will test rather than assume.
- Substance scores: scientific value 24/30, centrality 23/25, headroom 14/20, scale invariance 12/15, application and fit 8/10. Total 81/100.

## Candidate 2: Dataset Condensation with Gradient Matching

- Venue and year: arXiv 2006.05929v3 (ICLR 2021 publication not checked in this stage).
- Authors (arXiv API): Bo Zhao, Konda Reddy Mopuri, Hakan Bilen. Bilen is last author. Affiliations not checked.
- Code: same repository and MIT license as candidate 1 (main.py).
- Feasibility gate: not evaluated, because candidate 1 passed first. Its bi-level loop (inner network updates plus gradient matching each outer step) costs more CPU time per iteration than candidate 1.
- Substance scores: not scored.

## Chosen paper

Winner: Dataset Condensation with Distribution Matching (Zhao and Bilen, WACV 2023). It is the first shortlisted paper to pass every gate, it is central to his dataset condensation work, its code is MIT licensed pip-only PyTorch, its data is public MNIST, and its primary MNIST 1 image per class result carries a 24.8 point gap over the random baseline that a reduced CPU run can test.
