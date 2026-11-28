# SU_WSAI v0.8: one program, and the gaps closed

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

## Where it is

- Your PC: `Desktop\PROJECTS\Projects\SU_Game\SU_WSAI_v0.8_python\SU_WSAI`, with your `keys` and `su_state` folders copied in from v0.7. Beside it are `SU_WSAI_v0.8_python.zip` and `SU_WSAI_v0.8.bundle`, which holds the full history, v0.3 to v0.8.
- Open decisions, for you to fill in: https://claude.ai/artifact/MT1Nzvde1J3H1f6oa4iwUV (also `docs/decisions_v0.8.md`).
- SU Specification: https://claude.ai/artifact/PqKWc99ZoHH7GDbBRG5Prg (it now points to the decisions doc).

## The SU and its game

Run these from the `SU_WSAI` folder (the one with `README.md` in it), in Command Prompt or PowerShell on Windows, or a terminal elsewhere.

```
pip install -e . numpy cryptography
python -m wsai su key           # paste your API.Bible key ONCE and press Enter; it is saved and tested at once
python -m wsai su start         # once: genesis, founded on the text of the Word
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

