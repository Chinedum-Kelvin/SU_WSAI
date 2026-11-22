"""The Whole Self: the mind joined to the body. Port of wsai/src/lib.rs (v0.2.0).

Two layers, joined only through the SU kernel's own door:

- Mind (wsai.mind): SIDs, C, the council of thirteen, the SID Generator.
- Body (wsai.kernel): one local Node with four fields and a mu cell that rises only
  through condensation. It is never commanded; it only receives perturbations.

| Field         | What the mind reports                                                       |
|---------------|-----------------------------------------------------------------------------|
| Energetic     | energy available: pool / total                                              |
| Informational | coherence of this step's crossing: fidelity x council agreement (0 if none)  |
| Circulatory   | flow: committed / everything proposed                                        |
| Affective     | tension: the council's no votes / all decided votes                          |

Every perturbation carries the step's residue (share of proposals that ceased) as its
uncertainty. The mind's measured mu can fall (it is an estimate); the body's cannot.
"""

from __future__ import annotations

import math
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional, Tuple

from .kernel import (CondensationThresholds, Expression, FieldIntegrator, FieldTarget, Locality, MuCell, Node,
                     ParameterIsland, Perturbation, load_thresholds)
from .mind import CycleReport, Mind, Outcome, OwnerAction, Settings, boot

WHOLE_SELF_ID = uuid.UUID(int=0x5753_4149_0000_0000_0000_0000_0000_0001)
MIND_SOURCE_ID = uuid.UUID(int=0x5753_4149_0000_0000_0000_0000_0000_0002)
ISLAND_ID = uuid.UUID(int=0x5753_4149_0000_0000_0000_0000_0000_0003)
KERNEL_SEED = 2026_11_18


@dataclass(frozen=True)
class Observation:
    energy: float
    coherence: float
    residue: float
    circulation: float
    tension: float

    @staticmethod
    def from_report(r: CycleReport, total_energy: int) -> "Observation":
        def ratio(a, b):
            return 0.0 if b == 0 else a / b

        committed, ceased = len(r.committed), len(r.ceased)
        agreement = 1.0
        for c in r.crossings:
            agreement = min(agreement, c.agreement())
        return Observation(
            energy=r.pool / max(total_energy, 1),
            coherence=0.0 if not r.crossings else r.mu.fidelity * agreement,
            residue=ratio(ceased, committed + ceased),
            circulation=ratio(committed, committed + ceased + r.deferred),
            tension=ratio(r.votes_no, r.votes_yes + r.votes_no),
        )


@dataclass
class Step:
    tick: int
    report: CycleReport
    observation: Observation
    mu_cell: float
    condensed: bool
    expression: Expression
    owner: List[Tuple[OwnerAction, Outcome]] = field(default_factory=list)


class WholeSelf:
    def __init__(self, mind: Mind, body: Node, thresholds: CondensationThresholds, total_energy: int):
        self.mind, self.body, self.thresholds, self.total_energy = mind, body, thresholds, total_energy
        self.locality = body.locality
        self.tick = 0
        self.pending_owner: List[OwnerAction] = []

    @classmethod
    def boot(cls, seed_tsv: str, thresholds_path: str | Path, total_energy: int = 80) -> "WholeSelf":
        """The mind's energy reserve is the body's energy_min, so one config governs both layers."""
        t = load_thresholds(thresholds_path)
        reserve = math.ceil(t.energy_min * total_energy)
        mind = boot(seed_tsv, Settings(total_energy=total_energy, reserve=reserve))
        loc = Locality("whole-self")
        fields = [FieldIntegrator(f, [0.0], 0.0, 1.0, decay=1.0) for f in
                  (FieldTarget.Energetic, FieldTarget.Circulatory, FieldTarget.Informational, FieldTarget.Affective)]
        body = Node(loc, MuCell(WHOLE_SELF_ID, 0.0, 0),
                    ParameterIsland(ISLAND_ID, 0, {"layer": "whole-self", "mind": "wsai.mind 0.3.0"}),
                    fields, [], KERNEL_SEED, t)
        return cls(mind, body, t, total_energy)

    @property
    def reserve(self) -> int:
        return self.mind.settings.reserve

    def step(self) -> Step:
        """One turn: the mind cycles, the body is perturbed and ticks."""
        self.tick += 1
        owner = []
        # the owner's commitment is given when the mind asks for it: after three cycles at the threshold
        if self.mind.held_at_threshold >= 3 and self.pending_owner:
            actions, self.pending_owner = self.pending_owner, []
            owner = [(a, self.mind.owner(a)) for a in actions]
        report = self.mind.cycle()
        obs = Observation.from_report(report, self.total_energy)
        for f, v in ((FieldTarget.Energetic, obs.energy), (FieldTarget.Informational, obs.coherence),
                     (FieldTarget.Circulatory, obs.circulation), (FieldTarget.Affective, obs.tension)):
            self.body.send(Perturbation(MIND_SOURCE_ID, self.tick, min(max(v, 0.0), 1.0), self.locality,
                                        obs.residue, f))
        before = self.body.mu.density
        # K3: the body tries to condense only when the entity transitions, i.e. when the mind crosses
        expr = self.body.tick(self.tick, transition=bool(report.crossings))
        after = self.body.mu.density
        return Step(self.tick, report, obs, after, after > before, expr, owner)


def write_report(w: WholeSelf, steps: List[Step], seed_path: str, cfg_path: str) -> str:
    t = w.thresholds
    md = ["# The Whole Self: run report\n",
          f"Corpus {seed_path}; thresholds {cfg_path} (coherence_min {t.coherence_min:g}, residue_max "
          f"{t.residue_max:g}, energy_min {t.energy_min:g}, delta_mu {t.delta_mu:g}); energy total "
          f"{w.total_energy}; reserve {w.reserve}.\n",
          "| Step | Regime | Mind mu | Crossings | Energy | Coherence | Residue | Body mu cell | Body condensed |",
          "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    notes = []
    for s in steps:
        o, ids = s.observation, [c.id for c in s.report.crossings]
        md.append(f"| {s.tick} | {s.report.regime} | {s.report.mu.value:.2f} | {', '.join(ids) or '-'} | "
                  f"{o.energy:.2f} | {o.coherence:.2f} | {o.residue:.2f} | {s.mu_cell:.2f} | "
                  f"{'yes' if s.condensed else ''} |")
        notes += [f"- Step {s.tick}: {x}" for x in s.report.warnings]
        notes += [f"- Step {s.tick}: owner action {a}: {out}" for a, out in s.owner]
        if s.report.crossings and not s.condensed:
            notes.append(f"- Step {s.tick}: the mind crossed but the body did not condense "
                         "(its doctrine thresholds were not all met).")
    md += ["\n## Notes\n", *notes, "", "## Groups waiting for the owner to name them\n"]
    md += [f"- **{s.id}** (level {s.level}): {', '.join(s.children)}" for s in w.mind.sorted_store() if s.level > 0]
    md += ["\n## Still waiting to be taken in\n"]
    md += [f"- {s.term} ({s.id})" for s in w.mind.queue]
    md.append(f"\nEnergy total at the end: {w.mind.ledger.total()} (unchanged). "
              f"Body mu cell: {w.body.mu.density:.2f}, id unchanged.")
    return "\n".join(md) + "\n"
