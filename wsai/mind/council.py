"""The decentralised central system (N145 to N147). Port of council.rs.

"There is a GOD (CENTRAL) who pours Himself out into vessels (decentralised)."
Thirteen centres: twelve specialised centres and the primary central. Restructuring
is initiated by the primary but voted by the specialised centres without its
influence; their vote together is the secondary central. The tertiary central, "an
algorithm nicely hardcoded", is the ledger and C, which power and supply both.
The primary has no vote and no override path (Draft 2, Part 14).

The twelve take their names from the agencies of N34.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Callable, List

from .constraint import Store
from .measure import Regime
from .proposal import Condense, Proposal, Retire, is_restructuring
from .sid import Sid, Status, Tier


class Vote(Enum):
    Yes = "yes"
    No = "no"
    Abstain = "abstain"


@dataclass
class Context:
    store: Store
    regime: Regime
    pool: int
    total: int


def parts(ctx: Context, p: Proposal) -> List[Sid]:
    k = p.kind
    if isinstance(k, Condense):
        return [ctx.store[c] for c in k.children if c in ctx.store]
    if isinstance(k, Retire):
        return [ctx.store[k.id]] if k.id in ctx.store else []
    return []


Y, N, A = Vote.Yes, Vote.No, Vote.Abstain


def _respiration(ctx, p):
    return Y if ctx.pool * 5 < ctx.total else A  # freeing capacity is welcome when the pool is low


def _immunity(ctx, p):
    # votes no if any part is already failing, so a fault is not sealed inside a higher unit
    return N if any(not s.sources for s in parts(ctx, p)) else Y


def _excretion(ctx, p):
    if not isinstance(p.kind, Retire):
        return A
    s = ctx.store.get(p.kind.id)
    dup = s is not None and any(o.id != s.id and o.text == s.text for o in ctx.store.values())
    return Y if dup else N


def _reproduction(ctx, p):
    if not isinstance(p.kind, Condense):
        return A
    top = max((s.level for s in parts(ctx, p)), default=0)
    return Y if p.kind.new.level == top + 1 and len(p.kind.children) >= 2 else N


def _musculoskeletal(ctx, p):
    if not isinstance(p.kind, Condense):
        return A
    return Y if len(p.kind.children) <= 7 else N


def _cardiovascular(ctx, p):
    return Y if any(s.links for s in parts(ctx, p)) else N


def _nervous(ctx, p):
    ps = parts(ctx, p)
    ids = {s.id for s in ps}
    inner = sum(sum(1 for l in s.links if l in ids) for s in ps) // 2
    return Y if len(ps) >= 2 and inner + 1 >= len(ps) else N


def _endocrine(ctx, p):
    # a crossing before the threshold is premature
    premature = is_restructuring(p.kind) and ctx.regime != Regime.Limnion and ctx.pool * 5 >= ctx.total
    return N if premature else Y


def _instincts(ctx, p):
    ps = parts(ctx, p)
    held = any(s.status == Status.Held for s in ps)
    ai = any(s.best_tier() == Tier.AiGenerated for s in ps)
    return N if held and ai else A


def _balance(ctx, p):
    level0 = max(1, sum(1 for s in ctx.store.values() if s.level == 0))
    return N if len(parts(ctx, p)) * 2 > level0 else Y


def _emotions(ctx, p):
    ps = parts(ctx, p)
    return Y if ps and all(len(s.links) >= 2 for s in ps) else A


@dataclass
class Centre:
    name: str
    role: str
    judge: Callable[[Context, Proposal], Vote]
    record: List[int] = field(default_factory=lambda: [0, 0, 0, 0])  # yes, no, abstain, sided with outcome


def twelve() -> List[Centre]:
    return [
        Centre("digestion", "takes in the corpus", lambda c, p: A),
        Centre("respiration", "keeps the energy cycle", _respiration),
        Centre("immunity", "guards C", _immunity),
        Centre("excretion", "lets go of what is spent", _excretion),
        Centre("reproduction", "forms new origins", _reproduction),
        Centre("musculoskeletal", "holds the structure", _musculoskeletal),
        Centre("cardiovascular", "keeps everything joined to the core", _cardiovascular),
        Centre("nervous", "relates and signals", _nervous),
        Centre("endocrine", "times the crossing", _endocrine),
        Centre("instincts", "keeps faith ground apart from machine text", _instincts),
        Centre("balance", "keeps any one change in proportion", _balance),
        Centre("emotions", "weighs the depth of relationship (Love, NNN)", _emotions),
    ]


@dataclass(frozen=True)
class Decision:
    passed: bool
    yes: int
    no: int
    abstain: int


class Council:
    """The secondary central: the twelve vote; the primary takes no part."""

    def __init__(self, quorum: int = 5):
        self.centres = twelve()
        self.quorum = quorum

    def vote(self, ctx: Context, p: Proposal) -> Decision:
        votes = [c.judge(ctx, p) for c in self.centres]
        yes, no = votes.count(Y), votes.count(N)
        abstain = len(votes) - yes - no
        passed = yes + no >= self.quorum and yes > no
        for c, v in zip(self.centres, votes):
            c.record[{Y: 0, N: 1, A: 2}[v]] += 1
            if (v == Y and passed) or (v == N and not passed):
                c.record[3] += 1
        return Decision(passed, yes, no, abstain)
