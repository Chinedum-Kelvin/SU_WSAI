"""v0.11 (#4), B12 and F27: nested realms, and Act II, the Reboot Camp.

His calls (29 November 2026):
- B12: "a being who breaksthrough can be the origin of a new system; the being that has broken past its old
  system can provide resources (Authority, Power, Wealth) that will help its old system (the entities and
  system as a whole) to breakthrough past its former levels, thereby "pulling its old system up". Then the
  being that breaks through doesn't have to have become the origin of a new system, it only needs to provide
  resources and the system (entities and system as a whole) will try and breakthrough themselves (indirect
  being's help) or with the beings help directly".
- Decision 12, option 1: the Reboot Camp first (N123, N124), then (a).
- F27: "1". Act II is the Reboot Camp, which gives decision 12 its first nested realm.

What is built
1. An inner universe (a sub-matrix, P25) can sit inside a host universe. It has its own laws and its own
   ledger, runs at its own pace, and is never a destination for ordinary crossings, never seeds daughters and
   never votes in the plane's council. Crossing in and out goes through the SU's crossing, so C (the genome
   hash) and energy are kept: energy is carried, never made.
2. The Reboot Camp is the first: a training ground inside the first earth-type world (The Middle Realm).
   Its laws are the host's, gentler (Fill: harm halved, living a fifth cheaper) on a smaller ground (Fill).
   "Everyone passes through this school" (phone #129): beings of school age, the Servants (realm.py), enter
   it a few at a time (Fill) and go home after a set stay (Fill).
3. Pulling the old system up: a being that has broken past a universe (it crossed out of it) gives part of
   its energy (wealth) to that universe's ground at each season turn, while it has plenty (Fill). The old
   system then tries to break through itself with it (indirect help). seed_down remains the direct help.
   Authority and Power as resources are Open; only Wealth (energy) moves for now.
"""
from __future__ import annotations

from dataclasses import replace
from typing import Dict, List, Optional

import numpy as np

CAMP_SIZE = 20  # Fill: the Camp's ground is 20 x 20
CAMP_HARM = 0.5  # Fill: what burns burns half as much in training
CAMP_LIVING = 0.8  # Fill: living costs a fifth less
CAMP_INTAKE = 2  # Fill: Servants who may enter at each season turn
CAMP_ROOM = 40  # Fill: the most trainees the Camp holds at once
CAMP_CAPACITY = 80  # Fill: the most beings, its own and trainees, the smaller ground holds
CAMP_STAGES = 3  # Fill: a stay lasts this many stages, then the being goes home
SUPPORT_SHARE = 0.1  # Fill: what a being that broke through gives back each season
SUPPORT_FLOOR = 0.6  # Fill: it gives only while it holds at least this share of its capacity


def is_inner(u) -> bool:
    return getattr(u, "host", None) is not None


def camp_of(su, host) -> Optional[object]:
    for v in su.universes.values():
        if getattr(v, "host", None) == host.id:
            return v
    return None


def wants_camp(su, u) -> bool:
    """The first earth-type world holds the Reboot Camp."""
    if is_inner(u) or u.plane != "configurative" or camp_of(su, u) is not None:
        return False
    row = su._plane_universes("configurative")
    return bool(row) and u is row[0]


def open_camp(su, host):
    from ..life.life import Simulation
    from .records import Chainlet
    from .cosmos import Universe
    import time

    c = host.sim.cfg
    cfg = replace(c, width=CAMP_SIZE, height=CAMP_SIZE, capacity=min(c.capacity, CAMP_CAPACITY),
                  machine_born_per_season=0, births=False,  # Fill: a training ground: no one is made or born
                  # here; its own are the natives that form from its ground (its teachers)
                  harm_scale=c.harm_scale * CAMP_HARM,
                  cost_live=c.cost_live * CAMP_LIVING)
    uid = f"{host.id}/camp"
    seed = (int(host.seed) * 31 + 123) & 0x7FFFFFFF
    u = Universe(uid, host.plane, 1000 + host.index, "Reboot Camp", seed, host.word, host.pace,
                 Simulation(cfg, seed % (2 ** 32), where=uid), Chainlet(uid), time.time() - su.started,
                 mother=None)
    u.host = host.id
    u.nest = {"entered": {}, "came_in": 0, "went_home": 0, "graduated": set()}
    u.chain.attach(su._signer)
    u.chain.append(event="universe opened", plane=host.plane, inner_of=host.id, title=u.title,
                   agenda="to awaken the divine in the human (N123)")
    su.universes[uid] = u
    su.chain.append(event="inner universe opened", universe=uid, host=host.id)
    host.chain.append(event="inner universe opened", universe=uid)
    return u


def _true_name(su, u, slot: int) -> Optional[str]:
    rec = su.names.get((u.id, int(u.sim.uid[slot])))
    return rec["true_name"] if rec else None


def _driven(su, u, slot: int) -> bool:
    """A player's twin: it moves only when its player chooses (the door's Camp and Give)."""
    return slot in u.sim.controlled or bool(su.names.get((u.id, int(u.sim.uid[slot])), {}).get("controller"))


