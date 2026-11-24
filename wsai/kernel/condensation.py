"""Condensation: the only way mu changes. Port of condensation.rs (v0.2 hardening).

v0.5 (owner decisions K3 and K5, 22 November 2026): condensation is tried only when the
entity transitions, and it spends energy while raising the entity's capacity for energy.
Three optional keys say how: energy_cost, capacity_gain and residue_carry (see Node).
"""

from __future__ import annotations

import tomllib
from dataclasses import dataclass, replace
from pathlib import Path

from . import doctrine_guard
from .types import MuCell, ParameterIsland, Tick

KEYS = ("coherence_min", "residue_max", "energy_min", "delta_mu")
OPTIONAL_KEYS = ("energy_cost", "capacity_gain", "residue_carry")  # v0.5; each defaults to 0


class ConfigError(ValueError):
    pass


@dataclass(frozen=True)
class CondensationThresholds:
    coherence_min: float
    residue_max: float
    energy_min: float
    delta_mu: float
    energy_cost: float = 0.0  # energy a condensation spends; it leaves as heat (K5)
    capacity_gain: float = 0.0  # how much the entity's capacity for energy rises with each condensation (K5)
    residue_carry: float = 0.0  # share of residue that stays buried after each transition (K2); 0 to 1

    def __post_init__(self):
        doctrine_guard.assert_thresholds_values(self.coherence_min, self.residue_max, self.energy_min, self.delta_mu)
        doctrine_guard.assert_thresholds_values(self.energy_cost, self.capacity_gain, self.residue_carry, 0.0)
        if self.residue_carry > 1.0:
            doctrine_guard.fail("residue_carry above 1: residue would grow by itself")


@dataclass(frozen=True)
class CondensationContext:
    coherence: float
    residue: float
    energy_available: float


def load_thresholds(path: str | Path) -> CondensationThresholds:
    """A config file is external input: bad values and unknown keys are errors, not crashes."""
    try:
        data = tomllib.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError) as e:
        raise ConfigError(str(e)) from e
    unknown = set(data) - set(KEYS) - set(OPTIONAL_KEYS)
    if unknown:
        raise ConfigError(f"unknown key(s): {', '.join(sorted(unknown))}")
    missing = [k for k in KEYS if k not in data]
    if missing:
        raise ConfigError(f"missing key(s): {', '.join(missing)}")
    msg = doctrine_guard.check_thresholds_values(*(data[k] for k in KEYS))
    if not msg:
        msg = doctrine_guard.check_thresholds_values(*(data.get(k, 0.0) for k in OPTIONAL_KEYS), 0.0)
    if not msg and float(data.get("residue_carry", 0.0)) > 1.0:
        msg = "residue_carry above 1"
    if msg:
        raise ConfigError(msg)
    return CondensationThresholds(*(float(data[k]) for k in KEYS), *(float(data.get(k, 0.0)) for k in OPTIONAL_KEYS))


def predicate(ctx: CondensationContext, t: CondensationThresholds) -> bool:
    return ctx.coherence >= t.coherence_min and ctx.residue <= t.residue_max and ctx.energy_available >= t.energy_min


def try_condense(mu: MuCell, island: ParameterIsland, ctx: CondensationContext, t: CondensationThresholds, tick: Tick):
    """Returns (new_mu, new_island) only when the predicate holds; otherwise None."""
    if not predicate(ctx, t):
        return None
    new_mu = mu.with_condensation(t.delta_mu, tick)
    doctrine_guard.assert_mu_monotonic(mu, new_mu)
    return new_mu, replace(island, version=island.version + 1)
