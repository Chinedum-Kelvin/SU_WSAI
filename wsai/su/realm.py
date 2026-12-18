"""v0.11 (decision 15 and his calls of 2 December 2026): the Orders and Parts of a realm.

His sources: phone #127 (Relationship and Order), #128 "PARTS OF THE REALM", #122 (Generals), #126 (10 Star),
#129 (the Servants' school), #141, #142 ("all the Parts are found in each Part, the generals are those who have
given themselves fully to that Part"), #165 (Kingdom, Spirit, Truth), #381, Photos 6 to 10.

His calls:
- B15 "3(60%)1(30%)2(10%)", weights in one rule: all the Parts are found in each Part, at every level (60%);
  the whole structure in every realm (30%); Parts first (10%).
- 2 December 2026: Servants are "One group" (strangers placed in Part 12 while they learn; Helpers is their work);
  "Relationship is wider" (everyone has a Relationship; only those with a duty in the Unity have an Order);
  Kingdom, Spirit and Truth run "Across every Order", one per instrument.
- R5: everyone starts in the Servants' school.

How it is built (readings marked Fill are his to change):
- Every living being is a Piece. While young (SCHOOL_STAGES stages, Fill) it is in the Servants' school, Part 12.
- After school its Part comes from what it does most (decision 15 option 1, read as Fill signals below). A Part
  with no signal in the worlds yet stays empty: "There are no set Part for any Piece but faithfulness is rewarded".
- Its Relationship follows its Part's Order (#127, #128); it has an Order only where the Order has a duty
  (Sons, Creators, Family, Royalty). Lovers and Servants have a Relationship but no Order.
- Its stream across every Order is its strongest instrument: Kingdom (Authority), Spirit (Power), Truth (Wealth).
- Generals: in each Part, at each level, the Pieces with the greatest "weight(quality, quantity) of their fruits"
  (#122): the top tenth by progress (Fill).
- The same structure is computed at every level: the whole universe, and each locale inside it (60%: "all the
  Parts are found in each Part"), in every realm's universes (30%), Parts first and Orders from them (10%).
It reads only each being's own state and its locale; nothing global is added, and it steers nothing.
"""

from __future__ import annotations

from typing import Dict, List

import numpy as np

from ..life.whole import attach
from . import abstraction, gravity

# (number, Part, Order) in the order he wrote them (#128); the Sons' Parts are unnumbered in #128.
PARTS = [
    (1, "Elders", "Lovers"), (2, "Generals", "Lovers"),
    (None, "Worshippers", "Sons"), (None, "Judgers", "Sons"), (None, "Believers", "Sons"),
    (3, "Commanders/Controllers", "Creators"), (4, "Enforcers/Investigators", "Creators"), (5, "Givers", "Creators"),
    (6, "Administrators", "Family"), (7, "Traders", "Family"), (8, "Informants/Intelligence", "Family"),
    (9, "Planners/Chargers", "Family"),
    (10, "Teachers/Intellectuals/Sages", "Royalty"), (11, "Mentors/Trainers", "Royalty"), (12, "Servants", "Royalty"),
    (13, "Seekers", "Royalty"),
    (14, "Helpers", "Servants"),
]
ORDER_OF = {p: o for _, p, o in PARTS}
DUTY_ORDERS = ("Sons", "Creators", "Family", "Royalty")  # "Relationship is wider" (2 December 2026)
STREAM = {"authority": "Kingdom", "power": "Spirit", "wealth": "Truth"}  # #165, one per instrument

SCHOOL_STAGES = 3  # Fill
GENERALS_SHARE = 0.1  # Fill
MENTOR_REACH = 3  # Fill: at least this many learned from it ...
MENTOR_SHARE = 0.2  # Fill: ... and among the fifth of its universe most learned from
TRADER_BONDS = 3  # Fill: at least this many faithful exchange partners ...
TRADER_SHARE = 0.3  # Fill: ... and among the third of its universe with the most
GIVER_FULL = 0.8  # Fill: energy held against capacity


ELDER_SHARE = 0.05  # Fill: Elders are the most refined twentieth, with a full cycle and a whole Whole Self


