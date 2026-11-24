"""Hash-linked records (Core 9). There is no central record: each universe keeps its own chain,
and the SU keeps one for its own events (genesis, updates). Each entry carries the hash of the
one before it, so a changed or missing entry is detected by `verify`."""

from __future__ import annotations

import hashlib
import json
from typing import List


def _h(prev: str, body: dict) -> str:
    return hashlib.sha256((prev + json.dumps(body, sort_keys=True, default=str)).encode()).hexdigest()


class Chainlet:
    def __init__(self, name: str):
        self.name = name
        self.entries: List[dict] = []

    @property
    def head(self) -> str:
        return self.entries[-1]["hash"] if self.entries else "0" * 64

    def append(self, **body) -> dict:
        e = {"n": len(self.entries), "prev": self.head, "body": body}
        e["hash"] = _h(e["prev"], body)
        self.entries.append(e)
        return e

    def verify(self) -> int:
        prev = "0" * 64
        for i, e in enumerate(self.entries):
            if e["n"] != i or e["prev"] != prev or e["hash"] != _h(prev, e["body"]):
                raise ValueError(f"record {self.name} broken at entry {i}")
            prev = e["hash"]
        return len(self.entries)

    def tail(self, n: int = 20) -> List[dict]:
        return [dict(e["body"], n=e["n"]) for e in self.entries[-n:]]
