"""Lesson 7 build: a world of Pointes. Many places make many niches.

How to run it (fill in the TODOs first; until then Python stops at the first None):
    pip install matplotlib
    python lesson07_pointes.py

The world is a 40 x 40 grid of places: a toy domain of 1,600 Pointes.
Each Pointe holds at most ONE being (one identity per Pointe).
Each Pointe has its own conditions, a 2-number vector:
    warmth   rises from left (0) to right (1)
    moisture rises from bottom (0) to top (1)
Each being has a trait vector of the same shape: the warmth and moisture it is built for.
The closer its traits match its Pointe's conditions, the more energy it gains there.
That match is its niche.
"""
import math
import random
import matplotlib.pyplot as plt

W, H = 40, 40


def conditions(x, y):
    """The vector of conditions at Pointe (x, y): (warmth, moisture), each from 0 to 1."""
    return (x / (W - 1), y / (H - 1))


def distance(traits, place):
    """How far a being's traits are from its place's conditions (0 = a perfect match).

    Both are vectors of two numbers. The distance between (a1, a2) and (p1, p2) is
        square root of ( (a1 - p1)^2 + (a2 - p2)^2 )
    which is Pythagoras' theorem in the space of traits.
    """
    a1, a2 = traits
    p1, p2 = place
    return None   # TODO 1: replace None with  math.sqrt((a1 - p1) ** 2 + (a2 - p2) ** 2)


def run_world(sigma, ticks=1500, seed=3):
    """Start 16 beings in the cold, dry corner, built for it. Return the grid and the share of Pointes filled over time."""
    random.seed(seed)
    grid = [[None] * W for _ in range(H)]          # grid[y][x] is a being (a dictionary) or None (empty)
    for x in range(4):
        for y in range(4):
            grid[y][x] = {"traits": conditions(x, y), "E": 2.0}

    filled = []
    for t in range(ticks):
        places = [(x, y) for y in range(H) for x in range(W) if grid[y][x]]
        random.shuffle(places)
        for x, y in places:
            being = grid[y][x]
            if being is None:
                continue
            d = distance(being["traits"], conditions(x, y))
            being["E"] = being["E"] + 1.0 - 2.0 * d - 0.5      # gain falls as the match gets worse; upkeep 0.5
            if being["E"] <= 0 or random.random() < 0.01:      # starved, or died of old age (1 in 100 per tick)
                grid[y][x] = None
                continue
            if being["E"] > 4:                                 # enough energy: a child, into an empty neighbouring Pointe
                empty = [(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                         if 0 <= x + dx < W and 0 <= y + dy < H and grid[y + dy][x + dx] is None]
                if empty:
                    nx, ny = random.choice(empty)
                    being["E"] = being["E"] / 2
                    # TODO 2: the child's traits are the parent's, each nudged by random.gauss(0, sigma)
                    # and kept between 0 and 1. Replace None with:
                    #   tuple(min(1.0, max(0.0, v + random.gauss(0, sigma))) for v in being["traits"])
                    child_traits = None
                    grid[ny][nx] = {"traits": child_traits, "E": being["E"]}
        filled.append(sum(1 for row in grid for b in row if b) / (W * H))
    return grid, filled


fig, axes = plt.subplots(1, 4, figsize=(16, 4))
for ax, sigma in zip(axes[:3], [0.0, 0.02, 0.05]):
    grid, filled = run_world(sigma)
    picture = [[(b["traits"][0], 0.3, b["traits"][1]) if b else (0, 0, 0) for b in row] for row in grid]
    ax.imshow(picture, origin="lower")
    ax.set_title(f"sigma = {sigma}: {filled[-1]:.0%} of Pointes filled")
    axes[3].plot(filled, label=f"sigma = {sigma}")
    print(f"sigma = {sigma}: {filled[-1]:.0%} of Pointes filled at the end")
axes[3].set_xlabel("tick")
axes[3].set_ylabel("share of Pointes filled")
axes[3].legend()
plt.tight_layout()
plt.show()
# In the three maps, each being's colour shows its traits: redder = built for warmth, bluer = built for moisture.

# QUESTIONS to answer in your reply:
# Q1. With sigma = 0, what share of the Pointes ever gets filled, and where? Why can't they go further?
# Q2. With sigma = 0.02 and 0.05, what happens to the colours across the map? Where did all those kinds come from?
# Q3. Compare this toy with your Domain-to-Pointe structure. What would you add first to make it more like your SU?
