"""v0.11: beings who abstract (G5), tested by Condition 11 (N19)."""

import numpy as np

from wsai.su import abstraction, dimensions, domains, govern, nested, niches, realm, story, unity
from tests.test_su import grown


def test_condition_11_keeps_or_breaks_the_locales_invariant():
    locale = np.array([0.1, 0.6, 0.2, 0.1])
    assert abstraction.condition_11(np.array([0.2, 0.5, 0.2, 0.1]), locale)  # same most-possible act
    assert not abstraction.condition_11(np.array([0.7, 0.0, 0.2, 0.1]), locale, top_k=1)


def test_only_beings_who_predict_well_and_are_taken_up_abstract():
    su = grown(10)
    assert sum(len(abstraction.find(u.sim)) for u in su.universes.values()) >= 1  # the check is not empty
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
    assert sum(realm.report(u.sim)["parts"].get("Elders", 0) for u in su.universes.values()) >= 1
    for u in su.universes.values():
        s = u.sim
        from wsai.life.whole import attach
        for slot, piece in realm.pieces(s).items():
            if piece["part"] == "Elders":
                assert attach(s, s.where).complete(s, slot)
                assert int(s.total_condensations(slot)) >= 9
        alive = np.flatnonzero(s.alive)
        if len(alive) >= 20:  # Elders are the most refined twentieth (ties at the cut count in)
            cut = float(np.quantile(s.progress[alive], 1 - realm.ELDER_SHARE))
            assert all(float(s.progress[slot]) >= cut for slot, p in realm.pieces(s).items() if p["part"] == "Elders")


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


# ---------------- #4, B12 and F27: nested realms, Act II, the Reboot Camp ----------------

def _with_camp():
    su = grown(8)
    host = su._plane_universes("configurative")[0]
    camp = nested.camp_of(su, host)
    if camp is None:
        camp = nested.open_camp(su, host)
    return su, host, camp


def test_the_camp_sits_inside_the_first_earth_type_world_and_is_never_part_of_the_row():
    su, host, camp = _with_camp()
    assert camp.host == host.id and camp.title == "Reboot Camp"
    assert camp not in su._plane_universes("configurative")
    assert all(camp not in su.destinations(u, 11) for u in su.universes.values() if not nested.is_inner(u))
    assert camp.sim.cfg.harm_scale < host.sim.cfg.harm_scale and camp.sim.cfg.width == nested.CAMP_SIZE
    assert sum(1 for v in su.universes.values() if nested.is_inner(v)) == 1


def test_crossing_into_and_out_of_the_camp_keeps_c_and_energy():
    su, host, camp = _with_camp()
    before = su.check_energy()["held"]
    n_in = nested.intake(su, host, camp)
    assert n_in >= 1  # the check is not empty
    su.check_energy()
    for uid in list(camp.nest["entered"]):
        camp.nest["entered"][uid] -= 10 ** 6  # their stay is over
    n_home = nested.go_home(su, host, camp)
    after = su.check_energy()["held"]
    assert abs(after - before) < 1e-6 * max(1.0, before)  # carried, not made
    assert n_home >= 1 and camp.nest["went_home"] >= 1
    assert nested.intake(su, host, camp) == 0 or all(  # those who went home are not taken in again
        nested._true_name(su, camp, int(i)) not in camp.nest["graduated"] for i in np.flatnonzero(camp.sim.alive))
    assert su.verify()


def test_a_being_that_broke_through_pulls_its_old_system_up_with_energy_carried_not_made():
    su = grown(8)
    low = su._plane_universes("consumptive")[0]
    high = su._plane_universes("creative")[0]
    slot = int(np.flatnonzero(low.sim.alive)[0])
    e = su.cross(low, slot, dest=high, force=True)
    assert e and e["to"] == high.id
    s2 = high.sim.cfg
    high.sim.energy[e["slot"]] = high.sim.energy[e["slot"]]  # as it arrived
    assert nested.old_system(su, high, e["slot"]) is low
    before_total = su.check_energy()["held"]
    ground_before = float(low.sim.world.res.sum())
    high.sim.capacity_e[e["slot"]] = max(1e-9, float(high.sim.energy[e["slot"]]))  # it holds plenty
    given = nested.pull_up(su, high)
    assert given > 0 and float(low.sim.world.res.sum()) > ground_before
    assert abs(su.check_energy()["held"] - before_total) < 1e-6 * max(1.0, before_total)


def test_act_two_follows_act_one_and_every_saying_is_his():
    assert story.CHAPTERS[story.ACT_ONE].key == "camp"
    two = [c for c in story.CHAPTERS if c.act == "II"]
    assert [c.key for c in two] == ["camp", "reverse", "missions", "home", "pull"]
    assert all(c.saying and c.source for c in two)
    assert story.summary(story.ACT_ONE)["act"] == "II" and story.summary(story.ACT_ONE)["chapter"] == 0
    assert story.summary(len(story.CHAPTERS))["key"] == "end"


