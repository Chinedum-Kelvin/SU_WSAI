"""v0.11: beings who abstract (G5), tested by Condition 11 (N19)."""

import numpy as np

from wsai.su import abstraction, dimensions, domains, govern, realm, unity
from tests.test_su import grown


def test_condition_11_keeps_or_breaks_the_locales_invariant():
    locale = np.array([0.1, 0.6, 0.2, 0.1])
    assert abstraction.condition_11(np.array([0.2, 0.5, 0.2, 0.1]), locale)  # same most-possible act
    assert not abstraction.condition_11(np.array([0.7, 0.0, 0.2, 0.1]), locale, top_k=1)


def test_only_beings_who_predict_well_and_are_taken_up_abstract():
    su = grown(10)
    for u in su.universes.values():
        s = u.sim
        found = abstraction.find(s)
        for r in found:
            i = int(np.flatnonzero(s.uid == r["uid"])[0])
            assert s.res_recent[i] <= abstraction.RES_MAX and s.reach[i] >= abstraction.REACH_MIN
            assert r["kind"] in ("abstraction", "independent construction")
        alive = np.flatnonzero(s.alive)
        if len(alive):  # a being nobody took up never abstracts
            i = int(alive[0])
            s.reach[i] = 0
            assert i not in abstraction.candidates(s)


def test_abstraction_reads_only_and_changes_nothing():
    su = grown(6)
    u = next(iter(su.universes.values()))
    before = (u.sim.energy.copy(), u.sim.mu.copy())
    abstraction.find(u.sim)
    assert np.array_equal(before[0], u.sim.energy) and np.array_equal(before[1], u.sim.mu)


def test_every_living_being_is_one_piece_with_one_part_and_order():
    su = grown(10)
    for u in su.universes.values():
        s = u.sim
        ps = realm.pieces(s)
        assert set(ps) == set(int(i) for i in np.flatnonzero(s.alive))
        for piece in ps.values():
            assert piece["part"] in realm.ORDER_OF
            assert piece["relationship"] == realm.ORDER_OF[piece["part"]]
            assert piece["stream"] in realm.STREAM.values()
        r = realm.report(s)
        assert sum(r["parts"].values()) == r["pieces"]


def test_elders_are_few_and_whole():
    su = grown(10)
    for u in su.universes.values():
        s = u.sim
        from wsai.life.whole import attach
        for slot, piece in realm.pieces(s).items():
            if piece["part"] == "Elders":
                assert attach(s, s.where).complete(s, slot)
                assert int(s.total_condensations(slot)) >= 9
        n = len(np.flatnonzero(s.alive))
        if n >= 20:
            assert realm.report(s)["parts"].get("Elders", 0) <= max(1, int(np.ceil(n * realm.ELDER_SHARE)) + 1)


def test_realm_reads_only_and_changes_nothing():
    su = grown(6)
    u = next(iter(su.universes.values()))
    before = (u.sim.energy.copy(), u.sim.mu.copy(), u.sim.alive.copy())
    realm.report(u.sim)
    assert all(np.array_equal(b, a) for b, a in zip(before, (u.sim.energy, u.sim.mu, u.sim.alive)))


# ---------------- #1, C16, the Unity ----------------

def test_with_no_strength_all_twelve_count_alike():
    w = unity.weights([])
    assert len(w) == 12 and all(abs(v - 1 / 12) < 1e-9 for v in w.values())


def test_one_strong_group_never_carries_more_than_half_and_no_centre_falls_silent(monkeypatch):
    raw = {c: 0.0 for c in unity.CENTRES}
    raw["digestion"] = 1000.0
    raw["nervous"] = 1.0
    monkeypatch.setattr(unity, "strength_by_centre", lambda sims: dict(raw))
    w = unity.weights([])
    assert abs(sum(w.values()) - 1) < 1e-9
    assert abs(w["digestion"] - unity.CAP) < 1e-9 and w["digestion"] > w["nervous"]
    assert all(v >= unity.FLOOR - 1e-9 for v in w.values())


def test_every_part_speaks_through_one_of_the_twelve():
    assert set(unity.CENTRE_OF) == set(realm.ORDER_OF)
    assert set(unity.CENTRE_OF.values()) == set(unity.CENTRES)
    assert set(unity.CENTRES) == {name for name, _, _ in govern.JUDGES}


def test_the_council_records_the_weighted_vote_when_the_unity_is_on():
    su = grown(4)
    assert su.unity
    e = su.update({"kind": "plane_laws", "plane": "creative", "set": {"regrow": 0.07}, "scope": "all",
                   "source": "a test", "evidence": {"why": "test"}})
    u = e["council"]["unity"]
    assert abs(sum(u["weights"].values()) - 1) < 1e-3 and max(u["weights"].values()) <= unity.CAP + 1e-3
    assert e["council"]["passed"] == u["passed"] and len(e["council"]["votes"]) == 12
    su.unity = False
    e = su.update({"kind": "plane_laws", "plane": "creative", "set": {"regrow": 0.06}, "scope": "all",
                   "source": "a test", "evidence": {"why": "test"}})
    assert "unity" not in e["council"]


def test_unity_reads_only_and_changes_nothing():
    su = grown(6)
    sims = [u.sim for u in su.universes.values()]
    before = [(s.energy.copy(), s.mu.copy()) for s in sims]
    unity.report(sims)
    assert all(np.array_equal(b[0], s.energy) and np.array_equal(b[1], s.mu) for b, s in zip(before, sims))


