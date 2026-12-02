"""The game server: runs the SU on its own and lets beings in through the Dream Door.

Python standard library only. One engine thread keeps every universe moving at its own pace;
universes with a player inside move at game speed (a few ticks a second) so a person can live
in them; the rest move as fast as the machine allows. Nothing a player does can pause or
command the SU: a player only chooses what their own twin does next (A2).

    python -m wsai su start          # once: genesis
    python -m wsai su serve          # then open http://127.0.0.1:8740

The host machine can always stop the server (Ctrl+C). That is sleep, not a pause inside the
SU: the state is saved and the SU wakes where it was.
"""

from __future__ import annotations

import json
import threading
import time
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Optional

from .cosmos import SU
from .door import Door

FREEZE_REQUEST = "freeze.request.json"  # decision 18 (b): a signed freeze or thaw for a running SU
FREEZE_ANSWER = "freeze.answer.json"
SERVING = "serving.lock"  # present while `su serve` runs
WHILE_FROZEN = ("/api/mydata", "/api/forget", "/api/leave")  # a person's own data and the way out stay open

CLIENT = Path(__file__).parent / "client" / "index.html"
KEY_PAGE = Path(__file__).parent / "client" / "key.html"


def key_status() -> dict:
    from .word import find_key

    key, src = find_key()
    return {"found": bool(key), "masked": f"{key[:4]}…{key[-2:]}" if key else "", "length": len(key)}


def set_key(engine: "Engine", raw: str, test=None) -> dict:
    """The key page: save the key, test it at once, and if it works let the stones be read (v0.8)."""
    from .word import ApiBible, WordError, clean_key, diagnose, pasted_twice, save_key

    out = {"ok": False, "saved": False}
    if pasted_twice(raw):
        out["note"] = "You pasted the key more than once; it is kept once."
    try:
        save_key(raw)
    except WordError as e:
        out["why"] = str(e)
        return out
    k = clean_key(raw)
    out.update(saved=True, masked=f"{k[:4]}…{k[-2:]}", length=len(k))
    src = ApiBible.from_env() if test is None else test
    rep = diagnose(src)
    if rep["ok"]:
        out.update(ok=True, detail=f"NASB 1995 found; read {rep['sample']['ref']}. {rep['sample']['copyright']}")
        engine.word, engine.verses = src, {}
    else:
        out.update(problem=rep["problem"], fix=rep["fix"])
    return out


