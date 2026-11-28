"""Lesson 3 build: the habitability map, a design tool for realm laws.

How to run it:
    python lesson03_habitability_map.py

Two windows open: first two line plots, then (after you close them) a coloured map.
"""
import matplotlib.pyplot as plt


def habitability(m, a, b):
    return (b * a) / m


def resting_point(m, a, b, g):
    """Return (R*, N*): where food and beings settle if the world is left alone.
    If natives cannot live (R* would be 1 or more), they settle at food 1, beings 0."""
    R_star = m / (a * b)
    if R_star >= 1:
        return 1.0, 0.0
    N_star = g * (1 - R_star) / a
    return R_star, N_star


# ---------------------------------------------------------------
# PART 1: one realm, many metabolisms.
# A while-loop repeats its block as long as its condition stays true.
# ---------------------------------------------------------------
a, b, g = 1.0, 0.5, 0.4
ms = []      # the metabolism values we try
Hs = []      # habitability for each
Ns = []      # resting number of natives for each

m = 0.05
while m <= 0.8:
    # TODO 1: add three lines here (indented like this comment):
    #   ms.append(m)
    #   Hs.append(habitability(m, a, b))
    #   Ns.append(resting_point(m, a, b, g)[1])    # [1] picks N* out of (R*, N*)
    m = m + 0.01

fig, (left, right) = plt.subplots(1, 2, figsize=(11, 4))
left.plot(ms, Hs, label="H")
left.axhline(1, linestyle="--", label="H = 1, the edge")
left.set_xlabel("metabolism m")
left.set_ylabel("habitability H")
left.legend()
right.plot(ms, Ns)
right.set_xlabel("metabolism m")
right.set_ylabel("resting natives N*")
plt.show()


# ---------------------------------------------------------------
# PART 2: the map. Every point is a different realm design (m, b).
# A loop inside a loop visits every combination.
# ---------------------------------------------------------------
m_values = [0.05 + 0.01 * i for i in range(76)]   # 0.05 up to 0.80
b_values = [0.10 + 0.01 * j for j in range(91)]   # 0.10 up to 1.00

grid = []
for b_ in b_values:
    row = []
    for m_ in m_values:
        # TODO 2: replace `pass` with one line that appends this design's N* to row:
        #   row.append(resting_point(m_, a, b_, g)[1])
        pass
    grid.append(row)

plt.figure(figsize=(6, 5))
plt.imshow(grid, origin="lower", aspect="auto",
           extent=[m_values[0], m_values[-1], b_values[0], b_values[-1]])
plt.colorbar(label="resting natives N*")
plt.contour(m_values, b_values, grid, levels=[0.001], colors="white")
plt.xlabel("metabolism m")
plt.ylabel("efficiency b")
plt.title("Where natives can live (bright) and starve (dark)")
plt.show()

# QUESTIONS to answer in your reply:
# Q1. In PART 1, at what m does H cross 1? Where does N* hit zero? Same place?
# Q2. In PART 2, the white line is the edge. What simple rule does it follow? (Look at b and m along it.)
# Q3. Change g from 0.4 to 0.8 at the top and run again. Does the white line move? Does the brightness change?
