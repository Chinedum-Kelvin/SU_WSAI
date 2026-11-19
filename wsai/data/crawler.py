"""The search stage: a polite web crawler.

It crawls only what may be crawled:
- robots.txt is read for every host and obeyed (Disallow, and Crawl-delay if longer than ours);
- pages marked `noindex` are not kept, and links on `nofollow` pages are not followed;
- every request names this crawler in its User-Agent, and each host is contacted at most
  once per `delay` seconds;
- only http(s) text pages are fetched, up to `max_bytes` each; nothing is executed.

What it keeps for every page: the URL it was found at and the URL it ended on, when it
was fetched, the robots verdict, the page's title and language, any licence the page
declares (`<link rel="license">` or a Creative Commons / public-domain notice), and the
visible text split into paragraphs. Nothing is trained on here: a crawl only produces a
pending batch, which must pass audit, approval, signing and registration on the data
chain before training can read it.

Scale. One machine crawling politely covers thousands of pages a day, not "the web".
For web scale, the same batch format can be filled from Common Crawl's public archives,
which were themselves gathered under robots.txt; see ARCHITECTURE.md.
"""

from __future__ import annotations

import hashlib
import re
import time
import urllib.error
import urllib.parse
import urllib.request
import urllib.robotparser
from collections import deque
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from html.parser import HTMLParser
from typing import Callable, Dict, List, Optional, Set

USER_AGENT = "WSAI-crawler/0.3 (+Whole Self AI research; obeys robots.txt)"
SKIP_TAGS = {"script", "style", "noscript", "template", "svg", "head", "nav", "footer", "form"}
BLOCK_TAGS = {"p", "div", "li", "h1", "h2", "h3", "h4", "h5", "h6", "blockquote", "pre", "td", "br", "section",
              "article", "tr", "dd", "dt"}
LICENCE_HINTS = [
    (re.compile(r"creativecommons\.org/publicdomain|public domain", re.I), "public domain"),
    (re.compile(r"creativecommons\.org/licenses/([a-z\-]+)/([\d.]+)", re.I), "CC"),
]


class _Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title, self.lang, self.licence = "", "", ""
        self.links: List[str] = []
        self.meta_robots = ""
        self.paras: List[str] = []
        self._buf: List[str] = []
        self._skip = 0
        self._in_title = False

    def _flush(self):
        t = re.sub(r"\s+", " ", "".join(self._buf)).strip()
        if t:
            self.paras.append(t)
        self._buf = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html" and a.get("lang"):
            self.lang = a["lang"]
        if tag == "title":
            self._in_title = True
        if tag == "meta" and (a.get("name") or "").lower() == "robots":
            self.meta_robots = (a.get("content") or "").lower()
        if tag in ("a", "link") and a.get("href"):
            rel = (a.get("rel") or "").lower()
            if "license" in rel:
                self.licence = a["href"]
            elif tag == "a" and "nofollow" not in rel:
                self.links.append(a["href"])
        if tag in SKIP_TAGS:
            self._skip += 1
        if tag in BLOCK_TAGS:
            self._flush()

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        if tag in SKIP_TAGS and self._skip:
            self._skip -= 1
        if tag in BLOCK_TAGS:
            self._flush()

    def handle_data(self, data):
        if self._in_title:
            self.title += data
        elif not self._skip:
            self._buf.append(data)

    def close(self):
        super().close()
        self._flush()


@dataclass
class Page:
    url: str
    final_url: str
    fetched_at: str
    status: int
    content_type: str
    title: str
    lang: str
    licence: str
    paragraphs: List[str]
    sha256: str
    robots: str = "allowed"


@dataclass
class CrawlLog:
    fetched: int = 0
    kept: int = 0
    refused_by_robots: List[str] = field(default_factory=list)
    noindex: List[str] = field(default_factory=list)
    errors: Dict[str, str] = field(default_factory=dict)
    skipped_type: List[str] = field(default_factory=list)


def licence_of(declared: str, text: str) -> str:
    for src in (declared, text[-2000:]):
        for pat, name in LICENCE_HINTS:
            m = pat.search(src or "")
            if m:
                return f"CC {m.group(1).upper()} {m.group(2)}" if name == "CC" else name
    return declared or "unknown"


