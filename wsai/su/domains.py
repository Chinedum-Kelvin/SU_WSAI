"""v0.11 (#2), decision 7, domains: "Rungs as weights": every way is open at every rung, but the lower
ways come easier.

His sources: #113 ("A King gets a domain by": Covenant, Inheritance, Conquest, Exchange, Gifting, Right,
Association; "Instruments to get a domain: Authority, Wealth, Power"; "THE ULTIMATE SOURCE IS GOD");
his call of 29 November 2026 ("its starts from Association all the way up to Covenant ..."); N48, which
puts the seven ways on rungs 5 to 11; and his B7, which confirmed how each way works in a world:

1. Association: two beings are linked by birth, a bond or a shared locale.
2. Right: what each may expect of the other because of that link, e.g. a child's claim on a free cell
   beside it.
3. Gifting: given with nothing asked back.
4. Exchange: the give and take between faithful partners (bonds).
5. Conquest: ground won by out-feeding or out-lasting others there.
6. Inheritance: ground passed on at death or departure.
7. Covenant: a lasting bond written in the record and kept by both.

How it is built
- A domain is the set of Pointes (cells of a world's grid) a being holds. A cell has one holder at most;
  a covenant pair shares what either holds.
- At each season turn, each living being may gain by each way once. The chance of a way is 1 at or below
  the being's rung and halves with each rung the way stands above it (Fill: HALVING). So every way is
  open at every rung, and the lower ways come easier.
- Holding a cell moves no energy and makes none: the ledger is untouched. What holding does in a world
  (first claim on food there, shelter, a rung test) is Open, his to decide.
- Authority, Wealth and Power "set how far each step reaches": Open; for now each gain is one cell.

It is on for new SUs; an SU saved earlier keeps it off until the owner signs `su switch domains`.
"""
from __future__ import annotations

from typing import Dict, List, Optional, Tuple

import numpy as np

from . import gravity

WAYS = ("Association", "Right", "Gifting", "Exchange", "Conquest", "Inheritance", "Covenant")
RUNG_OF_WAY = {w: 5 + k for k, w in enumerate(WAYS)}  # N48: Association 5 ... Covenant 11
HALVING = 0.5  # Fill: how much a way's chance falls per rung above the being's
COVENANT_BONDS = 2 * gravity.BOND_MIN  # Fill: exchanges a pair needs before it may make a covenant

Cell = Tuple[int, int]


def chance(way: str, rung: int) -> float:
    d = RUNG_OF_WAY[way] - int(rung)
    return 1.0 if d <= 0 else HALVING ** d


def empty() -> Dict:
    return {"held": {}, "covenants": [], "gained": {w: 0 for w in WAYS}, "freed": 0}


def state(u) -> Dict:
    d = getattr(u, "domains", None)
    if not d:
        d = empty()
        u.domains = d
    return d


def _neighbours(sim, x: int, y: int) -> List[Cell]:
    w, h = sim.cfg.width, sim.cfg.height
    return [(nx % w, ny % h) for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))]  # the grid wraps


def _wrapped(sim, dx: int, dy: int) -> int:
    """Steps between two cells on the wrapping grid."""
    w, h = sim.cfg.width, sim.cfg.height
    return min(abs(dx), w - abs(dx)) + min(abs(dy), h - abs(dy))


def _faithful(sim, slot: int, alive_uids: Dict[int, int], need: int) -> List[int]:
    bonds = getattr(sim, "bonds", None)
    if bonds is None:
        return []
    return [alive_uids[j] for j, n in bonds[slot].items() if n >= need and j in alive_uids]