class Engine:
    def __init__(self, su: SU, door: Door, state: Optional[Path] = None, tps: float = 4.0,
                 budget: float = 0.12, save_every: float = 60.0, word=None):
        self.su, self.door, self.state = su, door, state
        self.tps, self.budget, self.save_every = tps, budget, save_every
        self.lock = threading.RLock()
        self.stop = threading.Event()
        self.word = word
        self.verses: dict = {}
        self._rr = 0
        self._last_save = time.time()
        self.thread: Optional[threading.Thread] = None
        self.error: Optional[str] = None

    def take_freeze_request(self) -> Optional[str]:
        """Decision 18 (b): `su freeze` leaves a signed request beside the save while the SU is served;
        the engine applies it here, on the record, and answers in freeze.answer.json."""
        if not self.state:
            return None
        req = Path(self.state) / FREEZE_REQUEST
        if not req.exists():
            return None
        from . import govern

        try:
            patch = json.loads(req.read_text(encoding="utf-8"))
            with self.lock:
                entry = self.su.freeze(patch)
                save_world(Path(self.state), self.su, self.door)
            answer = {"ok": True, "entry": entry}
        except (govern.Refused, ValueError, json.JSONDecodeError) as e:
            answer = {"ok": False, "why": str(e)}
        req.unlink(missing_ok=True)
        (Path(self.state) / FREEZE_ANSWER).write_text(json.dumps(answer, default=str), encoding="utf-8")
        return answer.get("why") or ("frozen" if self.su.frozen else "thawed")

    def step(self) -> None:
        # Universes with beings inside move one tick at game speed, then each being is told
        # what happened. The rest of the SU moves in small pieces, letting go of the lock
        # between pieces so a player's key press is never kept waiting for long (v0.7).
        self.take_freeze_request()
        if getattr(self.su, "frozen", None):  # decision 18 (b): frozen, like sleep; nothing moves inside
            if self.state and time.time() - self._last_save > self.save_every:
                self.save()
            return
        with self.lock:
            present = self.door.present()
            for uid in present:
                u = self.su.universes[uid]
                self.su.advance(u, 1)
                self.door.tick(u)
        t0 = time.time()
        while time.time() - t0 < self.budget and not self.stop.is_set():
            with self.lock:
                present = set(self.door.present())
                others = [u for u in self.su.universes.values() if u.id not in present]
                if not others:
                    break
                u = others[self._rr % len(others)]
                self._rr += 1
                self.su.advance(u, max(1, int(round(3 * u.pace))))
        if self.state and time.time() - self._last_save > self.save_every:
            self.save()

    def save(self) -> None:
        with self.lock:
            if self.state:
                save_world(self.state, self.su, self.door)
            self._last_save = time.time()

    def run(self) -> None:
        period = 1.0 / self.tps
        while not self.stop.is_set():
            t0 = time.time()
            try:
                self.step()
            except Exception as e:  # the law broke, or a bug: stop the world and say why
                self.error = f"{type(e).__name__}: {e}"
                self.stop.set()
                raise
            self.stop.wait(max(0.0, period - (time.time() - t0)))

    def start(self) -> None:
        self.thread = threading.Thread(target=self.run, name="su-engine", daemon=True)
        self.thread.start()

    def inscription(self, ref_id: str) -> dict:
        """The founding verse's text, read live from API.Bible when a key is set; never stored."""
        if ref_id in self.verses:
            return self.verses[ref_id]
        out = {"id": ref_id, "text": None, "copyright": None}
        if self.word is not None:
            try:
                v = self.word.verse(ref_id)
                out.update(ref=v.ref, text=v.text, copyright=v.copyright)
            except Exception as e:  # offline, or the key cannot read it
                out["note"] = f"the text could not be read: {type(e).__name__}"
        self.verses[ref_id] = out
        return out


def save_world(path: Path, su: SU, door: Door) -> None:
    import pickle

    path.mkdir(parents=True, exist_ok=True)
    tmp = path / "world.tmp"
    with tmp.open("wb") as f:
        pickle.dump({"su": su, "door": door}, f, protocol=pickle.HIGHEST_PROTOCOL)
    tmp.replace(path / "world.pkl")


def load_world(path: Path):
    import pickle

    with (path / "world.pkl").open("rb") as f:  # only saves this program wrote
        d = pickle.load(f)
    upgrade(d["su"], d["door"])
    return d["su"], d["door"]


def upgrade(su: SU, door: Door) -> None:
    """Wake a world saved by an older version: add what newer versions keep, change nothing else."""
    import dataclasses
    from collections import Counter

    from .door import Being

    su.upgrade()
    for k, v in (("journal", []), ("outcomes", Counter()), ("fades", [])):
        if not hasattr(door, k):
            setattr(door, k, v)
    fresh = {f.name: f for f in dataclasses.fields(Being)}
    for b in door.beings.values():
        for name, f in fresh.items():
            if not hasattr(b, name):
                setattr(b, name, f.default_factory() if f.default_factory is not dataclasses.MISSING else f.default)
        if b.messages and isinstance(b.messages[0], str):  # v0.6 kept plain strings
            old = list(b.messages)
            b.messages.clear()
            for m in old:
                b.say(m)