def _part(sim, i: int, teachers: set, elder_cut: float = float("inf"), mentor_cut: float = MENTOR_REACH, trader_cut: float = TRADER_BONDS) -> str:
    """What a being does most (decision 15 option 1). Fill readings from the Realm reread of 29 November 2026:
    Teachers are originators of ideas (N2, beings who abstract); Mentors are those whom others learn from;
    Traders exchange; Givers are storehouses of energy; Elders are complete (a full cycle to the seed, a whole
    Whole Self). Everyone else after school does the Servants' work: Helpers."""
    if sim.age[i] < SCHOOL_STAGES * sim.cfg.stage_len:
        return "Servants"
    prog = getattr(sim, "progress", sim.mu)
    if (float(prog[i]) >= elder_cut and int(sim.total_condensations(i)) >= 9
            and attach(sim, sim.where).complete(sim, i)):
        return "Elders"  # #128: "complete, whole, perfect": a full cycle to the seed, and a whole Whole Self
    if i in teachers:
        return "Teachers/Intellectuals/Sages"
    if int(getattr(sim, "reach", np.zeros(len(sim.alive)))[i]) >= max(MENTOR_REACH, mentor_cut):
        return "Mentors/Trainers"
    bonds = getattr(sim, "bonds", None)
    if bonds is not None and _faithful(sim, i) >= max(TRADER_BONDS, trader_cut):
        return "Traders"
    cap = float(sim.capacity_e[i])
    if cap > 0 and float(sim.energy[i]) / cap >= GIVER_FULL:
        return "Givers"
    return "Helpers"


def _faithful(sim, i: int) -> int:
    bonds = getattr(sim, "bonds", None)
    return 0 if bonds is None else sum(1 for n in bonds[i].values() if n >= gravity.BOND_MIN)


def pieces(sim) -> Dict[int, Dict]:
    """Each living being as a Piece: its Part, Relationship, Order (if any), stream, and whether it is a General."""
    alive = [int(i) for i in np.flatnonzero(sim.alive)]
    found = {r["uid"] for r in abstraction.find(sim) if r["condition_11"]}  # not independent constructions
    teachers = {i for i in abstraction.candidates(sim) if int(sim.uid[i]) in found}
    inst = gravity.instruments(sim)
    prog = getattr(sim, "progress", sim.mu)
    elder_cut = float(np.quantile(prog[alive], 1 - ELDER_SHARE)) if len(alive) >= 20 else float("inf")
    reach = getattr(sim, "reach", None)
    mentor_cut = float(np.quantile(reach[alive], 1 - MENTOR_SHARE)) if reach is not None and alive else MENTOR_REACH
    trader_cut = float(np.quantile([_faithful(sim, i) for i in alive], 1 - TRADER_SHARE)) if alive else TRADER_BONDS
    out = {}
    for i in alive:
        part = _part(sim, i, teachers, elder_cut, mentor_cut, trader_cut)
        rel = ORDER_OF[part]
        strongest = max(("authority", "power", "wealth"), key=lambda k: inst.get(i, {}).get(k, 0.0))
        out[i] = {"part": part, "relationship": rel, "order": rel if rel in DUTY_ORDERS else None,
                  "stream": STREAM[strongest], "general": False}
    _mark_generals(sim, out, [out.keys()])  # the universe as one level
    by_locale: Dict[tuple, List[int]] = {}
    for i in out:
        by_locale.setdefault(gravity.locale_of(sim, i), []).append(i)
    _mark_generals(sim, out, by_locale.values())  # and each locale: all the Parts are found in each Part
    return out


def _mark_generals(sim, out: Dict[int, Dict], groups) -> None:
    prog = getattr(sim, "progress", sim.mu)
    for g in groups:
        by_part: Dict[str, List[int]] = {}
        for i in g:
            by_part.setdefault(out[i]["part"], []).append(i)
        for part, members in by_part.items():
            if part == "Servants" or len(members) < 2:
                continue
            k = max(1, int(round(len(members) * GENERALS_SHARE)))
            for i in sorted(members, key=lambda j: -float(prog[j]))[:k]:
                out[i]["general"] = True


def report(sim) -> Dict:
    ps = pieces(sim)
    parts = {p: 0 for _, p, _ in PARTS}
    orders = {o: 0 for o in ("Lovers", "Sons", "Creators", "Family", "Royalty", "Servants")}
    streams = {s: 0 for s in STREAM.values()}
    for v in ps.values():
        parts[v["part"]] += 1
        orders[v["relationship"]] += 1
        streams[v["stream"]] += 1
    locales = {}
    for i, v in ps.items():
        locales.setdefault(gravity.locale_of(sim, i), set()).add(v["part"])
    return {"pieces": len(ps), "parts": {k: v for k, v in parts.items() if v}, "relationships": orders,
            "streams": streams, "generals": sum(v["general"] for v in ps.values()),
            "locales": len(locales), "mean_parts_per_locale": round(float(np.mean([len(s) for s in locales.values()])), 2) if locales else 0.0}
