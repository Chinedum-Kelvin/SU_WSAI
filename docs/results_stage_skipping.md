# Results: stage-skipping experiment

The experiment was run once, after the pre-registration (`docs/prereg_stage_skipping.md`) and the code were committed. Nothing was changed after the run. To reproduce it: `cargo run --release -p wsai_lab --bin stage_skipping`. The per-seed numbers are in `lab/results/main_run_per_seed.csv` and the sweep in `lab/results/sweep.csv`.

## Decision

| Run | Verdict | A identity higher | B identity higher | B residue higher | A collapsed | B collapsed |
| --- | --- | --- | --- | --- | --- | --- |
| Main (k = 0.2, θ_B = 0.5) | **Supported** | 100 | 0 | 100 | 0 | 68 |
| Null control (k = 0) | Falsified, as expected | 0 | 100 | 100 | 0 | 0 |

Means for the main run over 100 seeds:

| Measure | A (complete) | B (compress) |
| --- | --- | --- |
| Identity at the end, μ(T) | 1.752 | 0.178 |
| Mean residue | 0.075 | 0.459 |
| Transitions | 98.2 | 121.9 |

B transitions faster, but it collapsed in 68 of 100 seeds, and its transitions stop counting once it collapses.

At the pre-registered values, completing every stage kept identity higher in all 100 seeds, and skipping built up residue in all 100. The null control came out the other way: B ended higher in all 100 seeds. So the harness can return "no", and the main result is not built into the code.

## Where the prediction holds (sweep, 100 seeds each, exploratory)

The table shows how many seeds out of 100 ended with A's identity higher than B's.

| k \ θ_B | 0.3 | 0.5 | 0.7 |
| --- | --- | --- | --- |
| 0 | 0 | 0 | 0 |
| 0.05 | 0 | 0 | 1 |
| 0.1 | 46 | 39 | 93 |
| 0.2 | 100 | 100 | 100 |
| 0.4 | 100 | 100 | 100 |
| 0.8 | 100 | 100 | 100 |

The result turns on one number: k, how much residue an unfinished stage leaves behind. Below about 0.05, skipping wins. From 0.2 up, completing wins every time. Around 0.1 it depends on how much is skipped.

## What this means

- **In this model, the claim is not automatic.** "A skipped stage destroys" is true only when an unfinished stage leaves enough residue to outweigh the faster gains of skipping. Your theory names the mechanism. The model shows that the size of that mechanism decides the outcome.
- **The question is now empirical.** To test the claim on a real system (a learner, an organisation, a cell culture, a trained model), the quantity to measure is how much unresolved damage or debt a rushed stage leaves, compared with the gain from moving on. That is Experiment 3 of your CREIS thesis.
- **A finding the null control turned up.** Even with k = 0, B carried more residue in all 100 seeds. The reason is the clearing rule: a transition at half maturity clears only half as much residue (ρ·m). So the null control removed only one of the model's two residue mechanisms. Under the pre-registered rule it still came out Falsified, as required, because B's identity ended higher. A stricter null would also make clearing independent of maturity. That belongs in the next pre-registration, and was not changed after the run.

## Limits

- The parameter values were set by hand. Only k and θ_B were swept.
- Of the six factors in N128, the model represents two: depth of maturity (5) and environment (3). Constitution, fuel, logic and hidden attributes are not modelled.
- The nine stages are numbered, not named. Draft 2 still lists naming them as the weak point of Part 5.
- This is a model result, not evidence about people or the world.
