"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from project_data import build  # noqa: E402

DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    shipped = json.load(open(DIST))
    expected = build()
    problems = []
    digest = shipped.pop("data_sha256", None)
    if digest != hashlib.sha256(json.dumps(shipped, sort_keys=True).encode()).hexdigest():
        problems.append("data_sha256 does not match the shipped body")
    for key in sorted(set(expected) | set(shipped)):
        if expected.get(key) != shipped.get(key):
            problems.append(f"field {key} differs from claims.json or results/")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS", f"({len(expected)} fields, {len(expected['seeds'])} seeds)")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
