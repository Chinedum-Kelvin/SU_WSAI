"""Proposals: everything that would change the mind goes through one door. Port of proposal.rs."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Union

from .sid import Sid, SourceRef, Status

OWNER = "owner"  # Chidalu. Only the owner may set Held or give names.
PRIMARY = "primary"  # the primary central: initiates restructuring, never votes on it
# any other author string is the name of one of the twelve specialised centres


@dataclass
class AddSid:
    sid: Sid

    def label(self):
        return f"add {self.sid.id}"


@dataclass
class Link:
    a: str
    b: str

    def label(self):
        return f"link {self.a} ~ {self.b}"


@dataclass
class SetStatus:
    id: str
    status: Status

    def label(self):
        return f"status {self.id} -> {self.status}"


@dataclass
class Condense:
    """Several SIDs become parts of one higher SID (a breakthrough of the group)."""

    new: Sid
    children: List[str]

    def label(self):
        return f"condense {self.new.id} <- [{', '.join(self.children)}]"


@dataclass
class Retire:
    """Cessation of one SID. Its information returns to the inbox; its energy to the pool."""

    id: str

    def label(self):
        return f"retire {self.id}"


@dataclass
class Name:
    id: str
    term: str

    def label(self):
        return f'name {self.id} "{self.term}"'


Kind = Union[AddSid, Link, SetStatus, Condense, Retire, Name]


def is_restructuring(k: Kind) -> bool:
    """Restructuring changes the shape of the mind and needs the council's vote."""
    return isinstance(k, (Condense, Retire))


@dataclass
class Proposal:
    by: str
    kind: Kind
    reason: str = ""
    contradicts: List[SourceRef] = field(default_factory=list)
