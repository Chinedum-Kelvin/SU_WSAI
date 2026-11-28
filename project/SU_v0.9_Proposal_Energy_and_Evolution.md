# SU v0.9 proposal: energy that can feed natives, and natives that can evolve

Drafted 28 November 2026 from Chidalu's Codex lessons 1 to 5. It answers the v0.8 findings that beings die of hunger at about 400 ticks and that natives died out in Usionel (decision 14), and it bears on the single-lineage dominance behind the Tri-Axial reading (decision 13). The SU code was not opened while drafting: every item below must be checked against `wsai/life/whole.py`, `wsai/su/measures.py` and the energy code before it is built. Hand this file to Claude Code on the PC with the instruction "check each item against the code, then implement what fits".

## Constraints it keeps (from the Specification and the WSAI Framework)

- No global reward, planner, central memory, cross-agency reads, direct μ writes or central world clock. Everything below is local to each being or each realm's field.
- Lasting change only through refinement and condensation (decision A1); condensation spends energy and raises capacity (K5).
- Energy is conserved and must still balance in `su verify`.

## E1: a habitability report for every realm

1. For each realm, estimate from run logs: the food regrowth rate g, the share of food a being finds per tick a, the share of eaten food turned into its own energy b, and its upkeep per tick m.
2. Report, beside `su laws`: habitability H = b·a·Rmax / m, and the predicted resting food R* = m / (a·b) and resting natives N* = g·(1 − R*/Rmax) / a.
3. Rule: natives can persist only if H > 1. A realm with H ≤ 1 starves its natives however many are born. Flag every such realm.
4. Expected finding to test: Usionel had H ≤ 1, or close to 1, before its natives died.

## E1b: condensation raises feeding efficiency, at an energy cost

- At each condensation, a being's efficiency b rises a step towards its ceiling: b ← b + k·(1 − b). It pays a one-off energy cost proportional to k (K5: condensation spends energy and raises capacity).
- Lesson 4's model shows the trade-off: in a world starting at H = 0.91, refinement saves the natives only if k is above about 0.055; with a cost of refining, too fast a k shrinks the population. Expose k and the cost as realm laws, and search for the best band.
- This makes the resting point move as beings refine, as Chidalu asked: equilibria that exist but are not absolute.

## E1c: laws written as ratios

- Express realm laws as dimensionless ratios: food as a fraction of a full realm, costs as a fraction of the best gain. Then a realm behaves the same at any scale of energy or hardware, as Chidalu asked ("agnostic of the maker's resources").

## E3: offspring that vary (evolutionary rescue)

- When natives are born, let inherited traits such as b and m vary slightly from the parent's (a small random change, drawn locally).
- Lesson 5's model: 60 identical beings on a barely viable world all died together at tick 457. With small inherited variation, the people survived, and their average efficiency climbed on its own, with no planner. Identical beings die together; variation is insurance.
- Selection stays local: a being that gains more energy than it burns leaves more offspring. No global reward is introduced.
- Measure with `su measure`: trait diversity per realm (entropy of the trait distribution) and lineage share, to see whether variation also eases one-lineage dominance (decision 13).

## Acceptance tests to add

1. Every realm reports H, R* and N*; realms with H ≤ 1 are flagged.
2. With E1b on, a seeded realm starting at H just below 1 survives in most seeds once k is above the computed threshold; energy still balances.
3. With E3 on, natives persist to 2,000 rounds in at least 8 of 10 seeds in every Middle Realm world (pre-register this before running).
4. No new test reads across agencies or writes μ directly; all existing v0.8 tests still pass.

## Status

Proposal only. Lesson code that demonstrates each item: lesson01_starvation.py, lesson02_habitability.py, lesson03_habitability_map.py, lesson04_refinement.py, lesson05_evolution.py.
