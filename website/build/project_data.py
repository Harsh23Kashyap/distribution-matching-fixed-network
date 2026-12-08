"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
SEEDS = range(100, 108)


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def load(rel):
    with open(os.path.join(PKG, rel)) as f:
        return json.load(f)


def seed_case(seed, summary_row):
    raw = load(f"results/extension/seed{seed}.json")
    arms = {}
    for arm in ("fresh", "fixed"):
        a = raw["arms"][arm]
        arms[arm] = {
            "acc": [round(x * 100, 4) for x in a["acc"]],
            "mean_acc": summary_row[f"{arm}_mean_acc"],
            "heldout_distance": a["heldout_mmd"],
            "final_loss": a["final_train_loss"],
            "loss_log": [{"it": p["it"], "loss": p["loss"]} for p in a["condense_log"]],
        }
    return {
        "seed": seed,
        "d": summary_row["d"],
        "h": summary_row["h"],
        "iterations": raw["iterations"],
        "eval_nets": raw["num_eval"],
        "arms": arms,
        "source": f"results/extension/seed{seed}.json",
    }


def build():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = load(os.path.join("results", name))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = load("claims.json")["claims"]
    summary = load("results/extension-summary.json")
    rows = {r["seed"]: r for r in summary["per_seed"]}
    data = {
        "schema": 1,
        "package_version": "1.0.0",
        "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims],
        "primary": {k: summary["primary"][k] for k in ("n", "mean", "ci95", "seeds_d_positive", "target", "verdict")},
        "margin": 2.5,
        "control_fresh_mean_acc": summary["control_fresh_mean_acc"],
        "fixed_mean_acc": summary["fixed_mean_acc"],
        "mechanism": {k: summary["mechanism"][k] for k in ("n", "mean", "ci95")},
        "seeds": [seed_case(s, rows[s]) for s in SEEDS],
        "evidence_claims": ["C1", "C2", "C4", "C5", "C6"],
    }
    return data


def main():
    data = build()
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
