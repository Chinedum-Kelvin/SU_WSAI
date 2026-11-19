"""Entities: genome, senses, actions, metabolism, birth, death, and the world's history.

An entity is born with a genome: its starting brain, how fast it learns, how curious
it is, when it reproduces, and how much its children vary. Nothing teaches it. It
learns in life from what happens to it, and its line evolves across generations.

Senses (23): bias, own energy; resource A and B here and in the four neighbours;
signal here and in the four neighbours; whether each neighbour is occupied; and the
taste of its last meal of A and of B.
Actions (8): stay, north, east, south, west, eat A, eat B, emit a signal.
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import Dict, List, Optional

import numpy as np

from .brain import Brains
from .world import A, B, World

STAY, NORTH, EAST, SOUTH, WEST, EAT_A, EAT_B, EMIT = range(8)
MOVES = {NORTH: (0, -1), EAST: (1, 0), SOUTH: (0, 1), WEST: (-1, 0)}
N_IN, N_ACT = 23, 8
TRAITS = ("lr", "curiosity", "repro", "sigma")
TRAIT_RANGE = {"lr": (0.0, 0.1), "curiosity": (0.0, 2.0), "repro": (4.0, 14.0), "sigma": (0.005, 0.3)}


@dataclass(frozen=True)
class Conditions:
    """Which faculties are switched on. The experiment compares these."""

    learn: bool = True  # learning in life
    curiosity: bool = True  # self-reward for surprise
    evolve: bool = True  # children vary from their parent
    inherit: bool = True  # children inherit at all (off = every child is a random stranger)

    @staticmethod
    def named(name: str) -> "Conditions":
        return {
            "full": Conditions(),
            "no_curiosity": Conditions(curiosity=False),
            "evolution_only": Conditions(learn=False, curiosity=False),
            "random": Conditions(learn=False, curiosity=False, evolve=False, inherit=False),
        }[name]


@dataclass
class LifeConfig:
    width: int = 32
    height: int = 32
    hidden: int = 16
    capacity: int = 400
    initial: int = 60
    floor: int = 8  # if fewer live, strangers arrive (their energy counts as inflow)
    season: int = 150
    patches: tuple = (3, 6)  # A is scarce; B is plentiful but turns harmful in bad seasons
    radius: float = 2.5
    cap: float = 1.0
    regrow: float = 0.03
    signal_decay: float = 0.1
    bite: float = 0.5
    start_energy: float = 3.0
    max_energy: float = 20.0
    max_age: int = 800
    cost_live: float = 0.015
    cost_move: float = 0.01
    cost_emit: float = 0.02
    cost_learn: float = 0.004
    cost_birth: float = 0.5
    reward_scale: float = 1.0
    conditions: Conditions = field(default_factory=Conditions)


@dataclass
class Genome:
    W1: np.ndarray
    W2: np.ndarray
    traits: Dict[str, float]


class Simulation:
    def __init__(self, cfg: LifeConfig, seed: int):
        self.cfg = cfg
        self.rng = np.random.default_rng(seed)
        c = cfg
        self.world = World(c.width, c.height, self.rng, patches=c.patches, radius=c.radius, cap=c.cap,
                           regrow=c.regrow, signal_decay=c.signal_decay)
        M = c.capacity
        self.brains = Brains(M, N_IN, c.hidden, N_ACT)
        self.alive = np.zeros(M, dtype=bool)
        self.energy = np.zeros(M)
        self.age = np.zeros(M, dtype=np.int64)
        self.px = np.zeros(M, dtype=np.int64)
        self.py = np.zeros(M, dtype=np.int64)
        self.taste = np.zeros((M, 2))
        self.reward = np.zeros(M)
        self.generation = np.zeros(M, dtype=np.int64)
        self.lineage = np.zeros(M, dtype=np.int64)
        self.visited = np.zeros((M, c.height * c.width), dtype=bool)
        self.genomes: List[Optional[Genome]] = [None] * M
        self.occ = np.full((c.height, c.width), -1, dtype=np.int64)
        self.tick = 0
        self.next_lineage = 0
        # the world's history and the measures read from it
        self.history: List[dict] = []
        self.log: Dict[str, list] = {k: [] for k in (
            "pop", "eat_a", "eat_b", "eat_b_harm", "food_in", "harm", "births", "deaths", "immigrants",
            "surprise", "emits", "b_good")}
        self.lives: List[dict] = []  # one row per finished life
        self.sa_counts = np.zeros((8, N_ACT), dtype=np.int64)  # (sensed state, action) counts
        for _ in range(c.initial):
            self._spawn_stranger(count_inflow=False)
        self.world.ledger.initial = self.world.cells_energy() + float(self.energy[self.alive].sum())

    # ---------- genomes ----------
    def _random_genome(self) -> Genome:
        H = self.cfg.hidden
        t = {k: float(self.rng.uniform(*TRAIT_RANGE[k])) for k in TRAITS}
        return self._apply_conditions(Genome(self.rng.normal(0, 0.5, (H, N_IN)), self.rng.normal(0, 0.5, (N_ACT, H)), t))

    def _apply_conditions(self, g: Genome) -> Genome:
        cond = self.cfg.conditions
        if not cond.learn:
            g.traits["lr"] = 0.0
        if not cond.curiosity:
            g.traits["curiosity"] = 0.0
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

    def _place(self, slot: int, x: int, y: int, energy: float, g: Genome, gen: int, lineage: int) -> None:
        self.alive[slot] = True
        self.energy[slot] = energy
        self.age[slot] = 0
        self.px[slot], self.py[slot] = x, y
        self.taste[slot] = 0.0
        self.reward[slot] = 0.0
        self.generation[slot] = gen
        self.lineage[slot] = lineage
        self.visited[slot] = False
        self.visited[slot, y * self.cfg.width + x] = True
        self.genomes[slot] = g
        self.brains.reset(slot, g.W1.copy(), g.W2.copy())
        self.occ[y, x] = slot

    def _spawn_stranger(self, count_inflow: bool = True) -> bool:
        slot = self._free_slot()
        free_cells = np.flatnonzero(self.occ.ravel() < 0)
        if slot is None or not len(free_cells):
            return False
        cell = int(self.rng.choice(free_cells))
        y, x = divmod(cell, self.cfg.width)
        self._place(slot, x, y, self.cfg.start_energy, self._random_genome(), 0, self.next_lineage)
        self.next_lineage += 1
        if count_inflow:
            self.world.ledger.inflow += self.cfg.start_energy
        return True

    def _die(self, slot: int, cause: str) -> None:
        x, y = int(self.px[slot]), int(self.py[slot])
        e = float(self.energy[slot])
        if e > 0:
            self.world.res[A, y, x] += e  # the body returns to the ground as food
        else:
            self.world.ledger.heat += e  # a debt (negative energy) was already counted as heat
        self.energy[slot] = 0.0
        g = self.genomes[slot]
        self.lives.append({
            "born": self.tick - int(self.age[slot]), "died": self.tick, "age": int(self.age[slot]), "cause": cause,
            "generation": int(self.generation[slot]), "lineage": int(self.lineage[slot]),
            "visited": int(self.visited[slot].sum()), **{k: g.traits[k] for k in TRAITS}})
        self.alive[slot] = False
        self.brains.has_prev[slot] = False
        self.occ[y, x] = -1
        self.genomes[slot] = None

    def _reproduce(self, slot: int) -> bool:
        c = self.cfg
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
        self._place(child, cx, cy, give, g, int(self.generation[slot]) + 1, int(self.lineage[slot]))
        return True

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
        if self.tick % c.season == 0:
            w.new_season()
        idx = np.flatnonzero(self.alive)
        counts = dict(eat_a=0, eat_b=0, eat_b_harm=0, food_in=0.0, harm=0.0, births=0, deaths=0, immigrants=0, emits=0)
        surprise_mean = 0.0
        if len(idx):
            x = self._senses(idx)
            h, pi = self.brains.forward(idx, x)
            lr = np.array([self.genomes[i].traits["lr"] for i in idx])
            cur = np.array([self.genomes[i].traits["curiosity"] for i in idx])
            s = self.brains.learn(idx, x, h, self.reward[idx] * c.reward_scale, lr, cur)
            surprise_mean = float(s.mean())
            learning = lr > 0
            cum = pi.cumsum(axis=1)
            acts = (cum < self.rng.random((len(idx), 1))).sum(axis=1).clip(0, N_ACT - 1)
            self.brains.remember(idx, x, h, acts, pi)
            # sensed state for behavioural measures: A here?, B here?, did B last taste bad?
            state = (x[:, 2] > 0.1).astype(int) * 4 + (x[:, 7] > 0.1).astype(int) * 2 + (x[:, 22] < 0).astype(int)
            np.add.at(self.sa_counts, (state, acts), 1)
            order = self.rng.permutation(len(idx))
            for k in order:
                i, a = int(idx[k]), int(acts[k])
                before = self.energy[i]
                cost = c.cost_live + (c.cost_learn if learning[k] else 0.0)
                px, py = int(self.px[i]), int(self.py[i])
                if a in MOVES:
                    dx, dy = MOVES[a]
                    nx, ny = (px + dx) % c.width, (py + dy) % c.height
                    cost += c.cost_move
                    if self.occ[ny, nx] < 0:
                        self.occ[py, px] = -1
                        self.occ[ny, nx] = i
                        self.px[i], self.py[i] = nx, ny
                        self.visited[i, ny * c.width + nx] = True
                elif a in (EAT_A, EAT_B):
                    r = A if a == EAT_A else B
                    take = min(c.bite, float(w.res[r, py, px]), max(0.0, c.max_energy - self.energy[i]))
                    if take > 0:
                        w.res[r, py, px] -= take
                        if r == A or w.b_good:
                            self.energy[i] += take
                            counts["food_in"] += take
                            self.taste[i, r] = take
                        else:  # B in a bad season: it is burnt, and it burns the eater as much
                            w.ledger.heat += 2 * take
                            self.energy[i] -= take
                            counts["harm"] += take
                            counts["eat_b_harm"] += 1
                            self.taste[i, r] = -take
                        counts["eat_a" if r == A else "eat_b"] += 1
                elif a == EMIT:
                    cost += c.cost_emit
                    w.signal[py, px] += 1.0
                    counts["emits"] += 1
                self.energy[i] -= cost
                w.ledger.heat += cost
                self.reward[i] = self.energy[i] - before
                self.taste[i] *= 0.95
            # age, death, birth
            for i in idx:
                i = int(i)
                if not self.alive[i]:
                    continue
                self.age[i] += 1
                if self.energy[i] <= 0:
                    self._die(i, "hunger")
                    counts["deaths"] += 1
                elif self.age[i] >= c.max_age:
                    self._die(i, "age")
                    counts["deaths"] += 1
                elif self.age[i] >= 10 and self.energy[i] >= self.genomes[i].traits["repro"]:
                    if self._reproduce(i):
                        counts["births"] += 1
        while self.alive.sum() < c.floor and self._spawn_stranger():
            counts["immigrants"] += 1
        w.step()
        w.ledger.check(w.cells_energy(), float(self.energy[self.alive].sum()))
        for k, v in counts.items():
            self.log[k].append(v)
        self.log["pop"].append(int(self.alive.sum()))
        self.log["surprise"].append(surprise_mean)
        self.log["b_good"].append(w.b_good)

    def run(self, ticks: int) -> "Simulation":
        for _ in range(ticks):
            self.step()
        return self

    def living(self) -> List[dict]:
        """A row for every entity still alive (for measures at the end of a run)."""
        return [{"age": int(self.age[i]), "generation": int(self.generation[i]), "visited": int(self.visited[i].sum()),
                 **{k: self.genomes[i].traits[k] for k in TRAITS}} for i in np.flatnonzero(self.alive)]
