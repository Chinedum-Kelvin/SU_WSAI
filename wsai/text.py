"""Text features shared by `ask` and the encoder. No PyTorch needed here."""

from __future__ import annotations

import math
import re
import zlib
from typing import Dict, List, Sequence

from .mind.sid import Sid

BUCKETS = 1 << 16


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower()).strip()


def features(text: str) -> List[int]:
    """Hashed word and character n-gram features (stable across runs: crc32, not Python's hash)."""
    words = re.findall(r"\w+", _norm(text))
    feats = [f"w:{w}" for w in words]
    for w in words:
        s = f" {w} "
        for n in (3, 4, 5):
            feats += [s[i:i + n] for i in range(max(1, len(s) - n + 1))]
    return [zlib.crc32(f.encode()) % BUCKETS for f in feats] or [0]


def sid_text(s: Sid) -> str:
    return f"{s.term}. {s.text}"


class TfIdf:
    def __init__(self, texts: Sequence[str]):
        self.docs = [self._counts(t) for t in texts]
        df: Dict[int, int] = {}
        for d in self.docs:
            for f in d:
                df[f] = df.get(f, 0) + 1
        n = len(texts)
        self.idf = {f: math.log((n + 1) / (c + 1)) + 1 for f, c in df.items()}
        self.vecs = [self._vec(d) for d in self.docs]

    @staticmethod
    def _counts(t: str) -> Dict[int, int]:
        c: Dict[int, int] = {}
        for f in features(t):
            c[f] = c.get(f, 0) + 1
        return c

    def _vec(self, counts: Dict[int, int]) -> Dict[int, float]:
        v = {f: n * self.idf.get(f, 1.0) for f, n in counts.items()}
        norm = math.sqrt(sum(x * x for x in v.values())) or 1.0
        return {f: x / norm for f, x in v.items()}

    def query(self, text: str) -> List[float]:
        q = self._vec(self._counts(text))
        return [sum(q[f] * d.get(f, 0.0) for f in q) for d in self.vecs]

    def matrix(self) -> List[List[float]]:
        return [[sum(x * b.get(f, 0.0) for f, x in a.items()) for b in self.vecs] for a in self.vecs]
