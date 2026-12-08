# Findings: a learned adversary against random force of the same bound

Paper: Robust Adversarial Reinforcement Learning, Pinto, Davidson, Sukthankar and Gupta, arXiv 1703.02702v1 (2017). Result tested: the InvertedPendulum test-mass robustness in Figure 5. Setup: gymnasium 1.2.0 InvertedPendulum-v5 on MuJoCo 3.3.3, clipped PPO, 40 iterations of 2048 steps, a 2D force at the pole bounded at 2 N per axis. Evaluation cohort: training seeds 100 to 105, one policy per seed per arm, 18 policies. Evidence label: actual local execution, with a separately implemented local validation and a clean rerun.

## Primary result

The heavy score is a policy's mean undisturbed return over pole masses of 12, 16, 20, 24 and 32 times the default (0 to 1000). RARL minus the random-force control, paired by seed, 6 of 6 pairs: mean -14.2, SD 29.4, 95% t interval [-45.0, 16.6]. RARL scored higher on 2 of 6 seeds. The registered target, a mean above 100 with the interval above 0, was missed. By the protocol's rule the result is a tie, because the whole interval lies inside the equivalence margin of [-100, 100]. The interval half-width is 30.8, inside the precision floor of 50, so the cohort was large enough to give this label.

## The control beside it

The random-force arm used the same training code, the same force channel and the same 2 N bound, with forces drawn uniformly in [-2, 2] N per axis at every step. Its heavy scores ran from 16.5 to 88.6 across the 6 seeds; RARL's ran from 19.9 to 41.6. Random minus the undisturbed baseline: mean -21.6, 95% interval [-117.9, 74.7], random higher on 4 of 6 seeds.

## Ordering check against the paper

The paper reports that RARL keeps full return to a heavier pole than its baseline. RARL minus baseline here: mean -35.8, 95% interval [-122.0, 50.4], RARL higher on 2 of 6 seeds. The interval crosses 0, so this run neither reproduces nor rules out the paper's ordering. One baseline policy (seed 102) scored 242.9, against 17.5 to 45.6 for the other 5 baseline seeds, and it drives most of the negative mean.

All 18 cohort policies reached 1000 at the default mass, and none kept full return at the heavy masses: heavy scores ran from 16.5 to 242.9 of 1000. The setup differs from the paper's in optimizer (PPO, not TRPO), training length (40 iterations, not 100), seeds (6 per arm, not 50), simulator version and the force bound, which the paper does not state. Any of these could explain the difference.

## Mechanism check

The protocol predicted that a learned adversary pushes harder when the pole is near failure (ratio of mean force above 0.1 rad of pole angle to mean force below it, over 4000 steps). The ratio was undefined for 11 of 12 disturbed policies, because the pole angle never passed 0.1 rad. The one defined value was 1.29, for RARL seed 103, on 34 high-angle steps. So this run does not test the mechanism.

## What failed

- The first sealed run (results/extension/) trained no policy. Both precheck runs crashed on `import mujoco`, because the runner gave each child a PATH without /usr/sbin. AMENDMENT-1.md fixed that one line; the amended run (results/extension-a1/) is the one reported.
- In the development slice, RARL with a 10 N bound never learned the task (returns of 32 and 33 at the default mass on 2 of 2 seeds). The bound was lowered to 2 N before the seal. At 2 N, RARL reached 1000 at the default mass on both development seeds.
- One rerun attempt was killed from outside after 17 of 18 records. Its 17 records match the reported run exactly.

## Checks

- Validation: a separate standard-library script recomputed the primary contrast (mean -14.22, SD 29.37, interval [-45.04, 16.60], 2 of 6 positive, label tie) and passed 20 of 20 checks. It rejected 5 of 5 planted corruptions.
- Clean rerun (results/extension-rerun-2/): 18 of 18 policies had identical curves and force profiles, the precheck curves were identical, and the primary mean was -14.22 in both runs.

## Limits

One task, one test axis (pole mass), one force bound (2 N), 40 training iterations and PPO. The paper's other tasks, friction robustness, its 50-seed variance bands and other bounds are not tested. The paper's mass axis (0 to 300) could not be mapped to this one (default pole mass 5.019 here, 4.89 in the paper), so only the ordering is compared. The upstream code carries no license and was not used; the mechanism was reimplemented. Every arm collapsed at the heavy masses, so the comparison is between low scores (all medians below 50 of 1000).

## Unrun

- Baseline fidelity at the paper's scale: 100 TRPO iterations and 50 seeds per method. No command was written.
- Other force bounds between 2 N and 10 N, and a mass grid fine enough to find each arm's collapse point. No command was written.
- A novelty search for earlier work that ran a random-force control on this task.
