"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    analysis = json.load(open(os.path.join(PKG, "results", "extension-a1-analysis.json")))
    if data.get("pair_diffs") != analysis["primary"]["diffs"]:
        problems.append("pair_diffs differ from the analysis")
    by_key = {(p["mode"], p["seed"]): p for p in analysis["per_policy"]}
    if len(data.get("policies", [])) != len(by_key):
        problems.append("policy count differs")
    for p in data.get("policies", []):
        rec = json.load(open(os.path.join(PKG, "results", "extension-a1", "records", f"{p['mode']}-{p['seed']}.json")))
        src = by_key.get((p["mode"], p["seed"]))
        if not src or src["heavy_score"] != p["heavy_score"] or src["force_profile"] != p["force_profile"] or rec["curve"] != p["curve"]:
            problems.append(f"policy {p['mode']}-{p['seed']} differs from results")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
