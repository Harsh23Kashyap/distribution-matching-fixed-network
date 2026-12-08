"""Separately implemented validator for the sealed extension run.

Reads only raw outputs (results/extension/*.json, progress.jsonl), PROTOCOL.md rules,
the seal record and the MNIST idx files. Imports no producer module and uses only the
standard library. Writes results/extension-validation.json (refuses to overwrite).
"""
import copy
import gzip
import hashlib
import json
import math
import os
import statistics
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(PKG, "results")
RUN = os.path.join(RES, "extension")
OUT = os.path.join(RES, "extension-validation.json")

SEEDS = list(range(100, 108))
ARMS = ("fresh", "fixed")
N_TEST = 8000
NUM_EVAL = 5
ITERATIONS, BATCH_REAL, EPOCHS = 200, 64, 300
PROBES = [900001 + k for k in range(5)]
TARGET, MARGIN = 3.0, 2.5
SIGN_FLOOR = 7
# Two-sided 95 % Student t critical value for df = 7 (n = 8 seeds).
T975 = {7: 2.3646242510102993}
MNIST_SHA = {
    "train-images-idx3-ubyte.gz": "440fcabf73cc546fa21475e81ea370265605f56be210a4024d2ca8f203523609",
    "train-labels-idx1-ubyte.gz": "3552534a0a558bbed6aed32b30c495cca23d567ec52cac8be1a0730e8010255c",
    "t10k-images-idx3-ubyte.gz": "8d422c7b0a1c1c79245a5bcf07fe86e33eeafee792b84584aec276f5a2dbc4e6",
    "t10k-labels-idx1-ubyte.gz": "f7ae60f92e00ec6debd23a6088c31dbd2371eca3ffa0defaefb259924204aec6",
}
TOL = 1e-9


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def train_labels():
    with gzip.open(os.path.join(PKG, "data", "MNIST", "raw", "train-labels-idx1-ubyte.gz")) as f:
        raw = f.read()
    assert int.from_bytes(raw[:4], "big") == 2049
    return raw[8:]


def t_interval(xs):
    n = len(xs)
    m = statistics.fmean(xs)
    sd = statistics.stdev(xs)
    half = T975[n - 1] * sd / math.sqrt(n)
    return m, sd, (m - half, m + half)


def verdict(m, ci, pos):
    if m >= TARGET and ci[0] > 0 and pos >= SIGN_FLOOR:
        return "target met"
    if -MARGIN < ci[0] and ci[1] < MARGIN:
        return "tie"
    return "inconclusive"


def recompute(records):
    per = []
    for r in records:
        fr = statistics.fmean(r["arms"]["fresh"]["acc"]) * 100
        fx = statistics.fmean(r["arms"]["fixed"]["acc"]) * 100
        h = r["arms"]["fixed"]["heldout_mmd"] - r["arms"]["fresh"]["heldout_mmd"]
        per.append({"seed": r["seed"], "fresh": fr, "fixed": fx, "d": fr - fx, "h": h,
                    "fixed_lower_loss": r["arms"]["fixed"]["final_train_loss"]
                    < r["arms"]["fresh"]["final_train_loss"]})
    ds = [p["d"] for p in per]
    m, sd, ci = t_interval(ds)
    hm, hsd, hci = t_interval([p["h"] for p in per])
    pos = sum(d > 0 for d in ds)
    return {"per_seed": per, "primary_endpoint": m, "sd": sd, "ci95": list(ci),
            "seeds_d_positive": pos, "verdict": verdict(m, ci, pos),
            "control_fresh_mean_acc": statistics.fmean(p["fresh"] for p in per),
            "fixed_mean_acc": statistics.fmean(p["fixed"] for p in per),
            "mechanism_mean_h": hm, "mechanism_ci95": list(hci), "mechanism_supported": hci[0] > 0,
            "fixed_lower_loss_count": sum(p["fixed_lower_loss"] for p in per)}


