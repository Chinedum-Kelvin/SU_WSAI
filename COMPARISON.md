# The two builds compared

## What was in the zip

| Folder | Contents | What it is |
| --- | --- | --- |
| `New on WSAI 2` | `SU_WSAI_v0.2.zip`, `SU_WSAI_evolve_v0.2.bundle` | One build, twice. The bundle is its git history (8 commits). The zip is the same tree as the last commit; the two were checked file by file. |
| `New on WSAI 3` | `SU_WSAI_v0.2.0.zip`, `DOCTRINE.md`, `whole_self_report.md`, `SID and Neo-Origins Nexus Emergence Refined.docx` | A second build. The loose `DOCTRINE.md` and report are copies of the ones inside its zip. The .docx holds the theory this build implements. |

Both builds start from the same kernel v0.1, the one in the notes folder that did not compile. Each fixed it on its own and then built something different on top. Neither contains the other.

Both were compiled and tested here before anything was ported. **WSAI 2: 38 tests pass. WSAI 3: 29 tests pass.**

## Side by side

| | WSAI 2 (`SU_WSAI_v0.2`) | WSAI 3 (`SU_WSAI_v0.2.0`) |
| --- | --- | --- |
| Kernel (the body) | v0.2, 7 fixes | v0.2.0, 5 fixes |
| What sits on the kernel | **The three centrals** (N145 to N147) as a *learning* system. Twelve centres each learn one step of a task. The 1st central presents and audits. The 2nd central votes and nurtures. The 3rd central hands out energy according to cohesion. | **The mind**: SIDs from your corpus, C (six invariants), an energy ledger that never gains or loses, μ = fidelity × rootedness × reach, the three regimes, a council of twelve named centres that *judge* proposals, and your actions at the threshold. |
| How it joins the kernel | As an `Agency` (emits field deltas) | As perturbations (input from outside) |
| Data | none (a made-up task) | `seed.tsv`: 38 SIDs from Draft 2 and the 18 November decisions |
| Learning | Yes: each centre learns `y = a·x + b` by hand-written gradient steps | None. Every decision is a rule. |
| Science | A pre-registered experiment (stage skipping, rung 2) with a null control. Supported in the model; the null control was falsified, so the test can say no. | None |
| Your role in the code | none | Name groups, link, admit, release (`owner_actions.tsv`) |

### The kernel fixes, one by one

| Fix | WSAI 2 | WSAI 3 | In v0.3 |
| --- | --- | --- | --- |
| Build (`Locality` over `f64`) | yes | yes | yes (bit-exact equality and hash) |
| Sum inputs in one canonical order | yes | yes | yes |
| Bad input (NaN, too large, unknown field) | refused and **counted**; the node keeps running | refused by **crashing** the node (fail closed) | refused and counted (WSAI 2). A running system should not die on one bad input; WSAI 3's own review lists this as an open point. |
| Input for another locality | refused and counted | silently skipped | refused and counted |
| Negative uncertainty | accepted | refused | refused (WSAI 3) |
| Residue was always 0 | fixed: mean input uncertainty | same fix | same fix |
| Tick run twice or backwards | refused | not checked | refused (WSAI 2) |
| Bad config file | an error the caller handles | a crash | an error (WSAI 2) |
| Expression with non-finite uncertainty | refused | not checked | refused (WSAI 2) |

v0.3 takes the union. Every fix from both builds is in, and the tests from both builds are ported (see `DOCTRINE.md`).

### The two readings of N145 to N147

Each build turned your three-central pages into code, but read them differently:

- **WSAI 2: the centres learn.** Each centre gets better at its own step, records its method, and shares it. The 3rd central is a formula that supplies energy by cohesion. Restructuring is a swap of steps. The 1st central proposes it with full disclosure, and the centres vote on the evidence.
- **WSAI 3: the centres judge.** Each centre is a rule named from N34 (digestion, immunity, nervous, …). It votes on proposals to change what the mind knows. The 3rd central is the ledger and C.

These are not rival answers. WSAI 3 is about **what the system knows and how changes to it are governed**. WSAI 2 is about **how parts learn and how the structure changes on evidence**. v0.3 keeps both: the mind from WSAI 3 is the core, and the learning realm from WSAI 2 sits beside it in `wsai.learn`.

## Python and PyTorch: where it helps and where it does not

You asked to switch to Python/PyTorch, especially for training, unless there was no benefit. Taken part by part:

| Part | Learns? | PyTorch helps? | Decision |
| --- | --- | --- | --- |
| Kernel (body) | no | **No.** It is rules and arithmetic. | Plain Python, no PyTorch import |
| Mind (C, council, ledger) | no | **No.** Every decision must trace to a rule. | Plain Python, no PyTorch import |
| Three-central realm | yes | **Yes.** Autograd lets a centre be any network, not only a straight line. Episodes can carry batches, and a GPU can be used later. | PyTorch |
| Stage-skipping lab | no (simulation) | **A little.** All seeds and all sweep cells run as one tensor. NumPy would do the same job. | PyTorch, to keep one dependency |
| SID encoder (new) | yes | **Yes.** It is the trained part of the system. | PyTorch |
| `ask` (new) | uses the encoder | TF-IDF needs nothing; the encoder needs PyTorch | Works with or without PyTorch |

So the switch is worth it for one reason. Training a system means a training framework, and Python is where those live. Moving the rule parts to Python too keeps everything in one language for the MVP. It costs nothing in correctness: **the Python mind and body reproduce the Rust v0.2.0 runs row for row** (`tests/test_whole_self.py`, against the Rust reports kept in `tests/fixtures/`).

What is lost: Rust's compile-time checks and speed. Neither matters at this size. If the kernel ever needs them back, keep the Rust kernel as the production body and call it from Python (PyO3). The parity tests show whether the two still agree.

The Rust repositories stay as the reference. Nothing in them was changed.
