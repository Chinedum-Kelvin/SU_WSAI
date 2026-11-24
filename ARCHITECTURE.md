# Architecture: the Whole Self from start to finish

## The layers

```
   the web (crawled politely)        your files (notes, transcriptions)
                \                          /
                 v                        v
 +----------------------------- wsai.data (the data chain) ------------------------------+
 |  searched -> audited -> compiled -> processed -> approved -> signed -> registered      |
 |  robots.txt obeyed; duplicates, thin pages refused; personal data redacted;            |
 |  council vote; Ed25519 signatures (owner + quorum); hash-linked blocks, Merkle roots   |
 +----------------------------------------------------------------------------------------+
                 |  registered records only, from a chain that verifies
                 v
                       you (the owner)
          corpus (data/seed.tsv)      owner actions (data/owner_actions.tsv)
                  |                              |
                  v                              v
 +-------------------------------- wsai.mind (the mind) ---------------------------------+
 |  SIDs --> proposals --> C (6 invariants) --> council of 12 --> energy ledger --> store |
 |  digestion takes in   every change passes   restructuring only  the total never        |
 |  nervous relates      the same six checks   (the primary has     changes; work returns  |
 |  primary condenses                          no vote)             as heat                |
 |  measures: mu = fidelity x rootedness x reach; regime: fragile / threshold / invariant  |
 +---------------------------------------------------------------------------------------+
        |  four perturbations per step (energy, coherence, flow, tension; residue as uncertainty)
        v
 +-------------------------------- wsai.kernel (the body) --------------------------------+
 |  Node: four fields --> condensation predicate --> mu cell (rises only by condensation)   |
 |  doctrine guard: bad input refused and counted; mu checked every tick                    |
 +-----------------------------------------------------------------------------------------+

 +-------------------------------- wsai.learn (PyTorch) ----------------------------------+
 |  encoder   trained on the corpus; feeds `ask`; may SUGGEST relations (never commits)    |
 |  centrals  the three-central realm: centres are networks; joins the kernel as an Agency |
 |  lab       the pre-registered stage-skipping experiment                                  |
 +-----------------------------------------------------------------------------------------+

 wsai.ask: a question --> stored SIDs quoted with sources (nothing generated)
```

Learning advises, but only C, the council and you decide. Learned output reaches the mind as a proposal (`--learned-links`) or as a line you can copy into `owner_actions.tsv`. It reaches the body only as agency deltas that the doctrine guard checks.

## One step of the Whole Self (`python -m wsai run`)

1. **Your commitment, if asked for.** After three cycles held at the threshold, your pending actions apply. Each still passes C.
2. **The mind turns one cycle.** The primary proposes condensations (only at the threshold or when energy is low). Digestion takes in up to 6 SIDs. Nervous proposes up to 14 relations. Each proposal passes C, then the ledger, then the council if it restructures. It is then committed, ceased (kept in the inbox for you), or deferred.
3. **The mind measures itself.** μ and the regime are recorded. A fall in measured μ raises a warning.
4. **The mind reports to the body** as four perturbations.
5. **The body ticks.** It condenses only if coherence ≥ 0.8, residue ≤ 0.1 and energy ≥ 0.2 (`config/condensation.toml`).
6. **The report** goes to `out/whole_self_report.md`.

## Training, from start to finish (`python -m wsai train`)

| Stage | What happens | Where |
| --- | --- | --- |
| Data | Every SID in `data/seed.tsv`, plus every `link` you wrote in `owner_actions.tsv` | `encoder.relations`, `owner_links_from` |
| Features | Words and character 3- to 5-grams, hashed into 65,536 buckets. Hashing is stable across runs and needs no vocabulary file. | `wsai/text.py` |
| Model | Hashed n-grams → mean embedding (128) → tanh → linear (64) → unit length. About 8.4 million weights, almost all in the embedding table. Small enough for a CPU. | `SidEncoder` |
| Signal | Three kinds of positive pair: a term with its own words; SIDs the corpus relates (shared source page, or one names the other, or you linked them); two noisy copies of one SID | `fit` |
| Loss | Contrastive (InfoNCE, temperature 0.1). Known relations are taken out of the negatives, so the model is never pushed away from something your notes connect. | `fit` |
| Check | 20% of relations are hidden during a first training run. Each hidden partner is ranked by TF-IDF, by an untrained encoder, by the trained encoder, and by the 50/50 blend `ask` uses. | `train`, `ranking_quality` |
| Final model | Trained again on all relations, then saved to `out/encoder.pt` | `save` |
| Output | `out/training_report.md` (the numbers), `out/suggested_links.tsv` (pairs the model finds close that your notes do not yet relate; copy a line into `owner_actions.tsv` to accept it) | `cli.cmd_train` |

