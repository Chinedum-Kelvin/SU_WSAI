"""The three-central intelligence system (N145, N146, N147), in PyTorch.

Port of WSAI 2's `centrals` crate. The governance rules are unchanged (see
docs/three_central_design.md); what changes is the learning:

- A centre's method is an `nn.Module`, not two hand-updated floats. `Method(hidden=0)`
  is exactly the Rust `y = a*x + b`; `Method(hidden=16)` adds a small residual network,
  so a centre can learn a step that is not a straight line (the Rust version cannot).
- Gradients come from autograd. The update is still plain SGD scaled by the energy the
  3rd central supplied, so "a centre learns only when it is given energy" (rule 1) holds.
- Episodes can carry a batch of inputs (`Config.batch`); batch 1 matches the Rust version.

The 3rd central stays "an algorithm nicely hardcoded": plain arithmetic, no learning.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field, replace
from typing import Dict, List, Optional, Tuple

import torch
from torch import nn

DTYPE = torch.float64


@dataclass
class Config:
    n_steps: int = 12
    conscious_capacity: int = 12
    learning_rate: float = 0.05
    energy_budget: float = 12.0  # energy the 3rd central can hand out per episode
    learn_cost: float = 1.0  # energy a centre needs to learn fully from one step
    cohesion_smoothing: float = 0.9
    cohesion_scale: float = 0.5
    vote_margin_spread: float = 0.4
    audit_ratio: float = 2.0
    audit_min_error: float = 0.01
    vote_window: int = 20
    # new in the PyTorch version
    hidden: int = 0  # 0: linear method (as in Rust); >0: residual network of that width
    task: str = "linear"  # "linear" (as in Rust) or "nonlinear"
    batch: int = 1  # inputs per episode


class Method(nn.Module):
    """A centre's way of doing a step. Starts as the identity (Rust's BLANK: a = 1, b = 0)."""

    def __init__(self, hidden: int = 0):
        super().__init__()
        self.lin = nn.Linear(1, 1).to(DTYPE)
        self.res: Optional[nn.Sequential] = None
        if hidden > 0:
            self.res = nn.Sequential(nn.Linear(1, hidden), nn.Tanh(), nn.Linear(hidden, 1)).to(DTYPE)
        self.reset_blank()

    @torch.no_grad()
    def reset_blank(self, a: float = 1.0, b: float = 0.0) -> None:
        self.lin.weight.fill_(a)
        self.lin.bias.fill_(b)
        if self.res is not None:
            self.res[2].weight.zero_()
            self.res[2].bias.zero_()

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        y = self.lin(x[:, None])[:, 0]
        if self.res is not None:
            y = y + self.res(x[:, None])[:, 0]
        return y

    def snapshot(self) -> bytes:
        return nn.utils.parameters_to_vector(self.parameters()).detach().numpy().tobytes()

    @torch.no_grad()
    def load(self, snap: bytes) -> None:
        v = torch.frombuffer(bytearray(snap), dtype=DTYPE)
        nn.utils.vector_to_parameters(v, self.parameters())

    def vector(self) -> torch.Tensor:
        return nn.utils.parameters_to_vector(self.parameters()).detach().clone()

    def ab(self) -> Tuple[float, float]:
        return self.lin.weight.detach().item(), self.lin.bias.detach().item()


@dataclass(frozen=True)
class Truth:
    """The hidden rule of one step of the toy task."""

    a: float
    b: float
    wiggle: float = 0.0  # nonlinear part: wiggle * sin(3x)

    def apply(self, x: torch.Tensor) -> torch.Tensor:
        y = self.a * x + self.b
        return y + self.wiggle * torch.sin(3.0 * x) if self.wiggle else y


@dataclass(frozen=True)
class Record:
    """'Each centre (including the central) keeps a record of its method' (N145)."""

    episode: int
    centre: int
    step: int
    error: float
    method: bytes = field(repr=False)


class Centre:
    """A specialised centre. All start identical; they become specialists by practice (N146)."""

    def __init__(self, id: int, step: int, hidden: int):
        self.id, self.step, self.hidden = id, step, hidden
        self.methods: Dict[int, Method] = {}
        self._dead_space: Dict[int, Record] = {}  # best record per step from others (N145)
        self._hibernated = 0
        self.recent_error = 0.0
        self.contribution = 0  # N147: contribution
        self.capacity = 1.0  # N147: capacity
        self.complexity = 1  # N147: complexity (distinct steps held)

    def method_for(self, step: int) -> Method:
        if step not in self.methods:
            self.methods[step] = Method(self.hidden)
        return self.methods[step]

    def knows(self, step: int) -> bool:
        return step in self.methods

    def learn(self, x: torch.Tensor, target: torch.Tensor, lr: float, energy_fraction: float) -> Tuple[torch.Tensor, float]:
        """Run the step and learn from its own error, in proportion to the energy given."""
        m = self.method_for(self.step)
        y = m(x)
        err = y - target
        loss = 0.5 * (err ** 2).mean()
        grads = torch.autograd.grad(loss, list(m.parameters()))
        rate = lr * min(max(energy_fraction, 0.0), 1.0)
        with torch.no_grad():
            for p, g in zip(m.parameters(), grads):
                p -= rate * g
        e = float(err.detach().mean())
        self.recent_error = 0.9 * self.recent_error + 0.1 * abs(e)
        self.contribution += 1
        return y.detach(), e

    def receive(self, r: Record) -> None:
        if r.centre == self.id:
            return
        self._hibernated += 1
        best = self._dead_space.get(r.step)
        if best is None or abs(r.error) < abs(best.error):
            self._dead_space[r.step] = r

    def recall(self, step: int) -> Optional[Record]:
        """Call a hibernated secret back into use: the best method anyone recorded for this step."""
        return self._dead_space.get(step)

    def hibernated_len(self) -> int:
        return self._hibernated


@dataclass(frozen=True)
class Swap:
    """The only restructuring: exchange the centres that hold two steps."""

    step_a: int
    step_b: int


@dataclass
class Disclosure:
    proposal: Swap
    records: List[Record]
    reasoning: List[Tuple[str, float]]


@dataclass(frozen=True)
class VoteResult:
    yes: int
    no: int
    passed: bool


REFUSED_INCOMPLETE = "RefusedIncompleteDisclosure"
REFUSED_UNFOUNDED = "RefusedUnfoundedDisclosure"
REFUSED_INVALID = "RefusedInvalid"


def _mean_err(records, centre, step=None) -> float:
    v = [abs(r.error) for r in records if r.centre == centre and (step is None or r.step == step)]
    return sum(v) / len(v) if v else math.nan


def _recent_err(records, centre, step, window) -> Optional[float]:
    v = []
    for r in reversed(records):
        if r.centre == centre and r.step == step:
            v.append(abs(r.error))
            if len(v) == window:
                break
    return sum(v) / len(v) if v else None


class Primary:
    """The 1st central: presents, administers, audits, and is aware (N145, N147)."""

    def __init__(self, capacity: int):
        self.correction = 0.0
        self.catalogue: List[Record] = []  # every record, long-term
        self._catalogue_set: set = set()
        self.conscious: List[Record] = []  # short-term
        self.capacity = capacity

    def present(self, out: torch.Tensor) -> torch.Tensor:
        return out + self.correction  # "presents (fine tunes, improves) it as its output"

    def learn(self, error: float, lr: float, energy_fraction: float) -> None:
        self.correction -= lr * min(max(energy_fraction, 0.0), 1.0) * error

    def remember(self, r: Record) -> None:
        self.catalogue.append(r)
        self._catalogue_set.add(r)
        self.conscious.append(r)
        if len(self.conscious) > self.capacity:
            self.conscious.pop(0)

    def knows_record(self, r: Record) -> bool:
        return r in self._catalogue_set

    def audit(self, centres: List[Centre], cfg: Config) -> Optional[Swap]:
        worst = max(centres, key=lambda c: c.recent_error)
        best = min(centres, key=lambda c: c.recent_error)
        if (worst.id != best.id and worst.recent_error > cfg.audit_min_error
                and worst.recent_error > cfg.audit_ratio * max(best.recent_error, 1e-9)):
            return Swap(worst.step, best.step)
        return None

    def disclose(self, p: Swap, assignments: List[int]) -> Disclosure:
        """Everything that touches the proposal: every record about its steps or their centres."""
        ca, cb = assignments[p.step_a], assignments[p.step_b]
        recs = [r for r in self.catalogue if r.step in (p.step_a, p.step_b) or r.centre in (ca, cb)]
        reasoning = [
            (f"mean |error| of centre {ca} on step {p.step_a}", _mean_err(recs, ca, p.step_a)),
            (f"mean |error| of centre {cb} on step {p.step_b}", _mean_err(recs, cb, p.step_b)),
        ]
        return Disclosure(p, recs, reasoning)


class Secondary:
    """The 2nd central: all specialised centres acting as one; the vote and the mother (N146, N147)."""

    @staticmethod
    def weights(centres: List[Centre]) -> List[float]:
        raw = [max(c.contribution, 1) * c.capacity * c.complexity for c in centres]
        t = sum(raw)
        return [w / t for w in raw]

    def vote(self, centres: List[Centre], d: Disclosure, assignments: List[int], cfg: Config) -> VoteResult:
        """Majority of the specialised centres, judged on the disclosure only. The 1st central has no ballot."""
        p, w = d.proposal, cfg.vote_window
        ca, cb = assignments[p.step_a], assignments[p.step_b]
        now = (_recent_err(d.records, ca, p.step_a, w) or 0.0) + (_recent_err(d.records, cb, p.step_b, w) or 0.0)

        def est(c, s):
            v = _recent_err(d.records, c, s, w)
            if v is not None:
                return v
            return min((abs(r.error) for r in d.records if r.step == s and r.centre != c), default=math.inf)

        after = est(ca, p.step_b) + est(cb, p.step_a)
        yes = 0
        for c in centres:
            # "all identical but with varying perspectives" (N145): each asks a different margin
            h = (((c.id * 0x9E3779B97F4A7C15) & ((1 << 64) - 1)) >> 11) / float(1 << 53)
            if now > after * (1.0 + cfg.vote_margin_spread * (h - 0.5)):
                yes += 1
        return VoteResult(yes, len(centres) - yes, yes * 2 > len(centres))

    def nurture(self, centres: List[Centre], target: int, step: int) -> Method:
        """The mother role: seed from the target's own hibernated secret, or the weighted peer framework."""
        m = Method(centres[target].hidden)
        r = centres[target].recall(step)
        if r is not None:
            m.load(r.method)
            return m
        acc, tw = None, 0.0
        for c, wi in zip(centres, self.weights(centres)):
            if c.id != target and c.knows(step):
                v = c.methods[step].vector() * wi
                acc = v if acc is None else acc + v
                tw += wi
        if acc is not None and tw > 0:
            with torch.no_grad():
                nn.utils.vector_to_parameters(acc / tw, m.parameters())
        return m


