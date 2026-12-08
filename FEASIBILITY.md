# Feasibility

## Tools

- Python 3.12.13 (uv-managed CPython), uv 0.11.31.
- Pinned in environment/pyproject.toml and locked in environment/uv.lock (44 packages resolved): gymnasium[mujoco] 1.2.0, mujoco 3.3.3, torch 2.7.1 (CPU wheel), numpy 2.2.6, pytest 8.4.1.
- environment/uv.lock sha256 3a862c8a4fb5f399c2f1b8af72a06616bbd8ddf7e5c922d21bb8fcb17eeb1f16.

## Install commands used

```
cd environment
uv lock --python 3.12
uv sync --python 3.12
```

Lock took 1.4 s and sync 32 s from the shared uv wheel cache.

## Inputs

- Paper: arXiv 1703.02702v1, PDF sha256 9b1e335e5464977f8331a4fd258c2d75605e8a3f7d62a9e93bed2986a0ab9625 (kept in private/paper/).
- No dataset. The simulator model is the InvertedPendulum-v5 XML shipped inside the gymnasium 1.2.0 wheel.
- Upstream code (rllab-adv, gym-adv) is not used; it has no license file.

## Preflight results (actual local execution, 2026-12-05)

- Imports: gymnasium 1.2.0, mujoco 3.3.3, torch 2.7.1, numpy 2.2.6 load in the venv.
- Model: body masses world 0.0, cart 10.472, pole 5.019. Action space Box(-3, 3, (1,)), observation 4D, timestep 0.02 with frame skip 2.
- Raw simulator speed: 12,343 steps per second with random actions over 20,000 steps.
- Timing run (baseline, seed 0, 30 iterations of 2048 steps): 31.6 s of training; training-batch mean return 818 at iteration 30; evaluation at pole-mass multipliers 1, 4, 8, 16, 32 gave 1000, 1000, 1000, 57.5, 9.0 (2 episodes each, 1.5 s).
- Unit tests: 8 of 8 pass (tests/test_rarl.py).

## Budget

At about 1 s per protagonist iteration, one baseline or random-force run of 40 iterations takes about 40 s and one RARL run about 80 s (it adds an adversary rollout and update per iteration). A cohort of 6 seeds times 3 modes is about 16 minutes of CPU, inside the 30-minute run-plus-rerun budget only if the rerun is limited; see PROTOCOL.md Costs. These per-run figures are extrapolated from the timing run, not measured for RARL.
