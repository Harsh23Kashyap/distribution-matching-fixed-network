"""Reduced baseline on the development slice (seeds 0 and 1, first 2,000 test images).

Writes results/baseline/<seed>.json and refuses to overwrite an existing file.
"""
import argparse
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
import dm_core as d  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, nargs="+", default=[0, 1])
    ap.add_argument("--iterations", type=int, default=200)
    ap.add_argument("--batch-real", type=int, default=64)
    ap.add_argument("--num-eval", type=int, default=5)
    ap.add_argument("--epochs", type=int, default=300)
    ap.add_argument("--test-n", type=int, default=2000)
    ap.add_argument("--out", default=os.path.join(PKG, "results", "baseline"))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    xt, yt, xs, ys = d.load_mnist(os.path.join(PKG, "data", "MNIST", "raw"))
    xs, ys = xs[:a.test_n], ys[:a.test_n]
    for seed in a.seeds:
        path = os.path.join(a.out, f"seed{seed}.json")
        if os.path.exists(path):
            sys.exit(f"refusing to overwrite {path}")
        log = []
        t0 = time.time()
        syn0, syn, labels, idx = d.condense(xt, yt, 1, a.iterations, a.batch_real, seed, "fresh", log.append)
        eval_seeds = [10_000 * (seed + 1) + k for k in range(a.num_eval)]
        rec = {
            "seed": seed, "settings": vars(a), "init_train_indices": idx, "condense_log": log,
            "random_init_acc": [d.evaluate(syn0, labels, xs, ys, s, a.epochs) for s in eval_seeds],
            "dm_acc": [d.evaluate(syn, labels, xs, ys, s, a.epochs) for s in eval_seeds],
            "eval_net_seeds": eval_seeds, "seconds": round(time.time() - t0, 1),
        }
        with open(path, "x") as f:
            json.dump(rec, f, indent=1)
        print(seed, sum(rec["random_init_acc"]) / a.num_eval, sum(rec["dm_acc"]) / a.num_eval, rec["seconds"])


if __name__ == "__main__":
    main()
