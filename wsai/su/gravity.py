"""v0.9, E4 (G1 and S3), measured only: specific and general gravity, and the strength behind them.

The owner's words (phone #401, 3 October 2024): "Specific gravity: this is the force protocol derived from
the total expression, of the will, consciousness, and DNA of a particular individual." "General gravity:
this is the force protocol derived from the conglomeration of the present wills, consciousness, DNAs within
the universe." And (29 November 2026): "The idea behind the gravity (specific and general) from my notes is
to map all the possibilities that can exist for an entity/system."

His choices, 29 November 2026 (codex/Codex_Training_Ledger.md): G1 and G2; strength S3 with the power-law
curve; "in one accord" means both alike values and a history of exchange; beings not in one accord simply
add; Authority, Wealth and Power read from his phone note #131.

What this module does (Fill: the numbers marked FILL are generated and the owner may change them):

- A being's **specific map** is its policy: how possible each of its eight next acts is for it
  (Simulation.last_pi, written by the step it already takes; nothing new is drawn).
- Its **instruments** (#131): AUTHORITY, "influence ... where you are": how many distinct beings it has
  rubbed off on (v0.9.1: each counted once), against the most in its world; WEALTH, "control ... with what/who you have": its energy against its
  capacity; POWER, "access, expertise by ... what/who you are": its identity mu against the highest in its
  world. Each is from 0 to 1.
- **S1**, its intimacy: Authority x Wealth x Power (any one missing makes it 0).
- **Accord** (N53 "One mind, one heart"; N48 "intimacy, depth of loyalty, and length of faithful
  service"): two beings in the same locale are in one accord when their hearts (taste weights) are alike
  and they have exchanged at least BOND_MIN times. Accord groups are the joined-up sets of such pairs.
- **S3**: a group of m beings in one accord has strength (S1_1 + ... + S1_m) x m^(k - 1), with
  k = log2(10), the power-law curve he chose: two fully intimate members give 10 where adding gives 2.
  Beings not in one accord are a mass (N53 "mess of quantity"): their strengths only add.
  Each member's share of its group's strength follows what it brings (Photo 22: "Your share of control
  comes from how much you contribute").
- A locale's **general map** is the strength-weighted average of its beings' specific maps, so a strong
  being weighs more (G1, Lesson 9).

This module measures and reports. Steering is the four-force tick (v0.9.1, Part D, wsai/life/forces.py),
on in the SU's worlds only, with its own pre-registration. Everything is read inside one world.
"""

from __future__ import annotations

import math
from typing import Dict, List

import numpy as np

ACTS = ("stay", "north", "east", "south", "west", "eat gold", "eat glimmer", "sing")
K = math.log(10) / math.log(2)  # the power-law curve: 2 ** K = 10
HEART_TOL = 0.1  # FILL: hearts closer than this (distance between taste weights) are alike
BOND_MIN = 3  # FILL: exchanges a pair needs before it counts as faithful
LOCALE = 8  # FILL: a locale is an 8 x 8 block of cells


def instruments(sim) -> Dict[int, Dict[str, float]]:
    alive = [int(i) for i in np.flatnonzero(sim.alive)]
    if not alive:
        return {}
    reach = getattr(sim, "reach", None)  # v0.9.1: distinct beings reached, each counted once (#131)
    if reach is not None:
        influence = {i: float(reach[i]) for i in alive}
    else:
        influence = {i: float(getattr(sim, "gave", np.zeros(len(sim.alive)))[i] + sim.taught[i]) for i in alive}
    top_inf = max(influence.values())
    top_mu = max(float(sim.mu[i]) for i in alive)
    out = {}
    for i in alive:
        a = influence[i] / top_inf if top_inf > 0 else 0.0
        cap = float(sim.capacity_e[i])
        w = float(np.clip(sim.energy[i] / cap, 0.0, 1.0)) if cap > 0 else 0.0
        p = float(sim.mu[i]) / top_mu if top_mu > 0 else 0.0
        out[i] = {"authority": a, "wealth": w, "power": p, "S1": a * w * p}
    return out


def _near(sim, i: int, j: int, radius: int) -> bool:
    c = sim.cfg
    dx = abs(int(sim.px[i]) - int(sim.px[j])); dx = min(dx, c.width - dx)
    dy = abs(int(sim.py[i]) - int(sim.py[j])); dy = min(dy, c.height - dy)
    return max(dx, dy) <= radius


