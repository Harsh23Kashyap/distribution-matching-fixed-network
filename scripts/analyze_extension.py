"""Primary endpoint and mechanism check for the sealed extension run, as PROTOCOL.md defines them.

Reads results/extension/seed*.json and writes results/extension-summary.json (refuses to overwrite).
"""
import glob
import json
import math
import os
import statistics as st
import sys

from scipy import stats

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(PKG)), "toolkit"))
from prt import integrity  # noqa: E402

COHORT = list(range(100, 108))
TARGET, MARGIN = 3.0, 2.5


def t_interval(xs):
    n = len(xs)
    m = st.mean(xs)
    sd = st.stdev(xs) if n > 1 else float("nan")
    half = stats.t.ppf(0.975, n - 1) * sd / math.sqrt(n) if n > 1 else float("nan")
    return {"n": n, "mean": m, "sd": sd, "ci95": [m - half, m + half]}


def main(run_dir=os.path.join(PKG, "results", "extension"),
         out=os.path.join(PKG, "results", "extension-summary.json")):
    recs = {}
    for p in sorted(glob.glob(os.path.join(run_dir, "seed*.json"))):
        r = json.load(open(p))
        recs[r["seed"]] = r
    per_seed = []
    for s in COHORT:
        if s not in recs:
            continue
        a = recs[s]["arms"]
        fresh = 100 * st.mean(a["fresh"]["acc"])
        fixed = 100 * st.mean(a["fixed"]["acc"])
        per_seed.append({"seed": s, "fresh_mean_acc": fresh, "fixed_mean_acc": fixed, "d": fresh - fixed,
                         "fresh_net_sd": 100 * st.stdev(a["fresh"]["acc"]),
                         "fixed_net_sd": 100 * st.stdev(a["fixed"]["acc"]),
                         "h": a["fixed"]["heldout_mmd"] - a["fresh"]["heldout_mmd"],
                         "fresh_final_loss": a["fresh"]["final_train_loss"],
                         "fixed_final_loss": a["fixed"]["final_train_loss"],
                         "fresh_seconds": a["fresh"]["seconds"], "fixed_seconds": a["fixed"]["seconds"]})
    n = len(per_seed)
    d = t_interval([x["d"] for x in per_seed]) if n else None
    h = t_interval([x["h"] for x in per_seed]) if n else None
    positive = sum(1 for x in per_seed if x["d"] > 0)
    if n < len(COHORT):
        verdict = "inconclusive (fewer than 8 seeds finished)"
    elif d["mean"] >= TARGET and d["ci95"][0] > 0 and positive >= 7:
        verdict = "target met: fresh beats fixed"
    elif -MARGIN < d["ci95"][0] and d["ci95"][1] < MARGIN:
        verdict = "tie within +/-2.5 points"
    else:
        verdict = "inconclusive (target missed and tie rule not met)"
    summary = {
        "source": os.path.relpath(run_dir, PKG), "seeds_finished": n, "seeds_planned": len(COHORT),
        "primary": {"definition": "mean over seeds of fresh minus fixed mean accuracy (points), 95% t interval",
                    **(d or {}), "seeds_d_positive": positive, "target": TARGET, "verdict": verdict},
        "control_fresh_mean_acc": st.mean(x["fresh_mean_acc"] for x in per_seed) if n else None,
        "fixed_mean_acc": st.mean(x["fixed_mean_acc"] for x in per_seed) if n else None,
        "mechanism": {**(h or {}),
                      "supported": bool(h and h["n"] > 1 and h["mean"] > 0 and h["ci95"][0] > 0)},
        "per_seed": per_seed,
    }
    with integrity.open_new(out) as f:
        json.dump(summary, f, indent=1)
    print(json.dumps({k: summary[k] for k in ("seeds_finished", "primary", "control_fresh_mean_acc",
                                               "fixed_mean_acc", "mechanism")}, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:])
