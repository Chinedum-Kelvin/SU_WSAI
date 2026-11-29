"""v0.9.1: the four-force tick (Part D), the switch by signed update (G3), and the fixes promised in the
review of pull request 3. Each test names the owner's call or the review point it holds the code to."""

import math

import numpy as np
import pytest

from wsai.life import forces
from wsai.life.life import STAY, LifeConfig, Simulation
from wsai.su import govern, gravity, habitability, physics
from wsai.su.cosmos import SU
from wsai.su.door import Door

from test_su import grown, small_planes
from test_su_v07 import entered


def lived(cfg: LifeConfig, seed: int = 3, ticks: int = 700) -> Simulation:
    return Simulation(cfg, seed).run(ticks)


# ---------------- Part D: where it runs ----------------

def test_the_tick_is_on_in_every_su_world_and_off_in_experiment_worlds():
    su = SU.start(None, small_planes())
    assert all(u.sim.cfg.four_force for u in su.universes.values())  # B9: the SU's worlds
    assert not LifeConfig().four_force  # the v0.5 and v0.8 experiment worlds stay as they are


def test_a_world_with_the_tick_replays_exactly_and_its_energy_balances():
    a = lived(LifeConfig(four_force=True, rub_off_rate=0.02), seed=5, ticks=900)  # the ledger is checked each tick
    b = lived(LifeConfig(four_force=True, rub_off_rate=0.02), seed=5, ticks=900)
    assert a.log["pop"] == b.log["pop"] and np.array_equal(a.energy, b.energy)
    assert a.alive.any() and a.ff_maps  # beings live under it, and locales hold maps


# ---------------- Part D: gravity accepts, strong fixes ----------------

def _one_being(**cfg):
    s = lived(LifeConfig(four_force=True, rub_off_rate=0.02, **cfg), seed=3, ticks=700)
    idx = np.flatnonzero(s.alive)[:1]
    return s, idx


def test_a_proposal_the_map_refuses_leaves_the_being_in_its_last_state():
    s, idx = _one_being(ff_pull=1.0)
    i = int(idx[0])
    s.last_act[i] = STAY
    s.tick = 1  # not a refresh tick
    key = forces._locale(s, i)
    s.ff_maps = {key: np.eye(8)[STAY]}  # the locale's map allows only staying
    s.ff_pull_i[i], s.ff_repel_i[i] = 1.0, 0.0
    pi = np.full((1, 8), 1 / 8)
    out = forces.tick(s, idx, pi, np.array([5]), np.zeros(1))  # it proposes to eat
    assert out[0] == STAY  # N110: refused, the strong force keeps it as it was


def test_a_proposal_the_map_welcomes_is_done():
    s, idx = _one_being(ff_pull=1.0)
    i = int(idx[0])
    s.last_act[i] = STAY
    s.tick = 1
    s.ff_maps = {forces._locale(s, i): np.eye(8)[5]}  # the map favours eating
    s.ff_pull_i[i], s.ff_repel_i[i] = 1.0, 0.0
    out = forces.tick(s, idx, np.full((1, 8), 1 / 8), np.array([5]), np.zeros(1))
    assert out[0] == 5


def test_a_repelled_being_is_free_to_move_out_and_held_from_everything_else():
    s, idx = _one_being()
    i = int(idx[0])
    s.last_act[i] = STAY
    s.tick = 1
    s.ff_maps = {(99, 99): np.full(8, 1 / 8)}  # no map for its own locale (and no refresh this tick)
    s.ff_pull_i[i], s.ff_repel_i[i] = 0.0, 1.0
    pi = np.full((1, 8), 1 / 8)
    assert forces.tick(s, idx, pi, np.array([1]), np.zeros(1))[0] == 1  # a move is accepted
    assert forces.tick(s, idx, pi, np.array([5]), np.zeros(1))[0] == STAY  # eating here is not


# ---------------- Part D: dominance, both sides (B6, N72) ----------------

def test_energy_bands_follow_the_recorded_rule():
    E, b = 2.0, 0.5
    assert forces._band(math.log10(1.0), E, b) == "below"  # equal strength: assimilated
    assert forces._band(math.log10(100.0), E, b) == "at"  # two orders: the locale conforms to it
    assert forces._band(math.log10(1000.0), E, b) == "above"  # beyond: repelled


