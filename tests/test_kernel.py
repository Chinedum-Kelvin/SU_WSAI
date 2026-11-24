"""The body's doctrine. Ports of the Rust kernel tests from both builds:
doctrine_harness.rs (v0.1), v02_hardening.rs (WSAI 2) and doctrine_review_v2.rs (WSAI 3)."""

import math
import uuid
from pathlib import Path

import pytest

from wsai.kernel import (ConfigError, DoctrineViolation, Expression, FieldDelta, FieldIntegrator, FieldTarget,
                         Locality, MuCell, Node, Observable, ParameterIsland, Perturbation, load_thresholds)
from wsai.kernel import doctrine_guard as guard

ROOT = Path(__file__).resolve().parents[1]
CFG = ROOT / "config" / "condensation.toml"
HERE = Locality("test")
E, I = FieldTarget.Energetic, FieldTarget.Informational


def field(name=E, v=0.0, lo=-1.0, hi=1.0, decay=0.0):
    return FieldIntegrator(name, [v], lo, hi, decay)


def node(fields=None, thresholds=None):
    return Node(HERE, MuCell(uuid.UUID(int=1), 0.0, 0), ParameterIsland(uuid.UUID(int=2), 0, {}),
                fields or [field()], [], 42, thresholds or load_thresholds(CFG))


def pert(src, f=E, mag=0.1, unc=0.0, loc=HERE, t=1):
    return Perturbation(uuid.UUID(int=src), t, mag, loc, unc, f)


def tfile(tmp_path, text):
    p = tmp_path / "c.toml"
    p.write_text(text, encoding="utf-8")
    return p


# ---- v0.1 harness ----

def test_mu_mutation_outside_condensation_fails():
    n = node()
    n.mu = MuCell(n.mu.id, n.mu.density + 0.5, n.mu.last_condensation_tick)
    with pytest.raises(DoctrineViolation):
        n.tick(1)


def test_expression_with_non_finite_value_is_rejected():
    e = Expression(1, (HERE,), (Observable("obs", math.nan, HERE),), 0.0)
    with pytest.raises(DoctrineViolation):
        guard.assert_expression(e)


def test_unbounded_delta_is_rejected():
    with pytest.raises(DoctrineViolation):
        guard.assert_agency_deltas([FieldDelta(E, [10.0])], [field()])


def test_missing_and_malformed_config_fail(tmp_path):
    with pytest.raises(ConfigError):
        load_thresholds(tmp_path / "missing.toml")
    with pytest.raises(ConfigError):
        load_thresholds(tfile(tmp_path, 'coherence_min = "bad"\n'))


def test_concurrency_invariance_reordered_perturbations():
    ps = [pert(10, mag=0.1), pert(11, mag=0.2)]
    a, b = node(), node()
    for p in ps:
        a.send(p)
    for p in reversed(ps):
        b.send(p)
    assert a.tick(1) == b.tick(1)


# ---- v0.2 hardening (both builds) ----

def test_locality_eq_and_hash_agree():
    x, y = Locality("r", (0.0, 1.0, 2.0)), Locality("r", (0.0, 1.0, 2.0))
    assert x == y and hash(x) == hash(y)
    assert Locality("r", (0.0, 0.0, 0.0)) != Locality("r", (-0.0, 0.0, 0.0))


def test_node_with_non_finite_coordinates_is_refused():
    with pytest.raises(DoctrineViolation):
        Node(Locality("r", (math.nan, 0.0, 0.0)), MuCell(uuid.UUID(int=1), 0.0, 0),
             ParameterIsland(uuid.UUID(int=2), 0), [field()], [], 1, load_thresholds(CFG))


def test_order_of_arrival_never_changes_the_expression():
    # 0.1 + 0.2 + 0.3 != 0.3 + 0.2 + 0.1 in floating point; the canonical order makes it not matter
    ps = [pert(1, mag=0.1), pert(2, mag=0.2), pert(3, mag=0.3), pert(4, mag=1e-17)]
    a, b = node(), node()
    for p in ps:
        a.send(p)
    for p in reversed(ps):
        b.send(p)
    assert a.tick(1) == b.tick(1)
    assert (0.1 + 0.2) + 0.3 != (0.3 + 0.2) + 0.1


@pytest.mark.parametrize("bad", [
    dict(mag=math.nan), dict(mag=math.inf), dict(unc=math.nan), dict(unc=-0.1),
    dict(mag=5.0), dict(loc=Locality("elsewhere")), dict(f=FieldTarget.Affective),
])
def test_bad_perturbation_is_refused_and_counted_never_fatal(bad):
    n = node()
    n.send(pert(1, **bad))
    expr = n.tick(1)
    assert expr.get("rejected_perturbations") == 1.0
    assert n.fields[0].value == [0.0], "a refused perturbation never reaches a field"


def test_repeated_or_rewound_tick_is_a_doctrine_violation():
    n = node()
    n.tick(5)
    with pytest.raises(DoctrineViolation):
        n.tick(5)
    with pytest.raises(DoctrineViolation):
        n.tick(4)


def test_config_errors_are_errors_not_crashes(tmp_path):
    with pytest.raises(ConfigError, match="negative"):
        load_thresholds(tfile(tmp_path, "coherence_min=-1\nresidue_max=0.1\nenergy_min=0.2\ndelta_mu=0.01\n"))
    with pytest.raises(ConfigError, match="unknown"):
        load_thresholds(tfile(tmp_path, "coherence_min=0.8\nresidue_max=0.1\nenergy_min=0.2\ndelta_mu=0.01\nx=1\n"))


