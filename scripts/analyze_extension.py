"""Primary analysis as PROTOCOL.md defines it: paired RARL minus random heavy score, 95% t interval, seed floor. Write-once."""
import json
import math
import os
import statistics
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.expanduser("../../toolkit"))
from prt.integrity import open_new  # noqa: E402

T975 = {5: 2.571, 4: 2.776, 3: 3.182, 2: 4.303, 1: 12.706}
MARGIN, TARGET, SD_LIMIT, N_PLANNED = 100.0, 100.0, 58.3, 6


def paired(rows, a, b):
    by = {(r["mode"], r["seed"]): r["heavy_score"] for r in rows}
    seeds = sorted({r["seed"] for r in rows})
    diffs = [(s, by[(a, s)] - by[(b, s)]) for s in seeds if (a, s) in by and (b, s) in by]
    d = [x for _, x in diffs]
    out = {"pairs": len(d), "diffs": {str(s): round(x, 2) for s, x in diffs}}
    if len(d) >= 2:
        m, sd = statistics.mean(d), statistics.stdev(d)
        hw = T975[len(d) - 1] * sd / math.sqrt(len(d))
        out.update(mean=round(m, 2), sd=round(sd, 2), ci95=[round(m - hw, 2), round(m + hw, 2)], half_width=round(hw, 2),
                   positive=sum(x > 0 for x in d))
    return out


def verdict(p):
    if p["pairs"] < N_PLANNED or "ci95" not in p:
        return "inconclusive: fewer than 6 valid pairs"
    lo, hi = p["ci95"]
    if -MARGIN <= lo and hi <= MARGIN:
        return "tie: whole 95% interval inside [-100, 100]"
    if p["mean"] > TARGET and lo > 0 and p["positive"] >= 5:
        return "target met: RARL ahead of random"
    if lo > 0 and p["positive"] >= 5:
        return "RARL ahead (interval above 0) but mean difference not above the 100 target"
    if hi < 0 and (N_PLANNED - p["positive"]) >= 5:
        return "random ahead of RARL"
    return "inconclusive"


def main(run_name):
    run = os.path.join(PKG, "results", run_name)
    with open(os.path.join(run, "summary.json")) as f:
        s = json.load(f)
    if "rows" not in s:
        result = {"run": run_name, "stopped": s.get("stopped"), "primary": None, "verdict": "extension not run (precheck stop)"}
    else:
        rows = s["rows"]
        prim = paired(rows, "rarl", "random")
        result = {
            "run": run_name,
            "primary_contrast": "RARL minus random, heavy score (mean return over mass x12, 16, 20, 24, 32), paired by seed",
            "primary": prim, "verdict": verdict(prim),
            "underpowered": prim.get("sd", 0) > SD_LIMIT,
            "ordering_rarl_minus_baseline": paired(rows, "rarl", "baseline"),
            "random_minus_baseline": paired(rows, "random", "baseline"),
            "per_policy": [{k: r[k] for k in ("mode", "seed", "heavy_score", "default_mass_return", "force_profile", "seconds")}
                           for r in rows],
            "precheck_default_mass_return": [p["default_mass_return"] for p in s["precheck"]],
        }
    with open_new(os.path.join(PKG, "results", f"{run_name}-analysis.json")) as f:
        json.dump(result, f, indent=1)
    print(json.dumps({k: result[k] for k in ("verdict", "primary")}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "extension")
