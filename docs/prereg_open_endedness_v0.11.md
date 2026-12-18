# Pre-registration: niches and new kinds in the worlds (E4, v0.11)

Written and committed on 18 December 2026, before any run with the seeds below. Pilot runs used seed 991 only.

## Why

His E4 call (28 November 2026): "O1 + O2 + O3 + O4 + O6 = Core; O4 + O5 = "Pillars" to the Core", and "it should allow for all the possible types of entity that can be born in it to be born and given an opportunity to survive, live, and thrive". His niche answer (29 November 2026): "where the laws of existence, opportunities, similarities, etc, match for a particular set of entities becomes their niche. So as any or each entity evolves, he gains new stuffs. These changes makes it resonate and qualify to enter newer/other niches". The build plan (`docs/build_plan_v0.11.md`, item 7) asks for a pre-registered check: the number of kinds alive grows without a set cap, and energy balances.

## What is tested

Lesson 7's model in the worlds (`wsai/life/life.py`, `wsai/su/niches.py`):
- every Pointe has conditions (warmth west to east, moisture north to south);
- every being has the traits it is built for;
- a poor fit takes a smaller bite (Fill: a full mismatch halves it);
- a child's traits vary from its parent's (Fill sigma 0.03) and, one time in five, combine with a faithful partner's (Fill).

A kind is a 0.1 by 0.1 cell of trait space (Fill). The law sets no cap on kinds. The count is still bounded by how many beings a world holds (150) and by the grain of the measure (100 cells). The check is about the law, not a claim of growth without end.

## Design

- World: one universe of The Middle Realm with its SU laws (`laws_for`), niches on. Seeds 501 to 510. 3,000 ticks. Kinds counted at ticks 500, 1,500 and 3,000.
- Two arms per seed, paired:
  - **vary**: the Fill values above;
  - **fixed**: no variation and no combination (sigma 0, combination 0).

## Predictions

| Name | Prediction | Measure |
| --- | --- | --- |
| K1 | vary has more kinds alive than fixed | kinds at tick 3,000 |
| K2 | in vary, kinds alive grow over time | kinds at tick 3,000 against tick 500 |
| K3 | energy balances in every run | the ledger, checked every 100 ticks (a failure stops the run) |

## Rule

- **K1 and K2.** A sign test over the 10 paired seeds; ties count against the prediction. 9 or more of 10 in the predicted direction: **Supported**. 9 or more in the opposite direction: **Falsified**. Anything else: **Inconclusive**.
- **K3.** Supported only if all 20 runs finish with the ledger balanced; any failure: **Falsified**.

## What follows

The results go to him as they came, in `docs/results_open_endedness_v0.11.md`. The Fill values stay his to change.

## Erratum (18 December 2026, after the run)

The paragraph "What is tested" says a world holds 150 beings. That is wrong: a world of The Middle Realm in the SU holds up to 600 (`laws_for` gives capacity 600), and seed 503 reached 297. The predictions, seeds and rule above are unchanged, and the verdicts do not depend on this number. Found by the review of pull request 12.
