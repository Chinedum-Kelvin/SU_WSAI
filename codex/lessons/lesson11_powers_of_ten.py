"""Lesson 11 build: "one will chase a 1000 ... two will chase 10,000". Powers of ten and logarithms.

How to run it (from the codex/lessons folder; fill in the TODOs first, until then Python stops with a message):
    pip install matplotlib
    python lesson11_powers_of_ten.py

Your answer to "what sets a being's specific-gravity strength?" was the exponential increase of the
intimacy of all three instruments (Authority, Wealth, Power). This file does not decide how the SU
should compute that strength. It lets you SEE three candidate rules side by side so that you can choose:
    adding:       every member brings the same amount           S = 1000 * n
    exponential:  every member who joins multiplies by 10        S = 1000 * 10 ** (n - 1)
    power law:    also fits 1 -> 1000 and 2 -> 10,000            S = 1000 * n ** k, with k = log2(10)
and two ways to join the three instruments: a sum, and a product (where a missing one gives zero).
"""
import math
import matplotlib.pyplot as plt

FIRST = 1000      # what one member alone achieves
FACTOR = 10       # how much each extra united member multiplies it by


def added_strength(n):
    """Strength of n members who simply ADD their strength: n times the first."""
    return FIRST * n


def united_strength(n):
    """Strength of n united members: the first gives FIRST; each one who joins multiplies by FACTOR.

    Check: n = 1 gives 1000, n = 2 gives 10,000.
    """
    # TODO 1: return FIRST times FACTOR raised to the power (n - 1). In Python "raised to" is **.
    raise NotImplementedError("TODO 1: write the united_strength rule")


def power_law_strength(n):
    """A different rule that ALSO gives 1 -> 1000 and 2 -> 10,000: S = 1000 * n ** k.

    k must make 2 ** k = 10, so k = log(10) / log(2), about 3.32. Two points do not fix a law.
    """
    k = math.log(FACTOR) / math.log(2)
    return FIRST * n ** k


def members_needed(target):
    """The smallest number of united members whose strength reaches `target`, found EXACTLY with a logarithm.

    united_strength(n) = FIRST * FACTOR ** (n - 1) = target
    so FACTOR ** (n - 1) = target / FIRST
    so n - 1 = log10(target / FIRST) / log10(FACTOR)
    """
    # TODO 2: compute n = 1 + math.log10(target / FIRST) / math.log10(FACTOR)  (mind the brackets!)
    #         then return math.ceil(n), which rounds UP to a whole member (half a member cannot join).
    raise NotImplementedError("TODO 2: undo the power with a logarithm")


def members_needed_by_counting(target):
    """The same answer found the slow way: add members one at a time until the strength reaches target."""
    n = 1
    while united_strength(n) < target:
        n += 1
    return n


def instruments_sum(authority, wealth, power):
    """The three instruments joined by ADDING: a missing one only lowers the total."""
    return authority + wealth + power


def instruments_product(authority, wealth, power):
    """The three instruments joined by MULTIPLYING: if any one is zero, the whole is zero."""
    return authority * wealth * power


print(" n |   adding   |  exponential   |  power law")
for n in range(1, 7):
    print(f"{n:2d} | {added_strength(n):10,.0f} | {united_strength(n):14,.0f} | {power_law_strength(n):12,.0f}")

for target in (1_000_000, 2_500_000_000):
    print(f"members needed to reach {target:,}: by logarithm {members_needed(target)}, "
          f"by counting {members_needed_by_counting(target)}")

beings = {"X (strong in two, no power)": (0.9, 0.9, 0.0), "Y (even in all three)": (0.5, 0.5, 0.5)}
for name, (a, w, p) in beings.items():
    print(f"{name}: sum {instruments_sum(a, w, p):.2f}, product {instruments_product(a, w, p):.3f}")

ns = list(range(1, 7))
fig, (left, right) = plt.subplots(1, 2, figsize=(11, 4))
for axis, scale in ((left, "linear"), (right, "log")):
    axis.plot(ns, [added_strength(n) for n in ns], "o-", label="adding: 1000 n")
    axis.plot(ns, [united_strength(n) for n in ns], "o-", label="exponential: 1000 x 10^(n-1)")
    axis.plot(ns, [power_law_strength(n) for n in ns], "o-", label="power law: 1000 n^3.32")
    axis.set_yscale(scale)
    axis.set_xlabel("united members n")
    axis.set_ylabel("strength S")
    axis.set_title(f"{scale} scale")
left.legend()
plt.tight_layout()
plt.show()

# QUESTIONS to answer in your reply:
# Q1. At n = 5, how many times stronger is the exponential rule than adding? Write the division first.
# Q2. On the log plot the exponential line is perfectly straight. Why? (What does each new member add to log10 S?)
# Q3. Being X has a bigger SUM than Y but a SMALLER product. When one instrument is missing, which should the
#     SU do: lower the strength (sum) or remove it (product)? Say which, using your own notes.
