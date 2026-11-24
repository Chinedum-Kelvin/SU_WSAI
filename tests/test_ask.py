"""`ask` answers only with stored SIDs. Needs no PyTorch."""

from pathlib import Path

from wsai.mind import parse_corpus

ROOT = Path(__file__).resolve().parents[1]
SIDS = parse_corpus((ROOT / "data" / "seed.tsv").read_text(encoding="utf-8"))

def test_ask_answers_only_with_stored_sids():
    from wsai.ask import Index, answer

    idx = Index(SIDS)  # TF-IDF only
    out = answer(idx, "what is identity density mu")
    stored = {s.text for s in SIDS}
    quoted = [l.strip() for l in out.splitlines() if l.startswith("   ") and not l.strip().startswith("sources:")]
    assert quoted and all(q in stored for q in quoted), "every quoted line is a stored SID"
    assert "μ (mu)" in out.splitlines()[2]


def test_ask_says_so_when_nothing_is_close():
    from wsai.ask import Index, answer

    out = answer(Index(SIDS), "zzzz qqqq xylophone")
    assert "Nothing is invented" in out
