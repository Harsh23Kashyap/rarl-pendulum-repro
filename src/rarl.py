"""RARL on gymnasium InvertedPendulum-v5, reimplemented from arXiv 1703.02702v1 (Algorithm 1).

The policy optimizer is a clipped-ratio PPO update instead of the paper's TRPO (rllab is not used).
The adversary applies a 2D (x, z) world-frame force at the pole's centre of mass through xfrc_applied.
mode: "baseline" (no adversary), "rarl" (learned adversary), "random" (uniform random force, same bound).
"""
import json

import gymnasium as gym
import mujoco
import numpy as np
import torch
import torch.nn as nn

ENV_ID = "InvertedPendulum-v5"


class Gaussian(nn.Module):
    def __init__(self, obs_dim, act_dim, hidden=64):
        super().__init__()
        self.mu = nn.Sequential(nn.Linear(obs_dim, hidden), nn.Tanh(), nn.Linear(hidden, hidden), nn.Tanh(),
                                nn.Linear(hidden, act_dim))
        self.v = nn.Sequential(nn.Linear(obs_dim, hidden), nn.Tanh(), nn.Linear(hidden, hidden), nn.Tanh(),
                               nn.Linear(hidden, 1))
        self.log_std = nn.Parameter(torch.full((act_dim,), -0.5))

    def dist(self, obs):
        return torch.distributions.Normal(self.mu(obs), self.log_std.exp())


class Agent:
    def __init__(self, obs_dim, act_dim, lr=3e-4):
        self.net = Gaussian(obs_dim, act_dim)
        self.opt = torch.optim.Adam(self.net.parameters(), lr=lr)

    @torch.no_grad()
    def act(self, obs, deterministic=False):
        o = torch.as_tensor(obs, dtype=torch.float32)
        d = self.net.dist(o)
        a = d.mean if deterministic else d.sample()
        return a.numpy(), d.log_prob(a).sum().item(), self.net.v(o).item()

    def update(self, batch, epochs=10, minibatch=256, clip=0.2, gamma=0.99, lam=0.95):
        obs = torch.as_tensor(np.array(batch["obs"]), dtype=torch.float32)
        act = torch.as_tensor(np.array(batch["act"]), dtype=torch.float32)
        logp_old = torch.as_tensor(batch["logp"], dtype=torch.float32)
        rew, val, done, last_v = batch["rew"], batch["val"], batch["done"], batch["last_v"]
        n = len(rew)
        adv = np.zeros(n, dtype=np.float32)
        gae = 0.0
        for t in reversed(range(n)):
            nxt = last_v[t] if done[t] else val[t + 1] if t + 1 < n else last_v[t]
            nonterm = 0.0 if batch["terminal"][t] else 1.0
            delta = rew[t] + gamma * nxt * nonterm - val[t]
            gae = delta + (0.0 if done[t] else gamma * lam * gae)
            adv[t] = gae
        ret = torch.as_tensor(adv + np.array(val, dtype=np.float32))
        adv_t = torch.as_tensor(adv)
        adv_t = (adv_t - adv_t.mean()) / (adv_t.std() + 1e-8)
        for _ in range(epochs):
            for idx in torch.randperm(n).split(minibatch):
                d = self.net.dist(obs[idx])
                ratio = (d.log_prob(act[idx]).sum(-1) - logp_old[idx]).exp()
                pl = -torch.min(ratio * adv_t[idx], ratio.clamp(1 - clip, 1 + clip) * adv_t[idx]).mean()
                vl = ((self.net.v(obs[idx]).squeeze(-1) - ret[idx]) ** 2).mean()
                self.opt.zero_grad()
                (pl + 0.5 * vl).backward()
                self.opt.step()


class PendulumGame:
    def __init__(self, force_bound=0.0, mass_scale=1.0, seed=0):
        self.env = gym.make(ENV_ID)
        u = self.env.unwrapped
        self.data = u.data
        self.pole = mujoco.mj_name2id(u.model, mujoco.mjtObj.mjOBJ_BODY, "pole")
        u.model.body_mass[self.pole] *= mass_scale
        self.force_bound = force_bound
        self.obs, _ = self.env.reset(seed=seed)

    def step(self, a_pro, a_adv):
        f = np.clip(a_adv, -1.0, 1.0) * self.force_bound
        self.data.xfrc_applied[self.pole, :] = 0.0
        self.data.xfrc_applied[self.pole, 0] = f[0]
        self.data.xfrc_applied[self.pole, 2] = f[1]
        obs, r, term, trunc, _ = self.env.step(np.clip(a_pro, -3.0, 3.0))
        return obs, r, term, trunc

    def reset(self):
        self.data.xfrc_applied[self.pole, :] = 0.0
        self.obs, _ = self.env.reset()
        return self.obs


