"""Lesson 1 build: why beings starve.

Fill in the three lines marked TODO, then run:
    pip install matplotlib
    python lesson01_starvation.py

Food R and beings N are measured as a fraction of a full world (1.0 = full).
"""
import matplotlib.pyplot as plt

# World settings
g = 0.4     # how fast food regrows
a = 1.0     # how fast a being finds food
b = 0.5     # how much of the food eaten becomes new being
m = 0.3     # metabolism: what staying alive costs, per being, per unit of time
dt = 0.05   # size of one time step
steps = 4000

R, N = 1.0, 0.2          # start: a full world and a few beings
ts, Rs, Ns = [], [], []

for k in range(steps):
    dR = g * R * (1 - R) - a * N * R   # food regrows, and gets eaten
    dN = None   # TODO 1: beings gain b*a*N*R and lose m*N
    R = None    # TODO 2: Euler step: new R = old R + dR * dt
    N = None    # TODO 3: the same step for N
    ts.append(k * dt)
    Rs.append(R)
    Ns.append(N)

# What the mathematics predicts (set dR/dt = 0 and dN/dt = 0 and solve)
R_star = m / (a * b)
if R_star >= 1:
    print("Theory says: beings cannot survive here. Metabolism costs more than a full world gives.")
else:
    N_star = (g / a) * (1 - R_star)
    print(f"Theory says: food settles at {R_star:.3f}, beings at {N_star:.3f}")
print(f"Simulation ends at: food {R:.3f}, beings {N:.3f}")

plt.plot(ts, Rs, label="food R")
plt.plot(ts, Ns, label="beings N")
plt.xlabel("time")
plt.ylabel("fraction of a full world")
plt.legend()
plt.show()

# CHALLENGE 1: set m = 0.6. Predict what happens BEFORE you run it. Were you right?
# CHALLENGE 2: set dt = 1.0. What goes wrong, and why? (Hint: Euler's method.)
# CHALLENGE 3: add a second kind of being that eats the first. What new behaviour appears?
