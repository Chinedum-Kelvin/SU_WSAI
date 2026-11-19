"""The emergence world: its energy law, its determinism, and that its entities can learn."""

import numpy as np
import pytest

from wsai.life import Conditions, LifeConfig, Simulation
from wsai.life.brain import Brains
from wsai.life.life import N_ACT, N_IN, TRAITS
from wsai.life.world import A, EnergyLawViolation, Ledger


@pytest.mark.parametrize("cond", ["full", "no_curiosity", "evolution_only", "random"])
def test_energy_law_holds_every_tick(cond):
    # Ledger.check runs at the end of every tick and raises if energy appeared or vanished.
    sim = Simulation(LifeConfig(conditions=Conditions.named(cond)), 7).run(600)
    led = sim.world.ledger
    total = sim.world.cells_energy() + float(sim.energy[sim.alive].sum()) + led.heat
    assert total == pytest.approx(led.initial + led.inflow, rel=1e-9)
    assert sum(sim.log["births"]) > 0


def test_energy_from_nowhere_is_caught():
    with pytest.raises(EnergyLawViolation):
        Ledger(initial=10.0).check(cells=10.0, bodies=0.5)


def test_same_seed_same_world():
    a = Simulation(LifeConfig(), 11).run(300)
    b = Simulation(LifeConfig(), 11).run(300)
    assert a.log == b.log
    assert np.array_equal(a.world.res, b.world.res)


def test_one_entity_per_cell_and_positions_agree():
    sim = Simulation(LifeConfig(), 12).run(400)
    for i in np.flatnonzero(sim.alive):
        assert sim.occ[sim.py[i], sim.px[i]] == i
    assert (sim.occ >= 0).sum() == sim.alive.sum()


def test_conditions_switch_faculties_off():
    sim = Simulation(LifeConfig(conditions=Conditions.named("evolution_only")), 13).run(400)
    rows = sim.lives + sim.living()
    assert rows and all(r["lr"] == 0.0 and r["curiosity"] == 0.0 for r in rows)
    sim = Simulation(LifeConfig(conditions=Conditions.named("no_curiosity")), 13).run(200)
    assert all(r["curiosity"] == 0.0 for r in sim.lives + sim.living())


def test_without_variation_a_child_is_its_parent():
    sim = Simulation(LifeConfig(conditions=Conditions(evolve=False)), 14)
    parent = sim.genomes[int(np.flatnonzero(sim.alive)[0])]
    child = sim._child_genome(parent)
    assert np.array_equal(child.W1, parent.W1) and child.traits == parent.traits


def test_a_body_returns_to_the_ground():
    sim = Simulation(LifeConfig(), 15)
    i = int(np.flatnonzero(sim.alive)[0])
    x, y, e = int(sim.px[i]), int(sim.py[i]), float(sim.energy[i])
    before = float(sim.world.res[A, y, x])
    sim._die(i, "test")
    assert sim.world.res[A, y, x] == pytest.approx(before + e)
    assert sim.occ[y, x] == -1


def _bandit(curiosity=0.0, steps=400, good=2):
    rng = np.random.default_rng(0)
    b = Brains(1, N_IN, 8, N_ACT)
    b.reset(0, rng.normal(0, 0.3, (8, N_IN)), rng.normal(0, 0.3, (N_ACT, 8)))
    idx = np.array([0])
    x = np.ones((1, N_IN)) * 0.5
    r = np.zeros(1)
    for _ in range(steps):
        h, pi = b.forward(idx, x)
        b.learn(idx, x, h, r, np.array([0.1]), np.array([curiosity]))
        a = np.array([int(rng.choice(N_ACT, p=pi[0]))])
        b.remember(idx, x, h, a, pi)
        r = np.array([1.0 if a[0] == good else 0.0])
    return b.forward(idx, x)[1][0]


def test_an_entity_learns_in_life_without_a_teacher():
    pi = _bandit()
    assert pi[2] > 0.5, pi


def test_world_model_surprise_falls_as_it_learns():
    rng = np.random.default_rng(1)
    b = Brains(1, N_IN, 8, N_ACT)
    b.reset(0, rng.normal(0, 0.3, (8, N_IN)), rng.normal(0, 0.3, (N_ACT, 8)))
    idx, x = np.array([0]), np.full((1, N_IN), 0.4)
    s = []
    for _ in range(300):
        h, pi = b.forward(idx, x)
        s.append(b.learn(idx, x, h, np.zeros(1), np.array([0.05]), np.zeros(1))[0])
        b.remember(idx, x, h, np.array([0]), pi)
    assert np.mean(s[-20:]) < np.mean(s[1:21]) / 10


def test_traits_stay_in_range():
    sim = Simulation(LifeConfig(), 16).run(800)
    from wsai.life.life import TRAIT_RANGE
    for r in sim.lives + sim.living():
        for k in TRAITS:
            lo, hi = TRAIT_RANGE[k]
            assert lo <= r[k] <= hi
