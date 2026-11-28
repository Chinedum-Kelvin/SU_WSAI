"""Lesson 4 build: beings that refine. Can refinement outrun starvation?

How to run it:
    python lesson04_refinement.py

The world starts BELOW the edge: H = 0.5 / 0.55 = 0.91, so fixed beings would starve.
Here beings refine: while they live, their efficiency b climbs towards 1.
The resting point stops being fixed; it moves as the beings change.
"""
import math
import matplotlib.pyplot as plt


def run_world(k, m=0.55, b_start=0.5, g=0.4, seasons=0.0, cost=0.0, show=False):
    """Simulate one world and return True if natives are still alive at the end.

    k        how fast beings refine their efficiency b (0 = never)
    seasons  0 = no seasons; 0.8 = food regrowth swings strongly up and down
    cost     how much extra energy refining burns (0 = refining is free)
    """
    R, N, b = 1.0, 0.2, b_start
    dt, steps = 0.05, 6000
    ts, Ns, Hs = [], [], []

    for i in range(steps):
        t = i * dt
        g_now = g * (1 + seasons * math.sin(2 * math.pi * t / 60))   # seasons: regrowth rises and falls
        burn = m + cost * k                                          # metabolism plus the cost of refining

        dR = g_now * R * (1 - R) - N * R
        dN = b * N * R - burn * N
        db = None   # TODO 1: refinement rule: k * N * (1 - b)
                    # (more living beings refine faster; b slows down as it nears 1)

        R = max(0.0, R + dR * dt)
        N = max(0.0, N + dN * dt)
        b = min(1.0, b + db * dt)

        ts.append(t)
        Ns.append(N)
        Hs.append(None)   # TODO 2: replace None with this moment's habitability: b / burn

    if show:
        fig, (top, bottom) = plt.subplots(2, 1, figsize=(8, 6), sharex=True)
        top.plot(ts, Ns)
        top.set_ylabel("natives N")
        bottom.plot(ts, Hs)
        bottom.axhline(1, linestyle="--")
        bottom.set_ylabel("habitability H")
        bottom.set_xlabel("time")
        fig.suptitle(f"k = {k}, seasons = {seasons}, cost = {cost}")
        plt.show()

    return N > 0.01


# PART 1: two worlds side by side
run_world(k=0.0, show=True)     # no refinement
run_world(k=0.3, show=True)     # refinement

# PART 2: search. Which is the slowest refinement speed that still saves the natives?
k = 0.0
while k <= 0.2:
    if run_world(k):
        print("Smallest k that saves the natives is about", round(k, 3))
        break
    k = k + 0.005

# QUESTIONS to answer in your reply:
# Q1. What smallest k did PART 2 print? In words: what does that number mean for a dying realm?
# Q2. Run run_world(k=0.3, seasons=0.8, show=True). Does the population ever come to rest? Describe what it does.
# Q3. With cost=0.1, try k = 0.2, 0.5, 1 and 2 (add print(run_world(...)) lines, and look at the plots).
#     Is refining faster always better? Why not?
