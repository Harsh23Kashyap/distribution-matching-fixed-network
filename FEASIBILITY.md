# Feasibility

Checked 2026-12-05 on an Apple M4 Pro (14 cores), macOS 26.7.3, CPU only.

## Tools

- uv 0.11.31, CPython 3.12.13 (managed by uv).
- Locked packages (environment/uv.lock, 33 packages, sha256 1513121f1d85eeb3aae9e6a4b37bd8b9359e657668652b110d89e507b5c69ac1): torch 2.5.1, torchvision 0.20.1, numpy 1.26.4, scipy 1.13.1, pytest 8.3.3.
- Install command used: `cd environment && uv sync --python 3.12`.
- The released requirements.txt pins torch 1.2.0, which has no wheel for this platform; torch 2.5.1 is used instead.

## Pinned inputs

- Upstream code: https://github.com/VICO-UoE/DatasetCondensation at 53f63a672eab9ade02aabe6432706ef56f317d64, MIT. Vendored unchanged: src/third_party/utils.py (sha256 3a9b65b48b0877944a4eb6ccd629719aea8ef50be395f1a9e55b473670665eb8), src/third_party/networks.py (fd213761f5edc38e84d6ef653ec60e66fee6f786ddfd406fa6c7cb2734a2dfe5), src/third_party/LICENSE (08a0d9b8ddd7591682d1da8eb3051ec82dc004747f9c4f03157b78a3567fea47).
- MNIST, from http://yann.lecun.com/exdb/mnist/ through the shared download cache, read with numpy:
  - train-images-idx3-ubyte.gz 440fcabf73cc546fa21475e81ea370265605f56be210a4024d2ca8f203523609
  - train-labels-idx1-ubyte.gz 3552534a0a558bbed6aed32b30c495cca23d567ec52cac8be1a0730e8010255c
  - t10k-images-idx3-ubyte.gz 8d422c7b0a1c1c79245a5bcf07fe86e33eeafee792b84584aec276f5a2dbc4e6
  - t10k-labels-idx1-ubyte.gz f7ae60f92e00ec6debd23a6088c31dbd2371eca3ffa0defaefb259924204aec6

## Preflight

- Imports: torch 2.5.1, torchvision 0.20.1, numpy 1.26.4 load; data loads as 60,000 training and 10,000 test images (actual local execution).
- Two torch 2.x incompatibilities found in the upstream code and handled in src/dm_core.py without editing the vendored files: the Siamese augmentation branch fails with "some elements of the input tensor and the written-to tensor refer to a single memory location", and ConvNet.embed fails on `view` for a batch of one image. Fix: clone before the 10 in-place copies, and reshape instead of view.
- Timing (actual local execution, one probe): 20 condensation iterations at 64 real images per class took 8.4 s (about 0.42 s per iteration); one 300-epoch evaluation on 10 images plus 2,000 test images took 5.7 s; a held-out embedding probe with 2 networks took 0.7 s.
- Tests: `environment/.venv/bin/python -m pytest -q -W ignore tests` gave 7 passed.

## Fit

At 200 iterations per run, one condensation is about 85 s and 5 evaluations about 30 to 45 s, so one seed of the two-arm extension is about 4 to 5 minutes. The baseline (actual local execution) took 117 and 124 s per seed for one arm with 10 evaluations while 3 other jobs shared the CPU, so the 8-seed two-arm cohort is estimated at 35 to 45 minutes, not timed; it runs one job at a time behind the shared heavy-job lock.
