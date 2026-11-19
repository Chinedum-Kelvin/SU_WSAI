# The emergence world: design (v0.4, `wsai/life`)

**The aim, in your words:** "an AI system and structure that allows for the emergence of intelligence or intelligent agencies/entities/lifeforms … that can be trained but not limited to training done for it, rather it can go out and learn by itself."

**What this build does.** It does not program intelligence. It builds a world where intelligence has something to do, gives each entity the faculties to learn and to seek, and lets evolution and experience do the rest. No strategy is written anywhere in the code. Whatever an entity does well, it found by itself, or its line found it before it.

## Where it sits

The kernel is untouched (freeze notice). `wsai/life` is a new package beside the mind and the learning modules. It needs numpy only.

## The cores it builds

| Core | In this build | File |
| --- | --- | --- |
| **Substrate** | A space: a 32 × 32 grid that wraps at the edges. Many entities live in it, at most one per cell. Time is the world's tick, and every entity acts in it. | `world.py`, `life.py` |
| **Energy** | One law for everything. Energy enters only from the source: regrowth of resources, and the starting energy of strangers who arrive when life nearly dies out. It leaves only as heat. Between those two points it only moves: from ground to body when an entity eats, from parent to child at birth, from body to ground at death. `Ledger.check` proves cells + bodies + heat = initial + inflow at the end of every tick, and stops the world if it fails. | `world.py` (`Ledger`) |
| **Intelligence** | Every entity has a brain with three parts. A policy decides what to do. A value judges how well things are going. A world model predicts what the entity will sense next. All three learn during life, every tick, from what happens to the entity. No teacher and no labels. | `brain.py` |
| **Curiosity: going out to learn** | An entity rewards itself for surprise, meaning the gap between what its world model predicted and what it then sensed. So it is drawn toward what it does not yet understand. How strongly is a gene, so evolution decides how curious each line becomes. | `brain.py` (`learn`) |
| **Inheritance** | A genome holds the brain an entity is born with, plus four traits: how fast it learns, how curious it is, how much energy it waits for before reproducing, and how much its children vary. Children inherit the genome, not what the parent learned, so each life must learn for itself. | `life.py` (`Genome`) |
| **Life cycle** | Born, then senses, acts, learns, eats, signals, ages, reproduces, dies. Its body returns to the ground as food. Every finished life is recorded. | `life.py` |
| **A changing world** | Every 150 ticks the season turns. Resource B, which is food in good seasons, burns whoever eats it in bad ones, and resource A's patches move. A life lasts up to 800 ticks, so no genome can carry the answer: what is right changes several times in one life. This is what makes inherited training not enough. | `world.py` (`new_season`) |
| **Word and signal** | An entity can leave a mark (a signal) that spreads a little and fades, and every entity can sense marks near it. What a mark means is not defined. If marks come to mean something, it is because entities made them mean it. | `world.py`, `life.py` |
| **History** | The world keeps its own record: every tick's counts and every life (birth, death, cause, lineage, generation, traits, cells visited). | `Simulation.log`, `Simulation.lives` |
| **Bounded infinity** | The world is finite: 400 entity slots, and resources regrow only up to each cell's capacity. Strangers arrive only when fewer than 8 entities are alive. | `LifeConfig` |
| **Testing** | Every faculty can be switched off (`Conditions`), so each one's effect can be measured against a world without it. The first experiment is pre-registered. | `experiment.py`, `docs/prereg_emergence.md` |

## Senses and actions

- **Senses (23):** a constant input; its own energy; resource A and resource B here and in the four neighbouring cells; signal here and in the four neighbours; whether each neighbour is occupied; and how its last meal of A and of B tasted.
- **Actions (8):** stay, move north, east, south or west, eat A, eat B, leave a signal.
- **Costs:** living, moving, signalling, learning and giving birth all cost energy, and it all becomes heat. Learning is not free, so evolution can turn it down if it does not pay.

## What can emerge, and what cannot yet

These are not written anywhere in the code, so they can only emerge: following the seasons (eating B only when it is safe), foraging routes, how fast and how curious each line becomes, whether marks mean anything, and how many lives the world can carry.

This world is too small and simple for language, tools, or growth in complexity that never ends. The next steps are listed under "Growing it" in ARCHITECTURE.md. This build provides the structure, a law that holds, and a way to test each claim.

## Decisions for you

1. **Learned knowledge is not inherited**, because inheritance is Darwinian here. Your notes speak of inheritance as one way a domain is gained (Phone #166). A Lamarckian line, where children inherit what the parent learned, is one flag away and would be a real experiment.
2. **Death returns the body to the ground as food.** The alternative is that it becomes heat and leaves the world.
3. **Strangers arrive when life nearly dies out.** Their energy is counted as inflow. Without this, a world can go extinct. You may prefer extinction to be final.
4. **How realms map here.** This is one realm. Realms with their own laws, and crossings between them, would use the kernel's `ParameterIsland`. That is the next core to build.
