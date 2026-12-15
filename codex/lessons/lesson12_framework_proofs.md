# Lesson 12: the Framework's three proof tasks (Framework §10)

Decision U3 option 5, ordered last by him on 15 December 2026. Framework §10 lists three proofs owed: "Boundedness of field dynamics; Stability under superposition; μ safety bounds". Each is worked here from the kernel's own code, then checked by running it (`lesson12_framework_proofs.py`).

## 1. Boundedness of field dynamics

**The rule in the code** (`wsai/kernel/field.py`): each tick a field value becomes

v(t+1) = clamp( (1 − d)·v(t) + S(t) + n(t), lower, upper )

where:
- d is the decay;
- S(t) is the sum of the deltas that tick;
- n(t) is noise in ±noise_scale/2.

**Claim A (always true).** The value never leaves [lower, upper]: the clamp guarantees it.

**Claim B (the real one).** Suppose every tick |S(t) + n(t)| ≤ M and 0 < d ≤ 1. Then, even without the clamp, |v(t)| ≤ max(|v(0)|, M/d) for every t.

**Proof by induction.** If |v(t)| ≤ B with B = max(|v(0)|, M/d), then

|v(t+1)| ≤ (1−d)·B + M ≤ (1−d)·B + d·B = B,

because M ≤ d·B.

**What it means.** If upper ≥ M/d and lower ≤ −M/d, the clamp never has to act. The fields stay bounded by their own decay, not by force.

## 2. Stability under superposition

**Claim.** Inside the bounds, the update is linear. The response to two sets of deltas together is the sum of the responses to each alone, and the decay shrinks any difference between two runs by (1 − d) per tick.

**Proof.**
- Let u and w be two runs with the same deltas and noise. Then u(t+1) − w(t+1) = (1 − d)(u(t) − w(t)), so |u(t) − w(t)| = (1−d)^t·|u(0) − w(0)|, which goes to 0.
- With deltas S₁ and S₂, the unclamped responses add, because the map is affine with the same coefficient (1 − d).

**Where it fails.** At the clamp edges superposition breaks (a clamp is not linear). Claim B shows how to keep the edges out of reach.

## 3. μ safety bounds

**The rules in the code** (`wsai/kernel/types.py`, `condensation.py`):
- μ changes only by `with_condensation`, which adds Δμ (delta_mu > 0, checked by the doctrine guard);
- `assert_mu_monotonic` forbids a fall;
- condensation happens only at a transition, every stage_len ticks (K3).

**Claims.**
1. μ never falls.
2. After t ticks, μ(t) ≤ μ(0) + Δμ·⌊t / stage_len⌋. This is an upper bound in time, so μ cannot jump.
3. μ is not bounded above as t grows without end. That is consistent with his open-endedness decision (E4, O5 "only choices limit").

**What is owed.** Whether μ should have a ceiling per universe, as rung and rank do, is his call. The software today bounds μ only in time.

## Practice

Run `python codex/lessons/lesson12_framework_proofs.py`. It checks claims 1B, 2 and 3 on random inputs and prints what it found. Then change d, M or stage_len and predict the bound before you run it again.
