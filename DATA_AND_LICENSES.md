# Data and licenses

| Item | Source | Version | License or terms | Used for |
|---|---|---|---|---|
| MNIST (4 idx files) | http://yann.lecun.com/exdb/mnist/ | sha256 values in FEASIBILITY.md | Terms not checked in this package; Codex should read the source page before publishing anything derived from the files | Condensation, evaluation, held-out probes |
| DatasetCondensation code | https://github.com/VICO-UoE/DatasetCondensation | 53f63a672eab9ade02aabe6432706ef56f317d64 | MIT, Copyright (c) 2021 Visual Computing (ViCo) Group | src/third_party/utils.py and networks.py, copied unchanged |
| Paper | https://arxiv.org/abs/2110.04181 | v3 | arXiv distribution; not redistributed here | Method, settings, Table 1 numbers |
| Python packages | environment/uv.lock | torch 2.5.1, torchvision 0.20.1, numpy 1.26.4, scipy 1.13.1, pytest 8.3.3 | Each package's own license (torch BSD-3-Clause, torchvision BSD, numpy and scipy BSD-3-Clause, pytest MIT) | Runs and tests |
| Site build tools | website/package-lock.json | vite 7, typescript 5.9 | MIT (vite), Apache-2.0 (typescript) | Site build only, not shipped in dist/ |
| Our code and text | this repository | n/a | MIT (LICENSE) | Everything not listed above |

The MNIST files are not shipped in this repository; fetch them and check the sha256 values before running.
