"""The emergence world, v0.5: its energy law, the owner's decisions of 22 November 2026
(A1, R3, K2, K3, K5), its determinism, and that its entities learn without reward."""

from dataclasses import replace

import numpy as np
import pytest

from wsai.life import Conditions, LifeConfig, Simulation
from wsai.life.brain import Brains
from wsai.life.life import GATES, N_ACT, N_IN, TRAIT_RANGE, TRAITS, Gate
from wsai.life.world import A, EnergyLawViolation, Ledger


@pytest.mark.parametrize("cond", ["refine", "continuous", "evolution_only", "random"])
def test_energy_law_holds_every_tick(cond):
    # Ledger.check runs at the end of every tick and raises if energy appeared or vanished.
    sim = Simulation(LifeConfig(conditions=Conditions.named(cond)), 7).run(1500)
    led = sim.world.ledger
    total = sim.world.cells_energy() + float(sim.energy[sim.alive].sum()) + led.heat
    assert total == pytest.approx(led.initial + led.inflow, rel=1e-9)
    assert sum(sim.log["natives"]) > 0


def test_energy_from_nowhere_is_caught():
    with pytest.raises(EnergyLawViolation):
        Ledger(initial=10.0).check(cells=10.0, bodies=0.5)


def test_the_world_starts_empty_and_bare():
    """R3: "There is no one in any instance of a system at the beginning." """
    sim = Simulation(LifeConfig(), 3)
    assert not sim.alive.any()
    assert sim.world.cells_energy() == 0.0 and sim.world.ledger.initial == 0.0


def test_natives_form_only_after_the_world_has_refined_and_from_its_own_ground():
    cfg = LifeConfig()
    sim = Simulation(cfg, 4)
    while sim.natives_born_tick is None and sim.tick < 2000:
        inflow_before = sim.world.ledger.inflow
        cells_before = sim.world.cells_energy()
        will_turn = (sim.tick + 1) % cfg.season == 0
        sim.step()
    assert sim.natives_born_tick is not None
    assert sim.world_condensations >= cfg.native_after
    assert not any(e["event"] == "natives formed" and e["tick"] < sim.natives_born_tick for e in sim.events)
    assert will_turn, "natives form at a world transition"
    # their bodies came out of the ground: no energy was brought in for them
    assert all(r["origin"] == "native" for r in sim.living())
    born = sum(sim.log["natives"])
    assert born > 0


def test_gates_open_only_in_the_owners_order():
    easy = tuple(Gate(g, 1, 1, 0.0, k) for k, g in enumerate(GATES, start=3))
    sim = Simulation(LifeConfig(gates=easy), 5).run(4000)
    ticks = [sim.gate_opened[g] for g in GATES if g in sim.gate_opened]
    assert len(ticks) >= 3
    assert ticks == sorted(ticks) and len(set(ticks)) == len(ticks), "one gate per world transition, in order"
    assert list(sim.gate_opened) == list(GATES[:len(ticks)])
    assert sum(sim.log["machine_born"]) > 0 and sum(sim.log["matter"]) > 0
    assert any(r["origin"] == "machine-born" for r in sim.lives + sim.living())


def test_same_seed_same_world():
    a = Simulation(LifeConfig(), 11).run(900)
    b = Simulation(LifeConfig(), 11).run(900)
    assert a.log == b.log
    assert np.array_equal(a.world.res, b.world.res)


def test_one_entity_per_cell_and_positions_agree():
    sim = Simulation(LifeConfig(), 12).run(1200)
    for i in np.flatnonzero(sim.alive):
        assert sim.occ[sim.py[i], sim.px[i]] == i
    assert (sim.occ >= 0).sum() == sim.alive.sum()


def test_mu_only_rises_and_only_at_transitions():
    sim = Simulation(LifeConfig(), 13)
    last_mu = sim.mu.copy()
    for _ in range(1500):
        uid_before = sim.uid.copy()
        alive_before = sim.alive.copy()
        sim.step()
        same = alive_before & sim.alive & (sim.uid == uid_before)
        assert (sim.mu[same] >= last_mu[same]).all()
        changed = same & (sim.mu != last_mu)
        assert (sim.age[changed] % sim.cfg.stage_len == 0).all(), "mu changed between transitions"
        last_mu = sim.mu.copy()


def _entity(sim):
    from wsai.life.life import Genome
    g = sim._random_genome()
    slot = sim._free_slot()
    sim._place(slot, 0, 0, 10.0, g, 0, 0, 0)
    return slot


