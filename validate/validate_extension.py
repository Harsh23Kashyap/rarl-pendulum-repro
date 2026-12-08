"""Independent validator for results/extension-a1 (standard library only; imports nothing from src/ or scripts/).

Recomputes from raw outputs and PROTOCOL.md:
- heavy score = mean undisturbed return over mass multipliers 12, 16, 20, 24, 32 (PROTOCOL.md, Primary endpoint)
- primary contrast = RARL minus random, paired by seed, mean with two-sided 95% t interval, df 5
- verdict rules: tie margin 100, discordant-pair floor 5 of 6, underpowered SD above 58.3
Cross-checks summary rows against records/ and the gzip receipts, checks cohort and precheck splits, and hashes.
Then plants corruptions and requires that each one is rejected.

Usage: python3 validate/validate_extension.py [run_name] [output_json]
"""
import copy
import gzip
import hashlib
import json
import math
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MASSES = ["1", "4", "8", "12", "16", "20", "24", "32"]
HEAVY = ["12", "16", "20", "24", "32"]
MODES = ["baseline", "random", "rarl"]
COHORT = [100, 101, 102, 103, 104, 105]
PRECHECK_SEEDS = [0, 1]
T_975_DF5 = 2.571  # value written in PROTOCOL.md
CI_TOL = 0.05  # reported intervals were built from 2-dp mean and SD
MARGIN = 100.0
SD_UNDERPOWERED = 58.3
PRECHECK_FLOOR = 900.0


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 16), b""):
            h.update(block)
    return h.hexdigest()


def load(run):
    base = os.path.join(PKG, "results", run)
    with open(os.path.join(base, "summary.json")) as f:
        summary = json.load(f)
    records, receipts = {}, {}
    for name in sorted(os.listdir(os.path.join(base, "records"))):
        with open(os.path.join(base, "records", name)) as f:
            records[name[:-5]] = json.load(f)
    for name in sorted(os.listdir(os.path.join(base, "receipts"))):
        with gzip.open(os.path.join(base, "receipts", name)) as f:
            receipts[name[:-8]] = json.load(f)
    return summary, records, receipts


def paired(rows, a, b):
    by = {(r["mode"], r["seed"]): r for r in rows}
    diffs = {}
    for s in COHORT:
        if (a, s) in by and (b, s) in by:
            diffs[s] = heavy(by[(a, s)]["curve"]) - heavy(by[(b, s)]["curve"])
    n = len(diffs)
    vals = list(diffs.values())
    mean = sum(vals) / n if n else float("nan")
    sd = math.sqrt(sum((v - mean) ** 2 for v in vals) / (n - 1)) if n > 1 else float("nan")
    hw = T_975_DF5 * sd / math.sqrt(n) if n > 1 else float("nan")
    return {"pairs": n, "diffs": diffs, "mean": mean, "sd": sd, "ci95": [mean - hw, mean + hw],
            "half_width": hw, "positive": sum(v > 0 for v in vals)}


def heavy(curve):
    return sum(curve[m] for m in HEAVY) / len(HEAVY)


def verdict(p):
    lo, hi = p["ci95"]
    if p["pairs"] < 6:
        return "inconclusive"
    if lo > 0 and p["mean"] > MARGIN and p["positive"] >= 5:
        return "target met"
    if -MARGIN <= lo and hi <= MARGIN:
        return "tie"
    if lo > 0 or hi < 0:
        return "directional" if (p["positive"] >= 5 or p["positive"] <= 1) else "inconclusive"
    return "inconclusive"


