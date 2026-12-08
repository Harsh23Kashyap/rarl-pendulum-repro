"""AMENDMENT-1 runner: the sealed run_extension.py with /usr/sbin:/sbin added to the child PATH (MuJoCo calls sysctl). Checks the seal; never overwrites."""
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.expanduser("../../toolkit"))
from prt.integrity import append_progress, check_seal, open_new, run_with_receipt  # noqa: E402

MODES = ("baseline", "random", "rarl")
COHORT = list(range(100, 106))
PRECHECK_SEEDS = (0, 1)
PRECHECK_FLOOR = 900.0
PY = os.path.join(PKG, "environment", ".venv", "bin", "python")


def main(run_name):
    changed = check_seal(PKG)
    if changed:
        sys.exit(f"seal check failed: {changed}")
    out = os.path.join(PKG, "results", run_name)
    if os.path.exists(out):
        sys.exit(f"results/{run_name} exists; refusing to overwrite")
    os.makedirs(os.path.join(out, "receipts"))
    os.makedirs(os.path.join(out, "records"))
    progress = os.path.join(out, "progress.jsonl")
    env = {"PATH": "/usr/bin:/bin:/usr/sbin:/sbin", "HOME": os.environ.get("HOME", "/tmp")}

    def train(mode, seed, sub):
        rec_path = os.path.join(out, sub, f"{mode}-{seed}.json")
        receipt = run_with_receipt([PY, os.path.join(PKG, "scripts", "train_one.py"), mode, str(seed), rec_path],
                                   os.path.join(out, "receipts", f"{sub}-{mode}-{seed}.json.gz"), cwd=PKG,
                                   timeout=1800, env=env)
        ok = receipt["returncode"] == 0 and os.path.exists(rec_path)
        append_progress(progress, {"stage": sub, "mode": mode, "seed": seed, "ok": ok, "seconds": receipt["seconds"]})
        if not ok:
            return None
        with open(rec_path) as f:
            return json.load(f)

    os.makedirs(os.path.join(out, "precheck"))
    pre = [train("rarl", s, "precheck") for s in PRECHECK_SEEDS]
    if any(r is None or r["default_mass_return"] < PRECHECK_FLOOR for r in pre):
        with open_new(os.path.join(out, "summary.json")) as f:
            json.dump({"stopped": "RARL precheck below floor on development seeds", "precheck": pre}, f, indent=1)
        sys.exit("RARL precheck failed; extension not run")
    rows = []
    for seed in COHORT:
        for mode in MODES:
            rec = train(mode, seed, "records")
            if rec is not None:
                rows.append(rec)
    with open_new(os.path.join(out, "summary.json")) as f:
        json.dump({"cohort": COHORT, "modes": MODES, "precheck": pre, "rows": rows}, f, indent=1)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "extension-a1")
