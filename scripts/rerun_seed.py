"""Clean rerun of one cohort seed (both arms) into results/rerun/, for the PROTOCOL.md rerun tolerance."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import run_extension as r  # noqa: E402

SEED = int(sys.argv[1]) if len(sys.argv) > 1 else 100
OUT = os.path.join(r.PKG, "results", "rerun")

problems = r.check_seal()
if problems:
    sys.exit("seal check failed: " + "; ".join(problems))
os.makedirs(OUT, exist_ok=True)
xt, yt, xs, ys = r.d.load_mnist(os.path.join(r.PKG, "data", "MNIST", "raw"))
r.run_seed(SEED, (xt, yt, xs[r.TEST_SLICE], ys[r.TEST_SLICE]), out_dir=OUT)