class Crawler:
    def __init__(self, allow_domains: Optional[List[str]] = None, max_pages: int = 50, max_depth: int = 2,
                 delay: float = 1.0, timeout: float = 15.0, max_bytes: int = 2_000_000,
                 user_agent: str = USER_AGENT, opener: Optional[urllib.request.OpenerDirector] = None,
                 sleep: Callable[[float], None] = time.sleep, now: Callable[[], str] | None = None):
        self.allow = [d.lower().lstrip(".") for d in (allow_domains or [])]
        self.max_pages, self.max_depth, self.delay = max_pages, max_depth, delay
        self.timeout, self.max_bytes, self.ua = timeout, max_bytes, user_agent
        self.opener = opener or urllib.request.build_opener()
        self.sleep = sleep
        self.now = now or (lambda: datetime.now(timezone.utc).isoformat(timespec="seconds"))
        self._robots: Dict[str, urllib.robotparser.RobotFileParser] = {}
        self._last: Dict[str, float] = {}
        self.log = CrawlLog()

    # -- rules --

    def allowed_domain(self, url: str) -> bool:
        host = (urllib.parse.urlsplit(url).hostname or "").lower()
        return not self.allow or any(host == d or host.endswith("." + d) for d in self.allow)

    def _robots_for(self, url: str) -> urllib.robotparser.RobotFileParser:
        parts = urllib.parse.urlsplit(url)
        origin = f"{parts.scheme}://{parts.netloc}"
        if origin not in self._robots:
            rp = urllib.robotparser.RobotFileParser(origin + "/robots.txt")
            try:
                with self._open(origin + "/robots.txt") as r:
                    rp.parse(r.read(500_000).decode("utf-8", "replace").splitlines())
            except urllib.error.HTTPError as e:
                # as the robots standard says: 4xx means no rules; 5xx means assume everything is disallowed
                rp.parse([] if 400 <= e.code < 500 else ["User-agent: *", "Disallow: /"])
            except (urllib.error.URLError, OSError, ValueError):
                rp.parse(["User-agent: *", "Disallow: /"])  # cannot read the rules: do not crawl
            self._robots[origin] = rp
        return self._robots[origin]

    def can_fetch(self, url: str) -> bool:
        return self._robots_for(url).can_fetch(self.ua, url)

    def _wait(self, url: str) -> None:
        host = urllib.parse.urlsplit(url).netloc
        cd = self._robots_for(url).crawl_delay(self.ua) or 0
        gap = max(self.delay, float(cd))
        last = self._last.get(host)
        if last is not None:
            left = gap - (time.monotonic() - last)
            if left > 0:
                self.sleep(left)
        self._last[host] = time.monotonic()

    def _open(self, url: str):
        req = urllib.request.Request(url, headers={"User-Agent": self.ua, "Accept": "text/html,text/plain"})
        return self.opener.open(req, timeout=self.timeout)

    # -- the crawl --

    def fetch(self, url: str) -> Optional[Page]:
        if not self.can_fetch(url):
            self.log.refused_by_robots.append(url)
            return None
        self._wait(url)
        try:
            with self._open(url) as r:
                ctype = r.headers.get("Content-Type", "")
                if not (ctype.startswith("text/html") or ctype.startswith("text/plain")):
                    self.log.skipped_type.append(url)
                    return None
                body = r.read(self.max_bytes)
                charset = r.headers.get_content_charset() or "utf-8"
                final, status = r.geturl(), getattr(r, "status", 200)
        except (urllib.error.URLError, OSError, ValueError) as e:
            self.log.errors[url] = str(e)
            return None
        self.log.fetched += 1
        text = body.decode(charset, "replace")
        p = _Page()
        if ctype.startswith("text/html"):
            p.feed(text)
            p.close()
        else:
            p.paras = [re.sub(r"\s+", " ", x).strip() for x in re.split(r"\n\s*\n", text) if x.strip()]
        self._links = [] if "nofollow" in p.meta_robots else [urllib.parse.urljoin(final, h) for h in p.links]
        if "noindex" in p.meta_robots:
            self.log.noindex.append(url)
            return None
        joined = "\n".join(p.paras)
        return Page(url, final, self.now(), status, ctype.split(";")[0], p.title.strip(), p.lang,
                    licence_of(p.licence, joined), p.paras, hashlib.sha256(joined.encode()).hexdigest())

    def crawl(self, seeds: List[str]) -> List[Page]:
        frontier = deque((urllib.parse.urldefrag(u)[0], 0) for u in seeds)
        seen: Set[str] = set()
        pages: List[Page] = []
        while frontier and len(pages) < self.max_pages:
            url, depth = frontier.popleft()
            if url in seen or not url.startswith(("http://", "https://")) or not self.allowed_domain(url):
                continue
            seen.add(url)
            self._links = []
            page = self.fetch(url)
            if page is not None and page.paragraphs:
                pages.append(page)
                self.log.kept += 1
            if depth < self.max_depth:
                for link in self._links:
                    link = urllib.parse.urldefrag(link)[0]
                    if link not in seen:
                        frontier.append((link, depth + 1))
        return pages


def page_records(pages: List[Page]) -> List[dict]:
    return [asdict(p) for p in pages]
