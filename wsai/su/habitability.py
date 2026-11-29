"""v0.9, E1: can a universe feed the beings in it?

The v0.8 finding (docs/results_emergence_v0.8.md): beings died at about 400 ticks, of hunger, not age.
The Codex lessons gave the rule for one being: it lives only if it takes in more than it spends
(m < b·a, habitability H = b·a / m above 1). In a running world those quantities are not fixed numbers,
so this report measures them from the world's own log (Model, not Held):

    H = energy eaten / energy spent, over the last `window` ticks

v0.9.1 (review of pull request 3): "spent" now counts every cost a being pays: living, learning, moving
and singing, and also condensing (energy_cost) and giving birth (cost_birth). The v0.9 figure, living
costs only, is kept as H_living.

H above 1: the living, taken together, eat more than living costs them, so they can persist.
H at or below 1: the world starves its people however many are born, and the realm is flagged.

It reads one world's own log and its own beings only (no cross-agency read) and changes nothing.
"""

from __future__ import annotations

from typing import Dict, Optional

import numpy as np


def report(sim, window: int = 1000) -> Dict:
    log = sim.log
    spent_log = log.get("spent") or []
    w = min(window, len(spent_log))
    food = float(np.sum(log["food_in"][-w:])) if w else 0.0
    living = float(np.sum(spent_log[-w:])) if w else 0.0
    other = sum(float(np.sum((log.get(k) or [])[-w:])) for k in ("spent_refine", "spent_birth")) if w else 0.0
    spent = living + other
    H: Optional[float] = (food / spent) if spent > 0 else None
    H_living: Optional[float] = (food / living) if living > 0 else None
    since = sim.tick - w
    lives = [l for l in sim.lives if l["died"] > since and l["cause"] in ("hunger", "age")]
    hunger = sum(1 for l in lives if l["cause"] == "hunger")
    alive = np.flatnonzero(sim.alive)
    up = getattr(sim, "upkeep", None)
    bf = getattr(sim, "bite_f", None)
    return {
        "ticks": w,
        "H": None if H is None else round(H, 3),
        "H_living": None if H_living is None else round(H_living, 3),
        "feeds_its_people": None if H is None else H > 1.0,
        "deaths": len(lives),
        "hunger_share": round(hunger / len(lives), 3) if lives else None,
        "mean_age_at_death": round(float(np.mean([l["age"] for l in lives])), 1) if lives else None,
        "living": int(len(alive)),
        "mean_upkeep": round(float(up[alive].mean()), 3) if up is not None and len(alive) else None,
        "mean_bite": round(float(bf[alive].mean()), 3) if bf is not None and len(alive) else None,
    }


def all_realms(su, window: int = 1000) -> Dict[str, Dict]:
    return {uid: report(u.sim, window) for uid, u in su.universes.items()}
