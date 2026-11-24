"""v0.8: one program. Every being in a world is a Whole Self, and its identity moves only
through the frozen kernel.

Before v0.8 the life engine raised a being's identity (mu) with its own line of code. Now:

- Each being holds a kernel `MuCell` (wsai.kernel.types). Its mu changes only through
  `wsai.kernel.condensation.try_condense`, which checks the condensation predicate and the doctrine
  guard (`assert_mu_monotonic`). The numpy array `Simulation.mu` is only a mirror of the cells, kept
  for speed; it is never written anywhere else.
- Each being carries a per-entity C: its True Name (the hash of where it was first registered and
  the genome it was born with). "Only the per-entity C can explain breakthrough" (Decided).
- The core rule (Archive, Appendix C): "only those entities with a complete Whole Self can undergo
  true refinement and evolve". The five layers of the Whole Self essay (section 6) are checked on
  every being at every transition (see `layers`). A being without all five "is still simulated as a
  system, but it can only change, not refine" (spec, Core 5, Fill): it lives, eats, moves and ages,
  but it does not condense.

The five layers, and what each is in a world being (Fill, from the spec's table):

| Layer                                | In the essay                               | In a world being                                     |
|--------------------------------------|--------------------------------------------|------------------------------------------------------|
| Foundational framework (law layer)   | "What changes are allowed ... constitutive" | its per-entity C (True Name) is registered          |
| Core: Mind, Heart, Gut               | prediction, value, identity protection     | mind: a policy; heart: taste (value) weights; gut:   |
|                                      |                                            | the margin that inhibits it near the edge of life    |
| Organs / interfaces                  | sensing, acting, coupling                  | senses and actions in the world                       |
| Consciousness layers                 | conscious, subconscious, unconscious        | three stores: memory (its last situation), working   |
|                                      |                                            | thought (its policy), imagined futures (its world    |
|                                      |                                            | model); present in beings that learn, and in twins   |
|                                      |                                            | and visitors, whose consciousness is the person's    |
| Unique identity marker (mu)          | "This is the Whole Self proper"            | its kernel MuCell                                     |

Entity classes (phone #42; spec Fill): inorganic (fixed: it does not learn), organic (it learns and
has all five layers), unclassified (it learns but a layer is missing, e.g. no True Name yet).
"""

from __future__ import annotations

import hashlib
import uuid
from typing import Dict, List, Optional

import numpy as np

from ..kernel.condensation import CondensationContext, CondensationThresholds, try_condense
from ..kernel.types import MuCell, ParameterIsland

LAYERS = ("law", "core", "organs", "consciousness", "identity")
CLASSES = ("inorganic", "organic", "unclassified")
_NS = uuid.UUID("5753a149-0008-4000-8000-000000000000")


def thresholds_from(cfg) -> CondensationThresholds:
    return CondensationThresholds(cfg.coherence_min, cfg.residue_max, cfg.energy_min, cfg.delta_mu,
                                  cfg.energy_cost, cfg.capacity_gain, cfg.residue_carry)


def true_name_of(where: str, uid: int, W1: np.ndarray, W2: np.ndarray) -> str:
    h = hashlib.sha256()
    h.update(f"{where}:{uid}".encode())
    h.update(np.asarray(W1, dtype=np.float64).tobytes())
    h.update(np.asarray(W2, dtype=np.float64).tobytes())
    return h.hexdigest()