def accord_groups(sim) -> List[List[int]]:
    """Joined-up sets of beings in one accord: alike hearts, a history of exchange, and near each other."""
    alive = [int(i) for i in np.flatnonzero(sim.alive)]
    bonds = getattr(sim, "bonds", None)
    parent = {i: i for i in alive}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    if bonds is not None:
        by_uid = {int(sim.uid[i]): i for i in alive}
        for i in alive:
            for uj, n in bonds[i].items():
                j = by_uid.get(uj)
                if j is None or j <= i or n < BOND_MIN:
                    continue
                if np.linalg.norm(sim.taste[i] - sim.taste[j]) <= HEART_TOL and _near(sim, i, j, sim.cfg.imitation_radius):
                    parent[find(i)] = find(j)
    groups: Dict[int, List[int]] = {}
    for i in alive:
        groups.setdefault(find(i), []).append(i)
    return sorted(groups.values(), key=len, reverse=True)


def group_strength(s1: List[float]) -> float:
    """S3: the sum of what the members bring, times m^(k - 1). One being alone: just its own S1."""
    m = len(s1)
    return float(sum(s1)) * (m ** (K - 1) if m > 1 else 1.0)


def strengths(sim) -> Dict[int, float]:
    """Each living being's strength S: its share of its accord group's S3 strength (alone: its S1)."""
    inst = instruments(sim)
    out = {}
    for g in accord_groups(sim):
        s1 = [inst[i]["S1"] for i in g]
        total = sum(s1)
        S = group_strength(s1)
        for i, v in zip(g, s1):
            out[i] = S * v / total if total > 0 else 0.0
    return out


def locale_of(sim, i: int) -> tuple:
    """The locale a being's map was drawn in (v0.9.1: stored with the map, since it may move after)."""
    x = getattr(sim, "pi_x", sim.px)
    y = getattr(sim, "pi_y", sim.py)
    return int(x[i]) // LOCALE, int(y[i]) // LOCALE


def general_maps(sim, S: Dict[int, float], floor: float = 0.0) -> Dict[tuple, np.ndarray]:
    """Each locale's general map: the strength-weighted average of its beings' specific maps (G1).
    `floor` is added to every strength (the four-force tick counts each being at least a little)."""
    pi = getattr(sim, "last_pi", None)
    acc: Dict[tuple, list] = {}
    if pi is None:
        return {}
    for i, s in S.items():
        acc.setdefault(locale_of(sim, i), []).append((s + floor, pi[i]))
    out = {}
    for key, items in acc.items():
        tot = sum(s for s, _ in items)
        if tot > 0:
            out[key] = sum(s * p for s, p in items) / tot
    return out


def report(sim) -> Dict:
    inst = instruments(sim)
    if not inst:
        return {"living": 0}
    groups = accord_groups(sim)
    S = strengths(sim)
    maps = general_maps(sim, S)
    total = sum(S.values())
    biggest = groups[0] if groups else []
    pi = getattr(sim, "last_pi", None)
    align = []
    if pi is not None:
        for i in S:
            key = locale_of(sim, i)
            if key in maps and pi[i].sum() > 0:
                align.append(1.0 - 0.5 * float(np.abs(pi[i] - maps[key]).sum()))  # overlap of the two maps
    strongest = max(S, key=S.get) if S else None
    return {
        "living": len(inst),
        "mean_S1": round(float(np.mean([v["S1"] for v in inst.values()])), 4),
        "accord_groups": sum(1 for g in groups if len(g) > 1),
        "largest_group": len(biggest),
        "largest_group_share": round(sum(S[i] for i in biggest) / total, 3) if total > 0 else None,
        "strongest_S": round(S[strongest], 4) if strongest is not None else None,
        "locales_with_a_map": len(maps),
        "mean_alignment": round(float(np.mean(align)), 3) if align else None,
        "general_map_peaks": sorted({ACTS[int(np.argmax(m))] for m in maps.values()}),
    }


def beings(sim) -> List[Dict]:
    """v0.9.1: the gravity listing for each living being (review of pull request 3)."""
    inst = instruments(sim)
    if not inst:
        return []
    S = strengths(sim)
    size = {i: len(g) for g in accord_groups(sim) for i in g}
    maps = general_maps(sim, S)
    pi = getattr(sim, "last_pi", None)
    out = []
    for i in sorted(inst, key=lambda j: -S.get(j, 0.0)):
        key = locale_of(sim, i)
        align = None
        if pi is not None and key in maps and pi[i].sum() > 0:
            align = round(1.0 - 0.5 * float(np.abs(pi[i] - maps[key]).sum()), 3)
        out.append({"uid": int(sim.uid[i]), "locale": list(key),
                    **{k: round(v, 4) for k, v in inst[i].items()},
                    "S": round(S.get(i, 0.0), 4), "group": size.get(i, 1), "alignment": align,
                    "pull": round(float(sim.ff_pull_i[i]), 3) if hasattr(sim, "ff_pull_i") else None,
                    "repel": round(float(sim.ff_repel_i[i]), 3) if hasattr(sim, "ff_repel_i") else None})
    return out


def all_realms(su) -> Dict[str, Dict]:
    return {uid: report(u.sim) for uid, u in su.universes.items()}
