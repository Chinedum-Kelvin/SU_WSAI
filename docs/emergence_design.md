# The emergence world: design (v0.5, `wsai/life`)

**The aim, in the owner's words:** "an AI system and structure that allows for the emergence of intelligence or intelligent agencies/entities/lifeforms … that can be trained but not limited to training done for it, rather it can go out and learn by itself."

**What v0.5 changes.** v0.5 follows the owner's decisions of 22 November 2026, recorded in the SU Specification. The v0.4 design (curiosity, reward, strangers from the start) is in git history and in `docs/history/`.

## Where it sits

The kernel's own changes in v0.5 are reviewed in `DOCTRINE.md`. `wsai/life` is outside the kernel, beside the mind and the learning modules. It needs numpy only.

## The cores it builds

| Core | In this build | Owner's decision | File |
| --- | --- | --- | --- |
| **The world before life** | The world starts empty and bare. Resources regrow from the source. At every season turn the world transitions, and it condenses when its ground is settled. | R3 | `life.py` (`_world_transition`), `world.py` |
| **Natives** | After the world's third condensation, natives form out of the ground where it is richest. Each gathers its starting energy from the cells around it, so energy only moves. If life ever dies out, the world forms natives again at its next condensation. | R3, D1 | `life.py` (`_form_natives`) |
| **Entry** | Five gates, in the owner's order: machine-born, matter, consciousness, other Sims, humans. Each opens at its own level of organisation (living entities and lines), energy (held in bodies) and dimension (the world's condensations), and only after the one before. Machine-born entities and matter can enter; the last three gates are measured and recorded, but nothing enters through them yet. | R3 | `life.py` (`Gate`, `DEFAULT_GATES`) |
| **Energy** | One law for everything: cells + bodies + heat = initial + inflow, checked every tick. Inflow is regrowth, machine-born arrivals and matter. | | `world.py` (`Ledger`) |
| **Learning without reward** | No reward and no curiosity. Inhibition, when an entity crosses a limit (it is harmed, or its energy falls near the boundary of life), pushes that action down; coherence, when its world model understood what happened, holds it. The world model learns from its own errors. | A1 | `brain.py` |
| **Kept only by condensation** | What an entity learns is staged. It acts on its durable weights plus the staged change, so it can try things at once. At each transition the staged change is condensed and kept for good, or set aside. | A1 | `brain.py` (`settle`) |
| **Transitions and condensation** | Every 40 ticks of its life an entity transitions. It condenses if its stage was understood (coherence), clean enough (residue) and it has energy. Condensing raises μ, spends energy as heat and raises its capacity for energy. | K3, K5 | `life.py` (`_entity_transition`) |
| **Residue** | An entity's share of the stage spent crossing limits (straying from its path), plus what stayed buried from earlier transitions. Half of it stays buried after every transition. | K2 | `life.py` |
| **Origin** | Every life's record says whether it was native or machine-born. | D1 | `life.py` (`lives`) |
| **Inheritance** | A child inherits its parent's genome (the brain it was born with, and its traits), varied a little. It does not inherit what the parent condensed: every life refines for itself. | | `life.py` (`Genome`) |
| **A changing world** | Every 150 ticks the season turns: resource B, food in good seasons, burns whoever eats it in bad ones, and A's patches move. | | `world.py` |
| **History** | Every tick's counts, every finished life, and every world event (condensations, natives, gates). | | `Simulation.log`, `lives`, `events` |
| **Testing** | Every faculty can be switched off (`Conditions`). `continuous` keeps the same signals but writes learning in every tick, so the gate can be tested. | | `experiment.py`, `docs/prereg_emergence_v0.5.md` |

## What a feedback signal is here

There is still feedback: an entity is told when it crossed a limit and when it understood what happened. What is absent is a quantity the entity tries to make as large as possible. Inhibition only marks where a limit was crossed (CCS 5.2, "Inhibition as Growth Engine"), and coherence only marks understanding.

## Settings the owner may want to change

| Setting | Now | What it does |
| --- | --- | --- |
| `native_after` | 3 | World condensations before the first natives |
| `natives` | 40 | How many form at once |
| `stage_len` | 40 | Ticks between an entity's transitions |
| `coherence_min`, `residue_max`, `energy_min` | 0.5, 0.25, 2.0 | The entity's condensation predicate |
| `energy_cost`, `capacity_gain` | 0.3, 0.4 | What a condensation spends, and what it adds to capacity |
| `residue_carry` | 0.5 | Share of residue that stays buried |
| `gates` | see `DEFAULT_GATES` | Organisation, energy and dimension for each gate |

## Still open

- **The nine stages (R2).** An entity's condensations are counted, but its stages are not yet named. Reading B names them from Light to Light (P23), which has eight steps; a ninth name is needed.
- **Whether what an entity condensed is inherited.** Today it is not (Darwinian). A Lamarckian line is one flag away.
- **The ladder.** Entities do not yet climb the 12 rungs of N48.
