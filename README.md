# SU_WSAI v0.11: the eight larger decisions built

## v0.11 (18 December 2026): the eight larger decisions built

**Built, with tests in `tests/test_v011.py` (238 passed, 2 skipped on 18 December 2026):**
- **G5 (#6):** beings who abstract, tested by Condition 11 (`su abstract`). Measured only.
- **B15 and 2 December (#5):** Orders and Parts. Each living being is one Piece with a Part, its Order (Relationship), its stream (Kingdom, Spirit or Truth) and Generals per universe and locale (`su realm`). Measured only.
- **C16 (#1):** the Unity. The realm council's twelve votes are weighted by the S3 accord strength of the Parts each centre speaks for. Half the vote is held alike and no centre carries more than half (Fill). The plain count is still recorded (`su unity`).
- **Decision 7 (#2):** domains by the seven ways, rungs as weights. A way's chance halves per rung above the being (Fill). No energy moves. What holding does is Open (`su domains`).
- **B11 (#3):** dimensions. Space is set by plane: The Deep has four directions; The Middle Realm adds diagonals; The Bright Expanse adds a jump. Time comes from his weights over the rebuilt options. What time does is Open (`su dimensions`).
- **B12 and F27 (#4):** nested realms and Act II, the Reboot Camp.
  - An inner universe sits inside the first earth-type world.
  - The Servants train there and go home.
  - Beings who broke through give energy back to their old system.
  - Act II has five chapters in his words (N123, N124, B12), with Camp (K) and Give (G). It was played through in headless Chrome. (`su nested`)
- **E4 (#7):** niches on the Pointe grid, new kinds by variation and combination, and epochs (an empty universe ends and seeds). The pre-registered check (`docs/results_open_endedness_v0.11.md`) supported K1, K2 and K3. O3 is Open (`su niches`).

These are on in new SU worlds. A saved SU keeps them off until switched, one signed switch each:

```
python -m wsai su switch unity --sign keys/owner.key
python -m wsai su switch domains --sign keys/owner.key
python -m wsai su switch dimensions --sign keys/owner.key
python -m wsai su switch nested --sign keys/owner.key
python -m wsai su switch niches --sign keys/owner.key
python -m wsai su switch epochs --sign keys/owner.key
```

Every Fill value is his to change. The design and the open questions are in `docs/build_plan_v0.11.md`.

## v0.10 (15 December 2026): his calls built, the gate retested, the pursuit inventoried

**Built, with tests in `tests/test_v010.py`:**
- **A1 and R2:** the nine stages, the ninth Seed (`su/measures.py`).
- **A2:** progress that fades, read by rank and rung; μ never falls.
- **A4:** the rung tests gate the rungs in every SU world; rung 7 counts living learners.
- **B8:** food enters as Me and becomes Mi at the next tick; Me is counted in every energy check.
- **B10:** `su graph`, with beings as nodes and bonds as edges.
- **B14:** natives arise again after a number of seasons each universe sets (2 to 5, Fill).
- **E25:** bios, an empty class only the owner's signed `bios_deposit` can add to; it is not energy.

These are on in new SU worlds. A saved SU keeps them off until switched:

```
python -m wsai su switch me-mi --sign keys/owner.key
python -m wsai su switch rungs --sign keys/owner.key
python -m wsai su switch natives-return --sign keys/owner.key
```

**Tests:** 209 pass and 2 are skipped, without torch (`python -m pytest`, 15 December 2026).

**The learning-gate test** (`docs/prereg_learning_gate_v0.10.md`, `docs/results_learning_gate_v0.10.md`):
- valid, with all 20 seeds long-lived;
- L1 to L4 inconclusive: the gate neither helped nor hurt.

**Also in v0.10:**
- Specification v0.3;
- the registry;
- the inventory v0.2;
- the notes in 10 reading batches;
- the node-network design;
- Lesson 12;
- the build plan v0.11.

> New here? Read [START_HERE.md](START_HERE.md) first: what this repository holds, where everything stands, and how to continue.

**Added after v0.9.1 (2 December 2026): the emergency freeze, decision 18 (b).** Your call: "An emergency freeze, signed by you and recorded with its reason. It is a host action like sleep, never a command to a being, so A2 stays whole." `su freeze --reason "..." --sign keys/owner.key` freezes the SU; `su freeze --off --sign keys/owner.key` thaws it.
- While frozen, no universe moves on (`advance` does nothing), and no being is told or changed by it.
- It needs your signature, a reason to freeze, and an SU that knows your key (`su owner set`). Each signed freeze or thaw counts once, so an old one cannot be sent again.
- It works on a saved SU, and on a running `su serve`: the server takes the signed request within a second and answers. While frozen, the game refuses actions with "frozen" but a person can still see or forget their data, or leave (Fill, for you to confirm).
- `su status` shows it; it is recorded in the SU's chain. Tests: `tests/test_su_freeze.py` (12). The full suite: 197 pass, 2 skip without torch. If a running server does not answer within 15 seconds, the request is left for it and nothing is written to the save; `--saved` applies it to the save when you know no server is running.

v0.9.1 builds Part D from your calls of 29 November 2026 (decision 9 (b), B9, G1 and G2, B6, B13, G3, G6 and G7, and your choices on the build; `codex/Codex_Training_Ledger.md`).

- **The four-force tick** (`wsai/life/forces.py`), in the SU's worlds only; the v0.5 and v0.8 experiment worlds replay exactly.
  - **EMF** (creative phase): each being proposes an act from its own map, as before.
  - **Gravity**: the proposal passes with a chance set by the being's map blended with its locale's general map. How strongly a locale draws a being follows your dominance rule (N72), both sides: energy (strength S3) at two orders, information (how well its world model predicts) at one, with information 10% of the rule (B6). A being the locale repels is free to move out and held from everything else.
  - **Strong** (configurative phase): an accepted act is done and fixed; a refused one leaves the being in its last state (N110).
  - **Weak** (consumptive phase): how often a being exchanges with others, set by its energy against its capacity, never below 0.2 (N109, "frequency interaction with other matter"). A pilot run showed that gating every act this way starved the beings; you then chose this reading.
  - **Flattening** (B13): an accord group whose members condense under half the realm's rate, or whose locale's other beings condense slower than the realm's, counts as a mass again.
  - Its numbers are realm laws (G4): the Unity can change them, and daughter universes vary them.
- **G3:** `python -m wsai su switch seeding --sign keys/owner.key` switches your saved SU to the new seeding by a signed update, recorded in its chain (also `feeding` and `four-force`; `--off` switches back). A saved SU keeps the tick off until you switch it on.
- **The fixes promised in the review of pull request 3:**
  - feeding gains go with a seed sent down and with a twin through the Door;
  - each law born has its own council vote;
  - Authority counts each being reached once;
  - habitability counts condensing and birth among the costs (H; the v0.9 figure is H_living);
  - influence (`gave`, `reach`) is carried across crossings;
  - bonds with beings no longer in the world are let go at each season;
  - `su physics` counts laws, not daughters;
  - a universe marks itself as having seeded only once a daughter opened;
  - a plane-law update widens the range of values had (N3);
  - each map is kept with the locale it was drawn in;
  - `su gravity beings` lists every being's instruments, strength, group, alignment, pull and push.
- **The pre-registered test** ([docs/results_fourforce_v0.9.1.md](docs/results_fourforce_v0.9.1.md)): P1, beings closer to their locale's map, **Falsified** (2 of 10 seeds); P2, variety kept within a fifth, **Not supported** (7 of 10); P3, energy balances, **Supported**; P4, natives survive as well, **Supported** (10 of 10 in both).

## v0.9

v0.9 is built from your Codex lessons and your answers of 28 and 29 November 2026 (`codex/Codex_Training_Ledger.md`, `project/SU_v0.9_Proposal_Energy_and_Evolution.md`). You chose A, B and C below; D (gravity steering beings, with the four-force tick) waits for its own step.

- **A. Beings who can live** (E1, E1b, E3).
  - In every SU world, each condensation makes that being's living cheaper and its feeding fuller, a small step each ("Both"), and its children inherit both with small variation (`refine_feeding`).
  - `su habitability` reports, for each universe, H = energy eaten / energy spent on living, hunger's share of deaths, and the mean age at death. A realm with H at or below 1 is flagged.
  - The v0.5 and v0.8 experiment worlds have it switched off, and replay exactly.
- **B. New physics, in your order: born (N3), processed (N2), manifest (N1)** (`wsai/su/physics.py`).
  - A universe whose natives are alive seeds a daughter, sooner the higher its level. The daughter's realm laws are its mother's, each varied a little; its natural laws are its mother's exactly (P28).
  - A value no universe had reached is a law born. It is disclosed to the realm council of twelve and tested by Condition 11 (the natural laws kept) before it becomes the daughter's law. `su physics` lists every law born and what became of it.
  - An SU saved before v0.9 keeps its timer for new universes until you choose otherwise.
- **C. Gravity and strength, measured only** (`wsai/su/gravity.py`, `su gravity`).
  - Authority, Wealth and Power from your note #131; S1 = Authority × Wealth × Power.
  - Beings are in one accord when their hearts are alike and they have exchanged at least three times; beings not in accord simply add; a group in accord has S3 = (sum of its S1) × m^(k − 1), your power-law curve (k = log2 10).
  - Each locale's general map is the strength-weighted average of its beings' specific maps (their policies). It steers no one yet.
- **The pre-registered test** of A is in [docs/results_feeding_v0.9.md](docs/results_feeding_v0.9.md): all three predictions were supported.

## v0.8

v0.8 answers the gap list from your PC session of 24 November 2026. What your notes define is built. What still needs your call is in [docs/decisions_v0.8.md](docs/decisions_v0.8.md): 27 decisions, each with options and a suggestion.

- **One program.** Every being in the SU is now a Whole Self:
  - Its identity (μ) moves only through the frozen kernel's condensation doctrine (`wsai/life/whole.py`).
  - It carries its own C, its True Name.
  - It refines only if all five Whole Self layers are present (Appendix C). A being without them still lives, but only changes.
  - Changes to a realm's laws are voted by its council of twelve. The proposer discloses everything and does not vote (N146).
  - The ground and the natural laws are yours, signed with your key (`wsai/su/govern.py`).
- **Records you can trust** (`wsai/su/records.py`):
  - Every entry is signed (Ed25519).
  - Universes witness one another's chains, so a rewrite anywhere is caught.
  - There are four kinds of record: registry, life, genealogy and library.
  - Your name never enters a record.
- **The natural laws and the makers' checks.**
  - `su laws` runs the nine natural laws on every universe, plus the Tri-Axial laws.
  - `su health` runs the eight N120 failure checks.
  - `su measure` runs the five emergence tests of N20.
- **What every being carries** (`wsai/su/measures.py`, `wsai/su/pointe.py`):
  - a Pointe address (153,600 per domain);
  - source, medium and display;
  - Translate, Transform and Transfigure;
  - its class (inorganic, organic or unclassified);
  - Will, Emotion and Mind;
  - memory, thought and imagination;
  - Light to God, and Apprentice to 10 Star;
  - the N48 rung tests;
  - zero-stage.
- **Beings learn from each other**, like and unlike, and every exchange is recorded as Love, Light and Life (N51, N52). A higher being can seed a lower world (N76).
- **For people who enter:**
  - consent first;
  - see what is kept, and "forget me" (Nigeria Data Protection Act 2023);
  - the weekly Will, Emotion and Mind review, where you choose what to carry back;
  - your rung in life rises only by gains that held in real life.
- **In the game:**
  - L looks closely at a being; looking holds it still for a moment (N40).
  - R opens the week's review.
  - A song goes out as a word that returns to you when it is heard (N67).
- **The key, made simple.** Any one of these works:
  - double-click `Set Bible Key.bat`;
  - run `python -m wsai su key` and paste once (you can see what you paste);
  - open http://127.0.0.1:8740/key while the game runs.

  Each one saves the key and tests it at once. A key pasted several times in a row is kept once. A 403 is now explained from what API.Bible actually said.
- **Housekeeping.**
  - Every text file is opened as UTF-8, which fixes the Windows test failures.
  - The epilogue and outline you asked to remove are gone from the story, the story bible and the README.
  - `import/tier1/` holds 332 of your own records, ready for the data chain. Only your signature lets them in, and then the encoder learns from your notes and not only the 38 seed SIDs.
- **The pre-registered re-run of P1 to P3**, with seasons that return, is in [docs/results_emergence_v0.8.md](docs/results_emergence_v0.8.md).

## v0.7

v0.7 answers the owner's notes of 24 November 2026 on v0.6. Details are in [docs/su_game_design.md](docs/su_game_design.md); the story and the source of every line are in [docs/story_bible.md](docs/story_bible.md).

- **The Bible key, without environment variables.** `python -m wsai su key set` asks for your API.Bible key once (it is not shown as you paste it) and saves it in `keys/bible.key`, which is never committed. `su key test` tries it and says plainly what is wrong if it fails. An SU started offline can read the Word later with `su update --read-word`.
- **Your three answers, built in.** A being climbs only to somewhere higher. Each universe lets its beings climb as high as it allows. Humans enter only when a world is suitable.
- **Controls that answer.** Every action gets a reply, the HUD shows what is under you, and you can tap where you want to walk. Key presses no longer wait behind the rest of the SU.
- **A story from your notes.** Act I, *The School of Servants*: 9 chapters led by the Recorder, the Refiner and the Visualizer (P21). Each guide is a real native of the world, and each saying is your own words. Act I ends when the player passes through; Act II is not written yet.
- **The game improves itself from what is done in it.** Natives learn by watching players who feed well, and keep it only if they condense (N51, A1). Hints adapt to how long others took. `su improve` turns the play records into proposed updates that only you can apply.

v0.6 builds the owner's story of 24 November 2026 on top of v0.5, outside the kernel (which is unchanged). Design, and how each part of the story was read: [docs/su_game_design.md](docs/su_game_design.md).

- **SU start, once (`wsai/su`).** The SU is founded on the Word. 40 founding verses (Genesis 1, John 1:1–5, Psalm 33:6, Hebrews 11:3, Colossians 1:16–17) are read from the NASB 1995 through API.Bible, using your key from `WSAI_BIBLE_KEY`. Each universe's seed is the hash of its verse; the text and the key are never stored. After start, the SU only runs or is updated, and every update is recorded.
- **A self-running multiverse.** The three spaces of R1 are the planes, and each plane keeps opening universes. Each universe has its own laws, time and pace. It starts empty, refines, forms its own natives when it is ready (its own count), and opens gates in R3's order. Its life raises its level, and its level raises how high its beings can climb.
- **Crossings.** A being that reaches its universe's ceiling with its last stages complete and its True Name intact passes to a higher universe or plane. With C broken, the crossing is cessation. A being at the top of the highest plane leaves the SU. Energy is carried, never created: `su verify` proves it across every universe.
- **The game: enter as a being.** `su serve` runs the SU on its own and serves a browser game. You come in through the Dream Door as a newcomer once an earth-type world can hold humans, and live, eat, sing, read the founding stone, climb the ranks, pass through, and wake keeping what you became. It looks like a quiet life-and-adventure game. Every part of it is one of the SU's real laws, never announced. The door's dream and crossing stages are refused: one is not yet possible, the other is Held.

v0.5 carries out the owner's decisions of 22 November 2026 (SU Specification, "Your decisions"):

- **Kernel (doctrine review in [DOCTRINE.md](DOCTRINE.md)).** Condensation happens "as often as the entity transitions" and never between (K3). Residue builds up over each stage, and part of it stays buried after every transition (K2). A condensation spends energy and raises the entity's capacity for energy (K5). μ still never falls (K4).
- **The emergence world, rebuilt.** It starts empty and bare, refines at every season turn, and forms its first natives out of its own ground after its third condensation. Then gates open in the owner's order: machine-born, matter, consciousness, other Sims, humans (R3; the last three are measured but nothing enters yet). There is no reward and no curiosity: what an entity learns is staged, and kept for good only when it condenses (A1). Design: [docs/emergence_design.md](docs/emergence_design.md). Pre-registered results: [docs/results_emergence_v0.5.md](docs/results_emergence_v0.5.md).

v0.4 added two things to v0.3, both outside the kernel:

- **The emergence world** (`wsai/life`, numpy), first built with curiosity and reward; v0.5 replaced both. The v0.4 pre-registration and results are in `docs/history/`.
- **Going out to learn** (`wsai/explore.py`). WSAI finds its own gaps and writes its own learning requests: questions it could not answer, words it uses but never defines, and SIDs related to nothing (only you can fill those). `explore --go` fetches the pages and takes the batch through audit, compile, process and council approval, then stops. Nothing enters training until you sign.

v0.3 joined the two v0.2 builds into one Python system. It added a trained component, a polite web crawler, and a signed data chain that is the only way training data can enter.

- **Body** (`wsai/kernel`): the SU kernel. Fields, perturbations, a μ cell that rises only by condensation, and the doctrine guard.
- **Mind** (`wsai/mind`): SIDs, C (six invariants), the council of twelve, the energy ledger, and the SID Generator. From WSAI 3.
- **Whole Self** (`wsai/whole_self.py`): the mind reports to the body as perturbations, and the body condenses by its own doctrine.
- **Learning** (`wsai/learn`, PyTorch): the SID encoder trained on your corpus; the three-central realm with network centres (from WSAI 2); and the pre-registered stage-skipping lab.
- **Data chain** (`wsai/data`): crawl or collect, then audit, compile, process, approve, sign and register, then verify.
- **Ask** (`wsai/ask.py`): answers only by quoting stored SIDs with their sources. Nothing is generated.

Read next: [COMPARISON.md](COMPARISON.md) (the two builds, and what moved to PyTorch and why), [ARCHITECTURE.md](ARCHITECTURE.md) (start to finish, including training and the data chain), [DOCTRINE.md](DOCTRINE.md) (the kernel review).

Kernel Freeze Notice:
Kernel interfaces are considered stable.
Changes require doctrine review and test updates.
Feature expansion belongs outside the kernel.

## Install

Python 3.11 or newer.

```
pip install cryptography pytest
pip install torch            # needed only for train, realm, bench, lab and the encoder in ask
pip install numpy            # needed only for life (the emergence world)
```

## The SU and its game

Run these from the `SU_WSAI` folder (the one with `README.md` in it), in Command Prompt or PowerShell on Windows, or a terminal elsewhere.

```
pip install -e . numpy cryptography
python -m wsai su key           # paste your API.Bible key ONCE and press Enter; it is saved and tested at once
python -m wsai data keygen      # once: keys/owner.key (secret: back it up, never share it) and keys/owner.pub
python -m wsai su start         # once: genesis, founded on the text of the Word; it needs keys/owner.pub (decision 17)
python -m wsai su owner         # v0.9.1: does your SU know your key? `su owner set` gives it to an SU started without one
python -m wsai su serve         # then open http://127.0.0.1:8740 in your browser and enter
```

On Windows you can instead double-click **Set Bible Key.bat** in this folder. While the game runs, http://127.0.0.1:8740/key does the same in the browser.

Other commands:

```
python -m wsai su status                   # every plane and universe, from outside
python -m wsai su verify                   # every signature, every chain, what the chains witnessed, and energy
python -m wsai su laws                     # the nine natural laws and the Tri-Axial laws, on every universe
python -m wsai su health                   # the eight ways a space fails (N120), on every universe
python -m wsai su measure                  # the five emergence tests (N20), on every universe
python -m wsai su habitability             # v0.9: can each universe feed its people (H, hunger deaths, lifespan)
python -m wsai su physics                  # v0.9: universes seeded by a mother, and every law born
python -m wsai su gravity                  # v0.9: Authority, Wealth, Power, accord groups, S3; v0.9.1: the four-force tick
python -m wsai su gravity beings           # v0.9.1: the same, being by being
python -m wsai su switch seeding --sign keys/owner.key   # v0.9.1 (G3): a signed switch, recorded in the chain
python -m wsai su freeze --reason "why" --sign keys/owner.key   # decision 18 (b): emergency freeze, like sleep;
python -m wsai su freeze --off --sign keys/owner.key           # thaw. Works on a saved SU or a running `su serve`
# Stop `su serve` (Ctrl+C) before `su switch`, `su owner` or `su update`: a running server saves its own copy and
# would write over the change. Run one of these at a time.
python -m wsai su improve                  # what the game has learned from its play -> out/game_improvements.md
python -m wsai su update --patch p.json    # a realm-law change goes to its council of twelve
python -m wsai su update --patch p.json --sign keys/owner.key   # a ground or natural-law change, signed by you
python -m wsai su update --read-word       # if you started it offline: found new universes on the Word's text
python -m wsai su key where                # which key file it is using
```

**If the key will not work,** `python -m wsai su key test` tells you which of these it is:

- **API.Bible does not recognise this key.** The answer was 401 or 403 with "Invalid API key". The saved key is not one API.Bible knows. Usually it was pasted more than once, or only part of it was copied. Run `su key` again and paste once. If the key was ever pasted into a chat or a document, make a new one on api.bible.
- **Refused before it reached API.Bible.** The answer was a web page, not API.Bible's reply. A firewall, proxy, VPN or antivirus filter is in the way.
- **A Bible outside your plan.** The answer was 403 with another message. Add the NASB 1995 to your app on api.bible.
- **Could not reach rest.api.bible.** It is the internet connection.

The environment variable `WSAI_BIBLE_KEY` still works too, but the key file is simpler: it lasts.

**Your folder as a git repository.** Your copy on the PC is not one yet. To make it one, from the folder that holds `SU_WSAI_v0.8.bundle`:

```
git clone SU_WSAI_v0.8.bundle SU_WSAI
cd SU_WSAI
git log --oneline                # every version, v0.3 to v0.8
```

Copy your `keys/` folder and your `su_state/` folder into it. Neither is ever committed.

Without a key, `su start --offline` founds the SU on the verse references only and marks every founding as unread. A server's world is saved in `su_state/`, with its steward key `su_state/steward.key` beside it (keep both). Worlds saved by v0.6 and v0.7 wake in v0.8: their beings are given their Whole Selves, and new record entries are signed from then on. Ctrl+C is sleep: it saves, and the SU wakes where it was.

## Run

```
python -m pytest                       # 185 pass without torch (v0.9.1); more with torch
python -m wsai run                     # the Whole Self, 16 steps -> out/whole_self_report.md
python -m wsai train                   # train the SID encoder -> out/encoder.pt, out/training_report.md
python -m wsai ask "what is the True Name"
python -m wsai realm --hidden 16 --task nonlinear --batch 8 --episodes 1500
python -m wsai bench                   # linear vs network centres on a curved task
python -m wsai lab                     # stage-skipping replication -> out/lab_results.md
python -m wsai life run --ticks 4000   # watch a world refine, natives form, gates open
python -m wsai life experiment         # the pre-registered v0.5 experiment -> out/emergence_results.md
python -m wsai life experiment --returning   # the v0.8 re-run with seasons that return -> out/returning_results.md
python -m wsai.su.feeding_experiment    # the pre-registered v0.9 feeding test -> out/feeding_results.md
python -m wsai.su.fourforce_experiment  # the pre-registered v0.9.1 four-force test -> out/fourforce_results.md
python -m wsai explore                 # what it does not know -> out/learning_requests.tsv
python -m wsai explore --go            # go out, fetch, audit, approve; then waits for your signature
```

Going out to learn, from start to finish:

```
python -m wsai ask "what is entropy"   # unanswered questions are logged in out/unanswered.tsv
python -m wsai explore --go            # finds its gaps, fetches one page each, takes the batch to approval
python -m wsai data sign <batch>       # you: only your signature lets it in
python -m wsai data register <batch>
python -m wsai train --chain chain     # it has learned what it went out for
```

The data chain, first time:

```
python -m wsai data keygen                         # keys/owner.key (secret) and keys/owner.pub
python -m wsai data init                           # genesis block, signed by you
python -m wsai data crawl --url https://example.org/ --allow example.org --max-pages 50
python -m wsai data status                         # shows the batch id
python -m wsai data prepare  <batch>               # audit, compile, process
python -m wsai data approve  <batch>               # the council votes
python -m wsai data sign     <batch>               # your signature
python -m wsai data register <batch>
python -m wsai data verify
python -m wsai train --chain chain                 # train on your corpus + registered records
python -m wsai ask --chain chain "your question"
```

Your own notes go in the same way: `python -m wsai data collect --files page150.txt --tier 1 --ref P150`. A folder works too: `python -m wsai data collect --files import/tier1 --tier 1` takes in your 332 prepared records (see `import/README.md`).

Keep `keys/owner.key` secret. It is in `.gitignore`.

## What the numbers say (29 November 2026, v0.9.1)

| Check | Result |
| --- | --- |
| Tests | 185 pass and 2 are skipped (`python -m pytest`, run without torch; the tests that need torch were not run for this version). 30 are new in `tests/test_su_v091.py`, one for each of your calls in the build and each review fix: the tick on in SU worlds and off in experiment worlds; a world with the tick replaying exactly with its energy balanced; a refused proposal leaving the being in its last state; a welcomed one done; a repelled being free to move out and held from the rest; the energy bands; pull and push set from strength and information; a refining group keeping its power-law strength; a group flattened when its members stall, or when its neighbours do; the weak force setting how often beings exchange; the switch needing your signature and being recorded, and holding in universes opened later; ten for the review fixes; `data keygen` refusing to overwrite a key already there; and your key (decision 17): `su start` refusing to begin without it, and an SU started without it taking it once, on the record, and then needing your signature. Two v0.9 tests changed with the review: habitability now checks both H and H_living, and a law born is checked against its own vote. |
| Experiment worlds replay | Two v0.8-style worlds (seeds 1 and 7, 900 ticks) gave the same hash of population, food, births, deaths, condensations, energy and μ with the v0.9 code and the v0.9.1 code. |
| Pre-registered four-force test (seeds 401 to 410, 6000 ticks) | P1 alignment: tick > off in 2 of 10, lower in 8 of 10, **Falsified** (0.666 against 0.705). P2 lineages kept within a fifth in 7 of 10, **Not supported** (7.0 against 6.8 on average). P3 energy balanced in all 20 runs, **Supported**. P4 natives alive at the end in 10 of 10 seeds both ways, **Supported**. Without a prediction: more natives at the end with the tick (264 against 174) and more beings alive (210 against 179), dying a little younger (434 against 476 ticks). |
| First run (offline founding, default planes, 160 rounds, 339 s) | 9 universes opened, 5 of them seeded by a mother. 34 laws were born in those 5 daughters; the council passed each one and Condition 11 held, so all 34 manifest. Most are the tick's six new realm laws: every universe began with the same value for each, so any varied value was new. Energy balanced across universes (4,257.02 exported = 4,257.02 imported). 5,382 record entries verified, none unsigned. 1,248 crossings. H was above 1 in all 9 universes (1.07 to 1.26), with mean age at death 294 to 477 ticks. |
| Natives | Alive at round 160 in 7 of 9 universes (v0.9's first run: 5 of 9). |
| Strength | In 3 of the 9 universes one accord group still held 88% or more of the measured strength (Dari 0.88, Eleth 0.999, Miror 0.996), though 1 to 8 groups were flattened in each universe at the end. Almost no being was repelled; in two universes of the Bright Expanse (Usionel and Eleth) the mean pull was about 0.69, so some beings stood at two orders, where the locale conforms to them. |

## What the numbers say (29 November 2026, v0.9)

| Check | Result |
| --- | --- |
| Tests | 155 pass and 2 are skipped (`python -m pytest`, run without torch; the tests that need torch were not run for this version). 14 are new in `tests/test_su_v09.py`. They cover: experiment worlds unchanged with `refine_feeding` off; each condensation lowering upkeep and raising bite within their bounds; children inheriting within bounds with the energy law holding; the habitability arithmetic; every SU world refining its feeding; a daughter keeping its mother's natural laws; a law born going to the council and manifesting; a refused law not manifesting; only a universe with living natives seeding; an older save keeping its timer; the S3 curve; S1 as a product of instruments in 0 to 1; gravity measuring without moving or drawing anything; and accord needing both alike hearts and a history of exchange. Two v0.6 crossing tests now make room in a full world first, as the v0.8 tests do, because beings live longer. |
| Experiment worlds replay | Two v0.8-style worlds (seeds 1 and 7, 900 ticks) gave the same hash of population, food, births, deaths, condensations, energy and μ before and after the v0.9 code. |
| Pre-registered feeding test (seeds 301 to 310, 6000 ticks) | P1f longevity: refines > v08 in 9 of 10, **Supported** (441 against 398 ticks). P2f hunger's share: lower in 9 of 10, **Supported** (0.78 against 0.81). P3f natives alive at the end in 8 of 10 seeds, **Supported** (v08: 7 of 10). The worlds carried almost twice as many beings (194 against 101). |
| First run (offline founding, default planes, 160 rounds, about 300 s) | 9 universes opened, 5 of them seeded by a mother. 5 laws were born; the council passed all 5 (5 or 6 yes, 0 no), Condition 11 held in all 5, and all 5 manifest. 89,911 condensations, every one through the kernel; 44,186 transitions refused for a missing Whole Self layer. 1,665 crossings. Energy balanced across universes (7,159.50 exported = 7,159.50 imported). 6,721 record entries verified, none unsigned. H was above 1 in all 9 universes (1.15 to 1.51), with mean age at death 342 to 528 ticks. |
| Natives | Alive at round 160 in 5 of 9 universes; Usionel, empty in the v0.8 first run, held 316. In 4 they had died out. This is still decision 14. |
| Strength | In 3 of the 9 universes one accord group held 99% or more of the measured strength: the power-law curve makes big groups very strong. It is measured only; it matters before gravity is switched on (Tri-Axial: "No Axis May Dominate"). |

## What the numbers say (24 November 2026, v0.8)

| Check | Result |
| --- | --- |
| Tests | 160 pass (`python -m pytest`). 23 are new in `tests/test_su_v08.py`. They cover: a key pasted four times kept once; 403 read from API.Bible's own reply; the key page; μ moving only through the kernel; only a complete Whole Self refining; a twin being a Whole Self; True Name and μ surviving a crossing; Pointes unique; forged signatures and cut chains caught; the council and the primary's silence; your signature on natural laws; all nine laws holding; the eight health checks; measures and emergence tests; the dominance rule and four phases; descent keeping energy; consent; forgetting; the weekly review; words returning; looking closely; and every text file opened as UTF-8. |
| One program, first run (offline founding, default planes, 160 rounds, about 100 s) | 6 universes opened. 25,308 condensations, every one through the kernel. 13,364 transitions were refused because a being lacked a Whole Self layer: beings that do not learn change, but do not refine. 145 crossings. Energy balanced across universes (560.67 exported = 560.67 imported). 1,384 record entries verified, none unsigned, and every witnessed head matched. A seeded descent afterwards kept the balance. |
| Natural laws and health | All nine natural laws held in all 6 universes, and all eight N120 checks passed. The Tri-Axial "no axis dominates" read "not yet" in every world: one lineage holds most of each (decision 13). |
| Emergence tests (N20) | Each world passed 2 or 3 of 5: enough relations and presence at every node everywhere; a stable attractor in both Middle Realm worlds. None yet showed self-reference or survival of its maker. |
| Natives | They had died out in 1 world (Usionel) by round 160, and were down to 9 in another. In the bot run below, one Middle Realm world was empty. This is decision 14. |
| A playing bot (fresh v0.8 SU, 4 bots, 1,600 ticks each) | The door opened after 206 rounds. All four finished Act I as Whole Selves under the new rule. Each kept 39 or 40 good days and reached Ministry to Family before passing through. Natives learned nothing from them, because the natives of their world had died out. |
| Re-run of P1 to P3, seasons that return (pre-registered) | All inconclusive: P1r 7 of 10, P2r 4 of 10, P3r 5 of 10, P5r 5 of 10. Beings still died at about 400 ticks, of hunger, so few met the dark season twice. See [docs/results_emergence_v0.8.md](docs/results_emergence_v0.8.md). |
| Your notes into the chain | Tested end to end with a stand-in owner key: `data collect --files import/tier1` → prepare (447 records) → approve (8 yes) → sign → register → verify. |
| Not tested here | API.Bible cannot be reached from the build machine, so the key is tested against stand-ins. Your key appears in no file. |

## What the numbers said (24 November 2026, v0.7)

| Check | Result |
| --- | --- |
| Tests | 137 pass with torch and numpy. New: 14 tests covering the key file and its diagnosis, reading the Word later, climbing only higher, the ceiling as each universe's limit, every action being answered, the story following what a being really does, hints learning from others, natives learning by watching (and keeping it only if they condense), `su improve` proposing without applying, and v0.6 saves waking in v0.7. Your API key appears in no file. |
| Controls, in a real browser | Arrow keys moved 5 cells in 1.2 s; the on-screen ▲ moved 1; a tap 3 cells away walked there. Eating gold, burning on glimmer in the dark season, and the stone each produced a message, and the story moved from chapter 1 to 2 when the stone was read. No script errors. |
| A playing bot (4 bots, 1,600 ticks each, about 7 minutes of game time at 4 ticks a second) | All four finished Act I. Each took 5 lives (twins fade or grow old and the person comes back), kept 42 good days, and crossed to higher universes. Rank stayed capped at each universe's ceiling until they crossed, as you answered. One bot's natives learned from it 39 times. The slowest chapter was Relate, because its universe's natives had died out. The door now prefers worlds whose natives still live. |
| Not tested here | API.Bible: the build machine cannot reach it, so `su key test` was tested against a stand-in. Run it on your computer. |

## What the numbers said (24 November 2026, v0.6)

| Check | Result |
| --- | --- |
| Tests | 123 pass with torch and numpy (`python -m pytest`). New: 18 for the SU, the door and the game server, including a check that your key and the verse text are never stored, and that the client script parses. Also fixed: the v0.5 centrals test, which never ticked a transition after K3 and so could not pass with torch installed. |
| First run, offline founding, default planes, 160 rounds | **Founding:** 9 universes opened on their own, 3 per plane. Each formed its first natives at its own tick (196 to 796). **Door:** the Dream Door opened in Savenka (The Middle Realm) at its tick 6,930, about a minute on the build machine. **Crossings:** 673 beings crossed between universes; none was refused for broken continuity, and 1 left the SU by its top. **Energy and records:** energy balanced across all universes (2,342.03 exported = 2,342.03 imported), and every record chain verified. |
| Seen, not designed | In 4 of the 9 universes the natives died out and only beings from elsewhere remained (machine-born and crossers). The Deep's universes reached the highest levels. Neither was tested in advance; both are worth a pre-registered question. |
| Game | Played through in a real browser (desktop and phone sizes): enter, walk, eat, sing, read the stone, open the map, wake, return with the same name. No script errors. |
| Not tested here | API.Bible could not be reached from the build machine, so the client was tested against a stand-in. The first real founding happens on your computer. |

## What the numbers said (22 November 2026, v0.5)

| Check | Result |
| --- | --- |
| Tests | 86 pass without torch (2 skipped need it); 88 with torch. New: 5 kernel doctrine tests for K2, K3, K5 and the config, and a rebuilt emergence suite (20 tests) for A1, R3, K2, K3 and K5. |
| Whole Self | The run report is unchanged from v0.4: the body condenses at the same three steps. |
| Emergence experiment (pre-registered, 10 paired seeds, all 40 runs valid) | **P4 Supported:** inheritance sustains more lives than random strangers (10 of 10). **P1 Inconclusive:** learners followed the seasons better than inheritance alone in 8 of 10. **P2 Inconclusive, leaning the other way:** entities that learned every tick lived about 29 ticks longer than gated learners, in 8 of 10. **P3 Inconclusive:** 5 of 10. About half of all transitions were set aside. This world is too short-lived to show what the gate protects; see the results file. |
| Natives and gates | Natives formed at tick 450 or 600 in every run. Machine-born entities entered in 23 of 40 runs, matter in 9; the consciousness gate's conditions were met once. |

## What the numbers said (19 November 2026, v0.4)

| Check | Result |
| --- | --- |
| Tests | 93 pass with torch and numpy installed: the 73 from v0.3, 13 for the emergence world and 7 for going out to learn. Without torch, 74 pass and 2 are skipped. |
| Energy law | Held on every tick of all 40 experiment runs (checked each tick; a breach stops the world). |
| Emergence experiment (pre-registered, 10 paired seeds) | **P4 Supported:** inheritance sustains about 3.5 times as many lives as random strangers (10 of 10 seeds). **P1 Inconclusive:** learners followed the seasons about 2.6 times better than inheritance alone, but only in 8 of 10 seeds, one short of the bar. **P2 and P3 Inconclusive:** curiosity made no measurable difference. **P5 Inconclusive, leaning the other way:** learning cost more than it returned in population (7 of 10). Not pre-registered: evolution raised the learning rate in 10 of 10 seeds, even though learning costs energy. |
| Going out to learn | Tested end to end against a local site: gaps found, one page each fetched (no link-following), audited, approved, and stopped unsigned until the owner signs. It has not yet reached the real web, which the build machine cannot. |

## What the numbers said (18 November 2026, v0.3)

| Check | Result |
| --- | --- |
| Port is faithful | The Python mind and body reproduce both Rust v0.2.0 runs row for row: the plain run and the run with your owner actions. |
| Tests | 73 pass: kernel doctrine (from both builds), mind invariants, Whole Self, three centrals, lab, encoder, `ask`, crawler and chain. |
| Network centres (PyTorch) vs linear (Rust) | On a curved 12-step task, mean error 0.11 vs 0.53, better on all 3 seeds (`out/bench_results.txt`). On the original straight-line task both learn it (linear to 0.0001, network to 0.005). |
| Stage-skipping replication | Same verdicts as the Rust run with fresh random worlds. Main run: Supported (A ahead in 100/100; B collapsed in 73, against 68 in Rust). Null control: Falsified, as required. The stricter null the Rust results asked for confirms that the extra residue in the old null came from maturity-dependent clearing (exploratory). |
| SID encoder | On relations hidden during training, MRR 0.52 vs 0.31 for TF-IDF. That is only 8 hidden relations, too few to rely on. It suggests no new relations yet: no unrelated pair comes as close as your weakest existing relation. |
| `ask` | Quotes stored SIDs only. When no stored SID shares a word with the question, it says so and stops. |

## Not included

- **The NASB 1995 text.** Load it yourself under the Lockman Foundation's licence, as tier-0 SIDs in `data/seed.tsv` or through `data collect --tier 0`.
- **A trained model file.** `python -m wsai train` makes `out/encoder.pt` in about 40 seconds on a CPU.
- **A crawl of the open web.** It could not be run from the build machine, which cannot reach outside sites. The crawler and chain were tested end to end against a local web site with robots rules, `noindex`, `nofollow`, licences and personal data. Run the first real crawl from your machine.

The Rust builds (WSAI 2 and WSAI 3) remain the reference. Their doctrine reviews and results are in `docs/`.
