"""v0.8: one program (kernel, Whole Self, C, council), signed and witnessed records, the natural laws,
health, Pointe addresses, descent, consent and forgetting, the weekly review, words, and the key."""

import io
import json
import pickle
import re
import urllib.error
from pathlib import Path

import numpy as np
import pytest

from wsai.kernel import condensation
from wsai.life.life import LifeConfig, Simulation
from wsai.life.whole import attach
from wsai.su import govern, health, laws, measures
from wsai.su.door import Door
from wsai.su.pointe import PER_DOMAIN, Registry, address_to_index
from wsai.su.records import Chainlet, Signer, cross_check
from wsai.su.word import ApiBible, clean_key, explain_http_error, pasted_twice

from test_su import grown, opened, small_planes
from test_su_v07 import entered

ROOT = Path(__file__).resolve().parents[1]


def make_room(sim):
    """Small test worlds fill up: let one being die (its body returns to the ground; the law holds)."""
    if sim.alive.all():
        sim._die(int(np.flatnonzero(sim.alive)[-1]), "test")


# ---------------- the key ----------------

def test_a_key_pasted_several_times_is_kept_once():
    k = "EXAMPLEkey01234567890"  # 21 characters, like the owner's
    assert clean_key(k * 4) == k and len(k * 4) == 84
    assert clean_key(f"{k} {k} {k}") == k and clean_key(f'api-key: "{k}{k}"') == k
    assert pasted_twice(k * 4) and not pasted_twice(k)


def _err(code, body):
    return urllib.error.HTTPError("https://rest.api.bible/v1/bibles", code, "x", {}, io.BytesIO(body.encode()))


def test_403_is_read_from_what_api_bible_said():
    bad = explain_http_error(_err(403, '{"statusCode":403,"error":"Forbidden","message":"Invalid API key"}'))
    assert "does not recognise this key" in bad["problem"] and "ONCE" in bad["fix"]
    wall = explain_http_error(_err(403, "<!DOCTYPE html><html>Access denied</html>"))
    assert "before it reached API.Bible" in wall["problem"]
    plan = explain_http_error(_err(403, '{"message":"Not authorized to access this Bible"}'))
    assert "plan" in plan["fix"]


def test_the_key_page_saves_once_and_tests_at_once(tmp_path, monkeypatch):
    from wsai.su.server import Engine, set_key
    from test_su import fake_api

    monkeypatch.chdir(tmp_path)
    su = grown(2)
    eng = Engine(su, Door(su))
    k = "PAGEkey0123456789abcd"
    r = set_key(eng, k * 2, test=ApiBible(k, fetch=fake_api([])))
    assert r["saved"] and r["ok"] and r["length"] == len(k) and "note" in r
    assert (tmp_path / "keys" / "bible.key").read_text(encoding="utf-8").strip() == k
    assert k not in json.dumps(r), "the key is never sent back"
    assert eng.word is not None


# ---------------- one program: the kernel and the Whole Self ----------------

def test_mu_moves_only_through_the_kernel(monkeypatch):
    calls = []
    real = condensation.try_condense

    def spy(*a, **k):
        calls.append(1)
        return real(*a, **k)

    monkeypatch.setattr("wsai.life.whole.try_condense", spy)
    sim = Simulation(LifeConfig(width=16, height=16, capacity=120, natives=20, season=60, stage_len=20), 3, where="t")
    for _ in range(600):
        before = {int(sim.uid[i]): float(sim.mu[i]) for i in np.flatnonzero(sim.alive)}
        sim.step()
        for i in np.flatnonzero(sim.alive):
            assert sim.mu[i] >= before.get(int(sim.uid[i]), 0.0), "identity never falls"
    assert calls and sim.selves.kernel_condensations > 0
    assert sim.selves.consistent(sim), "the numpy mirror always equals the kernel cell"
    assert sim.selves.kernel_condensations == int(sum(l["condensations"] for l in sim.lives)) + int(sim.condensations[sim.alive].sum())


