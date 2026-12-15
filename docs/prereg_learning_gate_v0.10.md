# Pre-registration: the learning gate (A1) in a world where beings meet the dark season again and again (v0.10)

Written and committed on 15 December 2026, before any run with the seeds below. Pilot runs used seeds 991 and 992 only.

## Why

Decision A1 (22 November 2026), his words: the gains of every successful refinement and condensation are "retained by and in the entity"; keep "no continuous learning" **only if it is necessary and beneficial**. The Framework's reason (4.4): learning that changes a being every tick escapes the identity gate.

So far no pre-registered test has supported the gate: v0.5 P2 leaned against it (continuous learners lived about 29 ticks longer, 8 of 10), and the v0.8 re-run was inconclusive because beings died of hunger at about 400 ticks, so few met the dark season twice. This test is decision U3 option 4, ordered fourth by him on 15 December 2026.

## What changes from v0.8, and why

- **His improvement:** refinement that feeds is on (`refine_feeding`, his E1b call "Both", 29 November 2026), as in every SU world. Its v0.9 test supported longer lives.
- **Mine:**
  - seasons of 60 ticks in the returning pattern bright, bright, bright, dark, so one cycle is 240 ticks and a being living about 500 ticks meets the dark season twice or more;
  - a cheaper cost of living (0.008 instead of 0.015), chosen in the pilot so lives reach about 500 ticks;
  - 20 paired seeds instead of 10, and 8,000 ticks per run.
- **Unchanged:** the four conditions (refine, continuous, evolution_only, random), the measures in `wsai/life/measure.py`, and the energy law checked every tick.

World: `RETURNING` with `season=60`, `max_age=3200`, `cost_live=0.008`, `refine_feeding=True`. Seeds 401 to 420. 8,000 ticks, measured after a 2,000-tick burn-in.

## Predictions

| Name | Higher | Lower | Measure | What it tests |
| --- | --- | --- | --- | --- |
| L1 | refine | continuous | longevity | gating lasting change at condensation lets beings live longer |
| L2 | refine | continuous | carrying | gated learning lets the world sustain more lives |
| L3 | continuous | refine | dark_harm | gated learners are burned less when the dark season returns |
| L4 | refine | evolution_only | season_tracking | learning kept through condensation follows a changing world better than inheritance alone |

## Rule

A one-sided sign test over the 20 paired seeds. 18 or more of 20 in the predicted direction: **Supported**. 18 or more in the opposite direction: **Falsified**. Anything else: **Inconclusive**.

**Validity.** The test asks about a world where beings meet the dark season again. It counts only if, in the refine condition, mean longevity is at least 480 ticks (two cycles) in at least 15 of the 20 seeds. Otherwise every prediction is reported as **Invalid: the world was not long-lived enough**, with its numbers.

## What follows

Whatever comes out goes to him as it came. If L1 or L2 is falsified, the gate is not "beneficial" in this world, and A1 goes back to him with his own condition ("only if it is necessary and beneficial") and options; nothing is changed without his call.
