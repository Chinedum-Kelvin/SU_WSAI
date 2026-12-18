"""The SU as a running multiverse, its Word foundation, the Dream Door, and the game server."""

import json
import pickle
import re
import shutil
import subprocess
import threading
import urllib.request
from pathlib import Path

import numpy as np
import pytest

from wsai.life.life import HUMAN_TWIN, ORIGINS
from wsai.su.cosmos import EARTH, SU, Plane, genome_hash
from wsai.su.door import Door
from wsai.su.records import Chainlet
from wsai.su.server import CLIENT, Engine, load_world, save_world, serve
from wsai.su.word import FOUNDING, ApiBible, read_founding

SMALL = dict(EARTH, width=16, height=16, capacity=150, natives=20, season=60, stage_len=20)


def small_planes():
    return {
        "consumptive": Plane("consumptive", "The Deep", "material", 0, dict(SMALL, regrow=0.05)),
        "configurative": Plane("configurative", "The Middle Realm", "earth", 1, dict(SMALL), first_universes=2),
        "creative": Plane("creative", "The Bright Expanse", "heaven", 2, dict(SMALL, regrow=0.06)),
    }


def grown(rounds=12):
    su = SU.start(None, small_planes())
    for _ in range(rounds):
        su.round(60)
    return su


# ---------------- the Word ----------------

def fake_api(calls):
    def fetch(url, headers):
        calls.append((url, headers))
        if url.endswith("/v1/bibles?language=eng"):
            return {"data": [{"id": "kjv1", "name": "King James", "abbreviation": "KJV"},
                             {"id": "nasb95", "name": "New American Standard Bible 1995", "abbreviation": "NASB1995"}]}
        m = re.search(r"/verses/([A-Z0-9.]+)\?", url)
        return {"data": {"reference": m.group(1), "content": f"  text of {m.group(1)} ", "copyright": "(c) Lockman"}}
    return fetch


def test_the_word_is_read_from_api_bible_and_only_its_hash_is_kept():
    calls = []
    src = ApiBible("SECRET-KEY", fetch=fake_api(calls))
    assert src.find_nasb1995() == "nasb95"
    f = read_founding(src, FOUNDING[:3])
    assert all(w["read"] and len(w["sha256"]) == 64 and "text" not in w for w in f)
    assert calls[0][1]["api-key"] == "SECRET-KEY"
    su = SU.start(src, small_planes(), FOUNDING[:5])
    blob = pickle.dumps(su) + json.dumps(su.chain.entries, default=str).encode()
    assert b"SECRET-KEY" not in blob, "the key is never stored"
    assert b"text of GEN" not in blob, "the verse text is never stored, only its hash"


def test_without_a_key_the_su_stands_on_references_marked_unread():
    f = read_founding(None)
    assert len(f) == 40 and not any(w["read"] for w in f)
    with pytest.raises(Exception):
        ApiBible("")


def test_universes_are_formed_from_the_word():
    a, b = SU.start(None, small_planes()), SU.start(None, small_planes())
    assert [u.seed for u in a.universes.values()] == [u.seed for u in b.universes.values()]
    c = SU.start(None, small_planes(), FOUNDING[::-1])
    assert [u.seed for u in a.universes.values()] != [u.seed for u in c.universes.values()]


# ---------------- records ----------------

def test_records_detect_tampering():
    ch = Chainlet("u")
    for i in range(5):
        ch.append(event="x", i=i)
    assert ch.verify() == 5
    ch.entries[2]["body"]["i"] = 99
    with pytest.raises(ValueError):
        ch.verify()


# ---------------- the multiverse ----------------

def test_every_universe_starts_empty_and_life_comes_only_after_refinement():
    su = SU.start(None, small_planes())
    assert all(not u.sim.alive.any() for u in su.universes.values())
    su2 = grown()
    for u in su2.universes.values():
        if u.sim.natives_born_tick is not None:
            assert u.sim.world_condensations >= u.sim.cfg.native_after
    assert any(u.has_natives() for u in su2.universes.values())


def test_energy_balances_across_the_whole_su():
    su = grown()
    e = su.check_energy()
    assert e["exported"] == pytest.approx(e["imported"] + e["outflow"])


def _a_living(u):
    return int(np.flatnonzero(u.sim.alive)[0])