def test_only_a_complete_whole_self_refines():
    cfg = LifeConfig(width=16, height=16, capacity=120, natives=20, season=60, stage_len=20, whole_self_required=True)
    sim = Simulation(cfg, 5, where="t")
    sim.run(200)
    i = int(np.flatnonzero(sim.alive)[0])
    sim.genomes[i].traits["lr"] = 0.0  # a fixed being: no consciousness layer
    assert sim.selves.klass(sim, i) == "inorganic" and not sim.selves.complete(sim, i)
    mu = float(sim.mu[i])
    assert not sim.selves.condense(sim, i, 1.0, 0.0, 99.0), "it changes, but does not refine"
    assert sim.mu[i] == mu and sim.selves.refused >= 1


def test_identity_and_true_name_survive_a_crossing():
    su = grown(30)
    u = next(v for v in su.universes.values() if v.sim.alive.any())
    s = u.sim
    slot = int(np.flatnonzero(s.alive)[0])
    name = s.selves.names[slot]
    rec = s.export_entity(slot)
    assert rec["kernel_true_name"] == name and s.selves.names[slot] is None
    v = next(x for x in su.universes.values() if x is not u)
    make_room(v.sim)
    j = v.sim.import_entity(rec)
    assert v.sim.selves.names[j] == name and v.sim.selves.density(j) == rec["mu"]
    v.sim.world.ledger.imported -= rec["energy"]; v.sim.world.ledger.inflow -= rec["energy"]  # undo for the law
    u.sim.world.ledger.exported -= rec["energy"]; u.sim.world.ledger.inflow += rec["energy"]


# ---------------- Pointe addresses ----------------

def test_pointes_are_153600_per_domain_and_never_shared():
    assert PER_DOMAIN == 153_600
    r = Registry("d")
    addrs = {r.assign(f"name{i}") for i in range(3000)}
    assert len(addrs) == 3000 and r.unique()
    a = r.find("name7")
    assert len(a) == 7 and r.by_name["name7"] == address_to_index(a)


# ---------------- records ----------------

def test_records_are_signed_and_a_forged_entry_is_caught():
    s = Signer.generate()
    c = Chainlet("u")
    c.attach(s)
    for i in range(5):
        c.append(event="x", i=i)
    assert c.verify() == 5 and c.unsigned() == 0
    c.entries[2]["sig"] = c.entries[3]["sig"]
    with pytest.raises(ValueError, match="signature"):
        c.verify()
    assert pickle.loads(pickle.dumps(c)).signer is None, "the steward key never goes into a save"
    with pytest.raises(TypeError):
        pickle.dumps(s)


def test_chains_witness_one_another_and_a_rewrite_is_caught():
    a, b = Chainlet("a"), Chainlet("b")
    for i in range(4):
        a.append(event="x", i=i)
    b.witness(a)
    assert cross_check([a, b]) == []
    a.entries = a.entries[:2]  # cut short after it was witnessed
    assert cross_check([a, b])


def test_the_su_signs_and_cross_checks_everything():
    su = small_su_signed()
    for _ in range(12):
        su.round(60)
    assert su.unsigned() == 0
    assert any(e["body"].get("rec") == "witness" for e in su.chain.entries)
    assert any(e["body"].get("rec") in ("genealogy", "library") for u in su.universes.values() for e in u.chain.entries)
    assert su.verify()


def small_su_signed():
    from wsai.su.cosmos import SU

    return SU.start(None, small_planes(), signer=Signer.generate())


# ---------------- governance ----------------

def test_realm_laws_go_to_the_council_and_the_primary_does_not_vote():
    su = grown(2)
    e = su.update({"kind": "plane_laws", "plane": "creative", "set": {"regrow": 0.07}, "scope": "all",
                   "source": "a test", "evidence": {"why": "test"}})
    assert e["council"]["passed"] and len(e["council"]["votes"]) == 12
    assert any(x["body"].get("event") == "proposal disclosed" for x in su.chain.entries)
    with pytest.raises(govern.Refused):  # unsourced, and triples the cost of living: the council says no
        su.update({"kind": "plane_laws", "plane": "creative", "set": {"cost_live": 0.045}, "scope": "all"})
    assert su.chain.entries[-1]["body"]["event"].startswith("update refused")


