# Ideas

## Candidates

1. Random-force control. Train the protagonist against uniform random 2D forces with the same per-axis bound as the RARL adversary and compare heavy-mass robustness with RARL and the undisturbed baseline. Tests whether the gain needs a learned adversary. Cost: one extra training mode, about the same CPU as the baseline.
2. Force-bound sweep. Train RARL at 3 adversary bounds (for example 5, 10 and 20 N) and trace heavy-mass robustness against the bound, to locate where the paper's "too strong makes learning unstable" warning starts. Cost: 3 times the RARL runs.
3. Mass randomization control. Train the baseline with the pole mass sampled per episode over the test grid, the direct domain-randomization alternative the paper cites through EPOpt. Uses test-axis knowledge in training, so it is a ceiling rather than an equally informed control.

## Novelty check

Not searched (quick depth). The closest work already met in the reading is the paper itself, which argues against a random adversary in Method.tex without an experiment, and EPOpt (Rajeswaran, Ghotra, Ravindran and Levine, 2016, arXiv 1610.01283, as listed in the paper's bibliography), which samples hard model parameters instead of forces.

## Chosen hypothesis

Candidate 1. Mechanism: a learned adversary concentrates force on states where the pole is already near failure (the paper's InvertedPendulum adversary-force figure in Results.tex shows it accentuating tilt), so the protagonist learns larger corrective margins than it would from undirected noise; random forces of the same bound mostly average out. Prediction: on the heavy-mass endpoint (mean undisturbed return over pole-mass multipliers 12 to 32), RARL exceeds the random-force control by more than the equivalence margin. Outcomes that can be told apart: RARL above random (learned adversary matters), RARL within the margin of random with both above the baseline (bounded force noise is enough), or random above RARL. Mechanism check: the mean magnitude of the adversary force when the pole angle exceeds half the termination threshold, against the same quantity when it is below; the mechanism predicts a higher ratio for RARL than the 1.0 expected from random forces.
