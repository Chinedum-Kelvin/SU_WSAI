"""Condensation: the only way mu changes. Port of condensation.rs (v0.2 hardening)."""

from __future__ import annotations

import tomllib
from dataclasses import dataclass, replace
from pathlib import Path

from . import doctrine_guard
from .types import MuCell, ParameterIsland, Tick

KEYS = ("coherence_min", "residue_max", "energy_min", "delta_mu")


class ConfigError(ValueError):
    pass


@dataclass(frozen=True)
class CondensationThresholds:
    coherence_min: float
    residue_max: float
    energy_min: float
    delta_mu: float

    def __post_init__(self):
        doctrine_guard.assert_thresholds_values(self.coherence_min, self.residue_max, self.energy_min, self.delta_mu)


@dataclass(frozen=True)
class CondensationContext:
    coherence: float
    residue: float
    energy_available: float


def load_thresholds(path: str | Path) -> CondensationThresholds:
    """A config file is external input: bad values and unknown keys are errors, not crashes."""
    try:
        data = tomllib.loads(Path(path).read_text())
    except (OSError, tomllib.TOMLDecodeError) as e:
        raise ConfigError(str(e)) from e
    unknown = set(data) - set(KEYS)
    if unknown:
        raise ConfigError(f"unknown key(s): {', '.join(sorted(unknown))}")
    missing = [k for k in KEYS if k not in data]
    if missing:
        raise ConfigError(f"missing key(s): {', '.join(missing)}")
    msg = doctrine_guard.check_thresholds_values(*(data[k] for k in KEYS))
    if msg:
        raise ConfigError(msg)
    return CondensationThresholds(*(float(data[k]) for k in KEYS))


def predicate(ctx: CondensationContext, t: CondensationThresholds) -> bool:
    return ctx.coherence >= t.coherence_min and ctx.residue <= t.residue_max and ctx.energy_available >= t.energy_min


def try_condense(mu: MuCell, island: ParameterIsland, ctx: CondensationContext, t: CondensationThresholds, tick: Tick):
    """Returns (new_mu, new_island) only when the predicate holds; otherwise None."""
    if not predicate(ctx, t):
        return None
    new_mu = mu.with_condensation(t.delta_mu, tick)
    doctrine_guard.assert_mu_monotonic(mu, new_mu)
    return new_mu, replace(island, version=island.version + 1)
