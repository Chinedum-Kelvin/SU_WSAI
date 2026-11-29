"""The pre-registered v0.9.1 four-force experiment (docs/prereg_fourforce_v0.9.1.md).

Two conditions on the same Middle Realm laws (the SU's own worlds, as `laws_for` gives them):
`tick` (Part D: EMF proposes, gravity accepts by the locale's map, strong fixes or keeps the last state,
weak sets how often a being interacts with others) and `off` (the same world with Part D switched off).
Ten paired seeds (401 to 410), 6000 ticks, measured after a burn-in of 1500 ticks. The four
predictions are the ones the owner chose on 29 November 2026.
"""

from __future__ import annotations

import csv
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path
from typing import Dict

import numpy as np

from ..life.forces import STRENGTH_FLOOR
from ..life.life import NATIVE, Simulation
from . import gravity, habitability
from .cosmos import default_planes, laws_for

CONDITIONS = ("tick", "off")
SEEDS = list(range(401, 411))
TICKS, BURN, EVERY = 6000, 1500, 100
NEED = 8  # P1 and P2: in 8 or more of the 10 seeds (his choice)
LINEAGE_KEEP = 0.8  # P2: lineages alive at the end with the tick at least 80% of those without it


def world(condition: str, seed: int):
    cfg = laws_for(default_planes()["configurative"], seed)
    return replace(cfg, four_force=(condition == "tick"))


def alignment(sim) -> float:
    """How close beings sit to their locale's general map: the mean overlap of each being's map with its
    locale's (1 = the same map). Measured the same way in both conditions: S3 strengths, each being
    counting at least STRENGTH_FLOOR, maps from the locale each map was drawn in."""
    S = gravity.strengths(sim)
    if not S:
        return float("nan")
    maps = gravity.general_maps(sim, S, floor=STRENGTH_FLOOR)
    vals = []
    for i in S:
        key = gravity.locale_of(sim, i)
        p = sim.last_pi[i]
        if key in maps and p.sum() > 0:
            vals.append(1.0 - 0.5 * float(np.abs(p - maps[key]).sum()))
    return float(np.mean(vals)) if vals else float("nan")


def run_one(args) -> Dict[str, float]:
    condition, seed, ticks, burn = args
    sim = Simulation(world(condition, seed), seed)
    samples = []
    broke = ""
    try:
        for t in range(ticks):
            sim.step()  # the energy law is checked on every tick (P3); a break stops the run here
            if sim.tick > burn and sim.tick % EVERY == 0:
                a = alignment(sim)
                if a == a:  # not nan
                    samples.append(a)
    except Exception as e:  # reported as it came: the run counts as not completed (P3)
        broke = f"{type(e).__name__}: {e}"[:200]
    c = sim.cfg
    assert sim.natives_born_tick is None or sim.natives_born_tick >= c.native_after * c.season  # validity
    deaths = [l for l in sim.lives if l["died"] > burn and l["cause"] in ("hunger", "age")]
    pop = sim.log["pop"][burn:]
    h = habitability.report(sim, window=1000)
    alive = np.flatnonzero(sim.alive)
    return {
        "condition": condition, "seed": seed,
        "alignment": float(np.mean(samples)) if samples else 0.0,
        "lineages_end": int(len(set(int(sim.lineage[i]) for i in alive))),
        "natives_end": int((sim.alive & (sim.origin == NATIVE)).sum()),
        "ticks_run": int(sim.tick),
        "carrying": float(np.mean(pop)) if pop else 0.0,
        "longevity": float(np.mean([l["age"] for l in deaths])) if deaths else 0.0,
        "H": float(h["H"] or 0.0),
        "broke": broke,
    }


def _verdict(up: int, down: int) -> str:
    if up >= NEED:
        return "Supported"
    if down >= NEED:
        return "Falsified"
    return "Inconclusive"


def run(out_dir: str | Path = "out", seeds=SEEDS, ticks: int = TICKS, burn: int = BURN, workers=None):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    jobs = [(c, s, ticks, burn) for c in CONDITIONS for s in seeds]
    with ProcessPoolExecutor(max_workers=workers) as ex:
        rows = list(ex.map(run_one, jobs))
    keys = list(rows[0])
    with open(out / "fourforce_runs.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)
    by = {(r["condition"], r["seed"]): r for r in rows}
    n = len(seeds)
    lines = ["| Prediction | Measure | Went the predicted way | Went the other way | Verdict |",
             "| --- | --- | --- | --- | --- |"]
    up = sum(by[("tick", s)]["alignment"] > by[("off", s)]["alignment"] for s in seeds)
    down = sum(by[("tick", s)]["alignment"] < by[("off", s)]["alignment"] for s in seeds)
    v1 = _verdict(up, down)
    lines.append(f"| P1: beings sit closer to their locale's map with the tick, in {NEED} or more of {n} | alignment "
                 f"| {up} of {n} | {down} of {n} | **{v1}** |")
    kept = sum(by[("tick", s)]["lineages_end"] >= LINEAGE_KEEP * by[("off", s)]["lineages_end"] for s in seeds)
    v2 = "Supported" if kept >= NEED else "Not supported"
    lines.append(f"| P2: lineages alive at the end with the tick at least {LINEAGE_KEEP:.0%} of those without it, "
                 f"in {NEED} or more of {n} | lineages_end | {kept} of {n} | {n - kept} of {n} | **{v2}** |")
    complete = sum(r["ticks_run"] == ticks for r in rows)
    v3 = "Supported" if complete == len(rows) else "Falsified"
    lines.append(f"| P3: the energy ledger balances on every tick of every run | runs completed | {complete} of "
                 f"{len(rows)} | {len(rows) - complete} of {len(rows)} | **{v3}** |")
    nat_t = sum(by[("tick", s)]["natives_end"] > 0 for s in seeds)
    nat_o = sum(by[("off", s)]["natives_end"] > 0 for s in seeds)
    v4 = "Supported" if nat_t >= nat_o else "Not supported"
    lines.append(f"| P4: natives alive at the end in at least as many seeds with the tick | natives_end > 0 "
                 f"| tick {nat_t} of {n} | off {nat_o} of {n} | **{v4}** |")
    num = [k for k in keys if k not in ("condition", "seed", "broke")]
    lines += ["", "| Condition | " + " | ".join(num) + " |", "| --- |" + " --- |" * len(num)]
    for c in CONDITIONS:
        rs = [by[(c, s)] for s in seeds]
        lines.append(f"| {c} | " + " | ".join(f"{np.mean([r[k] for r in rs]):.4g}" for k in num) + " |")
    for r in rows:
        if r["broke"]:
            lines.append(f"\nRun {r['condition']} seed {r['seed']} stopped at tick {r['ticks_run']}: {r['broke']}")
    (out / "fourforce_results.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return [("P1", v1), ("P2", v2), ("P3", v3), ("P4", v4)], "\n".join(lines)


if __name__ == "__main__":
    print(run()[1])
