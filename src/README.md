# src

`rarl.py`: the reimplemented method (arXiv 1703.02702v1, Algorithm 1) on gymnasium InvertedPendulum-v5. Three modes share one training loop: `baseline` (no adversary), `rarl` (learned adversary) and `random` (uniform random force with the same bound). The policy update is clipped PPO in place of the paper's TRPO. This file is sealed in results/freeze.json; any edit breaks the seal.
