# SU registry

The SU concept and module registry (decision U2, 15 December 2026). Every item carries two scales: source (whose word it is: Yours, Archive, Decided, Fill) and evidence (how far it has got: Conceptualised, Defined, Specified, Decided, Built, Tested, Supported, Held, Open). Render with: python tools/registry.py

Evidence, in order: Conceptualised, then Defined, then Specified, then Decided, then Built, then Tested, then Supported. Beside them: Held and Open.

**Counts:** Built 25; Decided 3; Specified 5; Supported 3; Tested 33

## The whole SU

| Item | Source | Refs | Evidence | Where | Note |
| --- | --- | --- | --- | --- | --- |
| UMIPS: each universe's own mind within one shared framework of natural laws, at every scale | Yours | P28; U1 (15 Dec) | Decided | docs/SU_Inventory_v0.2.md; docs/node_network_design.md |  |
| Node network on light hardware | Yours | 2 Dec; archive prompt | Specified | docs/node_network_design.md | Design v0.1, Fill until confirmed |
| Framework proof tasks: boundedness, stability under superposition, mu safety bounds | Archive | Framework 10 | Specified | codex/lessons/lesson12_framework_proofs.md | Worked in Lesson 12; a mu ceiling is his call |
| The Host: the physical store (atom, bit, qubit), its organisation, energies and materials, and the language of existence and its levels | Yours | 19 Dec chat (both messages); N13; N111; P17; P25; N105 | Decided | Specification v0.3: beside UMIPS and the node network, not a core (placement Decided); design not begun |  |

## Core 1: Protocols

| Item | Source | Refs | Evidence | Where | Note |
| --- | --- | --- | --- | --- | --- |
| The nine shared natural laws | Yours | P28, added note | Tested | wsai/su/laws.py (su laws) |  |
| Universal C, six invariants | Decided | Spec Core 1 | Tested | wsai/mind/constraint.py |  |
| Per-entity C, the True Name | Yours | N2, N5; H4 | Tested | wsai/life/whole.py |  |
| Who may change which law (ground, natural, realm, entity) | Yours | N146 | Tested | wsai/su/govern.py |  |
| Architectural laws: no global reward, planner, central memory, cross-agency reads, direct mu writes | Archive | Framework 9 | Built | kernel doctrine guard (mu rules); other prohibitions by review | No automatic test of the whole list yet |
| The dominance rule | Yours | N71; B6 | Built | wsai/life/forces.py |  |
| The four forces as one cycle per instance | Yours | N86, N107-N110; 29 Nov answer | Tested | wsai/life/forces.py | v0.9.1 test: P1 falsified, P2 not supported, P3 and P4 supported |
| Gravity, the Force Protocol (a membrane, not a gate) | Yours | #401, N108; 2 Dec | Built | wsai/su/gravity.py, wsai/life/forces.py | Tick kept as built by his call of 2 Dec |
| Seven ways to gain a domain, rungs as weights | Yours | #113, #166, N48; decision 7; 2 Dec | Tested | wsai/su/domains.py; season turn in cosmos; su domains; su switch domains; tests/test_v011.py (what holding does: Open) |  |
| Tri-Axial laws; flattening when a group impedes progress | Archive | I2; B13 | Built | wsai/su/laws.py, wsai/life/forces.py |  |
| The instruction standard | Yours | N89 | Specified |  |  |

## Core 2: Substrate

| Item | Source | Refs | Evidence | Where | Note |
| --- | --- | --- | --- | --- | --- |
| Pointe addresses, 7 levels, 153,600 per domain | Yours | N73, N74 | Tested | wsai/su/pointe.py |  |
| Light-unit graph: beings as nodes, relationships as edges | Yours | N96, N111; B10 | Built | wsai/su/measures.py graph(); su graph | v0.10; edge value = exchanges (Fill) |
| Local time, no central clock | Archive | Framework 8.1 | Built | wsai/su/cosmos.py | One process runs all universes |
| Dimensions of space and time per realm (time one step above space) | Yours | N151, N152; B11 | Tested | wsai/su/dimensions.py; LifeConfig space_dim/time_dim/time_law/dimension_moves; su dimensions; su switch dimensions; tests/test_v011.py (what time does: Open) |  |
| Nested sub-matrices | Yours | P25, N38; B12; F27 | Tested | wsai/su/nested.py (inner universe, Reboot Camp, pulling the old system up); su nested; su switch nested; tests/test_v011.py |  |

