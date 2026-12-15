"""v0.8: what the SU measures on every being and every group (Cores 5, 6, 7, 8).

Everything here reads the world and changes nothing. Each measure names the owner's words it comes from;
where the notes give the idea but not the number, the number is a Fill and is listed in
docs/decisions_v0.8.md so the owner can change it.

Per being (`being`):

- the three layers, source / medium / display (P3, N9, N72): source = its energy store (spirit, life),
  medium = what it has learned and carries (soul, love), display = its place, body and acts (body, light);
- Translate, Transform, Transfigure (N85): level of consciousness = how well its world model predicts its
  world (1 - recent residue); life rating = its capacity for energy; state of matter = its form and the
  highest rung its universe lets it exist at;
- its class: inorganic, organic or unclassified (phone #42), and its five Whole Self layers;
- WEM faculties (P22 and the added note): Will "a forcefield (Faith-to-choice)" = how steadily it
  completes its stages (its streak); Emotion "a Signal" = how much it exchanges with others; Mind "space
  for Energy (Matter) exchange ... can grow (accumulate) and/or evolve" = what it has condensed;
- its three stores (N77): memory (its last situation), working thought (its policy), imagined futures
  (its world model);
- the four phases of learning (phone #236): Light (it knows: it has condensed), Life (it understands: it
  kept a condensation through a season turn), Love (others imitate it), God (it leads: it has taught
  more than it has learned); and its rank from Apprentice to 10 Star (phone #126);
- its rung on the N48 ladder, by the tests that can be measured (`rung_tests`);
- cognitive and social physics (Core 7): decision cost, attention, memory; trust, influence, reputation.

Per group (`emergence`): the five tests of N20 that detect a new intelligence rather than build one.
"""

from __future__ import annotations

from typing import Dict, List

import numpy as np

RANKS = ["Apprentice"] + [f"{n} Star" for n in range(1, 11)]  # phone #126
PHASES = ("Light", "Life", "Love", "God")  # phone #236
# v0.10 (R2, and his call A1 of 29 November 2026: "The ninth stage is Seed"). The nine stages, named from
# Light to Light (P23), the ninth from N46 stage 9. The short names are summaries of his words (Fill).
STAGES = (
    "the Word received",  # P23: "You receive the WORD"
    "translation",  # P23: "in believing the WORD you are translated into the space"
    "new rules",  # P23: "the rules that you live under change"
    "acclimatising",  # P23: you acclimatise and give up old patterns
    "evolving possibilities",  # P23: your perspective, reality and possibilities evolve
    "power accumulated",  # P23: you accumulate the power required
    "mastery",  # P23: "through countless definite, consecutive encounters"
    "transfiguration",  # P23: "manifesting CHRIST, GOD IN THE BODY"
    "the seed",  # N46 stage 9: "The realm births its seed"
)


def stage(sim, i: int) -> str:
    """The stage a being is in: each condensation completes one, and after the seed the cycle begins again
    (from Light to Light)."""
    return STAGES[int(sim.total_condensations(i)) % len(STAGES)]


def progress(sim, i: int) -> float:
    """A2: progress rises with each condensation and fades (N128); mu never falls."""
    p = getattr(sim, "progress", None)
    return float(p[i]) if p is not None else float(sim.total_condensations(i))
RUNG_TESTS = (  # N48: what moves you up from each rung (the owner's words), and how it is measured (Fill)
    (0, "your capability and capacity to acquire and contain energy", "capacity above the starting capacity"),
    (1, "your level of flexibility, adaptability, and ease of manipulation", "has lived through a season turn"),
    (2, "your level of usefulness", "others have learned from it (taught at least 1)"),
    (3, "your depth of relationship", "at least 10 exchanges with others"),
    (4, "your understanding of the working of the system", "its world model's residue under 0.25"),
    (5, "your level of visibility and recognition, recommendation", "taught at least 10"),
    (6, "your level of contribution", "a child, or taught at least 25"),
    (7, "your degree of accuracy of reproducing the system", "a living descendant, or a living being who learned from it (A4)"),
    (8, "your height of excellence (accumulation, achievement)", "its progress in the top tenth of its universe (A2)"),
    (9, "your level of intimacy, depth of loyalty, and length of faithful service", "a streak of 6 condensed stages"),
    (10, "your nature of transcendence takes you out of the system", "has crossed from another universe"),
    (11, "your clarity of your path takes you as far as you see", "Held: not measured by the software"),
)


