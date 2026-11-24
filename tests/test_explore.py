"""Going out to learn: gaps found, requests written, fetched, and stopped before the signature."""

from pathlib import Path

import pytest

from wsai import cli
from wsai.data import chain as ch
from wsai.explore import (Request, already_fetched, find_gaps, go, log_unanswered, read_requests, read_unanswered,
                          wikipedia_url, write_requests)
from wsai.mind import parse_corpus

from test_data_chain import LONG, Clock, chain, site  # noqa: F401  (fixtures)

SEED = Path(__file__).resolve().parents[1] / "data" / "seed.tsv"


def sids():
    return parse_corpus(SEED.read_text(encoding="utf-8"))


def test_unanswered_questions_come_first():
    reqs = find_gaps(sids(), ["what is photosynthesis"])
    assert reqs[0].kind == "unanswered" and reqs[0].term == "photosynthesis"
    assert reqs[0].url == "https://en.wikipedia.org/wiki/Photosynthesis" and reqs[0].allow == "en.wikipedia.org"


def test_words_used_but_never_defined_become_requests():
    named = [r for r in find_gaps(sids()) if r.kind == "named"]
    terms = [r.term for r in named]
    assert "energy" in terms and "information" in terms
    assert all(not t.isupper() for t in terms), "coined acronyms are his to define, not the web's"


def test_isolated_sids_are_requests_to_the_owner_not_the_web():
    owner = [r for r in find_gaps(sids()) if r.kind == "owner"]
    assert owner and all(r.url == "" for r in owner)


def test_it_never_asks_twice():
    url = wikipedia_url("energy")
    assert all(r.url != url for r in find_gaps(sids(), already={url}))


def test_round_trip_files(tmp_path):
    log_unanswered(tmp_path / "u.tsv", "what is entropy", "2026-11-19T00:00:00+00:00")
    assert read_unanswered(tmp_path / "u.tsv") == ["what is entropy"]
    reqs = find_gaps(sids(), read_unanswered(tmp_path / "u.tsv"), max_requests=3)
    write_requests(tmp_path / "r.tsv", reqs)
    assert read_requests(tmp_path / "r.tsv") == reqs
    assert len([r for r in reqs if r.url]) == 3


def test_go_fetches_and_stops_before_the_signature(site, chain, tmp_path):  # noqa: F811
    c, k, r = chain
    reqs = [Request(1, "unanswered", "a", "test", site + "a.html", "127.0.0.1"),
            Request(2, "named", "home", "test", site + "index.html", "127.0.0.1"),
            Request(3, "owner", "WEM", "only you", "", "")]
    rep = go(reqs, c.root, delay=0.0, crawler_kwargs={"sleep": lambda s: None}, chain_kwargs={"now": Clock()})
    assert rep["fetched"] == 2 and rep["kept"] == 2, "depth 0: only the requested pages, no link-following"
    assert rep["stage"] == "approved"
    b = ch.Chain(c.root).load(rep["batch"])
    assert [s["stage"] for s in b["stages"]][-1] == "approved"
    assert c.verify() == 0, "nothing registered: it waits for the owner's signature"
    assert already_fetched(c.root) >= {site + "a.html", site + "index.html"}
    # and the owner can finish it
    assert c.sign(rep["batch"], "owner", k) is False and c.sign(rep["batch"], "reviewer", r) is True
    c.register(rep["batch"])
    assert c.verify() == 1


def test_ask_logs_what_it_could_not_answer(tmp_path, capsys):
    log = tmp_path / "u.tsv"
    cli.main(["ask", "--seed", str(SEED), "--encoder", str(tmp_path / "none.pt"), "--unanswered", str(log),
              "what", "is", "photosynthesis"])
    assert read_unanswered(log) == ["what is photosynthesis"]
    cli.main(["ask", "--seed", str(SEED), "--encoder", str(tmp_path / "none.pt"), "--unanswered", str(log),
              "what", "is", "the", "True", "Name"])
    assert read_unanswered(log) == ["what is photosynthesis"], "answered questions are not logged"
