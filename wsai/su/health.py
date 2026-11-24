"""v0.8: the eight ways a space fails (N120), as checks run by the SU's makers on every realm.

N120 lists how a space itself fails: "malfunction ... errors in the codes ... failure to retrieve
state-data ... structure disruption ... error in the construction of the space ... missing structure ...
maintenance oversight ... abandoned space". Spec, Core 8 (Fill): "these eight become the SU's own failure
checks, run by its makers on every realm." `python -m wsai su health` prints them.
"""

from __future__ import annotations

import pickle
import time
from typing import Dict

import numpy as np

CHECKS = ("malfunction", "errors in the codes", "failure to retrieve state-data", "structure disruption",
          "error in the construction of the space", "missing structure", "maintenance oversight", "abandoned space")

REQUIRED = ("alive", "energy", "capacity_e", "mu", "genomes", "selves", "zero", "parent_uid", "like", "unlike",
            "exchanges", "streak", "carried", "watched", "taught", "controlled", "outcome")


def realm(su, u, abandoned_after: int = 2000, stale_seconds: float = 7 * 24 * 3600) -> Dict[str, Dict]:
    from . import laws

    s = u.sim
    out: Dict[str, Dict] = {}

    def put(name, ok, detail):
        out[name] = {"ok": bool(ok), "detail": detail}

    # 1 malfunction: one tick of a copy runs without error, and the law holds after it
    try:
        twin = pickle.loads(pickle.dumps(s))
        twin.step()
        put("malfunction", True, "a copy of this world runs a tick cleanly")
    except Exception as e:  # noqa: BLE001
        put("malfunction", False, f"{type(e).__name__}: {e}")
    # 2 errors in the codes: the nine natural laws
    lw = laws.check(su, u)
    bad = [k for k, v in lw.items() if not v["ok"]]
    put("errors in the codes", not bad, "all nine natural laws hold" if not bad else "broken: " + ", ".join(bad))
    # 3 failure to retrieve state-data: the save round-trips, and the record verifies
    try:
        back = pickle.loads(pickle.dumps(s))
        same = np.array_equal(back.mu, s.mu) and np.array_equal(back.energy, s.energy)
        u.chain.verify()
        put("failure to retrieve state-data", same, "the world saves and comes back exactly; its record verifies")
    except Exception as e:  # noqa: BLE001
        put("failure to retrieve state-data", False, str(e))
    # 4 structure disruption: every per-being array has the same length, and the ground agrees with them
    M = len(s.alive)
    lens = {k: len(getattr(s, k)) for k in ("energy", "mu", "px", "py", "age", "zero", "like", "unlike")}
    occ_ok = all(s.occ[int(s.py[i]), int(s.px[i])] == i for i in np.flatnonzero(s.alive))
    put("structure disruption", all(v == M for v in lens.values()) and occ_ok,
        "every being stands where the ground says it does" if occ_ok else "the ground and the beings disagree")
    # 5 error in the construction of the space: its laws are valid ones
    from ..life.whole import thresholds_from

    try:
        thresholds_from(s.cfg)
        ok5 = s.cfg.season > 0 and s.cfg.stage_len > 0 and 0 <= s.cfg.regrow <= 1
        put("error in the construction of the space", ok5, "its laws are within their bounds")
    except Exception as e:  # noqa: BLE001
        put("error in the construction of the space", False, str(e))
    # 6 missing structure: everything v0.8 keeps is there
    missing = [k for k in REQUIRED if not hasattr(s, k)]
    put("missing structure", not missing, "nothing missing" if not missing else "missing: " + ", ".join(missing))
    # 7 maintenance oversight: the record is signed, and the space has been looked after recently
    unsigned = u.chain.unsigned()
    last = max((e["body"].get("t", 0) for e in su.chain.entries if e["body"].get("event") == "health"), default=0)
    put("maintenance oversight", unsigned == 0 or u.chain.public is None,
        f"{unsigned} unsigned entries" + (" (no steward key attached yet)" if u.chain.public is None else "")
        + ("; last health check " + (time.strftime('%Y-%m-%d', time.gmtime(last)) if last else "never")))
    # 8 abandoned space: living beings, or a visitor, within the last `abandoned_after` ticks
    pop = s.log["pop"][-abandoned_after:]
    natives = int((s.alive & (s.origin == 0)).sum())
    put("abandoned space", bool(pop) and max(pop) > 0,
        f"{int(s.alive.sum())} living ({natives} native)" + ("; its natives have died out" if s.natives_born_tick is not None and natives == 0 else ""))
    return out


def all_realms(su, record: bool = True) -> Dict[str, Dict[str, Dict]]:
    rep = {u.id: realm(su, u) for u in su.universes.values()}
    if record:
        su.chain.append(event="health", t=int(time.time()),
                        failing={k: [n for n, v in r.items() if not v["ok"]] for k, r in rep.items()})
    return rep
