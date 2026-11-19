"""The stage-skipping experiment (rung 2), vectorised in PyTorch.

Port of WSAI 2's `lab` crate. The model, parameters and decision rule are exactly
those fixed in docs/prereg_stage_skipping.md before the Rust run. What changes:

- Every seed, both policies and (for the sweep) every parameter pair run at once as
  one tensor, so the whole 18-cell x 100-seed sweep is a single pass over 5000 ticks.
- The random draws come from PyTorch's generator, not Rust's SmallRng. So this is a
  replication with fresh random worlds, not a copy of the Rust numbers. It is reported
  that way. (NumPy would serve equally well here; PyTorch keeps one dependency and
  runs on a GPU if one is present.)

One addition, labelled exploratory: the stricter null control the Rust results asked
for (k = 0 *and* clearing independent of maturity). It was not pre-registered.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Dict, List, Sequence

import torch

DTYPE = torch.float64


@dataclass(frozen=True)
class Params:
    ticks: int = 5000
    g: float = 0.02
    sigma: float = 0.5
    r_env: float = 0.001
    p_shock: float = 0.02
    shock_mean: float = 0.1
    f0: float = 0.05
    rho: float = 0.5
    k: float = 0.2
    theta_b: float = 0.5
    d_stage: float = 0.01
    d_subcycle: float = 0.05
    d_tier: float = 0.5
    clear_by_maturity: bool = True  # False only in the exploratory strict null


PREREGISTERED = Params()


def worlds(seeds: Sequence[int], p: Params):
    """The shared world of each seed: same growth noise and shocks for both policies (paired design)."""
    z, shock = [], []
    for s in seeds:
        g = torch.Generator().manual_seed(int(s))
        z.append(torch.randn(p.ticks, generator=g, dtype=DTYPE))
        hit = torch.rand(p.ticks, generator=g, dtype=DTYPE) < p.p_shock
        u = torch.rand(p.ticks, generator=g, dtype=DTYPE).clamp_min(torch.finfo(DTYPE).tiny)
        shock.append(torch.where(hit, -p.shock_mean * torch.log(u), torch.zeros((), dtype=DTYPE)))
    return torch.stack(z), torch.stack(shock)  # (S, T)


def simulate(thresholds: torch.Tensor, k: torch.Tensor, z: torch.Tensor, shock: torch.Tensor, p: Params):
    """Run every (policy threshold, k) row against every seed. thresholds, k: (C,); z, shock: (S, T).

    Returns mu_end, mean_residue, transitions, collapse_tick (0 = never), each (C, S).
    """
    if thresholds.dtype != DTYPE or k.dtype != DTYPE:
        raise TypeError("pass float64 tensors: float32 would round k = 0.2 and change the result")
    C, S, T = thresholds.shape[0], z.shape[0], z.shape[1]
    th, kk = thresholds[:, None].to(DTYPE), k[:, None].to(DTYPE)
    mu = torch.ones(C, S, dtype=DTYPE)
    r = torch.zeros(C, S, dtype=DTYPE)
    m = torch.zeros(C, S, dtype=DTYPE)
    stages = torch.zeros(C, S, dtype=torch.long)
    collapse = torch.zeros(C, S, dtype=torch.long)
    rsum = torch.zeros(C, S, dtype=DTYPE)
    for t in range(T):
        alive = collapse == 0
        m_new = (m + p.g * (1 + p.sigma * z[:, t])).clamp_min(0.0)
        r_new = r + p.r_env
        mu_new = mu - shock[:, t] * (p.f0 + r_new)
        go = m_new >= th
        clear = p.rho * (m_new.clamp_max(1.0) if p.clear_by_maturity else torch.ones_like(m_new))
        r_tr = r_new * (1 - clear) + kk * (1 - m_new).clamp_min(0.0)
        s_new = stages + go.long()
        # added one at a time, in the Rust order, so the floating-point result is the same
        mu_new = torch.where(go, mu_new + p.d_stage, mu_new)
        mu_new = torch.where(go & (s_new % 9 == 0), mu_new + p.d_subcycle, mu_new)
        mu_new = torch.where(go & (s_new % 81 == 0), mu_new + p.d_tier, mu_new)
        r_new = torch.where(go, r_tr, r_new)
        m_new = torch.where(go, torch.zeros_like(m_new), m_new)
        mu = torch.where(alive, mu_new, mu)
        r = torch.where(alive, r_new, r)
        m = torch.where(alive, m_new, m)
        stages = torch.where(alive, s_new, stages)
        collapse = torch.where(alive & (mu <= 0.0), torch.full_like(collapse, t + 1), collapse)
        rsum += r
    return mu, rsum / T, stages, collapse


@dataclass
class RunResult:
    label: str
    verdict: str
    a_higher: int
    b_higher: int
    b_residue_higher: int
    a_collapsed: int
    b_collapsed: int
    means: Dict[str, float]


def decide(a_higher: int, b_higher: int, b_res_higher: int, a_res_ge: int) -> str:
    """One-sided sign tests over 100 seeds; 59 or more of 100 gives p < 0.05."""
    if a_higher >= 59 and b_res_higher >= 59:
        return "Supported"
    if b_higher >= 59 or a_res_ge >= 59:
        return "Falsified"
    return "Inconclusive"


def paired_run(label: str, p: Params, seeds: Sequence[int]) -> RunResult:
    z, shock = worlds(seeds, p)
    th = torch.tensor([1.0, p.theta_b], dtype=DTYPE)
    k = torch.tensor([p.k, p.k], dtype=DTYPE)
    mu, res, tr, col = simulate(th, k, z, shock, p)
    a_hi = int((mu[0] > mu[1]).sum())
    b_hi = int((mu[1] > mu[0]).sum())
    b_res = int((res[1] > res[0]).sum())
    a_res_ge = int((res[1] <= res[0]).sum())
    return RunResult(label, decide(a_hi, b_hi, b_res, a_res_ge), a_hi, b_hi, b_res,
                     int((col[0] > 0).sum()), int((col[1] > 0).sum()),
                     {"mu_A": float(mu[0].mean()), "mu_B": float(mu[1].mean()),
                      "residue_A": float(res[0].mean()), "residue_B": float(res[1].mean()),
                      "transitions_A": float(tr[0].double().mean()), "transitions_B": float(tr[1].double().mean())})


def sweep(seeds: Sequence[int], ks=(0, 0.05, 0.1, 0.2, 0.4, 0.8), thetas=(0.3, 0.5, 0.7), p: Params = PREREGISTERED):
    """Exploratory: in how many seeds does A end ahead, for each (k, theta_B). One tensor pass."""
    z, shock = worlds(seeds, p)
    cells = [(k, t) for k in ks for t in thetas]
    th = torch.tensor([1.0] * len(cells) + [t for _, t in cells], dtype=DTYPE)
    kk = torch.tensor([k for k, _ in cells] * 2, dtype=DTYPE)
    mu, *_ = simulate(th, kk, z, shock, p)
    n = len(cells)
    wins = (mu[:n] > mu[n:]).sum(dim=1)
    return {cell: int(w) for cell, w in zip(cells, wins)}


def report(seeds: Sequence[int] = range(1, 101)) -> str:
    seeds = list(seeds)
    main = paired_run("Main (k = 0.2, theta_B = 0.5)", PREREGISTERED, seeds)
    null = paired_run("Null control (k = 0)", replace(PREREGISTERED, k=0.0), seeds)
    strict = paired_run("Strict null (k = 0, clearing independent of maturity) - exploratory",
                        replace(PREREGISTERED, k=0.0, clear_by_maturity=False), seeds)
    sw = sweep(seeds)
    rows = ["# Stage-skipping experiment: PyTorch replication\n",
            f"Model, parameters and decision rule as pre-registered (docs/prereg_stage_skipping.md). "
            f"{len(seeds)} seeds, fresh random worlds from PyTorch's generator, so the counts are a "
            "replication, not a copy, of the Rust run.\n",
            "| Run | Verdict | A identity higher | B identity higher | B residue higher | A collapsed | B collapsed |",
            "| --- | --- | --- | --- | --- | --- | --- |"]
    for r in (main, null, strict):
        rows.append(f"| {r.label} | {r.verdict} | {r.a_higher} | {r.b_higher} | {r.b_residue_higher} | "
                    f"{r.a_collapsed} | {r.b_collapsed} |")
    m = main.means
    rows += ["", f"Main run means: mu_A(T) = {m['mu_A']:.3f}, mu_B(T) = {m['mu_B']:.3f}; mean residue "
             f"A = {m['residue_A']:.3f}, B = {m['residue_B']:.3f}; transitions A = {m['transitions_A']:.1f}, "
             f"B = {m['transitions_B']:.1f}.", "",
             "Rust run for comparison (docs/results_stage_skipping.md): Main Supported 100/0/100, A collapsed 0, "
             "B collapsed 68; Null Falsified 0/100/100.", "",
             "## Sweep (exploratory): seeds out of 100 where A ends higher", "",
             "| k \\ theta_B | " + " | ".join(str(t) for t in (0.3, 0.5, 0.7)) + " |", "| --- | --- | --- | --- |"]
    for k in (0, 0.05, 0.1, 0.2, 0.4, 0.8):
        rows.append(f"| {k} | " + " | ".join(str(sw[(k, t)]) for t in (0.3, 0.5, 0.7)) + " |")
    rows += ["", "A model result only, not evidence about people or the world."]
    return "\n".join(rows) + "\n"