# ---------------- #2, decision 7, domains: rungs as weights ----------------

def test_every_way_is_open_at_every_rung_and_lower_ways_come_easier():
    for rung in range(12):
        cs = [domains.chance(w, rung) for w in domains.WAYS]
        assert all(c > 0 for c in cs)
        assert cs == sorted(cs, reverse=True)  # Association easiest, Covenant hardest
    assert domains.chance("Association", 5) == 1.0 and domains.chance("Covenant", 10) == domains.HALVING


def test_domains_move_no_energy_and_each_cell_has_one_holder():
    su = grown(6)
    for u in su.universes.values():
        s = u.sim
        before = (s.energy.copy(), s.me.copy(), s.world.res.copy(), s.mu.copy())
        for _ in range(4):
            domains.season(u, rung_of=lambda slot: 11)  # every way at full chance
        after = (s.energy, s.me, s.world.res, s.mu)
        assert all(np.array_equal(b, a) for b, a in zip(before, after))
        held = domains.state(u)["held"]
        assert all(0 <= x < s.cfg.width and 0 <= y < s.cfg.height for x, y in held)
        assert all(v[1] in domains.WAYS for v in held.values())


def test_at_full_chance_beings_gain_domains_and_ground_of_the_gone_is_inherited_or_freed():
    su = grown(8)
    u = max(su.universes.values(), key=lambda x: int(x.sim.alive.sum()))
    s = u.sim
    domains.season(u, rung_of=lambda slot: 11)
    r = domains.report(u)
    assert r["cells_held"] > 0 and r["gained_ever"]["Association"] > 0
    holder = next(iter(domains.state(u)["held"].values()))[0]
    slot = int(np.flatnonzero(s.uid == holder)[0])
    s._die(slot, "test")
    domains.season(u, rung_of=lambda slot: 11)
    assert all(v[0] != holder for v in domains.state(u)["held"].values())


def test_domain_making_runs_at_each_season_when_switched_on():
    su = grown(4)
    assert su.domain_making
    for u in su.universes.values():
        if u.sim.tick >= u.sim.cfg.season:  # at least one season turn has passed: the record exists
            assert u.domains and set(u.domains["gained"]) == set(domains.WAYS)
    assert set(govern.SWITCHES) >= {"unity", "domains"}


# ---------------- #3, B11, dimensions ----------------

def test_space_is_by_plane_and_time_follows_his_weights():
    su = grown(2)
    deep, middle, bright = (su.planes[k] for k in ("consumptive", "configurative", "creative"))
    assert [dimensions.space_of(p) for p in (deep, middle, bright)] == [2, 3, 4]
    assert abs(sum(dimensions.WEIGHTS.values()) - 1) < 1e-9 and dimensions.WEIGHTS[4] == 0.40
    t = dimensions.time_of(deep, law=1, level=0)
    assert t["options"] == {4: 1, 1: 1, 2: 1, 3: 1, 5: 3} and abs(t["blend"] - 1.3) < 1e-9
    assert dimensions.time_of(bright, law=4, level=9)["time"] >= dimensions.time_of(bright, law=1, level=0)["time"]
    for seed in range(40):  # a daughter's time law moves one step at most
        assert abs(dimensions.time_law(middle, seed, 3) - 3) <= 1


def _one_mover(space_dim, last, act, block=False):
    from dataclasses import replace
    from wsai.life.life import MOVES
    su = grown(2)
    u = max(su.universes.values(), key=lambda x: int(x.sim.alive.sum()))
    s = u.sim
    s.cfg = replace(s.cfg, dimension_moves=True, space_dim=space_dim)
    i = int(np.flatnonzero(s.alive)[0])
    s.last_act[i] = last
    px, py = int(s.px[i]), int(s.py[i])
    if block:
        dx, dy = MOVES[act]
        bx, by = (px + dx) % s.cfg.width, (py + dy) % s.cfg.height
        s.occ[by, bx] = 10 ** 6  # a filled cell in the way
        jx, jy = (px + 2 * dx) % s.cfg.width, (py + 2 * dy) % s.cfg.height
        s.occ[jy, jx] = -1
    return s._dimension_step(i, *MOVES[act], px, py)


def test_moves_never_exceed_the_realms_space():
    from wsai.life.life import NORTH, EAST, STAY
    assert _one_mover(1, STAY, NORTH)[:2] == (0, 0)  # 1D: no north or south
    assert _one_mover(1, STAY, EAST)[:2] == (1, 0)
    assert _one_mover(2, EAST, NORTH)[:2] == (0, -1)  # 2D: four directions, as always
    assert _one_mover(3, EAST, NORTH)[:2] == (1, -1)  # 3D: a right-angle turn goes slantwise
    assert _one_mover(3, NORTH, NORTH)[:2] == (0, -1)
    dx, dy, extra = _one_mover(4, STAY, EAST, block=True)  # 4D: a jump over a filled cell, at a move's cost
    assert (dx, dy) == (2, 0) and extra > 0
    for sd in (1, 2, 3):
        for last in (STAY, NORTH, EAST):
            for act in (NORTH, EAST):
                dx, dy, _ = _one_mover(sd, last, act)
                assert abs(dx) <= 1 and abs(dy) <= 1


def test_dimensions_keep_the_energy_balance():
    su = grown(10)
    for u in su.universes.values():
        assert u.sim.cfg.dimension_moves and u.sim.cfg.space_dim == dimensions.space_of(su.planes[u.plane])
    su.check_energy()  # raises if any universe's ledger does not balance