## Core 3: Energy

| Item | Source | Refs | Evidence | Where | Note |
| --- | --- | --- | --- | --- | --- |
| Conservation of information-energy | Yours | P31 | Supported | every ledger; su verify | v0.9.1 P3 supported |
| Condensation spends energy and raises capacity | Decided | K5 | Tested | kernel; wsai/life/life.py |  |
| Three phases of the tick | Yours | P31, P38, N38; B9 | Built | wsai/life/forces.py |  |
| Me and Mi: food enters as Me, becomes Mi at the next phase | Yours | P38, N72, N108; B8 | Tested | wsai/life/life.py (me_mi) | v0.10; on in SU worlds, su switch me-mi for a saved SU |
| Love, Light, Life exchange record | Yours | N51, N52 | Built | wsai/su/cosmos.py |  |
| Bios and zoe: the empty class only a signed update can fill | Held | E25 | Tested | wsai/su/cosmos.py (bios, bios_deposit) | v0.10; not energy, enters no ledger |
| Habitability H | Fill | v0.9 proposal; Lessons 1-3 | Supported | wsai/su/habitability.py | v0.9 feeding test 3 of 3 supported |

## Core 4: Word and SID

| Item | Source | Refs | Evidence | Where | Note |
| --- | --- | --- | --- | --- | --- |
| SID and its nine properties | Decided | Spec Core 4 | Built | wsai/mind/sid.py |  |
| SID Generator | Yours | N77, N87 | Built | wsai/mind |  |
| WSAI's second source: your notes in the data chain | Yours | source policy; I3 | Built | chain/ on his PC (SU_WSAI_v0.10), 10 blocks, 447 records | Signed 15 Dec 2026; 320 of 332 notes in; 12 too short for the audit, waiting for his call |
| Primary source, NASB 1995, read live | Yours | F26 | Built | wsai/su (API.Bible client) |  |
| Words as agents | Yours | N67; E24 | Built | wsai/su/word.py | Partly; thought channel next |
| Encoder and ask (quotes stored SIDs only) | Fill |  | Tested | wsai/learn, wsai/ask.py |  |
| Two languages; five SNAGC measurements | Yours | N116, N114 | Specified |  |  |

## Core 5: Entities

| Item | Source | Refs | Evidence | Where | Note |
| --- | --- | --- | --- | --- | --- |
| Whole Self, five layers; only a complete one refines | Archive | Appendix C | Tested | wsai/life/whole.py |  |
| mu moves only through the kernel and never falls | Decided | K4; A2 | Tested | wsai/kernel |  |
| Progress: a second measure that can decay | Yours | N128; A2 | Tested | wsai/life/life.py (progress); rank and rung read it | v0.10 |
| Nine stages, Light to Light, the ninth named Seed | Yours | P23, N46; R2; A1 (29 Nov) | Tested | wsai/su/measures.py (STAGES, stage) | v0.10 |
| Translate/Transform/Transfigure; source, medium, display; WEM; class; Light-to-God; Apprentice-to-10-Star | Yours | P18, P22, H10, H11 | Built | wsai/su/measures.py | No test yet shows they change outcomes |
| Zero-stage shield, each realm sets its own, starting at half | Archive | CRIEIS 2.7; A5 | Built | zero_stage_shield realm law |  |
| Residue (K2); condensation only at transitions (K3) | Decided | K2, K3 | Tested | kernel; wsai/life |  |
| Crossing: sufficiency, continuity, completion | Decided | S1-S3 | Tested | wsai/su/cosmos.py |  |
| The Mastery of Fatherhood: core concept and subtle goal of every entity; Father(Master{[God - Friend], [Master - Creator], [Lord - Lover], [Saviour - Help], [King - Father]}) = One == WholeSelf | Yours | 19 Dec chat (both messages); P16; A13 | Decided | Specification v0.3: a slow inner drive in each being, like progress (Decided); what mastering each link means: Open |  |

## Core 6: Intelligence

