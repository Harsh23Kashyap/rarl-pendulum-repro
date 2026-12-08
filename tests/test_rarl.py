import os
import sys

import numpy as np
import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))
import rarl  # noqa: E402
import train_one  # noqa: E402


def test_mass_scale_changes_only_pole():
    base = rarl.PendulumGame()
    heavy = rarl.PendulumGame(mass_scale=4.0)
    m0, m1 = base.env.unwrapped.model.body_mass, heavy.env.unwrapped.model.body_mass
    assert m1[heavy.pole] == pytest.approx(4.0 * m0[base.pole])
    others = [i for i in range(len(m0)) if i != base.pole]
    assert np.allclose(m0[others], m1[others])


def test_adversary_force_is_bounded_and_planar():
    g = rarl.PendulumGame(force_bound=10.0)
    g.step(np.zeros(1), np.array([5.0, -5.0]))
    f = g.data.xfrc_applied[g.pole]
    assert f[0] == 10.0 and f[2] == -10.0 and f[1] == 0.0 and not f[3:].any()


def test_baseline_applies_no_force():
    g = rarl.PendulumGame(force_bound=0.0)
    g.step(np.zeros(1), np.array([1.0, 1.0]))
    assert not g.data.xfrc_applied[g.pole].any()


def test_adversary_reward_is_negated():
    g = rarl.PendulumGame(force_bound=10.0)
    pro, adv = rarl.Agent(4, 1), rarl.Agent(4, 2)
    b, _ = rarl.rollout(g, pro, adv, 64, "adv", "rarl", np.random.default_rng(0))
    assert all(r in (-1.0, 0.0) for r in b["rew"]) and -1.0 in b["rew"] and np.array(b["act"]).shape == (64, 2)


def test_robust_score_averages_heavy_masses():
    assert rarl.robust_score({"12": 1000.0, "16": 0.0, "1": 5.0}, [12, 16]) == 500.0


def test_train_one_refuses_overwrite(tmp_path):
    p = tmp_path / "rec.json"
    p.write_text("{}")
    with pytest.raises(FileExistsError):
        train_one.open_new(str(p))


def test_extension_stops_on_broken_seal(monkeypatch, tmp_path):
    import run_extension
    monkeypatch.setattr(run_extension, "PKG", str(tmp_path))
    monkeypatch.setattr(run_extension, "check_seal", lambda pkg: ["changed: PROTOCOL.md"])
    with pytest.raises(SystemExit, match="seal check failed"):
        run_extension.main("extension")
    assert not (tmp_path / "results").exists()


def test_extension_refuses_existing_results(monkeypatch, tmp_path):
    import run_extension
    (tmp_path / "results" / "extension").mkdir(parents=True)
    monkeypatch.setattr(run_extension, "PKG", str(tmp_path))
    monkeypatch.setattr(run_extension, "check_seal", lambda pkg: [])
    with pytest.raises(SystemExit, match="refusing to overwrite"):
        run_extension.main("extension")
