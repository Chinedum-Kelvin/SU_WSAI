"""Going out to learn: WSAI finds its own gaps and asks to fill them.

The same principle as curiosity in the emergence world: go where your knowledge fails.
Three kinds of gap, ranked in this order:

1. unanswered  a question `ask` could not answer (logged in out/unanswered.tsv). The
               words no stored SID contains become requests.
2. named       a word your SIDs use again and again but no SID defines (for example
               "energy" or "consciousness"). The world's sources may say what it means;
               your SIDs say how you use it.
3. owner       an SID related to nothing else. No web page can relate your own coined
               term; only you can. These are requests to you, with no URL.

Each web request names one page and the one domain the crawler may visit. The default
source is English Wikipedia, which declares its licence (CC BY-SA 4.0) on every page.
What it brings back is web text: tier 3, below Scripture and your words. And it still
has to pass the data chain: audit, compile, process, council approval, YOUR signature,
registration. `explore --go` does every stage it may do by itself and stops at the
signature. Nothing enters training until you sign.

Requests for pages it has already fetched (registered or pending) are not repeated.
"""

from __future__ import annotations

import csv
import re
import urllib.parse
from collections import Counter
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable, List, Optional, Sequence, Set

from .ask import STOP
from .mind.sid import Sid

FIELDS = ["rank", "kind", "term", "reason", "url", "allow"]
EXTRA_STOP = set("""about after again also another because before being between both called cannot could does
each every first found going into itself known later least maybe might more most much must never often only other
over same should since some still such than their there these thing things those through under until upon very
what when where which while whole within without would write written comes enters which itself""".split())


@dataclass
class Request:
    rank: int
    kind: str  # unanswered | named | owner
    term: str
    reason: str
    url: str = ""
    allow: str = ""


def wikipedia_url(term: str, lang: str = "en") -> str:
    t = term.strip()
    t = t[:1].upper() + t[1:]
    return f"https://{lang}.wikipedia.org/wiki/" + urllib.parse.quote(t.replace(" ", "_"))


def _words(text: str) -> List[str]:
    return re.findall(r"[A-Za-z][A-Za-z\-]+", text)


def _plain(w: str) -> bool:
    """An ordinary word the world may define (not a coined acronym like WEM, not a stop word)."""
    lw = w.lower()
    return len(w) >= 5 and lw not in STOP and lw not in EXTRA_STOP and not w.isupper() and "-" not in w


def _related(a: Sid, b: Sid) -> bool:
    if set(a.refs()) & set(b.refs()):
        return True
    return a.term.lower() in b.text.lower() or b.term.lower() in a.text.lower()


def find_gaps(sids: Sequence[Sid], unanswered: Iterable[str] = (), already: Set[str] = frozenset(),
              max_requests: int = 20, min_mentions: int = 2, lang: str = "en") -> List[Request]:
    host = f"{lang}.wikipedia.org"
    corpus = " ".join(f"{s.term} {s.text}" for s in sids).lower()
    term_words = {w.lower() for s in sids for w in _words(s.term)}
    out: List[Request] = []
    seen: Set[str] = set()

    def add(kind: str, term: str, reason: str, web: bool = True) -> None:
        key = term.lower()
        if key in seen:
            return
        url = wikipedia_url(term, lang) if web else ""
        if url and url in already:
            return
        seen.add(key)
        out.append(Request(0, kind, term, reason, url, host if web else ""))

    # 1. questions it could not answer
    for q in unanswered:
        for w in _words(q):
            if _plain(w) and w.lower()[:5] not in corpus:
                add("unanswered", w.lower(), f'not in any stored SID; asked in "{q.strip()}"')

    # 2. words used often but defined nowhere
    mentions = Counter()
    for s in sids:
        for w in {w.lower() for w in _words(s.text) if _plain(w)}:
            if w not in term_words:
                mentions[w] += 1
    for w, n in sorted(mentions.items(), key=lambda x: (-x[1], x[0])):
        if n >= min_mentions:
            add("named", w, f"used in {n} SIDs, defined by none")

    # 3. SIDs related to nothing: only the owner can relate them
    for s in sids:
        if not any(_related(s, o) for o in sids if o is not s):
            add("owner", s.term, f"SID '{s.id}' is related to no other SID; only you can relate it", web=False)

    order = {"unanswered": 0, "named": 1, "owner": 2}
    out.sort(key=lambda r: order[r.kind])  # stable: keeps the order within each kind
    web = [r for r in out if r.url][:max_requests]
    owner = [r for r in out if not r.url]
    reqs = web + owner
    for i, r in enumerate(reqs, 1):
        r.rank = i
    return reqs


def already_fetched(chain_dir: Optional[str | Path]) -> Set[str]:
    """Every URL the chain has registered or holds pending: it does not ask twice."""
    if not chain_dir or not Path(chain_dir).exists():
        return set()
    from .data.chain import Chain

    c = Chain(chain_dir)
    urls: Set[str] = set()
    try:
        for _, r in c.records():
            urls.add(r["source"]["ref"])
    except Exception:
        pass
    for b in c.pending():
        for p in b.get("pages", []):
            urls.update({p.get("url", ""), p.get("final_url", "")})
    return urls


def read_unanswered(path: str | Path) -> List[str]:
    p = Path(path)
    if not p.exists():
        return []
    return [line.split("\t", 1)[-1].strip() for line in p.read_text(encoding="utf-8").splitlines() if line.strip()]


def log_unanswered(path: str | Path, question: str, when: str) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a", encoding="utf-8") as f:
        f.write(f"{when}\t{question.strip()}\n")


def write_requests(path: str | Path, reqs: Sequence[Request]) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, delimiter="\t")
        w.writeheader()
        for r in reqs:
            w.writerow(asdict(r))


def read_requests(path: str | Path) -> List[Request]:
    with Path(path).open(encoding="utf-8") as f:
        return [Request(int(r["rank"]), r["kind"], r["term"], r["reason"], r["url"], r["allow"])
                for r in csv.DictReader(f, delimiter="\t")]


def go(reqs: Sequence[Request], chain_dir: str | Path, delay: float = 1.0, crawler_kwargs: Optional[dict] = None,
       chain_kwargs: Optional[dict] = None) -> dict:
    """Go out and fetch every web request, then take the batch through every stage the
    system may do by itself: audit, compile, process, council approval. It stops before
    signing. Only you can sign, so nothing enters training without you."""
    from .data.chain import Chain
    from .data.crawler import Crawler, page_records

    web = [r for r in reqs if r.url]
    report = {"requests": len(web), "batch": None, "fetched": 0, "kept": 0, "approved": None, "stage": "none"}
    if not web:
        return report
    cr = Crawler(allow_domains=sorted({r.allow for r in web}), max_pages=len(web), max_depth=0, delay=delay,
                 **(crawler_kwargs or {}))
    pages = cr.crawl([r.url for r in web])
    report.update(fetched=cr.log.fetched, kept=cr.log.kept)
    if not pages:
        return report
    c = Chain(chain_dir, **(chain_kwargs or {}))
    bid = c.search(page_records(pages), "web", f"self-directed learning: {len(web)} requests from `explore`")
    report.update(batch=bid, stage="searched")
    audit = c.audit(bid)
    report["stage"] = "audited"
    if not audit["kept"]:
        return report
    c.compile(bid)
    c.process(bid)
    d = c.approve(bid)
    report.update(approved=d["passed"], stage="approved" if d["passed"] else "ceased")
    return report
