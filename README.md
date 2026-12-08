# A heavier pole: learned adversary or random pushes

An independent study of Robust Adversarial Reinforcement Learning (Pinto, Davidson, Sukthankar and Gupta, arXiv 1703.02702v1, 2017). It reimplements RARL on InvertedPendulum and asks one question the paper does not: does a learned adversary make the policy hold a heavier pole better than random force with the same bound?

## Finding

The heavy score is a policy's mean undisturbed return over pole masses of 12, 16, 20, 24 and 32 times the default (0 to 1000). RARL minus the random-force control, paired by training seed, 6 of 6 pairs: mean -14.2, SD 29.4, 95% t interval [-45.0, 16.6]. RARL scored higher on 2 of 6 seeds. The registered target (a mean above 100 with the interval above 0) was missed. By the protocol's rule the result is a tie: the whole interval lies inside the margin of [-100, 100].

The control used the same training code, force channel and 2 N bound, with forces drawn uniformly in [-2, 2] N per axis at every step. Its heavy scores ran from 16.5 to 88.6 across the 6 seeds; RARL's ran from 19.9 to 41.6.

The main limit is that every arm collapsed at the heavy masses (heavy scores 16.5 to 242.9 of 1000 over 18 policies), so the tie is between low scores.

## Reproduced, extended, applied

- Reproduced: the paper's ordering check, RARL against an undisturbed baseline at heavy masses. Here RARL minus baseline was mean -35.8, 95% interval [-122.0, 50.4], 2 of 6 seeds positive. The interval crosses 0, so this run neither reproduces nor rules out the paper's ordering. The setup differs from the paper in optimizer (PPO, not TRPO), training length (40 iterations, not 100), seeds (6 per arm, not 50), simulator version and force bound (2 N; the paper does not state one).
- Extended and measured: the random-force control at equal bound, and a force-profile check (force near failure against force elsewhere). The profile ratio was undefined for 11 of 12 disturbed policies, because the pole angle never passed 0.1 rad.
- Application: a static results page in `website/` with a seed bench (return against mass for 3 arms, a per-seed table, a playback, and a JSON export with its own checker).

## Install and run

Needs uv 0.11 or later, Python 3.12, CPU only.

```
cd environment
uv sync --python 3.12 --frozen
.venv/bin/python -m pytest -q ../tests
cd ..
environment/.venv/bin/python scripts/run_extension_a1.py <new-run-name>
environment/.venv/bin/python scripts/analyze_extension.py <new-run-name>
```

A full cohort run trains 20 policies (2 precheck, 18 cohort) and took about 16 minutes here. Validator and rerun:

```
python3 -B validate/validate_extension.py extension-a1 "$(mktemp -d)/validation.json"
environment/.venv/bin/python -B scripts/rerun_clean.py <new-rerun-name>
```

`validate/compare_rerun.py <original> <rerun>` compares two runs and refuses to overwrite an existing `results/rerun.json`.

Site:

```
cd website
npm ci
npm run build
npm run check
npm run preview
```

`SITE_BASE` sets the base path (default `./`).

## Evidence labels

- actual local execution: results/extension-a1/ and results/extension-a1-analysis.json
- separately implemented local validation: results/extension-a1-validation.json (20 of 20 checks, 5 of 5 planted corruptions rejected)
- clean rerun: results/rerun.json (18 of 18 policies identical, primary mean -14.22 in both)
- locally QA checked: qa/qa-report.json (40 of 40 checks)
- awaiting deployment: the hosted site

## Limits

One task, one test axis (pole mass), one force bound (2 N), 40 training iterations and PPO. The paper's other tasks, friction tests and 50-seed bands are not tested. The paper's mass axis could not be mapped to this one, so only the ordering is compared. The 2 N bound was chosen after RARL at 10 N failed to learn in the development slice, before the protocol was sealed.

## Licenses and credits

Our code is under the MIT license (LICENSE). Dependencies and data are listed in DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md. The upstream RARL code carries no license and none of it is used here.

Built by Harsh Kashyap. This is an independent study of Robust Adversarial Reinforcement Learning; it is not affiliated with or endorsed by its authors.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