def test_shipped_config_loads():
    t = load_thresholds(CFG)
    assert (t.coherence_min, t.residue_max, t.energy_min, t.delta_mu) == (0.8, 0.1, 0.2, 0.01)


def test_expression_with_non_finite_uncertainty_is_rejected():
    with pytest.raises(DoctrineViolation):
        guard.assert_expression(Expression(1, (HERE,), (), math.nan))


def test_residue_blocks_condensation_until_resolved():
    """K2: residue left after a transition stays buried (residue_carry = 0.5) and must clear
    over later transitions before the entity can condense."""
    fields = [field(E, decay=1.0, lo=0, hi=1), field(I, decay=1.0, lo=0, hi=1)]
    n = node(fields)
    n.send(pert(1, E, 0.9, unc=0.5))
    n.send(pert(2, I, 0.9, unc=0.5))
    n.tick(1, transition=True)
    assert n.mu.density == 0.0, "high residue blocks condensation"
    assert n.buried_residue == pytest.approx(0.25)
    densities = []
    for t in range(2, 6):  # clean input from now on: buried residue halves at each transition
        n.send(pert(1, E, 0.9, unc=0.0, t=t))
        n.send(pert(2, I, 0.9, unc=0.0, t=t))
        n.tick(t, transition=True)
        densities.append(n.mu.density)
    assert densities[:2] == [0.0, 0.0], "0.25 and 0.125 buried are still above residue_max 0.1"
    assert densities[2] == pytest.approx(0.01), "0.0625 buried: the entity condenses"
    assert densities[3] == pytest.approx(0.02)
    assert n.mu.last_condensation_tick == 5
    assert n.island.version == 2


def test_no_condensation_between_transitions():
    """K3: condensation happens as often as the entity transitions, never between."""
    fields = [field(E, decay=1.0, lo=0, hi=1), field(I, decay=1.0, lo=0, hi=1)]
    n = node(fields)
    for t in range(1, 10):
        n.send(pert(1, E, 0.9, t=t))
        n.send(pert(2, I, 0.9, t=t))
        n.tick(t)
    assert n.mu.density == 0.0, "conditions held for 9 ticks, but there was no transition"
    n.send(pert(1, E, 0.9, t=10))
    n.send(pert(2, I, 0.9, t=10))
    n.tick(10, transition=True)
    assert n.mu.density == pytest.approx(0.01) and n.transitions == 1


def test_residue_is_the_mean_over_the_stage():
    """K2: what the entity took in since the last transition counts, not only the last tick."""
    fields = [field(E, decay=1.0, lo=0, hi=1), field(I, decay=1.0, lo=0, hi=1)]
    n = node(fields)
    for t, unc in ((1, 0.3), (2, 0.3), (3, 0.0)):
        n.send(pert(1, E, 0.9, unc=unc, t=t))
        n.send(pert(2, I, 0.9, unc=unc, t=t))
        n.tick(t, transition=(t == 3))
    assert n.mu.density == 0.0, "the last tick was clean, but the stage's mean residue was 0.2"


def test_condensation_spends_energy_and_raises_capacity():
    """K5: condensation spends energy (reported as heat) and raises the capacity for energy."""
    fields = [field(E, decay=1.0, lo=0, hi=1), field(I, decay=1.0, lo=0, hi=1)]
    n = node(fields)
    n.send(pert(1, E, 0.9))
    n.send(pert(2, I, 0.9))
    expr = n.tick(1, transition=True)
    t = n.thresholds
    assert n.mu.density == pytest.approx(t.delta_mu)
    assert n.field(E).value[0] == pytest.approx(0.9 - t.energy_cost)
    assert expr.get("condensation_heat") == pytest.approx(t.energy_cost)
    assert n.field(E).upper == pytest.approx(1.0 + t.capacity_gain)
    assert t.capacity_gain >= t.energy_cost, "what is gained at least makes up for what is spent"


def test_no_condensation_no_cost():
    fields = [field(E, decay=1.0, lo=0, hi=1), field(I, decay=1.0, lo=0, hi=1)]
    n = node(fields)
    n.send(pert(1, E, 0.9))
    n.send(pert(2, I, 0.1))  # coherence too low
    expr = n.tick(1, transition=True)
    assert n.mu.density == 0.0 and n.field(E).value[0] == pytest.approx(0.9) and n.field(E).upper == 1.0
    assert expr.get("condensation_heat") is None


def test_v05_config_keys(tmp_path):
    base = "coherence_min = 0.8\nresidue_max = 0.1\nenergy_min = 0.2\ndelta_mu = 0.01\n"
    old = load_thresholds(tfile(tmp_path, base))
    assert (old.energy_cost, old.capacity_gain, old.residue_carry) == (0.0, 0.0, 0.0), "a v0.4 config still loads"
    for bad in ("residue_carry = 1.5\n", "energy_cost = -0.1\n", "capacity_gain = nan\n"):
        with pytest.raises(ConfigError):
            load_thresholds(tfile(tmp_path, base + bad))


def test_mu_never_falls_over_a_long_noisy_run():
    from wsai.kernel import ReactiveAgency

    fields = [FieldIntegrator(E, [0.5], 0, 1, 0.1, 0.05), FieldIntegrator(I, [0.9], 0, 1, 0.0, 0.0)]
    n = Node(HERE, MuCell(uuid.UUID(int=1), 0.0, 0), ParameterIsland(uuid.UUID(int=2), 0), fields,
             [ReactiveAgency(7, 0.1)], 3, load_thresholds(CFG))
    last = 0.0
    for t in range(1, 300):
        n.tick(t, transition=(t % 2 == 0))
        assert n.mu.density >= last
        last = n.mu.density
    assert last > 0