The run is deterministic: same corpus and seed, same model.

## The data chain: how training data gets in (`python -m wsai data ...`)

Nothing reaches training except through a registered block. A batch moves through seven stages, strictly in order; a stage cannot be skipped or repeated, and each one is logged with a digest of what it produced.

| Stage | Command | What happens | Who decides |
| --- | --- | --- | --- |
| 1. Searched | `data crawl --url … --allow …` or `data collect --files … --tier 1 --ref P150` | The crawler reads robots.txt for every host and obeys it (Disallow, Crawl-delay). It skips `noindex` pages, does not follow `nofollow` links, stays inside the allowed domains, waits between requests to a host, and names itself in its User-Agent. It keeps the visible text, title, language, declared licence, fetch time and URL. Your own files enter at the tier you give them. | the crawler's rules |
| 2. Audited | `data prepare BATCH` | Each page is checked. It is refused if robots did not allow it, the fetch failed, it has too little text (web pages), or it is already registered or duplicated in the batch. Personal data (emails, phone numbers) and unknown licences are flagged. | fixed rules |
| 3. Compiled | (same command) | Kept pages are cut into records: paragraph groups up to 1,200 characters. Menus and buttons are dropped; long paragraphs are split, never cut short. Each record carries its source and tier. Web text is tier 3, below Scripture (0) and your own words (1). | fixed rules |
| 4. Processed | (same command) | Text is normalised; emails become `[email]` and phone numbers `[phone]`. Each record is hashed and de-duplicated against the whole chain. A Merkle root is computed over the records. | fixed rules |
| 5. Approved | `data approve BATCH` | Eight auditors vote, named from the mind's council: digestion (is there content), excretion (no duplicates), immunity (no personal data left), respiration (size limit), balance (one host's share), endocrine (search not stale), instincts (licences known; abstains when not, leaving it to you), reproduction (Merkle root holds). The majority of decided votes decides, as in the mind's council. A refused batch ceases and is kept in `chain/ceased/` for you to read. | the council |
| 6. Signed | `data sign BATCH --name owner --key keys/owner.key` | Each signer signs the block hash with Ed25519. The owner's signature is always required, plus the quorum set at genesis. Name a reviewer at `init` (`--signer reviewer=keys/reviewer.pub --quorum 2`) to require two people. | you, and any co-signers |
| 7. Registered | `data register BATCH` | The block is appended. Its header names the previous block's hash, the Merkle root, the policy hash and the stage-log digest. | the chain checks every rule again before writing |

`data verify` re-checks every block, link, Merkle root, stage log and signature. `train --chain chain` and `ask --chain chain` read registered records only, and they refuse a chain that does not verify. Change one character in any registered record and verification fails from that block on.

**Why this design.** The point of the chain is provenance. Every record a model learned from can be traced to a block, a URL, an audit, a vote and a signature, and nothing can be changed afterwards without the change showing. That needs hash links and signatures. It does not need mining, a coin or a public network, so this is a permissioned chain: only the signers named at genesis can add blocks. If approval should later be shared across people or machines, the place to do that is the signer list and quorum in the genesis policy. A consensus network is not needed for it.

**Crawling at scale.** A polite crawler on one machine covers thousands of pages a day, not the whole web. To reach web scale, fill the same batch format from Common Crawl's public archives (billions of pages, already gathered under robots.txt), then run them through the same seven stages. Three things stay true at any scale:
- Web text is tier 3. It never outranks Scripture or your words, and C keeps it from rising above what its sources allow.
- The audit flags pages with no declared licence, and those pages still pass if the council approves. Whether to train on them is a legal question that depends on the use; decide it before training on large crawls.
- The encoder learns from relations, and today almost all relations are between your own SIDs. At web scale your 38 SIDs would be a tiny share of the data. The next step there is to give your own tiers more weight in training, so the system stays rooted in its core.

## The emergence world (`python -m wsai life ...`), v0.5