def check(records, progress, summary, labels):
    """Return a list of (name, ok, detail). Pure function of its inputs so corruptions can be tested."""
    out = []

    def add(name, ok, detail=""):
        out.append({"name": name, "ok": bool(ok), "detail": detail})

    seeds = [r.get("seed") for r in records]
    add("cohort membership is seeds 100 to 107 in order, no extras", seeds == SEEDS, str(seeds))
    for r in records:
        s = r.get("seed")
        add(f"seed {s} settings match PROTOCOL.md",
            r.get("iterations") == ITERATIONS and r.get("batch_real") == BATCH_REAL
            and r.get("num_eval") == NUM_EVAL and r.get("epochs") == EPOCHS
            and r.get("probe_seeds") == PROBES
            and r.get("eval_net_seeds") == [10000 * (s + 1) + k for k in range(NUM_EVAL)])
        add(f"seed {s} has exactly the two arms", sorted(r.get("arms", {})) == sorted(ARMS))
        for arm in ARMS:
            acc = r["arms"].get(arm, {}).get("acc", [])
            counts_ok = all(abs(a * N_TEST - round(a * N_TEST)) < 1e-6 and 0 <= a <= 1 for a in acc)
            add(f"seed {s} {arm}: 5 accuracies, each a count out of 8,000",
                len(acc) == NUM_EVAL and counts_ok, str([round(a * N_TEST) for a in acc]))
        idx = r.get("init_train_indices", [])
        cls = [labels[i] for i in idx] if all(0 <= i < len(labels) for i in idx) else None
        add(f"seed {s} init images: 10 training indices, one per class 0 to 9 in order",
            len(idx) == 10 and cls == list(range(10)), str(cls))

    prog = {p["seed"]: p for p in progress}
    add("progress.jsonl lists each cohort seed once, in order",
        [p["seed"] for p in progress] == SEEDS, str([p["seed"] for p in progress]))
    for r in records:
        p = prog.get(r["seed"])
        add(f"seed {r['seed']} per-net accuracies equal progress.jsonl (order kept)",
            p is not None and all(p[a] == r["arms"][a]["acc"] for a in ARMS))

    rc = recompute(records) if seeds == SEEDS else None
    if rc is None:
        add("primary endpoint recomputed", False, "membership wrong; not recomputed")
        return out, None
    sp = summary["primary"]
    add("primary mean d matches summary", abs(rc["primary_endpoint"] - sp["mean"]) < TOL,
        f"{rc['primary_endpoint']:.6f} vs {sp['mean']:.6f}")
    add("primary sd and 95 % interval match summary",
        abs(rc["sd"] - sp["sd"]) < TOL and all(abs(a - b) < 1e-6 for a, b in zip(rc["ci95"], sp["ci95"])),
        f"{rc['ci95']} vs {sp['ci95']}")
    add("count of seeds with d > 0 matches summary", rc["seeds_d_positive"] == sp["seeds_d_positive"],
        f"{rc['seeds_d_positive']} of 8")
    add("protocol verdict is tie, matching summary",
        rc["verdict"] == "tie" and sp["verdict"].startswith("tie"), rc["verdict"])
    add("seed counts match summary", summary["seeds_finished"] == 8 and summary["seeds_planned"] == 8)
    add("control and fixed arm means match summary",
        abs(rc["control_fresh_mean_acc"] - summary["control_fresh_mean_acc"]) < TOL
        and abs(rc["fixed_mean_acc"] - summary["fixed_mean_acc"]) < TOL)
    sm = summary["mechanism"]
    add("mechanism h mean, interval and support match summary",
        abs(rc["mechanism_mean_h"] - sm["mean"]) < 1e-6
        and all(abs(a - b) < 1e-6 for a, b in zip(rc["mechanism_ci95"], sm["ci95"]))
        and rc["mechanism_supported"] == sm["supported"])
    ps = {p["seed"]: p for p in summary["per_seed"]}
    add("per-seed d and h match summary",
        all(abs(p["d"] - ps[p["seed"]]["d"]) < TOL and abs(p["h"] - ps[p["seed"]]["h"]) < 1e-6
            for p in rc["per_seed"]))
    return out, rc


def load():
    records = []
    for s in SEEDS:
        with open(os.path.join(RUN, f"seed{s}.json")) as f:
            records.append(json.load(f))
    extra = sorted(n for n in os.listdir(RUN) if n.startswith("seed") and n not in
                   {f"seed{s}.json" for s in SEEDS})
    with open(os.path.join(RUN, "progress.jsonl")) as f:
        progress = [json.loads(line) for line in f if line.strip()]
    with open(os.path.join(RES, "extension-summary.json")) as f:
        summary = json.load(f)
    return records, progress, summary, extra