def test_act_two_plays_through_at_the_door():
    from wsai.su.door import Door
    from tests.test_su import opened
    su = grown(4)
    d = Door(su)
    opened(su, d)
    host = su._plane_universes("configurative")[0]
    camp = nested.camp_of(su, host) or nested.open_camp(su, host)
    tok = d.enter("Player", consent=True)["token"]
    b = d.beings[tok]
    b.chapter = story.ACT_ONE  # Act I done
    u = su.universes[b.universe]
    if u.id != host.id:  # stand in the first earth-type land
        e = su.cross(u, b.slot, dest=host, force=True)
        b.universe, b.slot, b.uid = host.id, e["slot"], e["uid"]
        host.sim.controlled[b.slot] = 0
    assert d.act(tok, "camp")["ok"] and b.universe == camp.id
    assert story.chapter(b.chapter).key == "reverse"
    b.flags |= {"taught_in_camp", "camp_streak"}
    b.camp_since -= 10 ** 6  # the stay is over
    su.advance(camp, 1)
    d.tick(camp)
    assert b.universe == host.id and "camp_home" in b.flags
    assert story.chapter(b.chapter).key == "pull"
    r = d.act(tok, "give")
    assert not r["ok"]  # it has not broken past anything from the earth-type world's own school
    su.check_energy()


def test_a_players_twin_is_never_taken_into_the_camp_on_its_own():
    from wsai.su.door import Door
    from tests.test_su import opened
    su = grown(4)
    d = Door(su)
    opened(su, d)
    host = su._plane_universes("configurative")[0]
    camp = nested.camp_of(su, host) or nested.open_camp(su, host)
    tok = d.enter("Twin", consent=True)["token"]
    b = d.beings[tok]
    u = su.universes[b.universe]
    u.sim.controlled.pop(b.slot, None)  # between ticks a twin may have no action queued
    assert nested._driven(su, u, b.slot)  # its name still says a player drives it
    for _ in range(3):
        nested.intake(su, host, camp)
    assert b.universe == u.id and d._here(b) is not None


def test_no_one_is_born_in_the_camp():
    su, host, camp = _with_camp()
    assert camp.sim.cfg.births is False and camp.sim.cfg.machine_born_per_season == 0
    s = camp.sim
    alive = np.flatnonzero(s.alive)
    if len(alive):
        assert s._reproduce(int(alive[0])) is False


# ---------------- #7, E4: niches on the Pointe grid, new kinds, epochs ----------------

def test_a_good_fit_takes_a_full_bite_and_a_poor_fit_less():
    su = grown(4)
    u = max(su.universes.values(), key=lambda x: int(x.sim.alive.sum()))
    s = u.sim
    assert s.cfg.niches
    i = int(np.flatnonzero(s.alive)[0])
    here = s.conditions(int(s.px[i]), int(s.py[i]))
    s.niche[i] = here
    assert s.niche_match(i) == 1.0
    s.niche[i] = 1.0 - np.round(here)  # the far corner of trait space
    assert 1.0 - s.cfg.niche_weight <= s.niche_match(i) < 1.0


def test_children_vary_and_sometimes_combine_and_kinds_are_counted():
    from dataclasses import replace
    su = grown(6)
    u = max(su.universes.values(), key=lambda x: int(x.sim.alive.sum()))
    s = u.sim
    s.cfg = replace(s.cfg, niche_combine=1.0)
    p = int(np.flatnonzero(s.alive)[0])
    partner = int(np.flatnonzero(s.alive)[1])
    s.bonds[p] = {int(s.uid[partner]): 5}  # one faithful partner
    s.niche[p], s.niche[partner] = np.array([0.1, 0.1]), np.array([0.9, 0.9])
    child = int(np.flatnonzero(~s.alive)[0])
    s._child_niche(child, p)
    assert np.allclose(s.niche[child], [0.5, 0.5], atol=0.2)  # halfway ...
    assert not np.allclose(s.niche[child], [0.5, 0.5], atol=1e-9)  # ... then varied (sigma > 0)
    alive = np.flatnonzero(s.alive)
    s.niche[alive] = [0.05, 0.05]
    s.niche[alive[0]], s.niche[alive[1]] = [0.55, 0.55], [1.0, 1.0]  # 1.0 falls in the last cell
    assert niches.kinds(s) == 3


def test_traits_cross_with_the_being():
    su = grown(6)
    low = su._plane_universes("consumptive")[0]
    high = su._plane_universes("creative")[0]
    slot = int(np.flatnonzero(low.sim.alive)[0])
    low.sim.niche[slot] = [0.123, 0.456]
    e = su.cross(low, slot, dest=high, force=True)
    assert e and np.allclose(high.sim.niche[e["slot"]], [0.123, 0.456])


def test_an_empty_universe_ends_and_its_energy_seeds_a_daughter():
    su = grown(4)
    u = su._plane_universes("creative")[0]
    s = u.sim
    for i in np.flatnonzero(s.alive):
        s._die(int(i), "test")
    before = su.check_energy()["held"]
    n_before = len(su.universes)
    for _ in range(niches.EPOCH_EMPTY):
        ended = niches.epoch_season(su, u)
    assert ended and u.ended and u not in su._plane_universes("creative")
    assert len(su.universes) == n_before + 1 and float(s.world.res.sum()) == 0.0
    assert abs(su.check_energy()["held"] - before) < 1e-6 * max(1.0, before)
    t = s.tick
    su.advance(u, 5)
    assert s.tick == t  # nothing happens in an ended universe
    assert su.verify()