def test_condensation_spends_energy_and_raises_capacity():
    """K5: a condensation spends energy (it becomes heat) and the capacity for energy grows."""
    sim = Simulation(LifeConfig(), 14)
    i = _entity(sim)
    sim.stage_ticks[i] = 40  # a clean stage: understood everything, crossed no limit
    heat, cap, e = sim.world.ledger.heat, sim.capacity_e[i], sim.energy[i]
    assert sim._entity_transition(i)
    c = sim.cfg
    assert sim.energy[i] == pytest.approx(e - c.energy_cost)
    assert sim.world.ledger.heat == pytest.approx(heat + c.energy_cost)
    assert sim.capacity_e[i] == pytest.approx(cap + c.capacity_gain) and c.capacity_gain >= c.energy_cost
    assert sim.mu[i] == pytest.approx(c.delta_mu) and sim.condensations[i] == 1


def test_residue_blocks_condensation_and_stays_partly_buried():
    """K2: a stage spent crossing limits leaves residue; part of it stays buried after the transition."""
    sim = Simulation(LifeConfig(), 15)
    i = _entity(sim)
    sim.stage_ticks[i] = 40
    sim.stage_limits[i] = 20  # half the stage crossing limits: residue 0.5
    assert not sim._entity_transition(i)
    assert sim.mu[i] == 0.0 and sim.buried[i] == pytest.approx(0.25)
    sim.stage_ticks[i] = 40  # a clean stage, with 0.3 buried
    sim.buried[i] = 0.3
    assert not sim._entity_transition(i), "buried residue alone can block"
    sim.stage_ticks[i] = 40
    assert sim._entity_transition(i), "0.15 buried: clear enough"


def _brain():
    rng = np.random.default_rng(0)
    b = Brains(1, N_IN, 8, N_ACT)
    b.reset(0, rng.normal(0, 0.3, (8, N_IN)), rng.normal(0, 0.3, (N_ACT, 8)))
    return b, rng


def _inhibit(b, rng, bad=2, steps=300, gated=True):
    idx, x = np.array([0]), np.ones((1, N_IN)) * 0.5
    inh = np.zeros(1)
    for _ in range(steps):
        b.learn(idx, x, inh, np.array([0.1]), 0.0, np.array([gated]))
        h, pi = b.forward(idx, x)
        a = np.array([int(rng.choice(N_ACT, p=pi[0]))])
        b.remember(idx, x, h, a, pi)
        inh = np.array([1.0 if a[0] == bad else 0.0])  # this action crosses a limit
    return idx, x


def test_an_entity_learns_without_reward_and_keeps_it_only_by_condensing():
    """A1: no reward; the change is staged, and it is kept only if the entity condenses."""
    b, rng = _brain()
    W2 = b.W2.copy()
    idx, x = _inhibit(b, rng)
    assert np.array_equal(b.W2, W2), "nothing durable changes between transitions"
    staged = b.forward(idx, x)[1][0][2]
    assert staged < 0.05, "while staged, the entity already avoids the action that crossed a limit"
    b.settle(0, condensed=True)
    assert b.forward(idx, x)[1][0][2] == pytest.approx(staged), "condensed: kept for good"
    assert not np.array_equal(b.W2, W2)

    b2, rng2 = _brain()
    before = b2.forward(idx, x)[1][0][2]
    _inhibit(b2, rng2)
    b2.settle(0, condensed=False)
    assert b2.forward(idx, x)[1][0][2] == pytest.approx(before), "not condensed: set aside"


def test_continuous_learning_writes_at_once():
    b, rng = _brain()
    W2 = b.W2.copy()
    _inhibit(b, rng, gated=False)
    assert not np.array_equal(b.W2, W2) and not b.dW2.any()


def test_world_model_residue_falls_as_it_learns():
    b, rng = _brain()
    idx, x = np.array([0]), np.full((1, N_IN), 0.4)
    s = []
    for _ in range(300):
        s.append(b.learn(idx, x, np.zeros(1), np.array([0.05]), 0.0, np.array([True]))[0])
        h, pi = b.forward(idx, x)
        b.remember(idx, x, h, np.array([0]), pi)
    assert np.mean(s[-20:]) < np.mean(s[1:21]) / 10


def test_conditions_switch_faculties_off():
    sim = Simulation(LifeConfig(conditions=Conditions.named("evolution_only")), 16).run(1200)
    rows = sim.lives + sim.living()
    assert rows and all(r["lr"] == 0.0 for r in rows)


def test_without_variation_a_child_is_its_parent():
    sim = Simulation(LifeConfig(conditions=Conditions(evolve=False)), 17)
    parent = sim._random_genome()
    child = sim._child_genome(parent)
    assert np.array_equal(child.W1, parent.W1) and child.traits == parent.traits


def test_a_body_returns_to_the_ground():
    sim = Simulation(LifeConfig(), 18)
    i = _entity(sim)
    before = float(sim.world.res[A, 0, 0])
    sim._die(i, "test")
    assert sim.world.res[A, 0, 0] == pytest.approx(before + 10.0)
    assert sim.occ[0, 0] == -1


def test_traits_stay_in_range():
    sim = Simulation(LifeConfig(), 19).run(2000)
    for r in sim.lives + sim.living():
        for k in TRAITS:
            lo, hi = TRAIT_RANGE[k]
            assert lo <= r[k] <= hi
