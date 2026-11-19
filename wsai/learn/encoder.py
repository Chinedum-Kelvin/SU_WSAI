"""The SID encoder: the one part of the Whole Self that is trained from the corpus.

What it learns: a 64-number "position" for every SID, so that SIDs his notes relate end
up close together, and so that a term lands near its own words. It is trained only on
his corpus (data/seed.tsv and the owner's links), never on outside text.

How it is used, and its limits:
- `ask` uses it (with plain TF-IDF) to find the SIDs that answer a question. It returns
  stored SIDs with their sources; it never writes new text (C, invariant 1: never invent).
- It can *suggest* relations. Suggestions go to the owner (out/suggested_links.tsv) or,
  if enabled, to the nervous centre as proposals that still pass C. It decides nothing.

Training signal (all from the corpus itself):
  1. name <-> words: an SID's term and its own text are a positive pair.
  2. relations: SIDs that share a source page, name each other, or that the owner linked.
  3. two noisy views of the same SID (random n-gram dropout).
Loss: InfoNCE (contrastive) with known relations masked out of the negatives.

With 38 SIDs this is a small model on a small corpus; `train` reports, on held-out
relations, whether it beats TF-IDF. That number, not the method, decides whether to rely on it.
"""

from __future__ import annotations

import math
import random
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Set, Tuple

import torch
import torch.nn.functional as F
from torch import nn

from ..mind.mind import OwnerAction, mentions
from ..mind.sid import Sid
from ..text import BUCKETS, TfIdf, features, sid_text

@dataclass
class EncoderConfig:
    dim: int = 64
    epochs: int = 300
    lr: float = 0.01
    weight_decay: float = 1e-4
    temperature: float = 0.1
    dropout: float = 0.3
    seed: int = 2026_11_18
    holdout: float = 0.2


class SidEncoder(nn.Module):
    def __init__(self, dim: int = 64, buckets: int = BUCKETS):
        super().__init__()
        self.bag = nn.EmbeddingBag(buckets, 128, mode="mean")
        self.proj = nn.Linear(128, dim)
        nn.init.normal_(self.bag.weight, std=0.1)

    def forward(self, feats: List[List[int]]) -> torch.Tensor:
        flat = torch.tensor([f for fs in feats for f in fs], dtype=torch.long)
        offsets = torch.tensor([0] + [len(fs) for fs in feats[:-1]], dtype=torch.long).cumsum(0)
        return F.normalize(self.proj(torch.tanh(self.bag(flat, offsets))), dim=-1)

    @torch.no_grad()
    def embed(self, texts: Sequence[str]) -> torch.Tensor:
        self.eval()
        return self([features(t) for t in texts])


# ---------- relations in the corpus ----------

def relations(sids: Sequence[Sid], owner_links: Iterable[Tuple[str, str]] = ()) -> Set[Tuple[str, str]]:
    """Pairs the corpus itself relates: a shared source page, one naming the other, or the owner's link."""
    out = set()
    for i, a in enumerate(sids):
        for b in sids[i + 1:]:
            if set(a.refs()) & set(b.refs()) or mentions(a, b) or mentions(b, a):
                out.add(tuple(sorted((a.id, b.id))))
    ids = {s.id for s in sids}
    for a, b in owner_links:
        if a in ids and b in ids and a != b:
            out.add(tuple(sorted((a, b))))
    return out


def owner_links_from(tsv: str) -> List[Tuple[str, str]]:
    try:
        return [(a.args[0], a.args[1]) for a in OwnerAction.parse_all(tsv) if a.verb == "link"]
    except ValueError:
        return []


# ---------- baselines and evaluation ----------

def ranking_quality(sim: torch.Tensor, pairs: Sequence[Tuple[int, int]], exclude: Set[Tuple[int, int]]) -> Dict[str, float]:
    """For each held-out pair (a, b): where does b rank among a's candidates? Known training
    relations of a are removed from the candidates, so only unseen relations are scored."""
    rr, hit5 = [], 0
    for a, b in list(pairs) + [(b, a) for a, b in pairs]:
        s = sim[a].clone()
        s[a] = -math.inf
        for j in range(s.shape[0]):
            if j != b and ((a, j) in exclude or (j, a) in exclude):
                s[j] = -math.inf
        rank = int((s > s[b]).sum()) + 1
        rr.append(1.0 / rank)
        hit5 += rank <= 5
    n = max(len(rr), 1)
    return {"mrr": sum(rr) / n, "recall@5": hit5 / n, "queries": len(rr)}


# ---------- training ----------

def _drop(fs: List[int], p: float, rng: random.Random) -> List[int]:
    kept = [f for f in fs if rng.random() > p]
    return kept or [fs[rng.randrange(len(fs))]]


