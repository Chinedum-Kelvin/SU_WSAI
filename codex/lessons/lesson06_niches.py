"""Lesson 6 build: room for every kind. When can two kinds of being live side by side?

How to run it (fill in the TODOs first; until then Python stops at the first None):
    pip install matplotlib
    python lesson06_niches.py

Two kinds of being, A and B. There are two foods, F1 and F2.
A mostly eats F1, B mostly eats F2. "overlap" says how much each can also eat the other's food:
    overlap = 0   ->  separate niches: they never compete
    overlap = 1   ->  the same niche: both eat both foods equally
"""
import matplotlib.pyplot as plt


def run_world(overlap, m_A=0.20, m_B=0.25, b=0.5, g=0.5, T=600, dt=0.05):
    """Simulate both kinds and both foods. Returns the lists of A and B over time."""
    F1, F2 = 1.0, 1.0          # both foods start full
    A, B = 0.1, 0.1            # a few beings of each kind
    As, Bs = [], []

    for _ in range(int(T / dt)):
        # foods regrow, and are eaten (A eats F1 fully and F2 by 'overlap'; B the other way round)
        dF1 = g * F1 * (1 - F1) - F1 * (A + overlap * B)
        dF2 = g * F2 * (1 - F2) - F2 * (overlap * A + B)

        # each kind gains from what it eats, and pays its metabolism
        dA = A * (b * (F1 + overlap * F2) - m_A)
        dB = None   # TODO 1: B gains b * (overlap * F1 + F2) and pays m_B; write it like dA

        F1 = max(0.0, F1 + dF1 * dt)
        F2 = max(0.0, F2 + dF2 * dt)
        A = max(0.0, A + dA * dt)
        B = max(0.0, B + dB * dt)
        As.append(A)
        Bs.append(B)

    return As, Bs


# ---------------------------------------------------------------
# PART 1: the same niche (overlap = 1). Both kinds eat the same total food.
# Lesson 3 told you each kind's break-even food level: R* = m / b.
# TODO 2: compute R* for A and for B, and print them. Predict the winner BEFORE you look at the plot.
# ---------------------------------------------------------------
R_star_A = None   # replace None with  m_A / b, using m_A = 0.20 and b = 0.5
R_star_B = None   # replace None with  m_B / b, using m_B = 0.25 and b = 0.5
print("R* of A:", R_star_A, "  R* of B:", R_star_B)


# ---------------------------------------------------------------
# PART 2: scan the overlap from separate niches to one shared niche
# ---------------------------------------------------------------
fig, axes = plt.subplots(2, 3, figsize=(12, 6), sharey=True)
overlaps = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]
for ax, overlap in zip(axes.flat, overlaps):
    As, Bs = run_world(overlap)
    ax.plot(As, label="A")
    ax.plot(Bs, label="B")
    ax.set_title(f"overlap = {overlap}")
    print(f"overlap {overlap}: A ends at {As[-1]:.3f}, B ends at {Bs[-1]:.3f}")
axes.flat[0].legend()
plt.tight_layout()
plt.show()

# QUESTIONS to answer in your reply:
# Q1. In PART 1, which kind has the lower R*? Is that the kind that wins at overlap = 1?
# Q2. Between which two overlaps does B disappear? Say it as a rule about niches.
# Q3. Your SU should give "all the possible types of entity" a chance to thrive.
#     From this lesson, name one thing a realm must have so that many kinds can live in it at once.
