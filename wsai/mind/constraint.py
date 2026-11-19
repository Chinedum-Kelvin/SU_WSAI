"""C: the invariant governing property (the Coherent Constraint System). Port of constraint.rs.

C is not an ingredient but a rule kept through every change, at two levels. The
universal level is these six invariants, which every proposal must keep. The
per-entity level is the True Name: the core SIDs, which may never change or be removed.
Each check returns None when it holds, or the reason it fails.
"""

from __future__ import annotations

from typing import Dict, List, Optional

from .proposal import OWNER, AddSid, Condense, Name, Proposal, Retire, SetStatus
from .sid import Sid, Status, Tier

Store = Dict[str, Sid]


class Invariant:
    name = ""

    def check(self, store: Store, p: Proposal) -> Optional[str]:
        return None

    def holds_for(self, sid: Sid, store: Store) -> bool:
        return True


class Sourced(Invariant):
    """1. Never invent: every SID rests on at least one source and carries words."""

    name = "Sourced (never invent)"

    def check(self, store, p):
        k = p.kind
        sid = k.sid if isinstance(k, AddSid) else k.new if isinstance(k, Condense) else None
        if sid is None:
            return None
        if not sid.sources:
            return f"{sid.id} has no source"
        if not sid.text.strip():
            return f"{sid.id} has no words"
        return None

    def holds_for(self, sid, store):
        return bool(sid.sources) and bool(sid.text.strip())


class ScriptureFirst(Invariant):
    """2. Nothing may stand that contradicts tier 0 or a core SID."""

    name = "Scripture first"

    def check(self, store, p):
        for s in p.contradicts:
            if s.tier == Tier.Scripture:
                return f"contradicts Scripture ({s})"
        core_refs = {r for s in store.values() if s.core for r in s.refs()}
        for s in p.contradicts:
            if s.reference in core_refs:
                return f"contradicts the core ({s})"
        return None


class TrueName(Invariant):
    """3. The core is never changed, overwritten or retired."""

    name = "True Name (core kept)"

    def check(self, store, p):
        k, owner = p.kind, p.by == OWNER

        def is_core(i):
            return i in store and store[i].core

        if isinstance(k, AddSid) and k.sid.id in store:
            return f"{k.sid.id} already exists"
        if isinstance(k, Retire):
            if is_core(k.id):
                return f"{k.id} is core and cannot cease"
            if any(k.id in g.children for g in store.values()):
                return f"{k.id} is part of a higher unit and lives on in it; it cannot cease alone"
        if isinstance(k, SetStatus) and is_core(k.id) and not owner:
            return f"only the owner may change core {k.id}"
        if isinstance(k, Condense) and k.new.core and not owner:
            return "only the owner may add to the core"
        if isinstance(k, Name):
            if not owner:
                return "only the owner gives names"
            if k.id not in store:
                return f"{k.id} not found"
            if not k.term.strip():
                return "a name needs words"
        return None

    def holds_for(self, sid, store):
        # a core SID must rest on the owner's own words or on Scripture
        return not sid.core or sid.best_tier() in (Tier.Scripture, Tier.Own)


class StatusDiscipline(Invariant):
    """4. Only the owner sets Held; nothing resting only on AI text rises above Model."""

    name = "Status discipline"

    @staticmethod
    def ceiling(sid: Sid) -> Status:
        bt = sid.best_tier()
        return Status.Model if bt is None or bt == Tier.AiGenerated else Status.Test

    def check(self, store, p):
        owner, k = p.by == OWNER, p.kind
        if isinstance(k, (AddSid, Condense)):
            s = k.sid if isinstance(k, AddSid) else k.new
            if s.status == Status.Held and not owner:
                return "only the owner may mark Held"
            if not owner and s.status > self.ceiling(s):
                return f"{s.id} rests on weaker sources than {s.status}"
            return None
        if isinstance(k, SetStatus):
            sid = store.get(k.id)
            if sid is None:
                return f"{k.id} not found"
            if owner:
                return None
            if k.status == Status.Held or sid.status == Status.Held:
                return "Held is set and changed by the owner only"
            if k.status > self.ceiling(sid):
                return f"{k.id} cannot rise to {k.status} on its sources"
        return None

    def holds_for(self, sid, store):
        return sid.status == Status.Held or sid.status <= self.ceiling(sid)


class Continuity(Invariant):
    """5. Condition 11 (N19): a condensed SID keeps every source of its parts."""

    name = "Continuity (Condition 11)"

    def check(self, store, p):
        k = p.kind
        if not isinstance(k, Condense):
            return None
        if len(k.children) < 2:
            return "condensation needs at least two parts"
        for c in k.children:
            child = store.get(c)
            if child is None:
                return f"part {c} not found"
            for s in child.sorted_sources():
                if s not in k.new.sources:
                    return f"{k.new.id} would lose source {s} of {c}"
        return None

    def holds_for(self, sid, store):
        return all(c in store and store[c].sources <= sid.sources for c in sid.children)


class Completion(Invariant):
    """6. Part 5: no skipped stage; parts must already be related (linked into one group)."""

    name = "Completion (no skipped stage)"

    def check(self, store, p):
        k = p.kind
        if not isinstance(k, Condense):
            return None
        parts = [store[c] for c in k.children if c in store]
        if len(parts) != len(k.children):
            return "a part is missing"
        top = max((s.level for s in parts), default=0)
        if k.new.level != top + 1:
            return f"{k.new.id} skips a stage: level {k.new.level} over parts at {top}"
        ids, seen, stack = set(k.children), set(), [k.children[0]]
        while stack:
            x = stack.pop()
            if x in seen:
                continue
            seen.add(x)
            if x in store:
                stack.extend(l for l in store[x].links if l in ids and l not in seen)
        if len(seen) != len(ids):
            return "parts are not yet related; relationship must come before condensation"
        return None


def standard() -> List[Invariant]:
    """The full C, universal level."""
    return [Sourced(), ScriptureFirst(), TrueName(), StatusDiscipline(), Continuity(), Completion()]
