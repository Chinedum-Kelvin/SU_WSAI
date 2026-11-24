"""The crawler and the data chain, end to end against a local web site."""

import functools
import http.server
import json
import threading
from pathlib import Path

import pytest

from wsai.data import chain as ch
from wsai.data.crawler import Crawler, page_records

LONG = "The Whole Self grows by relation and condensation. " * 8


SITE = {
    "robots.txt": "User-agent: *\nDisallow: /private/\n",
    "index.html": f"""<html lang="en"><head><title>Home</title></head><body>
        <nav>menu menu menu</nav><p>{LONG}</p>
        <a href="a.html">a</a> <a href="private/secret.html">s</a> <a href="noindex.html">n</a>
        <a href="https://elsewhere.example/x">out</a> <a href="nofollow.html" rel="nofollow">nf</a>
        <script>var hidden = "never kept";</script></body></html>""",
    "a.html": f"""<html><head><title>Page A</title><link rel="license"
        href="https://creativecommons.org/licenses/by/4.0/"></head><body><p>{LONG}</p>
        <p>Write to kelvin@example.com or call +234 803 123 4567 for more.</p></body></html>""",
    "private/secret.html": f"<html><body><p>{LONG} secret</p></body></html>",
    "noindex.html": f"<html><head><meta name='robots' content='noindex'></head><body><p>{LONG}</p></body></html>",
    "nofollow.html": f"<html><body><p>{LONG}</p></body></html>",
}


@pytest.fixture
def site(tmp_path):
    root = tmp_path / "site"
    for name, body in SITE.items():
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text(body, encoding="utf-8")
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(root))
    handler.log_message = lambda *a, **k: None
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{srv.server_address[1]}/"
    srv.shutdown()


class Clock:
    def __init__(self):
        self.t = 0

    def __call__(self):
        self.t += 1
        return f"2026-11-18T03:{self.t // 60:02d}:{self.t % 60:02d}+00:00"


def crawl(url):
    c = Crawler(allow_domains=["127.0.0.1"], max_pages=20, delay=0.0, sleep=lambda s: None)
    return c, c.crawl([url + "index.html"])


def test_crawler_obeys_robots_noindex_nofollow_and_domains(site):
    c, pages = crawl(site)
    urls = {p.url.rsplit("/", 1)[-1] for p in pages}
    assert urls == {"index.html", "a.html"}
    assert any("private/secret.html" in u for u in c.log.refused_by_robots)
    assert any("noindex.html" in u for u in c.log.noindex)
    home = next(p for p in pages if p.url.endswith("index.html"))
    text = " ".join(home.paragraphs)
    assert "never kept" not in text and "menu" not in text, "scripts and navigation are not text"
    a = next(p for p in pages if p.url.endswith("a.html"))
    assert a.licence == "CC BY 4.0" and home.licence == "unknown" and home.lang == "en"


@pytest.fixture
def chain(tmp_path):
    k = ch.Ed25519PrivateKey.generate()
    r = ch.Ed25519PrivateKey.generate()
    c = ch.Chain(tmp_path / "chain", now=Clock())
    c.init(ch.Policy({"owner": ch.public_hex(k), "reviewer": ch.public_hex(r)}, ["owner"], quorum=2),
           {"owner": k})
    return c, k, r


def run_all(c, k, r, pages, kind="web"):
    bid = c.search(pages, kind)
    c.audit(bid)
    c.compile(bid)
    c.process(bid)
    d = c.approve(bid)
    assert d["passed"], d
    assert c.sign(bid, "owner", k) is False, "quorum is 2: the owner alone is not enough"
    assert c.sign(bid, "reviewer", r) is True
    return c.register(bid)


def test_seven_stages_register_a_verifiable_block(site, chain):
    c, k, r = chain
    _, pages = crawl(site)
    block = run_all(c, k, r, page_records(pages))
    assert [s["stage"] for s in block["stages"]] == ch.STAGES
    assert block["header"]["height"] == 1 and block["header"]["prev_hash"] == c.blocks()[0]["block_hash"]
    text = " ".join(x["text"] for x in block["records"])
    assert "[email]" in text and "[phone]" in text and "kelvin@example.com" not in text
    assert all(x["source"]["tier"] == 3 for x in block["records"]), "web text is tier 3, below his own words"
    assert c.verify() == 1
    assert len(list(c.records())) == len(block["records"])


def test_stages_cannot_be_skipped(site, chain):
    c, k, r = chain
    _, pages = crawl(site)
    bid = c.search(page_records(pages), "web")
    with pytest.raises(ch.ChainError, match="next stage is 'audited'"):
        c.compile(bid)
    c.audit(bid)
    c.compile(bid)
    c.process(bid)
    with pytest.raises(ch.ChainError):
        c.sign(bid, "owner", k)  # not approved yet
    with pytest.raises(ch.ChainError):
        c.register(bid)


def test_only_named_signers_and_the_owner_is_required(site, chain):
    c, k, r = chain
    _, pages = crawl(site)
    bid = c.search(page_records(pages), "web")
    c.audit(bid), c.compile(bid), c.process(bid), c.approve(bid)
    with pytest.raises(ch.ChainError, match="not a signer"):
        c.sign(bid, "owner", ch.Ed25519PrivateKey.generate())
    assert c.sign(bid, "reviewer", r) is False, "the owner's signature is always required"
    with pytest.raises(ch.ChainError, match="not fully signed"):
        c.register(bid)


def test_tampering_with_any_registered_record_is_detected(site, chain):
    c, k, r = chain
    _, pages = crawl(site)
    run_all(c, k, r, page_records(pages))
    f = c.blocks_dir / "000001.json"
    blk = json.loads(f.read_text(encoding="utf-8"))
    blk["records"][0]["text"] += " (changed)"
    f.write_text(json.dumps(blk), encoding="utf-8")
    with pytest.raises(ch.ChainError, match="Merkle"):
        c.verify()
    with pytest.raises(ch.ChainError):
        list(c.records())  # training refuses a chain that does not verify


def test_a_registered_page_is_not_registered_again(site, chain):
    c, k, r = chain
    _, pages = crawl(site)
    run_all(c, k, r, page_records(pages))
    bid = c.search(page_records(pages), "web")
    audit = c.audit(bid)
    assert not audit["kept"] and all("already registered" in w for w in audit["rejected"].values())
    c.compile(bid), c.process(bid)
    d = c.approve(bid)
    assert not d["passed"], "an empty block ceases"
    assert (c.ceased_dir / f"{bid}.json").exists()


def test_your_own_files_enter_at_your_tier(tmp_path, chain):
    c, k, r = chain
    f = tmp_path / "p150.txt"
    f.write_text(LONG + "\n\n" + LONG.upper(), encoding="utf-8")
    block = run_all(c, k, r, ch.collect_files([f], tier=1, ref="P150", now=Clock()), kind="files")
    assert {x["source"]["tier"] for x in block["records"]} == {1}
    assert {x["source"]["ref"] for x in block["records"]} == {"P150"}


def test_registered_records_feed_ask(site, chain):
    from wsai.ask import Index, answer

    c, k, r = chain
    _, pages = crawl(site)
    run_all(c, k, r, page_records(pages))
    out = answer(Index(ch.to_sids(c.records())), "how does the whole self grow")
    assert "condensation" in out and "sources: 3:http://127.0.0.1" in out
