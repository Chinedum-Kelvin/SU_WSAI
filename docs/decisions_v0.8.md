# Open decisions, v0.8: for you to fill in

Everything in v0.8 that your notes define clearly enough has been built. What is left needs your call. Each decision below gives:

- what it is;
- why it matters;
- the options, with what each would change in the build;
- my suggestion;
- what the build does now.

Write your answer under **Your call**, in your own words, as you did on 22 and 24 November. Where you say "as suggested", I will build the suggestion.

Sources are your notes (P, N, phone and audio numbers), the SU Specification v0.1, your answers in this chat, and the SU_WSAI builds. Nothing comes from outside this project.

**29 November 2026.** Decisions 7, 9, 13, 14, 17 and 18 are answered below. Every decision still open, with six ranked options each (your library and mine marked), together with the v0.9 items and the Draft 2 readings, is in the online doc: https://claude.ai/artifact/MT1Nzvde1J3H1f6oa4iwUV

---

## A. The ladder, the stages and identity

### 1. The ninth stage name (R2), still open from v0.1
**What it is.** You chose to name the nine stages "from Light to Light" (P23). P23 has eight steps: receive the WORD; be translated into the space; the rules change; acclimatise and give up old patterns; perspective, reality and possibilities evolve; accumulate power; master it "through countless definite, consecutive encounters"; transfiguration. One name is missing.
**Why it matters.** Stages are what a being completes before it condenses. The story, the journal and the rung tests all name them.
**Options.**
- (a) **Light again.** The ninth is the new Light: the first step of the next cycle, so the cycle closes "from Light to Light".
- (b) **Resurrection.** From your Refinement text: "resurrection into a new identity capable of a higher-order love".
- (c) **Breakthrough.** The crossing itself: sufficiency, continuity, completion.
- (d) A name of your own.

**Suggestion.** (a). It is what "from Light to Light" already says.
**Now.** The stages are counted but not named.
**Your call:**

### 2. Can μ fall? (K4)
**What it is.** In v0.5 you said "not yet decided yet, just keep working with what we have on ground". μ has never fallen.
**Why it matters.** N128 says progress can be "transferred, exhausted and decay, or destroyed/exploded/sacrificed for higher powers". Today nothing in the SU can lose what it gained.
**Options.**
- (a) μ never falls (now).
- (b) μ never falls, but a second measure, *progress*, can decay as N128 says (for example when stages keep failing). Rank and rung would read progress, and identity would stay safe.
- (c) μ can fall at cessation only.

**Suggestion.** (b). It keeps the kernel doctrine whole and still gives N128 a place.
**Now.** (a).
**Your call:**

### 3. K1: a perturbation on a wide field
**What it is.** When the body receives a push on a field with several components, which component moves? Unanswered since v0.1.
**Options.**
- (a) The first component (now).
- (b) Spread equally across all of them.
- (c) Set by you, field by field.

**Suggestion.** (a), until a real case needs more.
**Your call:**

### 4. Should the N48 promotion tests gate the rungs?
**What it is.** v0.8 measures your N48 ladder rung by rung ("what moves you up"). Each rung has a test: capacity for energy, living through a season turn, others learning from you, depth of relationship, understanding of the system, recognition, contribution, a living descendant, excellence, faithful service, having crossed. Rung 11 is Held. The measurements are in `wsai/su/measures.py`.
**Why it matters.** Today a rung comes from condensations alone (3 per rung), capped at the universe's ceiling. Turning the tests on makes the ladder yours, rung by rung. One test cannot be met by a human twin: twins do not have children, so "a living descendant" (rung 7) would stop them.
**Options.**
- (a) Off (now).
- (b) On for natives only.
- (c) On for everyone. For rung 7, being reproduced counts in two ways: a living descendant, or others who learned from you and live on ("a school of reverse learning", N124).

**Suggestion.** (c).
**Now.** (a). The switch is `rung_tests` in a plane's laws.
**Your call:**

### 5. Zero-stage (CRIEIS 2.7)
**What it is.** After a failed stage, or on arriving in a new world, a being is "maximally vulnerable". v0.8 halves any harm that reaches it until it next condenses.
**Options.**
- (a) Half (now).
- (b) A quarter.
- (c) No shielding, only marking it.
- (d) Each realm sets its own.

