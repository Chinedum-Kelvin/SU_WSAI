"""Agencies are local and opaque; they only emit FieldDelta values (port of agency.rs)."""

from __future__ import annotations

import random
from typing import List, Protocol, Sequence, Tuple

from .field import FieldDelta
from .types import FieldTarget, Locality, Seed, Tick, derive_agency_seed


class Agency(Protocol):
    def id(self) -> str: ...

    def seed(self) -> Seed: ...

    def step(
        self, tick: Tick, locality: Locality, fields_snapshot: Sequence[Tuple[FieldTarget, List[float]]]
    ) -> List[FieldDelta]: ...


def rng_for_tick(seed: Seed, tick: Tick) -> random.Random:
    return random.Random(derive_agency_seed(seed, tick))


class ReactiveAgency:
    """Minimal example: pulls the Energetic field gently back toward zero."""

    def __init__(self, seed: Seed, energy_cap: float):
        self._seed, self.energy_cap = seed, energy_cap

    def id(self) -> str:
        return "reactive"

    def seed(self) -> Seed:
        return self._seed

    def step(self, tick, locality, fields_snapshot):
        jitter = (rng_for_tick(self._seed, tick).random() - 0.5) * 0.01
        cap = self.energy_cap
        return [
            FieldDelta(name, [min(max(-0.05 * v, -cap), cap) + jitter for v in values])
            for name, values in fields_snapshot
            if name == FieldTarget.Energetic
        ]
