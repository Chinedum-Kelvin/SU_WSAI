# Pre-registration, v0.9.1: what does the four-force tick do to the SU's worlds?

This file was written and committed before the main run; the git history shows the order. The code it runs is `wsai/su/fourforce_experiment.py`, with the tick itself in `wsai/life/forces.py`, committed with it.

## Why this experiment

Decision 9 (b), the owner's call of 29 November 2026: the four-force tick runs in the SU's worlds only, "with its own pre-registered test"; and (B9) "the four forces map onto the three phases". Part D builds it from his notes (N73, N108 to N110) and his calls on 29 November 2026: gravity as the map (G1, G2); a locale's pull that follows his dominance rule on both sides (B6, N72); a refused act repeats the last one (N110); flattening read from condensation inside a group and outside it (B13); and the weak force as the rate of a being's interaction with other beings (N109). He chose the four predictions below on 29 November 2026.

## The worlds

- The SU's own Middle Realm worlds: `laws_for(default_planes()["configurative"], seed)`, as every SU world has them (Whole Self required, rub-off between beings, the zero-stage shield, refinement that feeds).
- Two conditions, the same laws otherwise:
  - **tick:** `four_force = True`. Each tick, each being's own map proposes an act (EMF); the act is accepted with chance min(1, m(a) / p(a)), where m blends its own map with its locale's general map by its pull (gravity); a refused act leaves it in its last state (strong). Its exchanges with others happen at a rate set by its energy against its capacity, never below 0.2 (weak). A locale's map and its beings' pull and push are refreshed every 10 ticks. All numbers are the Fill values in `LifeConfig` (`ff_*`).
  - **off:** `four_force = False`, as in v0.9.
- 6000 ticks, measured after a burn-in of 1500 ticks.
- Seeds 401 to 410, the same ten for both conditions. No run used them before this file was committed.

## Pilots (seed 300 only, not a main seed, 3000 ticks)

1. **The first reading of the weak force starved the beings.** With the weak force gating every act (a being tried a new act with a chance equal to its energy against its capacity, never below 0.2), beings died at 229 ticks on average against 444, and the world held 7 beings at tick 3000 against 215. With that gate removed and gravity steering on, it held 215. The owner was shown this and N109 ("The rate of interaction is determined by the volume of EMF in the matter (↑ volume EMF, ↑ frequency interaction with other matter)") and chose (29 November 2026) that the weak force sets how often a being interacts with others, and does not gate its own acts. The code was changed to that, and only that.
2. **The code as committed.** tick: alignment 0.659, lineages at the end 8, natives at the end 17, carrying 155, longevity 431. off: alignment 0.686, lineages 11, natives 1, carrying 151, longevity 440. On this seed P1 went the other way and P2 would not have held (8 is below 80% of 11). Nothing was changed after this pilot.

## Measures (after the burn-in)

- **alignment:** every 100 ticks, the mean overlap of each being's map with its locale's general map (1 = the same map), with maps built the same way in both conditions (S3 strengths, each being counting at least 0.01, each map in the locale it was drawn in); averaged over the samples.
- **lineages_end:** distinct lineages among the beings alive at tick 6000.
- **natives_end:** natives alive at tick 6000.
- **ticks_run:** the ticks a run completed. The energy law is checked on every tick, and a break stops the run there.
- Reported without a prediction: **carrying** (mean living beings), **longevity** (mean age at death of hunger or age), **H** (energy eaten against every cost, last 1000 ticks; `wsai/su/habitability.py` as changed in v0.9.1).

## Predictions and decision rule (his choice)

| | Prediction | Measure | Rule |
| --- | --- | --- | --- |
| P1 | Beings sit closer to their locale's map with the tick | alignment | **Supported** if tick > off in 8 or more of the 10 paired seeds; **Falsified** if tick < off in 8 or more; **Inconclusive** otherwise |
| P2 | The tick does not cut variety by more than a fifth | lineages_end | **Supported** if tick ≥ 0.8 × off in 8 or more of the 10 seeds; **Not supported** otherwise |
| P3 | The energy ledger balances on every tick of every run | ticks_run | **Supported** if all 20 runs complete; **Falsified** if any stops |
| P4 | Natives survive at least as well with the tick | natives_end > 0 | **Supported** if the number of seeds with natives alive at the end is at least as high with the tick as without it; **Not supported** otherwise |

## Checks that must hold in every run (otherwise the run is invalid)

No being forms before the world's own required condensations. A run that stops is reported as it came, under P3.

## What a result can mean

A result is about these worlds and these Fill numbers only. If P1 is supported, gravity's map draws beings towards their locale's way of living, as G1 means. If P2 and P4 hold, it does so without narrowing the world's variety or its natives' survival; if they fail, the pull and the flattening rule (B13) are the first numbers to look at, and they are realm laws the Unity can change (G4). If P1 is falsified, the tick as built makes beings less alike, for example because a refused act repeats the last one, which differs from what the map favours. Either way the build stays as the owner chose; the result is evidence for him, not a change.
