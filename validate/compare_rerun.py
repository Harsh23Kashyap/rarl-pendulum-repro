"""Compare results/extension-rerun against results/extension-a1 by the PROTOCOL.md rerun rule:
per-policy heavy scores within 50 return points and the sign of the primary contrast (RARL minus random) unchanged.
Also reports exact equality of every curve. Timings are excluded. Standard library only.

Usage: python3 validate/compare_rerun.py [original] [rerun]
"""
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HEAVY = ["12", "16", "20", "24", "32"]
TOL = 50.0


def rows(run):
    with open(os.path.join(PKG, "results", run, "summary.json")) as f:
        s = json.load(f)
    return s, {(r["mode"], r["seed"]): r for r in s.get("rows", [])}


def primary(by):
    d = [sum(by[("rarl", s)]["curve"][m] - by[("random", s)]["curve"][m] for m in HEAVY) / 5
         for s in range(100, 106) if ("rarl", s) in by and ("random", s) in by]
    return sum(d) / len(d) if d else None, len(d)


def main():
    orig, new = (sys.argv[1], sys.argv[2]) if len(sys.argv) > 2 else ("extension-a1", "extension-rerun")
    so, a = rows(orig)
    sn, b = rows(new)
    diffs, exact = [], 0
    for k in sorted(a):
        if k not in b:
            diffs.append({"policy": f"{k[0]}-{k[1]}", "issue": "missing in rerun"})
            continue
        ha, hb = a[k]["heavy_score"], b[k]["heavy_score"]
        if a[k]["curve"] == b[k]["curve"] and a[k]["force_profile"] == b[k]["force_profile"]:
            exact += 1
        if abs(ha - hb) > TOL:
            diffs.append({"policy": f"{k[0]}-{k[1]}", "original": ha, "rerun": hb})
    pre_same = [p["curve"] for p in so.get("precheck", [])] == [p["curve"] for p in sn.get("precheck", [])]
    pa, na = primary(a)
    pb, nb = primary(b)
    sign_same = pa is not None and pb is not None and (pa > 0) == (pb > 0) and (pa < 0) == (pb < 0)
    if not sign_same:
        diffs.append({"field": "primary contrast sign", "original": pa, "rerun": pb})
    matched = not diffs and len(b) == len(a) == 18 and na == nb == 6
    result = {
        "label": "clean rerun",
        "environment": "same locked environment/.venv (uv.lock), no new build; children run with "
                       "PYTHONDONTWRITEBYTECODE=1, an empty PYTHONPYCACHEPREFIX and PYTHONNOUSERSITE=1",
        "commands": ["cd ../../toolkit && python3 -m prt heavy -- "
                     "./environment/.venv/bin/python -B "
                     "./scripts/rerun_clean.py " + new,
                     f"python3 -B validate/compare_rerun.py {orig} {new}"],
        "original_dir": f"results/{orig}", "rerun_dir": f"results/{new}",
        "compared": ["rows[*].heavy_score", "rows[*].curve", "rows[*].force_profile", "precheck[*].curve",
                     "primary contrast sign (RARL minus random)"],
        "excluded_fields": ["rows[*].seconds", "precheck[*].seconds", "receipts seconds"],
        "tolerances": {"rows[*].heavy_score": f"absolute {TOL}", "primary contrast": "same sign",
                       "curves": "reported, exact match not required by PROTOCOL.md"},
        "matched": matched,
        "differences": diffs,
        "detail": {"policies_compared": f"{len(b)} of {len(a)}", "exact_curve_and_profile_matches": f"{exact} of {len(a)}",
                   "precheck_curves_identical": pre_same,
                   "primary_mean_original": round(pa, 2) if pa is not None else None,
                   "primary_mean_rerun": round(pb, 2) if pb is not None else None},
    }
    res = os.path.join(PKG, "results")
    result["earlier_attempts"] = [
        {"dir": f"results/{d}", "records": len(os.listdir(os.path.join(res, d, "records"))),
         "has_summary": os.path.exists(os.path.join(res, d, "summary.json"))}
        for d in sorted(os.listdir(res))
        if d.startswith("extension-rerun") and d != new and os.path.isdir(os.path.join(res, d, "records"))]
    with open(os.path.join(res, "rerun.json"), "x") as f:
        json.dump(result, f, indent=1)
    print(json.dumps({"matched": matched, "differences": diffs, "detail": result["detail"]}, indent=1))
    return 0 if matched else 1


if __name__ == "__main__":
    sys.exit(main())
