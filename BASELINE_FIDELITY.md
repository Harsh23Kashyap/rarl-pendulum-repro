# Baseline fidelity

Written before the development-slice run. The authors release no outputs, logs or checkpoints for this result (the upstream repositories hold code only and carry no license), so this is the smallest run that can show the reported ordering, on a development slice of 2 seeds per method. The same slice also trains the random-force control (2 seeds) for the discriminating-power check in PROTOCOL.md; that arm is not part of the fidelity test.

## Reported

Figure 5 of arXiv 1703.02702v1, InvertedPendulum panel (read off the rendered figure, approximate): both methods score 1000 at low pendulum mass. The TRPO baseline collapses between a mass of about 100 and 140 on the figure's axis. RARL holds 1000 until about 235 and is near 0 by about 260. 50 seeds per method, 100 training iterations, TRPO, 64x64 MLPs. Ordering claimed: RARL keeps full return to a heavier pole than the baseline.

## Ours

- Environment: gymnasium 1.2.0 InvertedPendulum-v5 on MuJoCo 3.3.3 (the paper used rllab and an older gym). Default pole mass here is 5.019, not the 4.89 stated in the paper.
- Mass axis: multiples of the default pole mass, grid 1, 4, 8, 12, 16, 20, 24, 32. The paper's axis (0 to 300) cannot be mapped to ours, so only the ordering is compared, not the collapse points.
- Optimizer: clipped PPO (10 epochs, minibatch 256, learning rate 3e-4, GAE gamma 0.99 lambda 0.95) instead of TRPO; 64x64 tanh MLPs as in the paper.
- Training: 40 iterations of 2048 environment steps for the protagonist; RARL adds 2048 adversary steps per iteration (N_mu = N_nu = 1).
- Adversary: 2D world-frame (x, z) force at the pole centre of mass, each axis bounded at 10 N (about 20% of the default pole weight of 49 N). The bound is our choice; the paper gives none.
- Evaluation: deterministic protagonist, no disturbance, 2 episodes per mass, evaluation seed 123.
- Seeds: development slice 0 and 1 per method (the paper used 50).

## Tolerance

Stated before running. The baseline check passes if, on both development seeds:
1. both methods reach a mean return of at least 900 at mass multiplier 1 (the paper's Table 1 shows 1000 for both), and
2. averaged over the 2 seeds, RARL's mean return over the heavy multipliers 12 to 32 is at least the baseline's (the reported ordering, not its size).

A failure of condition 1 means the reimplementation does not learn the task and must be fixed before any seal. A failure of condition 2 is recorded as a discrepancy and the design is revisited (adversary bound or iterations) before the seal, with the change written here.

## Verdict

Filled after the run (actual local execution, results/baseline-dev/curves.json, log results/baseline-dev.log, per-iteration log results/baseline-dev/progress.jsonl).

| Mode | Seed | Return at mass x1 | Heavy score (x12 to x32) | Wall seconds |
|---|---|---|---|---|
| baseline | 0 | 1000.0 | 37.3 | 34.9 |
| baseline | 1 | 1000.0 | 21.6 | 28.6 |
| rarl (10 N) | 0 | 32.0 | 2.0 | 821.3 |
| rarl (10 N) | 1 | 33.0 | 3.9 | 120.2 |
| random (10 N, control, not part of this test) | 0 | 1000.0 | 226.6 | 28.1 |
| random (10 N, control, not part of this test) | 1 | 1000.0 | 153.7 | 21.8 |

Verdict: outside tolerance. Condition 1 fails for RARL on 2 of 2 seeds: with a 10 N per-axis adversary the protagonist never learns the task (return 32 and 33 at the default mass; training-batch mean return stayed between 34 and 39 over iterations 27 to 39). This matches the paper's own warning that a too-strong adversary makes learning unstable, so the reported ordering is not reproduced at this bound and is not refuted either. The baseline arm behaves as reported (1000 at the default mass, collapse by mass x12). The 821 s for RARL seed 0 ran while the machine load average was about 44; it is not a clean timing.

Decision, before the seal: lower the adversary bound to 2 N per axis (about 4% of the default pole weight) for every disturbed arm. A re-check at 2 N on development seeds 0 and 1 did not fit this stage's time box, so it is built into the sealed runner as a stop condition: the extension first trains RARL on seeds 0 and 1 and stops, recording the failure, unless both reach at least 900 at the default mass. Until that runs, the baseline fidelity of RARL is unrun at 2 N.

