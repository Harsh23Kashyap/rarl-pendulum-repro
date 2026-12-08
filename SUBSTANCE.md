# Substance

## What an expert learns

On InvertedPendulum-v5 with PPO, 40 iterations and a 2 N bound, a learned adversary gave no heavy-mass gain over uniform random force of the same bound (paired mean -14.2, 95% interval [-45.0, 16.6], 6 of 6 seeds, a tie inside the 100-point margin), but every arm collapsed at 12 to 32 times the default pole mass, so the tie is between low scores.

## Strongest objection

The run does not reach the regime the paper describes. All 18 policies scored between 16.5 and 242.9 of 1000 on the heavy masses, the pole angle never passed 0.1 rad for 11 of 12 disturbed policies, and the force bound (2 N, about 4% of the pole weight) was chosen after 10 N stopped RARL from learning. A weak adversary trained for 40 PPO iterations may simply have nothing to teach, so the tie may say more about this setup than about learned adversaries against random force. A test of that objection needs bounds between 2 N and 10 N, longer training and a mass grid fine enough to find each arm's collapse point; none of these was run.

## Auditor verdict

Accept. All 18 claims in claims.json trace to results/extension-a1-analysis.json, the validation file, results/rerun.json, PROTOCOL.md or BASELINE_FIDELITY.md, and the values match (spot check of the per-policy ranges, the 11 of 12 undefined force ratios and the 18 of 18 returns of 1000 at the default mass). The result is a tie between low heavy scores, and the page and email say so, so the finding is narrow but not thin: it has a registered control, a separate validator and an identical clean rerun. The strongest objection above stands and is stated on the page as a difference in setup.
