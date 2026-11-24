"""Pointe addresses (Core 2, N73, N74).

"1 domain, 8 regions, 3 segments, 2 wings, 16 areas, 5 locals, 40 Pointes": 153,600 Pointes per domain,
each "where a unique/particular Source particle exerts its protocol system". "The Pointe is simply where
an identity can be found, accessed, handled ... the others (local ... domain) are simply descriptions of
the coordinates to find a particular identity in a sea of identities" (typed).

In the SU (Fill): each universe is one domain. A being's Pointe is given once, at registration, from its
True Name, and never changes while it lives there (independence and identity: one permanent address, no
two beings share one). Where the being stands on the ground is separate: the ground cell is its place,
the Pointe is its identity's address.
"""

from __future__ import annotations

import hashlib
from typing import Dict, Optional, Tuple

LEVELS = (("region", 8), ("segment", 3), ("wing", 2), ("area", 16), ("local", 5), ("pointe", 40))
PER_DOMAIN = 1
for _, n in LEVELS:
    PER_DOMAIN *= n  # 153,600
assert PER_DOMAIN == 153_600


def index_to_address(domain: str, i: int) -> Tuple:
    out = []
    for _, n in reversed(LEVELS):
        out.append(i % n)
        i //= n
    return (domain, *reversed(out))


def address_to_index(addr: Tuple) -> int:
    i = 0
    for (_, n), v in zip(LEVELS, addr[1:]):
        if not 0 <= v < n:
            raise ValueError("not a Pointe address")
        i = i * n + v
    return i


def fmt(addr: Tuple) -> str:
    d, *rest = addr
    return f"{d}/" + "/".join(f"{name[0].upper()}{v + 1}" for (name, _), v in zip(LEVELS, rest))


class Registry:
    """One domain's Pointes: True Name -> Pointe, and back. A full domain refuses a new identity."""

    def __init__(self, domain: str):
        self.domain = domain
        self.by_name: Dict[str, int] = {}
        self.by_index: Dict[int, str] = {}

    def assign(self, true_name: str) -> Tuple:
        if true_name in self.by_name:
            return index_to_address(self.domain, self.by_name[true_name])
        if len(self.by_index) >= PER_DOMAIN:
            raise ValueError(f"domain {self.domain} has no free Pointe")
        i = int(hashlib.sha256(true_name.encode()).hexdigest(), 16) % PER_DOMAIN
        while i in self.by_index:  # the next free Pointe: no two identities share one
            i = (i + 1) % PER_DOMAIN
        self.by_name[true_name] = i
        self.by_index[i] = true_name
        return index_to_address(self.domain, i)

    def release(self, true_name: str) -> None:
        i = self.by_name.pop(true_name, None)
        if i is not None:
            self.by_index.pop(i, None)

    def find(self, true_name: str) -> Optional[Tuple]:
        i = self.by_name.get(true_name)
        return None if i is None else index_to_address(self.domain, i)

    def unique(self) -> bool:
        return len(self.by_name) == len(self.by_index)
