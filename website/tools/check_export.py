"""Check a seed export from the bench against the site's data.json. Standard library only.

Usage: python3 website/tools/check_export.py <export.json> [data.json]
Exit 0 when the export is accepted, 1 with the reasons otherwise.
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DATA = [os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json")]
ARMS = ("rarl", "random", "baseline")


def data_hash(data):
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    return hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()


def check(export, data):
    problems = []
    if data_hash(data) != data["data_sha256"]:
        problems.append("data.json does not match its own data_sha256")
    if export.get("kind") != "rarl-pendulum-seed":
        problems.append("not a seed export")
    if export.get("data_sha256") != data["data_sha256"]:
        problems.append("export was made from different data")
    if export.get("package_version") != data["package_version"]:
        problems.append("package version differs")
    known = {c["id"] for c in data["claims"]}
    if not export.get("claim_ids") or not set(export["claim_ids"]) <= known:
        problems.append("claim ids missing or unknown")
    seed = export.get("seed")
    heavy = export.get("heavy_masses", [])
    for arm in ARMS:
        got = export.get("arms", {}).get(arm)
        src = next((p for p in data["policies"] if p["mode"] == arm and p["seed"] == seed), None)
        if got is None or src is None:
            problems.append(f"{arm}: no policy for seed {seed}")
            continue
        if got["curve"] != src["curve"] or got["heavy_score"] != src["heavy_score"] or got["force_profile"] != src["force_profile"]:
            problems.append(f"{arm}: values differ from data.json")
        recomputed = sum(got["curve"][m] for m in heavy) / len(heavy) if heavy else None
        if recomputed is None or abs(recomputed - got["heavy_score"]) > 0.05:
            problems.append(f"{arm}: heavy score {got['heavy_score']} is not the mean over {heavy}")
    arms = export.get("arms", {})
    if all(a in arms for a in ("rarl", "random")):
        diff = arms["rarl"]["heavy_score"] - arms["random"]["heavy_score"]
        if abs(diff - export.get("rarl_minus_random", float("nan"))) > 0.05:
            problems.append("rarl_minus_random does not match the two heavy scores")
        if export.get("rarl_minus_random") != data["pair_diffs"].get(str(seed)):
            problems.append("rarl_minus_random differs from the analysis")
    return problems


def main():
    export = json.load(open(sys.argv[1]))
    path = sys.argv[2] if len(sys.argv) > 2 else next(p for p in DEFAULT_DATA if os.path.exists(p))
    problems = check(export, json.load(open(path)))
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS", f"seed {export.get('seed')}")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
