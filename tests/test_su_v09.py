"""v0.9: beings who can live (E1, E1b), new physics in the owner's order (N3, N2, N1), and gravity with
S3 strength measured (G1, S3). Each test names the choice of the owner's that it holds the code to."""

import math

import numpy as np

from wsai.life.life import LifeConfig, Simulation
from wsai.su import govern, gravity, habitability, physics
from wsai.su.cosmos import SU
from wsai.su.govern import Verdict

from test_su import grown, small_planes


def lived(cfg: LifeConfig, seed: int = 3, ticks: int = 700) -> Simulation:
    return Simulation(cfg, seed).run(ticks)


# ---------------- A: beings who can live ----------------

def test_experiment_worlds_are_unchanged_when_refine_feeding_is_off():
    s = lived(LifeConfig(rub_off_rate=0.02))
    assert not s.cfg.refine_feeding
    assert np.all(s.upkeep == 1.0) and np.all(s.bite_f == 1.0)
    assert s.log["condensed"] and sum(s.log["condensed"]) > 0  # beings did condense, and nothing moved


def test_each_condensation_makes_living_cheaper_and_feeding_fuller_within_bounds():
    s = Simulation(LifeConfig(refine_feeding=True), 1)
    c = s.cfg
    for _ in range(200):
        s._refine_feeding(0)
    assert math.isclose(s.upkeep[0], c.upkeep_floor) and s.bite_f[0] <= c.bite_ceiling + 1e-12
    s2 = Simulation(LifeConfig(refine_feeding=True), 1)
    s2._refine_feeding(0)
    assert s2.upkeep[0] < 1.0 and s2.bite_f[0] > 1.0  # "Both": each a small step


def test_children_inherit_what_refinement_won_with_small_variation_and_energy_still_balances():
    s = lived(LifeConfig(refine_feeding=True, rub_off_rate=0.02), ticks=900)  # the ledger is checked every tick
    alive = s.alive
    assert alive.any()
    c = s.cfg
    assert np.all(s.upkeep[alive] >= c.upkeep_floor) and np.all(s.upkeep[alive] <= 1.0)
    assert np.all(s.bite_f[alive] >= 1.0) and np.all(s.bite_f[alive] <= c.bite_ceiling)
    born = s.generation[alive] > 0
    assert born.any() and (s.upkeep[alive][born] < 1.0).any()  # children carry their parents' gains


def test_habitability_measures_what_is_eaten_against_what_living_costs():
    s = lived(LifeConfig(refine_feeding=True))
    r = habitability.report(s, window=500)
    assert r["ticks"] == 500 and r["H"] is not None and r["H"] > 0
    food, living = sum(s.log["food_in"][-500:]), sum(s.log["spent"][-500:])
    other = sum(s.log["spent_refine"][-500:]) + sum(s.log["spent_birth"][-500:])
    assert math.isclose(r["H_living"], round(food / living, 3))  # v0.9's figure: living costs only
    assert other > 0 and math.isclose(r["H"], round(food / (living + other), 3))  # v0.9.1: every cost
    assert r["feeds_its_people"] == (food / (living + other) > 1.0)
    assert sum(s.log["hunger"]) <= sum(s.log["deaths"])


def test_every_su_world_refines_its_feeding():
    su = SU.start(None, small_planes())
    assert all(u.sim.cfg.refine_feeding for u in su.universes.values())


# ---------------- B: new physics, born (N3), processed (N2), manifest (N1) ----------------

def test_a_daughter_keeps_its_mothers_natural_laws_and_varies_only_realm_laws():
    su = SU.start(None, small_planes())
    mother = su.universes["configurative:0"]
    d = su._open_universe("configurative", mother=mother)
    assert d.mother == mother.id
    assert physics.condition_11(mother.sim.cfg, d.sim.cfg)  # P28: the same natural laws
    differs = [k for k in physics.REALM_LAWS if getattr(d.sim.cfg, k) != getattr(mother.sim.cfg, k)]
    assert differs and set(differs) <= set(govern.REALM_FIELDS)
    assert any(e["body"].get("event") == "universe opened" and e["body"].get("mother") == mother.id
               for e in su.chain.entries)


def test_a_value_no_universe_had_is_born_goes_to_the_council_and_manifests():
    su = SU.start(None, small_planes())
    mother = su.universes["configurative:0"]
    su.planes["configurative"].law_sigma = 0.6  # wide variation, so some value lies beyond every earlier one
    d = su._open_universe("configurative", mother=mother)
    assert su.born_laws, "a value beyond every earlier one is a law born (N3)"
    b = su.born_laws[-1]
    assert b["universe"] == d.id and b["condition_11"] and "council" in b
    for k, v in b["laws"].items():
        lo, hi = b["range_before"][k]
        assert v < lo or v > hi
        assert (getattr(d.sim.cfg, k) == v) == (k in b["manifest"])  # v0.9.1: one vote per law
        assert k in b["council"] and (k in b["manifest"]) == b["council"][k]["passed"]
    assert any(e["body"].get("event") == "new law" for e in d.chain.entries)


