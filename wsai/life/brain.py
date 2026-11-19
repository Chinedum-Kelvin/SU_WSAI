"""Brains for a whole population at once (numpy, batched over slots).

Each living entity has:
- a policy:      h = tanh(W1 x),  action ~ softmax(W2 h)
- a value:       v = wv . h
- a world model: predicts its next senses from (h, action)

Learning in life (no teacher): one-step actor-critic on
    reward = external (energy gained or lost) + curiosity x (world-model surprise)
The world model learns from its own errors. Curiosity is the entity rewarding itself
for meeting what it cannot yet predict, so it goes out to find it.
"""

from __future__ import annotations

import numpy as np

GAMMA = 0.95
DELTA_CLIP = 5.0


class Brains:
    def __init__(self, capacity: int, n_in: int, n_hidden: int, n_actions: int):
        M, I, H, A = capacity, n_in, n_hidden, n_actions
        self.I, self.H, self.A = I, H, A
        self.W1 = np.zeros((M, H, I))
        self.W2 = np.zeros((M, A, H))
        self.wv = np.zeros((M, H))
        self.Wm = np.zeros((M, I - 1, H + A))  # predicts senses except the bias input
        # what each entity did last tick, kept for learning on the next one
        self.prev_x = np.zeros((M, I))
        self.prev_h = np.zeros((M, H))
        self.prev_a = np.zeros(M, dtype=np.int64)
        self.prev_pi = np.zeros((M, A))
        self.has_prev = np.zeros(M, dtype=bool)

    def reset(self, slot: int, W1: np.ndarray, W2: np.ndarray) -> None:
        self.W1[slot], self.W2[slot] = W1, W2
        self.wv[slot] = 0.0
        self.Wm[slot] = 0.0
        self.has_prev[slot] = False

    def forward(self, idx: np.ndarray, x: np.ndarray):
        h = np.tanh(np.einsum("nhi,ni->nh", self.W1[idx], x))
        logits = np.einsum("nah,nh->na", self.W2[idx], h)
        logits -= logits.max(axis=1, keepdims=True)
        pi = np.exp(logits)
        pi /= pi.sum(axis=1, keepdims=True)
        return h, pi

    def learn(self, idx: np.ndarray, x_now: np.ndarray, h_now: np.ndarray, r_ext: np.ndarray,
              lr: np.ndarray, curiosity: np.ndarray) -> np.ndarray:
        """Learn from last tick's step. Returns each entity's surprise (world-model error)."""
        surprise = np.zeros(len(idx))
        ok = self.has_prev[idx] & (lr > 0)
        if not ok.any():
            return surprise
        j = idx[ok]
        a = self.prev_a[j]
        onehot = np.zeros((len(j), self.A))
        onehot[np.arange(len(j)), a] = 1.0
        h0, x0 = self.prev_h[j], self.prev_x[j]
        z = np.concatenate([h0, onehot], axis=1)
        pred = np.einsum("nkz,nz->nk", self.Wm[j], z)
        err = x_now[ok][:, 1:] - pred
        s = np.minimum((err ** 2).mean(axis=1), 1.0)
        surprise[ok] = s
        r = r_ext[ok] + curiosity[ok] * s
        v0 = np.einsum("nh,nh->n", self.wv[j], h0)
        v1 = np.einsum("nh,nh->n", self.wv[j], h_now[ok])
        delta = np.clip(r + GAMMA * v1 - v0, -DELTA_CLIP, DELTA_CLIP)
        a_lr = lr[ok][:, None]
        g_pol = (onehot - self.prev_pi[j]) * delta[:, None]  # d log pi / d logits, times delta
        dh = (np.einsum("nah,na->nh", self.W2[j], g_pol) + delta[:, None] * self.wv[j]) * (1 - h0 ** 2)
        self.W2[j] += a_lr[:, :, None] * np.einsum("na,nh->nah", g_pol, h0)
        self.wv[j] += a_lr * delta[:, None] * h0
        self.W1[j] += a_lr[:, :, None] * np.einsum("nh,ni->nhi", dh, x0)
        self.Wm[j] += a_lr[:, :, None] * np.einsum("nk,nz->nkz", err, z)
        self.W1[j] = np.clip(self.W1[j], -5, 5)
        self.W2[j] = np.clip(self.W2[j], -5, 5)
        return surprise

    def remember(self, idx, x, h, a, pi) -> None:
        self.prev_x[idx], self.prev_h[idx], self.prev_a[idx], self.prev_pi[idx] = x, h, a, pi
        self.has_prev[idx] = True
