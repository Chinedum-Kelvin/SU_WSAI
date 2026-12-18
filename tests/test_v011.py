"""v0.11: beings who abstract (G5), tested by Condition 11 (N19)."""

import numpy as np

from wsai.su import abstraction, govern, realm, unity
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