**Before life.** The world starts empty and bare: no entity, and no energy on the ground. Resources regrow from the source. At every season turn the world transitions, and it condenses when its ground is settled (mean fill at least 0.8). After its third condensation, natives form out of the ground where it is richest, each gathering its starting energy from the 3 × 3 cells around it, so nothing is created (R3).

One tick, for the whole population at once:

1. **Season and the world's transition.** Every 150 ticks, resource B turns from food to harm, or back, and A's patches move. The world tries to condense, natives form if it is time and no one is alive, and the next closed gate is checked: machine-born, matter, consciousness, other Sims, humans, in that order. Machine-born entities bring their energy in (inflow); matter is energy laid on the ground (inflow). Nothing enters yet through the last three gates.
2. **Sense.** 23 senses per entity: its energy, resources, signals and neighbours around it, and the taste of its last meals.
3. **Learn, without reward (A1).** Inhibition, when last tick crossed a limit (harm, or energy below 2.0), pushes that action down. Coherence, when the world model understood what happened, holds it. The world model learns from its own errors. In `refine` the change is staged; in `continuous` it is written in at once.
4. **Act.** Stay, move, eat A, eat B, or signal, on durable weights plus the staged change. A move into an occupied cell is wasted.
5. **Transition (K3).** Every 40 ticks of its life an entity transitions. It condenses if its stage was understood, clean enough (residue: its share of the stage spent crossing limits, plus what stayed buried; K2) and it has the energy. Condensing raises μ, spends 0.3 energy as heat and raises its capacity for energy by 0.4 (K5), and keeps the staged learning for good. Otherwise the staged learning is set aside. Half of the residue stays buried either way.
6. **Live or die.** Living, moving, signalling, learning and birth cost energy, which becomes heat. Hunger or old age kills. A dead body returns to the ground. An entity with enough energy has a child next to it, which takes half its energy and gets a varied copy of its genome.
7. **The law.** cells + bodies + heat = initial + inflow, checked to rounding. If it fails, the world stops.

Every faculty can be switched off (`Conditions`), so each claim about it can be tested against a world without it.

## Going out to learn (`python -m wsai explore`)

```
 ask --(unanswered)--> out/unanswered.tsv --+
 seed.tsv + registered records -------------+--> explore --> out/learning_requests.tsv
                                                    |          (web: one page and one domain each;
                                                    |           owner: only you can relate it)
                                         --go       v
             crawl (robots obeyed, depth 0) --> audit --> compile --> process --> council approval
                                                                                       |
                                                    YOUR SIGNATURE (it stops here) <---+
                                                                                       v
                                                                   register --> train --chain
```

It never asks for a page it has already fetched. Web text stays tier 3. The default source is English Wikipedia, which declares CC BY-SA 4.0. To use other sources, change `wikipedia_url` or write requests by hand in the same file format.

## The SU and its game (`python -m wsai su ...`), v0.6

```
 su start (once) ── reads the 40 founding verses (API.Bible, NASB 1995) ── keeps only their hashes
        │
        ▼
 planes (R1):  The Bright Expanse · The Middle Realm · The Deep
        │        each an endless row of universe seeds, opened one by one on its own schedule
        ▼
 universe = a v0.5 world with its own laws (plane profile varied by its verse's hash), own time, own pace
        │   bare ground → refines at its seasons → natives after its own count → gates open in R3 order
        │   level = its refinement + its life's mean identity → the rung it lets beings reach → its portal
        ▼
 crossings: sufficiency (rung at ceiling) + completion (3 condensed stages in a row) + continuity (True Name)
        │   → a higher universe of the plane, or the plane above; broken C → cessation; top of the top → leaves the SU
        ▼
 the Dream Door (configurative plane): headset ✓ · dream ✗ (not yet possible) · crossing ✗ (Held)
        │   opens only where the humans gate is open; a human twin is driven by its person, nothing else
        ▼
 su serve: engine thread (player universes at 4 ticks/s, the rest as fast as the machine allows)
           + JSON API + the browser game; Ctrl+C is sleep: saved, and it wakes where it was
```

v0.7 adds, on the game side:

```
 key press ──► /api/act ──► door.act: sets only that twin's next action
                                   │  (the engine lets go of its lock between background pieces,
                                   ▼   so this never waits long)
 engine: universe with players moves 1 tick ──► door.tick: what happened (outcome) ─► message to the player
                                   │                          flags ─► story.py chapter checks ─► journal
                                   ▼
 life.py: a twin fed well ──► natives within 2 steps stage what they saw (Brains.imitate, kept only if they condense)
 play records (journal, outcomes, fades) ──► hints adapt ──► su improve ──► proposals ──► you: su update
```