def rollout(game, pro, adv, steps, learner, mode, rng):
    """Collect `steps` transitions; the learner's policy is sampled, the other player acts as its own policy."""
    b = {k: [] for k in ("obs", "act", "logp", "rew", "val", "done", "terminal", "last_v")}
    me = pro if learner == "pro" else adv
    obs = game.obs
    ep_returns, ep_ret = [], 0.0
    for _ in range(steps):
        a_p, lp_p, v_p = pro.act(obs)
        if mode == "rarl":
            a_a, lp_a, v_a = adv.act(obs)
        elif mode == "random":
            a_a, lp_a, v_a = rng.uniform(-1, 1, 2), 0.0, 0.0
        else:
            a_a, lp_a, v_a = np.zeros(2), 0.0, 0.0
        nobs, r, term, trunc = game.step(a_p, a_a)
        ep_ret += r
        mine = (a_p, lp_p, v_p, r) if learner == "pro" else (a_a, lp_a, v_a, -r)
        b["obs"].append(obs)
        b["act"].append(mine[0])
        b["logp"].append(mine[1])
        b["val"].append(mine[2])
        b["rew"].append(mine[3])
        done = term or trunc
        b["done"].append(done)
        b["terminal"].append(term)
        b["last_v"].append(me.act(nobs)[2] if (trunc and not term) else 0.0)
        obs = nobs
        if done:
            ep_returns.append(ep_ret)
            ep_ret = 0.0
            obs = game.reset()
    game.obs = obs
    if not b["done"][-1]:
        b["done"][-1] = True
        b["last_v"][-1] = me.act(obs)[2]
    return b, ep_returns


def train(mode, seed, iters, steps, force_bound, log=None, return_adversary=False):
    torch.manual_seed(seed)
    np.random.seed(seed)
    rng = np.random.default_rng(seed)
    game = PendulumGame(force_bound=force_bound if mode != "baseline" else 0.0, seed=seed)
    pro, adv = Agent(4, 1), Agent(4, 2)
    for it in range(iters):
        b, rets = rollout(game, pro, adv, steps, "pro", mode, rng)
        pro.update(b)
        if mode == "rarl":
            b2, _ = rollout(game, pro, adv, steps, "adv", mode, rng)
            adv.update(b2)
        if log is not None:
            log({"mode": mode, "seed": seed, "iter": it, "train_mean_return": float(np.mean(rets)) if rets else None})
    return (pro, adv) if return_adversary else pro


def evaluate(pro, mass_scales, episodes, seed):
    """Mean undisturbed return of the deterministic protagonist at each pole-mass multiplier."""
    out = {}
    for m in mass_scales:
        game = PendulumGame(force_bound=0.0, mass_scale=m, seed=seed)
        rets = []
        for _ in range(episodes):
            obs, ret, done = game.reset(), 0.0, False
            while not done:
                a, _, _ = pro.act(obs, deterministic=True)
                obs, r, term, trunc = game.step(a, np.zeros(2))
                ret += r
                done = term or trunc
            rets.append(ret)
        out[str(m)] = float(np.mean(rets))
    return out


def force_profile(pro, adv, mode, force_bound, steps, seed, angle_threshold=0.1):
    """Mechanism check: mean disturbance magnitude with |pole angle| above the threshold, divided by the mean below it."""
    rng = np.random.default_rng(seed)
    game = PendulumGame(force_bound=force_bound, seed=seed)
    obs = game.obs
    hi, lo = [], []
    for _ in range(steps):
        a_p, _, _ = pro.act(obs, deterministic=True)
        a_a = adv.act(obs, deterministic=True)[0] if mode == "rarl" else rng.uniform(-1, 1, 2)
        mag = float(np.linalg.norm(np.clip(a_a, -1.0, 1.0) * force_bound))
        (hi if abs(obs[1]) > angle_threshold else lo).append(mag)
        obs, _, term, trunc = game.step(a_p, a_a)
        if term or trunc:
            obs = game.reset()
    if not hi or not lo:
        return {"ratio": None, "n_high": len(hi), "n_low": len(lo)}
    return {"ratio": float(np.mean(hi) / np.mean(lo)), "n_high": len(hi), "n_low": len(lo)}


def robust_score(curve, heavy_scales):
    """Primary endpoint: mean return over the heavy-mass multipliers, in [0, 1000]."""
    return float(np.mean([curve[str(m)] for m in heavy_scales]))


if __name__ == "__main__":
    import sys
    print(json.dumps(evaluate(train(sys.argv[1], int(sys.argv[2]), 2, 512, 1.0), [1.0], 1, 0)))