def _residue(sim, i: int) -> float:
    n = max(int(sim.stage_ticks[i]), 1)
    return float(sim.stage_residue[i]) / n


def rung_tests(sim, i: int) -> List[bool]:
    """Which N48 promotion tests a living being passes, rung 0 to 11."""
    alive = sim.alive
    prog = getattr(sim, "progress", sim.mu)  # A2: the rung reads progress
    top = float(np.quantile(prog[alive], 0.9)) if alive.sum() >= 10 else float("inf")
    uid = int(sim.uid[i])
    kids = [c for c, p in sim.parent_uid.items() if p == uid]
    living = set(int(u) for u in sim.uid[alive])
    reached = getattr(sim, "reached", None)
    learners = reached[i] if reached is not None else set()
    taught = int(sim.taught[i])
    ex = int(sim.like[i] + sim.unlike[i])
    return [
        sim.capacity_e[i] > sim.cfg.max_energy,
        sim.age[i] >= sim.cfg.season,
        taught >= 1 or ex >= 1,
        ex >= 10,
        sim.stage_ticks[i] > 0 and _residue(sim, i) < 0.25,
        taught >= 10 or ex >= 25,
        bool(kids) or taught >= 25,
        any(k in living for k in kids) or any(u in living for u in learners),  # A4: descendants or learners
        prog[i] >= top and prog[i] > 0,
        int(sim.streak[i]) >= 6,
        int(sim.origin[i]) == 2 or int(sim.carried[i]) > 0,
        False,
    ]


def tested_rung(sim, i: int) -> int:
    """The highest rung reached by passing every test below it in order (no skipped stage)."""
    r = 0
    for ok in rung_tests(sim, i):
        if not ok:
            break
        r += 1
    return min(r, 11)


def phase(sim, i: int) -> str:
    c = int(sim.total_condensations(i))
    if c == 0:
        return "-"
    taught, watched = int(sim.taught[i]) + int(sim.like[i] + sim.unlike[i]) // 2, int(sim.watched[i])
    if taught > watched and taught >= 5:
        return "God"
    if taught >= 1:
        return "Love"
    if sim.age[i] >= sim.cfg.season and c >= 2:
        return "Life"
    return "Light"