def test_a_law_the_council_refuses_does_not_manifest():
    su = SU.start(None, small_planes())
    mother = su.universes["configurative:0"]
    su.planes["configurative"].law_sigma = 0.6
    su.council.vote = lambda patch, current: Verdict(False, 0, 12, 0, {})
    d = su._open_universe("configurative", mother=mother)
    b = su.born_laws[-1]
    assert not b["manifest"] and sorted(b["not_taken_up"]) == sorted(b["laws"])
    for k in b["laws"]:
        assert getattr(d.sim.cfg, k) == getattr(mother.sim.cfg, k)  # it takes its mother's value instead


def test_a_universe_with_living_natives_seeds_a_daughter_and_one_without_does_not():
    su = grown(10)
    p = su.planes["configurative"]
    p.max_active = 9
    for u in list(su.universes.values()):
        if u.plane != "configurative":
            continue
        before = len(su.universes)
        u.last_seeded = u.sim.tick - p.birth_every  # long enough since it last seeded
        natives = (u.sim.alive & (u.sim.origin == 0)).any()
        su._maybe_birth(u)
        assert (len(su.universes) == before + 1) == bool(natives)
        if natives:
            assert any(v.mother == u.id for v in su.universes.values())


def test_an_su_saved_before_v09_keeps_its_timer():
    su = SU.start(None, small_planes())
    for k in ("law_descent", "law_range", "born_laws"):
        delattr(su, k)
    su.upgrade()
    assert su.law_descent is False and su.born_laws == [] and set(su.law_range) == set(physics.REALM_LAWS)


# ---------------- C: gravity and S3, measured ----------------

def test_s3_strength_follows_the_power_law_curve_he_chose():
    assert gravity.group_strength([0.4]) == 0.4  # alone: its own S1
    assert math.isclose(gravity.group_strength([1.0, 1.0]), 10.0)  # two fully intimate: 10, adding gives 2
    s = [0.3, 0.5, 0.2]
    assert gravity.group_strength(s) > sum(s)  # in one accord: far greater than the sum (N3)


def test_s1_is_zero_when_any_instrument_is_missing_and_instruments_lie_in_0_to_1():
    su = grown(10)
    for u in su.universes.values():
        for i, v in gravity.instruments(u.sim).items():
            assert all(0.0 <= v[k] <= 1.0 for k in ("authority", "wealth", "power"))
            assert math.isclose(v["S1"], v["authority"] * v["wealth"] * v["power"])
            if min(v["authority"], v["wealth"], v["power"]) == 0:
                assert v["S1"] == 0


def test_gravity_is_measured_only_and_maps_are_strength_weighted():
    su = grown(10)
    u = max(su.universes.values(), key=lambda u: int(u.sim.alive.sum()))
    before = (u.sim.energy.copy(), u.sim.px.copy(), u.sim.rng.bit_generator.state)
    r = gravity.report(u.sim)
    assert (u.sim.energy == before[0]).all() and (u.sim.px == before[1]).all()
    assert u.sim.rng.bit_generator.state == before[2]  # nothing drawn, nothing moved
    assert r["living"] == int(u.sim.alive.sum())
    S = gravity.strengths(u.sim)
    for key, m in gravity.general_maps(u.sim, S).items():
        assert math.isclose(float(m.sum()), 1.0, rel_tol=1e-6)


def test_accord_needs_alike_hearts_and_a_history_of_exchange():
    s = lived(LifeConfig(rub_off_rate=0.02), seed=2, ticks=700)
    a, b = [int(i) for i in np.flatnonzero(s.alive)[:2]]
    s.bonds = [dict() for _ in s.bonds]  # start with no history at all
    s.px[b], s.py[b] = s.px[a], (s.py[a] + 1) % s.cfg.height
    s.taste[a] = s.taste[b] = 0.0
    assert not any(a in g and b in g for g in gravity.accord_groups(s))  # alike, near, but no history
    s.bonds[a][int(s.uid[b])] = s.bonds[b][int(s.uid[a])] = gravity.BOND_MIN
    assert any(a in g and b in g for g in gravity.accord_groups(s))
    s.taste[b] = [0.5, -0.5]
    assert not any(a in g and b in g for g in gravity.accord_groups(s))  # unlike hearts
