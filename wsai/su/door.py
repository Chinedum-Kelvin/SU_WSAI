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

# v0.8 (spec Core 8, "Care for people who enter"): entry only with informed consent; exit at any time;
# no claim of spiritual effect; personal data under the Nigeria Data Protection Act 2023.
CONSENT_VERSION = "2026-11-24"
CONSENT = (
    "Before you enter: your twin is a simulation that you guide from this screen. Nothing here acts on your "
    "body, mind or spirit, and the SU makes no spiritual claim about what happens to you. You can wake and "
    "leave at any time. What is kept: the name you choose and your twin's play (what it ate, learned, "
    "kept and taught), on this computer only. The world's records keep only a mark that stands for you, never "
    "your name. You can ask at any time to see what is kept, or to be forgotten (your name, your twin and "
    "your review are then deleted, and the mark in the records can no longer be tied to you). This follows "
    "the Nigeria Data Protection Act 2023. If you agree, tick the box and enter."
)
WEEK = 7 * 24 * 3600  # the weekly WEM review (Draft 2, practice)


@dataclass
class Being:
    name: str
    kind: str  # human | ai
    token: str
    genome: dict
    true_name: str
    mu: float = 0.0
    condensations: int = 0
    upkeep: float = 1.0  # v0.9.1: what its refinement won in feeding stays the person's own (E1b)
    bite: float = 1.0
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
    # v0.8: consent, the weekly WEM review and the real-life rule (spec Core 8, the round trip)
    consent: Optional[dict] = None
    week_start: float = 0.0
    week: Dict[str, int] = field(default_factory=dict)  # this week's play, counted for the review
    reviews: List[dict] = field(default_factory=list)  # each review: the gains offered and those carried
    held: List[dict] = field(default_factory=list)  # gains the person says held in real life
    real_rung: int = 0  # promotion counts only gains that held in real life (spec, round trip step 6)
    words: List[dict] = field(default_factory=list)  # v0.8: the being's words that returned (Core 4)
    camp_since: Optional[int] = None  # v0.11 (Act II): the Camp's tick when this being entered it
    camp_from: Optional[str] = None  # v0.11: the land it entered the Camp from; it goes home there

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
        self.live_words: List[dict] = []  # v0.8: words in flight (Core 4)
        self.forgotten: int = 0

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
        # v0.8: a secret salt, kept only with the being, so the mark in the records cannot be tied back to
        # the name once the person asks to be forgotten (NDPA 2023)
        salt = secrets.token_hex(16)
        tn = hashlib.sha256(f"{kind}:{name}:{salt}".encode() + genome_hash(genome).encode()).hexdigest()
        b = Being(name, kind, secrets.token_urlsafe(18), genome, tn)
        self.beings[b.token] = b
        self.by_name[f"{kind}:{name}"] = b.token
        return b

    def enter(self, name: str, kind: str = "human", stage: str = "headset", token: Optional[str] = None,
              consent: bool = False) -> dict:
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
        if first and not consent:
            return {"ok": False, "why": "consent needed", "consent": CONSENT, "consent_version": CONSENT_VERSION}
        if first:
            b = self._new_being(name, kind)
            b.consent = {"version": CONSENT_VERSION, "at": int(time.time())}
            b.week_start = time.time()
        # a newcomer begins in the School of Servants, so prefer a world where its natives still live
        # v0.8: if the best world is full, try the next one before turning anyone away
        slot = None
        for u in sorted(ready, key=lambda v: (bool((v.sim.alive & (v.sim.origin == NATIVE)).any()), v.level(), -v.index),
                        reverse=True):
            rec = {"energy": max(u.sim.cfg.start_energy, TWIN_STRENGTH * u.sim.cfg.max_energy),
                   "capacity": u.sim.cfg.max_energy, "mu": b.mu,
                   "condensations": b.condensations, "genome": b.genome, "generation": 0,
                   "upkeep": b.upkeep, "bite": b.bite,  # v0.9.1: it keeps what its refinement won
                   "kernel_true_name": b.true_name}  # v0.8: the same True Name in the kernel
            slot = u.sim.import_entity(rec, origin=HUMAN_TWIN if kind == "human" else AI_VISITOR)
            if slot is not None:
                break
        if slot is None:
            return {"ok": False, "why": "every world that can hold you is full just now; try again soon"}
        # The twin's energy comes with the person from outside the SU (inflow, not a crossing).
        u.sim.world.ledger.imported -= rec["energy"]
        u.sim.controlled[slot] = STAY
        b.universe, b.slot, b.uid, b.entered_tick = u.id, slot, int(u.sim.uid[slot]), u.sim.tick
        b.seen_cond, b.seen_aside, b.last_season = 0, 0, u.sim.world.b_good
        self.su.names[(u.id, b.uid)] = {"true_name": b.true_name, "genome_hash": genome_hash(b.genome),
                                        "path": [], "controller": b.token}
        u.chain.append(event="entered by the door", origin=ORIGINS[HUMAN_TWIN if kind == "human" else AI_VISITOR],
                       true_name=b.true_name[:16], stage=stage)  # v0.8: never the person's name
        u.chain.append("registry", entered=b.uid, door="twin", true_name=b.true_name[:16],
                       start={"mu": b.mu, "energy": rec["energy"]}, consent=CONSENT_VERSION)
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
            b.upkeep, b.bite = float(u.sim.upkeep[b.slot]), float(u.sim.bite_f[b.slot])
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
        b.upkeep, b.bite = rec.get("upkeep", 1.0), rec.get("bite", 1.0)
        self.su.names.pop((u.id, b.uid), None)
        u.chain.append(event="left by the door", true_name=b.true_name[:16], mu=b.mu)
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
        if action == "camp":  # v0.11 (Act II)
            return self._enter_camp(b)
        if action == "give":  # v0.11 (B12)
            return self._give(b)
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

    # ---------- v0.11: Act II, the Reboot Camp (nested.py) ----------
    def _move_to(self, b: Being, e: dict) -> Universe:
        v = self.su.universes[e["to"]]
        b.universe, b.slot, b.uid = v.id, e["slot"], e["uid"]
        v.sim.controlled[b.slot] = STAY
        b.taught = int(v.sim.taught[b.slot])
        b.seen_cond, b.seen_aside = int(v.sim.condensations[b.slot]), 0
        b.last_season = None  # a new land's season is its own
        return v

    def _refind(self, b: Being) -> None:
        """After a crossing that could not complete, the twin was put back, maybe in a new slot: find it."""
        for (vid, uid), rec in self.su.names.items():
            if rec.get("controller") == b.token and vid in self.su.universes:
                v = self.su.universes[vid]
                idx = np.flatnonzero(v.sim.alive & (v.sim.uid == uid))
                if len(idx):
                    b.universe, b.slot, b.uid = vid, int(idx[0]), int(uid)
                    v.sim.controlled[b.slot] = STAY
                    return

    def _enter_camp(self, b: Being) -> dict:
        from . import nested

        here = self._here(b)
        if here is None:
            return {"ok": False, "why": "you are awake"}
        u, slot = here
        if nested.is_inner(u):
            return {"ok": False, "why": "you are in the Camp already"}
        if u.plane != "configurative":
            return {"ok": False, "why": "the Camp's door is in the lands of The Middle Realm"}
        row = self.su._plane_universes("configurative")
        camp = nested.camp_of(self.su, row[0]) if row else None
        if camp is None:
            return {"ok": False, "why": "the Camp has not opened yet"}
        e = self.su.cross(u, slot, dest=camp, force=True)
        if not e or e.get("to") != camp.id:
            self._refind(b)
            return {"ok": False, "why": "the Camp is full; try again later"}
        b.camp_from = u.id
        v = self._move_to(b, e)
        b.camp_since = int(v.sim.tick)
        b.flags.add("in_camp")
        b.say("You step through the school's far door into the Reboot Camp.", "story")
        self._advance_story(b, (v, b.slot))
        return {"ok": True, "universe": v.title}

    def _give(self, b: Being) -> dict:
        from . import nested

        here = self._here(b)
        if here is None:
            return {"ok": False, "why": "you are awake"}
        u, slot = here
        old = nested.old_system(self.su, u, slot)
        if old is None:
            return {"ok": False, "why": "you have not broken past a land to give back to"}
        s = u.sim
        give = float(s.energy[slot]) * nested.SUPPORT_SHARE
        if give <= 0 or float(s.energy[slot]) < nested.SUPPORT_FLOOR * float(s.capacity_e[slot]):
            return {"ok": False, "why": "you are too weak to give now"}
        nested._carry(u, old, slot, give)
        u.chain.append(event="pulled its old system up", to=old.id, energy=round(give, 4))
        old.chain.append(event="help from one who broke through", source=u.id, energy=round(give, 4))
        b.flags.add("gave_back")
        b.say(f"You give part of your strength to {old.title}. It lands on their gold.", "good")
        self._advance_story(b, here)
        return {"ok": True, "to": old.title}

    def _camp_tick(self, b: Being, u: Universe, slot: int) -> None:
        from . import nested

        s = u.sim
        if int(s.taught[slot]) > b.taught:
            b.flags.add("taught_in_camp")
        if int(s.streak[slot]) >= 3:
            b.flags.add("camp_streak")
        if b.camp_since is not None and s.tick - b.camp_since >= nested.CAMP_STAGES * int(s.cfg.stage_len):
            home = self.su.universes.get(b.camp_from or "")
            if home is None or getattr(home, "ended", False):  # its land ended meanwhile: the Camp's host
                home = self.su.universes[u.host]
            host = home
            e = self.su.cross(u, slot, dest=host, force=True)
            if e and e.get("to") == host.id:
                self._move_to(b, e)
                b.camp_since, b.camp_from = None, None
                b.flags.add("camp_home")
                b.say(f"Your stay ends. You are home in {host.title}.", "story")
            else:
                self._refind(b)  # home is full just now: it stays, and tries again next tick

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
                self._count(b, kind)
                if kind == "sang":
                    self._send_word(b, u, slot)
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
                self._count(b, "kept", cond - b.seen_cond)
                b.say("The day closes well. You feel lighter, and it stays with you.", "good")
            elif aside > b.seen_aside:
                b.say("The day closes, but it did not settle. Too much shadow, or too little strength.", "warn")
            b.seen_cond, b.seen_aside = cond, aside
            if getattr(u, "host", None) is not None:  # v0.11: in the Camp
                self._camp_tick(b, u, slot)
                if b.universe != u.id:  # it went home this tick
                    self._advance_story(b, self._here(b))
                    continue
            if int(s.taught[slot]) > b.taught:
                self._count(b, "taught", int(s.taught[slot]) - b.taught)
            b.taught = int(s.taught[slot])
            self._advance_story(b, here)
        self._tick_words(u)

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
            if b.chapter == story.ACT_ONE:
                b.say(story.ACT_ONE_END, "story")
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

    # ---------- v0.8: words are agents (Core 4, N67) ----------
    def _send_word(self, b: Being, u: Universe, slot: int, intent: str = "to be heard", text: str = "") -> dict:
        """ "Words alive sent forth to fulfil (manifest) an intent and a command. Words storing, carrying and
        transmitting the owner's energy by abiding to the principles, powers and patterns of the medium they
        are sent into. Words continue to exist for as long as their duty is yet fulfilled ... once their
        duties are complete they return to the source" (N67).

        A word never reaches anyone directly (Framework 3.4): it goes into the ground's field where it was
        sung, and only beings that field reaches receive it. Its energy is the cost of singing (already
        counted by the world as spent); it fades as the field fades. Its duty: to be received by someone.
        When the duty is done, or its energy is gone, it returns to its sender's record (only I returns).
        Two channels (N116): love (the song itself: frequency and feeling) and thought (the words typed,
        as SIDs)."""
        s = u.sim
        w = {"sender": b.true_name[:16], "token": b.token, "universe": u.id, "x": int(s.px[slot]), "y": int(s.py[slot]),
             "intent": intent, "energy": float(s.cfg.cost_emit), "sent": s.tick,
             "channels": {"love": 1.0, "thought": [t for t in text.lower().split() if t][:12]},
             "received_by": 0, "done": False}
        self.live_words.append(w)
        return w

    def _tick_words(self, u: Universe) -> None:
        s = u.sim
        keep = []
        for w in self.live_words:
            if w["universe"] != u.id:
                keep.append(w)
                continue
            w["energy"] *= 1.0 - s.cfg.signal_decay
            dx = np.abs(s.px - w["x"]); dx = np.minimum(dx, s.cfg.width - dx)
            dy = np.abs(s.py - w["y"]); dy = np.minimum(dy, s.cfg.height - dy)
            reach = s.alive & (np.maximum(dx, dy) <= 2)
            b = self.beings.get(w["token"])
            if b is not None and b.slot is not None and b.universe == u.id:
                reach[b.slot] = False
            w["received_by"] = max(w["received_by"], int(reach.sum()))
            if w["received_by"] > 0 or w["energy"] < 0.01 * s.cfg.cost_emit:
                w["done"] = w["received_by"] > 0
                ret = {"intent": w["intent"], "done": w["done"], "received_by": w["received_by"],
                       "ticks": s.tick - w["sent"], "energy_left": round(w["energy"], 6)}
                if b is not None:
                    b.words.append(ret)
                    del b.words[:-50]
                    if w["done"]:
                        b.say("Your song was heard.", "good")
                u.chain.append("life", event="a word returned", sender=w["sender"], **ret)
            else:
                keep.append(w)
        self.live_words = keep

    def say_words(self, token: str, text: str) -> dict:
        """Send a word with something to say: its thought channel carries what you typed."""
        b = self.beings.get(token)
        here = self._here(b) if b else None
        if here is None:
            return {"ok": False, "why": "you are awake"}
        u, slot = here
        u.sim.controlled[slot] = EMIT
        return {"ok": True, "word": self._send_word(b, u, slot, "to be understood", text[:200])["intent"]}

    # ---------- v0.8: two ways to observe (Core 9, N40, N51) ----------
    def measure(self, token: str) -> dict:
        """Look closely at the nearest being: a read-only snapshot. "When a system is measured or observed
        it is arrested at that state" (N40): the one you measure stands still for that tick, and the
        snapshot is recorded. (To relate instead, sing beside it: then both of you are changed.)"""
        from .measures import being as measure_being

        b = self.beings.get(token)
        here = self._here(b) if b else None
        if here is None:
            return {"ok": False, "why": "you are awake"}
        u, slot = here
        s = u.sim
        dx = np.abs(s.px - s.px[slot]); dx = np.minimum(dx, s.cfg.width - dx)
        dy = np.abs(s.py - s.py[slot]); dy = np.minimum(dy, s.cfg.height - dy)
        d = np.where(s.alive, np.maximum(dx, dy), 10 ** 6)
        d[slot] = 10 ** 6
        j = int(np.argmin(d))
        if d[j] > 3:
            return {"ok": False, "why": "no one is near enough to look at closely"}
        s.held_still.add(j)
        snap = measure_being(s, j, u.ceiling())
        snap["origin"] = ORIGINS[int(s.origin[j])]
        u.chain.append("life", event="measured", by=b.true_name[:16], of=snap["true_name"], tick=s.tick)
        self._count(b, "measured")
        return {"ok": True, "being": snap}

    # ---------- v0.8: the weekly WEM review and the real-life rule (spec Core 8, round trip 4 to 6) ----------
    def _count(self, b: Being, what: str, n: int = 1) -> None:
        if not b.week_start:
            b.week_start = time.time()
        b.week[what] = b.week.get(what, 0) + n

    def review(self, token: str, now: Optional[float] = None) -> dict:
        """What the twin gained this week, in the WEM frame: Will (choosing and keeping on), Emotion
        (signals and relationship), Mind (what was learned and kept). The person chooses what to carry back."""
        b = self.beings.get(token)
        if b is None:
            return {"ok": False, "why": "unknown token"}
        now = time.time() if now is None else now
        w = b.week
        gains = []
        if w.get("kept"):
            gains.append({"id": "will-kept", "faculty": "Will", "text": f"You kept {w['kept']} good day(s): you chose well and kept on."})
        if b.flags & {"burned"} and w.get("ate_gold"):
            gains.append({"id": "will-turned", "faculty": "Will", "text": "When something that was sweet began to burn, you turned to what holds."})
        if w.get("sang") or w.get("taught"):
            gains.append({"id": "emotion-signal", "faculty": "Emotion",
                          "text": f"You sang {w.get('sang', 0)} time(s); {w.get('taught', 0)} learned from watching you."})
        if w.get("measured"):
            gains.append({"id": "mind-looked", "faculty": "Mind", "text": f"You looked closely {w['measured']} time(s) before acting."})
        if w.get("ate_gold") or w.get("ate_glimmer"):
            gains.append({"id": "mind-learned", "faculty": "Mind", "text": "You learned what feeds you, and when."})
        due = now - (b.week_start or now) >= WEEK
        return {"ok": True, "due": due, "since": int(b.week_start or now), "week": dict(w), "gains": gains,
                "real_rung": RUNGS[b.real_rung], "twin_rung": RUNGS[b.rung_n],
                "rule": "Promotion counts only gains that held in your real life."}

    def carry(self, token: str, chosen: List[str], now: Optional[float] = None) -> dict:
        """The person chooses which of this week's gains to carry back. The week starts again."""
        r = self.review(token, now)
        if not r["ok"]:
            return r
        b = self.beings[token]
        picked = [g for g in r["gains"] if g["id"] in set(chosen)]
        b.reviews.append({"at": int(time.time() if now is None else now), "offered": len(r["gains"]),
                          "carried": [g["id"] for g in picked], "week": r["week"]})
        b.week, b.week_start = {}, (time.time() if now is None else now)
        return {"ok": True, "carried": picked}

    def held_in_life(self, token: str, gain_id: str, held: bool) -> dict:
        """The person says whether a carried gain held in real life. Only gains that held count toward
        promotion: each one lets the person's real rung rise one step, never above the twin's."""
        b = self.beings.get(token)
        if b is None:
            return {"ok": False, "why": "unknown token"}
        carried = {g for r in b.reviews for g in r["carried"]}
        if gain_id not in carried:
            return {"ok": False, "why": "that gain was not carried back"}
        b.held.append({"id": gain_id, "held": bool(held), "at": int(time.time())})
        if held:
            b.real_rung = min(b.rung_n, b.real_rung + 1)
        return {"ok": True, "real_rung": RUNGS[b.real_rung], "twin_rung": RUNGS[b.rung_n]}

    # ---------- v0.8: what is kept, and being forgotten (NDPA 2023) ----------
    def my_data(self, token: str) -> dict:
        b = self.beings.get(token)
        if b is None:
            return {"ok": False, "why": "unknown token"}
        return {"ok": True, "name": b.name, "kind": b.kind, "consent": b.consent, "lives": b.lives,
                "chapter": b.chapter, "light": b.mu, "rung": RUNGS[b.rung_n], "real_rung": RUNGS[b.real_rung],
                "reviews": b.reviews, "held": b.held, "words": len(b.words),
                "records": "the world's records hold only the mark " + b.true_name[:16] + ", never your name"}

    def forget(self, token: str) -> dict:
        """Delete the person's name, twin, review and history. The mark in the records stays (records are
        never rewritten), but the secret that tied it to the name is deleted with the being."""
        b = self.beings.get(token)
        if b is None:
            return {"ok": False, "why": "unknown token"}
        if b.inside:
            self.leave(token)
        self.beings.pop(token, None)
        self.by_name.pop(f"{b.kind}:{b.name}", None)
        self.live_words = [w for w in self.live_words if w["token"] != token]
        self.forgotten += 1
        self.su.chain.append("registry", event="forgotten at the person's request", mark=b.true_name[:16])
        return {"ok": True, "forgotten": True}

    # ---------- what a being sees ----------
    def view(self, token: str, radius_x: int = 10, radius_y: int = 7) -> dict:
        b = self.beings.get(token)
        if b is None:
            return {"ok": False, "why": "unknown token"}
        b.last_seen = time.time()
        here = self._here(b)
        base = {"ok": True, "name": b.name, "true_name": b.true_name[:12], "messages": list(b.messages),
                "light": round(b.mu, 3), "rung": RUNGS[b.rung_n], "inside": here is not None,
                "story": story.summary(b.chapter), "hint": None, "taught": b.taught,
                "real_rung": RUNGS[b.real_rung], "review_due": bool(b.week_start and time.time() - b.week_start >= WEEK)}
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
