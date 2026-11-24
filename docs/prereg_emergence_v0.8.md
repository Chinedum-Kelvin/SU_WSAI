# Pre-registration, v0.8: the re-run of P1 to P3, with seasons that return

This file was written and committed before the main run; the git history shows the order. It follows the v0.5 pre-registration (`docs/prereg_emergence_v0.5.md`) and changes only what is listed here.

## Why this experiment

In v0.5, P1, P2 and P3 were inconclusive. The v0.5 results said why the world could not show what the condensation gate protects: "Lives last about 400 ticks, seasons change every 150, and there is no older knowledge worth protecting ... the next experiment should use a world where what was learned earlier is worth keeping, for example seasons that return, so that forgetting can hurt." The owner's gap list (24 November 2026) asked for this re-run.

## What changed from v0.5 (all committed with this file)

- **Seasons that return.** Instead of bright and dark taking turns, the seasons follow a set order: three bright seasons, then one dark (`season_pattern = (True, True, True, False)`, `season = 150`). The dark season, when glimmer burns, comes back every 600 ticks, after 450 ticks in which eating glimmer was safe. A being that learned to avoid glimmer in the dark and wrote over it in the long bright will be burned when the dark returns.
- **Longer lives,** so a being lives through at least two dark seasons: `max_age = 1600` (v0.5: 800).
- **Longer runs:** 6000 ticks, measured after a burn-in of 1500 ticks.
- **New seeds:** 201 to 210, the same ten for every condition. No pilot run used them.
- Everything else is as in v0.5, including the four conditions (`refine`, `continuous`, `evolution_only`, `random`) and the v0.5 world (the v0.8 SU additions, such as the Whole Self requirement and rub-off between beings, stay off in this experiment, as in every v0.5 world).

## Pilot

One run only, to check that natives form and survive in the new world: condition `refine`, seed 201 (which is also a main-run seed), 1500 ticks. 32 beings were living at tick 1500. Nothing was changed after it.

## Measures

As in v0.5 (`wsai/life/measure.py`): season_tracking, longevity, carrying. One new measure, reported and given a prediction:

- **dark_harm:** harm taken per living being per tick during the dark seasons after the burn-in. Lower means the population remembered what the dark season does.

## Predictions and decision rule

Each prediction is a one-sided sign test over the 10 paired seeds: **Supported** if 9 or more go the predicted way (p about 0.011), **Falsified** if 9 or more go the opposite way, **Inconclusive** otherwise.

| | Prediction | Measure |
| --- | --- | --- |
| P1r | refine > evolution_only: learning kept through condensation follows a changing world better than inheritance alone | season_tracking |
| P2r | refine > continuous: gating lasting change at condensation lets entities live longer | longevity |
| P3r | refine > continuous: gated learning lets the world sustain more lives | carrying |
| P5r | refine < continuous: gated learners are burned less when the dark season returns | dark_harm |

## Checks that must hold in every run (otherwise the run is invalid)

As in v0.5: the energy law holds on every tick; no entity exists before the world's third condensation; gates open only in the owner's order.

## What a result can mean

A result is about this world only. If P2r, P3r or P5r is supported, keeping learning only through condensation protects what was learned when it is worth keeping. If one is falsified, the gate costs more than it protects even here. Either way the rule stays as the owner decided (A1); the result is evidence for the owner, not a change to the build.