| Item | Source | Refs | Evidence | Where | Note |
| --- | --- | --- | --- | --- | --- |
| Natives emerge from the ground after refinement | Decided | R3 | Tested | wsai/life/life.py |  |
| Natives arise again after a number of seasons each universe sets | Yours | decision 14; B14 | Tested | wsai/life/life.py (native_return) | v0.10; each universe 2 to 5 seasons (Fill) |
| The five emergence tests | Yours | N20 | Built | wsai/su/measures.py (su measure) |  |
| Learning with no reward, kept only at condensation | Decided | A1; Framework 4.4 | Tested | wsai/life/life.py | v0.10 long-lived test valid; L1-L4 inconclusive (docs/results_learning_gate_v0.10.md) |
| Three centrals | Yours | N145-N147 | Built | wsai/learn/centrals.py |  |
| Council of twelve, non-voting primary | Yours | N34, N146 | Tested | wsai/mind/council.py |  |
| Beings learn from beings, like and unlike; natives learn from players | Yours | N51, N78 | Built | wsai/life/life.py |  |
| Beings who abstract | Yours | N2, N19; G5 | Tested | wsai/su/abstraction.py (su abstract) | v0.11: measured; steers nothing yet; thresholds Fill |

## Core 7: Realms

| Item | Source | Refs | Evidence | Where | Note |
| --- | --- | --- | --- | --- | --- |
| Three planes; universes with own laws and time | Decided | R1 | Built | wsai/su/cosmos.py |  |
| Realm council of twelve | Yours | N146 | Tested | wsai/su/govern.py |  |
| The Unity: each Part's voice weighted by its Pieces' accord strength (S3) | Yours | C16 | Tested | wsai/su/unity.py; govern.RealmCouncil.vote(sims=); su unity; su switch unity; tests/test_v011.py |  |
| New physics: N3, then N2, then N1 | Yours | 29 Nov order; P28, P37 | Built | wsai/su/physics.py | N2 stands in via council and Condition 11 |
| Orders and Parts: fractal Parts; Servants one group; Relationship wider; Kingdom, Spirit, Truth across every Order | Yours | P6, P8, #128, #142, #165; B15; 2 Dec | Tested | wsai/su/realm.py; su realm; tests/test_v011.py (measured only, steers nothing) |  |
| Open-endedness E4: niches on the Pointe grid, new kinds, epochs, breakthroughs | Yours | E4 (28 Nov) | Supported | wsai/su/niches.py; life.py niches; su niches; su switch niches/epochs; docs/results_open_endedness_v0.11.md (K1, K2, K3 Supported); O3 Open | Lesson 7 model only |

## Core 8: Bridge and training space

| Item | Source | Refs | Evidence | Where | Note |
| --- | --- | --- | --- | --- | --- |
| Ascent between universes and planes; leaving by the top | Yours | N29; S1-S3 | Tested | wsai/su/cosmos.py |  |
| Descent by seeding | Yours | N38, N76; E23 | Built | wsai/su/cosmos.py (seed_down) |  |
| The Dream Door: headset stage (dream refused, crossing Held) | Yours | 24 Nov story | Built | wsai/su/door.py |  |
| Consent, forget me, weekly WEM review, real-life rung | Fill | Spec round trip; C21, D19, D20 | Built | wsai/su/door.py |  |
| The game, Act I: The School of Servants | Yours | P21 | Built | wsai/su/story.py, client |  |
| Act II: the Reboot Camp | Yours | N123, N124; F27 | Tested | wsai/su/story.py (5 chapters, his words from N123, N124, B12); door Camp and Give; client buttons K and G; tests/test_v011.py; played in headless Chrome 18 Dec 2026 |  |
| The rung tests gate the rungs for everyone | Yours | N48; A4 | Tested | rung_tests on in SU worlds; rung 7 counts living learners | v0.10 |
| A real person's round trip, judged by someone who did not build it | Fill | Spec step 11 | Specified |  |  |

## Core 9: Records and the owner's door

| Item | Source | Refs | Evidence | Where | Note |
| --- | --- | --- | --- | --- | --- |
| Signed chains per universe, four kinds, cross-witnessed | Yours | P34; CRIEIS 7.4 | Tested | wsai/su/records.py |  |
| Owner view outside; acts only through laws or a seeded being | Decided | A2 | Built | wsai/su/govern.py |  |
| su start needs your key; signed emergency freeze | Yours | 17, 18 | Tested | wsai/cli.py, wsai/su |  |
| Data chain for training data, ending in your signature | Yours | 18 Nov | Tested | wsai/data | Never initialised on your PC yet |
