"""Lesson 5 build: an open-ended world. Can evolution rescue a starving people?

How to run it:
    python lesson05_evolution.py

New Python ideas today:
  - a dictionary {"b": 0.15, "E": 8.0} holds named values; read one with being["b"]
  - random.gauss(0, sigma) draws a random number near 0; sigma sets how far it usually strays
  - a list of dictionaries is a whole population, one dictionary per being
"""
import random
import statistics
import matplotlib.pyplot as plt


def run_world(sigma, b_start=0.15, ticks=1500, seed=1):
    """Simulate one world of individual beings.

    sigma    mutation size: how different a child's efficiency b can be from its parent's (0 = exact copies)
    b_start  everyone's efficiency at the start (0.15 is just barely enough to live on a FULL world)
    Returns three lists over time: population, average b, and food.
    """
    random.seed(seed)                     # same seed = same random numbers = repeatable experiment
    K = 1000.0                            # a full world holds 1000 units of food
    food = K
    g, m0, q = 0.3, 0.1, 0.8              # regrowth; base metabolism; how fast high efficiency gets costly

    beings = []
    for _ in range(60):
        beings.append({"b": b_start, "E": 8.0})     # every being starts identical, with 8 energy

    pops, mean_bs, foods = [], [], []

    for t in range(ticks):
        food = food + g * food * (1 - food / K)      # food regrows (logistic, Lesson 1)
        density = food / K                           # how full the world is: 0 to 1
        random.shuffle(beings)                       # who eats first changes every tick

        survivors = []
        for being in beings:
            bite = min(density, food)                # a being finds more food in a fuller world
            food = food - bite
            cost = m0 + q * being["b"] ** 2          # higher efficiency costs more upkeep
            being["E"] = being["E"] + being["b"] * bite - cost

            # TODO 1: if this being's energy is 0 or less, it dies: skip the rest of the loop.
            #   if being["E"] <= 0:
            #       continue

            if being["E"] > 10:                      # enough energy: split into parent and child
                being["E"] = being["E"] / 2
                # TODO 2: make the child. Its b is the parent's b plus a random mutation,
                # kept between 0 and 1. Replace None with:
                #   min(1.0, max(0.0, being["b"] + random.gauss(0, sigma)))
                child_b = None
                survivors.append({"b": child_b, "E": being["E"]})

            survivors.append(being)

        beings = survivors[:800]                     # the world can hold at most 800 beings
        pops.append(len(beings))
        mean_bs.append(statistics.mean([x["b"] for x in beings]) if beings else 0)
        foods.append(food)
        if not beings:
            print(f"sigma = {sigma}: the people died out at tick {t}")
            break
    else:
        print(f"sigma = {sigma}: survived; final population {len(beings)}, average b {mean_bs[-1]:.3f}")

    return pops, mean_bs, foods


fig, (top, bottom) = plt.subplots(2, 1, figsize=(8, 6), sharex=True)
for sigma in [0.0, 0.03, 0.06]:
    pops, mean_bs, foods = run_world(sigma)
    top.plot(pops, label=f"sigma = {sigma}")
    bottom.plot(mean_bs, label=f"sigma = {sigma}")
top.set_ylabel("population")
bottom.set_ylabel("average efficiency b")
bottom.set_xlabel("tick")
top.legend()
plt.show()

# QUESTIONS to answer in your reply:
# Q1. With sigma = 0 (identical copies), when do the people die out, and why do they ALL die at once?
# Q2. With sigma = 0.03 and 0.06, what happens to the average b over time? Who is choosing that?
# Q3. Each being's net gain on a full world is  b - 0.1 - 0.8*b**2.
#     Write a short loop that prints it for b = 0.0, 0.1, 0.2, ... 1.0.
#     Which b gives the biggest gain? Between which two values of b is the gain above 0?
