"""The doctrine guard. Port of doctrine_guard.rs, merged from both v0.2 reviews.

Internal faults fail closed by raising DoctrineViolation (the Rust `panic!`).
External input (perturbations, config files) is filtered and reported, never fatal.
"""

from __future__ import annotations

import math
from enum import Enum
from typing import Optional, Sequence

from .field import Expression, FieldDelta, FieldIntegrator, Perturbation
from .types import Locality, MuCell, Tick


class DoctrineViolation(RuntimeError):
    def __init__(self, msg: str):
        super().__init__(f"Doctrine violation: {msg}")


def fail(msg: str):
    raise DoctrineViolation(msg)


def assert_mu_monotonic(prev: MuCell, nxt: MuCell) -> None:
    if prev.id != nxt.id:
        fail("mu id changed during condensation")
    if nxt.density < prev.density:
        fail("mu density decreased")


def assert_mu_unchanged(expected: MuCell, current: MuCell) -> None:
    if expected != current:
        fail("mu mutated outside condensation")


def assert_agency_deltas(deltas: Sequence[FieldDelta], fields: Sequence[FieldIntegrator]) -> None:
    for d in deltas:
        f = next((f for f in fields if f.name == d.name), None)
        if f is None:
            fail("delta emitted for unknown field")
        if f.upper <= f.lower:
            fail("field bounds invalid")
        if len(d.contribution) != len(f.value):
            fail("delta shape does not match field dimension")
        span = abs(f.upper - f.lower)
        for v in d.contribution:
            if not math.isfinite(v):
                fail("agency emitted non-finite delta")
            if abs(v) > span:
                fail("agency emitted unbounded delta")


def assert_expression(expr: Expression) -> None:
    if not math.isfinite(expr.residual_uncertainty):
        fail("expression residual uncertainty non-finite")
    for o in expr.observables:
        if not o.key.strip():
            fail("expression observable key empty")
        if not math.isfinite(o.value):
            fail("expression observable non-finite")


def check_thresholds_values(coherence_min, residue_max, energy_min, delta_mu) -> Optional[str]:
    for v in (coherence_min, residue_max, energy_min, delta_mu):
        if not isinstance(v, (int, float)) or isinstance(v, bool) or not math.isfinite(v):
            return "condensation threshold not finite"
        if v < 0.0:
            return "condensation threshold negative"
    return None


def assert_thresholds_values(*vals) -> None:
    msg = check_thresholds_values(*vals)
    if msg:
        fail(msg)


def assert_tick_advances(last: Optional[Tick], nxt: Tick) -> None:
    """Re-running or rewinding a tick would let one history condense twice."""
    if last is not None and nxt <= last:
        fail("tick did not advance")


def locality_is_valid(l: Locality) -> bool:
    if not l.region.strip():
        return False
    return l.coordinates is None or all(math.isfinite(v) for v in l.coordinates)


def assert_locality(l: Locality) -> None:
    if not locality_is_valid(l):
        fail("locality invalid (empty region or non-finite coordinates)")


class PerturbationRejection(Enum):
    NonFinite = "non-finite"
    NegativeUncertainty = "negative uncertainty"
    OtherLocality = "other locality"
    UnknownField = "unknown field"
    Unbounded = "unbounded"


def check_perturbation(
    p: Perturbation, locality: Locality, fields: Sequence[FieldIntegrator]
) -> Optional[PerturbationRejection]:
    """Accept only finite input, addressed here, for a field this node has, within its span."""
    if not (math.isfinite(p.magnitude) and math.isfinite(p.uncertainty)):
        return PerturbationRejection.NonFinite
    if p.uncertainty < 0.0:
        return PerturbationRejection.NegativeUncertainty
    if p.locality != locality:
        return PerturbationRejection.OtherLocality
    f = next((f for f in fields if f.name == p.field), None)
    if f is None:
        return PerturbationRejection.UnknownField
    if abs(p.magnitude) > abs(f.upper - f.lower):
        return PerturbationRejection.Unbounded
    return None