def test_refresh_sets_pull_and_push_from_strength_and_information(monkeypatch):
    s = lived(LifeConfig(four_force=True, rub_off_rate=0.02), seed=3, ticks=700)
    alive = [int(i) for i in np.flatnonzero(s.alive)]
    a, b, c = alive[:3]
    for i in (a, b, c):  # the three share one locale
        s.pi_x[i], s.pi_y[i] = 0, 0
    others = [i for i in alive if i not in (a, b, c)]
    for i in others:
        s.pi_x[i], s.pi_y[i] = 40, 40
    S = {i: 0.0 for i in alive}
    S[a] = 500.0  # far beyond two orders of its neighbours
    monkeypatch.setattr(forces, "strengths", lambda sim: (S, dict(S), 0))
    s.res_recent[:] = 0.1
    forces.refresh(s)
    wI = s.cfg.ff_info_weight
    assert math.isclose(s.ff_repel_i[a], 1.0 - wI)  # energy: repelled; information: assimilated
    assert math.isclose(s.ff_pull_i[a], wI)
    assert math.isclose(s.ff_pull_i[b], 1.0) and s.ff_repel_i[b] == 0.0  # an ordinary neighbour: assimilated
    s.res_recent[c] = 50.0  # its world model is far behind its locale's: more than an order of information
    forces.refresh(s)
    assert math.isclose(s.ff_repel_i[c], wI) and math.isclose(s.ff_pull_i[c], 1.0 - wI)


# ---------------- Part D: flattening (B13, condensation both ways) ----------------

def _group_world(monkeypatch):
    s = lived(LifeConfig(four_force=True, rub_off_rate=0.02), seed=3, ticks=700)
    alive = [int(i) for i in np.flatnonzero(s.alive)]
    g = alive[:3]
    inst = {i: {"authority": 1.0, "wealth": 1.0, "power": 1.0, "S1": 1.0} for i in alive}
    monkeypatch.setattr(gravity, "instruments", lambda sim: inst)
    monkeypatch.setattr(gravity, "accord_groups", lambda sim: [g] + [[i] for i in alive if i not in g])
    for i in alive:
        s.pi_x[i], s.pi_y[i] = (0, 0) if i in g else (40, 40)
    return s, g, alive


def test_a_group_that_keeps_refining_holds_its_power_law_strength(monkeypatch):
    s, g, alive = _group_world(monkeypatch)
    s.cond_recent[:] = 1.0
    S, _, flat = forces.strengths(s)
    assert flat == 0 and math.isclose(sum(S[i] for i in g), gravity.group_strength([1.0] * 3))


def test_a_group_whose_members_stall_is_flattened_to_a_mass(monkeypatch):
    s, g, alive = _group_world(monkeypatch)
    s.cond_recent[:] = 1.0
    s.cond_recent[g] = 0.1  # inside: under half the realm's rate
    S, _, flat = forces.strengths(s)
    assert flat == 1 and all(S[i] == 1.0 for i in g)  # each counts only its own S1


def test_a_group_whose_neighbours_stall_is_flattened_too(monkeypatch):
    s, g, alive = _group_world(monkeypatch)
    s.cond_recent[:] = 1.0
    near = [i for i in alive if i not in g][:3]
    for i in near:
        s.pi_x[i], s.pi_y[i] = 0, 0  # they share the group's locale
        s.cond_recent[i] = 0.2  # outside: slower than the realm's
    S, _, flat = forces.strengths(s)
    assert flat == 1


# ---------------- Part D: weak, the rate of interaction with others (N109) ----------------

def test_the_weak_force_sets_how_often_a_being_interacts_with_others(monkeypatch):
    s = lived(LifeConfig(four_force=True, rub_off_rate=0.02), seed=3, ticks=700)
    s.cfg.ff_weak_floor = 0.0
    monkeypatch.setattr(forces, "weak_rate", lambda sim, i: 0.0)
    before = (s.gave.copy(), s.exchanges["light"])
    idx = np.flatnonzero(s.alive)
    x = s._senses(idx)
    s._exchange(idx, x, [(k, 5) for k in range(len(idx))])
    assert (s.gave == before[0]).all() and s.exchanges["light"] == before[1]
    monkeypatch.setattr(forces, "weak_rate", lambda sim, i: 1.0)
    s._exchange(idx, x, [(k, 5) for k in range(len(idx))])
    assert s.exchanges["light"] > before[1]