def fit(sids: Sequence[Sid], pairs: Set[Tuple[str, str]], cfg: EncoderConfig, log=None) -> Tuple[SidEncoder, List[float]]:
    torch.manual_seed(cfg.seed)
    rng = random.Random(cfg.seed)
    idx = {s.id: i for i, s in enumerate(sids)}
    full = [features(sid_text(s)) for s in sids]
    terms = [features(s.term) for s in sids]
    words = [features(s.text) for s in sids]
    rel = [(idx[a], idx[b]) for a, b in sorted(pairs)]
    positive = {(a, b) for a, b in rel} | {(b, a) for a, b in rel}
    model = SidEncoder(cfg.dim)
    opt = torch.optim.AdamW(model.parameters(), lr=cfg.lr, weight_decay=cfg.weight_decay)
    losses = []
    for epoch in range(cfg.epochs):
        model.train()
        left, right, owners = [], [], []
        for i in range(len(sids)):  # 1. name <-> words
            left.append(terms[i]); right.append(_drop(words[i], cfg.dropout / 2, rng)); owners.append((i, i))
        for a, b in rel:  # 2. relations
            left.append(_drop(full[a], cfg.dropout, rng)); right.append(_drop(full[b], cfg.dropout, rng)); owners.append((a, b))
        for i in range(len(sids)):  # 3. two views of one SID
            left.append(_drop(full[i], cfg.dropout, rng)); right.append(_drop(full[i], cfg.dropout, rng)); owners.append((i, i))
        L, R = model(left), model(right)
        logits = L @ R.T / cfg.temperature
        n = len(owners)
        mask = torch.zeros(n, n, dtype=torch.bool)
        for i, (a, _) in enumerate(owners):
            for j, (_, b) in enumerate(owners):
                if i != j and (a == b or (a, b) in positive or owners[j] == owners[i]):
                    mask[i, j] = True
        logits = logits.masked_fill(mask, -1e9)
        target = torch.arange(n)
        loss = 0.5 * (F.cross_entropy(logits, target) + F.cross_entropy(logits.T, target))
        opt.zero_grad()
        loss.backward()
        opt.step()
        losses.append(loss.item())
        if log and (epoch + 1) % max(1, cfg.epochs // 5) == 0:
            log(f"epoch {epoch + 1:>4}  loss {loss.item():.4f}")
    model.eval()
    return model, losses


@dataclass
class TrainResult:
    model: SidEncoder
    losses: List[float]
    heldout: Dict[str, Dict[str, float]]
    n_sids: int
    n_relations: int


def train(sids: Sequence[Sid], owner_links=(), cfg: Optional[EncoderConfig] = None, log=None) -> TrainResult:
    """Hold out some relations, measure against TF-IDF and an untrained encoder, then train on everything."""
    cfg = cfg or EncoderConfig()
    sids = list(sids)
    pairs = relations(sids, owner_links)
    idx = {s.id: i for i, s in enumerate(sids)}
    ordered = sorted(pairs)
    random.Random(cfg.seed).shuffle(ordered)
    n_hold = max(1, int(len(ordered) * cfg.holdout)) if len(ordered) >= 5 else 0
    held, kept = ordered[:n_hold], set(ordered[n_hold:])
    texts = [sid_text(s) for s in sids]
    heldout: Dict[str, Dict[str, float]] = {}
    if held:
        hp = [(idx[a], idx[b]) for a, b in held]
        ex = {(idx[a], idx[b]) for a, b in kept}
        heldout["tfidf"] = ranking_quality(torch.tensor(TfIdf(texts).matrix()), hp, ex)
        torch.manual_seed(cfg.seed)
        raw = SidEncoder(cfg.dim).embed(texts)
        heldout["untrained encoder"] = ranking_quality(raw @ raw.T, hp, ex)
        m, _ = fit(sids, kept, cfg)
        e = m.embed(texts)
        heldout["trained encoder"] = ranking_quality(e @ e.T, hp, ex)
        h = 0.5 * torch.tensor(TfIdf(texts).matrix()) + 0.5 * (e @ e.T)
        heldout["hybrid (what ask uses)"] = ranking_quality(h, hp, ex)
    model, losses = fit(sids, pairs, cfg, log)
    return TrainResult(model, losses, heldout, len(sids), len(pairs))


# ---------- saving, loading, suggesting ----------

def save(model: SidEncoder, cfg: EncoderConfig, path: str | Path) -> None:
    torch.save({"state": model.state_dict(), "config": asdict(cfg), "buckets": BUCKETS}, path)


def load(path: str | Path) -> SidEncoder:
    blob = torch.load(path, weights_only=True)
    m = SidEncoder(blob["config"]["dim"], blob["buckets"])
    m.load_state_dict(blob["state"])
    m.eval()
    return m


def relation_floor(model: SidEncoder, sids: Sequence[Sid], known: Set[Tuple[str, str]]) -> float:
    """The similarity of the weakest relation the corpus already holds. A pair is only suggested
    if the model puts it at least this close: as close as something the notes themselves relate."""
    sids = list(sids)
    idx = {s.id: i for i, s in enumerate(sids)}
    pairs = [(idx[a], idx[b]) for a, b in known if a in idx and b in idx]
    if not pairs:
        return 1.0
    e = model.embed([sid_text(s) for s in sids])
    return min(float(e[a] @ e[b]) for a, b in pairs)


def suggest(model: SidEncoder, sids: Sequence[Sid], known: Set[Tuple[str, str]], top: int = 10,
            floor: Optional[float] = None) -> List[Tuple[str, str, float]]:
    """Pairs the model finds close that the corpus does not yet relate. Suggestions only.
    With no floor given, the floor is `relation_floor`."""
    sids = list(sids)
    if floor is None:
        floor = relation_floor(model, sids, known)
    e = model.embed([sid_text(s) for s in sids])
    sim = e @ e.T
    out = []
    for i in range(len(sids)):
        for j in range(i + 1, len(sids)):
            a, b = sids[i], sids[j]
            pair = tuple(sorted((a.id, b.id)))
            if pair in known or b.id in a.links or b.id in a.children or a.id in b.children:
                continue
            if float(sim[i, j]) >= floor:
                out.append((pair[0], pair[1], float(sim[i, j])))
    out.sort(key=lambda x: (-x[2], x[0], x[1]))
    return out[:top]


def suggester(model: SidEncoder, top: int = 4, floor: Optional[float] = None):
    """A link_suggester for Mind: proposals only; the mind still checks each against C."""

    def f(store: Dict[str, Sid]):
        sids = [store[k] for k in sorted(store)]
        known = relations(sids) | {tuple(sorted((s.id, l))) for s in sids for l in s.links}
        return suggest(model, sids, known, top=top, floor=floor)

    return f
