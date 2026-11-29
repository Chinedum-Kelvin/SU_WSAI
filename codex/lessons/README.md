# Codex lesson code

Each lesson's build, exactly as it was sent in the Codex training chat inside the claude.ai Project "Chidalu" (28 November 2026), with its TODOs still open:

| File | Lesson | What it builds | SU upgrade |
| --- | --- | --- | --- |
| `lesson01_starvation.py` | 1. Change over time | Food and beings as two rates; the survival rule m < b·a | E1 |
| `lesson02_habitability.py` | 2. Algebra | The habitability index H = b·a / m for several realms | E1 |
| `lesson03_habitability_map.py` | 3. Equilibrium | Resting points R* and N*; a map of which realm laws can feed natives | E1 |
| `lesson04_refinement.py` | 4. Worlds that refuse to rest | Beings that refine their own efficiency; seasons; the cost of refining | E1b |
| `lesson05_evolution.py` | 5. Open-ended worlds | An agent-based world where inherited variation rescues a starving people | E3 |
| `lesson06_niches.py` | 6. Room for every kind | Two kinds and two foods: when kinds can live side by side, and when one excludes the other | E4 |
| `lesson07_pointes.py` | 7. A world of Pointes | A grid of places, one being per Pointe; niches as the match between conditions and traits; a lineage radiating into new niches | E4 |
| `lesson08_gravity.py` | 8. Specific gravity (first reading) | Beings pulled together by similarity and held apart at close range: like gathers with like | E4 (option G3) |
| `lesson09_possibility_map.py` | 9. Gravity as a map of possibilities | Specific and general maps of possibility, and the four-force cycle as each update | E4 (options G1, G2) |
| `lesson10_universes.py` | 10. Universes that seed universes | Branching universes whose own laws vary when they seed: laws that evolve | E4 (option N1) |
| `lesson11_powers_of_ten.py` | 11. One chases a thousand | Adding, exponential and power-law strength side by side; logarithms that undo a power; sum versus product of the three instruments | E4 (strength S, options S1 to S3) |

## Running a lesson

1. Install the plotting library once: `pip install matplotlib`
2. **Fill in the TODOs first.** Until you do, the files still hold `None` or `pass` placeholders, and Python stops at the first one with an error.
3. Run it: `python codex/lessons/lesson06_niches.py` (or whichever lesson).

To keep your own answered copies, save them beside these with `_mine` added to the name, for example `lesson05_evolution_mine.py`, and commit them.
