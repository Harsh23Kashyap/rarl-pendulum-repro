# Data and licenses

## Data

No dataset was downloaded. Every result comes from simulation: the InvertedPendulum-v5 environment and its MuJoCo model file ship inside the gymnasium 1.2.0 wheel. All records in results/ were produced by this package's code and are released with it under the MIT license.

## Our code

src/, scripts/, tests/, validate/, website/ (source, build scripts and tools) and environment/: MIT (LICENSE).

## Dependencies (installed from uv.lock and website/package-lock.json, not redistributed)

| Package | Version | License |
|---|---|---|
| gymnasium[mujoco] | 1.2.0 | MIT |
| mujoco | 3.3.3 | Apache 2.0 |
| torch | 2.7.1 | BSD 3-Clause |
| numpy | 2.2.6 | BSD 3-Clause |
| pytest | 8.4.1 | MIT |
| vite (development only) | ^7.2.0 | MIT |
| typescript (development only) | ^5.9.0 | Apache 2.0 |

## Paper and upstream code

- Robust Adversarial Reinforcement Learning, arXiv 1703.02702v1: arXiv's default non-exclusive license to distribute. Cited, not redistributed.
- lerrel/rllab-adv and lerrel/gym-adv: no license file, so no code from them is used or shipped. The method was reimplemented from the paper.
