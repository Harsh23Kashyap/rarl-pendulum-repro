# Amendment 1: child PATH in the extension runner

Written 2026-12-05, after the first sealed run (results/extension/) and before any training in the amended run. PROTOCOL.md and every sealed file are unchanged; `prt check-seal` passed before both runs.

## What happened

The sealed runner `scripts/run_extension.py extension` started at 2026-12-05T18:29:39+0530 and ended at 19:01:29+0530 (most of that was waiting for a heavy-job slot). Both precheck runs (RARL, development seeds 0 and 1) exited with code 1 after 3.3 s and 3.2 s. The receipts (results/extension/receipts/precheck-rarl-0.json.gz and precheck-rarl-1.json.gz) show the same traceback: `import mujoco` runs `sysctl`, and the runner gives each child `PATH=/usr/bin:/bin`, which does not contain `/usr/sbin/sysctl`. No policy was trained. The runner then wrote results/extension/summary.json with the stop reason "RARL precheck below floor on development seeds" and `precheck: [null, null]`. That reason is the runner's generic message; the real cause is the crash above, not a return below 900. The development slice did not hit this because its runner inherited the full shell PATH.

The first run is kept as it is in results/extension/.

## Change

One line. `scripts/run_extension_a1.py` is a copy of the sealed runner with the child PATH set to `/usr/bin:/bin:/usr/sbin:/sbin`, a new docstring, and a default run name of `extension-a1`. Seeds, modes, the 2 N bound, the precheck floor of 900, the 1800 s timeout, the training code and the analysis plan are unchanged. Diff against the sealed runner: lines 1, 27 and 58. SHA-256 of the amended runner: 586e1af0e81f67ad271800a9269d0731f95ee1a95a3221824a16e6dfc6980dea.

Checked before the run: `import rarl` under `env -i PATH=/usr/bin:/bin:/usr/sbin:/sbin` succeeds.

## New run

Directory results/extension-a1/. Command:
`cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension_a1.py extension-a1`

The primary analysis (scripts/analyze_extension.py, written after the seal and applying the Analysis plan in PROTOCOL.md as stated) reads results/extension-a1/summary.json.
