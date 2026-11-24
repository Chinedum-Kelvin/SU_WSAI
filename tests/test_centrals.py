"""The three-central rules (docs/three_central_design.md). Port of WSAI 2 centrals tests, on PyTorch."""

import pytest

torch = pytest.importorskip("torch")

from wsai.learn.centrals import (REFUSED_INCOMPLETE, REFUSED_INVALID, REFUSED_UNFOUNDED, CentralsAgency, Config,
                                 Realm, Swap, VoteResult)


def trained(seed, episodes, **kw):
    r = Realm(Config(**kw), seed)
    for _ in range(episodes):
        r.episode(True)
    return r


def mean_abs_error(r, episodes):
    return sum(abs(r.episode(True).error) for _ in range(episodes)) / episodes


def test_centres_learn_and_cohesion_rises():
    r = Realm(Config(), 1)
    early = mean_abs_error(r, 50)
    for _ in range(1000):
        r.episode(True)
    late = mean_abs_error(r, 50)
    assert late < early / 10, (early, late)
    assert r.tertiary.cohesion > 0.9


def test_business_secrets_reach_every_centre():
    r = Realm(Config(), 2)
    r.episode(True)
    n = r.cfg.n_steps
    assert all(c.hibernated_len() == n - 1 for c in r.centres)
    assert len(r.primary.catalogue) == n


def test_conscious_memory_is_bounded():
    r = trained(3, 10)
    assert len(r.primary.conscious) == r.cfg.conscious_capacity
    assert len(r.primary.catalogue) == 10 * r.cfg.n_steps


def test_task_without_central_still_reports_to_it():
    r = trained(4, 20)
    corr, coh, cat = r.primary.correction, r.tertiary.cohesion, len(r.primary.catalogue)
    rep = r.episode(False)
    assert not rep.used_central
    assert r.primary.correction == corr and r.tertiary.cohesion == coh
    assert len(r.primary.catalogue) == cat + r.cfg.n_steps


def _impaired(seed=5):
    r = trained(seed, 1500)
    healthy = mean_abs_error(r, 50)
    r.impair(3, -1.0, 0.8)
    for _ in range(30):
        r.episode(True)
    return r, healthy


def test_audit_vote_and_nurture_recover_an_impaired_centre():
    r, healthy = _impaired()
    before = list(r.assignments)
    v = r.restructure_from_audit()
    assert isinstance(v, VoteResult) and v.passed, v
    assert v.yes + v.no == r.cfg.n_steps, "only specialised centres vote; the central has no ballot"
    assert r.assignments != before
    for _ in range(200):
        r.episode(True)
    assert mean_abs_error(r, 50) < healthy * 10 + 1e-3


def test_majority_can_refuse_the_central():
    r, _ = _impaired()
    assert r.restructure_from_audit().passed
    for _ in range(200):
        r.episode(True)
    held_by_3 = r.assignments.index(3)
    before = list(r.assignments)
    v = r.restructure(r.disclose(Swap(held_by_3, 3)))
    assert isinstance(v, VoteResult) and not v.passed, v
    assert r.assignments == before, "a refused proposal changes nothing"


def test_incomplete_disclosure_is_refused_before_the_vote():
    r = trained(6, 100)
    d = r.disclose(Swap(0, 1))
    d.records.pop()
    before = list(r.assignments)
    assert r.restructure(d) == REFUSED_INCOMPLETE
    assert r.assignments == before


def test_fabricated_evidence_is_refused():
    from dataclasses import replace

    r = trained(6, 100)
    d = r.disclose(Swap(0, 1))
    d.records.append(replace(d.records[0], error=99.0))
    assert r.restructure(d) == REFUSED_UNFOUNDED


def test_invalid_proposal_is_refused():
    r = trained(6, 10)
    assert r.restructure(r.disclose(Swap(2, 2))) == REFUSED_INVALID


def test_tertiary_supply_follows_cohesion_and_demand():
    t = Realm(Config(), 7).tertiary
    s = t.supply(12.0, 1.0, 11.0)
    total = 12.0 * t.cohesion
    assert abs(s.primary + s.secondary - total) < 1e-12
    assert abs(s.primary - total / 12) < 1e-12
    assert abs(s.held_back - (12 - total)) < 1e-12


def test_secondary_weights_are_a_distribution():
    r = trained(8, 50)
    w = r.secondary.weights(r.centres)
    assert abs(sum(w) - 1) < 1e-12 and all(x > 0 for x in w)


def test_realm_is_deterministic():
    a, b = Realm(Config(), 9), Realm(Config(), 9)
    for _ in range(200):
        assert a.episode(True) == b.episode(True)


def test_no_energy_no_learning():
    """Rule 1: a centre learns only from the energy the 3rd central gives it."""
    r = Realm(Config(energy_budget=0.0), 10)
    before = [c.method_for(c.step).ab() for c in r.centres]
    for _ in range(50):
        r.episode(True)
    assert [c.methods[c.step].ab() for c in r.centres] == before


def test_network_centres_learn_a_curved_task_better_than_lines():
    """Where PyTorch earns its place: a step that is not a straight line."""
    def final(hidden):
        r = Realm(Config(hidden=hidden, task="nonlinear", batch=8, learning_rate=0.2), 3)
        for _ in range(1500):
            r.episode(True)
        return sum(r.episode(True).mae for _ in range(100)) / 100

    lin, net = final(0), final(16)
    assert net < lin / 2, (lin, net)


def test_identity_condenses_only_once_the_centrals_cohere():
    import uuid
    from pathlib import Path

    from wsai.kernel import FieldIntegrator, FieldTarget, Locality, MuCell, Node, ParameterIsland, load_thresholds

    cfg = Path(__file__).resolve().parents[1] / "config" / "condensation.toml"
    unit = lambda f: FieldIntegrator(f, [0.0], 0.0, 1.0, 0.0)
    node = Node(Locality("realm"), MuCell(uuid.UUID(int=1), 0.0, 0), ParameterIsland(uuid.UUID(int=2), 0),
                [unit(FieldTarget.Energetic), unit(FieldTarget.Informational)], [CentralsAgency(11, Config())],
                42, load_thresholds(cfg))
    first = None
    for t in range(1, 601):
        # v0.5 (K3): condensation is tried only when the entity transitions; here every 20 ticks.
        node.tick(t, transition=(t % 20 == 0))
        if first is None and node.mu.density > 0:
            first = t
    assert first is not None and first > 1 and first % 20 == 0
    assert node.field(FieldTarget.Informational).value[0] >= 0.8