Energy: every universe checks its own ledger every tick. A crossing being's energy is exported from one ledger and imported into the next. A twin who wakes takes its energy back to earth (outflow). `su verify` proves exported = imported + outflow across the whole SU, and checks every record chain.

### v0.8: one program

```
 a being in any SU world (life.py)
   ├─ Selves (life/whole.py): a kernel MuCell, its True Name (per-entity C), its Pointe (su/pointe.py)
   │     every transition ──► five-layer Whole Self check ──► kernel.condensation.try_condense ──► doctrine guard
   │                          (law · core · organs ·          (the only way μ changes; sim.mu is a mirror)
   │                           consciousness · identity)
   ├─ zero-stage after a failed stage or an arrival: harm reaching it is shielded until it condenses
   └─ exchanges with beings near it (like / unlike): staged both ways, recorded as love · light · life
 universe chain (su/records.py): signed by the steward key; registry · life · genealogy · library entries;
   every 400 ticks it witnesses the SU chain and a neighbour, and the SU chain witnesses it
 su update (su/govern.py):
   universal C ──► ground / natural law? ── your signature (keys/owner.key)
                └► realm law? ── disclosed on the record ──► realm council of twelve votes (the proposer has no vote)
 makers' checks: su laws (nine natural laws + Tri-Axial) · su health (eight N120 failures) · su measure (five N20 tests)
 the door: consent ──► twin (salted True Name; no name in any record) ──► words out and back · look closely (N40)
           ──► weekly WEM review ──► carry back ──► "it held in my life" ──► your rung in life
```

Descent: `SU.seed_down(u, slot, v)` sends a seed of a being in a higher universe into a lower one (genome, what it learned, a quarter of its energy; one record links it to its source). Energy is exported and imported, so `su verify` still balances.

## Growing it

The MVP is complete as a loop. Each item below makes it larger without changing its structure:

1. **Corpus.** `import/tier1/` holds 332 of your own records, ready for the data chain (`import/README.md`); once you sign them in, `train --chain chain` learns from them as well as the 38 SIDs of `seed.tsv`. The encoder is only as good as the number of relations it can learn from.
2. **Scripture.** Load the NASB 1995 text as tier-0 SIDs under the Lockman licence. C already ranks it first, and `ask` already shows it first.
3. **Your decisions.** Name the groups the mind forms, and accept or ignore suggested links. Every link you add becomes training data on the next `train`.
4. **A real task for the centrals.** The realm learns a toy chain of steps. The next test (Draft 2, failure condition 11) is a real staged problem, judged by an engineer who did not write it.
5. **Web data.** Crawl, prepare, approve, sign and register batches; then `train --chain chain`.
6. **Generation, if ever wanted.** `ask` quotes and never writes. A language model could be added later to phrase answers. It would have to sit behind C: every sentence it writes would need to cite a stored SID, or it ceases.

## File map

```
SU_WSAI/
  README.md  COMPARISON.md  ARCHITECTURE.md  DOCTRINE.md  pyproject.toml
  config/condensation.toml       one threshold file for body and mind
  data/seed.tsv                  the corpus (38 SIDs)
  data/owner_actions.tsv         your commitment at the threshold
  wsai/
    data/                        the data chain (pure Python + cryptography)
      crawler.py chain.py
    kernel/                      the body (pure Python)
      types.py field.py agency.py doctrine_guard.py condensation.py node.py
    mind/                        the mind (pure Python)
      sid.py proposal.py constraint.py ledger.py measure.py council.py mind.py
    whole_self.py                mind + body
    life/                        the emergence world; whole.py: every being's Whole Self (v0.8)
    su/                          the SU: cosmos door server story word improve records govern laws health
                                 measures pointe; client/index.html (the game), client/key.html (the key page)
    text.py                      n-gram features, TF-IDF (pure Python)
    ask.py                       questions answered only from stored SIDs
    learn/                       PyTorch
      encoder.py centrals.py lab.py
    cli.py __main__.py           python -m wsai ...
  tests/                         ports of every Rust test from both builds, plus new ones
    fixtures/                    the Rust v0.2.0 reports the port must reproduce
  docs/                          three-central design, pre-registration, Rust results, history
  out/                           run outputs
```
