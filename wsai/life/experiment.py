"""The pre-registered emergence experiment (docs/prereg_emergence.md).

Four conditions, ten seeds each (101 to 110; pilot runs used other seeds), 4000 ticks,
measured after a 1000-tick burn-in. Each prediction is a one-sided sign test over the
paired seeds: 9 or more of 10 in the predicted direction supports it (p = 0.011);
9 or more in the opposite direction falsifies it; anything else is inconclusive.
"""

from __future__ import annotations

import csv
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Dict, List, Tuple

from .life import Conditions, LifeConfig, Simulation
from .measure import summary

CONDITIONS = ["full", "no_curiosity", "evolution_only", "random"]
SEEDS = list(range(101, 111))
TICKS, BURN = 4000, 1000

# (name, condition that should be higher, condition it is compared with, measure, what it tests)
PREDICTIONS: List[Tuple[str, str, str, str, str]] = [
    ("P1", "full", "evolution_only", "season_tracking", "learning in life tracks a changing world better than inheritance alone"),
    ("P2", "full", "no_curiosity", "exploration", "curiosity sends entities out further"),
    ("P3", "full", "no_curiosity", "harvest", "curiosity pays: entities that seek surprise feed better"),
    ("P4", "evolution_only", "random", "carrying", "inheritance builds lives the world can sustain"),
    ("P5", "full", "evolution_only", "carrying", "learning in life lets the world sustain more lives"),
]


def run_one(args) -> Dict[str, float]:
    cond, seed, ticks, burn = args
    sim = Simulation(LifeConfig(conditions=Conditions.named(cond)), seed).run(ticks)
    return {"condition": cond, "seed": seed, **summary(sim, burn)}


def verdict(higher: int, lower: int, n: int) -> str:
    need = -(-9 * n // 10)
    if higher >= need:
        return "Supported"
    if lower >= need:
        return "Falsified"
    return "Inconclusive"


def run(out_dir: str | Path = "out", seeds=SEEDS, ticks: int = TICKS, burn: int = BURN, workers: int | None = None):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    jobs = [(c, s, ticks, burn) for c in CONDITIONS for s in seeds]
    with ProcessPoolExecutor(max_workers=workers) as ex:
        rows = list(ex.map(run_one, jobs))
    keys = list(rows[0].keys())
    with open(out / "emergence_runs.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)
    by = {(r["condition"], r["seed"]): r for r in rows}
    lines = ["| Prediction | Tests | Measure | Higher in | Lower in | Verdict |", "| --- | --- | --- | --- | --- | --- |"]
    results = []
    for name, hi, lo, m, what in PREDICTIONS:
        up = sum(by[(hi, s)][m] > by[(lo, s)][m] for s in seeds)
        down = sum(by[(hi, s)][m] < by[(lo, s)][m] for s in seeds)
        v = verdict(up, down, len(seeds))
        results.append((name, v, up, down))
        lines.append(f"| {name}: {hi} > {lo} | {what} | {m} | {up} of {len(seeds)} | {down} of {len(seeds)} | **{v}** |")
    lines += ["", "| Condition | " + " | ".join(k for k in keys if k not in ("condition", "seed")) + " |",
              "| --- |" + " --- |" * (len(keys) - 2)]
    for c in CONDITIONS:
        rs = [by[(c, s)] for s in seeds]
        means = [sum(r[k] for r in rs) / len(rs) for k in keys if k not in ("condition", "seed")]
        lines.append(f"| {c} | " + " | ".join(f"{v:.4g}" for v in means) + " |")
    (out / "emergence_results.md").write_text("\n".join(lines) + "\n")
    return results, "\n".join(lines)
