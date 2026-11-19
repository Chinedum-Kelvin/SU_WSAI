# SU_WSAI v0.3: Whole Self AI (Python + PyTorch)

v0.3 joins the two v0.2 builds into one Python system. It adds a trained component, a polite web crawler, and a signed data chain that is the only way training data can enter.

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
```

## Run

```
python -m pytest                       # 73 tests: both Rust builds' tests, ported, plus new ones
python -m wsai run                     # the Whole Self, 16 steps -> out/whole_self_report.md
python -m wsai train                   # train the SID encoder -> out/encoder.pt, out/training_report.md
python -m wsai ask "what is the True Name"
python -m wsai realm --hidden 16 --task nonlinear --batch 8 --episodes 1500
python -m wsai bench                   # linear vs network centres on a curved task
python -m wsai lab                     # stage-skipping replication -> out/lab_results.md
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

## What the numbers say (18 November 2026)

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