def check_all(summary, records, receipts, analysis, freeze):
    checks = []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    rows = summary.get("rows", [])
    keys = [(r["mode"], r["seed"]) for r in rows]
    expected = [(m, s) for s in COHORT for m in MODES]
    add("cohort membership is seeds 100 to 105 x 3 modes, 18 rows", sorted(keys) == sorted(expected)
        and len(keys) == 18 and summary.get("cohort") == COHORT, f"{len(keys)} rows")
    add("row order matches runner order (seed, then baseline, random, rarl)", keys == expected)
    pre_seeds = [p["seed"] for p in summary.get("precheck", [])]
    add("precheck uses development seeds 0 and 1 only, disjoint from cohort",
        pre_seeds == PRECHECK_SEEDS and not set(pre_seeds) & set(COHORT), str(pre_seeds))
    add("precheck RARL reaches the 900 floor at x1",
        all(p["mode"] == "rarl" and p["curve"]["1"] >= PRECHECK_FLOOR for p in summary.get("precheck", [])))

    bad_curve, bad_heavy, bad_default, bad_record, bad_receipt = [], [], [], [], []
    for sub, items in (("records", rows), ("precheck", summary.get("precheck", []))):
        for r in items:
            tag = f"{r['mode']}-{r['seed']}"
            c = r["curve"]
            if list(c.keys()) != MASSES or not all(0.0 <= v <= 1000.0 for v in c.values()):
                bad_curve.append(tag)
            if abs(round(heavy(c), 1) - r["heavy_score"]) > 0.051:
                bad_heavy.append(tag)
            if r["default_mass_return"] != c["1"]:
                bad_default.append(tag)
            if sub == "records" and records.get(tag) != r:
                bad_record.append(tag)
            rc = receipts.get(f"{sub}-{tag}")
            ok = (rc is not None and rc["returncode"] == 0 and not rc["timed_out"]
                  and rc["cmd"][-3:-1] == [r["mode"], str(r["seed"])]
                  and json.loads(rc["stdout"].strip().splitlines()[-1]) == r)
            if not ok:
                bad_receipt.append(tag)
    add("every curve has the 8 masses in order, values in [0, 1000]", not bad_curve, str(bad_curve))
    add("heavy_score equals mean over x12..x32 (1 dp)", not bad_heavy, str(bad_heavy))
    add("default_mass_return equals curve x1", not bad_default, str(bad_default))
    add("summary rows identical to records/*.json", not bad_record and len(records) == 18, str(bad_record))
    add("each row matches its receipt: exit 0, mode and seed in cmd, stdout equals row", not bad_receipt,
        str(bad_receipt))

    prim = paired(rows, "rarl", "random")
    a = analysis["primary"]
    same = (prim["pairs"] == a["pairs"] and prim["positive"] == a["positive"]
            and all(abs(prim["diffs"].get(int(k), 1e9) - v) <= 0.051 for k, v in a["diffs"].items())
            and abs(prim["mean"] - a["mean"]) <= 0.01 and abs(prim["sd"] - a["sd"]) <= 0.01
            and all(abs(x - y) <= CI_TOL for x, y in zip(prim["ci95"], a["ci95"])))
    add("primary RARL minus random recomputed equals analysis file", same,
        f"mean {prim['mean']:.2f}, sd {prim['sd']:.2f}, ci [{prim['ci95'][0]:.2f}, {prim['ci95'][1]:.2f}], "
        f"{prim['positive']} of {prim['pairs']} positive")
    v = verdict(prim)
    add("verdict label recomputed from protocol rules", analysis["verdict"].startswith(v), v)
    add("underpowered flag (SD above 58.3)", (prim["sd"] > SD_UNDERPOWERED) == analysis["underpowered"])
    for key, (x, y) in (("ordering_rarl_minus_baseline", ("rarl", "baseline")),
                        ("random_minus_baseline", ("random", "baseline"))):
        p = paired(rows, x, y)
        q = analysis[key]
        add(f"{key} recomputed", abs(p["mean"] - q["mean"]) <= 0.01 and p["positive"] == q["positive"]
            and all(abs(i - j) <= CI_TOL for i, j in zip(p["ci95"], q["ci95"])),
            f"mean {p['mean']:.2f}, ci [{p['ci95'][0]:.2f}, {p['ci95'][1]:.2f}], interval tolerance {CI_TOL}")

    learned = sum(r["curve"]["1"] == 1000.0 for r in rows)
    add("count: policies at 1000 at x1", learned == 18, f"{learned} of {len(rows)}")
    disturbed = [r for r in rows if r["mode"] != "baseline"]
    null_ratio = sum(r["force_profile"]["ratio"] is None for r in disturbed)
    add("count: disturbed policies with undefined force ratio", null_ratio == 11, f"{null_ratio} of {len(disturbed)}")
    add("baseline rows have no force profile", all(r["force_profile"] is None for r in rows if r["mode"] == "baseline"))
    add("force profile totals 4000 steps", all(r["force_profile"]["n_high"] + r["force_profile"]["n_low"] == 4000
                                              for r in disturbed))
    hs = [r["heavy_score"] for r in rows]
    add("count: heavy score range", (min(hs), max(hs)) == (16.5, 242.9), f"{min(hs)} to {max(hs)}")

    stale = [rel for rel, d in freeze["files"].items() if sha256(os.path.join(PKG, rel)) != d]
    add("sealed files unchanged (results/freeze.json sha256)", not stale, str(stale))
    return checks, prim


