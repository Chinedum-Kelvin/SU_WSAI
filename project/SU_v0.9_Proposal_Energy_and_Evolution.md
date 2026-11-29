# SU v0.9 proposal: energy that can feed natives, and natives that can evolve

Drafted on 28 November 2026 and extended on 29 November 2026, from Chidalu's Codex lessons 1 to 11 and his decisions on open-endedness (E4). It answers the v0.8 findings that beings die of hunger at about 400 ticks and that natives died out in Usionel (decision 14), and it bears on the single-lineage dominance behind the Tri-Axial reading (decision 13). The SU code was not opened while drafting: every item below must be checked against `wsai/life/whole.py`, `wsai/su/measures.py` and the energy code before it is built. Hand this file to Claude Code on the PC with the instruction "check each item against the code, then implement what fits".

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

## E4: open-endedness (decided by Chidalu, 28 November 2026)

**Yours, verbatim (28 November 2026):**

> O1 + O2 + O3 + O4 + O6 = Core; O4 + O5 = "Pillars" to the Core;
>
> The important points of an open-ended SU is that, it should allow for refinement to occur within it, it should allow for the evolution of a system/entity, it should allow for all the possible types of entity that can be born in it to be born and given an opportunity to survive, live, and thrive

**The options he chose from (as offered, generated text):** O1 evolution that never finishes; O2 co-evolution; O3 breakthroughs (a being or a whole realm breaks into a higher system); O4 new kinds, not just better numbers; O5 only choices limit (no fixed caps); O6 epochs (universes are born, end and seed new ones).

**O4's role, verbatim (29 November 2026):** "O4 belongs in the Core and the Pillars, like a connect of both"

**On niches, verbatim (29 November 2026):** "where the laws of existence, opportunities, similarities, etc, match for a particular set of entities becomes their niche. So as any or each entity evolves, he gains new stuffs. These changes makes it resonate and qualify to enter newer/other niches that allows for its characteristics to exist there and so it continues on its journey." He asks that the places be understood through his Domain-to-Pointe description (N73, N74), with "each unit hosts one entity". The full answer is in `codex/Codex_Training_Ledger.md`.

**Fill (generated proposals, each to be checked against the code before building):**

- **O1.** E3 (inherited variation) plus a world that keeps changing (seasons, and epochs from O6), so the best design keeps moving.
- **O2.** Kinds of beings that eat, compete with or partner with one another, so each is part of the others' world. Lesson 6's model: two kinds share a realm while their niches overlap little; with overlap above about 0.6 to 0.8, the kind with the higher break-even food level (R*) dies out.
- **O3.** Whole-realm breakthrough, as in SID and NNE Refined, section 6: when a realm crosses a threshold still to be defined, it moves as a whole to a higher system with a raised limit, carrying its energy, so the energy balance still holds. Single beings already cross (v0.7).
- **O4.** New kinds: traits can be created by mutation or combination, not only adjusted. A new kind gets its chance where a niche is free (Lesson 6). Measure the number of distinct kinds alive over time.
- **O5.** No fixed caps: ceilings rise only through breakthroughs, so limits come from the path a being or realm has taken.
- **O6.** Universes can end and seed new ones; seeding exists (N76). Energy is carried, never created.
- **His third point** ("all the possible types of entity ... given an opportunity to survive, live, and thrive"): every realm needs several niches (several foods, places and roles), because one shared niche leaves room for one kind only (Lesson 6). Measure how many kinds coexist in each realm.
- **Niches on the Pointe grid** (from his niche answer): give every Pointe a vector of conditions and every being a matching vector of traits; a being's gain falls with the distance between the two; one being per Pointe; a child is placed in a neighbouring empty Pointe, with traits that vary a little from its parent's. Lesson 7's model on a 40 by 40 grid: with no variation the founders filled 10% of the Pointes and stopped; with small inherited variation their descendants spread into new niches and filled 98% to 100% within 1,500 ticks, forming a range of kinds no one designed.

