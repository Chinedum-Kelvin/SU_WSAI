# Build plan v0.11: the decided calls still to build

On 15 December 2026 he asked for every recorded decision to be built. v0.10 (branch `v0.10-decisions`) built eight of them, with tests:
- the nine stages, ending in Seed;
- progress (A2);
- the rung tests (A4);
- Me and Mi (B8);
- the being graph (B10);
- natives who arise again (B14);
- bios (E25).

The eight below are larger. Each touches how beings live, so each gets its own pre-registered check. Every number marked Fill is his to change. They are built in this order, because each one leans on the one before it.

| # | His call | Design (Fill where marked) | Test |
| --- | --- | --- | --- |
| 1 | **C16, the Unity**: "the Unity is the council, and each Part's voice is weighted by its Pieces' accord strength (S3)" | The realm council's twelve votes are weighted by the S3 strength of the accord groups each centre speaks for. Gravity's S3 measure already exists. With no groups, all twelve count alike (as now) | A realm-law vote where one group is far stronger gives that group more weight, never more than half the vote (Fill) |
| 2 | **Decision 7, domains, "Rungs as weights"**: "every way is open at every rung, but the lower ways come easier" | A domain is a set of Pointes a being holds. The seven ways (Association to Covenant, #166) each add Pointes. The chance of each way at a rung falls with its distance above that rung (Fill: halves per step) | Holding Pointes never creates energy; every way is seen at every rung |
| 3 | **B11, dimensions** (his weights 4: 40%, 1: 15%, 2: 15%, 3: 15%, 5: 15%; time one step above space; time noticed from the domain up) | Each plane gets a space dimension (moves allowed: The Deep 4, The Middle Realm 8, The Bright Expanse 8 plus a jump) and a time dimension one above it (N152). More directions open as a universe refines (option 4, the largest weight). Daughters may vary both (option 2) | The energy balance holds; moves never exceed the realm's dimension |
| 4 | **B12 and F27, nested realms; Act II, the Reboot Camp**: "a being who breaksthrough can be the origin of a new system … can provide resources … to help its old system" | A universe can hold an inner universe, its sub-matrix (P25), with its own laws. The Reboot Camp (N123, N124) is the first: entered through the Servants' school. A being that breaks through may seed or support its old system, with energy carried and never made | Crossing into and out of the inner realm keeps C and energy. Act II plays through in a browser |
| 5 | **B15 and 2 December, Orders and Parts**: fractal Parts; Servants one group; Relationship wider than Order; Kingdom, Spirit and Truth across every Order | Each being has a Relationship. Those with a duty in the Unity have an Order. Orders are Parts (#128) whose Pieces repeat the whole (#142). Kingdom, Spirit and Truth run through every Order, one per instrument | The structure is the same at every level (a fractal check). No being has an Order without a Relationship |
| 6 | **G5, beings who abstract**: "a being abstracts when its world model predicts well and others take it up, tested by Condition 11" | When a being's world-model residue stays low and others take up its acts, its rule becomes a candidate law of thought, kept only if it passes Condition 11 (an invariant of the natural laws kept) | Pre-registered: abstractions appear only where prediction is good. None breaks Condition 11 |
| 7 | **E4, the rest of open-endedness** (O1 to O6; niches on the Pointe grid) | Each Pointe gets a vector of conditions and each being a matching vector of traits; gain falls with the distance between them; new kinds come by mutation and combination; universes end and seed (O6). Lesson 7's model goes into the worlds | Pre-registered: the number of kinds alive grows without a set cap, and energy balances |
| 8 | **The architecture (U1)** | Kept as built: UMIPS inside, workshop outside. The node network follows `docs/node_network_design.md` once he confirms it | — |

Each item ships on its own branch with a pull request, its tests, and an update to `docs/registry/registry.json`.

## Progress (15 December 2026)

- **Built:** #6, G5, beings who abstract (`wsai/su/abstraction.py`, `su abstract`, `tests/test_v011.py`).
  - It is measured only and steers nothing yet.
  - Fill thresholds: the best-predicting tenth of a universe (residue at most 0.1), reached at least 5 others; Condition 11 is read as keeping the locale's most possible act among the being's top 2.
  - In a small grown SU, about 1 in 10 to 20 beings abstract, and some of their maps fail Condition 11 (independent constructions).
- **Order changed:** the Unity (#1) weights each Part's voice, so Orders and Parts (#5) must be built first. The order is now: #5, #1, #2, #3, #4, #7.

## Progress (18 December 2026): all seven built

Every item is on branch `v0.11-builds`, with tests in `tests/test_v011.py`. The suite: 238 passed, 2 skipped.

- **#5, Orders and Parts** (`wsai/su/realm.py`, `su realm`). Measured only. Elders: the most refined twentieth with a full cycle and a whole Whole Self (Fill). Mentors: the fifth most learned from. Traders: the third with the most faithful partners.
- **#1, the Unity** (`wsai/su/unity.py`, `su unity`).
  - Each Part speaks through one centre (`CENTRE_OF`, Fill).
  - Half the vote is held alike and no centre carries more than half (Fill).
  - The quorum still counts voices; the weights decide yes against no.
- **#2, domains** (`wsai/su/domains.py`, `su domains`).
  - The seven ways run at each season turn, with his B7 meanings.
  - Covenants are written in the universe's chain.
  - What holding a cell does is Open. Authority, Wealth and Power's reach is Open.
- **#3, dimensions** (`wsai/su/dimensions.py`, `su dimensions`).
  - **Correction to row 3 above:** his "4(40%)" is option 4 of the rebuilt list, a time law that daughters vary. It is not "more directions as a universe refines". The build follows the rebuilt list.
  - Space stays by plane.
  - With his weights, time ends up below space in The Middle Realm and The Bright Expanse, and equal to it in The Deep (seen in a grown SU). His pairing ("time one level above space") enters only through option 5 (15%). This is for him to look at.
- **#4, nested realms and Act II** (`wsai/su/nested.py`, `story.py`, the door and the client).
  - The Camp has no births (Fill), so it does not fill with its trainees' children.
  - A crossing that cannot finish puts the being back; the door now finds a player's twin again afterwards.
- **#7, E4** (`wsai/su/niches.py`, `su niches`). Pre-registered and run: K1, K2 and K3 Supported (`docs/results_open_endedness_v0.11.md`). O3, a whole realm breaking through, is Open.
- **#8, the architecture (U1):** unchanged, as decided.
