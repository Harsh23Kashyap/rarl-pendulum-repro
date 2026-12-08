# Protocol: learned adversary against random force of equal bound

## Status at registration

UNRUN; locally frozen. Sealed with `prt seal` on 2026-12-05 before any evaluation-cohort seed (100 to 105) was trained. Seen before the seal: the timing run (seed 0) and the development slice (seeds 0 and 1, baseline, RARL at 10 N, random force at 10 N), listed in results/exposure-ledger.md.

## Question

On gymnasium InvertedPendulum-v5, does a protagonist trained against a learned adversary (RARL, arXiv 1703.02702v1) keep its return at heavier pole masses than one trained against uniform random forces with the same per-axis bound?

## Hypothesis

The learned adversary concentrates force on near-failure states, so RARL's heavy-mass score exceeds the random-force control's by more than the equivalence margin of 100 return points. Rival outcome: the two are within the margin (bounded force noise explains the gain), or the control is ahead.

## Data

No dataset. Simulation with InvertedPendulum-v5 from the gymnasium 1.2.0 wheel on MuJoCo 3.3.3, versions fixed by environment/uv.lock. Test conditions: pole body mass multiplied by 1, 4, 8, 12, 16, 20, 24 and 32 (default 5.019).

## Evaluation cohort

Training seeds 100, 101, 102, 103, 104 and 105, one policy per seed per arm (6 per arm, 18 policies). Fixed now; never inspected before the seal. Development slice used before the seal: seeds 0 and 1 only. The precheck in the runner reuses development seeds 0 and 1 and is not part of the cohort.

## Methods

Clipped PPO (10 epochs, minibatch 256, learning rate 3e-4, GAE gamma 0.99 lambda 0.95), Gaussian policies with 64x64 tanh MLPs, 40 iterations of 2048 protagonist steps, torch single thread. Disturbance: 2D world-frame (x, z) force at the pole centre of mass, each axis bounded at 2 N. RARL alternates one protagonist update and one adversary update per iteration on separate 2048-step rollouts; the adversary's reward is the negated protagonist reward. Evaluation: deterministic protagonist, no disturbance, 2 episodes per mass at evaluation seed 123. Code: src/rarl.py, scripts/train_one.py, scripts/run_extension.py.

## Control

Random-force arm: the same training code and bound with forces drawn uniformly in [-2, 2] N per axis at every step. It sees the same disturbance channel and bound as RARL, so it is the strongest equally informed control for the question. The undisturbed baseline arm is a third, reference arm.

## Primary endpoint

Heavy score per policy: mean undisturbed return over mass multipliers 12, 16, 20, 24 and 32 (range 0 to 1000). Primary contrast: RARL minus random, paired by training seed (both arms start from the same protagonist initialization for a given seed). Numerical target: mean paired difference above 100 with the 95% interval lower bound above 0.

## Analysis plan

- Independent unit: training seed; no clustering beyond the seed pairing.
- Method: mean paired difference with a two-sided 95% t interval (df 5).
- Discriminating-power check (development slice, one calculation): the only disturbed-minus-undisturbed contrast that trained on both development seeds was random minus baseline at 10 N, paired differences 189.3 and 132.1, standard deviation 40.4. Using that as the planning SD, the 95% interval half-width is 2.571 x 40.4 / sqrt(6) = 42.4 at n = 6 and 50.2 at n = 5. Precision floor: half-width at most 50, so 6 seeds is the smallest cohort that clears it. Minimum detectable effect at n = 6 (alpha 0.05 two-sided, power 0.8): (2.571 + 0.920) x 40.4 / sqrt(6) = 57.6, below the margin. The development RARL arm did not learn at 10 N, so its seed-to-seed SD is unknown; if the observed SD of RARL minus random is above 58.3 (the value that puts the half-width over 50 at n = 6) the result is reported against that larger interval and labelled underpowered.
- Ordering check: the paper's ordering (RARL above baseline on the heavy score) is reported with the same paired interval.
- Discordant-pair floor: a directional claim also needs at least 5 of 6 seeds with RARL above random; with 4 or fewer it is reported as inconclusive whatever the interval says.
- Equivalence margin for a tie: 100 return points; a tie needs the whole 95% interval inside [-100, 100].
- Inconclusive: the interval crosses 0 and is not inside the margin, or fewer than 6 valid pairs (a failed seed is not replaced).

## Secondary measures

- Full return curve over the 8 masses for every policy.
- Return at mass x1 (task learned or not).
- Mechanism check: force-profile ratio, mean disturbance magnitude when |pole angle| exceeds 0.1 rad (half the 0.2 rad termination threshold) divided by the mean when below, over 4000 steps with the trained pair. The mechanism predicts a ratio above 1 for RARL; random force should give about 1.
- Wall time per run from the receipts.

## Costs

Measured on this laptop: about 1 s of CPU per 2048-step protagonist iteration when unloaded (timing run). Planned: 2 precheck RARL runs plus 18 cohort runs, roughly 20 minutes unloaded; under heavy machine load a RARL run took 821 s in the development slice, so the run may take over an hour. One gzip receipt per run under results/extension/receipts/.

## Rerun tolerance

A clean rerun (`run_extension.py extension-rerun`) uses the same seeds. Per-policy heavy scores should match within 50 return points and the sign of the primary contrast must not change; otherwise the rerun disagrees and both runs are reported.

## Failure handling

- Seal broken: the runner exits before training.
- Precheck: if RARL at 2 N reaches less than 900 at mass x1 on either development seed, the runner writes summary.json with the stop reason and exits; the extension is then recorded as not run, and any bound change needs an AMENDMENT file and a new run directory.
- A run that crashes or times out (1800 s) is kept with its receipt and counted as a missing pair; it is not rerun inside the same directory.
- Results are never overwritten; corrections go in AMENDMENT-<n>.md and a new run name.

## Validation scope

Covers one task (InvertedPendulum-v5), one test axis (pole mass), one force bound (2 N), 40 training iterations and PPO rather than TRPO. It does not test the paper's other tasks, friction robustness, the 50-seed variance bands, or bounds other than 2 N.

## Unrun

- The extension and its precheck: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension.py extension`
- The clean rerun: same command with `extension-rerun` as the argument.
- Baseline fidelity of RARL at 2 N (covered only by the precheck above).
- Novelty search for later work running a random-force control on this task.
