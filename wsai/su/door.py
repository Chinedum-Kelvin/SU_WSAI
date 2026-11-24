"""The Dream Door: how a being from outside enters the SU, and what it lives through there.

The owner's story (24 November 2026): "At the beginning, maybe using a headset ... later
connected through their consciousness in their dream ... later on they can enter in."
The door has those three stages. Only the first is something software can do today:

    headset   a twin is born into an earth-type universe and the person guides it from a
              screen or headset. Supported.
    dream     the person's own dreaming connected to the twin. Not possible with today's
              technology; the door refuses it and says so (spec: Frontier).
    crossing  the whole person entering and returning. Held (spec D8 and the Held boundary).

R3 decides when the door opens (owner, 24 November 2026: "humans only enters when it is
suitable for them to enter"): a human twin is born only into a universe whose humans gate has
opened; an outside AI only where the machine-born gate has. Natives and foreigners are told
apart in every record (D1). What a being becomes stays with it when it wakes (Framework 8.3).

v0.7 adds: what happened after each action (so the controls answer back), the story (story.py),
and play records the game learns from (`hint_due`, `play_report`, and `su improve`).
"""

from __future__ import annotations

import hashlib
import secrets
import statistics
import time
from collections import Counter, deque
from dataclasses import dataclass, field
from typing import Deque, Dict, List, Optional, Set

import numpy as np

from ..life.life import AI_VISITOR, EAT_A, EAT_B, EMIT, HUMAN_TWIN, NATIVE, ORIGINS, STAY
from . import story
from .cosmos import RUNGS, SU, Universe, genome_hash

STAGES = {
    "headset": (True, "Supported: your twin is born and you guide it from your screen."),
    "dream": (False, "Not yet: connecting a person's own dreaming to the SU needs technology that does not exist today."),
    "crossing": (False, "Held: entering bodily and returning is beyond what this software can do or claim."),
}
ACTIONS = {"stay": STAY, "north": 1, "east": 2, "south": 3, "west": 4, "eat_a": EAT_A, "eat_b": EAT_B, "sing": EMIT}
GATE_FOR = {"human": "humans", "ai": "machine-born"}
DEFAULT_HINT_AFTER = 150  # ticks in a chapter before its hint shows, until others' play says otherwise
# Fill (v0.7): a person brings their own strength through the door: half a newcomer's capacity.
# It is counted as inflow from outside the SU, so the energy law holds. A native starts with less;
# a newcomer cannot yet find food as fast as one born here.
TWIN_STRENGTH = 0.5


@dataclass
class Being:
    name: str
    kind: str  # human | ai
    token: str
    genome: dict
    true_name: str
    mu: float = 0.0
    condensations: int = 0
    lives: List[dict] = field(default_factory=list)
    universe: Optional[str] = None
    slot: Optional[int] = None
    uid: Optional[int] = None
    entered_tick: int = 0
    seen_cond: int = 0
    seen_aside: int = 0
    messages: Deque[dict] = field(default_factory=lambda: deque(maxlen=14))
    seq: int = 0
    last_seen: float = 0.0
    # the story (persists across lives)
    chapter: int = 0
    chapter_ticks: int = 0
    flags: Set[str] = field(default_factory=set)
    seasons: int = 0
    last_season: Optional[bool] = None
    kept: int = 0
    lived: int = 0
    taught: int = 0
    last_outcome: str = ""
    rung_n: int = 0  # the highest rung it has stood on (a universe caps it; crossing lifts the cap)

    @property
    def inside(self) -> bool:
        return self.universe is not None

    def say(self, text: str, kind: str = "info") -> None:
        if self.messages and self.messages[-1]["text"] == text:
            return
        self.seq += 1
        self.messages.append({"seq": self.seq, "text": text, "kind": kind})


def _outcome_text(o: str) -> tuple:
    kind, _, amt = o.partition(":")
    return {
        "blocked": ("Someone is standing there.", "warn"),
        "ate_gold": (f"Gold. Warm, and it stays with you (+{amt}).", "good"),
        "ate_glimmer": (f"The glimmer is sweet (+{amt}).", "good"),
        "burned": (f"The glimmer burns (−{amt}). It was not like this before…", "bad"),
        "nothing_gold": ("There is no gold here.", "warn"),
        "nothing_glimmer": ("There is no glimmer here.", "warn"),
        "full": ("You cannot hold any more.", "warn"),
        "sang": ("Your song carries.", "info"),
    }.get(kind, (None, None))


