"""Lesson 9 build: gravity as a map of possibilities, and the four-force cycle as one update.

How to run it (from the codex/lessons folder; fill in the TODOs first, until then Python stops with a message):
    pip install matplotlib
    python lesson09_possibility_map.py          (about 10 to 20 seconds)

Each being lives somewhere along a line of 40 possible states (0 to 1).
SPECIFIC GRAVITY: each being has its own map of how possible each state is for it,
  highest at its own nature (its Whole Self) and fading away from it.
GENERAL GRAVITY: the system's map is the weighted average of every being's specific map.
  A being with a strong specific gravity weighs more in it.
Every tick, each being runs the four-force cycle once:
  WEAK    decides whether a change is attempted this tick (the rate)
  EMF     initiates a change: a proposed step to a neighbouring state
  STRONG  fixes the new state, or keeps the old one, by a chance set by the maps
  GRAVITY the maps themselves: which states are possible, and how possible
"""
import math
import random
import matplotlib.pyplot as plt

B = 40                                     # number of possible states
STATES = [b / (B - 1) for b in range(B)]   # the states, from 0 to 1


def specific_map(nature, width=0.1):
    """How possible each state is for a being of this nature: 1 at its nature, fading away from it."""
    return [math.exp(-((s - nature) ** 2) / (2 * width ** 2)) for s in STATES]


def general_map(maps, strengths):
    """The system's map: at each state, the strength-weighted average of all the specific maps.

    For state b:  sum over beings j of  strengths[j] * maps[j][b]  ...divided by the sum of all strengths.
    """
    raise NotImplementedError("TODO 1: build and return the list of 40 weighted averages described above")
    # One way, in one line:
    #   return [sum(s * m[b] for s, m in zip(strengths, maps)) / sum(strengths) for b in range(B)]


def accept_chance(weight_new, weight_old):
    """STRONG: the chance of fixing the proposed state. Always accept a more possible state;
    accept a less possible one only sometimes, in proportion to how possible it still is."""
    raise NotImplementedError("TODO 2: return min(1, weight_new / weight_old)")


def run_world(S, openness=0.9, rate=0.5, n=60, ticks=3000, seed=1):
    """S = specific-gravity strength of one profound being, whose nature is 0.75.
    openness = how much each being's choices follow the general map (0 = only its own map).
    Returns the final states of the ordinary beings, and the general map."""
    random.seed(seed)
    natures = [random.random() for _ in range(n)] + [0.75]      # the last one is the profound being
    strengths = [1.0] * n + [S]
    maps = [specific_map(v) for v in natures]
    general = general_map(maps, strengths)
    top = max(general)
    effective = [[(1 - openness) * m[b] + openness * general[b] / top for b in range(B)] for m in maps]
    states = [round(v * (B - 1)) for v in natures]               # everyone starts at its own nature

    for _ in range(ticks):
        for i in range(n + 1):
            if random.random() > rate:                           # WEAK: no attempt this tick
                continue
            proposal = states[i] + random.choice((-1, 1))        # EMF: initiate a change
            if proposal < 0 or proposal >= B:
                continue
            if random.random() < accept_chance(effective[i][proposal], effective[i][states[i]]):
                states[i] = proposal                             # STRONG: the new state is fixed
    return [STATES[x] for x in states[:n]], general


def share_near(final_states, centre=0.75, radius=0.1):
    return sum(1 for s in final_states if abs(s - centre) <= radius) / len(final_states)


fig, axes = plt.subplots(1, 2, figsize=(12, 4))
for S in [1, 60]:
    final_states, general = run_world(S)
    print(f"S = {S}: {share_near(final_states):.0%} of beings end within 0.1 of the profound being's nature")
    axes[0].hist(final_states, bins=20, range=(0, 1), alpha=0.5, label=f"S = {S}")
    axes[1].plot(STATES, general, label=f"S = {S}")
axes[0].set_title("where the ordinary beings end up")
axes[0].set_xlabel("state")
axes[0].legend()
axes[1].set_title("general gravity: the system's map of possibility")
axes[1].set_xlabel("state")
axes[1].legend()
plt.tight_layout()
plt.show()

# QUESTIONS to answer in your reply:
# Q1. What share ended near 0.75 with S = 1, and with S = 60? Look at the right-hand plot: what did the strong being do to the map?
# Q2. Run run_world(60, openness=0.0) and print share_near of its result. What happens, and why?
# Q3. Which line of the loop is the WEAK force, which is EMF, and which is STRONG? Do you agree with how I have cast them?
