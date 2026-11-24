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

CLIENT = Path(__file__).parent / "client" / "index.html"


class Engine:
    def __init__(self, su: SU, door: Door, state: Optional[Path] = None, tps: float = 5.0,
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

    def step(self) -> None:
        # Universes with beings inside move one tick at game speed, then each being is told
        # what happened. The rest of the SU moves in small pieces, letting go of the lock
        # between pieces so a player's key press is never kept waiting for long (v0.7).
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

    import numpy as np

    from ..life.life import LifeConfig
    from .door import Being

    cfg_defaults = {f.name: f.default for f in dataclasses.fields(LifeConfig) if f.default is not dataclasses.MISSING}
    for u in su.universes.values():
        sim = u.sim
        M = len(sim.alive)
        for name in ("watched", "taught"):
            if not hasattr(sim, name):
                setattr(sim, name, np.zeros(M, dtype=np.int64))
        if not hasattr(sim, "outcome"):
            sim.outcome = {}
        for k, v in cfg_defaults.items():
            if not hasattr(sim.cfg, k):
                setattr(sim.cfg, k, v)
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
        server_version = "SU/0.6"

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
            if engine.error:
                return self._json({"ok": False, "why": "the world has stopped: " + engine.error}, 503)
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

        def do_POST(self):
            path = urllib.parse.urlsplit(self.path).path
            d = self._body()
            if engine.error:
                return self._json({"ok": False, "why": "the world has stopped: " + engine.error}, 503)
            with engine.lock:
                if path == "/api/enter":
                    return self._json(engine.door.enter(str(d.get("name", "")), str(d.get("kind", "human")),
                                                        str(d.get("stage", "headset")), d.get("token") or None))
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
