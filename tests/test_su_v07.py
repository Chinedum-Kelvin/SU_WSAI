"""v0.7: the Bible key made easy, climbing only higher, controls that answer back, the story,
and the game improving itself from its own play."""

import json
import urllib.error

import numpy as np
import pytest

from wsai import cli
from wsai.life.life import EAT_A, MOVES, NATIVE
from wsai.su import story
from wsai.su.cosmos import SU
from wsai.su.door import Door
from wsai.su.improve import analyse, write
from wsai.su.word import ApiBible, clean_key, diagnose, find_key, save_key

from test_su import fake_api, grown, opened, small_planes


# ---------------- the key ----------------

def test_keys_pasted_on_windows_are_cleaned():
    assert clean_key('  "EXAMPLEkey0123456789"  ') == "EXAMPLEkey0123456789"
    assert clean_key("api-key: abcd1234efgh") == "abcd1234efgh"


def test_key_set_writes_a_local_file_found_without_environment_variables(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("WSAI_BIBLE_KEY", raising=False)
    monkeypatch.delenv("WSAI_BIBLE_KEY_FILE", raising=False)
    monkeypatch.setattr("wsai.su.word.HOME_KEY", tmp_path / "nohome" / "bible.key")
    assert find_key()[0] == ""
    cli.main(["su", "key", "set", "--value", '"TESTKEY12345"', "--offline"])  # v0.8: set also tests, unless offline
    (tmp_path / "keys" / "bible.key").write_text("﻿TESTKEY12345\r\n", encoding="utf-8")  # as Notepad saves it
    key, where = find_key()
    assert key == "TESTKEY12345" and "bible.key" in where
    cli.main(["su", "key", "where"])
    assert "TEST" in capsys.readouterr().out
    with pytest.raises(Exception):
        save_key("short")


def test_diagnose_says_plainly_what_is_wrong():
    def deny(url, headers):
        raise urllib.error.HTTPError(url, 401, "Unauthorized", {}, None)

    def offline(url, headers):
        raise urllib.error.URLError("no route")

    r = diagnose(ApiBible("BADKEY000", fetch=deny))
    assert not r["ok"] and "401" in r["problem"] and "not recognise" in r["problem"]
    r = diagnose(ApiBible("KEY00000", fetch=offline))
    assert not r["ok"] and "reach" in r["problem"]
    r = diagnose(ApiBible("GOODKEY00", fetch=fake_api([])))
    assert r["ok"] and r["nasb1995"] == "nasb95" and r["sample"]["copyright"]


def test_an_offline_su_can_read_the_word_later_as_an_update():
    su = SU.start(None, small_planes())
    seeds = [u.seed for u in su.universes.values()]
    e = su.read_word(ApiBible("GOODKEY00", fetch=fake_api([])))
    assert e["read"] == 40 and all(w["read"] for w in su.founding)
    assert [u.seed for u in su.universes.values()] == seeds, "open universes keep the seeds they were born with"
    assert su.chain.entries[-1]["body"]["kind"] == "read_word" and su.verify()


# ---------------- climbing only higher (owner, 24 November 2026) ----------------

def test_climbing_goes_only_somewhere_higher():
    su = grown()
    earth = su._plane_universes("configurative")
    a, b = earth[0], earth[1]
    for d in su.destinations(a, 0):
        assert su.higher(d, a)
    heaven = su._plane_universes("creative")[0]
    deep = su._plane_universes("consumptive")[0]
    assert su.higher(heaven, a) and not su.higher(deep, a)
    assert su.higher(a, b) == (a.ceiling() > b.ceiling())


# ---------------- controls that answer back ----------------

def entered(name="Tester"):
    su = grown(4)
    d = Door(su)
    u = opened(su, d)
    t = d.enter(name, consent=True)["token"]
    return su, d, u, t


def place_gold(s, x, y, amount):
    """Set the gold on one cell, counting the change so the energy law still balances."""
    s.world.ledger.inflow += amount - float(s.world.res[0, y, x])
    s.world.res[0, y, x] = amount


def step(su, d, u, n=1):
    for _ in range(n):
        su.advance(u, 1)
        d.tick(u)


def test_every_action_is_answered():
    su, d, u, t = entered()
    b = d.beings[t]
    s = u.sim
    x, y = int(s.px[b.slot]), int(s.py[b.slot])
    place_gold(s, x, y, 0.0)
    d.act(t, "eat_a")
    step(su, d, u)
    assert "no gold" in b.messages[-1]["text"]
    place_gold(s, x, y, 1.0)
    d.act(t, "eat_a")
    step(su, d, u)
    assert "Gold" in b.messages[-1]["text"] and "ate_gold" in b.flags
    d.act(t, "sing")
    step(su, d, u)
    assert any("song" in m["text"] for m in b.messages)


def test_a_move_into_someone_is_called_blocked():
    su, d, u, t = entered()
    b = d.beings[t]
    s = u.sim
    x, y = int(s.px[b.slot]), int(s.py[b.slot])
    nx, ny = (x + 1) % s.cfg.width, y
    if s.occ[ny, nx] < 0:  # put a native there
        j = int(np.flatnonzero(s.alive & (s.origin == NATIVE))[0])
        s.occ[s.py[j], s.px[j]] = -1
        s.px[j], s.py[j] = nx, ny
        s.occ[ny, nx] = j
    d.act(t, "east")
    step(su, d, u)
    assert b.messages[-1]["text"] == "Someone is standing there."


# ---------------- the story ----------------

def test_the_story_follows_what_the_being_really_does():
    su, d, u, t = entered()
    b = d.beings[t]
    assert b.chapter == 0 and d.view(t)["story"]["key"] == "stone"
    d.read_stone(t)
    assert b.chapter >= 1, "reading the stone opens chapter 2"
    b.flags |= {"met_native", "ate_gold", "burned"}
    step(su, d, u)
    assert story.chapter(b.chapter).key == "season"
    assert [j["chapter"] for j in d.journal][:3] == ["stone", "school", "taste"]


def test_every_saying_is_his_and_cited():
    for c in story.CHAPTERS:
        assert c.saying and c.source and c.speaker in story.SPEAKERS


def test_hints_learn_from_how_long_others_took():
    su, d, u, t = entered()
    b = d.beings[t]
    assert d.hint_due(b) is None
    b.chapter_ticks = 151
    assert d.hint_due(b) == story.CHAPTERS[0].hint
    d.journal += [{"chapter": "stone", "ticks": 20}] * 5
    b.chapter_ticks = 31
    assert "Others usually" in d.hint_due(b), "the hint comes sooner once others have shown it is quick"


# ---------------- the game improving itself ----------------

def test_natives_learn_by_watching_a_player_and_keep_it_only_if_they_condense():
    su, d, u, t = entered()
    b = d.beings[t]
    s = u.sim
    x, y = int(s.px[b.slot]), int(s.py[b.slot])
    learners = np.flatnonzero(s.alive & (s.origin == NATIVE))
    learners = [j for j in learners if s.genomes[j].traits["lr"] > 0]
    j = int(learners[0])
    # stand a learning native beside the twin, and put gold under the twin
    nx = (x + 1) % s.cfg.width
    if s.occ[y, nx] >= 0 and s.occ[y, nx] != j:
        k = int(s.occ[y, nx]); s.occ[y, nx] = -1; s.px[k], s.py[k] = (nx + 3) % s.cfg.width, (y + 3) % s.cfg.height
        s.occ[s.py[k], s.px[k]] = k
    s.occ[s.py[j], s.px[j]] = -1
    s.px[j], s.py[j] = nx, y
    s.occ[y, nx] = j
    place_gold(s, x, y, 1.0)
    before = float(np.abs(s.brains.dW2[j]).sum())
    s.controlled[b.slot] = EAT_A
    su.advance(u, 1)
    d.tick(u)
    assert s.watched[j] >= 1 and s.taught[b.slot] >= 1
    assert float(np.abs(s.brains.dW2[j]).sum()) != before, "what it saw is staged"
    W = s.brains.W2[j].copy()
    s.brains.settle(j, condensed=False)
    assert np.array_equal(s.brains.W2[j], W), "set aside unless it condenses (A1)"


def test_improve_reads_the_play_and_only_proposes(tmp_path):
    su, d, u, t = entered()
    for i in range(6):
        d.fades.append({"chapter": "taste", "lived": 50, "last": "burned", "cause": "hunger"})
        d._new_being(f"x{i}", "human")
    lines, props = analyse(su, d)
    assert props and props[0]["patch"]["kind"] == "plane_laws"
    before = su.planes["configurative"].profile.get("cost_live")
    path = write(su, d, tmp_path)
    assert path.exists() and (tmp_path / "proposals" / "proposal_1.json").exists()
    assert su.planes["configurative"].profile.get("cost_live") == before, "nothing is applied by itself"
    patch = json.loads((tmp_path / "proposals" / "proposal_1.json").read_text(encoding="utf-8"))
    su.update(patch)  # only you apply it
    assert su.chain.entries[-1]["body"]["kind"] == "plane_laws"


def test_older_saves_wake_in_the_new_version(tmp_path):
    from wsai.su.server import load_world, save_world

    su, d, u, t = entered()
    b = d.beings[t]
    for name in ("chapter", "flags", "seasons"):
        delattr(b, name)
    del d.journal
    del u.sim.taught
    save_world(tmp_path, su, d)
    su2, d2 = load_world(tmp_path)
    b2 = d2.beings[t]
    assert b2.chapter == 0 and b2.flags == set() and d2.journal == []
    assert hasattr(su2.universes[u.id].sim, "taught")


def test_a_being_rises_only_as_high_as_its_universe_allows():
    su = grown()
    u = next(x for x in su.universes.values() if x.sim.alive.any())
    slot = int(np.flatnonzero(u.sim.alive)[0])
    u.sim.carried[slot] = 300  # far more good days than any ceiling
    assert u.rung_of(slot) == u.ceiling()
