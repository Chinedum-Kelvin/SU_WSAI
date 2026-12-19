"""v0.11 (#1), C16, the Unity: "the Unity is the council, and each Part's voice is weighted by its Pieces'
accord strength (S3)".

What it does
- The realm council keeps its twelve centres (N34) and their judgements (govern.JUDGES). The Unity only
  changes how much each centre's vote counts.
- Each living being of the plane is one Piece of one Part (realm.py). Each Part speaks through one centre
  (CENTRE_OF, Fill). A centre's weight is the summed S3 strength (gravity.strengths) of the Pieces whose
  Parts it speaks for.
- With no beings, or no strength anywhere, all twelve count alike, as before.

Guards (Fill, his to change)
- CAP: no centre carries more than half of the vote, however strong its Parts.
- FLOOR: every centre keeps at least half of its equal share (1/24), so no centre falls silent. Immunity
  guards C, and C is not something any group can outvote into silence.
- Half of the vote is held alike by the twelve, half follows the Parts' strength.
- The pass rule keeps its shape: at least 5 of the 12 centres must speak (yes or no), as before, and the
  weight saying yes must outweigh the weight saying no. The Unity matters only when the centres disagree.

It reads the worlds and changes nothing in them. The council's plain twelve-vote count is still recorded
beside the weighted one.
"""
from __future__ import annotations

from typing import Dict, Iterable

from . import gravity, realm

CENTRES = ("digestion", "respiration", "immunity", "excretion", "reproduction", "musculoskeletal",
           "cardiovascular", "nervous", "endocrine", "instincts", "balance", "emotions")

# Fill: which centre each Part speaks through, read from what each centre does (govern.JUDGES).
CENTRE_OF = {
    "Elders": "balance",  # keeps any one change in proportion
    "Generals": "musculoskeletal",  # holds the structure
    "Administrators": "musculoskeletal",
    "Worshippers": "instincts",  # keeps faith ground apart from machine text
    "Believers": "instincts",
    "Judgers": "immunity",  # guards C
    "Enforcers/Investigators": "immunity",
    "Commanders/Controllers": "endocrine",  # times the crossing
    "Planners/Chargers": "endocrine",
    "Givers": "respiration",  # keeps the energy cycle
    "Traders": "digestion",  # takes in
    "Informants/Intelligence": "nervous",  # relates and signals
    "Teachers/Intellectuals/Sages": "nervous",
    "Mentors/Trainers": "emotions",  # weighs the depth of relationship
    "Servants": "reproduction",  # the school: forms new origins
    "Seekers": "cardiovascular",  # keeps everything joined to the core
    "Helpers": "excretion",  # lets go of what is spent
}

CAP = 0.5  # Fill: the most of the vote one centre may carry
FLOOR = 0.5 / len(CENTRES)  # Fill: the least, half an equal share


def strength_by_centre(sims: Iterable) -> Dict[str, float]:
    out = {c: 0.0 for c in CENTRES}
    for sim in sims:
        S = gravity.strengths(sim)
        for slot, piece in realm.pieces(sim).items():
            out[CENTRE_OF.get(piece["part"], "excretion")] += float(S.get(slot, 0.0))
    return out


def _capped(share: Dict[str, float], cap: float) -> Dict[str, float]:
    """Shares that add to 1 with none above cap; what is cut goes to the rest by their shares (alike if none)."""
    w = dict(share)
    for _ in range(len(w) + 1):
        high = [c for c in w if w[c] > cap + 1e-12]
        if not high:
            break
        fixed = {c: w[c] for c in w if w[c] >= cap - 1e-12}
        for c in fixed:
            fixed[c] = cap
        free = [c for c in w if c not in fixed]
        left = 1.0 - cap * len(fixed)
        free_total = sum(w[c] for c in free)
        for c in free:
            w[c] = left * (w[c] / free_total if free_total > 0 else 1.0 / len(free))
        w.update(fixed)
    return w


def weights(sims: Iterable) -> Dict[str, float]:
    """Each centre's share of the vote; the shares add to 1. Half of the vote is held alike by the twelve
    (so each keeps FLOOR), half follows the Parts' strength; no centre ends above CAP."""
    raw = strength_by_centre(sims)
    total = sum(raw.values())
    n = len(CENTRES)
    if total <= 0:
        return {c: 1.0 / n for c in CENTRES}
    alike = FLOOR * n  # the part of the vote held alike
    by_strength = _capped({c: v / total for c, v in raw.items()}, (CAP - FLOOR) / (1.0 - alike))
    return {c: FLOOR + (1.0 - alike) * by_strength[c] for c in CENTRES}


def tally(votes: Dict[str, str], w: Dict[str, float], quorum: int, yes: str = "yes", no: str = "no") -> Dict:
    """The quorum still counts voices (enough centres must speak); the weights decide between yes and no."""
    y = sum(w[c] for c, v in votes.items() if v == yes)
    nn = sum(w[c] for c, v in votes.items() if v == no)
    spoke = sum(1 for v in votes.values() if v in (yes, no))
    return {"yes_weight": round(y, 4), "no_weight": round(nn, 4), "passed": spoke >= quorum and y > nn}


def report(sims: Iterable) -> Dict:
    sims = list(sims)
    return {"strength": {c: round(v, 3) for c, v in strength_by_centre(sims).items()},
            "weights": {c: round(v, 4) for c, v in weights(sims).items()}}
