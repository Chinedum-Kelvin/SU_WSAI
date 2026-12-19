"""v0.11 (G5, his call of 29 November 2026): beings who abstract.

His call, as recorded (option 1): "After Part D, a being abstracts when its world model predicts well and
others take it up, tested by Condition 11."

His library (N19, Core Thesis): abstraction is "a lawful transformation whereby a host through an appropriate
medium, extracts structural relations from reality into an abstract domain whose own laws become sufficiently
real to reconstruct, explain, and extend the original reality." Condition 11: "An abstraction remains an
abstraction only insofar as it preserves at least one identity-defining invariant of the reality from which it is
derived. When no such invariant is preserved, the result is no longer an abstraction but an independent
construction."

How it is read here (Fill, his to change):
- predicts well: the being's world-model residue, averaged lately (`res_recent`), is in the lowest tenth of its
  universe (BEST_SHARE) and at most RES_MAX;
- others take it up: it has reached (rubbed off on) at least REACH_MIN distinct beings (#131);
- what it abstracts: its own map of next acts (its specific gravity, G1);
- Condition 11: the map keeps at least one invariant of the reality it came from: the act its locale's general map
  holds most possible is also among the abstraction's own most possible acts (TOP_K). If not, it is an
  independent construction.

It only reads each being's own state and its own locale's map: nothing global is added. It steers nothing yet.
"""

from __future__ import annotations

from typing import Dict, List

import numpy as np

from . import gravity

RES_MAX = 0.1  # Fill
BEST_SHARE = 0.1  # Fill: the best-predicting tenth of the universe
REACH_MIN = 5  # Fill
TOP_K = 2  # Fill


def candidates(sim) -> List[int]:
    res = getattr(sim, "res_recent", None)
    reach = getattr(sim, "reach", None)
    if res is None or reach is None:
        return []
    alive = np.flatnonzero(sim.alive & (sim.age >= sim.cfg.stage_len))
    if len(alive) < 10:
        return []
    cut = min(RES_MAX, float(np.quantile(res[alive], BEST_SHARE)))
    return [int(i) for i in alive if float(res[i]) <= cut and int(reach[i]) >= REACH_MIN]


def condition_11(own_map: np.ndarray, locale_map: np.ndarray, top_k: int = TOP_K) -> bool:
    """N19 Condition 11, read for an abstraction: it keeps the locale's most possible act among its own top acts."""
    if locale_map is None or own_map is None or not np.any(locale_map):
        return False
    return int(np.argmax(locale_map)) in set(np.argsort(own_map)[::-1][:top_k].tolist())


def find(sim) -> List[Dict]:
    """Every being that abstracts now, with what it abstracted and whether it passes Condition 11."""
    ids = candidates(sim)
    if not ids:
        return []
    maps = gravity.general_maps(sim, gravity.strengths(sim))
    out = []
    for i in ids:
        own = np.asarray(sim.last_pi[i], dtype=float)
        loc = maps.get(gravity.locale_of(sim, i))
        kept = condition_11(own, loc)
        out.append({"uid": int(sim.uid[i]), "residue": round(float(sim.res_recent[i]), 4), "reach": int(sim.reach[i]),
                    "map": [round(float(v), 3) for v in own], "condition_11": kept,
                    "kind": "abstraction" if kept else "independent construction"})
    return out


def report(sim) -> Dict:
    rows = find(sim)
    return {"abstractions": sum(r["condition_11"] for r in rows),
            "independent_constructions": sum(not r["condition_11"] for r in rows)}