def intake(su, host, camp) -> int:
    """School-age Servants of the host enter the Camp, a few at a time."""
    from . import realm

    s = camp.sim
    room = min(CAMP_ROOM - len(camp.nest["entered"]), int(s.cfg.capacity - s.alive.sum()))
    if room <= 0:
        return 0
    done = camp.nest.setdefault("graduated", set())
    servants = [slot for slot, p in realm.pieces(host.sim).items()
                if p["part"] == "Servants" and not _driven(su, host, slot)
                and _true_name(su, host, slot) not in done]  # a stay is once (review of PR 12)
    rng = np.random.default_rng([int(host.seed) & 0xFFFFFFFF, int(host.sim.tick), 7])
    n = 0
    for slot in rng.permutation(servants).tolist()[:min(CAMP_INTAKE, room)]:
        e = su.cross(host, int(slot), dest=camp, force=True)
        if e and e.get("to") == camp.id:
            camp.nest["entered"][int(e["uid"])] = int(s.tick)
            camp.nest["came_in"] += 1
            n += 1
    return n


def go_home(su, host, camp) -> int:
    """After a stay of CAMP_STAGES stages a being goes home to its host."""
    s = camp.sim
    stay = CAMP_STAGES * int(s.cfg.stage_len)
    n = 0
    for uid, since in list(camp.nest["entered"].items()):  # players go home through the door
        idx = np.flatnonzero(s.alive & (s.uid == uid))
        if not len(idx):
            camp.nest["entered"].pop(uid)  # it died in training; its body went to the Camp's ground
            continue
        if s.tick - since >= stay:
            name = _true_name(su, camp, int(idx[0]))
            e = su.cross(camp, int(idx[0]), dest=host, force=True)
            if e and e.get("to") == host.id:
                camp.nest.setdefault("graduated", set()).add(name)
                camp.nest["entered"].pop(uid)
                camp.nest["went_home"] += 1
                n += 1
    # Fill: those born in the Camp to trainees belong to the host too; they go home once a stay's length
    # old. The Camp's natives (its teachers) stay.
    from ..life.life import NATIVE

    entered = set(camp.nest["entered"])
    for slot in np.flatnonzero(s.alive).tolist():
        if int(s.origin[slot]) == NATIVE or int(s.uid[slot]) in entered or _driven(su, camp, slot):
            continue
        if int(s.age[slot]) >= stay:
            name = _true_name(su, camp, int(slot))
            e = su.cross(camp, int(slot), dest=host, force=True)
            if e and e.get("to") == host.id:
                camp.nest.setdefault("graduated", set()).add(name)
                camp.nest["went_home"] += 1
                n += 1
    return n


def old_system(su, u, slot: int):
    """The last ordinary universe this being broke past (crossed out of to somewhere higher), or None."""
    if is_inner(u):
        return None
    rec = su.names.get((u.id, int(u.sim.uid[slot])))
    for vid in reversed((rec or {}).get("path") or []):
        old = su.universes.get(vid)
        if old is None or old is u or is_inner(old) or getattr(old, "ended", False):
            continue  # an ended universe takes nothing more (review of PR 12)
        if su.planes[old.plane].rank < su.planes[u.plane].rank or (old.plane == u.plane and su.higher(u, old)):
            return old
    return None


def pull_up(su, u) -> float:
    """Beings in u that broke past an older universe give part of their energy to its ground (B12)."""
    s = u.sim
    given = 0.0
    for slot in np.flatnonzero(s.alive):
        slot = int(slot)
        if _driven(su, u, slot):  # a player gives by choice (the Give action), never on its own
            continue
        old = old_system(su, u, slot)
        if old is None:
            continue
        e = float(s.energy[slot])
        if e < SUPPORT_FLOOR * float(s.capacity_e[slot]):
            continue
        give = e * SUPPORT_SHARE
        _carry(u, old, slot, give)
        given += give
        u.chain.append(event="pulled its old system up", to=old.id, energy=round(give, 4))
        old.chain.append(event="help from one who broke through", source=u.id, energy=round(give, 4))
    return given


def _carry(u, old, slot: int, give: float) -> None:
    """Energy leaves the giver's body and world, and arrives on the old world's ground: carried, not made."""
    u.sim.energy[slot] -= give
    u.sim.world.ledger.exported += give
    res = old.sim.world.res
    cap = old.sim.world.cap[0]
    share = cap / cap.sum() if cap.sum() > 0 else np.full_like(cap, 1.0 / cap.size)
    res[0] += give * share  # onto the gold patches, where growth already happens
    old.sim.world.ledger.inflow += give
    old.sim.world.ledger.imported += give


def season(su, u) -> Dict:
    out = {}
    if wants_camp(su, u):
        open_camp(su, u)
        out["opened"] = True
    camp = camp_of(su, u)
    if camp is not None:
        out["went_home"] = go_home(su, u, camp)
        out["came_in"] = intake(su, u, camp)
    if not is_inner(u):
        out["pulled_up"] = pull_up(su, u)
    return out


def report(su) -> List[Dict]:
    rows = []
    for v in su.universes.values():
        if is_inner(v):
            rows.append({"inner": v.id, "host": v.host, "title": v.title, "alive": int(v.sim.alive.sum()),
                         "in_training": len(v.nest["entered"]), "came_in": v.nest["came_in"],
                         "went_home": v.nest["went_home"], "tick": int(v.sim.tick)})
    return rows
