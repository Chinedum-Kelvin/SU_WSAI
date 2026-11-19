"""Sources, SIDs and status tags. Ports of source.rs and sid.rs.

Tier order follows the owner's instruction of 16 November 2026: the NASB 1995 Bible
is primary, his own work is secondary, other sources are graded and added over time.

SID (Simple Intuitive Data): the capacity for SID is original (part of C); each
instance is emergent. An SID is the smallest unit that is stored, cited and reused,
and it can contain other SIDs: an entity is also a system of smaller entities.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import IntEnum
from typing import Iterator, List, Optional, Set


class Tier(IntEnum):
    Scripture = 0  # NASB 1995. Final authority. Stored as references; text loaded under licence.
    Own = 1  # his own words: pages (P, N), audio, phone notes, typed notes, chat statements
    Arranged = 2  # arrangements of his words (Draft 2, the compilation, the refined notes)
    Graded = 3  # outside sources, graded and added over time
    AiGenerated = 4  # AI critiques and reviews. Never his teaching.


@dataclass(frozen=True, order=True)
class SourceRef:
    tier: Tier
    reference: str

    @staticmethod
    def new(tier: Tier, reference: str) -> "SourceRef":
        return SourceRef(Tier(tier), reference.strip())

    @staticmethod
    def parse(s: str) -> Optional["SourceRef"]:
        """Parse '1:P38' style text."""
        if ":" not in s:
            return None
        t, r = s.split(":", 1)
        try:
            tier = Tier(int(t.strip()))
        except ValueError:
            return None
        if not r.strip():
            return None
        return SourceRef.new(tier, r)

    def __str__(self) -> str:
        return f"{int(self.tier)}:{self.reference}"


class Status(IntEnum):
    Open = 0  # undecided
    Model = 1  # a picture that helps explain
    Claim = 2  # to be tested
    Test = 3  # has a pass/fail condition attached
    Held = 4  # faith ground, held, not tested. Owner only.

    @staticmethod
    def parse(s: str) -> Optional["Status"]:
        return {x.name.lower(): x for x in Status}.get(s.strip().lower())

    def __str__(self) -> str:
        return self.name


@dataclass
class Sid:
    id: str
    term: str
    text: str  # his words, exactly as written (spelling kept)
    status: Status
    core: bool  # core SIDs form the True Name: never changed or removed
    sources: Set[SourceRef] = field(default_factory=set)
    level: int = 0  # 0 = ingested; higher = formed by condensation (a higher system)
    children: List[str] = field(default_factory=list)  # kept, not deleted
    links: Set[str] = field(default_factory=set)

    @staticmethod
    def new(id: str, term: str, text: str, status: Status, core: bool, sources) -> "Sid":
        return Sid(id, term, text, status, core, set(sources))

    def best_tier(self) -> Optional[Tier]:
        return min((s.tier for s in self.sources), default=None)

    def sorted_sources(self) -> List[SourceRef]:
        return sorted(self.sources)

    def refs(self) -> Iterator[str]:
        return (s.reference for s in sorted(self.sources))

    def sorted_links(self) -> List[str]:
        return sorted(self.links)

    def copy(self) -> "Sid":
        return Sid(self.id, self.term, self.text, self.status, self.core, set(self.sources),
                   self.level, list(self.children), set(self.links))


class SeedError(ValueError):
    def __init__(self, line: int, why: str):
        super().__init__(f"seed line {line}: {why}")
        self.line, self.why = line, why


def parse_corpus(tsv: str) -> List[Sid]:
    """One SID per line: id, term, text, status, core (0/1), sources ("tier:ref; ...")."""
    out = []
    for i, line in enumerate(tsv.splitlines(), start=1):
        if not line.strip() or line.startswith("#"):
            continue
        f = line.split("\t")
        if len(f) != 6:
            raise SeedError(i, f"expected 6 fields, found {len(f)}")
        status = Status.parse(f[3])
        if status is None:
            raise SeedError(i, f"unknown status {f[3]}")
        sources = []
        for s in (x for x in f[5].split(";") if x.strip()):
            ref = SourceRef.parse(s)
            if ref is None:
                raise SeedError(i, f"bad source {s}")
            sources.append(ref)
        out.append(Sid.new(f[0].strip(), f[1].strip(), f[2].strip(), status, f[4].strip() == "1", sources))
    return out
