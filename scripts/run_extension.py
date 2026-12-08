"""Sealed extension run: fresh versus fixed embedding network, paired by seed.

Refuses to start unless results/freeze.json matches every sealed file, and refuses to
overwrite any per-seed result. Settings are fixed by PROTOCOL.md; there are no flags that
change the design.
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
TOOLKIT = os.path.join(os.path.dirname(os.path.dirname(PKG)), "toolkit")
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, TOOLKIT)
import dm_core as d  # noqa: E402
from prt import integrity  # noqa: E402

COHORT_SEEDS = list(range(100, 108))
ITERATIONS = 200
BATCH_REAL = 64
NUM_EVAL = 5
EPOCHS = 300
PROBE_SEEDS = [900_001 + k for k in range(5)]
TEST_SLICE = slice(2000, 10000)
OUT = os.path.join(PKG, "results", "extension")


def check_seal(pkg=PKG):
    if not os.path.exists(os.path.join(pkg, "results", "freeze.json")):
        return ["no seal: results/freeze.json missing"]
    return integrity.check_seal(pkg)


def run_seed(seed, data, out_dir=OUT, iterations=ITERATIONS, num_eval=NUM_EVAL, epochs=EPOCHS,
             batch_real=BATCH_REAL):
    path = os.path.join(out_dir, f"seed{seed}.json")
    if os.path.exists(path):
        raise FileExistsError(f"refusing to overwrite {path}")
    xt, yt, xs, ys = data
    eval_seeds = [10_000 * (seed + 1) + k for k in range(num_eval)]
    rec = {"seed": seed, "iterations": iterations, "batch_real": batch_real, "num_eval": num_eval,
           "epochs": epochs, "eval_net_seeds": eval_seeds, "probe_seeds": PROBE_SEEDS, "arms": {}}
    for arm in ("fresh", "fixed"):
        t0 = time.time()
        log = []
        syn0, syn, labels, idx = d.condense(xt, yt, 1, iterations, batch_real, seed, arm, log.append)
        rec["init_train_indices"] = idx
        rec["arms"][arm] = {
            "acc": [d.evaluate(syn, labels, xs, ys, s, epochs) for s in eval_seeds],
            "heldout_mmd": d.heldout_mmd(xt, yt, syn, 1, PROBE_SEEDS, batch_real, seed + 7),
            "final_train_loss": log[-1]["loss"] if log else None,
            "condense_log": log, "seconds": round(time.time() - t0, 1),
        }
    with integrity.open_new(path) as f:
        json.dump(rec, f, indent=1)
    return rec


def main():
    problems = check_seal()
    if problems:
        sys.exit("seal check failed: " + "; ".join(problems))
    os.makedirs(OUT, exist_ok=True)
    xt, yt, xs, ys = d.load_mnist(os.path.join(PKG, "data", "MNIST", "raw"))
    data = (xt, yt, xs[TEST_SLICE], ys[TEST_SLICE])
    progress = os.path.join(OUT, "progress.jsonl")
    for seed in COHORT_SEEDS:
        if os.path.exists(os.path.join(OUT, f"seed{seed}.json")):
            sys.exit(f"seed {seed} already has a result; start a new run directory under an amendment")
        rec = run_seed(seed, data)
        integrity.append_progress(progress, {"seed": seed, "fresh": rec["arms"]["fresh"]["acc"],
                                             "fixed": rec["arms"]["fixed"]["acc"]})


if __name__ == "__main__":
    main()
