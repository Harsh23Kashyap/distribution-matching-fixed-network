"""Compare the clean rerun (results/rerun/seed<S>.json) with the sealed run of the same seed.

Rules from PROTOCOL.md "Rerun tolerance": every accuracy within 0.5 points and the seed's
d within 0.5 points. Other numeric fields are compared exactly and reported. Timings are
excluded. Writes results/rerun.json and refuses to overwrite it.
"""
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEED = int(sys.argv[1]) if len(sys.argv) > 1 else 100
OUT = os.path.join(PKG, "results", "rerun.json")
ACC_TOL = 0.5
D_TOL = 0.5


def load(path):
    with open(os.path.join(PKG, path)) as f:
        return json.load(f)


def main():
    if os.path.exists(OUT):
        sys.exit(f"refusing to overwrite {OUT}")
    a_path, b_path = f"results/extension/seed{SEED}.json", f"results/rerun/seed{SEED}.json"
    a, b = load(a_path), load(b_path)
    diffs, compared = [], []

    def exact(path, x, y):
        compared.append(path)
        if x != y:
            diffs.append({"field": path, "original": x, "rerun": y, "rule": "exact"})

    for key in ("seed", "iterations", "batch_real", "num_eval", "epochs", "eval_net_seeds",
                "probe_seeds", "init_train_indices"):
        exact(key, a.get(key), b.get(key))
    means = {}
    for arm in ("fresh", "fixed"):
        fa, fb = a["arms"][arm], b["arms"][arm]
        for i, (x, y) in enumerate(zip(fa["acc"], fb["acc"])):
            p = f"arms.{arm}.acc[{i}]"
            compared.append(p)
            if abs(x - y) * 100 > ACC_TOL:
                diffs.append({"field": p, "original": x, "rerun": y, "rule": f"within {ACC_TOL} points"})
        exact(f"arms.{arm}.acc (bit-exact)", fa["acc"], fb["acc"])
        exact(f"arms.{arm}.heldout_mmd", fa["heldout_mmd"], fb["heldout_mmd"])
        exact(f"arms.{arm}.final_train_loss", fa["final_train_loss"], fb["final_train_loss"])
        exact(f"arms.{arm}.condense_log[].loss", [e["loss"] for e in fa["condense_log"]],
              [e["loss"] for e in fb["condense_log"]])
        means[arm] = (sum(fa["acc"]) / len(fa["acc"]) * 100, sum(fb["acc"]) / len(fb["acc"]) * 100)
    d_a = means["fresh"][0] - means["fixed"][0]
    d_b = means["fresh"][1] - means["fixed"][1]
    compared.append("d (fresh minus fixed, points)")
    tolerance_diffs = [x for x in diffs if x["rule"] != "exact"]
    if abs(d_a - d_b) > D_TOL:
        tolerance_diffs.append({"field": "d", "original": d_a, "rerun": d_b, "rule": f"within {D_TOL} points"})
    exact_diffs = [x for x in diffs if x["rule"] == "exact"]
    rec = {
        "label": "clean rerun",
        "environment": ("same locked environment (environment/.venv from uv.lock, no rebuild), "
                        "python -B with PYTHONDONTWRITEBYTECODE=1, __pycache__ removed before the run, "
                        "TORCH_HOME and XDG_CACHE_HOME pointed at an empty temp directory"),
        "commands": [
            "cd ../../toolkit && python3 -m prt heavy -- /usr/bin/env "
            "PYTHONDONTWRITEBYTECODE=1 PYTHONNOUSERSITE=1 TORCH_HOME=/tmp/study250-rerun-nocache "
            "XDG_CACHE_HOME=/tmp/study250-rerun-nocache "
            "./environment/.venv/bin/python -B "
            "-W ignore ./scripts/rerun_seed.py "
            f"{SEED}",
            f"python3 -B validate/compare_rerun.py {SEED}",
        ],
        "scope": (f"cohort seed {SEED} of 8, both arms (fresh = method and control, fixed = extension), "
                  "as PROTOCOL.md Rerun tolerance specifies one cohort seed; the other 7 seeds were not rerun"),
        "original": a_path, "rerun": b_path,
        "compared": compared,
        "excluded_fields": ["arms.*.seconds", "arms.*.condense_log[].seconds"],
        "tolerances": {"accuracy_points": ACC_TOL, "d_points": D_TOL, "other_fields": "exact, reported"},
        "d_original": d_a, "d_rerun": d_b,
        "matched": not tolerance_diffs,
        "bit_exact": not exact_diffs and not tolerance_diffs,
        "differences": tolerance_diffs,
        "exact_differences_within_tolerance": exact_diffs,
    }
    with open(OUT, "x") as f:
        json.dump(rec, f, indent=1)
    print("matched" if rec["matched"] else "NOT matched", "bit_exact" if rec["bit_exact"] else "not bit-exact",
          f"d {d_a:.4f} vs {d_b:.4f}", f"{len(tolerance_diffs)} tolerance diffs, {len(exact_diffs)} exact diffs")


if __name__ == "__main__":
    main()
