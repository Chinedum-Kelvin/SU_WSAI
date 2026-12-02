"""Decision 18 (b), the owner's call of 29 November 2026: "An emergency freeze, signed by you and recorded with
its reason. It is a host action like sleep, never a command to a being, so A2 stays whole." Each test holds the
code to one part of that call."""

import json

import pytest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from wsai.data import chain as ch
from wsai.su import govern
from wsai.su.cosmos import SU
from wsai.su.door import Door
from wsai.su.server import FREEZE_ANSWER, FREEZE_REQUEST, Engine

from test_su import small_planes


def _owned():
    owner = Ed25519PrivateKey.generate()
    return SU.start(None, small_planes(), owner_public=ch.public_hex(owner)), owner


def _freeze(owner, on=True, reason="a test", at="2026-12-02T00:00:00+00:00"):
    return govern.sign_patch({"kind": "freeze", "on": on, "reason": reason, "at": at}, owner)


def _ticks(su):
    return {uid: u.sim.tick for uid, u in su.universes.items()}


def test_a_frozen_su_does_not_move_and_a_thawed_one_does():
    su, owner = _owned()
    su.freeze(_freeze(owner, reason="checking a strange reading"))
    before = _ticks(su)
    su.round(30)
    assert _ticks(su) == before  # like sleep: no time passes inside
    su.freeze(_freeze(owner, on=False, reason="", at="2026-12-02T01:00:00+00:00"))
    su.round(30)
    assert all(su.universes[u].sim.tick > t for u, t in before.items())


def test_a_freeze_needs_the_owners_signature_and_a_reason():
    su, owner = _owned()
    with pytest.raises(govern.Refused, match="signature"):
        su.freeze({"kind": "freeze", "on": True, "reason": "unsigned"})
    with pytest.raises(govern.Refused, match="signature"):
        su.freeze(_freeze(Ed25519PrivateKey.generate()))  # someone else's key
    with pytest.raises(ValueError, match="reason"):
        su.freeze(_freeze(owner, reason=" "))
    assert su.frozen is None


def test_an_su_without_the_owners_key_cannot_be_frozen():
    su = SU.start(None, small_planes())
    with pytest.raises(govern.Refused, match="owner set"):
        su.freeze(_freeze(Ed25519PrivateKey.generate()))


def test_a_freeze_is_recorded_with_its_reason_and_the_chain_still_verifies():
    su, owner = _owned()
    e = su.freeze(_freeze(owner, reason="energy did not balance"))
    assert e["by"] == "the owner, signed" and e["layer"] == "ground" and e["reason"] == "energy did not balance"
    body = su.chain.entries[-1]["body"]
    assert body["kind"] == "freeze" and body["on"] is True and body["reason"] == "energy did not balance"
    assert su.atlas()["frozen"]["reason"] == "energy did not balance"
    su.verify()


def test_an_old_signed_thaw_cannot_be_sent_again():
    su, owner = _owned()
    thaw = _freeze(owner, on=False, reason="", at="2026-12-02T01:00:00+00:00")
    su.freeze(_freeze(owner))
    su.freeze(thaw)
    su.freeze(_freeze(owner, at="2026-12-02T02:00:00+00:00"))  # frozen again
    with pytest.raises(govern.Refused, match="already used"):
        su.freeze(thaw)
    assert su.frozen


def test_freezing_says_and_does_nothing_to_any_being():
    su, owner = _owned()
    u = next(iter(su.universes.values()))
    alive, energy = u.sim.alive.copy(), u.sim.energy.copy()
    su.freeze(_freeze(owner))
    assert (u.sim.alive == alive).all() and (u.sim.energy == energy).all()  # A2: never a command to a being


def test_an_older_save_wakes_unfrozen():
    su, _ = _owned()
    del su.frozen, su.freeze_seen
    su.upgrade()
    assert su.frozen is None and su.freeze_seen == []


