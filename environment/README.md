# Environment setup

Needs uv (0.11 or later) on macOS or Linux. CPU only; no GPU, no credentials, no network after install.

```
cd environment
uv sync --python 3.12 --frozen
.venv/bin/python -m pytest -q ../tests
```

`--frozen` installs exactly the versions in uv.lock (gymnasium 1.2.0, mujoco 3.3.3, torch 2.7.1, numpy 2.2.6, pytest 8.4.1). The MuJoCo wheel bundles the simulator, so no separate MuJoCo install is needed.

Runs:

```
.venv/bin/python ../scripts/run_baseline_dev.py          # development slice, seeds 0 and 1
.venv/bin/python ../scripts/run_extension.py extension   # sealed cohort; refuses to start if the seal is broken
```
