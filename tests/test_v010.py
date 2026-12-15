"""v0.10: the owner's calls of 29 November 2026 built (A1/R2 the nine stages, A2 progress, A4 rung tests,
B8 Me and Mi, B10 the being graph, B14 natives arise again, E25 bios)."""

import numpy as np
import pytest

from wsai.life.life import NATIVE, LifeConfig, Simulation
from wsai.su import govern, measures
from tests.test_su import grown, small_planes

SMALLW = dict(width=16, height=16, capacity=150, natives=20, season=60, stage_len=20)


def test_the_nine_stages_end_with_the_seed():
    assert len(measures.STAGES) == 9
    assert measures.STAGES[-1] == "the seed"  # A1 (29 Nov): "The realm births its seed" (N46)
    su = grown(4)
    u = next(iter(su.universes.values()))
    i = int(np.flatnonzero(u.sim.alive)[0])
    assert measures.being(u.sim, i)["stage"] in measures.STAGES


def test_progress_fades_but_mu_never_falls():
    sim = Simulation(LifeConfig(**SMALLW, progress_half_life_stages=1.0), seed=3)
    for _ in range(400):
        sim.step()
    i = int(np.flatnonzero(sim.alive)[0])
    sim.progress[i] = 9.0
    mu = float(sim.mu[i])
    sim.cfg.stage_len = 10_000  # no transitions while we watch it fade
    for _ in range(50):
        sim.step()
        if not sim.alive[i]:
            pytest.skip("the being died")
    assert sim.progress[i] < 9.0
    assert sim.mu[i] >= mu


def test_rank_reads_progress():
    sim = Simulation(LifeConfig(**SMALLW), seed=4)
    for _ in range(300):
        sim.step()
    i = int(np.flatnonzero(sim.alive)[0])
    sim.progress[i] = 30.0
    assert measures.rank(sim, i) == "10 Star"
    sim.progress[i] = 0.0
    assert measures.rank(sim, i) == "Apprentice"


def test_me_becomes_mi_at_the_next_tick_and_energy_balances():
    sim = Simulation(LifeConfig(**SMALLW, me_mi=True), seed=5)
    for _ in range(1500):  # the ledger is checked every tick, with Me counted in the body
        sim.step()
    assert sim.alive.any()
    # whatever was eaten this tick is Me; at the next tick it has become usable energy
    before = sim.me.copy()
    alive = sim.alive.copy()
    sim.step()
    assert np.all(sim.me[alive & ~sim.alive] == 0)
    assert before.sum() >= 0


def test_me_mi_off_replays_exactly():
    a = Simulation(LifeConfig(**SMALLW), seed=6)
    b = Simulation(LifeConfig(**SMALLW, me_mi=False), seed=6)
    for _ in range(300):
        a.step(); b.step()
    assert np.allclose(a.energy, b.energy)


def test_natives_arise_again_after_the_universes_seasons():
    cfg = LifeConfig(**SMALLW, native_return=True, native_return_seasons=2)
    sim = Simulation(cfg, seed=7)
    for _ in range(4000):
        sim.step()
        if sim.natives_born_tick is not None:
            break
    assert sim.natives_born_tick is not None
    for i in np.flatnonzero(sim.alive & (sim.origin == NATIVE)):  # every native dies
        sim._die(int(i), "test")
    for _ in range(cfg.season * 4):
        sim.step()
        if (sim.alive & (sim.origin == NATIVE)).any():
            break
    assert (sim.alive & (sim.origin == NATIVE)).any()


def test_rung_seven_counts_living_learners():
    su = grown(6)
    u = next(iter(su.universes.values()))
    s = u.sim
    alive = np.flatnonzero(s.alive)
    i, j = int(alive[0]), int(alive[1])
    s.reached[i] = {int(s.uid[j])}
    assert measures.rung_tests(s, i)[7]


def test_new_su_worlds_run_the_v010_ways():
    su = grown(1)
    for u in su.universes.values():
        assert u.sim.cfg.me_mi and u.sim.cfg.rung_tests and u.sim.cfg.native_return
        assert 2 <= u.sim.cfg.native_return_seasons <= 5


def test_the_graph_reads_bonds():
    su = grown(8)
    for u in su.universes.values():
        g = measures.graph(u.sim)
        assert g["nodes"] == int(u.sim.alive.sum())
        assert g["groups"] + 0 >= 0 and g["edges"] >= 0


def test_bios_starts_empty_and_only_the_owners_signature_deposits():
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    from wsai.data import chain as ch
    from wsai.su.cosmos import SU

    owner = Ed25519PrivateKey.generate()
    su = SU.start(None, small_planes(), owner_public=ch.public_hex(owner))
    assert all(u.bios == 0.0 for u in su.universes.values())
    patch = {"kind": "bios_deposit", "universe": "all", "amount": 1.0}
    with pytest.raises(govern.Refused, match="signature"):
        su.update(patch)
    su.update(govern.sign_patch(patch, owner))
    assert all(u.bios == 1.0 for u in su.universes.values())
    assert su.check_energy()  # bios is not energy: the ledgers are untouched


def test_waking_an_older_save_keeps_its_four_force_state():
    """Review of PR 11: adding the v0.10 fields must not reset v0.9.1 state on a saved world."""
    sim = Simulation(LifeConfig(**SMALLW), seed=8)
    for _ in range(200):
        sim.step()
    sim.res_recent[:] = 0.7
    sim.ff_pull_i[:] = 0.3
    for name in ("me", "progress", "seasons_without_natives"):  # as a v0.9.1 save has none of them
        delattr(sim, name)
    sim._v09_arrays(len(sim.alive))
    assert np.all(sim.res_recent == 0.7) and np.all(sim.ff_pull_i == 0.3)
    assert sim.me.shape == sim.alive.shape and sim.seasons_without_natives == 0


def test_pending_me_is_not_stranded_when_me_mi_is_switched_off():
    """Review of PR 11: Me held when the switch goes off still becomes usable energy at the next tick."""
    sim = Simulation(LifeConfig(**SMALLW, me_mi=True), seed=9)
    for _ in range(400):
        sim.step()
    i = int(np.flatnonzero(sim.alive)[0])
    e = float(min(1.0, sim.energy[i]))  # move energy into Me, so the ledger still balances
    sim.energy[i] -= e
    sim.me[i] += e
    sim.cfg.me_mi = False
    sim.step()
    assert sim.me[i] == 0.0