class Selves:
    """The Whole Self of every slot in one world: kernel cells, True Names and the layer check."""

    def __init__(self, capacity: int, where: str = "world"):
        self.where = where
        self.cells: List[Optional[MuCell]] = [None] * capacity
        self.names: List[Optional[str]] = [None] * capacity  # per-entity C
        self.island = ParameterIsland(uuid.uuid5(_NS, where), 0, {"where": where})
        from ..su.pointe import Registry

        self.pointes = Registry(where)  # each identity's permanent address in this domain (N73, N74)
        self.refused: int = 0  # transitions refused because a layer was missing
        self.kernel_condensations: int = 0

    # ---- birth, arrival, departure ----
    def register(self, slot: int, uid: int, W1, W2, mu: float = 0.0, true_name: Optional[str] = None,
                 tick: int = 0) -> str:
        name = true_name or true_name_of(self.where, uid, W1, W2)
        self.names[slot] = name
        # a new cell, or the cell the being carries in from another world: identity is kept, never reset
        self.cells[slot] = MuCell(uuid.uuid5(_NS, name), float(mu), int(tick))
        self.pointes.assign(name)
        return name

    def pointe(self, slot: int):
        n = self.names[slot]
        return None if n is None else self.pointes.find(n)

    def release(self, slot: int) -> None:
        if self.names[slot] is not None:
            self.pointes.release(self.names[slot])
        self.cells[slot] = None
        self.names[slot] = None

    def density(self, slot: int) -> float:
        c = self.cells[slot]
        return 0.0 if c is None else c.density

    # ---- the five layers ----
    def layers(self, sim, slot: int) -> Dict[str, bool]:
        g = sim.genomes[slot]
        # a twin or visitor driven from outside has the person's (or the outside mind's) consciousness:
        # it does not learn by itself, but it is not a fixed thing either
        learns = (g is not None and g.traits.get("lr", 0.0) > 0) or slot in sim.controlled
        return {
            "law": self.names[slot] is not None,
            "core": g is not None and sim.brains.W2[slot].size > 0 and sim.taste.shape[1] == 2 and sim.cfg.margin > 0,
            "organs": bool(sim.alive[slot]),
            "consciousness": learns and sim.brains.Wm[slot].size > 0,
            "identity": self.cells[slot] is not None,
        }

    def complete(self, sim, slot: int) -> bool:
        return all(self.layers(sim, slot).values())

    def klass(self, sim, slot: int) -> str:
        g = sim.genomes[slot]
        if g is None or (g.traits.get("lr", 0.0) <= 0 and slot not in sim.controlled):
            return "inorganic"
        return "organic" if self.complete(sim, slot) else "unclassified"

    # ---- the only way mu changes ----
    def condense(self, sim, slot: int, coherence: float, residue: float, energy: float) -> bool:
        """Route one transition through the frozen kernel. True if the being condensed."""
        if sim.cfg.whole_self_required and not self.complete(sim, slot):
            self.refused += 1
            return False
        cell = self.cells[slot]
        if cell is None:  # a slot filled by an older save: register it now, keeping its mirror value
            g = sim.genomes[slot]
            self.register(slot, int(sim.uid[slot]), g.W1, g.W2, float(sim.mu[slot]), tick=sim.tick)
            cell = self.cells[slot]
        out = try_condense(cell, self.island, CondensationContext(coherence, residue, energy), thresholds_from(sim.cfg),
                           sim.tick)
        if out is None:
            return False
        self.cells[slot], self.island = out
        sim.mu[slot] = self.cells[slot].density  # the mirror follows the cell, never the other way
        self.kernel_condensations += 1
        return True

    def consistent(self, sim) -> bool:
        """Simultaneity: every living being's mirror equals its kernel cell in the same tick."""
        for i in np.flatnonzero(sim.alive):
            c = self.cells[int(i)]
            if c is not None and abs(c.density - float(sim.mu[int(i)])) > 1e-12:
                return False
        return True


def attach(sim, where: str = "world") -> Selves:
    """Give a simulation (new or loaded from an older save) its Whole Selves."""
    if getattr(sim, "selves", None) is None:
        s = Selves(len(sim.alive), where)
        for i in np.flatnonzero(sim.alive):
            i = int(i)
            g = sim.genomes[i]
            s.register(i, int(sim.uid[i]), g.W1, g.W2, float(sim.mu[i]), tick=sim.tick)
        sim.selves = s
    return sim.selves