def make_handler(engine: Engine):
    class Handler(BaseHTTPRequestHandler):
        server_version = "SU/0.8"

        def log_message(self, fmt, *args):  # quiet
            pass

        def _send(self, code: int, body: bytes, ctype: str) -> None:
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def _json(self, obj, code: int = 200) -> None:
            self._send(code, json.dumps(obj, default=str).encode(), "application/json")

        def _body(self) -> dict:
            n = int(self.headers.get("Content-Length") or 0)
            if n > 10_000:
                return {}
            try:
                return json.loads(self.rfile.read(n) or b"{}")
            except json.JSONDecodeError:
                return {}

        def do_GET(self):
            u = urllib.parse.urlsplit(self.path)
            q = dict(urllib.parse.parse_qsl(u.query))
            if u.path in ("/", "/index.html"):
                return self._send(200, CLIENT.read_bytes(), "text/html; charset=utf-8")
            if u.path in ("/key", "/api/key"):
                if not self._local():
                    return self._json({"ok": False, "why": "the key can only be set from this computer"}, 403)
                if u.path == "/key":
                    return self._send(200, KEY_PAGE.read_bytes(), "text/html; charset=utf-8")
                return self._json(key_status())
            if engine.error:
                return self._json({"ok": False, "why": "the world has stopped: " + engine.error}, 503)
            if u.path == "/api/inscription" and getattr(engine.su, "frozen", None):
                # (review of pull request 10) reading a stone moves a being's story on: not while frozen
                return self._json({"ok": False, "frozen": True,
                                   "why": "the SU is frozen by its owner (like sleep); nothing moves inside until "
                                          "it is thawed"}, 423)
            with engine.lock:
                if u.path == "/api/atlas":
                    return self._json(engine.su.atlas())
                if u.path == "/api/door":
                    return self._json(engine.door.status())
                if u.path == "/api/view":
                    return self._json(engine.door.view(q.get("token", "")))
                if u.path == "/api/inscription":
                    b = engine.door.beings.get(q.get("token", ""))
                    if not b or not b.inside:
                        return self._json({"ok": False, "why": "no stone where you are"})
                    w = engine.su.universes[b.universe].word
            if u.path == "/api/inscription":
                with engine.lock:
                    engine.door.read_stone(q.get("token", ""))
                return self._json(dict(engine.inscription(w["id"]), ref=w["ref"], ok=True))
            return self._json({"ok": False, "why": "not found"}, 404)

        def _local(self) -> bool:
            return self.client_address[0] in ("127.0.0.1", "::1", "localhost")

        def do_POST(self):
            path = urllib.parse.urlsplit(self.path).path
            d = self._body()
            if path == "/api/key":  # v0.8: the key page; only from this computer, and never echoed back
                if not self._local():
                    return self._json({"ok": False, "why": "the key can only be set from this computer"}, 403)
                return self._json(set_key(engine, str(d.get("key", "")), getattr(engine, "key_test", None)))
            if engine.error:
                return self._json({"ok": False, "why": "the world has stopped: " + engine.error}, 503)
            if getattr(engine.su, "frozen", None) and path not in WHILE_FROZEN:
                return self._json({"ok": False, "frozen": True,
                                   "why": "the SU is frozen by its owner (like sleep); nothing moves inside until "
                                          "it is thawed. You can still see or forget your data, or leave."}, 423)
            with engine.lock:
                if path == "/api/enter":
                    return self._json(engine.door.enter(str(d.get("name", "")), str(d.get("kind", "human")),
                                                        str(d.get("stage", "headset")), d.get("token") or None,
                                                        consent=d.get("consent") is True))
                t = str(d.get("token", ""))
                if path == "/api/say":
                    return self._json(engine.door.say_words(t, str(d.get("text", ""))))
                if path == "/api/measure":
                    return self._json(engine.door.measure(t))
                if path == "/api/review":
                    return self._json(engine.door.review(t))
                if path == "/api/carry":
                    return self._json(engine.door.carry(t, [str(x) for x in d.get("chosen", [])][:20]))
                if path == "/api/held":
                    return self._json(engine.door.held_in_life(t, str(d.get("gain", "")), d.get("held") is True))
                if path == "/api/mydata":
                    return self._json(engine.door.my_data(t))
                if path == "/api/forget":
                    return self._json(engine.door.forget(t))
                if path == "/api/act":
                    return self._json(engine.door.act(str(d.get("token", "")), str(d.get("action", ""))))
                if path == "/api/leave":
                    return self._json(engine.door.leave(str(d.get("token", ""))))
            return self._json({"ok": False, "why": "not found"}, 404)

    return Handler


def serve(engine: Engine, host: str = "127.0.0.1", port: int = 8740) -> ThreadingHTTPServer:
    httpd = ThreadingHTTPServer((host, port), make_handler(engine))
    httpd.daemon_threads = True
    return httpd
