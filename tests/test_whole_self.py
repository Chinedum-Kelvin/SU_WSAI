"""The Whole Self. Port of WSAI 3 wsai/tests/whole_self.rs, plus exact parity with the Rust v0.2.0 runs."""

from pathlib import Path

import pytest

from wsai.mind import Committed, OwnerAction
from wsai.whole_self import WholeSelf, write_report

ROOT = Path(__file__).resolve().parents[1]
SEED = (ROOT / "data" / "seed.tsv").read_text(encoding="utf-8")
CFG = ROOT / "config" / "condensation.toml"
FIX = Path(__file__).parent / "fixtures"


def boot():
    return WholeSelf.boot(SEED, CFG, 80)


def table(md):
    return [l for l in md.splitlines() if l.startswith("|")]


@pytest.mark.parametrize("owner,steps,ref", [
    (None, 16, "rust_v020_report.md"),
    ("owner_actions_example.tsv", 20, "rust_v020_report_with_owner.md"),
])
def test_python_port_reproduces_the_rust_run_exactly(owner, steps, ref):
    w = boot()
    if owner:
        w.pending_owner = OwnerAction.parse_all((FIX / owner).read_text(encoding="utf-8"))
    md = write_report(w, [w.step() for _ in range(steps)], "data/seed.tsv", "config/condensation.toml")
    rust = (FIX / ref).read_text(encoding="utf-8")
    assert table(md) == table(rust)
    assert md.split("## Groups")[1] == rust.split("## Groups")[1]


def test_one_config_governs_both_layers():
    w = boot()
    assert w.thresholds.energy_min == 0.2
    assert w.reserve == 16, "reserve = ceil(energy_min x total)"


def test_the_body_condenses_exactly_when_the_mind_crosses_with_c_intact():
    w, last, condensations = boot(), 0.0, 0
    for _ in range(20):
        s = w.step()
        assert s.mu_cell >= last, "the body's mu cell never falls"
        last = s.mu_cell
        if s.condensed:
            condensations += 1
            assert s.report.crossings, "no condensation without a crossing"
        o = s.observation
        if s.report.crossings and o.coherence >= 0.8 and o.residue <= 0.1 and o.energy >= 0.2:
            assert s.condensed
    assert condensations >= 1


def test_the_minds_estimate_may_fall_but_the_bodys_mu_never_does():
    w, fell, prev = boot(), False, 0.0
    for _ in range(12):
        s = w.step()
        if any(x.startswith("mu fell") for x in s.report.warnings):
            fell = True
            assert s.mu_cell >= prev
        prev = s.mu_cell
    assert fell


def test_energy_total_is_kept_and_intake_never_spends_the_reserve():
    w = boot()
    for _ in range(20):
        s = w.step()
        assert w.mind.ledger.total() == 80
        if not s.report.crossings and not s.owner:
            assert s.report.pool >= w.reserve


def test_the_run_is_deterministic():
    a, b = boot(), boot()
    for _ in range(16):
        x, y = a.step(), b.step()
        assert x.expression == y.expression and x.observation == y.observation and x.mu_cell == y.mu_cell


def test_the_owners_commitment_is_applied_when_asked_and_still_passes_c():
    w = boot()
    w.pending_owner = OwnerAction.parse_all("# t\nadmit\tbreakthrough\nlink\tbreakthrough\tc\nname\tG1-3\tTest name\n"
                                            "name\tnope\tx\n")
    applied = []
    for _ in range(20):
        s = w.step()
        if s.owner:
            assert s.tick > 3
            applied = s.owner
    assert len(applied) == 4
    assert [o for _, o in applied[:3]] == [Committed] * 3
    assert applied[3][1].ceased and "not found" in applied[3][1].why
    assert w.mind.store["G1-3"].term == "Test name"
    assert "breakthrough" in w.mind.store
