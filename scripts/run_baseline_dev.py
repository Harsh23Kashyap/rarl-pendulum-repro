"""Development-slice baseline check (seeds 0 and 1). Runs before the seal; writes once into results/baseline-dev/."""
import json
import os
import sys
import time

import torch

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.expanduser("../../toolkit"))
import rarl  # noqa: E402
from prt.integrity import append_progress, open_new  # noqa: E402

MASSES = [1, 4, 8, 12, 16, 20, 24, 32]
HEAVY = [12, 16, 20, 24, 32]
OUT = os.path.join(PKG, "results", "baseline-dev")

if __name__ == "__main__":
    torch.set_num_threads(1)
    if os.path.exists(os.path.join(OUT, "curves.json")):
        sys.exit("results/baseline-dev/curves.json exists; refusing to overwrite")
    os.makedirs(OUT, exist_ok=True)
    progress = os.path.join(OUT, "progress.jsonl")
    rows = []
    for mode in ("baseline", "rarl", "random"):
        for seed in (0, 1):
            t = time.time()
            pro = rarl.train(mode, seed, 40, 2048, 10.0, log=lambda r: append_progress(progress, r))
            curve = rarl.evaluate(pro, MASSES, 2, 123)
            rows.append({"mode": mode, "seed": seed, "curve": curve, "heavy_score": rarl.robust_score(curve, HEAVY),
                         "seconds": round(time.time() - t, 1)})
            print(json.dumps(rows[-1]), flush=True)
    with open_new(os.path.join(OUT, "curves.json")) as f:
        json.dump({"masses": MASSES, "heavy": HEAVY, "force_bound": 10.0, "iters": 40, "steps": 2048, "rows": rows}, f, indent=1)
