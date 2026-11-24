"""Space, resources, seasons, signals, and the one energy law.

The energy law: energy enters only from the source (regrowth, and immigrants'
starting energy), leaves only as heat, and otherwise only moves between cells and
bodies. `Ledger.check()` proves it every tick:

    cells + bodies + heat == initial + inflow     (to rounding)
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

A, B = 0, 1  # the two resources. A is always food; B is food in good seasons and harmful in bad ones.


class EnergyLawViolation(RuntimeError):
    pass


@dataclass
class Ledger:
    initial: float = 0.0
    inflow: float = 0.0
    heat: float = 0.0
    # v0.6: energy that left this world with an entity crossing to another universe of the SU.
    # (Energy arriving with a crossing entity is counted in `inflow` and in `imported`.)
    exported: float = 0.0
    imported: float = 0.0

    def check(self, cells: float, bodies: float) -> None:
        expected = self.initial + self.inflow - self.exported
        actual = cells + bodies + self.heat
        if abs(actual - expected) > 1e-6 * max(1.0, abs(expected)):
            raise EnergyLawViolation(f"energy not conserved: {actual!r} != {expected!r}")


class World:
    def __init__(self, width: int, height: int, rng: np.random.Generator, *, patches: tuple, radius: float,
                 cap: float, regrow: float, signal_decay: float, start_empty: bool = False):
        self.w, self.h = width, height
        self.rng = rng
        self.patches, self.radius, self.cap_max = patches, radius, cap
        self.regrow, self.signal_decay = regrow, signal_decay
        self.cap = np.zeros((2, height, width))
        for r in (A, B):
            self.cap[r] = self._patch_map(self.patches[r])
        # v0.5 (R3): "There is no one in any instance of a system at the beginning." The ground
        # starts bare too, and fills from the source as the world goes through its first cycles.
        self.res = np.zeros_like(self.cap) if start_empty else self.cap.copy()
        self.signal = np.zeros((height, width))
        self.b_good = True
        self.ledger = Ledger(initial=float(self.res.sum()))

    def _patch_map(self, n: int) -> np.ndarray:
        yy, xx = np.mgrid[0:self.h, 0:self.w]
        m = np.zeros((self.h, self.w))
        for _ in range(n):
            cy, cx = self.rng.integers(0, self.h), self.rng.integers(0, self.w)
            dy = np.minimum(abs(yy - cy), self.h - abs(yy - cy))
            dx = np.minimum(abs(xx - cx), self.w - abs(xx - cx))
            m = np.maximum(m, np.exp(-(dx ** 2 + dy ** 2) / (2 * self.radius ** 2)))
        return np.where(m > 0.05, m, 0.0) * self.cap_max

    def new_season(self) -> None:
        """B turns from food to harm (or back), and A's patches move. Resources already
        on the ground stay where they are; they simply stop regrowing there."""
        pattern = getattr(self, "season_pattern", ())
        if pattern:  # v0.8: seasons that return in a set order (the re-run of P1 to P3)
            self.season_index = getattr(self, "season_index", 0) + 1
            self.b_good = bool(pattern[self.season_index % len(pattern)])
        else:
            self.b_good = not self.b_good
        self.cap[A] = self._patch_map(self.patches[A])

    def step(self) -> None:
        grow = self.regrow * np.maximum(self.cap - self.res, 0.0)
        self.res += grow
        self.ledger.inflow += float(grow.sum())
        # Signals are marks, not energy: they spread a little and fade.
        s = self.signal
        spread = (np.roll(s, 1, 0) + np.roll(s, -1, 0) + np.roll(s, 1, 1) + np.roll(s, -1, 1)) / 4
        self.signal = (1 - self.signal_decay) * (0.8 * s + 0.2 * spread)

    def cells_energy(self) -> float:
        return float(self.res.sum())

    def coherence(self) -> float:
        """How settled the ground is: the mean fill of every cell that can hold a resource."""
        m = self.cap > 0
        return float((self.res[m] / self.cap[m]).mean()) if m.any() else 0.0
