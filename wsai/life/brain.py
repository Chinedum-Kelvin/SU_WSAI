"""Brains for a whole population at once (numpy, batched over slots). v0.5.

Each living entity has:
- a policy:      h = tanh(W1 x),  action ~ softmax(W2 h)
- a world model: predicts its next senses from (h, action)

v0.5 follows the owner's decision A1 (22 November 2026) and the WSAI Framework:
"No reward signal or objective function"; "Learning cannot occur continuously, cannot
maximize reward, cannot bypass identity gates" (sections 1 and 4.4). So:

- There is no reward and no value to maximise. Two signals shape the policy:
  inhibition, when the entity crosses a limit (it is harmed, or its energy falls toward
  the boundary of life; CCS 5.2, "Inhibition as Growth Engine"), and coherence, when its
  world model understood what happened (low residue). The world model learns from its own
  prediction errors. None of these is a quantity the entity tries to make as large as possible.
- What is learned is STAGED, not kept. The entity acts on its durable weights plus its staged
  change, so it can try things at once. At its next transition the staged change is either
  condensed into the durable weights, and kept for good, or set aside (`Brains.settle`).
- `Conditions.continuous` is the comparison: the same signals, written straight into the
  durable weights every tick, with no gate.
"""

from __future__ import annotations

import numpy as np

CLIP = 5.0


class Brains:
    def __init__(self, capacity: int, n_in: int, n_hidden: int, n_actions: int):
        M, I, H, A = capacity, n_in, n_hidden, n_actions
        self.I, self.H, self.A = I, H, A
        # durable: what the entity is
        self.W1 = np.zeros((M, H, I))
        self.W2 = np.zeros((M, A, H))
        self.Wm = np.zeros((M, I - 1, H + A))  # predicts senses except the bias input
        # staged: what it has learned since its last transition, not yet condensed
        self.dW1 = np.zeros_like(self.W1)
        self.dW2 = np.zeros_like(self.W2)
        self.dWm = np.zeros_like(self.Wm)
        # what each entity did last tick, kept for learning on the next one
        self.prev_x = np.zeros((M, I))
        self.prev_h = np.zeros((M, H))
        self.prev_a = np.zeros(M, dtype=np.int64)
        self.prev_pi = np.zeros((M, A))
        self.has_prev = np.zeros(M, dtype=bool)

    def reset(self, slot: int, W1: np.ndarray, W2: np.ndarray) -> None:
        self.W1[slot], self.W2[slot] = W1, W2
        self.Wm[slot] = 0.0
        self.dW1[slot], self.dW2[slot], self.dWm[slot] = 0.0, 0.0, 0.0
        self.has_prev[slot] = False

    def forward(self, idx: np.ndarray, x: np.ndarray):
        W1 = self.W1[idx] + self.dW1[idx]
        W2 = self.W2[idx] + self.dW2[idx]
        h = np.tanh(np.einsum("nhi,ni->nh", W1, x))
        logits = np.einsum("nah,nh->na", W2, h)
        logits -= logits.max(axis=1, keepdims=True)
        pi = np.exp(logits)
        pi /= pi.sum(axis=1, keepdims=True)
        return h, pi

    def learn(self, idx: np.ndarray, x_now: np.ndarray, inhibition: np.ndarray, lr: np.ndarray,
              coherence_rate: float, gated: np.ndarray) -> np.ndarray:
        """Learn from last tick's step. Returns each entity's residue for this tick
        (world-model error, 0 to 1). `gated` entities stage the change; the others write it
        into their durable weights at once (the `continuous` comparison)."""
        residue = np.zeros(len(idx))
        ok = self.has_prev[idx] & (lr > 0)
        if not ok.any():
            return residue
        j = idx[ok]
        onehot = np.zeros((len(j), self.A))
        onehot[np.arange(len(j)), self.prev_a[j]] = 1.0
        h0, x0 = self.prev_h[j], self.prev_x[j]
        z = np.concatenate([h0, onehot], axis=1)
        Wm = self.Wm[j] + self.dWm[j]
        err = x_now[ok][:, 1:] - np.einsum("nkz,nz->nk", Wm, z)
        s = np.minimum((err ** 2).mean(axis=1), 1.0)
        residue[ok] = s
        # inhibition (a limit crossed) pushes the last action down; coherence (understood) holds it
        signal = coherence_rate * (1.0 - s) - inhibition[ok]
        a_lr = lr[ok][:, None]
        W2 = self.W2[j] + self.dW2[j]
        g_pol = (onehot - self.prev_pi[j]) * signal[:, None]
        dh = np.einsum("nah,na->nh", W2, g_pol) * (1 - h0 ** 2)
        d2 = a_lr[:, :, None] * np.einsum("na,nh->nah", g_pol, h0)
        d1 = a_lr[:, :, None] * np.einsum("nh,ni->nhi", dh, x0)
        dm = a_lr[:, :, None] * np.einsum("nk,nz->nkz", err, z)
        g = gated[ok]
        jg, jc = j[g], j[~g]
        self.dW2[jg] += d2[g]
        self.dW1[jg] += d1[g]
        self.dWm[jg] += dm[g]
        self.W2[jc] = np.clip(self.W2[jc] + d2[~g], -CLIP, CLIP)
        self.W1[jc] = np.clip(self.W1[jc] + d1[~g], -CLIP, CLIP)
        self.Wm[jc] += dm[~g]
        return residue

    def settle(self, slot: int, condensed: bool) -> float:
        """At a transition: condense the staged change into the durable weights (kept for
        good), or set it aside. Returns the size of the staged change."""
        size = float(np.abs(self.dW1[slot]).sum() + np.abs(self.dW2[slot]).sum())
        if condensed:
            self.W1[slot] = np.clip(self.W1[slot] + self.dW1[slot], -CLIP, CLIP)
            self.W2[slot] = np.clip(self.W2[slot] + self.dW2[slot], -CLIP, CLIP)
            self.Wm[slot] += self.dWm[slot]
        self.dW1[slot], self.dW2[slot], self.dWm[slot] = 0.0, 0.0, 0.0
        return size

    def imitate(self, idx: np.ndarray, x: np.ndarray, action: int, rate: float) -> float:
        """Watching another do well (v0.7): stage a step toward `action` in situation `x`,
        for each learner in `idx`. Like all learning here, it is staged (dW): kept only if the
        learner condenses at its next transition, otherwise set aside (A1)."""
        W1 = self.W1[idx] + self.dW1[idx]
        W2 = self.W2[idx] + self.dW2[idx]
        h = np.tanh(np.einsum("nhi,i->nh", W1, x))
        logits = np.einsum("nah,nh->na", W2, h)
        logits -= logits.max(axis=1, keepdims=True)
        pi = np.exp(logits)
        pi /= pi.sum(axis=1, keepdims=True)
        g = -pi
        g[:, action] += 1.0
        dh = np.einsum("nah,na->nh", W2, g) * (1 - h ** 2)
        s2 = rate * np.einsum("na,nh->nah", g, h)
        s1 = rate * np.einsum("nh,i->nhi", dh, x)
        self.dW2[idx] += s2
        self.dW1[idx] += s1
        return float(np.abs(s1).sum() + np.abs(s2).sum())  # v0.8: the size of the change staged (life, N52)

    def remember(self, idx, x, h, a, pi) -> None:
        self.prev_x[idx], self.prev_h[idx], self.prev_a[idx], self.prev_pi[idx] = x, h, a, pi
        self.has_prev[idx] = True
