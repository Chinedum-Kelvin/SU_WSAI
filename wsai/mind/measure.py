"""mu (identity density) and the three regimes. Ports of mu.rs and regime.rs.

    mu = fidelity x rootedness x reach

fidelity   = share of stored SIDs for which every invariant of C still holds
rootedness = share of stored SIDs joined to the core (by links or as parts)
reach      = number of distinct source references covered

Limexvarion  fragile:   mu is growing but C is not yet stable across the whole store
Limnion      threshold: growth has stalled against the system's limit; time to restructure
Liminvarion  invariant: C holds everywhere, the store is rooted in the core, growth continues
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from enum import Enum
from typing import List

from .constraint import Invariant, Store


@dataclass(frozen=True)
class Mu:
    fidelity: float
    rootedness: float
    reach: int
    value: float


def measure(store: Store, invariants: List[Invariant]) -> Mu:
    n = len(store)
    if n == 0:
        return Mu(1.0, 0.0, 0, 0.0)
    faithful = sum(1 for s in store.values() if all(i.holds_for(s, store) for i in invariants))
    fidelity = faithful / n
    parents: dict[str, list[str]] = {}
    for p in store.values():
        for c in p.children:
            parents.setdefault(c, []).append(p.id)
    seen, queue = set(), deque(s.id for s in store.values() if s.core)
    while queue:
        i = queue.popleft()
        if i in seen:
            continue
        seen.add(i)
        s = store.get(i)
        if s is not None:
            queue.extend(s.links)
            queue.extend(s.children)
            queue.extend(parents.get(i, []))
    rootedness = len(seen) / n
    reach = len({r for s in store.values() for r in s.refs()})
    return Mu(fidelity, rootedness, reach, fidelity * rootedness * reach)


class Regime(Enum):
    Limexvarion = "Limexvarion (fragile)"
    Limnion = "Limnion (threshold)"
    Liminvarion = "Liminvarion (invariant)"

    def __str__(self) -> str:
        return self.value


@dataclass(frozen=True)
class Reading:
    regime: Regime
    fell: bool  # true mu never falls; a fall means the measure is wrong or cessation is near
    at_limit: bool


STALL = 0.02  # growth below this fraction per cycle counts as stalled


def read(history: List[Mu], blocked_this_cycle: bool) -> Reading:
    fell = len(history) >= 2 and history[-1].value + 1e-9 < history[-2].value
    stalled = (
        len(history) >= 2 and history[-2].value > 0.0
        and (history[-1].value - history[-2].value) / history[-2].value < STALL
    )
    last = history[-1] if history else None
    stable = last is not None and last.fidelity >= 1.0 and last.rootedness >= 0.8
    if fell:
        regime = Regime.Limexvarion
    elif blocked_this_cycle or (stalled and len(history) > 2):
        regime = Regime.Limnion
    elif stable:
        regime = Regime.Liminvarion
    else:
        regime = Regime.Limexvarion
    return Reading(regime, fell, blocked_this_cycle)
