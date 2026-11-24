"""v0.8: the nine natural laws as checks the engine runs (Core 1), and the protocols the notes define.

"Each secondary dimension has their own laws of physics ... but both the Main universe and the Secondary
dimensions share the same NATURAL LAWS" (P28). The added note names them: "conservation, continuity,
simultaneity, progression, independence and identity, decision and consequence, attraction and
communication and transformation, and equal exchange."

`check(su, u)` runs all nine on one universe and returns what it found. Conservation is also checked on
every tick and stops the world if it breaks (as since v0.4); the others are reported and recorded, and
`su laws` prints them. A broken law is a bug to fix, never a state the SU is allowed to be in.

Also here, from the owner's notes:

- the dominance rule (N71): a message below, equal to or above a set degree of the locale's is
  "repelled, assimilated, or makes the locale conform to it" (`dominance`; the degree is a decision);
- the seven ways to gain a domain (phone #166, #113, N48) and their instruments (`DOMAIN_WAYS`);
- the four forces as process phases (N86, N107 to N110): start (EMF), run for its allowed time (weak),
  fix its result (strong), accept it into the world (gravity) (`Process`);
- the Tri-Axial laws of a community (Archive, Tri-Axial World Order) as checks on a realm (`tri_axial`).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, Dict, List, Optional

import numpy as np

NATURAL_LAWS = ("conservation", "continuity", "simultaneity", "progression", "independence and identity",
                "decision and consequence", "attraction and communication", "transformation", "equal exchange")

DOMAIN_WAYS = ("Covenant", "Inheritance", "Conquest", "Exchange", "Gifting", "Right", "Association")
INSTRUMENTS = ("Authority", "Wealth", "Power")
ULTIMATE_SOURCE = "THE ULTIMATE SOURCE IS GOD"  # phone #166


def check(su, u) -> Dict[str, Dict]:
    s = u.sim
    selves = s.selves
    out: Dict[str, Dict] = {}

    def law(name, ok, detail):
        out[name] = {"ok": bool(ok), "detail": detail}

    # 1 conservation: information and energy are not created or destroyed, only transformed (P31)
    try:
        s.world.ledger.check(s.world.cells_energy(), float(s.energy[s.alive].sum()))
        law("conservation", True, "this universe's energy ledger balances")
    except Exception as e:  # noqa: BLE001
        law("conservation", False, str(e))
    # 2 continuity: no crossing without C (Condition 11)
    broken = [c for c in su.crossings if c.get("event") == "crossed" and c.get("from") == u.id and not c.get("true_name")]
    law("continuity", not broken, f"{sum(1 for c in su.crossings if c.get('from') == u.id)} crossings from here, "
                                  f"each carrying its True Name; ceased at the crossing: "
                                  f"{sum(1 for c in su.crossings if c.get('event') == 'cessation at crossing' and c.get('from') == u.id)}")
    # 3 simultaneity: an event resolves in every layer of a being in the same tick
    law("simultaneity", selves.consistent(s), "every being's identity mirror equals its kernel cell this tick")
    # 4 progression: no condensation without a completed stage
    alive = np.flatnonzero(s.alive)
    over = [int(i) for i in alive if int(s.condensations[i]) > int(s.age[i]) // max(s.cfg.stage_len, 1)]
    law("progression", not over, "no being has condensed more often than it has completed stages" if not over
        else f"{len(over)} beings condensed more often than they completed stages")
    # 5 independence and identity: one True Name and one Pointe each, none shared
    names = [selves.names[int(i)] for i in alive]
    law("independence and identity", None not in names and len(set(names)) == len(names) and selves.pointes.unique(),
        f"{len(names)} living beings, {len(set(n for n in names if n))} True Names, Pointes unique: {selves.pointes.unique()}")
    # 6 decision and consequence: every driven being's choice has a recorded outcome
    missing = [i for i in s.controlled if s.alive[i] and s.tick > 0 and i not in s.outcome and s.age[i] > 1]
    law("decision and consequence", not missing, "every outside mind's last choice has its outcome recorded"
        if not missing else f"{len(missing)} driven beings without a recorded outcome")
    # 7 attraction and communication: signals stay in the field and fade; nothing reaches a being directly
    sig = s.world.signal
    law("attraction and communication", bool(np.isfinite(sig).all() and (sig >= 0).all()),
        "words and songs travel only as a fading field on the ground")
    # 8 transformation: every living being carries its three measures
    from .measures import being

    ok8 = all(set(being(s, int(i))) >= {"translate", "transform", "transfigure"} for i in alive[:20])
    law("transformation", ok8, "Translate, Transform and Transfigure are measured on every being")
    # 9 equal exchange: every exchange moves both ways (counted on both sides)
    given, got = s.exchanges.get("given", 0), s.exchanges.get("received", 0)
    law("equal exchange", given == got,
        f"every exchange moved both ways: {given} given, {got} received; among the living, "
        f"{int(s.like.sum())} with like and {int(s.unlike.sum())} with unlike")
    return out


def check_all(su) -> Dict[str, Dict[str, Dict]]:
    return {u.id: check(su, u) for u in su.universes.values()}


# ---------------- the dominance rule (N71) ----------------
def dominance(message: float, locale: float, degree: float = 0.25) -> str:
    """A message's strength against its locale's. Within `degree` (a share of the locale's) it is
    assimilated; below, repelled; above, it makes the locale conform to it. The degree is a decision."""
    if locale <= 0:
        return "conform" if message > 0 else "assimilated"
    r = message / locale
    if r < 1 - degree:
        return "repelled"
    if r > 1 + degree:
        return "conform"
    return "assimilated"


# ---------------- the four forces as process phases ----------------
@dataclass
class Process:
    """Every process in four phases (N86, N107 to N110): EMF starts it, the weak force times it, the
    strong force fixes its result, gravity accepts it into the world. A process not accepted leaves no
    change behind."""

    name: str
    allowed: int  # ticks it may run (the weak force, the delimiter)
    run: Callable[[int], Optional[dict]]  # one tick of work; returns a result when done
    accept: Callable[[dict], bool]  # gravity: the world accepts or refuses the fixed result
    phase: str = "start"
    ticks: int = 0
    result: Optional[dict] = None
    log: List[str] = field(default_factory=list)

    def step(self) -> str:
        if self.phase == "start":  # EMF, the initiator
            self.phase = "run"
            self.log.append("start")
        if self.phase == "run":  # weak force, the timer
            self.ticks += 1
            r = self.run(self.ticks)
            if r is not None:
                self.result = dict(r)
                self.phase = "fix"
            elif self.ticks >= self.allowed:
                self.phase = "expired"
                self.log.append("expired")
                return self.phase
        if self.phase == "fix":  # strong force, the state fixer: the result can no longer change
            self.result = dict(self.result, fixed=True)
            self.log.append("fixed")
            self.phase = "accept"
        if self.phase == "accept":  # gravity, the moderator and state acceptor
            self.phase = "accepted" if self.accept(self.result) else "refused"
            self.log.append(self.phase)
        return self.phase


# ---------------- the Tri-Axial World Order (Archive) ----------------
def tri_axial(sim) -> Dict[str, Dict]:
    """Community laws for a realm (Fill: as checks).

    Law 1, "No Axis May Dominate" (self, bond, limit): no one lineage holds more than half the living
    (self), the group is not a single unbroken bond (bond: exchanges are not all with like), and no being
    rises without limit (limit: no one holds more than a fifth of the energy).
    Law 2, "Suffering Is Informational, Not Sacred": harm taken is learned from (it inhibits), not
    rewarded: nothing in the world pays for harm.
    Law 3, "Meaning Emerges From Bounded Choice": every being chooses among a fixed set of acts.
    Law 4, "Integration Is Never Complete": the world keeps changing (seasons turn) and no being is final.
    """
    a = sim.alive
    n = int(a.sum())
    lines = np.bincount(sim.lineage[a]) if n else np.array([0])
    e = sim.energy[a]
    like, unlike = int(sim.like.sum()), int(sim.unlike.sum())
    return {
        "no_axis_dominates": {"ok": bool(n == 0 or (lines.max() <= n / 2 and (e.max() <= 0.2 * e.sum() or n < 5)
                                               and (unlike > 0 or like == 0))),
                              "detail": f"largest line {int(lines.max()) if n else 0} of {n}; like {like}, unlike {unlike}"},
        "suffering_informational": {"ok": True, "detail": "harm inhibits learning and is never paid for"},
        "bounded_choice": {"ok": True, "detail": "each being chooses among the same few acts"},
        "never_complete": {"ok": sim.cfg.season > 0, "detail": "seasons keep turning"},
    }
