"""The pre-registered v0.9 feeding experiment (docs/prereg_feeding_v0.9.md).

Two conditions on the same Middle Realm laws (the SU's own worlds, as `laws_for` gives them):
`refines` (v0.9: each condensation makes living cheaper and feeding fuller, inherited with variation)
and `v08` (the same world with that switched off). Ten paired seeds (301 to 310), 6000 ticks,
measured after a burn-in of 1500 ticks. Paired predictions use the v0.5 sign test (9 or more of 10).
"""

from __future__ import annotations

import csv
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path
from typing import Dict

import numpy as np

from ..life.experiment import verdict
from ..life.life import NATIVE, Simulation
from . import habitability
from .cosmos import default_planes, laws_for

CONDITIONS = ("refines", "v08")
SEEDS = list(range(301, 311))
TICKS, BURN = 6000, 1500
NATIVES_NEEDED = 8  # P3f: natives still alive at the end in at least 8 of the 10 seeds (acceptance test 3)


def world(condition: str, seed: int):
    cfg = laws_for(default_planes()["configurative"], seed)
    return replace(cfg, refine_feeding=(condition == "refines"))


def run_one(args) -> Dict[str, float]:
    condition, seed, ticks, burn = args
    sim = Simulation(world(condition, seed), seed).run(ticks)  # the energy law is checked on every tick
    c = sim.cfg
    assert sim.natives_born_tick is None or sim.natives_born_tick >= c.native_after * c.season  # validity
    deaths = [l for l in sim.lives if l["died"] > burn and l["cause"] in ("hunger", "age")]
    pop = sim.log["pop"][burn:]
    h = habitability.report(sim, window=1000)
    return {
        "condition": condition, "seed": seed,
        "longevity": float(np.mean([l["age"] for l in deaths])) if deaths else 0.0,
        "hunger_share": (sum(l["cause"] == "hunger" for l in deaths) / len(deaths)) if deaths else 0.0,
        "natives_end": int((sim.alive & (sim.origin == NATIVE)).sum()),
        "carrying": float(np.mean(pop)) if pop else 0.0,
        "H": float(h["H"] or 0.0),
    }


def run(out_dir: str | Path = "out", seeds=SEEDS, ticks: int = TICKS, burn: int = BURN, workers=None):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    jobs = [(c, s, ticks, burn) for c in CONDITIONS for s in seeds]
    with ProcessPoolExecutor(max_workers=workers) as ex:
        rows = list(ex.map(run_one, jobs))
    keys = list(rows[0])
    with open(out / "feeding_runs.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)
    by = {(r["condition"], r["seed"]): r for r in rows}
    n = len(seeds)
    lines = ["| Prediction | Measure | Went the predicted way | Went the other way | Verdict |",
             "| --- | --- | --- | --- | --- |"]
    results = []
    for name, hi, lo, m in (("P1f: refines > v08", "refines", "v08", "longevity"),
                            ("P2f: refines < v08", "v08", "refines", "hunger_share")):
        up = sum(by[(hi, s)][m] > by[(lo, s)][m] for s in seeds)
        down = sum(by[(hi, s)][m] < by[(lo, s)][m] for s in seeds)
        v = verdict(up, down, n)
        results.append((name, v, up, down))
        lines.append(f"| {name} | {m} | {up} of {n} | {down} of {n} | **{v}** |")
    alive = sum(by[("refines", s)]["natives_end"] > 0 for s in seeds)
    v3 = "Supported" if alive >= NATIVES_NEEDED else "Not supported"
    results.append(("P3f", v3, alive, n - alive))
    lines.append(f"| P3f: natives alive at the end with refines, in {NATIVES_NEEDED} or more of {n} | natives_end > 0 "
                 f"| {alive} of {n} | {n - alive} of {n} | **{v3}** |")
    lines += ["", "| Condition | " + " | ".join(k for k in keys if k not in ("condition", "seed")) + " |",
              "| --- |" + " --- |" * (len(keys) - 2)]
    for c in CONDITIONS:
        rs = [by[(c, s)] for s in seeds]
        lines.append(f"| {c} | " + " | ".join(f"{np.mean([r[k] for r in rs]):.4g}" for k in keys
                                                if k not in ("condition", "seed")) + " |")
    natives_v08 = sum(by[("v08", s)]["natives_end"] > 0 for s in seeds)
    lines += ["", f"Natives alive at the end: refines {alive} of {n} seeds; v08 {natives_v08} of {n} seeds."]
    (out / "feeding_results.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return results, "\n".join(lines)


if __name__ == "__main__":
    print(run()[1])