def _room(v):
    """v0.9 beings live longer, so small test worlds can be full: let one die to make room
    (its body returns to the ground; the energy law holds), as the v0.8 tests do."""
    if v.sim.alive.all():
        v.sim._die(int(np.flatnonzero(v.sim.alive)[-1]), "test")


def test_a_crossing_keeps_identity_and_moves_energy_not_creates_it():
    su = grown()
    u, v = [x for x in su.universes.values()  # v0.11: ordinary worlds (the Camp already holds trainees)
            if x.sim.alive.any() and getattr(x, "host", None) is None][:2]
    slot = _a_living(u)
    u.sim.mu[slot] = 0.42
    _room(v)
    imported_before = v.sim.world.ledger.imported  # v0.11: the Camp's trainees coming home are imports too
    e = su.cross(u, slot, dest=v, force=True)
    assert e and e["event"] == "crossed" and e["to"] == v.id
    s2 = e["slot"]
    assert v.sim.mu[s2] == pytest.approx(0.42), "identity outlives a world instance"
    assert ORIGINS[int(v.sim.origin[s2])] == "crossed", "foreigners are marked as such (D1)"
    su.check_energy()
    assert v.sim.world.ledger.imported - imported_before == pytest.approx(e["energy"])


def test_a_crossing_without_its_true_name_intact_is_cessation():
    su = grown()
    u, v = [x for x in su.universes.values() if x.sim.alive.any()][:2]
    _room(v)
    e = su.cross(u, _a_living(u), dest=v, force=True)
    s2 = e["slot"]
    v.sim.genomes[s2].W1[0, 0] += 1.0  # C broken
    heat_before = v.sim.world.ledger.heat
    assert su.cross(v, s2, dest=u, force=True) is None
    assert su.crossings[-1]["event"] == "cessation at crossing"
    assert v.sim.world.ledger.heat > heat_before, "only its I goes in; the energy stays as heat"
    su.check_energy()


def test_not_eligible_without_sufficiency_or_completion():
    su = grown()
    u = next(x for x in su.universes.values() if x.sim.alive.any())
    ok, why = su.eligible(u, _a_living(u))
    assert not ok and why


def test_updates_are_the_only_change_and_are_recorded():
    su = grown(2)
    n = len(su.chain.entries)
    su.update({"kind": "plane_laws", "plane": "creative", "set": {"regrow": 0.07}, "scope": "all"})
    assert all(u.sim.world.regrow == 0.07 for u in su._plane_universes("creative"))
    with pytest.raises(ValueError):
        su.update({"kind": "plane_laws", "plane": "creative", "set": {"width": 99}, "scope": "all"})
    su.update({"kind": "add_plane", "name": "dream", "title": "A new plane", "rank": 3})
    assert su._plane_universes("dream")
    assert len(su.chain.entries) > n and su.verify()


def test_sleep_and_wake_resume_exactly(tmp_path):
    su = grown(3)
    su.save(tmp_path / "su.pkl")
    twin = SU.load(tmp_path / "su.pkl")
    for x in (su, twin):
        x.round(40)
    assert [u.sim.log["pop"] for u in su.universes.values()] == [u.sim.log["pop"] for u in twin.universes.values()]


def test_new_universes_unfold_on_their_own():
    planes = small_planes()
    planes["consumptive"].birth_every = 200
    su = SU.start(None, planes)
    for _ in range(6):
        su.round(60)
    assert len(su._plane_universes("consumptive")) >= 2


# ---------------- the Dream Door ----------------

def opened(su, door):
    u = door.earth_type()[0]
    if not u.sim.alive.any():
        for _ in range(30):
            su.advance(u, 60)
            if u.sim.alive.any():
                break
    u.sim.gate_opened.setdefault("humans", u.sim.tick)  # for the test: the world is ready
    return u


def test_the_door_stays_shut_until_a_world_can_hold_humans():
    su = SU.start(None, small_planes())
    d = Door(su)
    r = d.enter("Chidalu", consent=True)
    assert not r["ok"] and "not opened" in r["why"] and r["status"]["open"] is False
    assert not d.beings, "no being is made before the door opens"


