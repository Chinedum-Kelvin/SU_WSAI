"""The Dream Door: how a being from outside enters the SU (the owner's story, 24 November 2026).

"At the beginning, maybe using a headset ... later connected through their consciousness in
their dream, so they can spend longer time, bring back much more knowledge. Later on they can
enter in." The door has those three stages. Only the first is something software can do today:

    headset   a twin is born into an earth-type universe and the person drives it from a
              screen or headset. Supported.
    dream     the person's own dreaming connected to the twin. Not possible with today's
              technology; the door refuses it and says so (spec: Frontier).
    crossing  the whole person entering and returning. Held (spec D8 and the Held boundary).

R3 decides when the door opens: a human twin can be born only into a universe whose humans gate
has opened (and an outside AI only where the machine-born gate has). Until then the door shows
how far each earth-type universe has come. Natives and foreigners are told apart in every
record (D1). What a being gains (identity, condensations, its own True Name) stays with it
when it wakes and comes back with it next time (Framework 8.3: identity outlives a world).
"""

from __future__ import annotations

import hashlib
import secrets
import time
from collections import deque
from dataclasses import dataclass, field
from typing import Deque, Dict, List, Optional

import numpy as np

from ..life.life import AI_VISITOR, EAT_A, EAT_B, EMIT, HUMAN_TWIN, MOVES, ORIGINS, STAY, TRAITS
from .cosmos import RUNGS, SU, Universe, genome_hash

STAGES = {
    "headset": (True, "Supported: your twin is born and you guide it from your screen."),
    "dream": (False, "Not yet: connecting a person's own dreaming to the SU needs technology that does not exist today."),
    "crossing": (False, "Held: entering bodily and returning is beyond what this software can do or claim."),
}
ACTIONS = {"stay": STAY, "north": 1, "east": 2, "south": 3, "west": 4, "eat_a": EAT_A, "eat_b": EAT_B, "sing": EMIT}
GATE_FOR = {"human": "humans", "ai": "machine-born"}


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
    messages: Deque[str] = field(default_factory=lambda: deque(maxlen=12))
    last_seen: float = 0.0

    @property
    def inside(self) -> bool:
        return self.universe is not None


