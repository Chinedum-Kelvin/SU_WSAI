"""Kernel types: ticks, seeds, fields, localities, the mu cell and the parameter island.

Port of `kernel/src/types.rs` (v0.2 in both builds). Equality and hashing of a
Locality compare the exact bit pattern of each coordinate, as in the Rust fix, so
0.0 and -0.0 are different places and `==` always agrees with `hash`.
"""

from __future__ import annotations

import struct
import uuid
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Optional, Tuple

Tick = int
Seed = int

U64 = (1 << 64) - 1


class FieldTarget(Enum):
    Energetic = 1
    Circulatory = 2
    Informational = 3
    Affective = 4

    @property
    def tag(self) -> int:
        return self.value


def _bits(x: float) -> int:
    return struct.unpack("<Q", struct.pack("<d", x))[0]


@dataclass(frozen=True, eq=False)
class Locality:
    region: str
    coordinates: Optional[Tuple[float, float, float]] = None

    def _key(self):
        c = None if self.coordinates is None else tuple(_bits(v) for v in self.coordinates)
        return (self.region, c)

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Locality) and self._key() == other._key()

    def __hash__(self) -> int:
        return hash(self._key())


@dataclass(frozen=True)
class MuCell:
    """Identity invariant cell. Immutable; replaced only on condensation."""

    id: uuid.UUID
    density: float
    last_condensation_tick: int

    def with_condensation(self, delta: float, tick: Tick) -> "MuCell":
        return MuCell(self.id, self.density + delta, tick)


@dataclass
class ParameterIsland:
    id: uuid.UUID
    version: int
    payload: Any = field(default_factory=dict)


class Fnv1a64:
    """The kernel's own seed hash (same arithmetic as the Rust version)."""

    OFFSET = 0xCBF29CE484222325
    PRIME = 0x100000001B3

    def __init__(self) -> None:
        self.h = self.OFFSET

    def update_bytes(self, b: bytes) -> None:
        h = self.h
        for x in b:
            h = (h * self.PRIME + x + 1) & U64
        self.h = h

    def update_u64(self, v: int) -> None:
        self.update_bytes((v & U64).to_bytes(8, "little"))

    def update_u8(self, v: int) -> None:
        self.update_bytes(bytes([v]))

    def finish(self) -> int:
        return self.h


def derive_agency_seed(agency_seed: Seed, tick: Tick) -> int:
    h = Fnv1a64()
    h.update_u64(agency_seed)
    h.update_u64(tick)
    return h.finish()


def derive_field_seed(kernel_seed: Seed, tick: Tick, locality: Locality, target: FieldTarget) -> int:
    h = Fnv1a64()
    h.update_u64(kernel_seed)
    h.update_u64(tick)
    h.update_bytes(locality.region.encode())
    if locality.coordinates is not None:
        for c in locality.coordinates:
            h.update_bytes(struct.pack("<d", c))
    h.update_u8(target.tag)
    return h.finish()