def test_only_the_headset_stage_is_offered():
    su = SU.start(None, small_planes())
    d = Door(su)
    for stage in ("dream", "crossing"):
        r = d.enter("x", stage=stage, consent=True)
        assert not r["ok"] and ("Not yet" in r["why"] or "Held" in r["why"])


def test_a_human_twin_enters_acts_and_wakes_keeping_what_it_became():
    su = grown(4)
    d = Door(su)
    u = opened(su, d)
    r = d.enter("Chidalu", consent=True)
    assert r["ok"]
    b = d.beings[r["token"]]
    assert ORIGINS[int(u.sim.origin[b.slot])] == "human twin" and u.sim.origin[b.slot] == HUMAN_TWIN
    from wsai.life.life import MOVES

    s = u.sim
    x0, y0 = int(s.px[b.slot]), int(s.py[b.slot])
    name, (dx, dy) = next((n, m) for n, m in zip(("north", "east", "south", "west"), MOVES.values())
                          if s.occ[(y0 + m[1]) % s.cfg.height, (x0 + m[0]) % s.cfg.width] < 0)
    assert d.act(r["token"], name)["ok"]
    su.advance(u, 1)
    if s.alive[b.slot]:  # it moves exactly where its driver chose
        assert (int(s.px[b.slot]), int(s.py[b.slot])) == ((x0 + dx) % s.cfg.width, (y0 + dy) % s.cfg.height)
    v = d.view(r["token"])
    assert v["inside"] and len(v["tiles"]) == 15 and v["inscription"]["ref"]
    u.sim.mu[b.slot] = 0.3
    w = d.leave(r["token"])
    assert w["awake"] and b.mu == pytest.approx(0.3)
    su.check_energy()
    assert su.outflow > 0
    again = d.enter("Chidalu", token=r["token"])
    assert again["ok"]
    assert su.universes[b.universe].sim.mu[b.slot] == pytest.approx(0.3), "it comes back as what it became"
    assert not d.enter("Chidalu")["ok"], "a name belongs to one being"


def test_a_twin_cannot_command_anything_but_itself():
    su = grown(4)
    d = Door(su)
    u = opened(su, d)
    t = d.enter("A", consent=True)["token"]
    for bad in ("pause", "delete", "set_law", "north; rm"):
        assert not d.act(t, bad)["ok"]


# ---------------- the game server ----------------

def test_the_game_server_end_to_end(tmp_path):
    su = grown(4)
    d = Door(su)
    opened(su, d)
    save_world(tmp_path, su, d)
    su2, d2 = load_world(tmp_path)
    eng = Engine(su2, d2, tmp_path, tps=20, budget=0.02)
    httpd = serve(eng, "127.0.0.1", 0)
    port = httpd.server_address[1]
    th = threading.Thread(target=httpd.serve_forever, daemon=True)
    th.start()
    eng.start()
    base = f"http://127.0.0.1:{port}"

    def get(p):
        with urllib.request.urlopen(base + p, timeout=10) as r:
            return r.read()

    def post(p, body):
        req = urllib.request.Request(base + p, json.dumps(body).encode(), {"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=10) as r:
            return json.loads(r.read())

    try:
        assert b"<canvas" in get("/")
        assert json.loads(get("/api/door"))["open"] is True
        r = post("/api/enter", {"name": "Kelvin", "consent": True})
        assert r["ok"]
        t = r["token"]
        assert post("/api/act", {"token": t, "action": "north"})["ok"]
        v = json.loads(get(f"/api/view?token={t}"))
        assert v["inside"] and "energy" in v
        assert json.loads(get(f"/api/inscription?token={t}"))["ref"]
        at = json.loads(get("/api/atlas"))
        assert len(at["planes"]) == 3
        assert post("/api/leave", {"token": t})["awake"]
    finally:
        eng.stop.set()
        httpd.shutdown()
        eng.thread.join(timeout=5)
    assert eng.error is None
    eng.save()
    assert (tmp_path / "world.pkl").exists()


@pytest.mark.skipif(shutil.which("node") is None, reason="node not installed")
def test_the_client_script_parses(tmp_path):
    html = CLIENT.read_text(encoding="utf-8")
    js = re.search(r"<script>(.*)</script>", html, re.S).group(1)
    (tmp_path / "c.js").write_text(js, encoding="utf-8")
    subprocess.run(["node", "--check", str(tmp_path / "c.js")], check=True)
