"""v0.9: new physics born in universes, in the owner's order.

His goal (29 November 2026): "I actually have the goal that in some universes within any of the realms in
the SU there will be new physics/maths/science/etc born and functioning."
His order (29 November 2026): "new should be instantianted/emerge/born first from N3; processed fromN2;
then with/in/through N1 it manifests/fully_forms."
His test (confirmed 29 November 2026): N19 Condition 11 with P28 and P37: a new law keeps at least one
identity-defining invariant of its source, the invariant being the natural laws all realms share (P28),
and it is a possibility realised, not invented from nothing (P37).

How it is built (Fill, from the v0.9 proposal; the numbers are the plane's `law_sigma` and the council's):

- **Seeding (the ground N1 works on).** A universe whose natives are alive seeds a daughter, sooner the
  higher its level (SU._maybe_birth). The daughter's own realm laws (REALM_LAWS) are its mother's, each
  varied a little: value x e^(g), with g drawn from a normal curve of spread `law_sigma`, from the
  daughter's own founding seed. Its natural laws are its mother's exactly (P28: "share the same NATURAL
  LAWS").
- **N3, born.** A varied value that lies outside every value that realm law has had in any universe so
  far is a possibility first reached (P37 with N108): a law born.
- **N2, processed.** A law born goes before the realm council of twelve as a disclosed proposal, and is
  tested against Condition 11: the daughter must keep every natural law of its mother unchanged.
- **N1, manifest.** If both pass, the daughter lives by the new law and passes it on to its own daughters.
  If either fails, the daughter takes its mother's value for that law, and the record says so.

Every step is written to the daughter's chain and the SU's chain ("new law"). Energy is not touched: a
daughter universe starts from bare ground, as every universe does.
"""

from __future__ import annotations

import math
import random
from dataclasses import replace
from typing import Dict, Optional, Tuple

from . import govern

# the realm's own laws that a daughter's may differ in (all are realm laws the council governs)
REALM_LAWS = ("regrow", "harm_scale", "cost_live", "cost_move", "season", "stage_len", "max_age")
INTEGER_LAWS = ("season", "stage_len", "max_age")


def widen_range(su, cfg) -> None:
    """Record every value each realm law has had, so a value beyond them all can be recognised (N3)."""
    for k in REALM_LAWS:
        v = float(getattr(cfg, k))
        lo, hi = su.law_range.get(k, (v, v))
        su.law_range[k] = (min(lo, v), max(hi, v))


def condition_11(mother_cfg, daughter_cfg) -> bool:
    """N19 Condition 11 with P28: the daughter keeps the natural laws of its source unchanged."""
    return all(getattr(mother_cfg, k, None) == getattr(daughter_cfg, k, None) for k in govern.NATURAL_FIELDS)


def daughter_laws(su, plane, mother, cfg, seed: int, uid: str) -> Tuple[object, Optional[Dict]]:
    """The daughter's laws: its mother's, varied (N1); any value first reached is born (N3) and goes
    through the council and Condition 11 (N2) before it manifests."""
    m = mother.sim.cfg
    r = random.Random(seed ^ 0x5EED_0009)
    sigma = float(getattr(plane, "law_sigma", 0.05))
    varied = {}
    for k in REALM_LAWS:
        v = float(getattr(m, k)) * math.exp(r.gauss(0.0, sigma))
        varied[k] = max(1, int(round(v))) if k in INTEGER_LAWS else round(v, 6)
    # the daughter keeps everything of its mother's (natural laws included), except what the seed draws
    # for every universe (native_after, world_coherence_min) and its varied realm laws
    daughter = replace(m, native_after=cfg.native_after, world_coherence_min=cfg.world_coherence_min, **varied)
    first = {}
    for k, v in varied.items():
        lo, hi = su.law_range.get(k, (float(getattr(m, k)), float(getattr(m, k))))
        if v < lo or v > hi:
            first[k] = v
    if not first:
        return daughter, None
    current = {k: getattr(m, k) for k in first}
    proposal = {"kind": "plane_laws", "plane": plane.name, "set": dict(first), "scope": "daughter",
                "source": f"first reached in {uid}, seeded by {mother.id}",
                "evidence": "N3: a value no universe had reached"}
    verdict = su.council.vote(proposal, current)
    kept = condition_11(m, daughter)
    manifest = verdict.passed and kept
    if not manifest:
        daughter = replace(daughter, **current)
    born = {
        "universe": uid, "mother": mother.id, "laws": dict(first),
        "range_before": {k: list(su.law_range.get(k, (current[k], current[k]))) for k in first},
        "mother_values": current,
        "council": verdict.as_dict(), "condition_11": kept, "manifest": manifest,
    }
    return daughter, born


def report(su) -> Dict:
    born = list(getattr(su, "born_laws", []))
    return {
        "law_descent": bool(getattr(su, "law_descent", False)),
        "universes": len(su.universes),
        "seeded": sum(1 for u in su.universes.values() if getattr(u, "mother", None)),
        "laws_born": len(born),
        "laws_manifest": sum(1 for b in born if b["manifest"]),
        "ranges": {k: [round(a, 4), round(b, 4)] for k, (a, b) in getattr(su, "law_range", {}).items()},
        "born": born,
    }