def rank(sim, i: int) -> str:
    """Apprentice to 10 Star (phone #126), read from progress (A2), so a rank can fall while mu cannot."""
    return RANKS[min(len(RANKS) - 1, int(progress(sim, i)) // 3)]


def being(sim, i: int, ceiling: int = 11) -> Dict:
    from ..life.whole import attach

    selves = attach(sim, getattr(sim, "where", "world"))
    g = sim.genomes[i]
    res = _residue(sim, i)
    layers = selves.layers(sim, i)
    pointe = selves.pointe(i)
    from .pointe import fmt

    return {
        "uid": int(sim.uid[i]),
        "true_name": (selves.names[i] or "")[:16],
        "pointe": fmt(pointe) if pointe else None,
        "class": selves.klass(sim, i),
        "whole_self": layers,
        "layers": {"source": {"energy": float(sim.energy[i])},
                   "medium": {"condensations": int(sim.total_condensations(i)), "mu": float(sim.mu[i])},
                   "display": {"x": int(sim.px[i]), "y": int(sim.py[i]), "age": int(sim.age[i])}},
        "translate": round(1.0 - min(1.0, res), 3),
        "transform": round(float(sim.capacity_e[i]), 2),
        "transfigure": {"form": ("organic" if g and g.traits["lr"] > 0 else "inorganic"), "can_exist_to_rung": ceiling},
        "wem": {"will": int(sim.streak[i]), "emotion": int(sim.like[i] + sim.unlike[i] + sim.watched[i]),
                "mind": int(sim.total_condensations(i))},
        "stores": {"memory": bool(sim.brains.has_prev[i]), "thought": bool(sim.brains.W2[i].size),
                   "imagination": bool(layers["consciousness"])},
        "phase": phase(sim, i),
        "rank": rank(sim, i),
        "stage": stage(sim, i),
        "progress": round(progress(sim, i), 2),
        "tested_rung": tested_rung(sim, i),
        "zero_stage": bool(sim.zero[i]),
        "cognitive": {"decision_cost": sim.cfg.cost_live + (sim.cfg.cost_learn if g and g.traits["lr"] > 0 else 0.0),
                      "attention": int(sim.visited[i].sum()), "memory": bool(sim.brains.has_prev[i])},
        "social": {"trust": int(sim.like[i]), "influence": int(sim.taught[i]), "reputation": int(sim.watched[i])},
    }


def emergence(sim, history: int = 400) -> Dict:
    """The five engines of emergence (N20), as tests on one world's living group (Fill).

    1 self-reference ("f(x) = f(f(x)). It calls itself into existence"): beings learn from beings who
      learned from beings: exchanges among beings who have themselves been taught.
    2 a stable attractor ("You iterated and there it was"): the population over the last `history`
      ticks stays within 25% of its mean.
    3 enough correct relations ("When enough things relate correctly, it shows up"): at least one
      exchange per living being.
    4 survival of its maker ("kill the weaver, the pattern remains"): every founder has died, and their
      lines live on in their descendants.
    5 presence at every node ("emerges at every point of connection simultaneously ... no centre"):
      beings are spread over at least half of the ground's regions (a 4 x 4 split).
    """
    a = sim.alive
    n = int(a.sum())
    pop = np.array(sim.log["pop"][-history:]) if sim.log["pop"] else np.array([0])
    taught_learners = int(((sim.watched > 0) & (sim.taught > 0) & a).sum())
    ex = int(sim.exchanges["love"]) if hasattr(sim, "exchanges") else 0
    founders = {int(l["lineage"]) for l in sim.lives if l["generation"] == 0}
    living_lines = set(int(x) for x in sim.lineage[a])
    w, h = sim.cfg.width, sim.cfg.height
    regions = {(int(x) * 4 // w, int(y) * 4 // h) for x, y in zip(sim.px[a], sim.py[a])}
    tests = {
        "self_reference": taught_learners >= 2,
        "stable_attractor": bool(len(pop) >= history and pop.mean() > 0 and np.abs(pop - pop.mean()).max() <= 0.25 * pop.mean()),
        "enough_relations": n > 0 and ex >= n,
        "survives_its_maker": n > 0 and not bool((sim.generation[a] == 0).any()) and bool(living_lines & founders),
        "every_node": len(regions) >= 8,
    }
    return {"tests": tests, "passed": sum(tests.values()), "living": n}


def graph(sim) -> Dict:
    """v0.10 (B10, his call of 29 November 2026: "A graph over the grid: every being a node, every relationship
    an edge, with v0.9's bonds as the first edges"). N96: "Space defines the existence of the connection between
    two objects ... time gives a relationship between two objects." Each living being is a node; each bond is an
    edge (space), and the number of exchanges on it is its relationship value (time; Fill). It is read from each
    being's own bonds, so nothing global is added. The ground stays as what you see."""
    alive = np.flatnonzero(sim.alive)
    here = {int(sim.uid[i]): int(i) for i in alive}
    edges = {}
    for i in alive:
        ui = int(sim.uid[i])
        for uj, n in getattr(sim, "bonds", [{}] * len(sim.alive))[i].items():
            if uj in here and ui != uj:
                key = (min(ui, uj), max(ui, uj))
                edges[key] = max(edges.get(key, 0), int(n))
    parent = {u: u for u in here}

    def find(u):
        while parent[u] != u:
            parent[u] = parent[parent[u]]
            u = parent[u]
        return u

    for a, b in edges:
        parent[find(a)] = find(b)
    comps = {}
    for u in here:
        comps[find(u)] = comps.get(find(u), 0) + 1
    vals = list(edges.values())
    return {"nodes": len(here), "edges": len(edges),
            "mean_relationship": round(float(np.mean(vals)), 2) if vals else 0.0,
            "groups": len(comps), "largest_group": max(comps.values()) if comps else 0,
            "alone": sum(1 for v in comps.values() if v == 1)}
