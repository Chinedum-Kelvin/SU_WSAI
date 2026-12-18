"""v0.11 (#7), E4, the rest of open-endedness: niches on the Pointe grid, new kinds, epochs.

His calls: "O1 + O2 + O3 + O4 + O6 = Core; O4 + O5 = "Pillars" to the Core" (28 November 2026); "O4 belongs in
the Core and the Pillars, like a connect of both"; and on niches: "where the laws of existence, opportunities,
similarities, etc, match for a particular set of entities becomes their niche. So as any or each entity
evolves, he gains new stuffs. These changes makes it resonate and qualify to enter newer/other niches ..."
(29 November 2026), with "each unit hosts one entity" (N73, N74).

What is built (Lesson 7's model, in the worlds; life.py holds the mechanics)
- Niches: every Pointe has conditions (warmth west to east, moisture north to south); every being has the
  traits it is built for. The further apart they are, the smaller the bite it can take there (Fill: a full
  mismatch halves it). One being per Pointe, as the grid already holds. Food not taken stays on the ground,
  so no energy is made or lost.
- O1 and O4, new kinds: a child's traits vary a little from its parent's (Fill sigma 0.03), and sometimes
  (Fill: one child in five) combine its parent's with a faithful partner's. A kind is the cell of trait space
  a being falls in (KIND_STEP, Fill); the count of kinds alive is measured, and nothing caps it but the
  grain of the measure.
- O6, epochs: a universe that has stood empty of beings for EPOCH_EMPTY seasons ends, and seeds a daughter
  in its plane that carries all of its ground's energy (exported from the old, imported by the new). The
  ended universe stays on the record with its chain; nothing more happens in it.
- O3, a whole realm breaking through, needs a threshold he has not set: Open. O2 (kinds that eat or partner
  with one another) rests on the bonds and accord groups already built; nothing new here.
"""
from __future__ import annotations

from typing import Dict

import numpy as np

KIND_STEP = 0.1  # Fill: trait space is read in cells this wide; a kind is one cell
EPOCH_EMPTY = 8  # Fill: seasons a universe may stand empty before it ends and seeds


def kinds(sim) -> int:
    alive = np.flatnonzero(sim.alive)
    if not len(alive) or not hasattr(sim, "niche"):
        return 0
    top = int(round(1.0 / KIND_STEP)) - 1
    cells = np.clip(np.floor(sim.niche[alive] / KIND_STEP).astype(int), 0, top)  # 1.0 is in the last cell
    return len({tuple(c) for c in cells})


def report(sim) -> Dict:
    alive = np.flatnonzero(sim.alive)
    if not len(alive):
        return {"kinds": 0, "beings": 0, "mean_fit": None, "spread": None}
    fit = [sim.niche_match(int(i)) for i in alive]
    return {"kinds": kinds(sim), "beings": int(len(alive)), "mean_fit": round(float(np.mean(fit)), 3),
            "spread": [round(float(v), 3) for v in sim.niche[alive].std(axis=0)],
            "combined": sum(1 for e in sim.events if e.get("event") == "kinds combined")}


def epoch_season(su, u) -> bool:
    """At a season turn: count empty seasons; at EPOCH_EMPTY the universe ends and seeds. Returns True if it ended."""
    if getattr(u, "ended", False) or getattr(u, "host", None) is not None:
        return False
    s = u.sim
    u.empty_seasons = 0 if s.alive.any() else int(getattr(u, "empty_seasons", 0)) + 1
    if u.empty_seasons < EPOCH_EMPTY:
        return False
    from . import nested

    camp = nested.camp_of(su, u)
    if camp is not None and camp.sim.alive.any():  # Fill: its trainees and teachers still have a home to go to
        return False
    return end(su, u)  # empty means no one at all, players' twins included


def end(su, u) -> bool:
    """End a universe and carry its ground's energy into a daughter it seeds (O6, N76)."""
    v = su._open_universe(u.plane, mother=u)
    if v is None:
        return False
    w, w2 = u.sim.world, v.sim.world
    carried = float(w.res.sum())
    if carried > 0:
        cap = w2.cap[0]
        share = cap / cap.sum() if cap.sum() > 0 else np.full_like(cap, 1.0 / cap.size)
        w2.res[0] += carried * share
        w2.ledger.inflow += carried
        w2.ledger.imported += carried
        w.res[:] = 0.0
        w.ledger.exported += carried
    u.ended = True
    u.chain.append(event="universe ended", epoch=True, seeded=v.id, energy=round(carried, 4))
    v.chain.append(event="seeded by an ended universe", mother=u.id, energy=round(carried, 4))
    su.chain.append(event="universe ended", universe=u.id, seeded=v.id, energy=round(carried, 4))
    return True


# ---------------- the pre-registered check (docs/prereg_open_endedness_v0.11.md) ----------------
SEEDS_V011 = list(range(501, 511))
TICKS_V011 = 3000
SAMPLES_V011 = (500, 1500, 3000)
ARMS = {"vary": {}, "fixed": {"niche_sigma": 0.0, "niche_combine": 0.0}}


def run_one(seed: int, arm: str, ticks: int = TICKS_V011, samples=SAMPLES_V011) -> Dict:
    """One world of The Middle Realm, with its SU laws, niches on; 'fixed' turns off variation and combination."""
    from dataclasses import replace

    from ..life.life import Simulation
    from .cosmos import default_planes, laws_for

    cfg = replace(laws_for(default_planes()["configurative"], seed), niches=True, **ARMS[arm])
    sim = Simulation(cfg, seed)
    row = {"seed": seed, "arm": arm}
    for t in range(1, ticks + 1):
        sim.step()
        if t % 100 == 0:
            sim.world.ledger.check(sim.world.cells_energy(), float(sim.body_energy()))
        if t in samples:
            row[f"kinds_{t}"] = kinds(sim)
            row[f"beings_{t}"] = int(sim.alive.sum())
    row["combined"] = sum(1 for e in sim.events if e.get("event") == "kinds combined")
    return row


def run_check(seeds=SEEDS_V011, workers: int = 2):
    from concurrent.futures import ProcessPoolExecutor

    jobs = [(s, a) for s in seeds for a in ARMS]
    with ProcessPoolExecutor(max_workers=workers) as ex:
        rows = list(ex.map(_job, jobs))
    return rows


def _job(args):
    return run_one(*args)
