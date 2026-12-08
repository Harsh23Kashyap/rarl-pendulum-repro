"""Train one (mode, seed) policy, evaluate it on the mass grid and write one JSON record (write-once)."""
import json
import os
import sys
import time

import torch

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.expanduser("../../toolkit"))
import rarl  # noqa: E402
from prt.integrity import open_new  # noqa: E402

MASSES = [1, 4, 8, 12, 16, 20, 24, 32]
HEAVY = [12, 16, 20, 24, 32]
ITERS, STEPS, FORCE_BOUND, EVAL_EPISODES, EVAL_SEED, PROFILE_STEPS = 40, 2048, 2.0, 2, 123, 4000


def run(mode, seed, out_path):
    torch.set_num_threads(1)
    t = time.time()
    pro, adv = rarl.train(mode, seed, ITERS, STEPS, FORCE_BOUND, return_adversary=True)
    curve = rarl.evaluate(pro, MASSES, EVAL_EPISODES, EVAL_SEED)
    profile = rarl.force_profile(pro, adv, mode, FORCE_BOUND, PROFILE_STEPS, EVAL_SEED) if mode in ("rarl", "random") else None
    rec = {"mode": mode, "seed": seed, "curve": curve, "heavy_score": rarl.robust_score(curve, HEAVY),
           "default_mass_return": curve["1"], "force_profile": profile, "seconds": round(time.time() - t, 1)}
    with open_new(out_path) as f:
        json.dump(rec, f, indent=1)
    return rec


if __name__ == "__main__":
    print(json.dumps(run(sys.argv[1], int(sys.argv[2]), sys.argv[3])))