# ---------------- G3: a signed switch ----------------

def test_a_switch_needs_the_owners_signature_and_is_recorded():
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    from wsai.data import chain as ch

    owner = Ed25519PrivateKey.generate()
    su = SU.start(None, small_planes(), owner_public=ch.public_hex(owner))
    su.law_descent = False  # as an SU saved before v0.9 wakes
    patch = {"kind": "switch", "set": {"law_descent": True}, "source": "the owner (su switch)"}
    with pytest.raises(govern.Refused, match="signature"):
        su.update(patch)
    assert su.law_descent is False
    e = su.update(govern.sign_patch(patch, owner))
    assert su.law_descent is True and e["by"] == "the owner, signed" and e["layer"] == "ground"
    assert su.chain.entries[-1]["body"]["kind"] == "switch"
    su.update(govern.sign_patch({"kind": "switch", "set": {"four_force": False}}, owner))
    assert not any(u.sim.cfg.four_force for u in su.universes.values())
    with pytest.raises(ValueError):
        su.update(govern.sign_patch({"kind": "switch", "set": {"cost_live": 0.1}}, owner))


def test_a_switch_holds_in_universes_opened_later_and_an_older_save_keeps_the_tick_off():
    su = SU.start(None, small_planes())
    su.update({"kind": "switch", "set": {"four_force": False, "refine_feeding": False}})
    u = su._open_universe("configurative")
    assert not u.sim.cfg.four_force and not u.sim.cfg.refine_feeding  # review of pull request 6
    d = su._open_universe("configurative", mother=su.universes["configurative:0"])
    assert not d.sim.cfg.four_force
    from dataclasses import replace

    old = SU.start(None, small_planes())
    for v in old.universes.values():  # as an SU saved before v0.9.1 wakes: its worlds never had the tick
        v.sim.cfg = replace(v.sim.cfg, four_force=False)
    del old.switches
    old.upgrade()
    assert not old._open_universe("configurative").sim.cfg.four_force


# ---------------- the review of pull request 3 ----------------

def test_authority_counts_each_being_reached_once():
    s = lived(LifeConfig(rub_off_rate=0.02), seed=3, ticks=700)
    idx = np.flatnonzero(s.alive)
    s.gave[:] = 0
    s.reach[:] = 0
    s.reached = [set() for _ in s.reached]
    x = s._senses(idx)
    for _ in range(3):
        s._exchange(idx, x, [(0, 5)])
    i = int(idx[0])
    assert s.gave[i] >= 3 * s.reach[i] > 0  # the same neighbours, three times: reached once each
    assert s.reach[i] == len(s.reached[i])


def test_bonds_with_beings_no_longer_here_are_let_go():
    s = lived(LifeConfig(rub_off_rate=0.02), seed=3, ticks=700)
    i = int(np.flatnonzero(s.alive)[0])
    s.bonds[i][10 ** 9] = 5  # a being that is not here
    s.reached[i].add(10 ** 9)
    n = int(s.reach[i])
    s._prune_bonds()
    assert 10 ** 9 not in s.bonds[i] and 10 ** 9 not in s.reached[i] and s.reach[i] == n


def test_a_crossing_carries_influence_and_what_refinement_won():
    s = lived(LifeConfig(refine_feeding=True, rub_off_rate=0.02), seed=4, ticks=600)
    i = int(np.flatnonzero(s.alive)[0])
    s.gave[i], s.reach[i], s.upkeep[i], s.bite_f[i] = 7, 4, 0.8, 1.2
    rec = s.export_entity(i)
    t = Simulation(LifeConfig(refine_feeding=True), 9)
    j = t.import_entity(rec)
    assert (t.gave[j], t.reach[j], t.upkeep[j], t.bite_f[j]) == (7, 4, 0.8, 1.2)


