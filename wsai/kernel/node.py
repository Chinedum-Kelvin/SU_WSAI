"""The local node: event-driven, no global authority. Port of node.rs.

In Rust the node reads perturbations from a tokio channel and sends its expression
on another. Here `send()` puts a perturbation in the node's inbox and `tick()`
returns the expression. Nothing else about the order of work changed:

  check tick advances -> filter input -> canonical order -> agencies -> integrate
  -> residue -> try condensation -> express
"""

from __future__ import annotations

import struct
from collections import deque
from typing import List, Optional, Sequence

from . import doctrine_guard as guard
from .agency import Agency
from .condensation import CondensationContext, CondensationThresholds, try_condense
from .field import Expression, FieldDelta, FieldIntegrator, Observable, Perturbation
from .types import FieldTarget, Locality, MuCell, ParameterIsland, Seed, Tick

OBSERVABLE_KEYS = {
    FieldTarget.Energetic: "energetic_intensity",
    FieldTarget.Circulatory: "circulatory_load",
    FieldTarget.Informational: "informational_variance",
    FieldTarget.Affective: "affective_tension",
}


def _fbits(x: float) -> int:
    return struct.unpack("<Q", struct.pack("<d", x))[0]


def canonical_order(p: Perturbation):
    """Float addition is not associative, so input is summed in one fixed order."""
    return (p.field.tag, p.source.int, p.timestamp, _fbits(p.magnitude), _fbits(p.uncertainty))


def mean_abs(values: Sequence[float]) -> float:
    return sum(abs(v) for v in values) / len(values) if values else 0.0


class Node:
    def __init__(
        self,
        locality: Locality,
        mu: MuCell,
        island: ParameterIsland,
        fields: List[FieldIntegrator],
        agencies: Optional[List[Agency]] = None,
        kernel_seed: Seed = 0,
        thresholds: Optional[CondensationThresholds] = None,
    ):
        guard.assert_locality(locality)
        if thresholds is None:
            raise ValueError("a node needs condensation thresholds")
        self.locality = locality
        self.mu = mu
        self._mu_guard = mu
        self.island = island
        self.fields = fields
        self.agencies = list(agencies or [])
        self.kernel_seed = kernel_seed
        self.thresholds = thresholds
        self._inbox: deque[Perturbation] = deque()
        self._last_tick: Optional[Tick] = None

    def send(self, p: Perturbation) -> None:
        """Deliver an external perturbation. It is judged at the next tick."""
        self._inbox.append(p)

    @property
    def last_tick(self) -> Optional[Tick]:
        return self._last_tick

    def field(self, target: FieldTarget) -> Optional[FieldIntegrator]:
        return next((f for f in self.fields if f.name == target), None)

    def _scalar(self, target: FieldTarget) -> float:
        f = self.field(target)
        return mean_abs(f.value) if f else 0.0

    def tick(self, tick: Tick) -> Expression:
        guard.assert_tick_advances(self._last_tick, tick)
        self._last_tick = tick
        guard.assert_mu_unchanged(self._mu_guard, self.mu)

        incoming, rejected = [], 0
        while self._inbox:
            p = self._inbox.popleft()
            if guard.check_perturbation(p, self.locality, self.fields) is None:
                incoming.append(p)
            else:
                rejected += 1
        incoming.sort(key=canonical_order)

        # a perturbation drives component 0 of its field (decision D1, unchanged since v0.1)
        deltas = [FieldDelta(p.field, [p.magnitude]) for p in incoming]
        snapshot = [(f.name, list(f.value)) for f in self.fields]
        for a in self.agencies:
            out = a.step(tick, self.locality, snapshot)
            guard.assert_agency_deltas(out, self.fields)
            deltas.extend(out)
        for f in self.fields:
            f.integrate(deltas, tick, self.kernel_seed, self.locality)

        residual = sum(abs(p.uncertainty) for p in incoming) / len(incoming) if incoming else 0.0
        ctx = CondensationContext(
            coherence=self._scalar(FieldTarget.Informational),
            residue=residual,  # decision D2: residue is this tick's unresolved uncertainty
            energy_available=self._scalar(FieldTarget.Energetic),
        )
        out = try_condense(self.mu, self.island, ctx, self.thresholds, tick)
        if out is not None:
            self.mu, self.island = out
            self._mu_guard = self.mu
        else:
            guard.assert_mu_unchanged(self._mu_guard, self.mu)

        obs = [Observable(OBSERVABLE_KEYS[f.name], mean_abs(f.value), self.locality) for f in self.fields]
        if rejected:
            obs.append(Observable("rejected_perturbations", float(rejected), self.locality))
        expr = Expression(tick, (self.locality,), tuple(obs), residual)
        guard.assert_expression(expr)
        return expr