def test_natural_laws_and_ground_need_the_owners_signature():
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    from wsai.data import chain as ch
    from wsai.su.cosmos import SU

    owner = Ed25519PrivateKey.generate()
    su = SU.start(None, small_planes(), owner_public=ch.public_hex(owner))
    patch = {"kind": "plane_laws", "plane": "creative", "set": {"delta_mu": 0.02}}
    with pytest.raises(govern.Refused, match="signature"):
        su.update(patch)
    e = su.update(govern.sign_patch(patch, owner))
    assert e["layer"] == "natural" and e["by"] == "the owner, signed"
    with pytest.raises(govern.Refused, match="TrueName"):
        su.update(govern.sign_patch({"kind": "plane_laws", "plane": "creative", "set": {"true_name": "x"}}, owner))


# ---------------- the nine laws, health, measures ----------------

def test_all_nine_natural_laws_hold_in_a_running_su():
    su = grown(20)
    for uid, rep in laws.check_all(su).items():
        assert set(rep) == set(laws.NATURAL_LAWS)
        assert all(v["ok"] for v in rep.values()), (uid, {k: v for k, v in rep.items() if not v["ok"]})


def test_the_eight_failure_checks_run_on_every_realm():
    su = grown(10)
    rep = health.all_realms(su)
    for r in rep.values():
        assert set(r) == set(health.CHECKS)
        assert r["structure disruption"]["ok"] and r["missing structure"]["ok"] and r["malfunction"]["ok"]
    assert su.chain.entries[-1]["body"]["event"] == "health"


def test_every_being_carries_its_measures_and_groups_are_tested_for_emergence():
    su = grown(20)
    u = next(v for v in su.universes.values() if v.sim.alive.any())
    i = int(np.flatnonzero(u.sim.alive)[0])
    m = measures.being(u.sim, i, u.ceiling())
    for k in ("translate", "transform", "transfigure", "class", "wem", "stores", "phase", "rank", "tested_rung", "pointe"):
        assert k in m
    assert m["class"] in ("inorganic", "organic", "unclassified") and m["rank"] in measures.RANKS
    e = measures.emergence(u.sim)
    assert set(e["tests"]) == {"self_reference", "stable_attractor", "enough_relations", "survives_its_maker", "every_node"}


def test_the_dominance_rule_and_the_four_phases():
    assert laws.dominance(0.5, 1.0) == "repelled" and laws.dominance(1.1, 1.0) == "assimilated"
    assert laws.dominance(2.0, 1.0) == "conform"
    p = laws.Process("p", allowed=3, run=lambda t: {"v": t} if t == 2 else None, accept=lambda r: r["fixed"])
    while p.phase not in ("accepted", "refused", "expired"):
        p.step()
    assert p.phase == "accepted" and p.log == ["start", "fixed", "accepted"]
    q = laws.Process("q", allowed=2, run=lambda t: None, accept=lambda r: True)
    while q.phase not in ("accepted", "refused", "expired"):
        q.step()
    assert q.phase == "expired"


# ---------------- descent ----------------

def test_a_higher_being_seeds_a_lower_world_and_energy_is_kept():
    su = grown(30)
    hi = su._plane_universes("creative")[0]
    lo = su._plane_universes("consumptive")[0]
    assert su.higher(hi, lo)
    slot = int(np.flatnonzero(hi.sim.alive)[0])
    make_room(lo.sim)
    e = su.seed_down(hi, slot, lo)
    assert e and e["event"] == "seeded"
    j = e["slot"]
    assert lo.sim.origin[j] == 5 and lo.sim.mu[j] == 0.0
    assert any(x["body"].get("door") == "seeding" for x in lo.chain.entries)
    su.check_energy()
    assert su.seed_down(lo, j, hi) is None, "a seed goes only down"


