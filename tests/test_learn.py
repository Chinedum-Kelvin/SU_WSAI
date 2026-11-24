"""The stage-skipping lab and the SID encoder (PyTorch)."""

from pathlib import Path

import pytest

torch = pytest.importorskip("torch")

from wsai.mind import parse_corpus

ROOT = Path(__file__).resolve().parents[1]
SIDS = parse_corpus((ROOT / "data" / "seed.tsv").read_text(encoding="utf-8"))




def test_lab_null_control_is_falsified_and_main_run_is_supported():
    from wsai.learn.lab import PREREGISTERED, paired_run
    from dataclasses import replace

    seeds = range(1, 101)
    main = paired_run("main", PREREGISTERED, seeds)
    null = paired_run("null", replace(PREREGISTERED, k=0.0), seeds)
    assert null.verdict == "Falsified", "the harness can say no"
    assert main.verdict == "Supported"


def test_lab_vectorised_matches_a_plain_loop():
    """The tensor version gives the same numbers as a direct port of the Rust loop."""
    from wsai.learn.lab import PREREGISTERED as p, simulate, worlds

    z, shock = worlds([3], p)
    mu_v, res_v, tr_v, col_v = simulate(torch.tensor([1.0, 0.5], dtype=torch.float64), torch.tensor([p.k, p.k], dtype=torch.float64), z, shock, p)
    for row, th in enumerate((1.0, 0.5)):
        mu, r, m, stages, rsum, collapse = 1.0, 0.0, 0.0, 0, 0.0, 0
        for t in range(p.ticks):
            if not collapse:
                m = max(m + p.g * (1 + p.sigma * float(z[0, t])), 0.0)
                r += p.r_env
                mu -= float(shock[0, t]) * (p.f0 + r)
                if m >= th:
                    r = r * (1 - p.rho * min(m, 1.0)) + p.k * max(0.0, 1 - m)
                    stages += 1
                    mu += p.d_stage
                    if stages % 9 == 0:
                        mu += p.d_subcycle
                    if stages % 81 == 0:
                        mu += p.d_tier
                    m = 0.0
                if mu <= 0:
                    collapse = t + 1
            rsum += r
        assert float(mu_v[row, 0]) == pytest.approx(mu, abs=1e-12)
        assert float(res_v[row, 0]) == pytest.approx(rsum / p.ticks, abs=1e-12)
        assert int(tr_v[row, 0]) == stages and int(col_v[row, 0]) == collapse


def test_encoder_trains_and_is_deterministic():
    from wsai.learn.encoder import EncoderConfig, fit, relations

    cfg = EncoderConfig(epochs=60)
    pairs = relations(SIDS)
    m1, l1 = fit(SIDS, pairs, cfg)
    m2, l2 = fit(SIDS, pairs, cfg)
    assert l1[-1] < l1[0], "loss falls"
    assert l1 == l2, "same seed, same training"


def test_encoder_saves_loads_and_only_suggests(tmp_path):
    from wsai.learn import encoder as enc

    cfg = enc.EncoderConfig(epochs=40)
    res = enc.train(SIDS, [], cfg)
    assert {"tfidf", "trained encoder"} <= set(res.heldout)
    p = tmp_path / "e.pt"
    enc.save(res.model, cfg, p)
    m = enc.load(p)
    a = res.model.embed(["True Name"])
    b = m.embed(["True Name"])
    assert torch.allclose(a, b)
    known = enc.relations(SIDS)
    for x, y, _ in enc.suggest(m, SIDS, known, top=20, floor=-1.0):
        assert (x, y) not in known, "suggestions are only for pairs the corpus does not yet relate"
