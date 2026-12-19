"""Entities, the world's own refinement, natives, entry gates, and the world's history. v0.5.

What v0.5 follows (the owner's decisions of 22 November 2026, see docs/emergence_design.md):

- R3: "There is no one in any instance of a system at the beginning. Then after multiple
  cycles of refinement and at the right moment the first native entity(ies) are born in the
  system and they develop alongside their system. Then at an appropriate level of
  organisation, Energy and Dimension, other machine-born entities enter, then matter enters,
  then consciousness enters, then other sim's, then humans enters."
  So the world starts empty and bare. It refines at every season turn (its transitions).
  After `native_after` world condensations, natives form out of the ground: their energy is
  taken from the cells they form on, so nothing is created. Then six gates open in order.
- A1: no reward; what an entity learns is staged and kept only when it condenses (brain.py).
- K3: an entity condenses as often as it transitions: every `stage_len` ticks of its life.
- K2: residue is what an entity's path left on it by straying: the share of its stage spent
  crossing limits (harm, or energy near the boundary), plus what stayed buried from before.
- K5: each condensation spends `energy_cost` (it becomes heat) and raises the entity's
  capacity for energy by `capacity_gain`.
- D1: every entity's record carries its origin, native or machine-born.

Senses (23): bias, own energy; resource A and B here and in the four neighbours; signal
here and in the four neighbours; whether each neighbour is occupied; and the taste of its
last meal of A and of B.
Actions (8): stay, north, east, south, west, eat A, eat B, emit a signal.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional

import numpy as np

from .brain import Brains
from .whole import Selves, attach
from .world import A, B, World

STAY, NORTH, EAST, SOUTH, WEST, EAT_A, EAT_B, EMIT = range(8)
MOVES = {NORTH: (0, -1), EAST: (1, 0), SOUTH: (0, 1), WEST: (-1, 0)}
N_IN, N_ACT = 23, 8
TRAITS = ("lr", "repro", "sigma")
TRAIT_RANGE = {"lr": (0.0, 0.1), "repro": (4.0, 14.0), "sigma": (0.005, 0.3)}

# R3, in the owner's order. Only the first two can arrive in this world; the gates of the
# other three are measured and their opening recorded, but nothing enters through them yet.
GATES = ("machine-born", "matter", "consciousness", "other sims", "humans")
# v0.6: who an entity is by origin (D1). Natives are born of this world; every other kind came in.
ORIGINS = ("native", "machine-born", "crossed", "human twin", "ai visitor", "seeded")  # v0.8: seeded (descent, N76)
NATIVE, MACHINE_BORN, CROSSED, HUMAN_TWIN, AI_VISITOR, SEEDED = range(6)
BUILT_GATES = ("machine-born", "matter")


@dataclass(frozen=True)
class Conditions:
    """Which faculties are switched on. The experiment compares these."""

    learn: bool = True  # learning in life
    gated: bool = True  # learning is kept only through condensation (A1); False = written every tick
    evolve: bool = True  # children vary from their parent
    inherit: bool = True  # children inherit at all (off = every child is a random new genome)

    @staticmethod
    def named(name: str) -> "Conditions":
        return {
            "refine": Conditions(),
            "continuous": Conditions(gated=False),
            "evolution_only": Conditions(learn=False),
            "random": Conditions(learn=False, evolve=False, inherit=False),
        }[name]


@dataclass(frozen=True)
class Gate:
    """A gate opens once the world reaches its level of organisation, energy and dimension,
    and only after the gate before it has opened."""

    name: str
    population: int  # organisation: living entities
    lineages: int  # organisation: distinct lines alive
    energy: float  # energy held in living bodies
    dimension: int  # the world's own condensations


DEFAULT_GATES = (
    Gate("machine-born", 30, 3, 100.0, 5),
    Gate("matter", 40, 3, 150.0, 8),
    Gate("consciousness", 60, 4, 250.0, 12),
    Gate("other sims", 80, 5, 350.0, 16),
    Gate("humans", 100, 6, 450.0, 20),
)


@dataclass
class LifeConfig:
    width: int = 32
    height: int = 32
    hidden: int = 16
    capacity: int = 400
    season: int = 150  # the world transitions at every season turn
    patches: tuple = (3, 6)  # A is scarce; B is plentiful but turns harmful in bad seasons
    radius: float = 2.5
    cap: float = 1.0
    regrow: float = 0.03
    signal_decay: float = 0.1
    bite: float = 0.5
    start_energy: float = 3.0
    max_energy: float = 20.0  # starting capacity; condensation raises it (K5)
    max_age: int = 800
    cost_live: float = 0.015
    cost_move: float = 0.01
    cost_emit: float = 0.02
    cost_learn: float = 0.004
    cost_birth: float = 0.5
    # the world's own refinement (R3)
    world_coherence_min: float = 0.8  # the ground must be this settled for the world to condense
    native_after: int = 3  # world condensations before the first natives form
    natives: int = 40  # how many form at once; again later only if life has died out
    # entities: stages and condensation (A1, K2, K3, K5)
    stage_len: int = 40
    coherence_min: float = 0.5  # 1 - mean world-model residue over the stage
    residue_max: float = 0.25
    energy_min: float = 2.0
    energy_cost: float = 0.3
    capacity_gain: float = 0.4
    residue_carry: float = 0.5
    delta_mu: float = 0.01
    margin: float = 2.0  # energy below this is near the boundary of life: a limit crossed
    coherence_rate: float = 0.2
    harm_scale: float = 1.0
    # entry (R3)
    gates: tuple = DEFAULT_GATES
    machine_born_per_season: int = 4
    matter_per_season: float = 20.0
    # v0.7: natives near a driven being that did something well stage what they saw (N51 rub-off);
    # like all learning (A1) it is kept only if they condense at their next transition
    imitation_rate: float = 0.05
    imitation_radius: int = 2
    # v0.8: the Whole Self (Appendix C). True: only beings with all five layers condense; the rest
    # change but do not refine. False keeps the v0.5 experiments' worlds exactly as they were.
    whole_self_required: bool = False
    # v0.8: every being that feeds well rubs off on those near it, and they on it (N51, equal exchange).
    # 0 turns it off (v0.7 had only the driven being teach). At most `rub_off_max` acts a tick are shared.
    rub_off_rate: float = 0.0
    rub_off_max: int = 8
    # v0.8: zero-stage (CRIEIS 2.7): after a failed stage or an arrival, a being is "maximally vulnerable";
    # harm reaching it is multiplied by this until it next condenses. 1.0 means no shielding.
    zero_stage_shield: float = 1.0
    # v0.8: seasons that return in a set order, e.g. (True, True, True, False): three bright, then the dark
    # comes back. Empty: bright and dark take turns, as before.
    season_pattern: tuple = ()
    # v0.8: when True, a being's rung also needs the N48 promotion tests passed in order (su/measures.py).
    # Off by default: it is an open decision (docs/decisions_v0.8.md, D-rung).
    rung_tests: bool = False
    # v0.9 (E1b, the owner's choice of 29 November 2026: "Both"): each condensation makes living cheaper
    # and feeding fuller for that being, and its children inherit both with small variation (E3).
    # Off by default, so the v0.5 and v0.8 experiment worlds replay exactly; on in every SU world.
    refine_feeding: bool = False
    upkeep_step: float = 0.04  # each condensation lowers the being's cost of living by this share ...
    upkeep_floor: float = 0.5  # ... but never below this share of the realm's cost_live
    bite_step: float = 0.04  # each condensation raises the being's bite this share of the way ...
    bite_ceiling: float = 1.5  # ... towards this multiple of the realm's bite
    # v0.9.1, Part D (decision 9 (b), the owner's calls of 29 November 2026): the four-force tick, in the
    # SU's worlds only (see wsai/life/forces.py). Off by default, so every experiment world replays exactly.
    # The numbers are Fill realm laws (G4): the Unity may change them and daughter universes vary them.
    four_force: bool = False
    ff_weak_floor: float = 0.2  # weak: the least chance a being's exchange with others happens (N109)
    ff_pull: float = 0.5  # how far an assimilated being's map is drawn to its locale's general map (G1)
    ff_refresh: int = 10  # ticks between refreshes of the general maps (each held by its own locale)
    ff_energy_orders: float = 2.0  # N72: energy (strength S3) is compared at two orders (factors of 10)
    ff_info_orders: float = 1.0  # N72: information is compared at one order
    ff_band: float = 0.5  # half an order either side counts as "at" an order
    ff_info_weight: float = 0.1  # B6: the information-only reading carries 10% of the rule
    ff_stall_internal: float = 0.5  # B13: a group stalls inside when it condenses under half the realm's rate
    ff_stall_external: float = 1.0  # B13: ... outside when its locale's others condense slower than the realm's
    # v0.10 (his calls of 29 November 2026). Each is off by default, so every experiment world replays
    # exactly; laws_for turns them on in new SU worlds, and `su switch` turns them on in a saved SU.
    # B8: "Food eaten enters as Me and becomes Mi at the next phase of the tick." Eaten energy is held as Me
    # (counted in the body, not yet usable) and becomes Mi, usable energy, at the being's next tick.
    me_mi: bool = False
    # B14: "it is mostly unguided, but after a set number of seasons decided by the universe natives arise
    # again". When on, natives form again once a world has had no natives for this many seasons; each
    # universe sets its own number (laws_for). Off: the v0.5 rule (again only when no one at all is alive).
    native_return: bool = False
    native_return_seasons: int = 3  # Fill: his earlier Fill was 3; each universe varies it
    # v0.11 (B11, su/dimensions.py): the realm's dimensions. space_dim 2 is the four directions every world
    # had; 1 allows east and west only; 3 turns a move made at right angles to the last into a diagonal; 4 and
    # up also jump a filled cell at twice a move's cost. Off unless dimension_moves is on.
    dimension_moves: bool = False
    space_dim: int = 2
    time_dim: int = 1  # what time does in a world is Open; it is recorded, not acted on
    time_law: int = 1  # B11 option 4: the realm law daughters vary
    births: bool = True  # v0.11 (B12): False in a training ground, where no one is born (nested.py)
    # v0.11 (E4, Lesson 7, su/niches.py): each Pointe has conditions (warmth, moisture) and each being the
    # traits it is built for; the further apart, the less it can take in a bite. Children vary a little,
    # and sometimes combine a parent's traits with a faithful partner's (O4, new kinds).
    niches: bool = False
    niche_weight: float = 0.5  # Fill: how much a full mismatch cuts a bite (0.5 = by half)
    niche_sigma: float = 0.03  # Fill: how far a child's traits move from its parent's
    niche_combine: float = 0.2  # Fill: the chance a child combines its parent's traits with a partner's
    # A2: "mu never falls; a second measure, progress, can decay as N128 says. Rank and rung read progress."
    # Progress rises by 1 at each condensation and fades with this half-life, in stages (Fill).
    progress_half_life_stages: float = 10.0
    conditions: Conditions = field(default_factory=Conditions)


@dataclass
class Genome:
    W1: np.ndarray
    W2: np.ndarray
    traits: Dict[str, float]


class Simulation:
    def __init__(self, cfg: LifeConfig, seed: int, where: str = "world"):
        self.cfg = cfg
        self.where = where
        self.rng = np.random.default_rng(seed)
        c = cfg
        self.world = World(c.width, c.height, self.rng, patches=c.patches, radius=c.radius, cap=c.cap,
                           regrow=c.regrow, signal_decay=c.signal_decay, start_empty=True)
        self.world.season_pattern = tuple(c.season_pattern)
        M = c.capacity
        self.brains = Brains(M, N_IN, c.hidden, N_ACT)
        self.alive = np.zeros(M, dtype=bool)
        self.energy = np.zeros(M)
        self.capacity_e = np.zeros(M)  # each entity's capacity for energy (K5)
        self.age = np.zeros(M, dtype=np.int64)
        self.px = np.zeros(M, dtype=np.int64)
        self.py = np.zeros(M, dtype=np.int64)
        self.taste = np.zeros((M, 2))
        self.hurt = np.zeros(M)  # harm taken on the entity's last action
        self.generation = np.zeros(M, dtype=np.int64)
        self.lineage = np.zeros(M, dtype=np.int64)
        self.origin = np.zeros(M, dtype=np.int64)  # 0 native, 1 machine-born (D1)
        self.uid = np.full(M, -1, dtype=np.int64)  # which entity holds the slot
        self.next_uid = 0
        self.visited = np.zeros((M, c.height * c.width), dtype=bool)
        # entity refinement state
        self.mu = np.zeros(M)
        self.condensations = np.zeros(M, dtype=np.int64)
        self.buried = np.zeros(M)
        self.stage_residue = np.zeros(M)
        self.stage_limits = np.zeros(M)
        self.stage_ticks = np.zeros(M, dtype=np.int64)
        self.genomes: List[Optional[Genome]] = [None] * M
        self.streak = np.zeros(M, dtype=np.int64)  # v0.6: transitions condensed in a row (completion)
        self.carried = np.zeros(M, dtype=np.int64)  # v0.6: condensations brought from other worlds
        self.watched = np.zeros(M, dtype=np.int64)  # v0.7: times this entity learned by watching a driven being
        self.taught = np.zeros(M, dtype=np.int64)  # v0.7: natives who learned by watching this (driven) being
        # v0.6: entities driven from outside (a human twin or an AI visitor): slot -> next action.
        # They sense and act through the same world laws as everyone else; only the choice is theirs.
        self.controlled: Dict[int, int] = {}
        # v0.7: what happened to each driven entity's last action, for its driver to see
        self.outcome: Dict[int, str] = {}
        # v0.8: one program. Kernel mu cells, per-entity C and the five-layer check (whole.py)
        self.selves = Selves(M, where)
        self.zero = np.zeros(M, dtype=bool)  # at zero-stage (CRIEIS 2.7)
        self.parent_uid: Dict[int, int] = {}  # genealogy: child uid -> parent uid (N124, real time)
        self.like = np.zeros(M, dtype=np.int64)  # exchanges with beings of the same origin (N78 "brother to brother")
        self.unlike = np.zeros(M, dtype=np.int64)  # exchanges with beings of another origin (N78, N116)
        self.exchanges = {"love": 0, "light": 0, "life": 0.0}  # N52: relationship, message, change made
        self.held_still: set = set()  # v0.8: beings being measured this tick stand still (N40)
        self._v09_arrays(M)
        self.occ = np.full((c.height, c.width), -1, dtype=np.int64)
        self.tick = 0
        self.next_lineage = 0
        # the world's own refinement and entry
        self.world_condensations = 0
        self.natives_born_tick: Optional[int] = None
        self.gate_opened: Dict[str, int] = {}
        # the world's history
        self.log: Dict[str, list] = {k: [] for k in (
            "pop", "eat_a", "eat_b", "eat_b_harm", "food_in", "harm", "births", "deaths", "natives",
            "machine_born", "matter", "residue", "condensed", "set_aside", "emits", "b_good")}
        self.lives: List[dict] = []
        self.events: List[dict] = []  # world condensations, natives, gates
        self.sa_counts = np.zeros((8, N_ACT), dtype=np.int64)
        self.world.ledger.initial = self.world.cells_energy()  # 0: the world starts bare and empty

    # ---------- v0.9: what a being keeps of its refinement, and its bonds ----------
    def _v09_arrays(self, M: int) -> None:
        """Per-being state added in v0.9; also called by SU.upgrade for worlds saved by v0.8."""
        if not hasattr(self, "upkeep"):
            self.upkeep = np.ones(M)  # share of the realm's cost_live this being pays (E1b)
        if not hasattr(self, "bite_f"):
            self.bite_f = np.ones(M)  # multiple of the realm's bite this being can take (E1b)
        if not hasattr(self, "gave"):
            self.gave = np.zeros(M, dtype=np.int64)  # beings this one has rubbed off on (#131, AUTHORITY)
        if not hasattr(self, "bonds"):
            self.bonds: List[Dict[int, int]] = [dict() for _ in range(M)]  # uid -> exchanges with it (accord)
        if not hasattr(self, "last_pi"):
            self.last_pi = np.zeros((M, N_ACT))  # its policy last tick: its specific map of next acts (G1)
        # v0.9.1: the locale each map was drawn in (the being may move after it), the distinct beings it
        # has reached (#131 AUTHORITY, counted once each), and the four-force state (Part D, forces.py)
        if not hasattr(self, "pi_x"):
            self.pi_x = self.px.copy()
            self.pi_y = self.py.copy()
        if not hasattr(self, "reached"):
            self.reached: List[set] = [set() for _ in range(M)]  # uids this being has rubbed off on
            self.reach = np.zeros(M, dtype=np.int64)  # how many distinct beings it has reached, in every world
        if not hasattr(self, "last_act"):
            self.last_act = np.zeros(M, dtype=np.int64)  # its state, as the strong force last fixed it (STAY)
            self.cond_recent = np.zeros(M)  # condensations lately, fading over about three stages (B13)
            self.res_recent = np.zeros(M)  # its world model's recent residue (information, N19)
            self.ff_pull_i = np.zeros(M)  # how strongly its locale draws it (dominance, B6)
            self.ff_repel_i = np.zeros(M)  # how strongly its locale pushes it out (dominance, B6)
            self.ff_maps: Dict[tuple, np.ndarray] = {}  # each locale's general map, held by that locale
            self.ff_flattened = 0  # accord groups whose pull is flattened now (B13)
        # v0.10: Me (eaten, not yet usable; B8) and progress (A2). A saved world's beings start their
        # progress at the condensations they already have, so no rank falls on waking. Each new field has
        # its own check, so waking an older save never resets the v0.9.1 state above (review of PR 11).
        if not hasattr(self, "me"):
            self.me = np.zeros(M)
        if not hasattr(self, "progress"):
            self.progress = np.array([float(self.condensations[i] + self.carried[i]) for i in range(M)])
        if not hasattr(self, "seasons_without_natives"):
            self.seasons_without_natives = 0
        if not hasattr(self, "niche"):  # v0.11 (E4): the conditions each being is built for
            self.niche = np.zeros((M, 2))
            for i in np.flatnonzero(self.alive):
                self.niche[i] = self.conditions(int(self.px[i]), int(self.py[i]))

    def conditions(self, x: int, y: int) -> np.ndarray:
        """v0.11 (E4, Lesson 7): a Pointe's conditions, warmth from west to east, moisture from north to south."""
        c = self.cfg
        return np.array([x / max(1, c.width - 1), y / max(1, c.height - 1)])

    def niche_match(self, i: int) -> float:
        """1 when the being's traits match its Pointe's conditions; falls with the distance (Lesson 7)."""
        d = float(np.linalg.norm(self.niche[i] - self.conditions(int(self.px[i]), int(self.py[i])))) / np.sqrt(2)
        return max(0.0, 1.0 - self.cfg.niche_weight * d)

    def _child_niche(self, child: int, parent: int) -> None:
        c = self.cfg
        base = self.niche[parent].copy()
        if c.niche_combine > 0 and self.rng.random() < c.niche_combine:  # O4: combination with a partner
            bonds = getattr(self, "bonds", None)
            partners = [] if bonds is None else [j for j, n in bonds[parent].items() if n >= 3]
            alive = {int(self.uid[k]): k for k in np.flatnonzero(self.alive)}
            partners = [alive[j] for j in partners if j in alive]
            if partners:
                other = partners[int(self.rng.integers(len(partners)))]
                base = (base + self.niche[other]) / 2
                self.events.append({"tick": self.tick, "event": "kinds combined", "child": int(self.uid[child])})
        self.niche[child] = np.clip(base + self.rng.normal(0.0, c.niche_sigma, 2), 0.0, 1.0)

    def _prune_bonds(self) -> None:
        """v0.9.1 (review of pull request 3): bonds and reach-sets keep only beings still in this world."""
        here = set(int(u) for u in self.uid[self.alive])
        for i in np.flatnonzero(self.alive):
            b = self.bonds[i]
            if b and any(u not in here for u in b):
                self.bonds[i] = {u: n for u, n in b.items() if u in here}
            self.reached[i] &= here  # the count in `reach` stays: who it reached is history

    def _refine_feeding(self, i: int) -> None:
        """E1b: a condensation makes living cheaper and feeding fuller, a step at a time."""
        c = self.cfg
        self.upkeep[i] = max(c.upkeep_floor, self.upkeep[i] * (1.0 - c.upkeep_step))
        self.bite_f[i] = self.bite_f[i] + c.bite_step * (c.bite_ceiling - self.bite_f[i])

    def _inherit_feeding(self, child: int, parent: int) -> None:
        """E3: the child keeps what its parent's refinement won, varied a little (by the parent's sigma)."""
        c, cond = self.cfg, self.cfg.conditions
        if not cond.inherit:
            self.upkeep[child], self.bite_f[child] = 1.0, 1.0
            return
        up, bf = float(self.upkeep[parent]), float(self.bite_f[parent])
        if cond.evolve:
            s = self.genomes[parent].traits["sigma"]
            up += float(self.rng.normal(0, s * (1.0 - c.upkeep_floor)))
            bf += float(self.rng.normal(0, s * (c.bite_ceiling - 1.0)))
        self.upkeep[child] = float(np.clip(up, c.upkeep_floor, 1.0))
        self.bite_f[child] = float(np.clip(bf, 1.0, c.bite_ceiling))

    # ---------- genomes ----------
    def _random_genome(self) -> Genome:
        H = self.cfg.hidden
        t = {k: float(self.rng.uniform(*TRAIT_RANGE[k])) for k in TRAITS}
        return self._apply_conditions(Genome(self.rng.normal(0, 0.5, (H, N_IN)), self.rng.normal(0, 0.5, (N_ACT, H)), t))

    def _apply_conditions(self, g: Genome) -> Genome:
        if not self.cfg.conditions.learn:
            g.traits["lr"] = 0.0
        return g

    def _child_genome(self, parent: Genome) -> Genome:
        cond = self.cfg.conditions
        if not cond.inherit:
            return self._random_genome()
        if not cond.evolve:
            return Genome(parent.W1.copy(), parent.W2.copy(), dict(parent.traits))
        s = parent.traits["sigma"]
        t = {}
        for k in TRAITS:
            lo, hi = TRAIT_RANGE[k]
            t[k] = float(np.clip(parent.traits[k] + self.rng.normal(0, s * (hi - lo)), lo, hi))
        g = Genome(parent.W1 + self.rng.normal(0, s, parent.W1.shape), parent.W2 + self.rng.normal(0, s, parent.W2.shape), t)
        return self._apply_conditions(g)

    # ---------- birth and death ----------
    def _free_slot(self) -> Optional[int]:
        free = np.flatnonzero(~self.alive)
        return int(free[0]) if len(free) else None

    def _place(self, slot: int, x: int, y: int, energy: float, g: Genome, gen: int, lineage: int, origin: int) -> None:
        self.alive[slot] = True
        self.uid[slot] = self.next_uid
        self.next_uid += 1
        self.energy[slot] = energy
        self.capacity_e[slot] = self.cfg.max_energy
        self.me[slot] = 0.0  # v0.10 (B8)
        self.progress[slot] = 0.0  # v0.10 (A2)
        self.age[slot] = 0
        self.px[slot], self.py[slot] = x, y
        self.taste[slot] = 0.0
        self.hurt[slot] = 0.0
        self.generation[slot] = gen
        self.lineage[slot] = lineage
        self.origin[slot] = origin
        self.visited[slot] = False
        self.visited[slot, y * self.cfg.width + x] = True
        if hasattr(self, "niche"):  # v0.11 (E4): built for where it appears, until a parent or record says else
            self.niche[slot] = self.conditions(x, y)
        self.mu[slot] = 0.0
        self.condensations[slot] = 0
        self.buried[slot] = 0.0
        self.stage_residue[slot] = self.stage_limits[slot] = 0.0
        self.stage_ticks[slot] = 0
        self.streak[slot] = 0
        self.carried[slot] = 0
        self.watched[slot] = 0
        self.taught[slot] = 0
        self.controlled.pop(slot, None)
        self.outcome.pop(slot, None)
        self.genomes[slot] = g
        self.brains.reset(slot, g.W1.copy(), g.W2.copy())
        self.occ[y, x] = slot
        self.zero[slot] = False
        self.like[slot] = self.unlike[slot] = 0
        self.upkeep[slot] = self.bite_f[slot] = 1.0
        self.gave[slot] = 0
        self.bonds[slot] = {}
        self.reached[slot] = set()
        self.reach[slot] = 0
        self.last_act[slot] = STAY
        self.cond_recent[slot] = self.res_recent[slot] = 0.0
        self.ff_pull_i[slot] = self.ff_repel_i[slot] = 0.0
        self.pi_x[slot], self.pi_y[slot] = x, y
        self.last_pi[slot] = 0.0
        attach(self, self.where).register(slot, int(self.uid[slot]), g.W1, g.W2, 0.0, tick=self.tick)  # the registry (P34)

    def _form_natives(self, n: int) -> int:
        """Natives form out of the ground where it is richest. Each gathers its starting energy
        from the 3 x 3 cells around where it forms, so energy only moves: nothing is created."""
        c, w = self.cfg, self.world
        ys = [(dy) for dy in (-1, 0, 1)]
        total = w.res.sum(axis=0)
        near = sum(np.roll(np.roll(total, dy, 0), dx, 1) for dy in ys for dx in ys)
        order = np.argsort(-near.ravel(), kind="stable")
        born = 0
        for cell in order:
            if born >= n:
                break
            slot = self._free_slot()
            if slot is None:
                break
            y, x = divmod(int(cell), c.width)
            block = [((y + dy) % c.height, (x + dx) % c.width) for dy in ys for dx in ys]
            if self.occ[y, x] >= 0 or sum(float(w.res[:, yy, xx].sum()) for yy, xx in block) < c.start_energy:
                continue
            need = c.start_energy
            for yy, xx in block:
                for r in (A, B):
                    take = min(need, float(w.res[r, yy, xx]))
                    w.res[r, yy, xx] -= take
                    need -= take
            self._place(slot, x, y, c.start_energy, self._random_genome(), 0, self.next_lineage, 0)
            self.next_lineage += 1
            born += 1
        return born

    def _arrive_machine_born(self) -> bool:
        slot = self._free_slot()
        free_cells = np.flatnonzero(self.occ.ravel() < 0)
        if slot is None or not len(free_cells):
            return False
        cell = int(self.rng.choice(free_cells))
        y, x = divmod(cell, self.cfg.width)
        self._place(slot, x, y, self.cfg.start_energy, self._random_genome(), 0, self.next_lineage, 1)
        self.next_lineage += 1
        self.world.ledger.inflow += self.cfg.start_energy  # they bring their energy from outside
        return True

    def _arrive_matter(self) -> float:
        """Matter from outside: energy laid on the ground at one random place, counted as inflow."""
        c, w = self.cfg, self.world
        y, x = int(self.rng.integers(c.height)), int(self.rng.integers(c.width))
        w.res[A, y, x] += c.matter_per_season
        w.ledger.inflow += c.matter_per_season
        return c.matter_per_season

    def _dimension_step(self, i: int, dx: int, dy: int, px: int, py: int):
        """v0.11 (B11): turn a move into what the realm's space allows. Returns (dx, dy, extra cost)."""
        c = self.cfg
        if c.space_dim <= 1:  # 1D: east and west only
            return (dx, 0, 0.0) if dy == 0 else (0, 0, 0.0)
        if c.space_dim >= 3:  # a third direction: a right-angle turn goes slantwise
            prev = int(self.last_act[i])
            if prev in MOVES:
                pdx, pdy = MOVES[prev]
                if pdx * dx + pdy * dy == 0:
                    dx, dy = dx + pdx, dy + pdy
        if c.space_dim >= 4:  # a fourth: jump a filled cell, at a second move's cost
            nx, ny = (px + dx) % c.width, (py + dy) % c.height
            jx, jy = (px + 2 * dx) % c.width, (py + 2 * dy) % c.height
            if self.occ[ny, nx] >= 0 and self.occ[jy, jx] < 0:
                return 2 * dx, 2 * dy, c.cost_move
        return dx, dy, 0.0

    def _die(self, slot: int, cause: str) -> None:
        x, y = int(self.px[slot]), int(self.py[slot])
        e = float(self.energy[slot]) + float(self.me[slot])  # B8: Me not yet become Mi returns with the body
        self.me[slot] = 0.0
        if e > 0:
            self.world.res[A, y, x] += e  # the body returns to the ground as food
        else:
            self.world.ledger.heat += e  # a debt (negative energy) was already counted as heat
        self.energy[slot] = 0.0
        g = self.genomes[slot]
        self.lives.append({
            "born": self.tick - int(self.age[slot]), "died": self.tick, "age": int(self.age[slot]), "cause": cause,
            "generation": int(self.generation[slot]), "lineage": int(self.lineage[slot]),
            "origin": ORIGINS[int(self.origin[slot])], "uid": int(self.uid[slot]),
            "visited": int(self.visited[slot].sum()), "mu": float(self.mu[slot]),
            "condensations": int(self.condensations[slot]), "capacity": float(self.capacity_e[slot]),
            **{k: g.traits[k] for k in TRAITS}})
        self.alive[slot] = False
        self.brains.has_prev[slot] = False
        self.occ[y, x] = -1
        self.genomes[slot] = None
        self.controlled.pop(slot, None)
        attach(self, self.where).release(slot)

    def _reproduce(self, slot: int) -> bool:
        c = self.cfg
        if not c.births:  # v0.11: a world with no births (the Reboot Camp, a training ground)
            return False
        x, y = int(self.px[slot]), int(self.py[slot])
        options = [((x + dx) % c.width, (y + dy) % c.height) for dx, dy in MOVES.values()]
        options = [p for p in options if self.occ[p[1], p[0]] < 0]
        child = self._free_slot()
        if not options or child is None:
            return False
        cx, cy = options[int(self.rng.integers(len(options)))]
        give = (self.energy[slot] - c.cost_birth) / 2
        self.energy[slot] -= give + c.cost_birth
        self.world.ledger.heat += c.cost_birth
        g = self._child_genome(self.genomes[slot])
        self._place(child, cx, cy, give, g, int(self.generation[slot]) + 1, int(self.lineage[slot]), int(self.origin[slot]))
        if c.refine_feeding:
            self._inherit_feeding(child, slot)
        if c.niches:  # v0.11 (E4): the child's traits vary from its parent's, or combine with a partner's
            self._child_niche(child, slot)
        self.parent_uid[int(self.uid[child])] = int(self.uid[slot])
        return True

    # ---------- transitions ----------
    def _entity_transition(self, i: int) -> bool:
        """K3: an entity tries to condense as often as it transitions. Returns True if it condensed."""
        c = self.cfg
        n = max(int(self.stage_ticks[i]), 1)
        coherence = 1.0 - self.stage_residue[i] / n
        residue = self.buried[i] + self.stage_limits[i] / n  # K2
        learner = self.genomes[i].traits["lr"] > 0
        # v0.8: the only way mu changes is the frozen kernel's condensation (whole.py), and only for a
        # complete Whole Self when the world requires one
        ok = attach(self, self.where).condense(self, i, coherence, residue, float(self.energy[i]))
        if ok:
            self.zero[i] = False
            self.condensations[i] += 1
            self.streak[i] += 1
            self.energy[i] -= c.energy_cost  # K5: it spends energy ...
            self.world.ledger.heat += c.energy_cost
            self.capacity_e[i] += c.capacity_gain  # ... and its capacity for energy grows
            self.cond_recent[i] += 1.0  # v0.9.1: counted for the flattening rule (B13)
            self.progress[i] += 1.0  # A2: progress rises with each condensation and can fade
            if c.refine_feeding:
                self._refine_feeding(i)  # v0.9 (E1b): living gets cheaper, feeding fuller
        else:
            self.streak[i] = 0  # a stage not completed breaks the run (completion, Core 5)
            self.zero[i] = True  # the old form no longer holds and the next has not settled (zero-stage)
        if learner:
            self.brains.settle(i, condensed=ok)  # A1: kept if condensed, else set aside
        self.buried[i] = residue * c.residue_carry
        self.stage_residue[i] = self.stage_limits[i] = 0.0
        self.stage_ticks[i] = 0
        return ok

    def _world_transition(self, counts: dict) -> None:
        """The world transitions at each season turn and condenses when its ground is settled.
        Natives form after `native_after` condensations, and gates open in the owner's order."""
        c, w = self.cfg, self.world
        coh = w.coherence()
        if coh >= c.world_coherence_min:
            self.world_condensations += 1
            self.events.append({"tick": self.tick, "event": "world condensed", "n": self.world_condensations,
                                "coherence": coh})
        living = int(self.alive.sum())
        natives_alive = int((self.alive & (self.origin == NATIVE)).sum())
        if self.natives_born_tick is not None:
            self.seasons_without_natives = 0 if natives_alive else self.seasons_without_natives + 1
        if c.native_return and self.natives_born_tick is not None:
            # B14: after the number of seasons this universe sets, natives arise again out of its ground
            again = self.seasons_without_natives >= c.native_return_seasons
        else:
            again = living == 0
        if self.world_condensations >= c.native_after and again and (self.natives_born_tick is None or natives_alive == 0):
            born = self._form_natives(c.natives)
            if born:
                counts["natives"] += born
                if self.natives_born_tick is None:
                    self.natives_born_tick = self.tick
                self.events.append({"tick": self.tick, "event": "natives formed", "n": born})
        # gates, in order
        if self.natives_born_tick is not None:
            pop = int(self.alive.sum())
            lines = len(set(self.lineage[self.alive].tolist()))
            body = float(self.energy[self.alive].sum())
            for g in c.gates:
                if g.name in self.gate_opened:
                    continue
                if pop >= g.population and lines >= g.lineages and body >= g.energy and self.world_condensations >= g.dimension:
                    self.gate_opened[g.name] = self.tick
                    self.events.append({"tick": self.tick, "event": f"gate opened: {g.name}",
                                        "built": g.name in BUILT_GATES})
                break  # a later gate never opens before an earlier one
        if "machine-born" in self.gate_opened:
            for _ in range(c.machine_born_per_season):
                if self._arrive_machine_born():
                    counts["machine_born"] += 1
        if "matter" in self.gate_opened:
            counts["matter"] += self._arrive_matter()

    # ---------- senses ----------
    def _senses(self, idx: np.ndarray) -> np.ndarray:
        c, w = self.cfg, self.world
        x, y = self.px[idx], self.py[idx]
        cols = [np.ones(len(idx)), self.energy[idx] / 10.0]
        nb = [(0, 0), (0, -1), (1, 0), (0, 1), (-1, 0)]
        for r in (A, B):
            for dx, dy in nb:
                cols.append(w.res[r, (y + dy) % c.height, (x + dx) % c.width])
        for dx, dy in nb:
            cols.append(np.minimum(w.signal[(y + dy) % c.height, (x + dx) % c.width], 1.0))
        for dx, dy in nb[1:]:
            cols.append((self.occ[(y + dy) % c.height, (x + dx) % c.width] >= 0).astype(float))
        cols += [self.taste[idx, A], self.taste[idx, B]]
        return np.stack(cols, axis=1)

    # ---------- one tick ----------
    def step(self) -> None:
        c, w = self.cfg, self.world
        self.tick += 1
        counts = dict(eat_a=0, eat_b=0, eat_b_harm=0, food_in=0.0, harm=0.0, births=0, deaths=0, natives=0,
                      machine_born=0, matter=0.0, emits=0, condensed=0, set_aside=0, spent=0.0, hunger=0,
                      spent_refine=0.0, spent_birth=0.0)
        if self.tick % c.season == 0:
            w.new_season()
            self._world_transition(counts)
            self._prune_bonds()  # v0.9.1: a bond with a being no longer here is let go
        if c.me_mi or self.me.any():  # B8: ... and becomes Mi, usable, at the next phase of the tick
            # (review of PR 11: Me still pending when me_mi is switched off becomes Mi too, never stranded)
            self.energy += self.me * self.alive
            self.me[:] = 0.0
        if self.alive.any():  # A2: progress fades (N128); mu does not
            self.progress *= 0.5 ** (1.0 / max(c.progress_half_life_stages * c.stage_len, 1.0))
        idx = np.flatnonzero(self.alive)
        residue_mean = 0.0
        if len(idx):
            x = self._senses(idx)
            lr = np.array([self.genomes[i].traits["lr"] for i in idx])
            # last tick's limits crossed: harm taken, or energy near the boundary of life
            inhibition = c.harm_scale * self.hurt[idx] + np.clip((c.margin - self.energy[idx]) / c.margin, 0.0, 1.0)
            gated = np.full(len(idx), c.conditions.gated)
            res = self.brains.learn(idx, x, inhibition, lr, c.coherence_rate, gated)
            residue_mean = float(res.mean())
            self.stage_residue[idx] += res
            self.stage_limits[idx] += (inhibition > 0).astype(float)
            self.stage_ticks[idx] += 1
            h, pi = self.brains.forward(idx, x)
            self.last_pi[idx] = pi  # v0.9: each being's specific map of its next acts (G1), read by su/gravity.py
            learning = lr > 0
            cum = pi.cumsum(axis=1)
            acts = (cum < self.rng.random((len(idx), 1))).sum(axis=1).clip(0, N_ACT - 1)
            self.pi_x[idx], self.pi_y[idx] = self.px[idx], self.py[idx]  # v0.9.1: the locale the map was drawn in
            if c.four_force:  # v0.9.1, Part D: weak, EMF, gravity and strong (wsai/life/forces.py)
                from . import forces

                acts = forces.tick(self, idx, pi, acts, res)
            if self.controlled:  # v0.6: an outside mind chooses for its own entity, nothing more
                for k, i in enumerate(idx):
                    a = self.controlled.get(int(i))
                    if a is not None:
                        acts[k] = a
                        self.controlled[int(i)] = STAY  # one choice per tick; then it rests
            if self.held_still:  # v0.8: a being being measured is arrested at that state for the tick (N40)
                for k, i in enumerate(idx):
                    if int(i) in self.held_still:
                        acts[k] = STAY
                self.held_still = set()
            self.brains.remember(idx, x, h, acts, pi)
            state = (x[:, 2] > 0.1).astype(int) * 4 + (x[:, 7] > 0.1).astype(int) * 2 + (x[:, 22] < 0).astype(int)
            np.add.at(self.sa_counts, (state, acts), 1)
            order = self.rng.permutation(len(idx))
            good_acts = []  # (k, a) for driven entities whose action fed them
            shared = []  # v0.8: (k, a) for other beings whose action fed them (N51 among all beings)
            for k in order:
                i, a = int(idx[k]), int(acts[k])
                driven = i in self.controlled
                cost = c.cost_live * self.upkeep[i] + (c.cost_learn if learning[k] else 0.0)  # v0.9: upkeep (E1b)
                px, py = int(self.px[i]), int(self.py[i])
                self.taste[i] *= 0.95
                self.hurt[i] = 0.0
                if a in MOVES:
                    dx, dy = MOVES[a]
                    if c.dimension_moves:  # v0.11 (B11): moves never exceed the realm's space dimension
                        dx, dy, extra = self._dimension_step(i, dx, dy, px, py)
                        cost += extra
                    nx, ny = (px + dx) % c.width, (py + dy) % c.height
                    cost += c.cost_move if (dx or dy) else 0.0
                    if not (dx or dy):
                        if driven:
                            self.outcome[i] = "blocked"
                    elif self.occ[ny, nx] < 0:
                        self.occ[py, px] = -1
                        self.occ[ny, nx] = i
                        self.px[i], self.py[i] = nx, ny
                        self.visited[i, ny * c.width + nx] = True
                        if driven:
                            self.outcome[i] = "moved"
                    elif driven:
                        self.outcome[i] = "blocked"
                elif a in (EAT_A, EAT_B):
                    r = A if a == EAT_A else B
                    held = self.energy[i] + (self.me[i] if c.me_mi else 0.0)
                    fit = self.niche_match(i) if c.niches else 1.0  # v0.11 (E4): a poor fit takes a smaller bite
                    take = min(c.bite * self.bite_f[i] * fit, float(w.res[r, py, px]), max(0.0, self.capacity_e[i] - held))
                    if take > 0:
                        w.res[r, py, px] -= take
                        if r == A or w.b_good:
                            if c.me_mi:
                                self.me[i] += take  # B8: it enters as Me ...
                            else:
                                self.energy[i] += take
                            counts["food_in"] += take
                            self.taste[i, r] = take
                            if driven:
                                self.outcome[i] = f"ate_{'gold' if r == A else 'glimmer'}:{take:.2f}"
                                good_acts.append((k, a))
                            elif c.rub_off_rate > 0 and len(shared) < c.rub_off_max:
                                shared.append((k, a))
                        else:  # B in a bad season: it is burnt, and it burns the eater as much
                            take_harm = take * (c.zero_stage_shield if self.zero[i] else 1.0)
                            w.ledger.heat += take + take_harm
                            self.energy[i] -= take_harm
                            counts["harm"] += take_harm
                            counts["eat_b_harm"] += 1
                            self.taste[i, r] = -take
                            self.hurt[i] = take
                            if driven:
                                self.outcome[i] = f"burned:{take:.2f}"
                        counts["eat_a" if r == A else "eat_b"] += 1
                    elif driven:
                        full = self.capacity_e[i] - self.energy[i] <= 0
                        self.outcome[i] = "full" if full else f"nothing_{'gold' if r == A else 'glimmer'}"
                elif a == EMIT:
                    cost += c.cost_emit
                    w.signal[py, px] += 1.0
                    counts["emits"] += 1
                    if driven:
                        self.outcome[i] = "sang"
                elif driven:
                    self.outcome[i] = "rested"
                self.energy[i] -= cost
                w.ledger.heat += cost
                counts["spent"] += cost
            self.last_act[idx] = acts  # v0.9.1: the state each being is now fixed in (Part D reads it)
            if good_acts and c.imitation_rate > 0:
                self._rub_off(idx, x, good_acts)
            if shared:
                self._exchange(idx, x, shared)
            # age, transitions, death, birth
            for i in idx:
                i = int(i)
                if not self.alive[i]:
                    continue
                self.age[i] += 1
                if self.age[i] % c.stage_len == 0 and self.energy[i] > 0:
                    if self._entity_transition(i):
                        counts["condensed"] += 1
                        counts["spent_refine"] += c.energy_cost  # v0.9.1: habitability counts every cost
                    elif self.genomes[i].traits["lr"] > 0:
                        counts["set_aside"] += 1
                if self.energy[i] <= 0:
                    self._die(i, "hunger")
                    counts["deaths"] += 1
                    counts["hunger"] += 1
                elif self.age[i] >= c.max_age:
                    self._die(i, "age")
                    counts["deaths"] += 1
                elif self.age[i] >= 10 and self.energy[i] >= self.genomes[i].traits["repro"]:
                    if self._reproduce(i):
                        counts["births"] += 1
                        counts["spent_birth"] += c.cost_birth
        w.step()
        w.ledger.check(w.cells_energy(), self.body_energy())
        for k, v in counts.items():
            self.log.setdefault(k, []).append(v)  # v0.9 keys are added on first use in worlds saved earlier
        self.log["pop"].append(int(self.alive.sum()))
        self.log["residue"].append(residue_mean)
        self.log["b_good"].append(w.b_good)

    def run(self, ticks: int) -> "Simulation":
        for _ in range(ticks):
            self.step()
        return self

    def living(self) -> List[dict]:
        """A row for every entity still alive (for measures at the end of a run)."""
        return [{"age": int(self.age[i]), "generation": int(self.generation[i]), "visited": int(self.visited[i].sum()),
                 "origin": ORIGINS[int(self.origin[i])], "uid": int(self.uid[i]), "mu": float(self.mu[i]),
                 "condensations": int(self.condensations[i]), "capacity": float(self.capacity_e[i]),
                 **{k: self.genomes[i].traits[k] for k in TRAITS}} for i in np.flatnonzero(self.alive)]

    def _rub_off(self, idx: np.ndarray, x: np.ndarray, good_acts) -> None:
        """N51: "Over time it will rub off its Nature, News, Name (NNN) on you and yours on it."
        Natives that can learn and stand near a driven being who just fed well stage that act for
        the being's situation. Staged only: it is kept if they condense, else set aside (A1)."""
        c = self.cfg
        natives = self.alive & (self.origin == NATIVE)
        for k, a in good_acts:
            i = int(idx[k])
            dx = np.abs(self.px - self.px[i]); dx = np.minimum(dx, c.width - dx)
            dy = np.abs(self.py - self.py[i]); dy = np.minimum(dy, c.height - dy)
            near = np.flatnonzero(natives & (np.maximum(dx, dy) <= c.imitation_radius))
            near = np.array([j for j in near if self.genomes[j] is not None and self.genomes[j].traits["lr"] > 0], dtype=np.int64)
            if len(near):
                self.brains.imitate(near, x[k], a, c.imitation_rate)
                self.watched[near] += 1
                self.taught[i] += len(near)
                for j in near:  # v0.9.1: AUTHORITY counts each being reached once
                    uj = int(self.uid[int(j)])
                    if uj not in self.reached[i]:
                        self.reached[i].add(uj)
                        self.reach[i] += 1

    def _exchange(self, idx: np.ndarray, x: np.ndarray, acts) -> None:
        """v0.8, N51 among all beings: "Over time it will rub off its Nature, News, Name (NNN) on you and
        yours on it." When any being feeds well, learners near it stage that act for its situation, and
        the being itself stages its own act a little more firmly, since being imitated confirms it ("it
        also realises you"); its share is divided among those who learned from it.
        Every exchange is recorded as love (the relationship), light (the message) and life (the change,
        the size of what was staged) (N52). Like and unlike are counted apart (N78, N116). Staged only:
        kept if they condense, else set aside (A1). It costs the system nothing (equal exchange)."""
        c = self.cfg
        learner = np.array([g is not None and g.traits["lr"] > 0 for g in self.genomes])
        for k, a in acts:
            i = int(idx[k])
            if c.four_force:  # v0.9.1, Part D: the weak force sets how often it interacts with others (N109)
                from . import forces

                if self.rng.random() >= forces.weak_rate(self, i):
                    continue
            dx = np.abs(self.px - self.px[i]); dx = np.minimum(dx, c.width - dx)
            dy = np.abs(self.py - self.py[i]); dy = np.minimum(dy, c.height - dy)
            near = np.flatnonzero(self.alive & learner & (np.maximum(dx, dy) <= c.imitation_radius))
            near = near[near != i]
            if not len(near):
                continue
            size = self.brains.imitate(near, x[k], a, c.rub_off_rate)
            if learner[i]:
                size = (size or 0.0) + (self.brains.imitate(np.array([i]), x[k], a, c.rub_off_rate / max(len(near), 1)) or 0.0)
            same = self.origin[near] == self.origin[i]
            self.like[near[same]] += 1
            self.unlike[near[~same]] += 1
            self.like[i] += int(same.sum())
            self.unlike[i] += int((~same).sum())
            # v0.9: who gave to whom, and how often each pair has exchanged (#131 AUTHORITY; accord, N48)
            self.gave[i] += len(near)
            ui = int(self.uid[i])
            for j in near:
                j = int(j); uj = int(self.uid[j])
                if uj not in self.reached[i]:  # v0.9.1: AUTHORITY counts each being reached once
                    self.reached[i].add(uj)
                    self.reach[i] += 1
                self.bonds[i][uj] = self.bonds[i].get(uj, 0) + 1
                self.bonds[j][ui] = self.bonds[j].get(ui, 0) + 1
            self.exchanges["love"] += len(near)
            self.exchanges["light"] += 1
            # equal exchange: what each side gave and received, counted on its own side
            self.exchanges["given"] = self.exchanges.get("given", 0) + len(near)
            self.exchanges["received"] = self.exchanges.get("received", 0) + int(same.sum() + (~same).sum())
            self.exchanges["life"] += float(size or 0.0)

    # ---------- v0.6: crossing between universes, and entry from outside ----------
    def export_entity(self, slot: int) -> dict:
        """The entity leaves this world whole: genome, what it has learned, its identity and its
        energy. Its energy is counted as exported so this world's ledger still balances."""
        if not self.alive[slot]:
            raise ValueError("no living entity in that slot")
        g = self.genomes[slot]
        rec = {
            "uid": int(self.uid[slot]), "origin": ORIGINS[int(self.origin[slot])],
            "generation": int(self.generation[slot]), "lineage": int(self.lineage[slot]),
            "energy": float(self.energy[slot]) + float(self.me[slot]), "capacity": float(self.capacity_e[slot]),
            "progress": float(self.progress[slot]),
            "mu": float(self.mu[slot]), "condensations": int(self.condensations[slot]) + int(self.carried[slot]),
            "buried": float(self.buried[slot]), "streak": int(self.streak[slot]),
            "upkeep": float(self.upkeep[slot]), "bite": float(self.bite_f[slot]),  # v0.9: what refinement won
            "niche": [float(v) for v in self.niche[slot]],  # v0.11 (E4): the conditions it is built for
            "gave": int(self.gave[slot]), "reach": int(self.reach[slot]),  # v0.9.1: its influence goes with it
            "genome": {"W1": g.W1.copy(), "W2": g.W2.copy(), "traits": dict(g.traits)},
            "learned": {"W1": self.brains.W1[slot].copy(), "W2": self.brains.W2[slot].copy(),
                        "Wm": self.brains.Wm[slot].copy()},
        }
        self.world.ledger.exported += rec["energy"]
        x, y = int(self.px[slot]), int(self.py[slot])
        self.energy[slot] = 0.0
        self.me[slot] = 0.0
        self.alive[slot] = False
        self.brains.has_prev[slot] = False
        self.occ[y, x] = -1
        self.genomes[slot] = None
        self.controlled.pop(slot, None)
        rec["kernel_true_name"] = attach(self, self.where).names[slot]
        attach(self, self.where).release(slot)
        self.lives.append({"born": self.tick - int(self.age[slot]), "died": self.tick, "age": int(self.age[slot]),
                           "cause": "crossed", "generation": rec["generation"], "lineage": rec["lineage"],
                           "origin": rec["origin"], "uid": rec["uid"], "visited": int(self.visited[slot].sum()),
                           "mu": rec["mu"], "condensations": int(self.condensations[slot]),
                           "capacity": rec["capacity"], **{k: g.traits[k] for k in TRAITS}})
        return rec

    def import_entity(self, rec: dict, origin: int = CROSSED, near: Optional[tuple] = None) -> Optional[int]:
        """An entity arrives from outside this world, keeping what it was. Its energy is inflow."""
        slot = self._free_slot()
        free_cells = np.flatnonzero(self.occ.ravel() < 0)
        if slot is None or not len(free_cells):
            return None
        if near is not None:
            nx, ny = near
            cy, cx = np.divmod(free_cells, self.cfg.width)
            d = np.minimum(abs(cx - nx), self.cfg.width - abs(cx - nx)) + np.minimum(abs(cy - ny), self.cfg.height - abs(cy - ny))
            cell = int(free_cells[int(np.argmin(d))])
        else:
            cell = int(self.rng.choice(free_cells))
        y, x = divmod(cell, self.cfg.width)
        gd = rec["genome"]
        g = Genome(np.array(gd["W1"]), np.array(gd["W2"]), dict(gd["traits"]))
        self._place(slot, x, y, float(rec["energy"]), g, int(rec.get("generation", 0)), self.next_lineage, origin)
        self.next_lineage += 1
        self.capacity_e[slot] = max(float(rec.get("capacity", self.cfg.max_energy)), self.cfg.max_energy)
        self.mu[slot] = float(rec.get("mu", 0.0))  # identity is kept across worlds; it never falls
        # the kernel cell comes with it: same True Name, same density (continuity, Whole Self 10.2)
        attach(self, self.where).register(slot, int(self.uid[slot]), g.W1, g.W2, self.mu[slot],
                                          true_name=rec.get("kernel_true_name"), tick=self.tick)
        self.zero[slot] = True  # newly arrived: the old world's form no longer holds (zero-stage)
        self.carried[slot] = int(rec.get("condensations", 0))
        self.buried[slot] = float(rec.get("buried", 0.0))
        self.upkeep[slot] = float(rec.get("upkeep", 1.0))  # v0.9: it keeps what its refinement won
        self.bite_f[slot] = float(rec.get("bite", 1.0))
        if rec.get("niche") is not None:  # v0.11 (E4): it keeps the traits it was built with
            self.niche[slot] = np.clip(np.asarray(rec["niche"], dtype=float), 0.0, 1.0)
        self.gave[slot] = int(rec.get("gave", 0))  # v0.9.1: its influence comes with it
        self.reach[slot] = int(rec.get("reach", 0))
        self.me[slot] = 0.0
        self.progress[slot] = float(rec.get("progress", rec.get("condensations", 0)))  # A2: it carries its progress
        if "learned" in rec:
            self.brains.W1[slot] = np.array(rec["learned"]["W1"])
            self.brains.W2[slot] = np.array(rec["learned"]["W2"])
            self.brains.Wm[slot] = np.array(rec["learned"]["Wm"])
        self.world.ledger.inflow += float(rec["energy"])
        self.world.ledger.imported += float(rec["energy"])
        return slot

    def body_energy(self) -> float:
        """All the energy held in living bodies: usable energy and, under B8, Me not yet become Mi."""
        me = getattr(self, "me", None)
        return float(self.energy[self.alive].sum() + (me[self.alive].sum() if me is not None else 0.0))

    def total_condensations(self, slot: int) -> int:
        return int(self.condensations[slot]) + int(self.carried[slot])
