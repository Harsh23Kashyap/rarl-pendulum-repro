"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def policies():
    """One entry per cohort policy, from the validated run records."""
    analysis = json.load(open(os.path.join(PKG, "results", "extension-a1-analysis.json")))
    out = []
    for p in analysis["per_policy"]:
        rec = json.load(open(os.path.join(PKG, "results", "extension-a1", "records", f"{p['mode']}-{p['seed']}.json")))
        assert rec["heavy_score"] == p["heavy_score"]
        out.append({"mode": p["mode"], "seed": p["seed"], "heavy_score": p["heavy_score"], "curve": rec["curve"], "force_profile": p["force_profile"]})
    return out


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "label", "display_values")} for c in claims]}
    data["policies"] = policies()
    analysis = json.load(open(os.path.join(PKG, "results", "extension-a1-analysis.json")))
    data["pair_diffs"] = analysis["primary"]["diffs"]
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