# ---------------- review of PR 12: the paths themselves ----------------

def _mover():
    from dataclasses import replace
    su = grown(3)
    u = max(su.universes.values(), key=lambda x: int(x.sim.alive.sum()))
    return su, u, u.sim


def test_a_real_step_goes_slantwise_in_three_dimensions():
    from dataclasses import replace
    from wsai.life.life import EAST, NORTH
    su, u, s = _mover()
    s.cfg = replace(s.cfg, dimension_moves=True, space_dim=3)
    W, H = s.cfg.width, s.cfg.height
    for i in np.flatnonzero(s.alive).tolist():
        x, y = int(s.px[i]), int(s.py[i])
        tx, ty = (x + 1) % W, (y - 1) % H
        if s.occ[ty, tx] < 0:
            break
    s.last_act[i] = EAST
    s.controlled[i] = NORTH
    s.step()
    assert (int(s.px[i]), int(s.py[i])) == (tx, ty)


def test_a_real_bite_is_smaller_for_a_poor_fit():
    import copy
    from wsai.life.life import EAT_A
    su, u, s0 = _mover()
    i = int(np.flatnonzero(s0.alive)[0])
    x, y = int(s0.px[i]), int(s0.py[i])
    gains = []
    for fit in ("good", "poor"):
        s = copy.deepcopy(s0)
        here = s.conditions(x, y)
        s.niche[i] = here if fit == "good" else 1.0 - np.round(here)
        s.world.ledger.inflow += 5.0 - float(s.world.res[0, y, x])
        s.world.res[0, y, x] = 5.0
        s.capacity_e[i] = 1e6
        before = float(s.energy[i] + s.me[i])
        s.controlled[i] = EAT_A
        s.step()
        gains.append(float(s.energy[i] + s.me[i]) - before)
    assert gains[1] < gains[0]


def test_the_camp_sets_its_chapter_flags_from_what_happens_there():
    from wsai.su.door import Door
    from tests.test_su import opened
    su = grown(4)
    d = Door(su)
    opened(su, d)
    host = su._plane_universes("configurative")[0]
    camp = nested.camp_of(su, host) or nested.open_camp(su, host)
    tok = d.enter("Learner", consent=True)["token"]
    b = d.beings[tok]
    b.chapter = story.ACT_ONE
    u = su.universes[b.universe]
    assert d.act(tok, "camp")["ok"] and b.camp_from == u.id
    s = camp.sim
    s.taught[b.slot] += 1  # someone learned from it
    s.streak[b.slot] = 3  # three good days in a row
    su.advance(camp, 1)
    d.tick(camp)
    assert {"taught_in_camp", "camp_streak"} <= b.flags and b.universe == camp.id
    stay = nested.CAMP_STAGES * int(s.cfg.stage_len)
    for _ in range(stay + 2):
        if b.universe != camp.id:
            break
        top = float(s.capacity_e[b.slot]) * 0.9 - float(s.energy[b.slot])  # keep the twin fed for the test,
        s.energy[b.slot] += top  # counted as energy brought in, so the ledger still balances
        s.world.ledger.inflow += top
        su.advance(camp, 1)
        d.tick(camp)
    assert b.universe == u.id and "camp_home" in b.flags  # home to the land it came from


def test_an_ended_universe_takes_no_support_and_a_camp_host_does_not_end():
    su = grown(4)
    low = su._plane_universes("consumptive")[0]
    high = su._plane_universes("creative")[0]
    e = su.cross(low, int(np.flatnonzero(low.sim.alive)[0]), dest=high, force=True)
    low.ended = True
    assert nested.old_system(su, high, e["slot"]) is None
    host = su._plane_universes("configurative")[0]
    camp = nested.camp_of(su, host) or nested.open_camp(su, host)
    if camp.sim.alive.any():
        for i in np.flatnonzero(host.sim.alive):
            host.sim._die(int(i), "test")
        for _ in range(niches.EPOCH_EMPTY + 1):
            assert not niches.epoch_season(su, host)


def test_domains_see_across_the_wrapping_edge():
    su = grown(2)
    u = next(iter(su.universes.values()))
    W, H = u.sim.cfg.width, u.sim.cfg.height
    assert (W - 1, 0) in domains._neighbours(u.sim, 0, 0) and (0, H - 1) in domains._neighbours(u.sim, 0, 0)
    assert domains._wrapped(u.sim, W - 1, 0) == 1


def test_a_switch_turned_off_stays_off_on_waking():
    su = grown(1)
    del su.unity
    su.updates = [{"kind": "switch", "set": {"unity": True}}, {"kind": "switch", "set": {"unity": False}}]
    su.upgrade()
    assert su.unity is False
