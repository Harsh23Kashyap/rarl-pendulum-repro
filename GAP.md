# Gap analysis

## Demonstrated

arXiv 1703.02702v1 trains a protagonist policy against a learned adversary that applies bounded forces at fixed body points, alternating TRPO updates for the two players (Algorithm 1). On InvertedPendulum the adversary pushes the pole with a 2D force. Policies are trained at the default pole mass and tested undisturbed at heavier and lighter masses; Figure 5 shows RARL keeping a return of 1000 to a heavier pole (about 235 on the figure axis) than the TRPO baseline (collapse from about 100 to 140). Assumptions: simulation only (rllab and an older gym on MuJoCo), 50 seeds, force bound and TRPO settings chosen by grid search and not reported.

## Reproducible here

The InvertedPendulum mass sweep fits a CPU laptop: a 4D state, 64x64 MLPs and about 1 s of CPU per 2048-step training iteration in our reimplementation (measured in a 30-iteration timing run). Upstream code has no license and targets rllab, so the mechanism is rewritten with gymnasium 1.2.0 and PyTorch 2.7.1, with PPO in place of TRPO. The paper's mass axis cannot be mapped to the gymnasium model (default pole mass 5.019 against the paper's 4.89 and an axis to 300), so only the ordering of the two methods is comparable.

## Weakness

The paper attributes the robustness gain to the adversary being learned: Method.tex says it advocates a learned policy "instead of using either a random or a fixed-adversary", but no figure trains against a random disturbance of the same force bound. Without that control, the mass-robustness gain could come from any bounded force noise during training rather than from adversarial selection of hard trajectories. Secondary weaknesses: the force bound is not reported, and InvertedPendulum mass robustness is a single axis.

## Prior work

The paper itself contrasts its learned adversary with random and fixed adversaries in prose only (Method.tex). EPOpt (Rajeswaran et al. 2016, cited in the paper) samples worst-percentile model parameters such as mass and friction directly. A literature search for later work that runs the random-force control on this task was not done (quick depth).

## Outcomes

- Useful: the random-force control at the same bound trails RARL by more than the equivalence margin on the heavy-mass endpoint (supports the paper's mechanism), or matches it (the gain comes from force noise, not from the adversary learning).
- Tie: the two differ by less than the equivalence margin set in PROTOCOL.md; reported as no detectable difference at this cohort size, not as equality.
- Failure: the baseline ordering does not reproduce (RARL is not above the baseline on the development slice) or a method fails to learn the task at the default mass.
