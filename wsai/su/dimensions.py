"""v0.11 (#3), B11, dimensions of space and time per realm (N151, N152).

His call (29 November 2026): "B11: 4(40%)&1(15%)&2(15%)&3(15%)5(15%); time dimension and space dimension are
related, where there is 1D space then it is 2D time ...". The numbers are the rebuilt options of decision 11
(docs/decisions_v0.8.md), and percentages are weights in one rule: all the chosen options act together, each
for its share. His clarification: "realms/planes>>multiverse>universe>>domains down to the Pointe; this
scaling only describes space, but the time is also "affected" at all levels but mostly noticed from the
domain up". Pairing (B11): time runs one level above space.

Note: build_plan_v0.11.md row 3 read option 4 as "more directions as a universe refines". That was option 4
of the first list. His numbers refer to the rebuilt list, where option 4 is "time dimension as a realm law
daughters may vary". This module follows the rebuilt list.

Space (options 1, 2, 3 and 5 all keep space by plane, as option (b)):
- The Deep: 2D, four directions. The Middle Realm: 3D, eight directions. The Bright Expanse: 4D, eight
  directions and a jump.
- In a world's 2-D grid a third direction shows as a diagonal step: a move taken at right angles to the
  being's last move goes slantwise (Fill). A fourth shows as a jump over a filled cell, at twice the cost of
  a move (Fill). Moves never exceed the realm's dimension, and every move's cost goes to heat as before, so
  the energy balance holds.

Time, one value per universe from the five weighted options:
- 4 (40%): the universe's time law. A first universe takes its plane's N152 value; a daughter takes its
  mother's, varied by one step at most (Fill).
- 1 (15%): 1D, one way.
- 2 (15%): its plane's N152 value: The Deep 1D, The Middle Realm 2D, The Bright Expanse 3D.
- 3 (15%): rising with the universe's level: 1D at first, up to 4D.
- 5 (15%): by plane only, paired one above the plane's space: 3D, 4D, 5D.
What a time dimension does inside a world is Open (N152 describes it; nothing in the worlds acts on it yet).
"""
from __future__ import annotations

import random
from typing import Dict, Optional

WEIGHTS = {4: 0.40, 1: 0.15, 2: 0.15, 3: 0.15, 5: 0.15}  # his B11
TIME_MAX = 5
N152 = {1: "a unidirectional flow with multiple parallels", 2: "a bi-directional flow with multiple parallels",
        3: "a bi-directional flow with occasional time-parallel slips", 4: "a multi-directional flow with multiple centres"}


def space_of(plane) -> int:
    return 2 + int(plane.rank)  # The Deep 2, The Middle Realm 3, The Bright Expanse 4


def directions(space: int) -> int:
    return {1: 2, 2: 4, 3: 8}.get(int(space), 8)  # 4D and up: eight and a jump


def plane_time(plane) -> int:
    return 1 + int(plane.rank)  # N152 by plane


def time_law(plane, seed: int, mother_law: Optional[int] = None) -> int:
    """Option 4: a realm law that daughters may vary (N1 descent)."""
    if mother_law is None:
        return plane_time(plane)
    step = random.Random(seed ^ 0x7D1).choice((-1, 0, 0, 1))  # Fill: one step at most, mostly kept
    return max(1, min(TIME_MAX, int(mother_law) + step))


def time_of(plane, law: int, level: int) -> Dict:
    opts = {4: int(law), 1: 1, 2: plane_time(plane), 3: min(4, 1 + int(level)), 5: space_of(plane) + 1}
    value = sum(WEIGHTS[k] * v for k, v in opts.items())
    return {"time": max(1, min(TIME_MAX, int(round(value)))), "blend": round(value, 2), "options": opts}


def update(u, plane) -> Dict:
    """Set the universe's time dimension from the weighted rule (its level may have risen)."""
    from dataclasses import replace

    t = time_of(plane, getattr(u.sim.cfg, "time_law", plane_time(plane)), u.level())
    if t["time"] != getattr(u.sim.cfg, "time_dim", 1):
        u.sim.cfg = replace(u.sim.cfg, time_dim=t["time"])
        u.chain.append(event="time dimension", time=t["time"], blend=t["blend"])
    return t


def report(u, plane) -> Dict:
    c = u.sim.cfg
    space = int(getattr(c, "space_dim", 2))
    t = time_of(plane, getattr(c, "time_law", plane_time(plane)), u.level())
    return {"space": space, "directions": directions(space), "jump": space >= 4,
            "moves_on": bool(getattr(c, "dimension_moves", False)),
            "time": int(getattr(c, "time_dim", 1)), "time_law": int(getattr(c, "time_law", plane_time(plane))),
            "blend": t["blend"], "pairing_gap": int(getattr(c, "time_dim", 1)) - space}
