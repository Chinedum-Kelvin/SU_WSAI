# Codex Training Ledger

The running record of Chidalu's training through *The Quantum Polymath Codex* (https://claude.ai/artifact/Hzp7bdiuFgix9EpHSN3cyN; a Markdown copy is `codex/The_Quantum_Polymath_Codex.md`), and of the SU upgrades each lesson produces. Any session continuing the training reads this first and updates it after each lesson.

## How the training runs

1. **One lesson at a time**, sent in chat: core card to memorise, an interactive model, a quiz, a hand drill, a guided code build, and a teach-back.
2. **Chidalu replies** with drill answers, his code result and a three-sentence teach-back.
3. **Claude marks it**, logs weak spots below, and shapes the next lesson to hit them (the "tempering"). A weak spot comes back until it holds. His questions and objections open the next lesson.
4. **Every build is also an SU upgrade.** SU upgrades are collected in `project/SU_v0.9_Proposal_Energy_and_Evolution.md`, for Claude Code on his PC to check against the code and build.

## Current position

- Level: 0 (Initiate)
- Codex books in progress: Book I (Mathematics), Book IX (Software, Python); probability (Book I.6) begun in Lesson 5
- Calibration: algebra and Python about 2.5/5 (self-rated after Lesson 2). Daily practice not yet consistent.
- Pace: lessons of about 25 to 30 minutes; a 15-minute floor on bad days; code files guided, two or three TODOs.
- SU code access: from 28 November 2026 the SU code lives in this repository.

## Lesson log

| # | Date | Lesson | Codex link | Status | Score / notes |
| --- | --- | --- | --- | --- | --- |
| 5 | 2026-11-28 | Open-ended worlds: evolution from randomness (variation, inheritance, local selection; random draws; agent-based models; evolutionary rescue; diversity as insurance); Python dictionaries, lists of dictionaries, random.gauss, seeds | Book I.6; Book VIII.6 preview; Book IX.1 | Sent | Awaiting answers |
| 4 | 2026-11-28 | When worlds refuse to rest: attractors, moving equilibria, cycles, dimensionless laws; edge-rule station | Book I.4, I.11; Book II.2, II.6 | Done | Quiz 5/5. Edge drill all correct in substance (wrote "refine >= 3 energy"; better E ≥ 3, the quantity first). Q1 k = 0.055 correct, but read it backwards: it is the minimum refinement speed that saves a dying world. Q2 wrong: with seasons the population never rests, it swings between about 0.02 and 0.33 every season. Q3 vague: correct idea is a best speed in the middle (with cost 0.1, k about 0.2 gives the most natives). Teach-back was four words ("Let it grow open-ended"), not three sentences: he chose open-endedness, which opened Lesson 5. |
| 3 | 2026-11-28 | Equilibrium: what R* and N* mean; stability; inequalities; plotting | Book I.4, I.10; Book IX.1 | Done | Quiz 4/5. Merged H > 1 and H ≤ 1 into H ≥ 1. Missed that 0.512 and 0.499 both mean 0.5. Objected to fixed resting points; asked for a resource-agnostic SU. |
| 2 | 2026-11-28 | Algebra: making letters work for you; Python basics | Book I; Book IX.1 | Done | Quiz 6/6; drills correct; asked what R* and N* mean. |
| 1 | 2026-11-28 | Change over time: why beings starve | Book I.2, I.4 | Done | Quiz 5/6; reproduction-adds-energy misconception corrected. |

## Weak spots to revisit

- Reading a plot honestly: "comes to rest" versus "keeps swinging" (Lesson 4 Q2). Check in Lesson 6 with a plot-reading question.
- Interpreting a threshold the right way round (Lesson 4 Q1).
- Answers that name the mechanism and the number, not "it depends" (Lesson 4 Q3).
- Full teach-backs: three sentences, every time. Short ones hide gaps.
- Inequalities: improving (Lesson 4 all correct). Keep one check in Lesson 6, then retire if it holds.
- Writing the quantity first in an inequality (E ≥ 3).
- Energy flow direction: who supplies energy versus who consumes it. Revisit with nutrient recycling.

## SU evolution track

| # | From lesson | SU problem it targets | Upgrade | Status |
| --- | --- | --- | --- | --- |
| E1 | 1, 2, 3 | v0.8 hunger deaths; natives died out in Usionel (decision 14) | Habitability report per realm: H, R*, N*; flag H ≤ 1 | In v0.9 proposal |
| E1b | 4 | Same; K5; his wish that resting points not be absolute | Condensation raises feeding efficiency at an energy cost; moving equilibrium; threshold k about 0.055 in the lesson model; best band when refining has a cost | In v0.9 proposal |
| E1c | 4 | His wish for a resource-agnostic SU | Realm laws as dimensionless ratios | In v0.9 proposal |
| E3 | 5 | Natives dying together; one-lineage dominance (decision 13) | Inherited variation in traits (evolutionary rescue); local selection only; measure trait diversity and lineage share | In v0.9 proposal |

## Planned next lessons

6. Probability, part 1: chance, averages, spread, and why 7 of 10 is "inconclusive" (Book I.6, VII.4). SU link: reading the pre-registered P1 to P3 results; diversity measured with entropy.
7. Python: files and reading the SU's own output (Book IX.1). SU link: load v0.8 run data to estimate E1 parameters (needs his run logs).
8. Vectors (Book I.1). SU link: E2, each being's Whole Self state as a vector.
9. Closing the loop: dead beings feed the food again (nutrient recycling); co-evolution (predators and prey) for true open-endedness.
