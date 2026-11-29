"""v0.9.1, Part D: the four-force tick (decision 9 (b), the owner's calls of 29 November 2026).

His notes (N73): "Weak - Process delimiter ← timer"; "Strong - State fixer"; "EMF - Process initiator";
"Gravity - Process moderator and State acceptor". N109: "The rate of interaction is determined by the
volume of EMF in the matter (↑ volume EMF, ↑ frequency interaction)", and "The manner and type of possible
interaction, is defined in the gravity (specific, general)". N110: the strong force "keeps the matter
stabilized (fixed) in a particular possibility (state)". His words (29 November 2026): "an entity's state
each instance/iteration is fixed by the strong, to start another instance/iteration is made possible by
the EMF, the Weak describes all the rate of the process, and all these processes are working under the
Gravity". He placed the four forces on the three phases (B9), chose gravity as the map (G1, G2), a pull
that follows his dominance rule on both sides (B6, N72), a refused act that repeats the last one,
flattening read from condensation, inside a group and outside it (B13), and, after a pilot run, the weak
force as the rate of a being's interaction with other beings (N109 "frequency interaction with other
matter"), not a gate on its own acts.

One tick for a being, in his order (Fill, as built; the numbers are realm laws in LifeConfig, ff_*):

1. **EMF, the initiator (creative phase).** The being proposes an act from its own map (its policy:
   specific gravity), as every being already does.
2. **Weak, the rate (consumptive phase).** How often the being interacts with other beings: when it feeds
   well and others near it could learn from it (the exchange, N51), the exchange happens with a chance
   equal to the energy it holds against its capacity, its "volume of EMF", never below `ff_weak_floor`
   (Simulation._exchange). Its own acts are not gated. A pilot run (seed 300) with the weak force gating
   every act starved the beings (mean age at death 229 ticks against 444); the owner then chose this
   reading (29 November 2026).
3. **Gravity, moderator and acceptor.** The proposal is accepted with chance min(1, m(a) / p(a)), where p is
   the being's own map and m = (1 - g) p + g G, G its locale's general map and g = ff_pull x its pull.
   A being its locale repels has every move accepted and every other act damped, so it tends to leave.
4. **Strong, the state fixer (configurative phase).** An accepted act is done and fixed as the being's
   state. A refused one is not done: the being repeats its last act (N110).

Every act pays its own cost as before, so nothing here creates or destroys energy; the ledger is checked
on every tick as always.

**Dominance (B6, N72, both sides; Fill reading of the recorded rule).** For each being, against the other
beings of its locale (8 x 8 cells):

- Energy: r = (its strength S + e) / (their mean S + e), compared in orders of ten at `ff_energy_orders`
  (two): below two orders (log10 r < 2 - band) it is assimilated (fully pulled); at two orders (within
  half an order) the locale conforms to it (not pulled); above it is repelled. This is the rule as
  recorded with his answer "when energy is greater it is repelled; when energy is equal it conforms".
- Information: how well its world model predicts (1 / recent residue) against its locale's mean, at
  `ff_info_orders` (one): more than an order below, it is repelled; within an order, assimilated; more
  than an order ahead, the locale conforms to it.
- The two are joined in one rule: information carries `ff_info_weight` (B6: "information only", 10%),
  energy the rest.

**Flattening (B13).** An accord group's strength is its S3 (the power-law curve) unless its progress has
stalled, read inside the group (its members condense less than `ff_stall_internal` times the realm's
rate) or outside it (the other beings of its locale condense slower than `ff_stall_external` times the
realm's rate). A stalled group is a mass again: each member counts only its own S1.

**Maps.** Every `ff_refresh` ticks each locale's general map is refreshed: the strength-weighted average of
its beings' maps, each being counting at least e = STRENGTH_FLOOR (Fill), so a locale whose beings are
all weak still has a map. Each map is held by its locale; nothing is shared across worlds.
"""

from __future__ import annotations

import math
from typing import Dict, Tuple

import numpy as np

STRENGTH_FLOOR = 0.01  # FILL: the least a living being counts for in its locale's map and its strength
INFO_FLOOR = 0.01  # FILL: added to residue before taking 1 / residue (a perfect model is not infinite)
MOVE_ACTS = (1, 2, 3, 4)  # north, east, south, west


def _locale(sim, i: int) -> Tuple[int, int]:
    from ..su.gravity import LOCALE

    return int(sim.pi_x[i]) // LOCALE, int(sim.pi_y[i]) // LOCALE


def strengths(sim) -> Tuple[Dict[int, float], Dict[int, float], int]:
    """Each living being's strength S (its share of its accord group's S3, or its S1 if the group is
    flattened, B13) and its S1. Also how many groups are flattened now."""
    from ..su import gravity

    c = sim.cfg
    inst = gravity.instruments(sim)
    alive = list(inst)
    if not alive:
        return {}, {}, 0
    realm = float(np.mean([sim.cond_recent[i] for i in alive]))
    loc = {i: _locale(sim, i) for i in alive}
    in_loc: Dict[tuple, list] = {}
    for i in alive:
        in_loc.setdefault(loc[i], []).append(i)
    S: Dict[int, float] = {}
    flat = 0
    for g in gravity.accord_groups(sim):
        s1 = [inst[i]["S1"] for i in g]
        if len(g) > 1:
            inside = float(np.mean([sim.cond_recent[i] for i in g]))
            keys = [loc[i] for i in g]
            home = max(set(keys), key=keys.count)
            members = set(g)
            others = [i for i in in_loc[home] if i not in members]
            outside = float(np.mean([sim.cond_recent[i] for i in others])) if others else None
            stalled = inside < c.ff_stall_internal * realm or (outside is not None and outside < c.ff_stall_external * realm)
            if stalled:
                flat += 1
                for i, v in zip(g, s1):
                    S[i] = v
                continue
        total = sum(s1)
        G = gravity.group_strength(s1)
        for i, v in zip(g, s1):
            S[i] = G * v / total if total > 0 else 0.0
    return S, {i: inst[i]["S1"] for i in alive}, flat


