# Paper selection

Quick depth: 2 candidates shortlisted, the first that passes the feasibility gate is taken. Gate: CPU-only Apple laptop, free pip tools, public data, primary experiment plus its clean rerun under about 30 minutes, at a scale where the effect still shows.

## Candidate 1: The Surprising Effectiveness of Representation Learning for Visual Imitation (VINN)

- Venue and year: arXiv 2112.01511v2, December 2021 (cs.RO).
- Authors: Jyothish Pari, Nur Muhammad (Mahi) Shafiullah, Sridhar Pandian Arunachalam, Lerrel Pinto; Pinto is last author. All listed with New York University in the source (root.tex).
- Open access: https://arxiv.org/abs/2112.01511v2
- Code: https://github.com/jyopari/VINN at commit 23a756ec88de89ac3719a11f981312f98ffaf6e8. No LICENSE file in the repository tree (shallow clone checked 2026-12-05).
- Data: Google Drive folder linked from the README, three zips: handle.zip 1,327,154,032 bytes, push.zip 4,174,027,586 bytes, stack.zip 7,057,525,101 bytes (sizes from download headers). No data license stated.
- Gate:
  - authorship: pass
  - access: pass
  - artifact: code unlicensed, so it would stay in private/ and need a reimplementation
  - data: public but unlicensed, 1.3 GB for the smallest task
  - compute fit: fail. The headline VINN result fine-tunes an ImageNet ResNet with BYOL for 101 epochs on the image set (README example command), which does not fit 15 minutes on a CPU. Only the ImageNet + NN ablation fits.
  - scale: the small-data advantage over BC (MSE figure) needs the BYOL encoder, so a CPU-sized version would not test the paper's main claim.
- Substance scores (out of 100): scientific value 24/30, centrality 22/25, headroom 14/20, scale invariance 5/15, application and fit 8/10. Total 73.
- Result: fails the feasibility gate on compute fit.

## Candidate 2: Robust Adversarial Reinforcement Learning (RARL)

- Venue and year: arXiv 1703.02702v1, March 2017. The source is typeset with the icml2017 style.
- Authors: Lerrel Pinto (Carnegie Mellon University, first and corresponding author), James Davidson (Google Brain), Rahul Sukthankar (Google Research), Abhinav Gupta (Carnegie Mellon University and Google Research). Affiliations taken from the arXiv source.
- Open access: https://arxiv.org/abs/1703.02702v1
- Code: https://github.com/lerrel/rllab-adv (HEAD 13abc58f2d743ccdde12f9635e2dde36c77ca56c) and https://github.com/lerrel/gym-adv (HEAD a15d2a1be785b82d9ce4abdb98a568e37127cdf1). No LICENSE, LICENSE.md or LICENSE.txt at either repository root (checked 2026-12-05). Both target rllab and old gym. Plan: reimplement the mechanism with gymnasium and PyTorch from pip; upstream code is not used.
- Data: none. Simulation only.
- Gate:
  - authorship: pass
  - access: pass
  - artifact: pass by reimplementation (licensed pip packages only)
  - data: pass (no dataset)
  - compute fit: pass, with an estimate. The InvertedPendulum mass-robustness result needs about 100 policy iterations per run on a 4D state with a 64x64 MLP. Estimate for 3 seeds x 2 methods plus a mass sweep is about 10 to 15 minutes of CPU per run, so a run and its clean rerun fit about 30 minutes. This is an estimate, not a measurement, and the paper does not state its batch size.
  - scale: the paper's InvertedPendulum effect is large (baseline reward falls near pendulum mass 100 to 140; RARL holds 1000 until about 240, per Figure 5), so a 3-seed run can still show it. The paper used 50 seeds; 3 seeds cannot reproduce its variance bands.
- Substance scores (out of 100): scientific value 25/30, centrality 20/25, headroom 15/20, scale invariance 12/15, application and fit 8/10. Total 80.
- Result: passes.

## Chosen paper

Chosen paper: Robust Adversarial Reinforcement Learning (arXiv 1703.02702v1). It is the first of the 2 candidates that passes the gate. VINN fails on compute fit because its main result needs BYOL fine-tuning of a ResNet. The reproduced result is the InvertedPendulum test-mass robustness of RARL against a plain policy-gradient baseline (Figure 5, InvertedPendulum panel), with a reimplemented adversary that applies a 2D force at the pole.
