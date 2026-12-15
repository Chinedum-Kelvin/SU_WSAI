"""Lesson 12: check the Framework's three proof tasks numerically (see lesson12_framework_proofs.md)."""
import random


def field_run(v0, d, M, ticks, rng):
    v, worst = v0, abs(v0)
    for _ in range(ticks):
        v = (1 - d) * v + rng.uniform(-M, M)  # no clamp: the bound must come from decay alone
        worst = max(worst, abs(v))
    return worst


rng = random.Random(12)
ok = True
for _ in range(2000):
    d, M, v0 = rng.uniform(0.01, 1.0), rng.uniform(0.0, 5.0), rng.uniform(-10, 10)
    bound = max(abs(v0), M / d)
    ok &= field_run(v0, d, M, 500, rng) <= bound + 1e-9
print("1. Boundedness without the clamp, |v| <= max(|v0|, M/d):", "holds" if ok else "FAILS")

d, u, w = 0.1, 5.0, -3.0
for t in range(50):
    s = rng.uniform(-1, 1)
    u, w = (1 - d) * u + s, (1 - d) * w + s
print(f"2. Two runs with the same inputs converge: gap after 50 ticks {abs(u - w):.5f} (predicted {8 * 0.9 ** 50:.5f})")

mu, dmu, stage_len, t_end = 0.0, 0.01, 40, 4000
history = []
for t in range(1, t_end + 1):
    if t % stage_len == 0 and rng.random() < 0.7:  # condensation only at a transition, and not always
        mu += dmu
    history.append(mu)
mono = all(b >= a for a, b in zip(history, history[1:]))
bounded = all(m <= dmu * ((t + 1) // stage_len) + 1e-12 for t, m in enumerate(history))
print("3. mu never falls:", mono, "| mu <= mu0 + dmu*floor(t/stage_len):", bounded)
