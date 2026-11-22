# Pre-registration: does learning in life, and curiosity, make a difference?

This file was written and committed before the main run. The git history shows the order.

## The questions

1. Can a lifeform that learns during its life follow a changing world better than one that only inherits?
2. Does curiosity, an entity rewarding itself for surprise, make it go out further, and does that pay?
3. Do inheritance and learning let the world carry more life?

## Conditions (`wsai/life/life.py`, `Conditions.named`)

| Condition | Learns in life | Curiosity | Children vary | Children inherit |
| --- | --- | --- | --- | --- |
| full | yes | yes (an evolving trait) | yes | yes |
| no_curiosity | yes | fixed at 0 | yes | yes |
| evolution_only | no (learning rate fixed at 0) | fixed at 0 | yes | yes |
| random | no | fixed at 0 | no | no: every child is a new random genome |

Everything else is the default `LifeConfig` as committed with this file.

## Design

- **Seeds** 101 to 110, the same ten seeds for every condition, so the comparisons are paired.
- **Length** 4000 ticks per run. Measures are taken after a burn-in of 1000 ticks.
- **Pilot runs** used seeds 1, 2 and 3 only. They were used to make the world viable, so that life lasts in every condition and resource B is worth following. They led to three changes: A's and B's patch counts set to (3, 6), regrowth to 0.03 and the cost of living to 0.015. Pilot outcomes were seen. In the pilot, P4 and P5 looked supported, P3 looked doubtful, and P1 and P2 were mixed. Nothing was changed after these predictions were written.

## Measures (`wsai/life/measure.py`)

- **season_tracking:** B's share of meals in good seasons minus its share in bad seasons.
- **exploration:** distinct cells visited per 100 ticks of life.
- **harvest:** net food energy per entity per tick.
- **carrying:** mean number of living entities.

## Predictions and decision rule

Each prediction is a one-sided sign test over the 10 paired seeds.

- **Supported:** 9 or more of the 10 seeds go in the predicted direction (p ≈ 0.011).
- **Falsified:** 9 or more go the opposite way.
- **Inconclusive:** anything else.

| | Prediction | Measure |
| --- | --- | --- |
| P1 | full > evolution_only: learning in life tracks a changing world better than inheritance alone | season_tracking |
| P2 | full > no_curiosity: curiosity sends entities out further | exploration |
| P3 | full > no_curiosity: curiosity pays | harvest |
| P4 | evolution_only > random: inheritance builds lives the world can sustain | carrying |
| P5 | full > evolution_only: learning in life lets the world sustain more lives | carrying |

**Validity check.** The energy law must hold on every tick of every run (`Ledger.check`). A run that breaks it is invalid, and the experiment is not reported as a result.

**Also reported (no verdict):** information between senses and actions, immigrants, the deepest generation, births, the learning rate and curiosity that evolution settled on, and surprise early and late.

## What a result can mean

A result is about this world only. "Supported" would mean that, in a world built to change faster than a lifetime, the faculty in question made a measurable difference. It would not show that the entities are intelligent in any wider sense.
