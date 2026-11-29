"""Lesson 10 build: universes that seed universes. Can a universe's own laws evolve?

How to run it (from the codex/lessons folder; fill in the TODOs first, until then Python stops with a message):
    pip install matplotlib
    python lesson10_universes.py

Each universe carries one law of its own, a number L from 0 to 1 (think of it as how strongly its matter binds).
At the end of its epoch, a universe seeds daughter universes (your O6 and N76).
How many it seeds is a random count whose AVERAGE depends on its law: fertility(L), highest near L = 0.7.
A daughter inherits its mother's law, changed by a small random amount (sigma).
Space is limited: at most 300 universes live in each generation.
We start with 40 universes whose law is 0.05, where the average number of daughters is about 0.92: below 1.
"""
import math
import random
import matplotlib.pyplot as plt


def fertility(L):
    """Average number of daughter universes for a universe with law L."""
    return 0.85 + 2.0 * math.exp(-((L - 0.7) ** 2) / (2 * 0.25 ** 2))


def random_count(average):
    """A random whole number of daughters whose long-run average is `average` (a Poisson draw)."""
    limit, k, p = math.exp(-average), 0, 1.0
    while True:
        p *= random.random()
        if p < limit:
            return k
        k += 1


def daughter_law(mother_L, sigma):
    """The daughter's law: the mother's, plus a random change of typical size sigma, kept between 0 and 1."""
    raise NotImplementedError("TODO 1: return min(1.0, max(0.0, mother_L + random.gauss(0, sigma)))")


def run_world(sigma, generations=60, cap=300, seed=1):
    """Returns THREE lists, in this order: the generation numbers, the number of universes alive,
    and the average law of the universes alive."""
    random.seed(seed)
    universes = [0.05] * 40
    gens, counts, mean_laws = [], [], []
    for g in range(generations):
        daughters = []
        for L in universes:
            for _ in range(random_count(fertility(L))):
                daughters.append(daughter_law(L, sigma))
        random.shuffle(daughters)
        universes = daughters[:cap]
        gens.append(g)
        counts.append(len(universes))
        mean_laws.append(sum(universes) / len(universes) if universes else float("nan"))
        if not universes:
            break
    return gens, counts, mean_laws


fig, (top, bottom) = plt.subplots(2, 1, figsize=(8, 6), sharex=True)
for sigma in [0.0, 0.08]:
    for seed in [1, 2, 3]:
        raise NotImplementedError(
            "TODO 2: run_world gives back three lists at once. Unpack them into three names:\n"
            "    gens, counts, mean_laws = run_world(sigma, seed=seed)\n"
            "then delete this raise statement."
        )
        top.plot(gens, counts, color="tab:red" if sigma == 0 else "tab:blue")
        bottom.plot(gens, mean_laws, color="tab:red" if sigma == 0 else "tab:blue")
        alive = counts[-1] > 0
        print(f"sigma = {sigma}, seed {seed}: {'alive' if alive else 'died out'} after {gens[-1] + 1} generations"
              + (f", average law {mean_laws[-1]:.2f}" if alive else ""))
top.set_ylabel("universes alive")
bottom.set_ylabel("average law L")
bottom.set_xlabel("generation")
top.set_title("red: laws copied exactly (sigma 0)   blue: laws vary a little (sigma 0.08)")
plt.tight_layout()
plt.show()

# QUESTIONS to answer in your reply:
# Q1. With sigma = 0, what happens to the universes in all three seeds? Use the number 0.92 in your reason.
# Q2. With sigma = 0.08, where does the average law end up? Who chose that value?
# Q3. This model only changes the VALUE of a law each universe already has. What would it take for a
#     universe to grow a law it never had? (Your N19 Condition 11 may help.)
