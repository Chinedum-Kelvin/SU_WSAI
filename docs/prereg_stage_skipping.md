# Pre-registration: stage-skipping experiment

This was written and committed before the experiment was run. The git history shows the order. It answers rung 2 of the failure conditions in God in Matter Realised, Draft 2: "Stage-skipping experiment written in advance, run over 100 seeds with identity allowed to fall, code and results public."

## The claim being tested

From your CREIS thesis, "Experimental and Falsifiable Predictions", Prediction 1:

> Systems that complete their lower-order recursive sub-stages before attempting higher-order transition will exhibit greater long-term identity continuity than systems that skip or compress those sub-stages.

> The prediction fails if repeated stage-skipping does not increase residue accumulation or does not reduce identity continuity relative to the recursively complete control system.

From Draft 2, Part 5: "Forbids: lasting gain from a skipped stage."

## Why this is outside the kernel

The kernel's doctrine says μ never falls (`assert_mu_monotonic`). A test of whether skipping *lowers* identity needs an identity that *can* fall, or the answer is fixed in advance. The experiment therefore has its own model in `lab/`. Decision D5 in the doctrine review records this tension.

## The model (fixed before running)

One entity moves through stages. Nine stages make a subcycle and nine subcycles make a tier; these are your three kinds of threshold transition (N126). Every tick:

1. **Maturity grows.** m += g·(1 + σ·z), with z drawn from a standard normal and m never below 0. Depth of maturity is factor 5 in N128.
2. **The environment adds residue.** R += r_env (N128, factor 3).
3. **A shock may come.** With probability p a shock of size X ~ Exponential(mean s) strikes, and μ −= X·(f₀ + R). Residue is fragility.
4. **Transition.** It happens when m reaches the policy's threshold:
   - **A (complete):** m ≥ 1.
   - **B (compress):** m ≥ θ_B.

   At a transition, residue is partly cleared and the unfinished part is added: R ← R·(1 − ρ·min(m,1)) + k·max(0, 1 − m). "Transitions are spaces … for removal of residue" (N126). Then μ gains δ_stage, plus δ_subcycle at every 9th stage and δ_tier at every 81st. m resets to 0.
5. **Collapse.** If μ ≤ 0 the entity has collapsed. It stays collapsed, and the collapse tick is recorded.

Both policies start with μ = 1 and R = 0. In each seed they share the same shocks and the same growth noise, tick for tick (paired design).

**The assumption that matters:** k > 0 means an unfinished stage leaves residue behind. That is your theory's mechanism, put into the model on purpose. What the experiment tests is whether that mechanism, set against the faster gains of skipping, actually produces the predicted result, and for which values of k. To check that the harness can return a "no", the null control sets k = 0.

## Main run: parameters (chosen by hand, before any run)

| Name | Value | Meaning |
| --- | --- | --- |
| seeds | 100 | seeds 1 to 100 |
| T | 5000 | ticks per run |
| g, σ | 0.02, 0.5 | maturity growth and its noise |
| r_env | 0.001 | residue from the environment per tick |
| p, s | 0.02, 0.1 | shock chance per tick, mean shock size |
| f₀ | 0.05 | base fragility |
| ρ | 0.5 | share of residue cleared by a complete transition |
| k | 0.2 | residue left per unit of unfinished stage |
| θ_B | 0.5 | B transitions at half maturity |
| δ_stage, δ_subcycle, δ_tier | 0.01, 0.05, 0.5 | identity gained at each kind of transition |

These values come from a rough estimate that both policies survive most runs. They were not tuned on results.

## What is measured, per seed

- μ_A(T), μ_B(T): identity at the horizon.
- R̄_A, R̄_B: mean residue over the run.
- Collapse tick for each policy, if any.

## Decision rule (one-sided sign tests over 100 seeds; 59 or more of 100 gives p < 0.05)

- **Supported in this model:** μ_A(T) > μ_B(T) in at least 59 seeds, **and** R̄_B > R̄_A in at least 59 seeds.
- **Falsified in this model:** μ_B(T) > μ_A(T) in at least 59 seeds, **or** R̄_B ≤ R̄_A in at least 59 seeds.
- **Inconclusive:** anything else.

## Controls and sweep

- **Null control:** the same run with k = 0. It is expected to come out *Falsified*, because B gains faster and pays nothing. If it does not, the harness is suspect and the main result is not reported as support.
- **Sensitivity sweep (exploratory, no decision attached):** k ∈ {0, 0.05, 0.1, 0.2, 0.4, 0.8} × θ_B ∈ {0.3, 0.5, 0.7}, 100 seeds each. It reports in how many seeds A ends ahead. This shows where the prediction holds and where it fails.

## What a result here can and cannot mean

A result here is about this model only. "Supported" means the mechanism your theory names (unfinished stages leave residue, and residue is fragility) is strong enough, at these values, to outweigh faster progress. It is not evidence about people, cells or societies. Saying anything about those needs measurements of real systems, as Experiments 2 to 4 in the same thesis propose.
