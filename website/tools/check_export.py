"""Check a seed comparison exported from the site against the shipped data.json.

Usage: python3 website/tools/check_export.py <export.json> [data.json]
Recomputes each seed's arm means and gap from its 10 per-network accuracies and checks provenance.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DATA = os.path.join(HERE, "..", "dist", "data.json")


def fail(msg):
    print("FAIL", msg)
    sys.exit(1)


def main():
    if len(sys.argv) < 2:
        fail("usage: check_export.py <export.json> [data.json]")
    exp = json.load(open(sys.argv[1]))
    data = json.load(open(sys.argv[2] if len(sys.argv) > 2 else DEFAULT_DATA))
    if exp.get("schema") != 1 or exp.get("kind") != "seed-comparison":
        fail("not a seed comparison export")
    if exp.get("data_sha256") != data["data_sha256"] or exp.get("package_version") != data["package_version"]:
        fail("provenance does not match data.json")
    known = {c["id"] for c in data["claims"]}
    if not exp.get("claim_ids") or not set(exp["claim_ids"]) <= known:
        fail("claim ids missing or unknown")
    by_seed = {s["seed"]: s for s in data["seeds"]}
    cases = exp.get("cases", [])
    if not 1 <= len(cases) <= 2:
        fail("expected one or two cases")
    for case in cases:
        src = by_seed.get(case.get("seed"))
        if src is None:
            fail(f"seed {case.get('seed')} not in data.json")
        for arm in ("fresh", "fixed"):
            accs = case[arm]["acc"]
            if accs != src["arms"][arm]["acc"]:
                fail(f"seed {case['seed']} {arm} accuracies differ from data.json")
            mean = sum(accs) / len(accs)
            if abs(mean - case[arm]["mean_acc"]) > 1e-6 or abs(mean - src["arms"][arm]["mean_acc"]) > 1e-6:
                fail(f"seed {case['seed']} {arm} mean does not follow from its accuracies")
        d = case["fresh"]["mean_acc"] - case["fixed"]["mean_acc"]
        if abs(d - case["d"]) > 1e-6 or abs(d - src["d"]) > 1e-6:
            fail(f"seed {case['seed']} gap does not follow from the arm means")
    print(f"PASS export: {len(cases)} case(s), provenance matches data.json")


if __name__ == "__main__":
    main()
