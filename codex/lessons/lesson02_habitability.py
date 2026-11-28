"""Lesson 2 build: a habitability index for every realm.

How to run it:
    python lesson02_habitability.py

Read every line marked # before you change anything.
Lines starting with # are notes for you; Python ignores them.
"""

# ---------------------------------------------------------------
# PART 1: variables are named boxes that hold numbers
# ---------------------------------------------------------------
m = 0.3      # metabolism: what staying alive costs
a = 1.0      # how fast a being finds food
b = 0.5      # efficiency: how much eaten food becomes being

print("m is", m)   # print shows what is inside a box


# ---------------------------------------------------------------
# PART 2: a function is a formula with a name.
# You give it numbers (inside the brackets), it gives one number back (return).
# ---------------------------------------------------------------
def food_equilibrium(m, a, b):
    return m / (a * b)          # this is R* = m / (a*b) from Lesson 1

print("Food settles at", food_equilibrium(m, a, b))   # should print 0.6


# ---------------------------------------------------------------
# PART 3: your turn
# TODO 1: finish this function so it returns (b * a) divided by m.
# The answer says how many times over a full world pays for staying alive.
# Above 1: natives can live.  Below 1: they starve.
# ---------------------------------------------------------------
def habitability(m, a, b):
    return None      # replace None with the formula


# ---------------------------------------------------------------
# PART 4: a list holds many things; a for-loop visits each one in turn.
# Each realm is (name, m, a, b).
# ---------------------------------------------------------------
realms = [
    ("Realm A", 0.30, 1.0, 0.50),
    ("Realm B", 0.60, 1.0, 0.50),
    ("Realm C", 0.20, 0.8, 0.40),
]

for name, m, a, b in realms:
    h = habitability(m, a, b)
    # TODO 2: use if / else to print one line per realm:
    #   if h > 1:  print(name, "natives can live, H =", round(h, 2))
    #   else:      print(name, "natives starve, H =", round(h, 2))
    # (Indent the lines inside if and else by 4 more spaces.)
    pass             # delete this line when you write your if / else


# CHALLENGE: add a Realm D to the list whose H is exactly 1.
# Before running Lesson 1's model with those numbers, predict what the beings do.
