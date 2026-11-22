# Results: the emergence experiment (first run)

The experiment was run once, after the pre-registration and the code were committed. Nothing was changed afterwards. The energy law held on every tick of all 40 runs: each tick checks it, and none of the runs stopped.

To reproduce: `python -m wsai life experiment`. It takes about 50 seconds on 2 CPU cores and writes `out/emergence_results.md` and `out/emergence_runs.csv`.

## Verdicts

| | Prediction | Seeds in predicted direction | Opposite direction | Verdict |
| --- | --- | --- | --- | --- |
| P1 | Learning in life follows a changing world better than inheritance alone (season tracking: full > evolution_only) | 8 of 10 | 2 | **Inconclusive** |
| P2 | Curiosity sends entities out further (exploration: full > no_curiosity) | 6 | 4 | **Inconclusive** |
| P3 | Curiosity pays (harvest: full > no_curiosity) | 5 | 5 | **Inconclusive** |
| P4 | Inheritance builds lives the world can sustain (carrying: evolution_only > random) | 10 | 0 | **Supported** |
| P5 | Learning in life lets the world sustain more lives (carrying: full > evolution_only) | 3 | 7 | **Inconclusive**, leaning the other way |

Means over the 10 seeds:

| Condition | Season tracking | Exploration | Harvest | Carrying | Immigrants | Deepest generation |
| --- | --- | --- | --- | --- | --- | --- |
| full | 0.053 | 29.4 | 0.0276 | 43.3 | 0 | 17.7 |
| no_curiosity | 0.048 | 27.4 | 0.0275 | 44.8 | 0 | 15.8 |
| evolution_only | 0.020 | 29.2 | 0.0246 | 51.3 | 1.4 | 18.8 |
| random | 0.018 | 27.8 | 0.0274 | 14.7 | 9.9 | 10.0 |

## What it shows

- **Inheritance works.** Lines that inherit and vary sustain about 3.5 times as many lives as a world of random strangers, in 10 of 10 seeds.
- **Learning in life follows the seasons, but not decisively yet.** Learners' tracking of the seasons was about 2.6 times that of inheritance alone, and higher in 8 of 10 seeds, one seed short of the pre-registered bar. In absolute terms it is small. The best populations moved about 5 points of their diet toward B in good seasons, away from bad.
- **Learning has a price, and here the price was larger than the gain in numbers.** Evolution-only worlds carried more entities (51 against 43) in 7 of 10 seeds. Learning costs energy every tick, and in this world that cost is not repaid in population.
- **Curiosity made no measurable difference.** Exploration, harvest and population were all within noise.

## Not pre-registered, reported as observed

- **Evolution chose to keep learning, and turned it up.** Learning costs energy, so evolution could have switched it off. Instead, in the full condition the evolved learning rate rose above its starting mean (0.05) in 10 of 10 seeds, to a mean of 0.075 out of a maximum of 0.1. With no curiosity it rose in 7 of 10. So selection favoured learning even though the extra lives did not show up in the population count. A likely reason is that learning helps each line's own success more than it adds to the total the world can carry. That is a hypothesis for the next pre-registration, not a finding.
- **Evolution did not settle curiosity.** It stayed spread across its range: above its starting mean in 4 seeds, below it in 6. This fits curiosity having no effect in this world.

## What to change next (for a new pre-registration, not this one)

1. **Make knowing worth more.** In this world a simple inherited diet ("eat mostly A") is nearly as good as knowing the season. A world where the payoff for following change is larger would test P1 and P5 more sharply.
2. **Give curiosity something to find.** Today nothing is hidden: everything worth knowing is in the senses or right next to them. Hidden resources, delayed rewards, or places worth remembering would give curiosity a real job.
3. **Add memory.** The brain has no memory beyond its last meal's taste. A recurrent brain could hold "which season it is", which is exactly what learning has to recover today.
4. **Run more seeds.** P1 missed by one seed. Twenty seeds per condition would make the bar less coarse.

## What this does not mean

These results are about this world only. Nothing here shows the entities are intelligent in any wider sense. What the run shows is that the structure works: the energy law holds, inheritance and learning both run, evolution acts on the faculties themselves, and each claim can be tested and can fail.
