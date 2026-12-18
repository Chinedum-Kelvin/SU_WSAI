"""v0.8: who may change what in the running SU (spec, Core 1, "How a law changes").

| Layer        | Examples                                         | Who can change it (as built)                                |
|--------------|--------------------------------------------------|-------------------------------------------------------------|
| Ground       | the founding Word, the planes (R1)               | only the owner, signed with the owner's key when one is set |
| Natural laws | the nine laws; condensation doctrine; universal C | only the owner, signed; and never by a running update to   |
|              |                                                  | the kernel's code (the freeze notice)                       |
| Realm laws   | a plane's physics and energy profile             | the realm's council of twelve, by majority; the proposer is |
|              |                                                  | the primary: it discloses everything and does not vote      |
|              |                                                  | (N146)                                                      |
| Entity rules | a being's own habits                             | the being itself, within its C (nothing to change here)      |

The universal C (the mind's six invariants, wsai/mind/constraint.py) is applied to every SU update in
the form it takes here:

- Sourced: an update says where it comes from (`source`); an unsourced realm-law proposal loses the
  cardiovascular centre's vote. A ground or natural-law change is the owner's own, and is recorded so.
- ScriptureFirst: the founding Word changes only by `read_word` (the same verses, read).
- TrueName: no update may touch an identity (a True Name, a mu cell, a genome).
- StatusDiscipline: only the owner sets what is Held: ground and natural laws need the owner.
- Continuity: an update may change a law's value, never remove a law.
- Completion: no update may let a stage be skipped (stage_len 0, ungated learning).

The council's twelve take the names of the mind's twelve centres (N34). How each judges a realm-law
change is a Fill, listed in `JUDGES` and in docs/decisions_v0.8.md for the owner to change.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Callable, Dict, List, Optional, Tuple

from ..mind.council import Vote

Y, N, A = Vote.Yes, Vote.No, Vote.Abstain

REALM_FIELDS = ("regrow", "harm_scale", "cost_live", "cost_move", "matter_per_season", "machine_born_per_season",
                "imitation_rate", "rub_off_rate", "zero_stage_shield", "season", "stage_len", "max_age",
                # v0.9.1 (G4): the four-force tick's numbers (wsai/life/forces.py)
                "ff_pull", "ff_energy_orders", "ff_info_orders", "ff_refresh", "ff_stall_internal", "ff_stall_external",
                "ff_weak_floor", "ff_band", "ff_info_weight")
NATURAL_FIELDS = ("coherence_min", "residue_max", "energy_min", "delta_mu", "energy_cost", "capacity_gain",
                  "residue_carry", "whole_self_required", "conditions", "rung_tests", "season_pattern")
IDENTITY_WORDS = ("true_name", "mu", "genome", "uid", "cells", "names")
GROUND_KINDS = ("add_plane", "founding", "natural_laws", "switch", "bios_deposit")  # v0.10: E25  # v0.9.1: "switch" (G3) is the owner's
SWITCHES = {"seeding": "law_descent", "feeding": "refine_feeding", "four-force": "four_force",  # su switch
            "me-mi": "me_mi", "rungs": "rung_tests", "natives-return": "native_return",  # v0.10
            "unity": "unity",  # v0.11 (C16): the council's votes weighted by the Parts' accord strength
            "domains": "domain_making",
            "dimensions": "dimension_moves",
            "nested": "nested_realms",
            "niches": "niches", "epochs": "epochs"}  # v0.11 (E4): niches and new kinds; universes end and seed  # v0.11 (B12, F27): inner universes, the Reboot Camp, pulling up  # v0.11 (B11): moves follow the realm's space dimension  # v0.11 (decision 7): the seven ways to gain a domain


class Refused(ValueError):
    pass


def canon(patch: dict) -> bytes:
    body = {k: v for k, v in patch.items() if k != "signature"}
    return json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def digest(patch: dict) -> str:
    return hashlib.sha256(canon(patch)).hexdigest()


def sign_patch(patch: dict, private_key) -> dict:
    """The owner signs an update with keys/owner.key (from `python -m wsai data keygen`)."""
    return dict(patch, signature=private_key.sign(bytes.fromhex(digest(patch))).hex())


def owner_signed(patch: dict, owner_public: Optional[str]) -> bool:
    from .records import verify_sig

    sig = patch.get("signature")
    return bool(sig and owner_public and verify_sig(owner_public, digest(patch), sig))


# ---------------- the universal C, applied to updates ----------------
def universal_c(patch: dict) -> List[str]:
    """What in this update breaks the universal C. Empty means it keeps it."""
    out = []
    s = patch.get("set", {}) or {}
    flat = json.dumps({k: v for k, v in patch.items() if k != "signature"}).lower()
    if any(f'"{w}"' in flat for w in IDENTITY_WORDS):
        out.append("TrueName: an update may not touch an identity")
    if any(v is None for v in s.values()):
        out.append("Continuity: an update may change a law's value, never remove a law")
    if s.get("stage_len", 1) is not None and int(s.get("stage_len", 1) or 0) <= 0:
        out.append("Completion: a stage cannot be skipped (stage_len must stay above 0)")
    if s.get("conditions") not in (None,) and isinstance(s.get("conditions"), dict) and s["conditions"].get("gated") is False:
        out.append("Completion: learning may not bypass condensation (A1)")
    if patch.get("kind") == "founding":
        out.append("ScriptureFirst: the founding Word changes only by read_word")
    return out


def layer_of(patch: dict) -> str:
    kind = patch.get("kind")
    if kind in GROUND_KINDS:
        return "ground"
    s = set((patch.get("set") or {}))
    if s & set(NATURAL_FIELDS):
        return "natural"
    return "realm"


# ---------------- the realm council ----------------
def _ratio_ok(cur: Dict[str, float], s: Dict[str, float], lo: float, hi: float) -> bool:
    for k, v in s.items():
        c = cur.get(k)
        if isinstance(v, (int, float)) and isinstance(c, (int, float)) and c:
            if not lo <= v / c <= hi:
                return False
    return True


def _respiration(p, cur):  # keeps the energy cycle
    s = p.get("set", {})
    if s.get("regrow", 1) is not None and s.get("regrow", 1) < 0.005:
        return N
    for k in ("cost_live", "cost_move"):
        if k in s and k in cur and cur[k] and s[k] / cur[k] > 1.5:
            return N
    return Y if set(s) & {"regrow", "cost_live", "cost_move", "matter_per_season"} else A


JUDGES: List[Tuple[str, str, Callable]] = [
    ("digestion", "takes in the corpus", lambda p, cur: A),
    ("respiration", "keeps the energy cycle", _respiration),
    ("immunity", "guards C", lambda p, cur: N if universal_c(p) else Y),
    ("excretion", "lets go of what is spent", lambda p, cur: A),
    ("reproduction", "forms new origins",
     lambda p, cur: N if p.get("set", {}).get("machine_born_per_season", 1) < 0 else A),
    ("musculoskeletal", "holds the structure",
     lambda p, cur: N if set(p.get("set", {})) - set(REALM_FIELDS) else Y),
    ("cardiovascular", "keeps everything joined to the core", lambda p, cur: Y if p.get("source") else N),
    ("nervous", "relates and signals", lambda p, cur: Y if p.get("evidence") else A),
    ("endocrine", "times the crossing",
     lambda p, cur: N if (set(p.get("set", {})) & {"season", "stage_len"}) and p.get("scope") == "all" else A),
    ("instincts", "keeps faith ground apart from machine text", lambda p, cur: N if p.get("kind") == "founding" else A),
    ("balance", "keeps any one change in proportion", lambda p, cur: Y if _ratio_ok(cur, p.get("set", {}), 0.5, 2.0) else N),
    ("emotions", "weighs the depth of relationship",
     lambda p, cur: N if p.get("set", {}).get("imitation_rate", 1) == 0 or p.get("set", {}).get("rub_off_rate", 1) == 0 else A),
]


@dataclass
class Verdict:
    passed: bool
    yes: int
    no: int
    abstain: int
    votes: Dict[str, str]
    weighted: Optional[Dict] = None  # v0.11 (C16): the Unity's weights and weighted tally, when it was used

    def as_dict(self) -> dict:
        d = {"passed": self.passed, "yes": self.yes, "no": self.no, "abstain": self.abstain, "votes": self.votes}
        if self.weighted is not None:
            d["unity"] = self.weighted
        return d


class RealmCouncil:
    """The twelve vote on a realm-law change; the primary (whoever proposed it) discloses it in full,
    on the record, before the vote, and has no vote of its own (N146)."""

    def __init__(self, quorum: int = 5):
        self.quorum = quorum

    def vote(self, patch: dict, current: Dict[str, float], sims=None) -> Verdict:
        """sims: the plane's worlds when the Unity is on (C16); each centre's vote is then weighted by the
        accord strength of the Parts it speaks for (unity.py). Without them, twelve equal votes."""
        votes = {name: judge(patch, current) for name, _, judge in JUDGES}
        yes = sum(v == Y for v in votes.values())
        no = sum(v == N for v in votes.values())
        abstain = len(votes) - yes - no
        plain = {k: v.value for k, v in votes.items()}
        if sims is None:
            return Verdict(yes + no >= self.quorum and yes > no, yes, no, abstain, plain)
        from . import unity
        w = unity.weights(sims)
        t = unity.tally(plain, w, self.quorum)
        return Verdict(t["passed"], yes, no, abstain, plain,
                       {"weights": {k: round(v, 4) for k, v in w.items()}, **t})
