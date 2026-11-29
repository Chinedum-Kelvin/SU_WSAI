# Results, v0.9.1: the four-force tick in the SU's worlds

Pre-registered in `docs/prereg_fourforce_v0.9.1.md` (committed before this run, in e71ba33). Run with `python -m wsai.su.fourforce_experiment` on 29 November 2026: seeds 401 to 410, 6000 ticks each, both conditions, 4 minutes. The raw rows are in `out/fourforce_runs.csv`; the table the code wrote is `out/fourforce_results.md`. Reported as it came.

## The predictions

| Prediction | Measure | Went the predicted way | Went the other way | Verdict |
| --- | --- | --- | --- | --- |
| P1: beings sit closer to their locale's map with the tick, in 8 or more of 10 | alignment | 2 of 10 | 8 of 10 | **Falsified** |
| P2: lineages alive at the end with the tick at least 80% of those without it, in 8 or more of 10 | lineages_end | 7 of 10 | 3 of 10 | **Not supported** |
| P3: the energy ledger balances on every tick of every run | runs completed | 20 of 20 | 0 of 20 | **Supported** |
| P4: natives alive at the end in at least as many seeds with the tick | natives_end > 0 | tick 10 of 10 | off 10 of 10 | **Supported** |

## Means over the ten seeds

| Condition | alignment | lineages_end | natives_end | carrying | longevity | H |
| --- | --- | --- | --- | --- | --- | --- |
| tick | 0.666 | 7.0 | 263.7 | 210.4 | 433.5 | 1.133 |
| off | 0.705 | 6.8 | 174.4 | 178.5 | 476.1 | 1.162 |

## Seed by seed

| Seed | alignment, tick | alignment, off | lineages, tick | lineages, off | natives, tick | natives, off | carrying, tick | carrying, off |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 401 | 0.707 | 0.843 | 6 | 1 | 455 | 33 | 330 | 46 |
| 402 | 0.731 | 0.732 | 6 | 7 | 241 | 205 | 220 | 196 |
| 403 | 0.643 | 0.646 | 8 | 8 | 183 | 9 | 181 | 172 |
| 404 | 0.728 | 0.677 | 8 | 8 | 268 | 279 | 226 | 255 |
| 405 | 0.646 | 0.704 | 12 | 11 | 235 | 243 | 205 | 205 |
| 406 | 0.711 | 0.751 | 7 | 1 | 195 | 122 | 158 | 105 |
| 407 | 0.625 | 0.761 | 5 | 7 | 309 | 273 | 213 | 149 |
| 408 | 0.695 | 0.627 | 5 | 8 | 292 | 9 | 173 | 209 |
| 409 | 0.649 | 0.706 | 7 | 8 | 212 | 273 | 174 | 200 |
| 410 | 0.528 | 0.599 | 6 | 9 | 247 | 298 | 225 | 246 |

## What it says (these worlds and these Fill numbers only)

- **P1 is falsified.** With the tick, beings sat further from their locale's map, not closer: lower alignment in 8 of the 10 seeds (0.666 against 0.705 on average). The pilot on seed 300 had gone the same way. The prediction stood as registered and the build stays as the owner chose.
- **P2 is not supported, though variety did not fall on average.** Lineages at the end were 7.0 with the tick against 6.8 without it. The rule asked for at least 80% of the lineages in 8 or more seeds; it held in 7 (seeds 407, 408 and 410 fell short). In two seeds without the tick (401 and 406) the world narrowed to a single lineage; with the tick, both kept 6 or 7.
- **P3 is supported.** All 20 runs completed, with the energy law checked on every tick: steering creates and destroys no energy.
- **P4 is supported.** Natives were alive at the end in every seed in both conditions. Reported without a prediction: with the tick there were more natives at the end (264 against 174 on average) and more beings alive (210 against 179); they died somewhat younger (434 against 476 ticks); H was a little lower (1.13 against 1.16).

## Readings for the owner to weigh (generated; none of these was tested here)

- A refused act repeats the being's last act (his call, from N110). The last act is not what the locale's map favours, so a refusal can move a being away from the map rather than towards it. That would lower alignment even while the map shapes which proposals pass.
- Without the tick, some worlds narrowed to one or a few lineages whose members share one way of living (seed 401: one lineage, 46 beings, alignment 0.84). Sameness of that kind raises alignment without any pull.
- The numbers that set the pull (`ff_pull`, the dominance orders) and the flattening rule are realm laws (G4); the Unity can change them, and daughter universes vary them. A different reading of what a refused act does (he was offered "rests" and "draws once more") would be a change of his call, not of a number.

## Checks

- **Experiment worlds replay exactly:** two v0.8-style worlds (seeds 1 and 7, 900 ticks, Whole Self required, rub-off 0.02, zero-stage shield 0.5) gave the same hash of population, food, births, deaths, condensations, energy and μ with the v0.9 code (`main`) and the v0.9.1 code.
- **Validity:** no being formed before its world's required condensations in any run (asserted in every run).