def test_a_seed_sent_down_carries_what_its_source_won_in_feeding():
    su = grown(6)
    hi = max(su.universes.values(), key=lambda u: (su.planes[u.plane].rank, int(u.sim.alive.sum())))
    lo = next(v for v in su.universes.values() if su.higher(hi, v))
    slot = int(np.flatnonzero(hi.sim.alive)[0])
    hi.sim.upkeep[slot], hi.sim.bite_f[slot] = 0.7, 1.3
    ev = su.seed_down(hi, slot, lo)
    assert ev is not None
    assert (lo.sim.upkeep[ev["slot"]], lo.sim.bite_f[ev["slot"]]) == (0.7, 1.3)
    su.check_energy()


def test_a_twin_keeps_what_its_refinement_won_when_it_wakes_and_returns():
    su, d, u, t = entered("Keeper")
    b = d.beings[t]
    u.sim.upkeep[b.slot], u.sim.bite_f[b.slot] = 0.75, 1.25
    d.leave(t)
    assert (b.upkeep, b.bite) == (0.75, 1.25)
    assert d.enter("Keeper", token=t)["ok"]
    v = su.universes[b.universe]
    assert (v.sim.upkeep[b.slot], v.sim.bite_f[b.slot]) == (0.75, 1.25)


def test_habitability_counts_condensing_and_birth_among_the_costs():
    s = lived(LifeConfig(refine_feeding=True, rub_off_rate=0.02), ticks=900)
    r = habitability.report(s, window=800)
    assert r["H"] is not None and r["H_living"] is not None and r["H"] < r["H_living"]


def test_the_physics_totals_count_laws_and_each_law_has_its_own_vote():
    su = SU.start(None, small_planes())
    mother = su.universes["configurative:0"]
    su.planes["configurative"].law_sigma = 0.6
    for _ in range(3):
        su._open_universe("configurative", mother=mother)
    r = physics.report(su)
    assert r["laws_born"] == sum(len(b["laws"]) for b in su.born_laws) >= r["daughters_with_new_laws"]
    for b in su.born_laws:
        assert set(b["council"]) == set(b["laws"])  # one vote for each law
        assert set(b["manifest"]) | set(b["not_taken_up"]) == set(b["laws"])


def test_a_universe_marks_itself_as_having_seeded_only_once_a_daughter_opened(monkeypatch):
    su = grown(10)
    p = su.planes["configurative"]
    p.max_active = 9
    u = next(v for v in su.universes.values() if v.plane == "configurative" and (v.sim.alive & (v.sim.origin == 0)).any())
    u.last_seeded = before = u.sim.tick - p.birth_every
    monkeypatch.setattr(su, "_open_universe", lambda plane, mother=None: None)
    su._maybe_birth(u)
    assert u.last_seeded == before


def test_a_plane_law_update_widens_the_range_of_values_had():
    su = SU.start(None, small_planes())
    lo, hi = su.law_range["cost_live"]
    new = round(hi * 1.4, 6)
    su.update({"kind": "plane_laws", "plane": "configurative", "set": {"cost_live": new}, "scope": "all",
               "source": "test", "evidence": "test"})
    assert su.law_range["cost_live"][1] == new


