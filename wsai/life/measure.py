"""What emergence is measured by. Each measure reads only the world's own history."""

from __future__ import annotations

import math
from typing import Dict

import numpy as np

from .life import Simulation


def season_tracking(sim: Simulation, burn: int) -> float:
    """Share of meals taken from B in good seasons minus the share in bad seasons.
    0 means the population eats the same whatever the season; higher means it tracks the world."""
    good = np.array(sim.log["b_good"][burn:])
    eb = np.array(sim.log["eat_b"][burn:])
    ea = np.array(sim.log["eat_a"][burn:])
    def share(mask):
        tot = (eb[mask] + ea[mask]).sum()
        return eb[mask].sum() / tot if tot else 0.0
    return float(share(good) - share(~good))


def exploration(sim: Simulation, burn: int) -> float:
    """Distinct cells visited per 100 ticks of life, for lives begun after the burn-in."""
    rows = [l for l in sim.lives if l["born"] >= burn and l["age"] > 20]
    rows += [l for l in sim.living() if sim.tick - l["age"] >= burn and l["age"] > 20]
    if not rows:
        return 0.0
    return float(np.mean([100 * l["visited"] / l["age"] for l in rows]))


def harvest(sim: Simulation, burn: int) -> float:
    """Net food energy (eaten minus harm) per entity per tick."""
    agent_ticks = sum(sim.log["pop"][burn:])
    net = sum(sim.log["food_in"][burn:]) - sum(sim.log["harm"][burn:])
    return float(net / agent_ticks) if agent_ticks else 0.0


def carrying(sim: Simulation, burn: int) -> float:
    """Mean number of living entities: how many lives the world sustains."""
    return float(np.mean(sim.log["pop"][burn:]))


def sense_action_information(sim: Simulation) -> float:
    """Mutual information (bits) between what an entity senses and what it does.
    0 means behaviour ignores the world; higher means behaviour is shaped by it."""
    c = sim.sa_counts.astype(float)
    n = c.sum()
    if n == 0:
        return 0.0
    p = c / n
    ps, pa = p.sum(1, keepdims=True), p.sum(0, keepdims=True)
    nz = p > 0
    return float((p[nz] * np.log2(p[nz] / (ps @ pa)[nz])).sum())


def summary(sim: Simulation, burn: int) -> Dict[str, float]:
    lives = sim.lives + sim.living()
    late = [l for l in sim.lives[-200:]] or lives
    return {
        "season_tracking": season_tracking(sim, burn),
        "exploration": exploration(sim, burn),
        "harvest": harvest(sim, burn),
        "carrying": carrying(sim, burn),
        "sense_action_bits": sense_action_information(sim),
        "immigrants": float(sum(sim.log["immigrants"])),
        "max_generation": float(max([l["generation"] for l in lives] + [0])),
        "births": float(sum(sim.log["births"])),
        "evolved_lr": float(np.mean([l["lr"] for l in late])) if late else math.nan,
        "evolved_curiosity": float(np.mean([l["curiosity"] for l in late])) if late else math.nan,
        "surprise_first_500": float(np.mean(sim.log["surprise"][:500])),
        "surprise_last_500": float(np.mean(sim.log["surprise"][-500:])),
    }
