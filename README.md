# SU_WSAI v0.6: the Simulated Universe runs on its own, and you can walk in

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

```
pip install numpy cryptography
export WSAI_BIBLE_KEY=your-api.bible-key   # Windows PowerShell: $env:WSAI_BIBLE_KEY="..."
python -m wsai su start                    # once: genesis, founded on the text of the Word
python -m wsai su serve                    # open http://127.0.0.1:8740 and enter
python -m wsai su status                   # every plane and universe, from outside
python -m wsai su verify                   # every record chain, and energy across universes
python -m wsai su update --patch p.json    # the only way to change it after start
```

Without a key, `su start --offline` founds it on the verse references only, and marks every founding as unread. A server's world is saved in `su_state/`. Ctrl+C is sleep: it saves, and the SU wakes where it was.

## Run

```
python -m pytest                       # 123 tests with torch
python -m wsai run                     # the Whole Self, 16 steps -> out/whole_self_report.md
python -m wsai train                   # train the SID encoder -> out/encoder.pt, out/training_report.md
python -m wsai ask "what is the True Name"
python -m wsai realm --hidden 16 --task nonlinear --batch 8 --episodes 1500
python -m wsai bench                   # linear vs network centres on a curved task
python -m wsai lab                     # stage-skipping replication -> out/lab_results.md
python -m wsai life run --ticks 4000   # watch a world refine, natives form, gates open
python -m wsai life experiment         # the pre-registered v0.5 experiment -> out/emergence_results.md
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

Your own notes go in the same way: `python -m wsai data collect --files page150.txt --tier 1 --ref P150`.

Keep `keys/owner.key` secret. It is in `.gitignore`.

## What the numbers say (24 November 2026, v0.6)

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
