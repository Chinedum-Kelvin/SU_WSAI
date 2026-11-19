"""wsai.kernel: the SU kernel (the body), v0.3.

Kernel Freeze Notice:
Kernel interfaces are considered stable.
Changes require doctrine review and test updates.
Feature expansion belongs outside the kernel.

Pure Python on purpose: nothing here learns, so PyTorch would add weight and no benefit.
See DOCTRINE.md for the v0.3 review (the union of both v0.2 reviews).
"""

from .agency import Agency, ReactiveAgency, rng_for_tick
from .condensation import (
    CondensationContext,
    CondensationThresholds,
    ConfigError,
    load_thresholds,
    try_condense,
)
from .doctrine_guard import DoctrineViolation, PerturbationRejection
from .field import Expression, FieldDelta, FieldIntegrator, Observable, Perturbation
from .node import Node
from .types import FieldTarget, Locality, MuCell, ParameterIsland

__all__ = [
    "Agency", "ReactiveAgency", "rng_for_tick", "CondensationContext", "CondensationThresholds",
    "ConfigError", "load_thresholds", "try_condense", "DoctrineViolation", "PerturbationRejection",
    "Expression", "FieldDelta", "FieldIntegrator", "Observable", "Perturbation", "Node",
    "FieldTarget", "Locality", "MuCell", "ParameterIsland",
]