@dataclass(frozen=True)
class Supply:
    primary: float
    secondary: float
    held_back: float


class Tertiary:
    """The 3rd central: 'not an artificial intelligence … an algorithm nicely hardcoded' (N147)."""

    def __init__(self):
        self.cohesion = 0.5

    def observe(self, specialists_output: float, presented: float, cfg: Config) -> None:
        c = math.exp(-abs(presented - specialists_output) / cfg.cohesion_scale)
        self.cohesion = cfg.cohesion_smoothing * self.cohesion + (1 - cfg.cohesion_smoothing) * c

    def supply(self, budget: float, demand_primary: float, demand_secondary: float) -> Supply:
        """Total = budget x cohesion, split by demand; the rest is held back."""
        total = budget * self.cohesion
        d = demand_primary + demand_secondary
        primary = total * demand_primary / d if d > 0 else 0.0
        return Supply(primary, total - primary, budget - total)


@dataclass(frozen=True)
class EpisodeReport:
    episode: int
    used_central: bool
    error: float  # mean signed error of the output (batch 1: the Rust value)
    cohesion: float
    supply: Supply
    mae: float = 0.0  # mean absolute error over the batch (signed errors can cancel in a batch)


class Realm:
    """The whole system: centres, the three centrals, and the structure (who holds which step)."""

    def __init__(self, cfg: Optional[Config] = None, seed: int = 0):
        self.cfg = cfg = cfg or Config()
        assert cfg.n_steps >= 2, "a realm needs at least two steps"
        self.gen = torch.Generator().manual_seed(seed)
        u = lambda lo, hi: lo + (hi - lo) * float(torch.rand((), generator=self.gen, dtype=DTYPE))
        wig = 0.3 if cfg.task == "nonlinear" else 0.0
        self.truth = [Truth(u(0.8, 1.2), u(-0.2, 0.2), wig) for _ in range(cfg.n_steps)]
        self.centres = [Centre(i, i, cfg.hidden) for i in range(cfg.n_steps)]
        self.assignments = list(range(cfg.n_steps))
        self.primary = Primary(cfg.conscious_capacity)
        self.secondary = Secondary()
        self.tertiary = Tertiary()
        self.episode_no = 0

    def episode(self, needs_central: bool = True) -> EpisodeReport:
        """One task through the steps. Without the central it ends at the last specialised step (N146)."""
        self.episode_no += 1
        cfg, n = self.cfg, self.cfg.n_steps
        supply = self.tertiary.supply(cfg.energy_budget, 1.0 if needs_central else 0.0, float(n))
        centre_fraction = supply.secondary / n / cfg.learn_cost
        x = torch.rand(cfg.batch, generator=self.gen, dtype=DTYPE) * 2 - 1
        inp, true_z = x, x
        records = []
        for step in range(n):
            ci, truth = self.assignments[step], self.truth[step]
            c = self.centres[ci]
            y, err = c.learn(inp, truth.apply(inp), cfg.learning_rate, centre_fraction)
            records.append(Record(self.episode_no, ci, step, err, c.methods[step].snapshot()))
            true_z = truth.apply(true_z)
            inp = y
        out = inp
        if needs_central:
            presented = self.primary.present(out)
            diff = presented - true_z
            error = float(diff.mean())
            self.primary.learn(error, cfg.learning_rate, supply.primary / cfg.learn_cost)
            self.tertiary.observe(float(out.mean()), float(presented.mean()), cfg)
        else:
            diff = out - true_z
            error = float(diff.mean())
        for r in records:  # business secrets: every record to every centre and to the central
            for c in self.centres:
                c.receive(r)
            self.primary.remember(r)
        return EpisodeReport(self.episode_no, needs_central, error, self.tertiary.cohesion, supply,
                             float(diff.abs().mean()))

    def audit(self) -> Optional[Swap]:
        return self.primary.audit(self.centres, self.cfg)

    def disclose(self, p: Swap) -> Disclosure:
        return self.primary.disclose(p, self.assignments)

    def restructure(self, d: Disclosure):
        """Refused unless the disclosure is complete and founded; then voted; applied on a strict majority."""
        p, n = d.proposal, self.cfg.n_steps
        if p.step_a == p.step_b or not (0 <= p.step_a < n and 0 <= p.step_b < n):
            return REFUSED_INVALID
        given = set(d.records)
        if any(r not in given for r in self.primary.disclose(p, self.assignments).records):
            return REFUSED_INCOMPLETE
        if any(not self.primary.knows_record(r) for r in d.records):
            return REFUSED_UNFOUNDED
        result = self.secondary.vote(self.centres, d, self.assignments, self.cfg)
        if result.passed:
            ca, cb = self.assignments[p.step_a], self.assignments[p.step_b]
            self.assignments[p.step_a], self.assignments[p.step_b] = cb, ca
            for c, s in ((ca, p.step_b), (cb, p.step_a)):
                centre = self.centres[c]
                if not centre.knows(s):
                    centre.methods[s] = self.secondary.nurture(self.centres, c, s)
                    centre.complexity += 1
                centre.step = s
                centre.recent_error = 0.0
        return result

    def restructure_from_audit(self):
        p = self.audit()
        return None if p is None else self.restructure(self.disclose(p))

    def impair(self, centre: int, a: float, b: float) -> None:
        """For tests and experiments: make one centre bad at its step."""
        c = self.centres[centre]
        c.method_for(c.step).reset_blank(a, b)


