"""The pre-registered emergence experiment, v0.5 (docs/prereg_emergence_v0.5.md).
The v0.4 experiment and its results are kept in docs/history/.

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

CONDITIONS = ["refine", "continuous", "evolution_only", "random"]
SEEDS = list(range(101, 111))
TICKS, BURN = 4000, 1000

# (name, condition that should be higher, condition it is compared with, measure, what it tests)
PREDICTIONS: List[Tuple[str, str, str, str, str]] = [
    ("P1", "refine", "evolution_only", "season_tracking", "learning kept through condensation follows a changing world better than inheritance alone"),
    ("P2", "refine", "continuous", "longevity", "gating lasting change at condensation lets entities live longer than learning every tick"),
    ("P3", "refine", "continuous", "carrying", "gated learning lets the world sustain more lives than learning every tick"),
    ("P4", "evolution_only", "random", "carrying", "inheritance builds lives the world can sustain (replicates v0.4 P4)"),
]


# v0.8: the re-run with seasons that return (docs/prereg_emergence_v0.8.md)
RETURNING = dict(season_pattern=(True, True, True, False), season=150, max_age=1600)
SEEDS_V08 = list(range(201, 211))
TICKS_V08, BURN_V08 = 6000, 1500
PREDICTIONS_V08: List[Tuple[str, str, str, str, str]] = [
    ("P1r", "refine", "evolution_only", "season_tracking", "learning kept through condensation follows a changing world better than inheritance alone"),
    ("P2r", "refine", "continuous", "longevity", "gating lasting change at condensation lets entities live longer"),
    ("P3r", "refine", "continuous", "carrying", "gated learning lets the world sustain more lives"),
    ("P5r", "continuous", "refine", "dark_harm", "gated learners are burned less when the dark season returns (continuous > refine)"),
]


def run_one(args) -> Dict[str, float]:
    cond, seed, ticks, burn = args[:4]
    extra = args[4] if len(args) > 4 else {}
    sim = Simulation(LifeConfig(conditions=Conditions.named(cond), **extra), seed).run(ticks)
    # validity checks from the pre-registration (the energy law is checked every tick inside the run)
    c = sim.cfg
    assert sim.natives_born_tick is None or sim.natives_born_tick >= c.native_after * c.season
    opened = [sim.gate_opened[g.name] for g in c.gates if g.name in sim.gate_opened]
    assert opened == sorted(opened) and list(sim.gate_opened) == [g.name for g in c.gates][:len(opened)]
    return {"condition": cond, "seed": seed, **summary(sim, burn)}


def verdict(higher: int, lower: int, n: int) -> str:
    need = -(-9 * n // 10)
    if higher >= need:
        return "Supported"
    if lower >= need:
        return "Falsified"
    return "Inconclusive"


def run(out_dir: str | Path = "out", seeds=SEEDS, ticks: int = TICKS, burn: int = BURN, workers: int | None = None,
        extra: dict | None = None, predictions=None, name: str = "emergence"):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    predictions = predictions or PREDICTIONS
    jobs = [(c, s, ticks, burn, extra or {}) for c in CONDITIONS for s in seeds]
    with ProcessPoolExecutor(max_workers=workers) as ex:
        rows = list(ex.map(run_one, jobs))
    keys = list(rows[0].keys())
    with open(out / f"{name}_runs.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)
    by = {(r["condition"], r["seed"]): r for r in rows}
    lines = ["| Prediction | Tests | Measure | Higher in | Lower in | Verdict |", "| --- | --- | --- | --- | --- | --- |"]
    results = []
    for pname, hi, lo, m, what in predictions:
        up = sum(by[(hi, s)][m] > by[(lo, s)][m] for s in seeds)
        down = sum(by[(hi, s)][m] < by[(lo, s)][m] for s in seeds)
        v = verdict(up, down, len(seeds))
        results.append((pname, v, up, down))
        lines.append(f"| {pname}: {hi} > {lo} | {what} | {m} | {up} of {len(seeds)} | {down} of {len(seeds)} | **{v}** |")
    lines += ["", "| Condition | " + " | ".join(k for k in keys if k not in ("condition", "seed")) + " |",
              "| --- |" + " --- |" * (len(keys) - 2)]
    for c in CONDITIONS:
        rs = [by[(c, s)] for s in seeds]
        means = [sum(r[k] for r in rs) / len(rs) for k in keys if k not in ("condition", "seed")]
        lines.append(f"| {c} | " + " | ".join(f"{v:.4g}" for v in means) + " |")
    (out / f"{name}_results.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return results, "\n".join(lines)


def run_returning(out_dir: str | Path = "out", workers: int | None = None):
    """The v0.8 re-run of P1 to P3 (and P5r), pre-registered in docs/prereg_emergence_v0.8.md."""
    return run(out_dir, SEEDS_V08, TICKS_V08, BURN_V08, workers, RETURNING, PREDICTIONS_V08, "returning")


# v0.10: the learning gate in a world where beings meet the dark season again (docs/prereg_learning_gate_v0.10.md)
GATE_V010 = dict(RETURNING, season=60, max_age=3200, cost_live=0.008, refine_feeding=True)
SEEDS_V010 = list(range(401, 421))
TICKS_V010, BURN_V010 = 8000, 2000
PREDICTIONS_V010: List[Tuple[str, str, str, str, str]] = [
    ("L1", "refine", "continuous", "longevity", "gating lasting change at condensation lets beings live longer"),
    ("L2", "refine", "continuous", "carrying", "gated learning lets the world sustain more lives"),
    ("L3", "continuous", "refine", "dark_harm", "gated learners are burned less when the dark season returns"),
    ("L4", "refine", "evolution_only", "season_tracking", "learning kept through condensation follows a changing world better"),
]


def run_gate_v010(out_dir: str | Path = "out", workers: int | None = None):
    """The v0.10 learning-gate test. Returns (results, table, valid)."""
    results, table = run(out_dir, SEEDS_V010, TICKS_V010, BURN_V010, workers, GATE_V010, PREDICTIONS_V010, "gate_v010")
    import csv as _csv
    rows = list(_csv.DictReader(open(Path(out_dir) / "gate_v010_runs.csv", encoding="utf-8")))
    long_lived = sum(1 for r in rows if r["condition"] == "refine" and float(r["longevity"]) >= 480)
    valid = long_lived >= 15
    return results, table, valid, long_lived
