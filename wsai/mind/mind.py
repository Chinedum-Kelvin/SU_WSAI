"""The mind and its SID Generator (the Cycle). Port of mind.rs, plus one optional hook.

Each cycle: read the regime -> the specialised centres propose (take in, relate) ->
at the threshold the primary proposes condensation -> every proposal is checked
against C -> restructuring goes to the council -> energy is drawn -> commit, or
cessation (the proposal's information returns to the inbox for the owner, its
energy to the pool) -> mu is measured.

New in v0.3 (off by default): `link_suggester`. A trained model (wsai.learn) may
suggest relations to the nervous centre. Suggestions are only proposals: they pass
C like any other, and with the hook off the mind behaves exactly as the Rust v0.2.0.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
from typing import Callable, Dict, List, Optional, Sequence, Tuple

from . import constraint
from .council import Context, Council
from .ledger import Ledger
from .measure import Mu, Reading, Regime, measure, read
from .proposal import (OWNER, PRIMARY, AddSid, Condense, Kind, Link, Name, Proposal, Retire, SetStatus,
                       is_restructuring)
from .sid import Sid, Status

HOLD_SID = 2
HOLD_PART = 1
CHECK = 1
LINK = 1
CONDENSE = 3

COMMITTED = "Committed"
DEFERRED = "Deferred"


@dataclass(frozen=True)
class Outcome:
    """Committed; Ceased (rejected by C or the council, reason kept); or Deferred (no energy yet)."""

    kind: str
    why: str = ""

    @property
    def ceased(self) -> bool:
        return self.kind == "Ceased"

    def __str__(self) -> str:
        return f"Ceased({self.why})" if self.ceased else self.kind


Committed = Outcome(COMMITTED)
Deferred = Outcome(DEFERRED)


def Ceased(why: str) -> Outcome:
    return Outcome("Ceased", why)


@dataclass(frozen=True)
class OwnerAction:
    """name / link / admit / release, given by the owner at the threshold."""

    verb: str
    args: Tuple[str, ...]

    def __str__(self) -> str:
        return f"{self.verb} " + " ".join(self.args)

    @staticmethod
    def parse_all(tsv: str) -> List["OwnerAction"]:
        out = []
        arity = {"name": 3, "link": 3, "admit": 2, "release": 2}
        for i, line in enumerate(tsv.splitlines(), start=1):
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            f = [x.strip() for x in line.split("\t")]
            if arity.get(f[0]) != len(f):
                raise ValueError(f"line {i}: expected name/link/admit/release")
            out.append(OwnerAction(f[0], tuple(f[1:])))
        return out


@dataclass
class Settings:
    total_energy: int = 64
    erase_cost: int = 2
    ingest_per_cycle: int = 6
    links_per_cycle: int = 14
    condensations_per_cycle: int = 3
    # Energy kept back for crossings. Ordinary intake may not spend below it; condensation may.
    # In the Whole Self it is set from the body's energy_min, so both layers share one threshold.
    reserve: int = 0


@dataclass(frozen=True)
class Crossing:
    id: str
    parts: int
    yes: int
    no: int
    abstain: int

    def agreement(self) -> float:
        """Share of decided votes that agreed. A crossing by the owner needs no vote: 1.0."""
        return 1.0 if self.yes + self.no == 0 else self.yes / (self.yes + self.no)


@dataclass
class CycleReport:
    cycle: int
    regime: Regime
    committed: List[str]
    ceased: List[str]
    deferred: int
    mu: Mu
    pool: int
    warnings: List[str]
    crossings: List[Crossing]
    votes_yes: int
    votes_no: int


LinkSuggester = Callable[[Dict[str, Sid]], Sequence[Tuple[str, str, float]]]


class Mind:
    def __init__(self, settings: Optional[Settings] = None):
        self.settings = settings or Settings()
        self.store: Dict[str, Sid] = {}
        self.invariants = constraint.standard()
        self.ledger = Ledger(self.settings.total_energy, self.settings.erase_cost)
        self.council = Council()
        self.queue: deque[Sid] = deque()
        self.inbox: List[Tuple[Proposal, str]] = []  # ceased proposals, kept for the owner
        self.history: List[Mu] = []
        self.regime = Regime.Limexvarion
        self.cycle_no = 0
        self.held_at_threshold = 0
        self.link_suggester: Optional[LinkSuggester] = None
        self._next_group = 1
        self._last_vote: Optional[Tuple[int, int, int]] = None
        self._votes = [0, 0]

    # ---------- the one door ----------

    def sorted_store(self) -> List[Sid]:
        return [self.store[k] for k in sorted(self.store)]

    @staticmethod
    def account(i: str) -> str:
        return f"sid:{i}"

    def cost(self, k: Kind) -> int:
        if isinstance(k, AddSid):
            return HOLD_SID
        if isinstance(k, Condense):
            return HOLD_SID + CONDENSE
        if isinstance(k, Link):
            # a relationship is an exchange between the two parties (Love, NNN, N51): it draws nothing
            return 0
        if isinstance(k, (SetStatus, Name)):
            return LINK
        return self.ledger.erase_cost  # Retire

    def submit(self, p: Proposal) -> Outcome:
        """Every change passes through C, the council and the ledger."""
        self.ledger.spend("check", min(CHECK, self.ledger.pool()))  # checking costs too; heat returns at once
        for inv in self.invariants:
            why = inv.check(self.store, p)
            if why is not None:
                why = f"{inv.name}: {why}"
                self.inbox.append((p, why))
                return Ceased(why)
        available, k = self.ledger.pool(), p.kind
        if isinstance(k, Condense):
            freed = len(k.children) * (HOLD_SID - HOLD_PART)
            affordable = available + freed >= max(CONDENSE, HOLD_SID)
        elif isinstance(k, AddSid) and p.by == OWNER:
            affordable = self.cost(k) <= available  # the owner may commit the reserve
        elif isinstance(k, AddSid):
            affordable = self.cost(k) + self.settings.reserve <= available
        else:
            affordable = self.cost(k) <= available
        if not affordable:
            return Deferred
        if is_restructuring(k) and p.by != OWNER:
            if p.by != PRIMARY:
                why = "restructuring is initiated by the primary or the owner"
                self.inbox.append((p, why))
                return Ceased(why)
            ctx = Context(self.store, self.regime, self.ledger.pool(), self.ledger.total())
            d = self.council.vote(ctx, p)
            self._votes[0] += d.yes
            self._votes[1] += d.no
            self._last_vote = (d.yes, d.no, d.abstain)
            if not d.passed:
                why = f"council: {d.yes} yes, {d.no} no, {d.abstain} abstain"
                self.inbox.append((p, why))
                return Ceased(why)
        self._commit(p)
        return Committed

    def _commit(self, p: Proposal) -> None:
        k, L = p.kind, self.ledger
        if isinstance(k, AddSid):
            L.draw(self.account(k.sid.id), HOLD_SID)
            self.store[k.sid.id] = k.sid
        elif isinstance(k, Link):
            acc = self.account(k.a)  # the exchange: one unit passes and returns; the total is untouched
            if L.release_amount(acc, LINK) == LINK:
                L.draw(acc, LINK)
            if k.a in self.store:
                self.store[k.a].links.add(k.b)
            if k.b in self.store:
                self.store[k.b].links.add(k.a)
        elif isinstance(k, Name):
            L.spend("name", LINK)
            self.store[k.id].term = k.term
        elif isinstance(k, SetStatus):
            L.spend("status", LINK)
            self.store[k.id].status = k.status
        elif isinstance(k, Condense):
            for c in k.children:  # parts are cheaper to hold inside a higher unit: capacity is freed
                L.release_amount(self.account(c), HOLD_SID - HOLD_PART)
            L.spend("condense", CONDENSE)
            L.draw(self.account(k.new.id), HOLD_SID)
            k.new.children = list(k.children)
            self.store[k.new.id] = k.new
        elif isinstance(k, Retire):
            L.release(self.account(k.id))
            L.spend("erase", min(L.erase_cost, L.pool()))
            s = self.store.pop(k.id, None)
            if s is not None:
                for o in self.store.values():
                    o.links.discard(s.id)
                # its information returns to the totality: kept in the inbox for the owner
                self.inbox.append((Proposal(OWNER, AddSid(s), "retired; kept for the owner"), "ceased"))

    # ---------- the owner ----------

    def owner(self, a: OwnerAction) -> Outcome:
        """The owner's commitment at the threshold (burden stage 3). Every action still passes C."""
        if a.verb == "name":
            k: Kind = Name(a.args[0], a.args[1])
        elif a.verb == "link":
            k = Link(a.args[0], a.args[1])
        elif a.verb == "release":
            k = Retire(a.args[0])
        elif a.verb == "admit":
            i = next((n for n, s in enumerate(self.queue) if s.id == a.args[0]), None)
            if i is None:
                return Ceased(f"{a.args[0]} is not waiting")
            s = self.queue[i]
            del self.queue[i]
            out = self.submit(Proposal(OWNER, AddSid(s), "admitted by the owner"))
            if out == Deferred:
                self.queue.insert(i, s)
            return out
        else:
            return Ceased(f"unknown owner action {a.verb}")
        return self.submit(Proposal(OWNER, k, "the owner's commitment"))

    def plant_core(self, sid: Sid) -> Outcome:
        """The owner places the core (the True Name) directly. C still applies."""
        return self.submit(Proposal(OWNER, AddSid(sid), "core"))

    # ---------- proposals from the centres ----------

    def _digestion(self) -> List[Proposal]:
        n = min(self.settings.ingest_per_cycle, len(self.queue))
        return [Proposal("digestion", AddSid(self.queue.popleft()), "taken in from the corpus") for _ in range(n)]

    def _nervous(self) -> List[Proposal]:
        """Relate SIDs that share a source page or name each other (and, if enabled, learned relatedness)."""
        ids = self.sorted_store()
        out: List[Proposal] = []
        limit = self.settings.links_per_cycle
        for i, a in enumerate(ids):
            for b in ids[i + 1:]:
                if b.id in a.links or b.id in a.children or a.id in b.children:
                    continue
                shared = bool(set(a.refs()) & set(b.refs()))
                named = mentions(a, b) or mentions(b, a)
                if shared or named:
                    why = "share a source page" if shared else "one names the other"
                    out.append(Proposal("nervous", Link(a.id, b.id), why))
                if len(out) >= limit:
                    return out
        if self.link_suggester is not None:
            proposed = {(p.kind.a, p.kind.b) for p in out}
            for a, b, score in self.link_suggester(self.store):
                if len(out) >= limit:
                    break
                a, b = sorted((a, b))
                if (a, b) in proposed or a not in self.store or b not in self.store:
                    continue
                sa, sb = self.store[a], self.store[b]
                if b in sa.links or b in sa.children or a in sb.children:
                    continue
                out.append(Proposal("nervous", Link(a, b), f"learned relatedness {score:.2f}"))
                proposed.add((a, b))
        return out

    def _primary(self) -> List[Proposal]:
        """At the threshold the primary proposes condensation: related SIDs on one level, not yet
        part of anything, gathered round the one with the most relations."""
        pool, total, reserve = self.ledger.pool(), self.ledger.total(), self.settings.reserve
        low_pool = pool <= reserve + HOLD_SID or pool * 5 < total
        if self.regime != Regime.Limnion and not low_pool:
            return []
        parented = {c for s in self.store.values() for c in s.children}
        free = [s for s in self.sorted_store() if s.id not in parented]
        free_by_id = {s.id: s for s in free}
        seeds = sorted(free, key=lambda s: -len(s.links))  # stable, like Rust's sort_by_key
        used: set[str] = set()
        out: List[Proposal] = []
        for seed in seeds:
            if len(out) >= self.settings.condensations_per_cycle:
                break
            if seed.id in used:
                continue
            group = [seed]
            for l in seed.sorted_links():
                if len(group) >= 6:
                    break
                n = free_by_id.get(l)
                if n is not None and n.level == seed.level and n.id not in used:
                    group.append(n)
            if len(group) < 3:
                continue
            used.update(g.id for g in group)
            level = seed.level + 1
            gid = f"G{level}-{self._next_group}"
            self._next_group += 1
            terms = " · ".join(s.term for s in group)
            # never invent: the higher SID quotes its parts and waits for the owner to name it
            text = " | ".join(f"{s.term}: {s.text}" for s in group)
            new = Sid.new(gid, f"Unnamed group: {terms}", text, Status.Open, False, [])
            new.sources = {r for s in group for r in s.sources}
            new.level = level
            out.append(Proposal(PRIMARY, Condense(new, [s.id for s in group]), "growth has stalled at the limit"))
        return out

    # ---------- one turn of the Cycle ----------

    def cycle(self) -> CycleReport:
        self.cycle_no += 1
        committed, ceased, warnings, crossings = [], [], [], []
        deferred = 0
        self._votes = [0, 0]

        proposals = self._primary()
        proposals += self._digestion()
        proposals += self._nervous()

        for p in proposals:
            label = f"{p.kind.label()} ({p.by})"
            back = p.kind.sid if isinstance(p.kind, AddSid) else None
            crossing = (p.kind.new.id, len(p.kind.children)) if isinstance(p.kind, Condense) else None
            by_owner = p.by == OWNER
            self._last_vote = None
            out = self.submit(p)
            if out == Committed:
                if crossing:
                    y, n, a = (0, 0, 0) if by_owner else (self._last_vote or (0, 0, 0))
                    crossings.append(Crossing(crossing[0], crossing[1], y, n, a))
                committed.append(label)
            elif out == Deferred:
                deferred += 1
                if back is not None:
                    self.queue.appendleft(back)
            else:
                ceased.append(f"{label}: {out.why}")

        m = measure(self.store, self.invariants)
        self.history.append(m)
        r: Reading = read(self.history, deferred > 0 and len(self.queue) > 0)
        if r.fell:
            warnings.append("mu fell: either the measure is wrong or the mind is heading toward cessation")
        crossed = any(c.startswith("condense") for c in committed)
        if r.regime == Regime.Limnion and not crossed:
            self.held_at_threshold += 1
        else:
            self.held_at_threshold = 0
        if self.held_at_threshold == 3:
            warnings.append(
                f"held at the threshold for {self.held_at_threshold} cycles with no crossing the mind can make "
                "alone: the owner's commitment is needed (name the waiting groups, relate isolated SIDs, or "
                "release what is spent)"
            )
        self.regime = r.regime
        self.ledger.check()
        return CycleReport(self.cycle_no, r.regime, committed, ceased, deferred, m, self.ledger.pool(),
                           warnings, crossings, self._votes[0], self._votes[1])


def mentions(a: Sid, b: Sid) -> bool:
    t = b.term.strip()
    return len(t) >= 3 and t.lower() in a.text.lower()


def boot(tsv: str, settings: Optional[Settings] = None) -> Mind:
    """Core and Held SIDs are planted by the owner; everything else waits for digestion."""
    from .sid import SeedError, parse_corpus

    k = Mind(settings)
    for s in parse_corpus(tsv):
        if s.core or s.status == Status.Held:
            out = k.plant_core(s)
            if out.ceased:
                raise SeedError(0, f"core {s.id} refused: {out.why}")
        else:
            k.queue.append(s)
    return k