def _band(log_r: float, at: float, band: float) -> str:
    if log_r < at - band:
        return "below"
    if log_r <= at + band:
        return "at"
    return "above"


def refresh(sim) -> None:
    """Refresh every locale's general map and every being's pull and push (dominance, flattening)."""
    c = sim.cfg
    sim.cond_recent *= math.exp(-c.ff_refresh / (3.0 * max(c.stage_len, 1)))  # fades over about 3 stages
    S, _, flat = strengths(sim)
    sim.ff_flattened = flat
    by_loc: Dict[tuple, list] = {}
    for i in S:
        by_loc.setdefault(_locale(sim, i), []).append(i)
    maps: Dict[tuple, np.ndarray] = {}
    sim.ff_pull_i[:] = 0.0
    sim.ff_repel_i[:] = 0.0
    wI = c.ff_info_weight
    for key, members in by_loc.items():
        w = np.array([S[i] + STRENGTH_FLOOR for i in members])
        P = np.array([sim.last_pi[i] for i in members])
        maps[key] = (w[:, None] * P).sum(axis=0) / w.sum()
        if len(members) < 2:
            continue
        info = {i: 1.0 / (float(sim.res_recent[i]) + INFO_FLOOR) for i in members}
        for i in members:
            others = [j for j in members if j != i]
            rE = (S[i] + STRENGTH_FLOOR) / (float(np.mean([S[j] for j in others])) + STRENGTH_FLOOR)
            rI = info[i] / float(np.mean([info[j] for j in others]))
            e = _band(math.log10(rE), c.ff_energy_orders, c.ff_band)
            pull_e, repel_e = {"below": (1.0, 0.0), "at": (0.0, 0.0), "above": (0.0, 1.0)}[e]
            li = math.log10(rI)
            if li < -c.ff_info_orders:
                pull_i, repel_i = 0.0, 1.0  # an order behind: repelled
            elif li <= c.ff_info_orders:
                pull_i, repel_i = 1.0, 0.0  # within an order: assimilated
            else:
                pull_i, repel_i = 0.0, 0.0  # an order ahead: the locale conforms to it
            sim.ff_pull_i[i] = (1.0 - wI) * pull_e + wI * pull_i
            sim.ff_repel_i[i] = (1.0 - wI) * repel_e + wI * repel_i
    sim.ff_maps = maps


def tick(sim, idx: np.ndarray, pi: np.ndarray, proposed: np.ndarray, residue: np.ndarray) -> np.ndarray:
    """The four forces for every living being this tick: returns the acts that are done."""
    c = sim.cfg
    sim.res_recent[idx] = 0.9 * sim.res_recent[idx] + 0.1 * residue
    if sim.tick % c.ff_refresh == 0 or not sim.ff_maps:
        refresh(sim)
    n = len(idx)
    u = sim.rng.random(n)
    acts = proposed.copy()
    last = sim.last_act[idx]
    for k in range(n):
        i = int(idx[k])
        a = int(proposed[k])  # EMF: the being's own proposal
        acc = 1.0
        G = sim.ff_maps.get(_locale(sim, i))
        p = float(pi[k, a])
        if G is not None and p > 0:  # gravity: the map the proposal must pass
            g = min(1.0, max(0.0, c.ff_pull * float(sim.ff_pull_i[i])))
            acc = min(1.0, ((1.0 - g) * p + g * float(G[a])) / p)
        rp = float(sim.ff_repel_i[i])
        if rp > 0:
            acc = 1.0 if a in MOVE_ACTS else acc * (1.0 - rp)
        if u[k] >= acc:
            acts[k] = last[k]  # strong: refused, the being stays in its last state
    return acts


def weak_rate(sim, i: int) -> float:
    """The weak force: how often being i interacts with others, set by its volume of EMF (N109)."""
    cap = float(sim.capacity_e[i])
    return float(np.clip(sim.energy[i] / cap if cap > 0 else 0.0, sim.cfg.ff_weak_floor, 1.0))


def report(sim) -> Dict:
    """What the four-force tick is doing in one world (read only)."""
    alive = np.flatnonzero(sim.alive)
    if not len(alive) or not getattr(sim.cfg, "four_force", False):
        return {"on": bool(getattr(sim.cfg, "four_force", False)), "living": int(len(alive))}
    return {
        "on": True, "living": int(len(alive)), "locales_with_a_map": len(sim.ff_maps),
        "mean_pull": round(float(sim.ff_pull_i[alive].mean()), 3),
        "repelled": int((sim.ff_repel_i[alive] > 0.5).sum()),
        "flattened_groups": int(sim.ff_flattened),
    }