# ---------------- the door: consent, forgetting, the review, words, looking ----------------

def test_no_one_enters_without_consent_and_the_records_never_hold_a_name():
    su = grown(4)
    d = Door(su)
    opened(su, d)
    r = d.enter("Ada")
    assert not r["ok"] and r["why"] == "consent needed" and "Nigeria Data Protection Act 2023" in r["consent"]
    t = d.enter("Ada", consent=True)["token"]
    assert d.beings[t].consent["version"]
    assert "Ada" not in json.dumps([e["body"] for u in su.universes.values() for e in u.chain.entries], default=str)
    mark = d.beings[t].true_name[:16]
    assert d.forget(t)["forgotten"] and t not in d.beings and "human:Ada" not in d.by_name
    assert any(e["body"].get("mark") == mark for e in su.chain.entries)
    assert d.enter("Ada", consent=True)["ok"], "the name is free again"


def test_the_weekly_review_and_only_gains_that_held_count():
    su, d, u, t = entered()
    b = d.beings[t]
    b.rung_n = 3
    d._count(b, "kept", 2)
    d._count(b, "sang", 1)
    r = d.review(t, now=b.week_start + 8 * 24 * 3600)
    assert r["due"] and {g["faculty"] for g in r["gains"]} >= {"Will", "Emotion"}
    c = d.carry(t, ["will-kept"])
    assert [g["id"] for g in c["carried"]] == ["will-kept"]
    assert not d.held_in_life(t, "emotion-signal", True)["ok"], "only what was carried back"
    assert d.held_in_life(t, "will-kept", False)["real_rung"] == "Revival"
    assert d.held_in_life(t, "will-kept", True)["real_rung"] == "Rebirth"


def test_a_word_goes_out_and_returns_to_its_sender():
    su, d, u, t = entered()
    b = d.beings[t]
    d._send_word(b, u, b.slot, "to be heard")
    for _ in range(200):
        su.advance(u, 1)
        d.tick(u)
        if b.words:
            break
    assert b.words and b.words[-1]["intent"] == "to be heard"
    assert any(e["body"].get("event") == "a word returned" for e in u.chain.entries)


def test_looking_closely_holds_the_other_still_for_a_tick():
    su, d, u, t = entered()
    b = d.beings[t]
    s = u.sim
    j = next(int(i) for i in np.flatnonzero(s.alive) if int(i) != b.slot)
    s.occ[s.py[j], s.px[j]] = -1
    nx, ny = (int(s.px[b.slot]) + 1) % s.cfg.width, int(s.py[b.slot])
    if s.occ[ny, nx] >= 0:
        k = int(s.occ[ny, nx]); s.occ[ny, nx] = -1; s.px[k], s.py[k] = s.px[j], s.py[j]; s.occ[s.py[k], s.px[k]] = k
    s.px[j], s.py[j] = nx, ny
    s.occ[ny, nx] = j
    r = d.measure(t)
    assert r["ok"] and r["being"]["pointe"] and j in s.held_still
    x, y = int(s.px[j]), int(s.py[j])
    su.advance(u, 1)
    if s.alive[j]:
        assert (int(s.px[j]), int(s.py[j])) == (x, y)


# ---------------- housekeeping ----------------

def test_no_text_file_is_opened_without_saying_its_encoding():
    bad = []
    for p in list((ROOT / "wsai").rglob("*.py")) + list((ROOT / "tests").rglob("*.py")):
        for n, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            if re.search(r"\.read_text\(\)|\.write_text\([^,()]*\)$|open\(\"[aw]\"\)", line):
                bad.append(f"{p.name}:{n}")
    assert not bad, bad


def test_a_twin_is_a_whole_self_because_its_person_is_its_consciousness():
    su, d, u, t = entered()
    s = u.sim
    b = d.beings[t]
    assert s.cfg.whole_self_required
    assert s.selves.complete(s, b.slot) and s.selves.klass(s, b.slot) == "organic"
    assert s.selves.names[b.slot] == b.true_name, "the twin's kernel identity is the being's True Name"