- **Gravity, specific and general** (his notes, and his answers of 29 November 2026).

  His words: "Specific gravity: this is the force protocol derived from the total expression, of the will, consciousness, and DNA of a particular individual." and "General gravity: this is the force protocol derived from the conglomeration of the present wills, consciousness, DNAs within the universe." (phone note #401, 3 October 2024). "The force protocol. The universe's white paper outlining every possibility attainable within the universe" (N108). And on 29 November 2026: "an entity's state each instance/iteration is fixed by the strong, to start another instance/iteration is made possible by the EMF, the Weak describes all the rate of the process, and all these processes are working under the Gravity. The specific gravity determines what happens internally within the entity and within the entity's domain(Pointe), while the general gravity determines what happens internally within the system and within the domain (Pointe) of the system. The idea behind the gravity (specific and general) from my notes is to map all the possibilities that can exist for an entity/system." The full answer is in `codex/Codex_Training_Ledger.md`.

  **Decided (29 November 2026), his words:** "So, for the gravity thing ehhh, G1 and G2 works, but be mindful of the above goal." The goal he means is in the next item. G3 was not chosen.

  The options as offered (generated):

  - **G1, gravity as a possibility map** (Lesson 9). Each being carries a map of how possible each of its states is (specific gravity). The system's map is the strength-weighted average of all of them (general gravity), so a strong being weighs more. Each update runs the cycle he describes: weak sets whether a change is tried, EMF proposes it, strong fixes it or keeps the old state, by a chance set by the maps. In Lesson 9's model, one being 60 times as strong as the rest drew 45% of them to within 0.1 of its nature, against 25% with equal strength; when beings ignored the general map, it drew 22%.
  - **G2, the four-force cycle as the SU's update** (follows from G1). EMF as the proposed transition, weak as its rate, strong as the fixing of the new state (condensation, K3), gravity as the laws and maps a transition must pass. This names parts the kernel already has; any change to the kernel itself needs a doctrine review.
  - **G3, a spatial pull** (Lesson 8). A local pull between alike beings plus a push at contact. This was the first reading, and he said it misses his meaning; it stays here only as an option.

  Whichever is chosen: if beings move or change under it, the energy any change uses or frees must be booked in the energy ledger (losses as heat), so that `su verify` still balances. Every map is held by its own being or realm, so no global mechanism is added.

- **New physics born in universes** (his goal, 29 November 2026).

  His words: "I actually have the goal that in some universes within any of the realms in the SU there will be new physics/maths/science/etc born and functioning." He added: "(if this part does not align with my work forget it)".

  **What his library already holds on it** (quotations are his words; the labels are summaries):

  - It aligns with P28: "The Secondary dimensions, each has their own laws of physics … but both the Main universe and the Secondary dimensions share the same NATURAL LAWS." The Specification (Core 7) already gives every realm its own laws on top of the shared natural laws, and v0.8 lets a realm's council of twelve change them.
  - N19, Core Thesis (marked "GPT assisted" on the page): "Abstraction is not the arbitrary creation of ideas from reality. It is a lawful transformation whereby a host through an appropriate medium, extracts structural relations from reality into an abstract domain whose own laws become sufficiently real to reconstruct, explain, and extend the original reality." And Condition 11: "An abstraction remains an abstraction only insofar as it preserves at least one identity-defining invariant of the reality from which it is derived. When no such invariant is preserved, the result is no longer an abstraction but an independent construction."
  - N115: "Understanding that they are like us in different form (order of law/energy) is crucial and vital in our interaction with them as we are all from the same source, different (law), same source/origin."
  - A point for him to weigh (P37): "So we are not inventing but realising/recognizing and becoming aware and aligning to the processes already at work in us." Read with N108 (gravity as "every possibility attainable within the universe"), new physics in a universe may be possibilities first realised there rather than invented from nothing. Which reading he intends is his to say.

  **Open: how new physics is born.** Options (generated), for his choice:

  - **N1, laws that vary when universes seed.** Each universe's own laws are data; when a universe seeds daughters (O6, N76), their laws differ slightly from the mother's, and universes whose laws let them seed more leave more daughters. Lesson 10's model: with laws copied exactly, 40 universes averaging 0.92 daughters each died out in every seed; with small variation they survived, and their law settled near 0.7, a value no one set. This is close to Lee Smolin's cosmological natural selection, a hypothesis in physics, not an established result.
  - **N2, beings who abstract.** Beings in a universe extract structure from it and form their own laws of thought and science (N19). Condition 11 gives a test: a new law that keeps at least one invariant of its source is an abstraction; one that keeps none is an independent construction.
  - **N3, possibilities first realised.** The general map (G1) already holds every possibility; a universe "gives birth" to new physics when its beings first reach and fix a region of the map that no universe had reached before (P37 with N108).

  **Decided by him (29 November 2026), his words verbatim:** "new should be instantianted/emerge/born first from N3; processed fromN2; then with/in/through N1 it manifests/fully_forms."

  So all three options are kept, in that order (summary, generated): a new law first appears as a possibility reached and fixed for the first time (N3), is then worked through by beings who abstract (N2), and becomes a working law of a universe through seeding with laws that vary (N1).

  His answer on growing a law a universe never had, verbatim: "then let's use the condition 11 with a twist_upgrade: P28&P37". **Confirmed by him (29 November 2026: "I confirm your reading of "condition 11...P37""):** a new law counts as grown, not invented from nothing, when it keeps at least one invariant of its source (Condition 11), the invariant being the natural laws all realms share (P28), and the law is one already possible in the map and now realised (P37). Also in his library on this: in P22, P23 and P37 the believer is translated into a space where "the rules that you live under change ("like you now live in a space with different laws of physics")".

  **G1's strength S.** His drill answer in Lesson 9 named his note "How to get a domain" (#113): "A King gets a domain by:" Covenant, Inheritance, Conquest, Exchange(business), Gifting(favour), Right(tribute, like covenant), Association; "Instruments to get a domain: Authority, Wealth, Power". His answer in Lesson 10, verbatim: "the "one will chase a 1000 ... two will chase 10,000" exponential increase of the intimacy of all three instruments".

  What his library holds on it (quotations are his words; labels are summaries), shown to him before any option (rule 9):

  - The phrase itself is not in his notes. It matches Deuteronomy 32:30; a related ratio is in Leviticus 26:8. Only the references are kept here.
  - N53, vision 18: "The power of fellowship. In one accord. United front. Community. Unity. One mind, one heart. An exponential, qualitative difference in effectiveness of a mass (mess of quantity) and weight (mesh of quality)".
  - N48 (Dimensions), the Society row (CONQUEST, ALLY): you move up by "your level of intimacy, depth of loyalty, and length of faithful service".
  - Three structures (P9, P10, N75): authority with priest, power with king, wealth with prophet; and "intimacy/spouse, priest".
  - #284 INTIMACY: "Oneness is that flow of the Spirit so natural you don't even know you're flowing."
  - Set 1, Photo 22 (WEM): "The absolute control is a collective unity of consciousnesses. Your share of control comes from how much you contribute (your level of influence) to and within the collective consciousness as well as your agreeability (beliefs), alignment (conforming), authority (understanding), of the principal/fundamental truths/reality of the system/consciousness."

  **How S is computed.** Options as offered (generated); he chose S3 (below). Lesson 11 computes each:

  - **S1, intimacy as a product.** A being's own strength is Authority × Wealth × Power, each from 0 to 1, so if any one instrument is missing the strength is zero, and the three must be present together (a sum would only lower it).
  - **S2, union as a multiplier.** A group of n beings who are one in accord has S = 1000 × 10^(n − 1): each member who joins multiplies the strength by 10, rather than adding his own. Two points (1 to 1,000 and 2 to 10,000) also fit a power law, S = 1000 × n^3.32, which grows far more slowly (n = 5 gives about 210,000 instead of 10,000,000); which shape he means is part of the choice.
  - **S3, both.** Each member's intimacy (S1) sets how fully he counts as joined, and the group's strength grows by S2 over the members who are joined. Photo 22 would then set each member's share of the group's strength by his contribution.

  **Decided by him (29 November 2026), his words verbatim:** "I choose "S3, both"; you are taking the "one will chase a 1000 ... two will chase 10,000" too far I am unable to follow any more, i simply used it to give you a picture of how the degree of the interplay of the three instruments produce results, working together in their "getting a domain"; if it is still useful then go with power-law curve"

  So (summary, generated): S3, with the power-law curve for the group. His phrase pictures how the degree of interplay of the three instruments produces results; the build should keep to that meaning and not stretch the numbers 1,000 and 10,000 further.

  **Beings not in one accord.** His words: "I do not know how/what to answer this ... check my library or leave it if it is not neccessary". What his library holds:

  - N53, vision 18 (above): fellowship gives "An exponential, qualitative difference in effectiveness of a mass (mess of quantity) and weight (mesh of quality)".
  - N3, "Fate binds, Love connects": "Here lives Order - a state of controlled existence of entities tethered to some/other entities based on logic"; "Here there can be unity - a state where the whole is far greater than the sum of its components."

  **Confirmed by him (29 November 2026: "Yes, that reading"):** beings who are not in one accord are a mass: their strengths simply add, so the whole equals the sum of its parts. Beings in one accord are a weight: the whole is far greater than the sum, by the power-law curve.

  Whichever is chosen, S stays held by its own being or group (no global mechanism), and any change S causes is booked in the energy ledger.

## What v0.9 builds (his choices, 29 November 2026)

He chose A, B and C, and not D (see `codex/Codex_Training_Ledger.md` for his answers as given). Checked against the v0.8 code first, which changed three items:

- **Found in the code:** offspring already vary in v0.8 (brain weights and the traits lr, repro and sigma), so E3 was mostly built; feeding was already 100% efficient, so E1b could not raise an efficiency b; and universes opened on a timer, with laws from the plane's profile and no mother.
- **A, beings who can live (E1, E1b, E3).** `wsai/su/habitability.py` reports H = energy eaten / energy spent on living, hunger's share of deaths and the mean age at death (`su habitability`). In every SU world (`refine_feeding`), each condensation lowers that being's cost of living and raises its bite, a small step each ("Both"), and children inherit both with variation. Off in the v0.5 and v0.8 experiment worlds, which replay exactly.
- **B, new physics (N3, N2, N1).** `wsai/su/physics.py`. A universe whose natives are alive seeds a daughter, sooner the higher its level; the daughter's realm laws are its mother's, varied (N1); a value no universe had reached is a law born (N3); it goes to the realm council and the Condition 11 test (natural laws kept, P28) before it manifests (N2). Recorded as "new law" in both chains (`su physics`). An SU saved before v0.9 keeps its timer.
- **C, gravity and S3, measured only.** `wsai/su/gravity.py` (`su gravity`): Authority, Wealth and Power from #131; S1 = A × W × P; accord groups (alike hearts and at least three exchanges, near each other); S3 group strength = (sum of S1) × m^(k − 1), k = log2(10); a being's share follows what it brings; each locale's general map is the strength-weighted average of its beings' policies. Nothing is steered by it.
- **How B differs from the options as first written:** N3 is built as a realm-law value beyond every value any universe has had, not yet as beings reaching a new region of their maps (that needs G1 steering, part D); N2 is the realm council of twelve and the Condition 11 test, standing in for beings who abstract their own laws of thought (N19), which is not built yet.
- **Fill values he may change:** law_sigma 0.05; upkeep step 4% (floor half); bite step 4% (ceiling 1.5 times); heart tolerance 0.1; three exchanges for a bond; locales of 8 by 8 cells; at most three universes active per plane (v0.8's cap, unchanged).
- **Experiment:** pre-registered in `docs/prereg_feeding_v0.9.md` before its run. Results (`docs/results_feeding_v0.9.md`): longevity higher in 9 of 10 seeds (441 against 398 ticks), hunger's share lower in 9 of 10, natives alive at the end in 8 of 10; all three supported. The gain per life is modest, and most of it went into more lives.

## Decided after v0.9 (29 November 2026)

His words, verbatim: "i accept the following suggestions: 1: as suggested; 2: as suggested; 3 some additions: let the pull flatten out if that  group/entity(ies)/system/domain stops/impedes progress/evolution/refinement this should be carried either by internal(entity(ies)/the system), external, or both; 4 as suggested; 5 as suggested; 6, some corrections: its starts from Association all the way up to Covenant. (for example, a child and a parent are associated, there are things that are by right expected in between them, and some that are a giftings, these interactions are exchanges, in the long run some things are "conqured" and many others might also be "inherited", and some might be established in convenant. I hope this helps you extrpolate within my library on matters that relates to this topic of how to get domains using the instruments);"

- **Natives (decision 14), Decided:** (b). When a world has had no natives for a set number of seasons, natives form again out of its ground, as they first did (R3). Fill: 3 seasons.
- **New-law novelty (N3), Decided** (labelled G1 and G2 in the decisions doc; not the gravity options G1 and G2 above): judged against the daughter's own line of mothers, not the whole SU (no central memory); any value that line never had counts, in between too.
- **Gravity steering and domination (decision 13 with Part D), Decided:** report only in v0.9; built in v0.9.1 (below). When gravity steers, a group's pull flattens out if that group, entity, system or domain stops or impedes progress, evolution or refinement, "carried either by internal(entity(ies)/the system), external, or both". How impeding is read: his call B13 "1" (inside the group and outside it, together), built in v0.9.1 as "Condensation both ways".
- **Part D (decision 9 (b)), Decided; built in v0.9.1:** the four-force tick in the SU's worlds only, with its own pre-registration.
- **Safety (decisions 17 (b), 18 (b)), Decided:** `su start` refuses to begin without his key (built after v0.9.1, with `su owner set` for an SU started without one: his call "Attach once, recorded", 29 November 2026); a signed emergency freeze, a host action like sleep (not yet built).
- **Domains (decision 7), Decided:** from Association all the way up to Covenant. **Open:** which rung each way sits on. N48 can be read as placing the seven ways on rungs 5 to 11 in that order (Association 5, Right 6, Gifting 7, Exchange 8, Conquest 9, Inheritance 10, Covenant 11); that mapping is a reading of his page, not his call. How each way works in a world is drafted (generated, from his parent-and-child example) in the online decisions doc for him to confirm.

## Built in v0.9.1 (Part D and G3, his calls of 29 November 2026)

His calls: decision 9 (b) and B9 ("the four forces map onto the three phases"); G1 and G2 (gravity as the map); B6 dominance, "Both sides now"; a refused act "Repeats its last act"; B13 flattening, "Condensation both ways"; the four predictions; and, after a pilot run showed that the weak force gating every act starved the beings, "Interaction with others" for the weak force (N109). G3 "1": switch the saved SU by a signed update; G6 "1&2": the review fixes now, with Part D; G7 "2": the four-force test next.

- **The tick** (`wsai/life/forces.py`, on in the SU's worlds only): EMF proposes from the being's own map; gravity accepts by its locale's general map, by a pull from the dominance rule (energy at two orders, information at one, information 10% of the rule); strong does the accepted act and keeps the being in its last state when refused; weak sets how often it exchanges with others (its energy against its capacity, never below 0.2). A stalled accord group (its members condense under half the realm's rate, or its locale's others slower than the realm's) is a mass again. The numbers are realm laws (G4) that daughters vary.
- **G3:** `python -m wsai su switch seeding --sign keys/owner.key` switches a saved SU to the new seeding, recorded in its chain; the same command switches `feeding` and `four-force`, and `--off` switches back.
- **The review of pull request 3:** listed in the README's v0.9.1 section.
- **The test:** pre-registered (`docs/prereg_fourforce_v0.9.1.md`) and run (`docs/results_fourforce_v0.9.1.md`): P1 (beings closer to their locale's map) **Falsified**, 2 of 10; P2 (variety kept within a fifth) **Not supported**, 7 of 10; P3 (energy balances) **Supported**; P4 (natives survive as well) **Supported**, 10 of 10 in both.

## Acceptance tests to add

1. Every realm reports H, R* and N*; realms with H ≤ 1 are flagged.
2. With E1b on, a seeded realm starting at H just below 1 survives in most seeds once k is above the computed threshold; energy still balances.
3. With E3 on, natives persist to 2,000 rounds in at least 8 of 10 seeds in every Middle Realm world (pre-register this before running).
4. No new test reads across agencies or writes μ directly; all existing v0.8 tests still pass.
5. Before E4 is switched on, pre-register a novelty measure (distinct kinds alive, and new kinds per 1,000 rounds, per realm) and report it as it comes.

## Status

A, B and C are built in v0.9 (above); D is built in v0.9.1 (above); the rest of E4 remains proposals. Lesson code that demonstrates each item, in `codex/lessons/`: lesson01_starvation.py, lesson02_habitability.py, lesson03_habitability_map.py, lesson04_refinement.py, lesson05_evolution.py, lesson06_niches.py, lesson07_pointes.py, lesson08_gravity.py, lesson09_possibility_map.py, lesson10_universes.py, lesson11_powers_of_ten.py.