def season(u, rung_of=None) -> Dict[str, int]:
    """One season turn of domain-making in universe u. Returns what was gained, by way."""
    s = u.sim
    d = state(u)
    held: Dict[Cell, List] = d["held"]
    rung_of = rung_of or u.rung_of
    rng = np.random.default_rng([int(u.seed) & 0xFFFFFFFF, int(s.tick)])
    alive = [int(i) for i in np.flatnonzero(s.alive)]
    alive_uids = {int(s.uid[i]): i for i in alive}
    gained = {w: 0 for w in WAYS}
    in_covenant = {a for c in d["covenants"] for a in c[:2]}

    def take(cell: Cell, uid: int, way: str) -> None:
        held[cell] = [uid, way]
        gained[way] += 1

    def roll(way: str, slot: int) -> bool:
        return rng.random() < chance(way, rung_of(slot))

    # Inheritance first: ground of beings no longer here passes to a living child, or goes free
    children: Dict[int, List[int]] = {}
    for c, p in s.parent_uid.items():
        if c in alive_uids:
            children.setdefault(p, []).append(c)
    gone = sorted({v[0] for v in held.values() if v[0] not in alive_uids})
    for g in gone:
        heirs = children.get(g, [])
        heir = heirs[int(rng.integers(len(heirs)))] if heirs else None
        passes = heir is not None and roll("Inheritance", alive_uids[heir])
        for cell in [c for c, v in held.items() if v[0] == g]:
            if passes:
                take(cell, heir, "Inheritance")
            else:
                del held[cell]
                d["freed"] += 1

    for i in rng.permutation(alive).tolist():
        uid = int(s.uid[i])
        x, y = int(s.px[i]), int(s.py[i])
        here = (x, y)
        parent = s.parent_uid.get(uid)
        partners = _faithful(s, i, alive_uids, gravity.BOND_MIN)
        others_near = any(j != i and _wrapped(s, int(s.px[j]) - x, int(s.py[j]) - y) <= 2 for j in alive)
        mine = [c for c, v in held.items() if v[0] == uid]
        # 1. Association: linked by birth, a bond or a shared locale; it holds the cell it stands on
        if here not in held and (parent in alive_uids or partners or others_near) and roll("Association", i):
            take(here, uid, "Association")
        # 2. Right: a child's claim on a free cell beside it, while its parent lives
        if parent in alive_uids:
            free = [c for c in _neighbours(s, x, y) if c not in held]
            if free and roll("Right", i):
                take(free[int(rng.integers(len(free)))], uid, "Right")
        # 3. Gifting: a faithful partner who holds more gives one cell, nothing asked back
        richer = [j for j in partners if sum(1 for v in held.values() if v[0] == int(s.uid[j])) > len(mine)]
        if richer and roll("Gifting", i):
            giver = int(s.uid[richer[int(rng.integers(len(richer)))]])
            theirs = [c for c, v in held.items() if v[0] == giver and v[1] != "Covenant"]
            if theirs:
                take(theirs[int(rng.integers(len(theirs)))], uid, "Gifting")
        # 4. Exchange: the give and take of faithful partners opens the cell a partner stands on
        spots = [(int(s.px[j]), int(s.py[j])) for j in partners]
        spots = [c for c in spots if c not in held]
        if spots and roll("Exchange", i):
            take(spots[int(rng.integers(len(spots)))], uid, "Exchange")
        # 5. Conquest: the cell it stands on, held by another it out-feeds
        owner = held.get(here, [None])[0]
        if owner is not None and owner != uid and owner in alive_uids and not (
                uid in in_covenant and owner in in_covenant and _paired(d, uid, owner)):
            if float(s.energy[i]) > float(s.energy[alive_uids[owner]]) and roll("Conquest", i):
                take(here, uid, "Conquest")
        # 7. Covenant: a lasting bond, written in the record, kept by both
        open_ = [int(s.uid[j]) for j in _faithful(s, i, alive_uids, COVENANT_BONDS) if not _paired(d, uid, int(s.uid[j]))]
        if open_ and roll("Covenant", i):  # one chance a season, like every other way
            other = open_[int(rng.integers(len(open_)))]
            d["covenants"].append([uid, other, int(s.tick)])
            in_covenant.update((uid, other))
            gained["Covenant"] += 1
            if here not in held:
                held[here] = [uid, "Covenant"]
            u.chain.append(event="covenant", a=uid, b=other, tick=int(s.tick))
    for w, n in gained.items():
        d["gained"][w] += n
    return gained


def _paired(d: Dict, a: int, b: int) -> bool:
    return any({a, b} == {c[0], c[1]} for c in d["covenants"])


def domain_of(u, uid: int) -> List[Cell]:
    """A being's domain: what it holds, and what its covenant partners hold."""
    d = state(u)
    with_ = {uid} | {c[1] if c[0] == uid else c[0] for c in d["covenants"] if uid in c[:2]}
    return sorted(c for c, v in d["held"].items() if v[0] in with_)


def report(u) -> Dict:
    d = state(u)
    s = u.sim
    alive_uids = {int(s.uid[i]) for i in np.flatnonzero(s.alive)}
    sizes: Dict[int, int] = {}
    for v in d["held"].values():
        if v[0] in alive_uids:
            sizes[v[0]] = sizes.get(v[0], 0) + 1
    by_way: Dict[str, int] = {w: 0 for w in WAYS}
    for v in d["held"].values():
        by_way[v[1]] += 1
    return {"cells_held": len(d["held"]), "holders": len(sizes),
            "largest": max(sizes.values()) if sizes else 0,
            "held_by_way": by_way, "gained_ever": dict(d["gained"]),
            "covenants": len(d["covenants"]), "freed": d["freed"]}
