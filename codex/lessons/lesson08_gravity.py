"""Lesson 8 build: specific gravity. How like gathers with like, with no one arranging it.

How to run it (fill in the TODOs first; until then Python stops at the first None):
    pip install matplotlib
    python lesson08_gravity.py          (about 10 to 20 seconds)

100 beings drift on a square world that wraps around at the edges.
Each being has one trait from 0 to 1 (a one-number stand-in for its Whole Self).
Between any two beings that are close:
  - very close: they push apart (a short-range "state fixer", so no two share one spot)
  - a little further: they pull together if their traits are alike, and push apart if unlike
    (the pull is your "specific gravity": it comes from what each being is)
Each being adds up every push and pull on it (forces are vectors, so they add)
and moves a little in that direction each step.
"""
import math
import random
import matplotlib.pyplot as plt


def similarity(t_i, t_j):
    """+1 for identical traits, 0 for half the range apart, -1 for opposite ends."""
    return None   # TODO 1: replace None with  1 - 2 * abs(t_i - t_j)


def run_world(G, n=100, steps=800, seed=2):
    """G is the strength of specific gravity. Returns the beings at the start and at the end."""
    random.seed(seed)
    beings = [[random.random(), random.random(), 0.0, 0.0, random.random()] for _ in range(n)]   # x, y, vx, vy, trait
    start = [b[:] for b in beings]
    r_fix, r_reach, dt, damping = 0.03, 0.15, 0.02, 0.9

    for _ in range(steps):
        forces = [[0.0, 0.0] for _ in range(n)]
        for i in range(n):
            for j in range(n):
                if i == j:
                    continue
                dx = beings[j][0] - beings[i][0]
                dy = beings[j][1] - beings[i][1]
                dx -= round(dx)                      # the world wraps around: take the short way
                dy -= round(dy)
                r = math.hypot(dx, dy)               # distance, by Pythagoras (Lesson 7)
                if r == 0 or r > r_reach:
                    continue
                if r < r_fix:
                    f = -(1 - r / r_fix)             # too close: push apart
                else:
                    shape = 1 - abs(2 * r - r_fix - r_reach) / (r_reach - r_fix)   # strongest halfway out
                    f = G * similarity(beings[i][4], beings[j][4]) * shape
                # TODO 2: add this force to being i, pointing along (dx, dy) divided by r.
                # Replace the two `pass` lines with:
                #   forces[i][0] += f * dx / r
                #   forces[i][1] += f * dy / r
                pass
                pass
        for i in range(n):
            b = beings[i]
            b[2] = b[2] * damping + forces[i][0] * dt    # force changes velocity (F = ma, with m = 1)
            b[3] = b[3] * damping + forces[i][1] * dt
            b[0] = (b[0] + b[2] * dt) % 1                # velocity changes position
            b[1] = (b[1] + b[3] * dt) % 1
    return start, beings


def neighbour_difference(beings, radius=0.06):
    """Average trait difference between beings closer than `radius`. Random mixing gives about 0.33."""
    diffs = []
    for i in range(len(beings)):
        for j in range(i + 1, len(beings)):
            dx = beings[j][0] - beings[i][0]
            dy = beings[j][1] - beings[i][1]
            dx -= round(dx)
            dy -= round(dy)
            if math.hypot(dx, dy) < radius:
                diffs.append(abs(beings[i][4] - beings[j][4]))
    return sum(diffs) / len(diffs) if diffs else float("nan")


fig, axes = plt.subplots(1, 3, figsize=(15, 5))
start, _ = run_world(0.0, steps=0)
axes[0].scatter([b[0] for b in start], [b[1] for b in start], c=[b[4] for b in start], cmap="viridis", s=25)
axes[0].set_title("start (everyone mixed)")
for ax, G in zip(axes[1:], [0.0, 1.0]):
    _, end = run_world(G)
    ax.scatter([b[0] for b in end], [b[1] for b in end], c=[b[4] for b in end], cmap="viridis", s=25)
    ax.set_title(f"G = {G}: neighbours differ by {neighbour_difference(end):.2f}")
    print(f"G = {G}: average trait difference between close neighbours = {neighbour_difference(end):.2f}")
for ax in axes:
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_aspect("equal")
plt.tight_layout()
plt.show()
# Colour shows each being's trait: similar colours are similar beings.

# QUESTIONS to answer in your reply:
# Q1. What did "neighbours differ by" print for G = 0 and for G = 1? What does the drop mean?
# Q2. Nobody told any being where to go. Where did the groups come from?
# Q3. In your notes (#401), "general gravity" comes from all the wills, consciousness and DNA together.
#     In this model, what plays the part of general gravity?
