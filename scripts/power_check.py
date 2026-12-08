"""Discriminating-power check on the development slice (results/baseline/seed*.json).

The independent unit is the condensation seed. For a paired comparison of two arms on the
same seed, the per-seed difference has SD at most sqrt(2) times the per-seed SD of one arm
when the arms are uncorrelated, which is the conservative case used here.
"""
import glob
import json
import math
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Z_ALPHA, Z_POWER = 1.959964, 0.841621


def main(mde=3.0):
    recs = [json.load(open(p)) for p in sorted(glob.glob(os.path.join(PKG, "results", "baseline", "seed*.json")))]
    out = {"seeds": [r["seed"] for r in recs]}
    rand = [100 * sum(r["random_init_acc"]) / len(r["random_init_acc"]) for r in recs]
    dm = [100 * sum(r["dm_acc"]) / len(r["dm_acc"]) for r in recs]
    out["random_mean_per_seed"] = rand
    out["dm_mean_per_seed"] = dm
    out["gap_per_seed"] = [b - a for a, b in zip(rand, dm)]
    within = []
    for r in recs:
        a = [100 * v for v in r["dm_acc"]]
        m = sum(a) / len(a)
        within.append(math.sqrt(sum((v - m) ** 2 for v in a) / (len(a) - 1)))
    out["dm_within_seed_sd_of_nets"] = within
    k = len(recs[0]["dm_acc"])
    m = sum(dm) / len(dm)
    between = math.sqrt(sum((v - m) ** 2 for v in dm) / (len(dm) - 1)) if len(dm) > 1 else float("nan")
    out["dm_between_seed_sd"] = between
    # per-seed mean SD: the larger of the observed between-seed SD and the SD implied by net noise alone
    sd_seed = max(between, max(within) / math.sqrt(k))
    sd_diff = math.sqrt(2) * sd_seed
    out["sd_seed_used"] = sd_seed
    out["sd_paired_diff"] = sd_diff
    out["mde_points"] = mde
    n = math.ceil(((Z_ALPHA + Z_POWER) * sd_diff / mde) ** 2) + 1
    out["n_seeds_needed_normal_approx_plus1"] = n
    out["baseline_ordering_resolved"] = all(g >= 10 for g in out["gap_per_seed"])
    json.dump(out, sys.stdout, indent=1)
    print()


if __name__ == "__main__":
    main(*(float(a) for a in sys.argv[1:]))
