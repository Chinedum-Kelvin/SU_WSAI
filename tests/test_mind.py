"""The mind's invariants. Port of WSAI 3 knowledge/tests/invariants.rs."""

from pathlib import Path

import pytest

from wsai.mind import (OWNER, PRIMARY, AddSid, Committed, Condense, Link, Mind, Name, OwnerAction, Proposal,
                       Retire, SetStatus, Settings, Sid, SourceRef, Status, Tier, boot)
from wsai.mind.ledger import GlobalInvarianceBroken

SEED = (Path(__file__).resolve().parents[1] / "data" / "seed.tsv").read_text(encoding="utf-8")


def own(r):
    return SourceRef.new(Tier.Own, r)


def small() -> Mind:
    k = Mind(Settings(total_energy=100))
    k.plant_core(Sid.new("core", "True Name", '"The Unique Identity Marker of an entity"', Status.Claim, True, [own("N2")]))
    for i, r in [("a", "P1"), ("b", "P2"), ("c", "P3"), ("d", "P4")]:
        assert k.submit(Proposal("digestion", AddSid(Sid.new(i, i, "words", Status.Model, False, [own(r)])))) == Committed
    return k


def link(k, a, b):
    assert k.submit(Proposal("nervous", Link(a, b))) == Committed


def group(i, level, refs):
    g = Sid.new(i, "group", "a | b | c", Status.Open, False, [own(r) for r in refs])
    g.level = level
    return g


def test_energy_total_never_changes_over_a_full_run():
    k = boot(SEED, Settings(total_energy=64))
    for _ in range(20):
        k.cycle()
        k.ledger.check()
        assert k.ledger.total() == 64


def test_ledger_refuses_to_lose_energy():
    k = small()
    k.ledger._pool -= 1
    with pytest.raises(GlobalInvarianceBroken):
        k.ledger.check()


def test_never_invent_unsourced_sid_ceases_to_inbox():
    k = small()
    out = k.submit(Proposal("digestion", AddSid(Sid.new("x", "x", "made up", Status.Open, False, []))))
    assert out.ceased and "Sourced" in out.why
    assert len(k.inbox) == 1


def test_only_owner_marks_held():
    k = small()
    assert k.submit(Proposal("digestion", SetStatus("a", Status.Held))).ceased
    assert k.submit(Proposal(OWNER, SetStatus("a", Status.Held))) == Committed


def test_ai_text_cannot_rise_above_model():
    k = small()
    s = Sid.new("ai", "critique", "a review", Status.Claim, False, [SourceRef.new(Tier.AiGenerated, "Case Against 1")])
    out = k.submit(Proposal("digestion", AddSid(s)))
    assert out.ceased and "Status" in out.why


def test_true_name_core_cannot_cease_even_by_owner():
    k = small()
    out = k.submit(Proposal(OWNER, Retire("core")))
    assert out.ceased and "True Name" in out.why
    assert "core" in k.store


def test_scripture_cannot_be_contradicted():
    k = small()
    p = Proposal("nervous", Link("a", "b"))
    p.contradicts.append(SourceRef.new(Tier.Scripture, "Romans 8:11"))
    out = k.submit(p)
    assert out.ceased and "Scripture" in out.why


def test_a_centre_cannot_restructure_and_the_primary_cannot_override_the_council():
    k = small()
    out = k.submit(Proposal("excretion", Retire("d")))
    assert out.ceased and "initiated" in out.why
    out = k.submit(Proposal(PRIMARY, Retire("d")))
    assert out.ceased and "council" in out.why
    assert "d" in k.store


def test_condensation_must_keep_every_source_condition_11():
    k = small()
    link(k, "a", "b")
    link(k, "b", "c")
    out = k.submit(Proposal(OWNER, Condense(group("g", 1, ["P1", "P2"]), ["a", "b", "c"])))
    assert out.ceased and "Continuity" in out.why


def test_no_skipped_stage_and_relationship_before_condensation():
    k = small()
    out = k.submit(Proposal(OWNER, Condense(group("g", 1, ["P1", "P2", "P3"]), ["a", "b", "c"])))
    assert out.ceased and "Completion" in out.why
    link(k, "a", "b")
    link(k, "b", "c")
    out = k.submit(Proposal(OWNER, Condense(group("g", 2, ["P1", "P2", "P3"]), ["a", "b", "c"])))
    assert out.ceased and "skips" in out.why
    before = k.ledger.pool()
    assert k.submit(Proposal(OWNER, Condense(group("g", 1, ["P1", "P2", "P3"]), ["a", "b", "c"]))) == Committed
    assert "a" in k.store and "g" in k.store
    assert k.ledger.pool() > before, "condensing three parts frees capacity"


def test_the_seed_run_crosses_the_threshold_and_mu_ends_higher():
    k = boot(SEED, Settings(total_energy=64))
    crossed = False
    for _ in range(12):
        crossed |= any(c.startswith("condense") for c in k.cycle().committed)
    assert crossed
    assert k.history[-1].value > k.history[0].value
    assert all(s.level == 0 or s.status == Status.Open for s in k.store.values()), "groups wait to be named"


def test_only_the_owner_gives_names():
    k = small()
    out = k.submit(Proposal(PRIMARY, Name("a", "A name")))
    assert out.ceased and "only the owner gives names" in out.why
    assert k.submit(Proposal(OWNER, Name("a", "A name"))) == Committed
    assert k.store["a"].term == "A name"


def test_release_frees_energy_but_never_the_core_or_a_part_of_a_group():
    k = small()
    link(k, "a", "b")
    link(k, "b", "c")
    assert k.submit(Proposal(OWNER, Condense(group("g", 1, ["P1", "P2", "P3"]), ["a", "b", "c"]))) == Committed
    out = k.owner(OwnerAction("release", ("a",)))
    assert out.ceased and "part of a higher unit" in out.why
    assert k.owner(OwnerAction("release", ("core",))).ceased
    before = k.ledger.pool()
    assert k.owner(OwnerAction("release", ("d",))) == Committed
    assert k.ledger.pool() > before, "cessation below frees energy"
    assert "d" not in k.store
    assert any(isinstance(p.kind, AddSid) and p.kind.sid.id == "d" for p, _ in k.inbox), "its words are kept"


def test_learned_suggestions_still_pass_c():
    """A suggester can only propose. A suggestion naming an SID that does not exist goes nowhere."""
    k = small()
    k.link_suggester = lambda store: [("a", "d", 0.9), ("a", "ghost", 0.99)]
    props = k._nervous()
    reasons = [p.reason for p in props]
    assert any(r.startswith("learned relatedness") for r in reasons)
    assert all("ghost" not in (p.kind.a, p.kind.b) for p in props)


def test_owner_actions_parse_and_reject_bad_lines():
    acts = OwnerAction.parse_all("# note\nname\tG1-3\tA name\nlink\ta\tb\nadmit\tx\nrelease\ty\n")
    assert [a.verb for a in acts] == ["name", "link", "admit", "release"]
    with pytest.raises(ValueError):
        OwnerAction.parse_all("name\tonly-one-field\n")