def test_the_running_engine_takes_a_signed_request_and_stops_moving(tmp_path):
    su, owner = _owned()
    eng = Engine(su, Door(su), tmp_path, budget=0.02)
    (tmp_path / FREEZE_REQUEST).write_text(json.dumps(_freeze(owner, reason="from the command")), encoding="utf-8")
    eng.step()
    assert su.frozen and not (tmp_path / FREEZE_REQUEST).exists()
    assert json.loads((tmp_path / FREEZE_ANSWER).read_text(encoding="utf-8"))["ok"]
    before = _ticks(su)
    eng.step()
    assert _ticks(su) == before


def test_the_command_freezes_and_thaws_a_saved_su(tmp_path, monkeypatch):
    from wsai import cli

    monkeypatch.chdir(tmp_path)
    priv, pub = ch.keygen("owner", tmp_path / "keys")
    cli.main(["su", "start", "--offline", "--state", "st"])
    with pytest.raises(SystemExit, match="--sign"):
        cli.main(["su", "freeze", "--reason", "x", "--state", "st"])
    cli.main(["su", "freeze", "--reason", "checking", "--sign", str(priv), "--state", "st"])
    from wsai.su.server import load_world

    su, _ = load_world(tmp_path / "st")
    assert su.frozen["reason"] == "checking"
    cli.main(["su", "freeze", "--off", "--sign", str(priv), "--state", "st"])
    su, _ = load_world(tmp_path / "st")
    assert su.frozen is None


# ---------------- the review of pull request 10 ----------------

def test_a_signed_patch_that_changed_nothing_cannot_be_replayed_later():
    su, owner = _owned()
    thaw = _freeze(owner, on=False, reason="", at="2026-12-02T01:00:00+00:00")
    assert su.freeze(thaw).get("unchanged")  # already thawed: nothing changes, but the signature is spent
    su.freeze(_freeze(owner))
    with pytest.raises(govern.Refused, match="already used"):
        su.freeze(thaw)
    assert su.frozen


def test_reading_a_stone_is_refused_while_frozen(tmp_path):
    import threading
    import urllib.error
    import urllib.request

    from wsai.su.server import serve

    su, owner = _owned()
    eng = Engine(su, Door(su), None)
    su.freeze(_freeze(owner))
    httpd = serve(eng, "127.0.0.1", 0)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    try:
        with pytest.raises(urllib.error.HTTPError) as e:
            urllib.request.urlopen(f"http://127.0.0.1:{httpd.server_address[1]}/api/inscription?token=x", timeout=5)
        assert e.value.code == 423
    finally:
        httpd.shutdown()
        httpd.server_close()


def test_the_command_never_falls_back_to_the_save_while_a_server_may_be_live(tmp_path, monkeypatch):
    from wsai import cli
    from wsai.su.server import SERVING, load_world

    monkeypatch.chdir(tmp_path)
    priv, _ = ch.keygen("owner", tmp_path / "keys")
    cli.main(["su", "start", "--offline", "--state", "st"])
    (tmp_path / "st" / SERVING).write_text("1", encoding="utf-8")  # a server that does not answer
    monkeypatch.setattr(cli, "cmd_su_freeze", lambda a, s, su, d, wait=0.3, f=cli.cmd_su_freeze: f(a, s, su, d, wait))
    with pytest.raises(SystemExit, match="--saved"):
        cli.main(["su", "freeze", "--reason", "slow server", "--sign", str(priv), "--state", "st"])
    assert (tmp_path / "st" / FREEZE_REQUEST).exists()  # left for the server
    assert load_world(tmp_path / "st")[0].frozen is None  # the save was not touched
    cli.main(["su", "freeze", "--reason", "it had stopped", "--sign", str(priv), "--state", "st", "--saved"])
    su, _ = load_world(tmp_path / "st")
    assert su.frozen["reason"] == "it had stopped"
    assert not (tmp_path / "st" / SERVING).exists() and not (tmp_path / "st" / FREEZE_REQUEST).exists()