class Door:
    def __init__(self, su: SU):
        self.su = su
        self.beings: Dict[str, Being] = {}  # token -> being
        self.by_name: Dict[str, str] = {}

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
        rng = np.random.default_rng(int.from_bytes(hashlib.sha256(name.encode()).digest()[:8], "big"))
        H = next(iter(self.su.universes.values())).sim.cfg.hidden
        from ..life.life import N_ACT, N_IN

        genome = {"W1": rng.normal(0, 0.5, (H, N_IN)), "W2": rng.normal(0, 0.5, (N_ACT, H)),
                  "traits": {"lr": 0.0, "repro": 1e9, "sigma": 0.0}}  # a twin is driven, not taught; it does not breed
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
        if b is None:
            b = self._new_being(name, kind)
        u = max(ready, key=lambda v: (v.level(), -v.index))
        rec = {"energy": u.sim.cfg.start_energy, "capacity": u.sim.cfg.max_energy, "mu": b.mu,
               "condensations": b.condensations, "genome": b.genome, "generation": 0}
        slot = u.sim.import_entity(rec, origin=HUMAN_TWIN if kind == "human" else AI_VISITOR)
        if slot is None:
            return {"ok": False, "why": "that universe is full; try again soon"}
        # The twin's energy comes with the person from outside the SU (inflow, not a crossing).
        u.sim.world.ledger.imported -= rec["energy"]
        u.sim.controlled[slot] = STAY
        b.universe, b.slot, b.uid, b.entered_tick = u.id, slot, int(u.sim.uid[slot]), u.sim.tick
        b.seen_cond, b.seen_aside = 0, 0
        self.su.names[(u.id, b.uid)] = {"true_name": b.true_name, "genome_hash": genome_hash(b.genome),
                                        "path": [], "controller": b.token}
        u.chain.append(event="entered by the door", origin=ORIGINS[HUMAN_TWIN if kind == "human" else AI_VISITOR],
                       being=b.name, true_name=b.true_name[:16], stage=stage)
        b.messages.append(f"You wake in {u.title}. A stone nearby bears an old inscription.")
        b.last_seen = time.time()
        return {"ok": True, "token": b.token, "universe": u.title}

    def _here(self, b: Being):
        """The being's universe and slot, following it if it crossed; None if its twin is gone."""
        if not b.inside:
            return None
        u = self.su.universes[b.universe]
        if b.slot is not None and u.sim.alive[b.slot] and int(u.sim.uid[b.slot]) == b.uid:
            b.mu = float(u.sim.mu[b.slot])  # what it has become so far is the being's own
            b.condensations = u.sim.total_condensations(b.slot)
            return u, b.slot
        self._woke(b, u, "Your twin's strength ran out. You wake on earth.")
        return None

    def _woke(self, b: Being, u: Universe, msg: str) -> None:
        life = next((l for l in reversed(u.sim.lives) if l.get("uid") == b.uid), None)
        if life:
            b.mu = max(b.mu, life["mu"])  # identity never falls: the twin's last state is kept
        b.lives.append({"universe": u.id, "ended": u.sim.tick, "how": "faded"})
        self.su.names.pop((u.id, b.uid), None)
        b.universe = b.slot = b.uid = None
        b.messages.append(msg)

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
        b.messages.append("You wake. What you became in the SU stays with you.")
        return {"ok": True, "awake": True, "mu": b.mu, "rung": RUNGS[min(11, b.condensations // 3)]}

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
            return {"ok": False, "why": "no universe beyond is open to you yet" if not e else e["event"]}
        v = self.su.universes[e["to"]]
        b.universe, b.slot, b.uid = v.id, e["slot"], e["uid"]
        v.sim.controlled[b.slot] = STAY
        b.messages.append(f"You pass through. You are in {v.title}, in {self.su.planes[v.plane].title}.")
        return {"ok": True, "universe": v.title}

    # ---------- what a being sees ----------
    def view(self, token: str, radius_x: int = 10, radius_y: int = 7) -> dict:
        b = self.beings.get(token)
        if b is None:
            return {"ok": False, "why": "unknown token"}
        b.last_seen = time.time()
        here = self._here(b)
        base = {"ok": True, "name": b.name, "true_name": b.true_name[:12], "messages": list(b.messages),
                "light": round(b.mu, 3), "rung": RUNGS[min(11, b.condensations // 3)], "inside": here is not None}
        if here is None:
            return dict(base, door=self.status())
        u, slot = here
        s = u.sim
        c = s.cfg
        cond = int(s.condensations[slot])
        aside = int(s.age[slot]) // c.stage_len - cond
        if cond > b.seen_cond:
            b.messages.append("The day closes well. You feel lighter, and it stays with you.")
        elif aside > b.seen_aside:
            b.messages.append("The day closes, but what you gained did not settle. Rest, and do not rush.")
        b.seen_cond, b.seen_aside = cond, aside
        x0, y0 = int(s.px[slot]), int(s.py[slot])
        W, H = c.width, c.height
        tiles, beings = [], []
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
            tiles.append(row)
        n = max(int(s.stage_ticks[slot]), 1)
        shadow = float(s.buried[slot] + s.stage_limits[slot] / n)
        total = s.total_condensations(slot)
        ok, why = self.su.eligible(u, slot)
        word = u.word
        return dict(base, light=round(float(s.mu[slot]), 3), rung=RUNGS[u.rung_of(slot)], rung_n=u.rung_of(slot),
                    tiles=tiles, beings=beings, energy=round(float(s.energy[slot]), 2),
                    capacity=round(float(s.capacity_e[slot]), 1), shadow=round(shadow, 3),
                    day=round((int(s.age[slot]) % c.stage_len) / c.stage_len, 3), days_kept=total,
                    streak=int(s.streak[slot]), season="bright" if s.world.b_good else "dark",
                    universe=u.title, plane=self.su.planes[u.plane].title, ceiling=RUNGS[u.ceiling()],
                    can_cross=ok, cross_hint=why, tick=s.tick,
                    inscription={"ref": word["ref"], "read": word["read"]})

    def present(self) -> List[str]:
        return [b.universe for b in self.beings.values() if b.inside]