def test_each_map_is_held_with_the_locale_it_was_drawn_in_and_beings_are_listed():
    s = lived(LifeConfig(four_force=True, rub_off_rate=0.02), seed=3, ticks=700)
    i = int(np.flatnonzero(s.alive)[0])
    s.px[i] = (s.pi_x[i] + 30) % s.cfg.width  # it moved after drawing its map
    assert gravity.locale_of(s, i) == (int(s.pi_x[i]) // gravity.LOCALE, int(s.pi_y[i]) // gravity.LOCALE)
    rows = gravity.beings(s)
    assert len(rows) == int(s.alive.sum())
    assert {"uid", "locale", "S1", "S", "group", "alignment", "pull", "repel"} <= set(rows[0])


def test_keygen_never_overwrites_a_key_already_there(tmp_path):
    from wsai.data import chain as ch

    priv, pub = ch.keygen("owner", tmp_path)
    before = priv.read_bytes()
    with pytest.raises(FileExistsError):
        ch.keygen("owner", tmp_path)
    assert priv.read_bytes() == before  # the key your records trust is kept


# ---------------- decision 17 (b): your key, in a new SU and in one already running ----------------

def test_an_su_without_a_key_takes_one_once_and_then_needs_its_signature():
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    from wsai.data import chain as ch

    su = SU.start(None, small_planes())  # started before the owner had a key
    owner, other = Ed25519PrivateKey.generate(), Ed25519PrivateKey.generate()
    e = su.set_owner({"kind": "owner_key", "public": ch.public_hex(owner)})
    assert su.owner_public == ch.public_hex(owner) and "first key" in e["by"]
    assert su.chain.entries[-1]["body"]["kind"] == "owner_key"
    patch = {"kind": "plane_laws", "plane": "creative", "set": {"delta_mu": 0.02}}
    with pytest.raises(govern.Refused, match="signature"):
        su.update(patch)  # from now on a natural-law change needs the owner
    su.update(govern.sign_patch(patch, owner))
    with pytest.raises(govern.Refused, match="replaces"):
        su.set_owner({"kind": "owner_key", "public": ch.public_hex(other)})  # no one can swap the key unsigned
    with pytest.raises(govern.Refused):
        su.set_owner(govern.sign_patch({"kind": "owner_key", "public": ch.public_hex(other)}, other))
    e = su.set_owner(govern.sign_patch({"kind": "owner_key", "public": ch.public_hex(other)}, owner))
    assert su.owner_public == ch.public_hex(other) and e["replaces"] == ch.public_hex(owner)


def test_su_start_refuses_to_begin_without_the_owners_key(tmp_path, monkeypatch):
    from wsai import cli

    monkeypatch.chdir(tmp_path)
    with pytest.raises(SystemExit, match="no owner key"):
        cli.main(["su", "start", "--offline", "--state", str(tmp_path / "st")])
    assert not (tmp_path / "st" / "world.pkl").exists()


def test_an_older_save_keeps_what_its_universes_and_recorded_switches_say():
    su = SU.start(None, small_planes())  # every universe runs the tick
    del su.switches
    su.upgrade()
    assert su.switches["four_force"] is True  # read from its universes (review of pull request 7)
    su2 = SU.start(None, small_planes())
    su2.update({"kind": "switch", "set": {"refine_feeding": False}})
    del su2.switches
    su2.upgrade()
    assert su2.switches["refine_feeding"] is False  # the recorded switch wins


def test_keygen_takes_back_a_half_made_pair_so_a_retry_works(tmp_path, monkeypatch):
    import os as _os

    from wsai.data import chain as ch

    real = _os.open
    calls = {"n": 0}

    def flaky(path, flags, mode=0o777):
        calls["n"] += 1
        if str(path).endswith(".pub"):
            raise OSError("disk full")
        return real(path, flags, mode)

    monkeypatch.setattr(ch.os, "open", flaky)
    with pytest.raises(OSError):
        ch.keygen("owner", tmp_path)
    assert not (tmp_path / "owner.key").exists()
    monkeypatch.setattr(ch.os, "open", real)
    priv, pub = ch.keygen("owner", tmp_path)
    assert priv.exists() and pub.exists()


def test_an_owner_key_must_be_a_whole_ed25519_key():
    su = SU.start(None, small_planes())
    for bad in ("ab" * 31 + "  ", "zz" * 32, "ab" * 31):
        with pytest.raises(ValueError):
            su.set_owner({"kind": "owner_key", "public": bad})
    assert su.owner_public is None


def test_keygen_takes_back_a_half_written_public_key_too(tmp_path, monkeypatch):
    import os as _os

    from wsai.data import chain as ch

    real = _os.fdopen
    calls = {"n": 0}

    class Boom:
        def __init__(self, f):
            self.f = f

        def __enter__(self):
            return self

        def __exit__(self, *exc):
            self.f.close()
            return False

        def write(self, data):
            raise OSError("disk full")

    def second_fails(fd, mode="r", *a, **k):
        calls["n"] += 1
        f = real(fd, mode, *a, **k)
        return Boom(f) if calls["n"] == 2 else f

    monkeypatch.setattr(ch.os, "fdopen", second_fails)
    with pytest.raises(OSError):
        ch.keygen("owner", tmp_path)
    assert not (tmp_path / "owner.key").exists() and not (tmp_path / "owner.pub").exists()