class Door:
    def __init__(self, su: SU):
        self.su = su
        self.beings: Dict[str, Being] = {}  # token -> being
        self.by_name: Dict[str, str] = {}
        # play records the game learns from (no personal data: chapter, ticks, outcome kinds)
        self.journal: List[dict] = []  # one row per chapter completed: {"chapter", "ticks"}
        self.outcomes: Counter = Counter()
        self.fades: List[dict] = []  # twins whose strength ran out: {"chapter", "lived", "last"}

    # ---------- where the door can open ----------
    def earth_type(self) -> List[Universe]:
        return self.su._plane_universes("configurative")

    def ready(self, kind: str = "human") -> List[Universe]:
        gate = GATE_FOR[kind]
        return [u for u in self.earth_type() if gate in u.sim.gate_opened]

    def status(self) -> dict:
        """For the waiting screen: how far each earth-type universe is from opening its door."""
        rows = []
        for u in self.earth_type():
            s = u.sim
            g = next(g for g in s.cfg.gates if g.name == "humans")
            alive = s.alive
            rows.append({
                "universe": u.title, "id": u.id, "tick": s.tick, "natives_born": s.natives_born_tick is not None,
                "gates_open": list(s.gate_opened), "humans_gate_open": "humans" in s.gate_opened,
                "progress": {"population": [int(alive.sum()), g.population],
                             "lines": [len(set(s.lineage[alive].tolist())), g.lineages],
                             "energy": [round(float(s.energy[alive].sum()), 1), g.energy],
                             "dimension": [s.world_condensations, g.dimension]}})
        return {"open": bool(self.ready("human")), "universes": rows, "stages": {k: v[1] for k, v in STAGES.items()}}

    # ---------- entering and leaving ----------
    def _new_being(self, name: str, kind: str) -> Being:
        from ..life.life import N_ACT, N_IN

        rng = np.random.default_rng(int.from_bytes(hashlib.sha256(name.encode()).digest()[:8], "big"))
        H = next(iter(self.su.universes.values())).sim.cfg.hidden
        genome = {"W1": rng.normal(0, 0.5, (H, N_IN)), "W2": rng.normal(0, 0.5, (N_ACT, H)),
                  "traits": {"lr": 0.0, "repro": 1e9, "sigma": 0.0}}  # a twin is guided, not taught; it does not breed
        tn = hashlib.sha256(f"{kind}:{name}".encode() + genome_hash(genome).encode()).hexdigest()
        b = Being(name, kind, secrets.token_urlsafe(18), genome, tn)
        self.beings[b.token] = b
        self.by_name[f"{kind}:{name}"] = b.token
        return b

    def enter(self, name: str, kind: str = "human", stage: str = "headset", token: Optional[str] = None) -> dict:
        name = name.strip()[:32]
        if not name:
            return {"ok": False, "why": "a being needs a name"}
        allowed, why = STAGES.get(stage, (False, "unknown stage"))
        if not allowed:
            return {"ok": False, "why": why}
        if kind not in GATE_FOR:
            return {"ok": False, "why": "unknown kind of being"}
        b = self.beings.get(token) if token else None
        if token and b is None:
            return {"ok": False, "why": "unknown token"}
        if b is None and f"{kind}:{name}" in self.by_name:
            return {"ok": False, "why": "that name is already someone's; enter with your token to return"}
        if b is not None and b.inside:
            return {"ok": True, "token": b.token, "already_inside": True}
        ready = self.ready(kind)
        if not ready:
            return {"ok": False, "why": "the door has not opened yet: no earth-type universe is ready for "
                                        f"{'humans' if kind == 'human' else 'outside minds'}", "status": self.status()}
        first = b is None
        if first:
            b = self._new_being(name, kind)
        # a newcomer begins in the School of Servants, so prefer a world where its natives still live
        u = max(ready, key=lambda v: (bool((v.sim.alive & (v.sim.origin == NATIVE)).any()), v.level(), -v.index))
        rec = {"energy": max(u.sim.cfg.start_energy, TWIN_STRENGTH * u.sim.cfg.max_energy),
               "capacity": u.sim.cfg.max_energy, "mu": b.mu,
               "condensations": b.condensations, "genome": b.genome, "generation": 0}
        slot = u.sim.import_entity(rec, origin=HUMAN_TWIN if kind == "human" else AI_VISITOR)
        if slot is None:
            return {"ok": False, "why": "that universe is full; try again soon"}
        # The twin's energy comes with the person from outside the SU (inflow, not a crossing).
        u.sim.world.ledger.imported -= rec["energy"]
        u.sim.controlled[slot] = STAY
        b.universe, b.slot, b.uid, b.entered_tick = u.id, slot, int(u.sim.uid[slot]), u.sim.tick
        b.seen_cond, b.seen_aside, b.last_season = 0, 0, u.sim.world.b_good
        self.su.names[(u.id, b.uid)] = {"true_name": b.true_name, "genome_hash": genome_hash(b.genome),
                                        "path": [], "controller": b.token}
        u.chain.append(event="entered by the door", origin=ORIGINS[HUMAN_TWIN if kind == "human" else AI_VISITOR],
                       being=b.name, true_name=b.true_name[:16], stage=stage)
        b.say(story.PROLOGUE if first else f"You wake again, in {u.title}. You are still who you became.", "story")
        b.last_seen = time.time()
        return {"ok": True, "token": b.token, "universe": u.title}

    def _here(self, b: Being):
        """The being's universe and slot; None if its twin is gone (then it wakes)."""
        if not b.inside:
            return None
        u = self.su.universes[b.universe]
        if b.slot is not None and u.sim.alive[b.slot] and int(u.sim.uid[b.slot]) == b.uid:
            b.mu = float(u.sim.mu[b.slot])  # what it has become so far is the being's own
            b.condensations = u.sim.total_condensations(b.slot)
            b.rung_n = max(b.rung_n, u.rung_of(b.slot))
            return u, b.slot
        self._woke(b, u)
        return None

    def _woke(self, b: Being, u: Universe) -> None:
        life = next((l for l in reversed(u.sim.lives) if l.get("uid") == b.uid), None)
        if life:
            b.mu = max(b.mu, life["mu"])  # identity never falls: the twin's last state is kept
        self.fades.append({"chapter": story.summary(b.chapter)["key"], "lived": b.lived,
                           "last": b.last_outcome.partition(":")[0], "cause": life["cause"] if life else "?"})
        b.lives.append({"universe": u.id, "ended": u.sim.tick, "how": "faded"})
        self.su.names.pop((u.id, b.uid), None)
        b.universe = b.slot = b.uid = None
        if life and life.get("cause") == "age":
            b.say("Your twin's time in this world is over: it grew old. You wake on earth. "
                  "Come back: what you became is still yours.", "story")
        else:
            b.say("Your twin's strength ran out. You wake on earth. Come back: what you became is still yours.", "bad")

    def leave(self, token: str) -> dict:
        """Wake up. The twin leaves its universe whole; what it gained stays with the being."""
        b = self.beings.get(token)
        if b is None:
            return {"ok": False, "why": "unknown token"}
        here = self._here(b)
        if here is None:
            return {"ok": True, "awake": True}
        u, slot = here
        total = u.sim.total_condensations(slot)
        rec = u.sim.export_entity(slot)
        self.su.outflow += rec["energy"]  # it goes back to earth with the person
        b.mu, b.condensations = rec["mu"], total
        self.su.names.pop((u.id, b.uid), None)
        u.chain.append(event="left by the door", being=b.name, true_name=b.true_name[:16], mu=b.mu)
        b.lives.append({"universe": u.id, "ended": u.sim.tick, "how": "woke"})
        b.universe = b.slot = b.uid = None
        b.say("You wake. What you became in the SU stays with you.", "story")
        return {"ok": True, "awake": True, "mu": b.mu, "rung": RUNGS[b.rung_n]}

    # ---------- acting ----------
    def act(self, token: str, action: str) -> dict:
        b = self.beings.get(token)
        if b is None:
            return {"ok": False, "why": "unknown token"}
        b.last_seen = time.time()
        if action == "cross":
            return self._cross(b)
        here = self._here(b)
        if here is None:
            return {"ok": False, "why": "you are awake"}
        if action not in ACTIONS:
            return {"ok": False, "why": "unknown action"}
        u, slot = here
        u.sim.controlled[slot] = ACTIONS[action]
        return {"ok": True}

    def read_stone(self, token: str) -> None:
        b = self.beings.get(token)
        if b is not None and b.inside:
            b.flags.add("read_stone")
            self._advance_story(b, self._here(b))

    def _cross(self, b: Being) -> dict:
        here = self._here(b)
        if here is None:
            return {"ok": False, "why": "you are awake"}
        u, slot = here
        ok, why = self.su.eligible(u, slot)
        if not ok:
            return {"ok": False, "why": why}
        e = self.su.cross(u, slot)
        if not e or e.get("event") != "crossed":
            return {"ok": False, "why": "there is no higher land open to you yet" if not e else e["event"]}
        v = self.su.universes[e["to"]]
        b.universe, b.slot, b.uid = v.id, e["slot"], e["uid"]
        v.sim.controlled[b.slot] = STAY
        b.flags.add("crossed")
        b.say(f"You pass through. You are in {v.title}, in {self.su.planes[v.plane].title}.", "story")
        self._advance_story(b, (v, b.slot))
        return {"ok": True, "universe": v.title}

    # ---------- every tick where beings are inside ----------
    def tick(self, u: Universe) -> None:
        """After each tick of a universe with beings inside: tell each being what happened,
        and move its story on. Called by the engine; does not change the world."""
        s = u.sim
        for b in [b for b in self.beings.values() if b.universe == u.id]:
            here = self._here(b)
            o = s.outcome.pop(b.slot, None) if here else None
            if here is None:
                continue
            slot = here[1]
            b.lived += 1
            b.chapter_ticks += 1
            if o:
                b.last_outcome = o
                kind = o.partition(":")[0]
                self.outcomes[kind] += 1
                text, tone = _outcome_text(o)
                if text:
                    b.say(text, tone)
                if kind == "ate_gold":
                    b.flags.add("ate_gold")
                elif kind == "ate_glimmer":
                    b.flags.add("ate_glimmer")
                elif kind == "burned":
                    b.flags.add("burned")
                elif kind == "sang" and self._native_within(s, slot, 2):
                    b.flags.add("sang_near_native")
            if self._native_within(s, slot, 1):
                b.flags.add("met_native")
            if b.last_season is not None and s.world.b_good != b.last_season:
                b.seasons += 1
                b.say("The season turns. The light over the land changes.", "story")
            b.last_season = s.world.b_good
            cond = int(s.condensations[slot])
            aside = int(s.age[slot]) // s.cfg.stage_len - cond
            if cond > b.seen_cond:
                b.kept += cond - b.seen_cond
                b.say("The day closes well. You feel lighter, and it stays with you.", "good")
            elif aside > b.seen_aside:
                b.say("The day closes, but it did not settle. Too much shadow, or too little strength.", "warn")
            b.seen_cond, b.seen_aside = cond, aside
            b.taught = int(s.taught[slot])
            self._advance_story(b, here)

    @staticmethod
    def _kin(s, slot: int):
        """Who counts as 'born here' for the story: the natives; in a world whose natives have
        all died out, whoever lives there now (the story must not dead-end)."""
        natives = s.alive & (s.origin == NATIVE)
        if natives.any():
            return natives
        others = s.alive.copy()
        others[slot] = False
        return others

    @staticmethod
    def _native_within(s, slot: int, r: int) -> bool:
        c = s.cfg
        dx = np.abs(s.px - s.px[slot]); dx = np.minimum(dx, c.width - dx)
        dy = np.abs(s.py - s.py[slot]); dy = np.minimum(dy, c.height - dy)
        near = Door._kin(s, slot) & (np.maximum(dx, dy) <= r)
        near[slot] = False
        return bool(near.any())

    def _progress(self, b: Being, here) -> dict:
        streak, rung = 0, b.rung_n
        if here:
            u, slot = here
            streak, rung = int(u.sim.streak[slot]), u.rung_of(slot)
        return {"flags": b.flags, "seasons": b.seasons, "kept": b.kept, "streak": streak, "rung": rung}

    def _advance_story(self, b: Being, here) -> None:
        while True:
            c = story.chapter(b.chapter)
            if c is None or not c.done(self._progress(b, here)):
                return
            self.journal.append({"chapter": c.key, "ticks": b.chapter_ticks})
            b.chapter += 1
            b.chapter_ticks = 0
            nxt = story.summary(b.chapter)
            b.say(f"{c.title}: done." + (f" Next: {nxt['title']}." if nxt["key"] != "end" else ""), "chapter")
            if nxt["key"] == "end":
                b.say(story.EPILOGUE, "story")

    # ---------- the game learning from its own play ----------
    def hint_due(self, b: Being) -> Optional[str]:
        """A chapter's hint shows once a being has spent longer on it than others usually needed.
        The more people play, the better the game knows when someone is stuck."""
        c = story.chapter(b.chapter)
        if c is None:
            return None
        done = [j["ticks"] for j in self.journal if j["chapter"] == c.key]
        after = statistics.median(done) * 1.5 if len(done) >= 3 else DEFAULT_HINT_AFTER
        if b.chapter_ticks < after:
            return None
        if len(done) >= 3:
            return f"{c.hint} (Others usually manage this within about {max(1, int(statistics.median(done) / 40))} days.)"
        return c.hint

    def play_report(self) -> dict:
        reached = Counter(story.summary(b.chapter)["key"] for b in self.beings.values())
        by_ch: Dict[str, list] = {}
        for j in self.journal:
            by_ch.setdefault(j["chapter"], []).append(j["ticks"])
        return {"beings": len(self.beings), "reached": dict(reached),
                "completed": {k: {"n": len(v), "median_ticks": statistics.median(v)} for k, v in by_ch.items()},
                "outcomes": dict(self.outcomes), "fades": list(self.fades)}

    # ---------- what a being sees ----------
    def view(self, token: str, radius_x: int = 10, radius_y: int = 7) -> dict:
        b = self.beings.get(token)
        if b is None:
            return {"ok": False, "why": "unknown token"}
        b.last_seen = time.time()
        here = self._here(b)
        base = {"ok": True, "name": b.name, "true_name": b.true_name[:12], "messages": list(b.messages),
                "light": round(b.mu, 3), "rung": RUNGS[b.rung_n], "inside": here is not None,
                "story": story.summary(b.chapter), "hint": None, "taught": b.taught}
        if here is None:
            return dict(base, door=self.status())
        u, slot = here
        s = u.sim
        c = s.cfg
        x0, y0 = int(s.px[slot]), int(s.py[slot])
        W, H = c.width, c.height
        tiles, beings, natives_in_view = [], [], []
        kin = self._kin(s, slot)
        for dy in range(-radius_y, radius_y + 1):
            row = []
            for dx in range(-radius_x, radius_x + 1):
                x, y = (x0 + dx) % W, (y0 + dy) % H
                row.append([round(float(s.world.res[0, y, x]), 2), round(float(s.world.res[1, y, x]), 2),
                            round(min(float(s.world.signal[y, x]), 1.0), 2)])
                o = int(s.occ[y, x])
                if o >= 0 and o != slot:
                    origin = ORIGINS[int(s.origin[o])]
                    who = "native" if origin == "native" else ("traveller" if origin in ("human twin", "ai visitor") else "stranger")
                    beings.append({"dx": dx, "dy": dy, "kind": who, "light": round(float(s.mu[o]), 2)})
                    if kin[o]:
                        natives_in_view.append((int(s.age[o]), dx, dy))
            tiles.append(row)
        speaker = None
        cur = story.chapter(b.chapter)
        if cur is not None and natives_in_view:
            natives_in_view.sort()
            pick = {"recorder": natives_in_view[-1], "refiner": natives_in_view[len(natives_in_view) // 2],
                    "visualizer": natives_in_view[0]}[cur.speaker]
            speaker = {"dx": pick[1], "dy": pick[2], "name": story.SPEAKERS[cur.speaker]}
        n = max(int(s.stage_ticks[slot]), 1)
        shadow = float(s.buried[slot] + s.stage_limits[slot] / n)
        ok, why = self.su.eligible(u, slot)
        word = u.word
        return dict(base, light=round(float(s.mu[slot]), 3), rung=RUNGS[u.rung_of(slot)], rung_n=u.rung_of(slot),
                    x=x0, y=y0, w=W, h=H, tiles=tiles, beings=beings, speaker=speaker,
                    energy=round(float(s.energy[slot]), 2), capacity=round(float(s.capacity_e[slot]), 1),
                    shadow=round(shadow, 3), day=round((int(s.age[slot]) % c.stage_len) / c.stage_len, 3),
                    days_kept=s.total_condensations(slot), streak=int(s.streak[slot]),
                    season="bright" if s.world.b_good else "dark",
                    underfoot={"gold": round(float(s.world.res[0, y0, x0]), 2),
                               "glimmer": round(float(s.world.res[1, y0, x0]), 2)},
                    universe=u.title, plane=self.su.planes[u.plane].title, ceiling=RUNGS[u.ceiling()],
                    can_cross=ok, cross_hint=why, tick=s.tick, hint=self.hint_due(b),
                    inscription={"ref": word["ref"], "read": word["read"]})

    def present(self) -> List[str]:
        return sorted({b.universe for b in self.beings.values() if b.inside})