def main():
    run = sys.argv[1] if len(sys.argv) > 1 else "extension-a1"
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(PKG, "results", f"{run}-validation.json")
    summary, records, receipts = load(run)
    analysis_path = os.path.join(PKG, "results", f"{run}-analysis.json")
    with open(analysis_path) as f:
        analysis = json.load(f)
    with open(os.path.join(PKG, "results", "freeze.json")) as f:
        freeze = json.load(f)
    checks, prim = check_all(summary, records, receipts, analysis, freeze)

    def rejected(mutate):
        s, r, a = copy.deepcopy(summary), copy.deepcopy(records), copy.deepcopy(analysis)
        mutate(s, r, a)
        c, _ = check_all(s, r, receipts, a, freeze)
        return not all(x["ok"] for x in c)

    def reorder(s, r, a):
        s["rows"][0], s["rows"][1] = s["rows"][1], s["rows"][0]

    def score_change(s, r, a):
        row = next(x for x in s["rows"] if x["mode"] == "rarl" and x["seed"] == 104)
        row["curve"]["12"] += 300.0
        row["heavy_score"] = round(heavy(row["curve"]), 1)
        r["rarl-104"] = row

    def membership(s, r, a):
        s["rows"] = [x for x in s["rows"] if x["seed"] != 105]

    def label_flip(s, r, a):
        for x in s["rows"]:
            if x["seed"] == 101 and x["mode"] in ("rarl", "random"):
                x["mode"] = "random" if x["mode"] == "rarl" else "rarl"

    def analysis_mean(s, r, a):
        a["primary"]["mean"] = 120.0

    corruption_tests = [{"name": n, "rejected": rejected(fn)} for n, fn in (
        ("reorder: swap first two summary rows", reorder),
        ("score change: rarl seed 104 x12 return +300, heavy score and record rewritten to match", score_change),
        ("membership change: drop seed 105 from the cohort", membership),
        ("label flip: swap rarl and random labels for seed 101", label_flip),
        ("analysis edit: primary mean set to 120", analysis_mean))]

    inputs = [os.path.join("results", run, "summary.json"), os.path.join("results", f"{run}-analysis.json"),
              "results/freeze.json"]
    inputs += [os.path.join("results", run, "records", n) for n in sorted(os.listdir(os.path.join(PKG, "results", run, "records")))]
    inputs += [os.path.join("results", run, "receipts", n) for n in sorted(os.listdir(os.path.join(PKG, "results", run, "receipts")))]
    passed = all(c["ok"] for c in checks) and all(t["rejected"] for t in corruption_tests)
    result = {"validator": "validate/validate_extension.py",
              "inputs": {p: sha256(os.path.join(PKG, p)) for p in inputs},
              "passed": passed, "checks": checks, "corruption_tests": corruption_tests,
              "recomputed": {"primary_endpoint": round(prim["mean"], 2), "primary_sd": round(prim["sd"], 2),
                             "primary_ci95": [round(x, 2) for x in prim["ci95"]],
                             "primary_positive": f"{prim['positive']} of {prim['pairs']}",
                             "verdict": verdict(prim)}}
    with open(out, "x") as f:
        json.dump(result, f, indent=1)
    print(json.dumps({"passed": passed, "failed_checks": [c["name"] for c in checks if not c["ok"]],
                      "corruptions_not_rejected": [t["name"] for t in corruption_tests if not t["rejected"]],
                      "recomputed": result["recomputed"]}, indent=1))
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
