# Pre-registration, v0.9: does refinement that feeds let beings live?

This file was written and committed before the main run; the git history shows the order. The code it runs is `wsai/su/feeding_experiment.py`, committed with it.

## Why this experiment

The v0.8 results (`docs/results_emergence_v0.8.md`) found that beings died at about 400 ticks, "of hunger, not age", so most never lived through a second dark season. The owner chose (29 November 2026) that in v0.9 each condensation makes a being's living cheaper and its feeding fuller ("Both"), and that its children inherit what it won with small variation (E1b with E3). The v0.9 proposal's acceptance test 3 asks that natives persist in at least 8 of 10 seeds.

## The worlds

- The SU's own Middle Realm worlds: `laws_for(default_planes()["configurative"], seed)`, with the Whole Self requirement, rub-off between beings and the zero-stage shield as every SU world has them.
- Two conditions, the same laws otherwise:
  - **refines:** `refine_feeding = True`. Each condensation lowers the being's cost of living by 4% of what it pays (never below half the realm's `cost_live`) and raises its bite 4% of the way towards 1.5 times the realm's `bite`. Children inherit both, varied by the parent's own mutation size.
  - **v08:** `refine_feeding = False`, as in v0.8.
- 6000 ticks, measured after a burn-in of 1500 ticks.
- Seeds 301 to 310, the same ten for both conditions. No run used them before this file was committed.

## Pilot

Seed 300 only (not a main seed), 1500 ticks, each condition once, to check the code runs and natives form. Refines: longevity 479, hunger share 0.71, 38 natives at the end, H 1.59. v08: longevity 414, hunger share 0.81, 51 natives, H 1.34. Nothing was changed after it.

## Measures (after the burn-in)

- **longevity:** mean age at death of beings that died of hunger or age.
- **hunger_share:** the share of those deaths that were from hunger.
- **natives_end:** natives alive at tick 6000.
- Reported without a prediction: **carrying** (mean living beings) and **H** (energy eaten against energy spent on living, last 1000 ticks; `wsai/su/habitability.py`).

## Predictions and decision rule

P1f and P2f are one-sided sign tests over the ten paired seeds, as in v0.5 and v0.8: **Supported** if 9 or more go the predicted way, **Falsified** if 9 or more go the opposite way, **Inconclusive** otherwise. P3f is the proposal's acceptance test: **Supported** if natives are alive at the end in 8 or more of the 10 seeds with refines, **Not supported** otherwise.

| | Prediction | Measure |
| --- | --- | --- |
| P1f | refines > v08: beings whose refinement feeds them live longer | longevity |
| P2f | refines < v08: fewer of their deaths are from hunger | hunger_share |
| P3f | natives are alive at the end in 8 or more of 10 seeds with refines | natives_end > 0 |

## Checks that must hold in every run (otherwise the run is invalid)

The energy law holds on every tick (checked inside the run); no being forms before the world's own required condensations.

## What a result can mean

A result is about these worlds only. If P1f and P2f are supported, refinement that feeds answers the v0.8 hunger finding, and the v0.8 test of the condensation gate (P1r to P5r) can be re-run on a world where beings live long enough. If either is falsified, cheaper living and fuller feeding do not by themselves keep beings alive here, for example because more beings then share the same food. Either way the build stays as the owner chose; the result is evidence for him, not a change.
