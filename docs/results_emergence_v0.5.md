# Results: the v0.5 emergence experiment

The experiment was run once, after the pre-registration and the code were committed (commit `0ebc336`). Nothing was changed afterwards. All 40 runs were valid: the energy law held on every tick, no entity existed before the world's third condensation, and every gate opened in the owner's order.

To reproduce: `python -m wsai life experiment`. It takes about 45 seconds on 2 CPU cores and writes `out/emergence_results.md` and `out/emergence_runs.csv`.

## Verdicts

| | Prediction | Predicted direction | Opposite | Verdict |
| --- | --- | --- | --- | --- |
| P1 | Learning kept through condensation follows a changing world better than inheritance alone (season tracking: refine > evolution_only) | 8 of 10 | 2 | **Inconclusive** |
| P2 | Gating lasting change at condensation lets entities live longer (longevity: refine > continuous) | 2 of 10 | 8 | **Inconclusive**, leaning the other way |
| P3 | Gated learning lets the world sustain more lives (carrying: refine > continuous) | 5 of 10 | 5 | **Inconclusive** |
| P4 | Inheritance builds lives the world can sustain (carrying: evolution_only > random) | 10 of 10 | 0 | **Supported** |

Means over the 10 seeds:

| Condition | Season tracking | Carrying | Longevity (ticks) | Harvest | Condensations per 100 ticks of life | Deepest generation |
| --- | --- | --- | --- | --- | --- | --- |
| refine | 0.045 | 25.5 | 388 | 0.0301 | 1.16 | 15.2 |
| continuous | 0.046 | 26.6 | 417 | 0.0305 | 1.15 | 15.4 |
| evolution_only | 0.013 | 38.0 | 378 | 0.0256 | 1.11 | 16.0 |
| random | 0.013 | 16.8 | 362 | 0.0258 | 1.40 | 4.2 |

## The world's own story (R3), as it ran

- **Natives.** In every run the world started empty and bare. Natives formed at tick 450 (after the world's third condensation) or at tick 600 where the ground took one season longer to settle.
- **Gates.** Machine-born entities entered in 23 of the 40 runs, matter in 9, and the consciousness gate's conditions were met once (an evolution_only run), though nothing enters through it yet. The gates for other Sims and humans never opened: these worlds stayed too small.

## What it shows

- **Learning in life still follows the seasons better than inheritance alone**, in both learning conditions, but not decisively: 8 of 10 seeds, one short of the bar, as in v0.4.
- **Gating learning at condensation made no measurable difference in this world, and if anything it cost a little.** Entities that wrote their learning in every tick lived about 29 ticks longer on average, in 8 of 10 seeds. Population and season tracking were tied.
- **About half of all transitions were set aside.** An entity condensed about 1.16 times per 100 ticks of life, out of 2.5 transitions, so about half of what the gated learners learned was discarded.
- **Evolution alone again carried the most lives** (38 against about 26), as in v0.4: learning costs energy every tick here and does not repay it in numbers.

## What this means for decision A1

The Framework's reason for the gate is protection: no drift away from the entity's own C, no new experience overwriting old, no pull from whatever happened last. This world cannot show that benefit. Lives last about 400 ticks, seasons change every 150, and there is no older knowledge worth protecting, so the gate's cost (discarded learning) shows and its benefit does not. The result neither supports nor refutes the doctrine. The rule stays, as the owner chose; the next experiment should use a world where what was learned earlier is worth keeping, for example seasons that return, so that forgetting can hurt.
