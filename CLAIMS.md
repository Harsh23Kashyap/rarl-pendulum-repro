# Claims

Every sentence and number meant for the site or the email, with its evidence label and source. The machine-readable copy is claims.json.

## C1

RARL minus the random-force control, paired by seed, 6 of 6 pairs: mean -14.2, SD 29.4, 95% t interval [-45.0, 16.6].

- Label: actual local execution
- Evidence: results/extension-a1-analysis.json#/primary/mean, results/extension-a1-analysis.json#/primary/sd, results/extension-a1-analysis.json#/primary/ci95, results/extension-a1-analysis.json#/primary/pairs, results/extension-a1-validation.json#/recomputed
- Display values: 6, -14.2, 29.4, 95, -45.0, 16.6

## C2

RARL scored higher than the random-force control on 2 of 6 seeds.

- Label: actual local execution
- Evidence: results/extension-a1-analysis.json#/primary/positive
- Display values: 2, 6

## C3

By the protocol's rule the result is a tie, because the whole interval lies inside the equivalence margin of [-100, 100].

- Label: actual local execution
- Evidence: results/extension-a1-analysis.json#/verdict, PROTOCOL.md
- Display values: -100, 100

## C4

The interval half-width is 30.8, inside the precision floor of 50.

- Label: actual local execution
- Evidence: results/extension-a1-analysis.json#/primary/half_width, PROTOCOL.md
- Display values: 30.8, 50

## C5

The heavy score is a policy's mean undisturbed return over pole masses of 12, 16, 20, 24 and 32 times the default (0 to 1000).

- Label: locally frozen
- Evidence: PROTOCOL.md, results/freeze.json
- Display values: 12, 16, 20, 24, 32, 0, 1000

## C6

Random-force heavy scores ran from 16.5 to 88.6 across the 6 seeds; RARL's ran from 19.9 to 41.6.

- Label: actual local execution
- Evidence: results/extension-a1-analysis.json#/per_policy
- Display values: 16.5, 88.6, 6, 19.9, 41.6

## C7

Random minus the undisturbed baseline: mean -21.6, 95% interval [-117.9, 74.7], random higher on 4 of 6 seeds.

- Label: actual local execution
- Evidence: results/extension-a1-analysis.json#/random_minus_baseline
- Display values: -21.6, 95, -117.9, 74.7, 4, 6

## C8

RARL minus baseline: mean -35.8, 95% interval [-122.0, 50.4], RARL higher on 2 of 6 seeds, so this run neither reproduces nor rules out the paper's ordering.

- Label: actual local execution
- Evidence: results/extension-a1-analysis.json#/ordering_rarl_minus_baseline
- Display values: -35.8, 95, -122.0, 50.4, 2, 6

## C9

One baseline policy (seed 102) scored 242.9, against 17.5 to 45.6 for the other 5 baseline seeds.

- Label: actual local execution
- Evidence: results/extension-a1-analysis.json#/per_policy
- Display values: 102, 242.9, 17.5, 45.6, 5

## C10

All 18 cohort policies reached 1000 at the default mass; heavy scores ran from 16.5 to 242.9 of 1000.

- Label: actual local execution
- Evidence: results/extension-a1-analysis.json#/per_policy
- Display values: 18, 1000, 16.5, 242.9

## C11

The force ratio was undefined for 11 of 12 disturbed policies, because the pole angle never passed 0.1 rad; the one defined value was 1.29, for RARL seed 103, on 34 high-angle steps.

- Label: actual local execution
- Evidence: results/extension-a1-analysis.json#/per_policy
- Display values: 11, 12, 0.1, 1.29, 103, 34

## C12

With a 10 N bound RARL never learned the task (returns of 32 and 33 at the default mass on 2 of 2 seeds); at 2 N it reached 1000 on both development seeds.

- Label: actual local execution
- Evidence: BASELINE_FIDELITY.md, results/extension-a1-analysis.json#/precheck_default_mass_return
- Display values: 10, 32, 33, 2, 1000

## C13

A separate standard-library validator passed 20 of 20 checks and rejected 5 of 5 planted corruptions.

- Label: separately implemented local validation
- Evidence: results/extension-a1-validation.json#/checks, results/extension-a1-validation.json#/corruption_tests
- Display values: 20, 5

## C14

In the clean rerun, 18 of 18 policies had identical curves and force profiles, and the primary mean was -14.22 in both runs.

- Label: clean rerun
- Evidence: results/rerun.json#/detail
- Display values: 18, -14.22

## C15

Setup: gymnasium 1.2.0 InvertedPendulum-v5 on MuJoCo 3.3.3, clipped PPO, 40 iterations of 2048 steps, a 2D force at the pole bounded at 2 N per axis, training seeds 100 to 105.

- Label: locally frozen
- Evidence: PROTOCOL.md, environment/uv.lock
- Display values: 1.2.0, 5, 3.3.3, 40, 2048, 2, 100, 105

## C16

Heavy score of each cohort policy by arm and training seed (baseline, random force, RARL; seeds 100 to 105), 18 of 18 policies.

- Label: actual local execution
- Evidence: results/extension-a1-analysis.json#/per_policy, results/extension-a1-validation.json#/checks
- Display values: 100, 41.8, 100, 43.3, 100, 34.8, 101, 26.5, 101, 46.3, 101, 19.9, 102, 242.9, 102, 39.2, 102, 41.6, 103, 34.7, 103, 16.5, 103, 38.5, 104, 45.6, 104, 88.6, 104, 24.1, 105, 17.5, 105, 45.7, 105, 35.4

## C17

Undisturbed return of each cohort policy at pole masses of 1, 4, 8, 12, 16, 20, 24 and 32 times the default, one evaluation per mass, 18 of 18 policies.

- Label: actual local execution
- Evidence: results/extension-a1/records, results/extension-a1-validation.json#/checks
- Display values: 1, 4, 6.5, 7.0, 8, 8.0, 9.0, 9.5, 10.0, 10.5, 11.0, 11.5, 12, 12.0, 13.0, 14.0, 14.5, 15.0, 15.5, 16, 16.0, 16.5, 17.0, 17.5, 18.0, 18.5, 19.5, 20, 20.5, 21.5, 22.5, 23.0, 23.5, 24, 24.0, 24.5, 25.5, 29.0, 29.5, 31.0, 32.0, 32, 34.0, 35.0, 36.0, 37.5, 40.0, 40.5, 42.5, 44.0, 44.5, 45.0, 45.5, 46.0, 48.0, 49.0, 49.5, 50.5, 51.5, 52.5, 61.5, 62.0, 64.0, 64.5, 71.0, 74.0, 75.5, 95.5, 106.5, 109.0, 114.0, 122.5, 129.5, 132.0, 132.5, 133.0, 169.0, 181.0, 194.0, 248.0, 277.0, 313.5, 318.0, 565.0, 760.0, 1000.0

## C18

RARL minus random-force heavy score for each training seed, 6 of 6 pairs.

- Label: actual local execution
- Evidence: results/extension-a1-analysis.json#/primary/diffs
- Display values: 100, -8.5, 101, -26.4, 102, 2.4, 103, 22.0, 104, -64.5, 105, -10.3