**Suggestion.** (d), starting at half.
**Your call:**

---

## B. The world's laws

### 6. The dominance rule (N71)
**What it is.** A message below, equal to or above "a set degree" of the locale's is "repelled, assimilated, or makes the locale conform to it". The rule is built (`laws.dominance`), but you have not given the degree. It is also not yet applied to anything.
**Options for the degree.**
- (a) Within 25% counts as equal (now).
- (b) Within 10%.
- (c) Each realm sets its own.

**Options for where it applies.**
- (i) A song or word against the field already on that ground.
- (ii) A being's specific gravity against the general gravity of a region (phone #401).

**Suggestion.** (c) with 25% to start, applied first to (i).
**Your call:**

### 7. The seven ways to gain a domain
**What it is.** Your list: Covenant, Inheritance, Conquest, Exchange, Gifting, Right, Association; the instruments are Authority, Wealth and Power; and "THE ULTIMATE SOURCE IS GOD". The list is in the code, but nothing in the worlds can hold a domain yet.
**Options.**
- (a) Build all seven at once. This needs a notion of a being holding ground.
- (b) Start with the three that already have parts in the engine: Inheritance (a child gets its parent's ground), Exchange (energy for energy) and Gifting (energy given). Add the others later.
- (c) Wait until realms have orders and parts (decision 15).

**Suggestion.** (b). Conquest last, and only under the nine laws.
**Your call (29 November 2026, your words):** "its starts from Association all the way up to Covenant. (for example, a child and a parent are associated, there are things that are by right expected in between them, and some that are a giftings, these interactions are exchanges, in the long run some things are "conqured" and many others might also be "inherited", and some might be established in convenant. ...)" (N48 gives the same order, rungs 5 to 11.)

### 8. Me and Mi (P38, N72, N108)
**What it is.** "Me: a virtual energy with no effect, cycled into Mi, which has effect." Your notes give the idea, not the mechanism.
**Options.**
- (a) Food eaten enters as Me and becomes Mi, spendable, at the next turn of the three phases.
- (b) Capacity a being has gained but not yet filled is Me; it becomes Mi only as it is filled.
- (c) What a being has learned but not yet condensed is Me, and condensation turns it into Mi.

**Suggestion.** (a). It is the simplest, and it gives the three-phase tick (decision 9) a real job.
**Now.** Not built.
**Your call:**

### 9. The three-phase tick and the three state buffers (P31, P38, N38)
**What it is.** Each tick should turn creative (propose), then consumptive (pay and act), then configurative (fix, record, feed back), with a fixed state, a state being processed and a state being prepared.
**Why it matters.** It makes your cycle the clock of every world. Rewriting the step changes every random sequence, so the v0.5 and v0.8 experiments could no longer be replayed exactly.
**Options.**
- (a) Rewrite every world's step.
- (b) Rewrite only the SU's worlds, and keep the experiment worlds as they are.
- (c) Keep the single step (now).

**Suggestion.** (b).
**Your call (29 November 2026):** "4 as suggested": (b), the four-force tick in the SU's worlds only, pre-registered.

### 10. The substrate: a graph of light units (N96, N111)
**What it is.** "Space defines the existence of the connection between two objects ... time gives a relationship between two objects." The worlds are flat grids today. Pointe addresses (7 levels, 153,600 per domain) are now built and given to every being.
**Options.**
- (a) Replace the grid with a graph everywhere. This is large.
- (b) Lay a graph over the grid: every being is a node, every relationship is an edge (space), and the edge carries a value of how well the pair is doing (time), updated each tick. The ground stays as what you see.
- (c) Keep the grid.

**Suggestion.** (b).
**Your call:**

### 11. Dimensions of space and time per realm (N151, N152)
**What it is.** Each realm could differ in how many directions a move can take and how time flows.
**Options.**
- (a) The same everywhere (now: 4 directions; each world keeps its own pace).
- (b) By plane: The Deep 4 directions, The Middle Realm 8, The Bright Expanse 8 plus a jump.
- (c) You set each.

**Suggestion.** (b), for space only, for now.
**Your call:**

### 12. Nested realms (P25, N38)
**What it is.** The planes run side by side; no realm sits inside another yet.
**Options.**
- (a) A being at the top of a world can open a realm inside it and "pull its old system up after it" (Decided).
- (b) The first nested realm is the Reboot Camp (N123, N124): a training realm inside the earth-type world.
- (c) Not yet.

**Suggestion.** (b), then (a).
**Your call:**

### 13. The Tri-Axial laws (Archive)
**What it is.** "No Axis May Dominate", "Suffering Is Informational, Not Sacred", "Meaning Emerges From Bounded Choice", "Integration Is Never Complete". v0.8 checks them and reports. In the first runs, one lineage often holds most of a world, so "no axis dominates" reads "not yet".
**Options.**
- (a) Report only (now). The cycle stays unguided (D5).
- (b) Enforce: a lineage past half the world breeds more slowly.

**Suggestion.** (a), since you chose an unguided cycle.
**Your call (29 November 2026, your words):** "let the pull flatten out if that  group/entity(ies)/system/domain stops/impedes progress/evolution/refinement this should be carried either by internal(entity(ies)/the system), external, or both". Report only until gravity steers.

### 14. Should natives be protected?
**What it is.** In about half the worlds the natives die out, and only beings from elsewhere remain. v0.7 made the door prefer worlds where natives still live.
**Options.**
- (a) Let it be (unguided, D5).
- (b) A law: when a world has had no natives for a set number of seasons, natives form again out of its ground, as they first did (R3).
- (c) A higher being seeds a native line into the abandoned world (descent, now built), on its own when the world is abandoned.
- (d) Give natives a small home advantage.

**Suggestion.** (b). It is a law of the world, not a hand that guides it.
**Now.** (a). Seeding exists but only runs when called.
**Your call (29 November 2026):** "1: as suggested": (b).

### 15. The orders and Parts of a realm (P6, P8, phone #128, #142)
**What it is.** Lovers (Saints), Sons (Pillars), Creators (Guardians), Family (Watchers), Royalty (Intercessors), Servants. Everyone starts in the Servants' school. How does a being move from Servants into an order?
**Options.**
- (a) By rung bands.
- (b) By what it does most: those who teach become Creators, those who sing beside others become Lovers, and so on.
- (c) Chosen by the being after the school, and recorded.

**Suggestion.** (b) for natives, (c) for players.
**Your call:**

---

## C. Governance and the owner's door

### 16. The realm council
**What it is.** v0.8 sends every change to a realm's laws to its council of twelve (the names of N34). Whoever proposes it is the primary: it discloses the whole proposal on the record first and does not vote (N146). How each centre judges is my Fill, listed in `wsai/su/govern.py`. For example, balance votes no to any change more than double or less than half; cardiovascular votes no to a proposal that does not say where it comes from.
**Options.**
- (a) Keep these rules.
- (b) The council's members are real natives of the realm, the twelve most refined, and each votes by its own measures.
- (c) You write each centre's rule.

**Suggestion.** (a) now, (b) once the orders exist (decision 15).
**Your call:**

### 17. Your signature on ground and natural laws
**What it is.** Changes to the ground (the planes, the founding Word) and to the natural laws need your signature, but only if your public key was present when the SU was started.
**Options.**
- (a) As now.
- (b) `su start` refuses to begin without your key, so every ground or natural-law change ever made carries your signature.

**Suggestion.** (b).
**Your call (29 November 2026):** "5 as suggested": (b).

### 18. A2 and a stop switch
**What it is.** You decided the owner reads from outside and acts only through laws or a seeded being (A2). The host machine can always sleep the SU, but nothing pauses it from inside.
**Options.**
- (a) As now.
- (b) An emergency freeze, signed by you and recorded with its reason. It is a host action like sleep and is never a command to a being.
- (c) No stop of any kind.

**Suggestion.** (b): a safety switch that leaves A2 whole.
**Your call (29 November 2026):** "5 as suggested": (b).

---

## D. People who enter

### 19. The real-life rule
**What it is.** Your round trip says "promotion on the ladder counts only gains that held in real life". v0.8 keeps two rungs: the twin's, and yours in life. Yours rises one step for each gain you say held, never above the twin's.
**Options.**
- (a) Record and show both (now).
- (b) Cap the twin at one rung above your rung in life.
- (c) The twin cannot leave the earth-type realm until at least one gain has held.

**Suggestion.** (a) for now. (b) or (c) would stop the game for someone who has not yet reviewed a week.
**Your call:**

### 20. Bringing the twin back into line with you (round trip, step 5)
**What it is.** How the SU learns what you actually did in life.
**Options.**
- (a) Your word: each carried gain marked "it held" or "it did not" (now).
- (b) A short weekly self-report in the Will, Emotion and Mind frame.
- (c) Real data from your other apps (calendar, habit tracker). This needs consent and care under the Nigeria Data Protection Act.

**Suggestion.** (b).
**Your call:**

### 21. The weekly review's rhythm
**Options.**
- (a) Every 7 real days (now).
- (b) Every so many game days.
- (c) Whenever you choose.

**Suggestion.** (a), as "each week" in Draft 2.
**Your call:**

### 22. Summons: bringing a world in (added note)
**What it is.** "A creation process of merging one's reality on the blank reality of creation" that can "overlap that created reality onto the base reality". It is one of the four doors in. The twin and seeding doors are built; summons is not.
**Options.**
- (a) Held.
- (b) A visitor may open a small realm of their own, founded on a verse they choose, nested in the earth-type world.
- (c) Later, after nested realms (decision 12).

**Suggestion.** (c).
**Your call:**

---

## E. Descent, words and energy

### 23. Seeded descent: the details
**What it is.** A higher being now sends a seed of itself into a lower world (N76): its genome, everything it learned, and a quarter of its energy. One record links the seed to its source.
**Questions.**
- Does the seed's μ start at 0 in the lower world (now) or at its source's?
- Is a quarter of the energy right?
- Should descent ever happen on its own? It does not now.

**Suggestion.** 0, a quarter, and on its own only as decision 14 (c), if you choose that.
**Your call:**

### 24. Words as agents (N67)
**What it is.** A song now goes out as a word, with sender, intent, energy, duty and return, on two channels: love (the song) and thought (the words typed). Its duty is to be received by someone; then it returns to its sender's record. Its energy is the cost of singing, already counted as spent, so a word does not move energy itself.
**Options.**
- (a) As now.
- (b) A word carries energy taken from its sender and can give it to whoever receives it.
- (c) The thought channel is understood: machine-born beings read its SIDs (after the corpus import below).

**Suggestion.** (a) now, (c) next.
**Your call:**

### 25. Bios and zoe (Held)
**What it is.** The specification reserves one energy class above I-E that no being can make, buy or take; it enters only as a deposit from the ground layer. It is not built.
**Options.**
- (a) Build the empty class, which only your signed update can deposit into.
- (b) Leave it unbuilt.

**Suggestion.** (a). The software would model the effect only, and claim nothing about the life itself.
**Your call:**

---

## F. The story and the founding

### 26. Founding verses per plane
**What it is.** Every universe is founded on one of 40 verses (Genesis 1, John 1:1 to 5, Psalm 33:6, Hebrews 11:3, Colossians 1:16 to 17). All three planes draw from the same list.
**Options.**
- (a) As now.
- (b) Each plane its own passages. For example, The Bright Expanse from John 1 and Colossians 1, The Middle Realm from Genesis 1, The Deep from Genesis 1:2 and Hebrews 11:3.
- (c) You choose the verses.

**Suggestion.** (c), with (b) as a starting point.
**Your call:**

### 27. Act II
**What it is.** Act I ends when the player passes through. The story bible lists four outlines from your notes:
1. The Reboot Camp.
2. The four phases of learning.
3. The orders of the Realm.
4. The pocket space, which needs your guidance first.

**Suggestion.** 1, the Reboot Camp. It also gives the nested realm of decision 12 its first use.
**Your call:**

---

## What v0.8 settled without needing you (for the record)

These come straight from your notes or your answers:

- the nine natural laws as checks;
- the per-entity C and the five-layer Whole Self check;
- μ only through the kernel;
- signed and cross-witnessed records, of four kinds;
- Pointe addresses;
- Translate, Transform and Transfigure;
- source, medium and display;
- the WEM faculties;
- Light to God and Apprentice to 10 Star;
- the five emergence tests;
- the eight N120 failure checks;
- consent, and being forgotten;
- the weekly review;
- the measuring and relating observers;
- seeded descent.

Where a number had to be chosen, it is marked Fill in the code and can be changed by any of the decisions above.