class CentralsAgency:
    """Joins a realm to the kernel through the kernel's Agency protocol (port of agency_adapter.rs).

    Each kernel tick runs one episode. Informational moves toward the realm's cohesion;
    Energetic toward the share of the budget the 3rd central supplied. Deltas are bounded
    so the doctrine guard always accepts them.
    """

    def __init__(self, seed: int, cfg: Optional[Config] = None):
        from ..kernel import FieldDelta, FieldTarget  # local import keeps the kernel free of torch

        self._FieldDelta, self._FT = FieldDelta, FieldTarget
        self._seed = seed
        self.realm = Realm(cfg, seed)
        self.rate, self.central_every, self.audit_every = 0.2, 1, 50

    def id(self) -> str:
        return "three_centrals"

    def seed(self) -> int:
        return self._seed

    def step(self, tick, locality, fields):
        needs_central = self.central_every > 0 and tick % self.central_every == 0
        rep = self.realm.episode(needs_central)
        if self.audit_every > 0 and tick % self.audit_every == 0:
            self.realm.restructure_from_audit()
        supplied = (rep.supply.primary + rep.supply.secondary) / self.realm.cfg.energy_budget
        rate = min(max(self.rate, 0.0), 1.0)
        out = []
        for name, values in fields:
            target = {self._FT.Informational: rep.cohesion, self._FT.Energetic: supplied}.get(name)
            if target is not None:
                out.append(self._FieldDelta(name, [rate * (target - v) for v in values]))
        return out
