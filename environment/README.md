# Environment

CPU only. Tested on macOS 26 (arm64) with uv 0.11.31 and CPython 3.12.13.

```
cd environment
uv sync --python 3.12          # installs from uv.lock: torch 2.5.1, torchvision 0.20.1, numpy 1.26.4, scipy 1.13.1, pytest 8.3.3
cd ..
environment/.venv/bin/python -m pytest -q -W ignore tests
```

Data: the four MNIST files (`train-images-idx3-ubyte.gz`, `train-labels-idx1-ubyte.gz`, `t10k-images-idx3-ubyte.gz`, `t10k-labels-idx1-ubyte.gz`) go in `data/MNIST/raw/`. Their sha256 values are in FEASIBILITY.md; check them before running. They are read directly with numpy, so torchvision never downloads anything.

The upstream code (https://github.com/VICO-UoE/DatasetCondensation at 53f63a672eab9ade02aabe6432706ef56f317d64, MIT) is vendored unchanged in `src/third_party/`; `src/dm_core.py` applies two torch 2.x fixes in memory.

Runs: `scripts/run_baseline.py` (development slice) and `scripts/run_extension.py` (sealed; refuses to run if any sealed file changed).
