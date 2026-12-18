# Results: niches and new kinds in the worlds (E4, v0.11)

Run on 18 December 2026 as pre-registered in `docs/prereg_open_endedness_v0.11.md` (committed in `b4e3919`, before the run). Seeds 501 to 510, 3,000 ticks, two paired arms. Raw rows: `docs/results/open_endedness_v011_runs.csv`.

## Verdicts

| Name | Prediction | Result | Verdict |
| --- | --- | --- | --- |
| K1 | vary has more kinds alive than fixed at tick 3,000 | 10 of 10 (0 opposite) | **Supported** |
| K2 | in vary, kinds alive at tick 3,000 exceed tick 500 | 10 of 10 (0 opposite) | **Supported** |
| K3 | energy balances in every run | all 20 runs finished; the ledger was checked every 100 ticks | **Supported** |

**A caveat on K2, reported as it came.** In seeds 505 and 506 no natives had formed by tick 500, so the comparison there is against an empty world. Leaving those two out, K2 is 8 of 8.

## Kinds alive (vary / fixed)

| Seed | Tick 500 | Tick 1,500 | Tick 3,000 | Beings at 3,000 | Children combined (vary) |
| --- | --- | --- | --- | --- | --- |
| 501 | 13 / 11 | 28 / 17 | 26 / 10 | 133 / 155 | 65 |
| 502 | 13 / 13 | 26 / 10 | 18 / 9 | 151 / 186 | 91 |
| 503 | 13 / 14 | 40 / 12 | 38 / 11 | 297 / 188 | 83 |
| 504 | 13 / 13 | 24 / 9 | 28 / 4 | 174 / 205 | 87 |
| 505 | 0 / 0 | 31 / 16 | 36 / 16 | 190 / 197 | 103 |
| 506 | 0 / 0 | 20 / 6 | 38 / 9 | 135 / 199 | 49 |
| 507 | 10 / 9 | 26 / 12 | 25 / 6 | 145 / 221 | 84 |
| 508 | 11 / 11 | 17 / 12 | 25 / 12 | 130 / 164 | 36 |
| 509 | 11 / 10 | 25 / 5 | 35 / 12 | 141 / 85 | 59 |
| 510 | 12 / 12 | 22 / 11 | 29 / 8 | 163 / 202 | 62 |

## What it shows

- **With variation and combination, the kinds alive rose** from about 12 at tick 500 to between 18 and 38 at tick 3,000.
- **Without them, the kinds mostly fell.** In 6 of the 8 seeds that had beings at tick 500, the count at tick 3,000 was lower (down to 4 in seed 504). It rose slightly in seeds 508 and 509. The founders' kinds died out until a few remained. This matches Lesson 7 (with no variation the founders stopped at the niches they were born for). It bears on the one-lineage dominance behind decision 13.
- **The variation arm usually held fewer beings at tick 3,000** (8 of 10 seeds). More kinds did not mean more lives here. A child built a little off its Pointe takes smaller bites until it finds a better place.
- **The count dipped in four seeds between ticks 1,500 and 3,000** (501, 502, 503, 507). The count is bounded by the beings a world holds (up to 600 here; the pre-registration's 150 was wrong, see its erratum) and by the grain of the measure.

## Open, for him

- The Fill values: a full mismatch halves a bite; sigma 0.03; one child in five combines; a kind is a 0.1 cell.
- O3, a whole realm breaking through, needs a threshold he has not set.
- Whether the fewer lives in the variation arm matter for his third point ("given an opportunity to survive, live, and thrive").
