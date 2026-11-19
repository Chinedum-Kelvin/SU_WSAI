"""Fields, deltas, perturbations and expressions (ports of field.rs, perturbation.rs, expression.rs)."""

from __future__ import annotations

import random
import uuid
from dataclasses import dataclass, field
from typing import List, Sequence

from .types import FieldTarget, Locality, Seed, Tick, derive_field_seed


@dataclass
class FieldDelta:
    name: FieldTarget
    contribution: List[float]


@dataclass
class FieldIntegrator:
    name: FieldTarget
    value: List[float]
    lower: float
    upper: float
    decay: float
    noise_scale: float = 0.0

    def integrate(self, deltas: Sequence[FieldDelta], tick: Tick, kernel_seed: Seed, locality: Locality) -> None:
        acc = [0.0] * len(self.value)
        for d in deltas:
            if d.name == self.name:
                for i, v in enumerate(d.contribution):
                    if i < len(acc):  # missing components are ignored, as in v0.1 (decision D1)
                        acc[i] += v
        rng = random.Random(derive_field_seed(kernel_seed, tick, locality, self.name))
        for i, slot in enumerate(self.value):
            nxt = slot * (1.0 - self.decay) + acc[i]
            if self.noise_scale != 0.0:
                nxt += self.noise_scale * (rng.random() - 0.5)
            self.value[i] = min(max(nxt, self.lower), self.upper)


@dataclass(frozen=True)
class Perturbation:
    """All external inputs are perturbations; no imperative commands."""

    source: uuid.UUID
    timestamp: Tick
    magnitude: float
    locality: Locality
    uncertainty: float
    field: FieldTarget


@dataclass(frozen=True)
class Observable:
    key: str
    value: float
    locality: Locality


@dataclass(frozen=True)
class Expression:
    """Expressions are derived observables suitable for rendering only."""

    timestamp: Tick
    affected: tuple
    observables: tuple
    residual_uncertainty: float

    def get(self, key: str) -> float | None:
        for o in self.observables:
            if o.key == key:
                return o.value
        return None
