# Pre-registration, v0.5: does gating learning at condensation make a difference?

This file was written and committed before the main run. The git history shows the order. The v0.4 pre-registration and its results are in `docs/history/`.

## Why this experiment

On 22 November 2026 the owner chose decision A1, Reading A: "no reward, no continuous learning; change only through refinement and condensation", with the gains of every successful condensation "retained by and in the entity". He asked to keep "no continuous learning" only if it is necessary and beneficial. This experiment tests whether it is beneficial in this world.

## What changed from v0.4 (all committed with this file)

- **The world starts empty and bare** and refines at every season turn. Natives form out of its own ground after 3 world condensations (R3). Machine-born entities and matter enter through gates that open in the owner's order; the gates for consciousness, other Sims and humans are measured, but nothing enters through them yet.
- **No reward and no curiosity.** Two signals shape behaviour: inhibition when an entity crosses a limit (it is harmed, or its energy falls below 2.0), and coherence when its world model understood what happened.
- **Learning is staged and kept only by condensation** (`refine`). Each entity transitions every 40 ticks of life. It condenses if its stage was understood (coherence ≥ 0.5), clean enough (residue ≤ 0.25, residue being its share of the stage spent crossing limits plus what stayed buried) and it has energy (≥ 2.0). A condensation spends 0.3 energy and raises the entity's capacity for energy by 0.4 (K5). Half of the residue stays buried after each transition (K2).

## Conditions (`wsai/life/life.py`, `Conditions.named`)

| Condition | Learns in life | How learning is kept | Children vary | Children inherit |
| --- | --- | --- | --- | --- |
| refine | yes | staged; kept only when the entity condenses, set aside otherwise | yes | yes |
| continuous | yes | written into the entity every tick (same signals, no gate) | yes | yes |
| evolution_only | no (learning rate fixed at 0) | | yes | yes |
| random | no | | no | no: every child is a new random genome |

In every condition entities still condense (μ, energy cost and capacity gain), so the only difference between `refine` and `continuous` is whether learning passes the gate.

## Design

- **Seeds** 101 to 110, the same ten for every condition, so comparisons are paired.
- **Length** 4000 ticks. Measures are taken after a burn-in of 1000 ticks (natives form at tick 450).
- **Pilot runs** used seeds 1, 2 and 3 only, and their outcomes were seen. The first pilot formed no natives at all, because no single cell held enough energy for a body; native formation was changed to gather from the 3 × 3 cells around, and nothing else was changed. In the second pilot, natives formed at tick 450 in every run; populations at tick 4000 were refine 11, 25, 42; continuous 5, 43, 55; evolution_only 41, 18, 55; random 4, 20, 20. Many refine transitions were set aside rather than condensed (316, 1378 and 1218 across the three seeds). No settings were changed after these predictions were written.

## Measures (`wsai/life/measure.py`)

- **season_tracking:** B's share of meals in good seasons minus its share in bad seasons.
- **longevity:** mean age at death of lives that began after the burn-in.
- **carrying:** mean number of living entities after the burn-in.

## Predictions and decision rule

Each prediction is a one-sided sign test over the 10 paired seeds: **Supported** if 9 or more go the predicted way (p ≈ 0.011), **Falsified** if 9 or more go the opposite way, **Inconclusive** otherwise.

| | Prediction | Measure |
| --- | --- | --- |
| P1 | refine > evolution_only: learning kept through condensation follows a changing world better than inheritance alone | season_tracking |
| P2 | refine > continuous: gating lasting change at condensation lets entities live longer | longevity |
| P3 | refine > continuous: gated learning lets the world sustain more lives | carrying |
| P4 | evolution_only > random: inheritance builds lives the world can sustain (replicates v0.4) | carrying |

## Checks that must hold in every run (otherwise the run is invalid)

- The energy law holds on every tick (`Ledger.check`).
- No entity exists before the world's third condensation, and the first natives form at a world transition.
- Gates open only in the owner's order.

**Also reported (no verdict):** harvest, exploration, condensations per 100 ticks of life, world condensations, machine-born arrivals, matter, the tick each gate opened, the deepest generation, and the learning rate evolution settled on.

## What a result can mean

A result is about this world only. It would show whether, here, keeping learning only through condensation helps or costs. It would not settle the question for the SU as a whole.