def corruptions(records, progress, summary, labels):
    def rejected(recs, prog=progress):
        res, _ = check(recs, prog, summary, labels)
        return not all(c["ok"] for c in res)

    tests = []
    r = copy.deepcopy(records)
    r[0], r[1] = r[1], r[0]
    tests.append({"name": "reorder: swap the seed 100 and 101 records", "rejected": rejected(r)})
    r = copy.deepcopy(records)
    a = r[3]["arms"]["fresh"]["acc"]
    a[0], a[1] = a[1], a[0]
    tests.append({"name": "reorder: swap two per-net accuracies within seed 103 fresh",
                  "rejected": rejected(r)})
    r = copy.deepcopy(records)
    r[2]["arms"]["fixed"]["acc"][2] += 25 / N_TEST
    tests.append({"name": "score change: seed 102 fixed net 2 plus 25 correct images",
                  "rejected": rejected(r)})
    r = copy.deepcopy(records)
    r[5]["arms"]["fresh"]["heldout_mmd"] += 0.5
    tests.append({"name": "score change: seed 105 fresh held-out distance plus 0.5",
                  "rejected": rejected(r)})
    r = copy.deepcopy(records)
    r.pop(4)
    tests.append({"name": "membership change: drop seed 104", "rejected": rejected(r)})
    r = copy.deepcopy(records)
    r[7] = dict(copy.deepcopy(r[7]), seed=108)
    tests.append({"name": "membership change: relabel seed 107 as 108", "rejected": rejected(r)})
    r = copy.deepcopy(records)
    r[6]["arms"]["fresh"], r[6]["arms"]["fixed"] = r[6]["arms"]["fixed"], r[6]["arms"]["fresh"]
    tests.append({"name": "label flip: swap fresh and fixed arms for seed 106", "rejected": rejected(r)})
    r = copy.deepcopy(records)
    r[0]["init_train_indices"] = r[0]["init_train_indices"][1:] + r[0]["init_train_indices"][:1]
    tests.append({"name": "label flip: rotate seed 100 init images so classes mismatch",
                  "rejected": rejected(r)})
    return tests


def main():
    if os.path.exists(OUT):
        sys.exit(f"refusing to overwrite {OUT}")
    records, progress, summary, extra = load()
    labels = train_labels()
    checks, rc = check(records, progress, summary, labels)
    checks.append({"name": "no extra seed files in results/extension", "ok": not extra, "detail": str(extra)})

    for name, want in MNIST_SHA.items():
        got = sha(os.path.join(PKG, "data", "MNIST", "raw", name))
        checks.append({"name": f"{name} sha256 matches FEASIBILITY.md", "ok": got == want, "detail": got})
    with open(os.path.join(RES, "freeze.json")) as f:
        seal = json.load(f)
    bad = [p for p, h in seal["files"].items() if sha(os.path.join(PKG, p)) != h]
    checks.append({"name": f"all {len(seal['files'])} sealed files match results/freeze.json",
                   "ok": not bad, "detail": str(bad)})
    with gzip.open(os.path.join(RES, "receipt-extension.json.gz")) as f:
        receipt = f.read()
    checks.append({"name": "extension receipt is readable gzip", "ok": len(receipt) > 0,
                   "detail": f"{len(receipt)} bytes"})

    tests = corruptions(records, progress, summary, labels)
    inputs = {os.path.relpath(os.path.join(RUN, f"seed{s}.json"), PKG): sha(os.path.join(RUN, f"seed{s}.json"))
              for s in SEEDS}
    for p in ("results/extension/progress.jsonl", "results/extension-summary.json", "results/freeze.json"):
        inputs[p] = sha(os.path.join(PKG, p))
    passed = all(c["ok"] for c in checks) and all(t["rejected"] for t in tests)
    rec = {"validator": "validate/validate_extension.py", "label": "separately implemented local validation",
           "inputs": inputs, "passed": passed, "checks": checks, "corruption_tests": tests,
           "recomputed": {k: v for k, v in (rc or {}).items()}}
    with open(OUT, "x") as f:
        json.dump(rec, f, indent=1)
    print("passed" if passed else "FAILED", f"{sum(c['ok'] for c in checks)}/{len(checks)} checks,",
          f"{sum(t['rejected'] for t in tests)}/{len(tests)} corruptions rejected")
    if rc:
        print("primary mean d", round(rc["primary_endpoint"], 4), "ci", [round(x, 4) for x in rc["ci95"]],
              "verdict", rc["verdict"])


if __name__ == "__main__":
    main()
