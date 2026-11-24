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


def longevity(sim: Simulation, burn: int) -> float:
    """Mean age at death of lives that began after the burn-in and have ended."""
    ages = [l["age"] for l in sim.lives if l["born"] >= burn]
    return float(np.mean(ages)) if ages else 0.0


def condensation_rate(sim: Simulation, burn: int) -> float:
    """Condensations per 100 ticks of life, for lives begun after the burn-in."""
    rows = [l for l in sim.lives if l["born"] >= burn and l["age"] > 0]
    rows += [l for l in sim.living() if sim.tick - l["age"] >= burn and l["age"] > 0]
    ticks = sum(l["age"] for l in rows)
    return float(100 * sum(l["condensations"] for l in rows) / ticks) if ticks else 0.0


def dark_harm(sim: Simulation, burn: int) -> float:
    """v0.8: harm taken per living being per tick in the dark seasons after the burn-in."""
    good = np.array(sim.log["b_good"][burn:], dtype=bool)
    harm = np.array(sim.log["harm"][burn:], dtype=float)
    pop = np.array(sim.log["pop"][burn:], dtype=float)
    dark = ~good & (pop > 0)
    return float((harm[dark] / pop[dark]).mean()) if dark.any() else 0.0


def summary(sim: Simulation, burn: int) -> Dict[str, float]:
    lives = sim.lives + sim.living()
    late = [l for l in sim.lives[-200:]] or lives
    gates = {g.name: float(sim.gate_opened.get(g.name, -1)) for g in sim.cfg.gates}
    return {
        "season_tracking": season_tracking(sim, burn),
        "carrying": carrying(sim, burn),
        "longevity": longevity(sim, burn),
        "dark_harm": dark_harm(sim, burn),
        "harvest": harvest(sim, burn),
        "exploration": exploration(sim, burn),
        "condensation_rate": condensation_rate(sim, burn),
        "sense_action_bits": sense_action_information(sim),
        "natives_tick": float(sim.natives_born_tick if sim.natives_born_tick is not None else -1),
        "world_condensations": float(sim.world_condensations),
        "machine_born": float(sum(sim.log["machine_born"])),
        "matter": float(sum(sim.log["matter"])),
        "max_generation": float(max([l["generation"] for l in lives] + [0])),
        "births": float(sum(sim.log["births"])),
        "evolved_lr": float(np.mean([l["lr"] for l in late])) if late else math.nan,
        **{f"gate_{k.replace(' ', '_')}": v for k, v in gates.items()},
    }
