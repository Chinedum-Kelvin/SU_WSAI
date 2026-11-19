"""Ask the Whole Self a question. It answers only with what is stored.

Every answer is a list of SIDs quoted exactly, each with its status tag and sources.
Nothing is generated (C, invariant 1: never invent). If nothing stored is close
enough, it says so instead of guessing.

Two stages:
1. Evidence. An SID can answer only if it shares at least one content word with the
   question (matched on the first five letters, so "transition" finds "transitions").
   The trained encoder cannot vouch for an SID on its own: on words it has never seen
   it is confidently wrong, so it is never allowed to be the only evidence.
2. Ranking. Among SIDs with evidence: TF-IDF over word and character n-grams, blended
   50/50 with the trained encoder when out/encoder.pt exists. Within the shown results
   Scripture (tier 0) comes first, as C requires.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional, Sequence, Set

from .mind.sid import Sid, Tier


STOP = set("""a an and are as at be but by can did do does for from had has have how i if in into is it its
me my no not of on or our she so than that the their them then there these they this to was we were what when
where which who whom why will with would you your about tell explain describe give show""".split())


def keys(text: str) -> Set[str]:
    """Content words, cut to their first five letters."""
    return {w[:5] for w in re.findall(r"\w+", text.lower()) if len(w) >= 3 and w not in STOP}


@dataclass
class Hit:
    sid: Sid
    score: float


class Index:
    def __init__(self, sids: Sequence[Sid], encoder_path: Optional[str | Path] = None):
        from .text import TfIdf, sid_text  # TF-IDF needs no torch; the encoder does

        self.sids = list(sids)
        self.keys = [keys(sid_text(s)) for s in self.sids]
        self.tfidf = TfIdf([sid_text(s) for s in self.sids])
        self.encoder = None
        self._emb = None
        if encoder_path and Path(encoder_path).exists():
            from .learn import encoder as enc

            self.encoder = enc.load(encoder_path)
            self._emb = self.encoder.embed([sid_text(s) for s in self.sids])

    def search(self, question: str, k: int = 5) -> List[Hit]:
        q_keys = keys(question)
        evidence = [i for i, ks in enumerate(self.keys) if ks & q_keys]
        scores = self.tfidf.query(question)
        if self.encoder is not None:
            q = self.encoder.embed([question])[0]
            learned = (self._emb @ q).tolist()
            scores = [0.5 * a + 0.5 * b for a, b in zip(scores, learned)]
        top = sorted(evidence, key=lambda i: (-scores[i], self.sids[i].id))[:k]
        hits = [Hit(self.sids[i], scores[i]) for i in top]
        # Scripture first among what is shown
        return sorted(hits, key=lambda h: (0 if h.sid.best_tier() == Tier.Scripture else 1, -h.score))


def answer(index: Index, question: str, k: int = 5) -> str:
    hits = index.search(question, k)
    mode = "TF-IDF + trained encoder" if index.encoder is not None else "TF-IDF (no trained encoder found)"
    lines = [f"Q: {question}", ""]
    if not hits:
        lines.append("No stored SID shares a word with this question. Nothing is invented: add the source to the corpus "
                     "and it can be found.")
    for n, h in enumerate(hits, 1):
        s = h.sid
        src = "; ".join(str(r) for r in s.sorted_sources())
        lines.append(f"{n}. {s.term} [{s.status}{', core' if s.core else ''}] (score {h.score:.2f})")
        lines.append(f"   {s.text}")
        lines.append(f"   sources: {src}")
    lines += ["", f"Ranked by {mode}. Every line above is a stored SID quoted as written; nothing is generated."]
    return "\n".join(lines)
