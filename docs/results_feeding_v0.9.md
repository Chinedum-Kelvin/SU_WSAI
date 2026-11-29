# Results, v0.9: does refinement that feeds let beings live?

Pre-registered in `docs/prereg_feeding_v0.9.md`, committed before this run (commit 48e4746). Ten paired seeds (301 to 310), two conditions, 6000 ticks, measured after 1500. All 20 runs were valid: the energy law held on every tick, and no being formed before its world's required condensations. Raw numbers: `out/feeding_runs.csv`; the table: `out/feeding_results.md`.

| Prediction | Measure | Went the predicted way | Went the other way | Verdict |
| --- | --- | --- | --- | --- |
| P1f: refines > v08 | longevity | 9 of 10 | 1 of 10 | **Supported** |
| P2f: refines < v08 | hunger_share | 9 of 10 | 1 of 10 | **Supported** |
| P3f: natives alive at the end with refines, in 8 or more of 10 | natives_end > 0 | 8 of 10 | 2 of 10 | **Supported** |

Means over the ten seeds:

| Condition | Longevity (ticks) | Hunger's share of deaths | Natives at the end | Carrying (living) | H |
| --- | --- | --- | --- | --- | --- |
| refines | 441.4 | 0.780 | 174.6 | 194.2 | 1.352 |
| v08 | 398.4 | 0.813 | 72.2 | 101.3 | 1.238 |

Natives were alive at the end in 8 of 10 seeds with refines, and in 7 of 10 with v08.

## What it says

- **All three predictions held, but the gain in each life is modest.** Beings whose refinement feeds them lived about 11% longer (441 against 398 ticks), and slightly fewer of their deaths were from hunger (78% against 81%). Hunger is still what most beings die of.
- **Most of the gain went into more lives, not longer ones.** The same worlds carried nearly twice as many beings (194 against 101) and more than twice as many natives at the end (175 against 72). Cheaper living and fuller feeding let more beings share the same food, so each still runs close to the edge. This was seen, not predicted.
- **P3f passed at its threshold.** 8 of 10 seeds kept natives with refines; without it, 7 of 10 did. The difference in whether natives survive at all is small in these runs; the difference in how many survive is large.
- **What the next test needs.** Beings still die at about 440 ticks, against a `max_age` of 800, so the v0.8 test of the condensation gate (P1r to P5r) would still meet short lives. A world where food keeps better, or where refinement also raises what a place can grow, would be the next pre-registration. That is a choice for the owner, not a change to this one.

## Also seen in the first v0.9 SU run (not pre-registered; offline founding, default planes, 160 rounds)

- Natives were alive at the end in 5 of 9 universes. Usionel, where natives had died out in the v0.8 first run, held 316. In four universes the natives had died out, while 1,665 beings crossed between universes (145 in the v0.8 first run). Longer lives mean more beings reach their universe's ceiling and leave or arrive. This bears on decision 14 (should natives be protected).
- In several realms one accord group held almost all the measured strength (a share of 0.99 or more in three of the nine realms). The power-law curve makes large groups very strong. Gravity only measures and steers nothing in v0.9, but this matters for the Tri-Axial law "No Axis May Dominate" before G1 is switched on.
