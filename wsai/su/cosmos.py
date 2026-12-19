"""The SU as a running multiverse (v0.6).

What it follows (SU Specification v0.1 and the owner's story of 24 November 2026):

- "the moment I click SU start, the universe begins and just starts running on its own.
  Anything I do, anything I add later will just be an update." -> `SU.start` once; then
  `SU.advance` forever; changes only through `SU.update`, which is recorded.
- R1: the three spaces of the cycle are the planes: creative (spiritual, heaven), configurative
  (metaphysical, earth: where the Dream Door opens) and consumptive (material, hell).
- "In each plane of existence there are many universes ... each universe is running on its own."
  Each universe is a v0.5 world with its own laws, its own local time and its own pace. No
  universe sees another's clock (Framework 8.1). Universes are unfolded only when needed: a
  plane holds an endless row of seeds and opens the next one on its own schedule (bounded
  infinity, spec "Infinity within bounds").
- "After a certain number of iterations per universe, unique to each universe, life forms are
  born inside of them" -> R3: each world refines from bare ground; natives form after its own
  number of condensations; gates open in the owner's order.
- "as life forms keep on evolving they are also developing the system ... which is also
  developing them" -> a universe's level is its own refinement plus the identity (mu) of the
  life in it; its level raises the rung its beings can reach and opens its portal.
- "someone can grow and get to the highest level in their own universe and move to another
  universe or to another higher realm" -> crossings: sufficiency (rung at the universe's
  ceiling), continuity (True Name intact), completion (recent stages all condensed). A being at
  the top rung of the highest plane leaves the SU: only its I goes on (Decided, tension 5);
  its energy stays behind as heat.
- The foundation is the Word: every universe's seed is the hash of its founding verse.

Energy: every universe keeps its own ledger, checked every tick. Energy carried by a crossing
being is exported from one ledger and imported into the next; `SU.check_energy` proves the
totals match across the whole SU.
"""

from __future__ import annotations

import pickle
import random
import time
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np

from ..life.life import CROSSED, LifeConfig, Simulation
from . import govern
from .records import Chainlet, Signer, cross_check
from .word import FOUNDING, read_founding, seed_from

RUNGS = ("Revival", "Rebirth", "Military", "Business", "Government", "Academia", "Politics", "Ministry",
         "World", "Society", "Family", "Marriage")  # N48, rung 0 to 11
CONDENSATIONS_PER_RUNG = 3
MU_PER_LEVEL = 0.05  # each 0.05 of mean identity in the living adds one level
PORTAL_LEVEL = 4
COMPLETION_STREAK = 3

# Fill (the owner may change these by update): each plane's laws, around the v0.5 world.
EARTH = dict(width=40, height=40, capacity=600, patches=(6, 8), regrow=0.04)


@dataclass
class Plane:
    name: str
    title: str  # what a player sees
    meaning: str  # what it is (R1)
    rank: int  # 0 lowest
    profile: dict
    first_universes: int = 1
    max_active: int = 3
    birth_every: int = 6000  # ticks of its first universe between new universes
    law_sigma: float = 0.05  # v0.9 (N1): how far a daughter universe's own laws vary from its mother's (Fill)


def default_planes() -> Dict[str, Plane]:
    return {
        "consumptive": Plane("consumptive", "The Deep", "consumptive space: material, hell (P32)", 0,
                             dict(EARTH, regrow=0.03, harm_scale=1.5, season=120)),
        "configurative": Plane("configurative", "The Middle Realm", "configurative space: metaphysical, earth (P32); "
                               "the earth-type realm where humans enter (P34)", 1, dict(EARTH), first_universes=2),
        "creative": Plane("creative", "The Bright Expanse", "creative space: spiritual, heaven (P32)", 2,
                          dict(EARTH, regrow=0.05, harm_scale=0.5, season=180)),
    }


SYL = ["el", "ar", "in", "the", "sa", "lo", "mir", "ka", "ven", "or", "da", "ri", "na", "tal", "eth", "us", "ion", "ae"]


def name_from(seed: int) -> str:
    r = random.Random(seed)
    s = "".join(r.choice(SYL) for _ in range(r.randint(2, 3)))
    return s[:1].upper() + s[1:]


def _dims():
    from . import dimensions

    return dimensions


def laws_for(plane: Plane, seed: int) -> LifeConfig:
    """A universe's own laws: its plane's profile, varied by its founding seed."""
    r = random.Random(seed)
    base = LifeConfig(**{"whole_self_required": True, "rub_off_rate": 0.02, "zero_stage_shield": 0.5,
                         "refine_feeding": True,  # v0.9 (E1b): refinement makes living cheaper, feeding fuller
                         "four_force": True,  # v0.9.1 (Part D, decision 9 (b)): the four-force tick
                         "me_mi": True,  # v0.10 (B8): food enters as Me, becomes Mi at the next phase
                         "rung_tests": True,  # v0.10 (A4): the rung tests gate the rungs for everyone
                         "native_return": True,  # v0.10 (B14): natives arise again after this universe's seasons
                         "dimension_moves": True,  # v0.11 (B11): moves follow the realm's space dimension
                         "niches": True,  # v0.11 (E4): niches on the Pointe grid, new kinds by variation and combination
                         **plane.profile})  # v0.8: every SU world requires a Whole Self to refine
    return replace(base,
                   season=int(base.season * r.uniform(0.8, 1.25)),
                   stage_len=int(base.stage_len * r.uniform(0.85, 1.2)),
                   native_after=r.randint(2, 4),
                   native_return_seasons=r.randint(2, 5),  # B14: "a set number of seasons decided by the universe"
                   space_dim=_dims().space_of(plane),  # B11: space by plane
                   time_law=_dims().time_law(plane, seed),  # B11 option 4 (a daughter's is set from its mother's)
                   time_dim=_dims().time_of(plane, _dims().time_law(plane, seed), 0)["time"],
                   world_coherence_min=round(r.uniform(0.76, 0.84), 3))


@dataclass
class Universe:
    id: str
    plane: str
    index: int
    title: str
    seed: int
    word: dict
    pace: float
    sim: Simulation
    chain: Chainlet
    born_at: float  # SU wall-clock seconds since genesis (for display only; no shared clock inside)
    seen: Dict[str, int] = field(default_factory=dict)  # events already recorded
    mother: Optional[str] = None  # v0.9 (N1): the universe that seeded this one, if any
    # v0.10 (E25, his call of 29 November 2026: "Build the empty class; only your signed update can deposit
    # into it"). Bios and zoe: a class above I-E that no being can make, buy or take. It starts empty and
    # only the owner's signed `bios_deposit` adds to it. It is not energy and enters no ledger. The software
    # models the effect only and claims nothing about the life itself.
    bios: float = 0.0
    last_seeded: int = 0  # v0.9: this universe's own tick when it last seeded a daughter
    domains: Dict = field(default_factory=dict)  # v0.11 (decision 7): who holds which cells, and covenants
    host: Optional[str] = None  # v0.11 (B12): the universe this one sits inside, if it is an inner universe

    # ---- co-development (the owner's story) ----
    def life_mu(self) -> float:
        """The identity the life in this universe has gathered, on average per being."""
        s = self.sim
        return float(s.mu[s.alive].mean()) if s.alive.any() else 0.0

    def level(self) -> int:
        """The universe's own refinement plus how far its life has come (Fill)."""
        return self.sim.world_condensations // 4 + int(self.life_mu() / MU_PER_LEVEL)

    def ceiling(self) -> int:
        return min(len(RUNGS) - 1, 1 + self.level() // 2)

    def has_natives(self) -> bool:
        return self.sim.natives_born_tick is not None

    def portal_open(self) -> bool:
        return self.has_natives() and self.level() >= PORTAL_LEVEL

    def rung_of(self, slot: int) -> int:
        """Owner, 24 November 2026: "they can climb as high as each universe allows or is possible
        for the universe." A being's rung never passes its universe's ceiling; its light (mu) keeps
        growing, and to rise further it must cross somewhere higher."""
        from .measures import progress

        earned = int(progress(self.sim, slot)) // CONDENSATIONS_PER_RUNG  # A2: the rung reads progress
        rung = min(len(RUNGS) - 1, earned, self.ceiling())
        if getattr(self.sim.cfg, "rung_tests", False):  # v0.8 option: N48's "what moves you up", rung by rung
            from .measures import tested_rung

            rung = min(rung, tested_rung(self.sim, slot))
        return rung

    def summary(self) -> dict:
        s = self.sim
        alive = s.alive
        origins = np.bincount(s.origin[alive], minlength=6).tolist() if alive.any() else [0] * 6
        return {"id": self.id, "title": self.title, "plane": self.plane, "tick": s.tick, "pace": self.pace,
                "founding": self.word["ref"], "word_read": self.word["read"], "level": self.level(),
                "ceiling": self.ceiling(), "ceiling_name": RUNGS[self.ceiling()], "portal": self.portal_open(),
                "population": int(alive.sum()), "natives": origins[0], "foreigners": int(sum(origins[1:])),
                "world_condensations": s.world_condensations, "natives_born_tick": s.natives_born_tick,
                "gates": dict(s.gate_opened), "season": "bright" if s.world.b_good else "dark",
                "records": len(self.chain.entries), "bios": float(getattr(self, "bios", 0.0)),
                "seasons_without_natives": int(getattr(s, "seasons_without_natives", 0))}


def true_name(universe_id: str, uid: int, genome: dict) -> str:
    import hashlib

    h = hashlib.sha256()
    h.update(f"{universe_id}:{uid}".encode())
    h.update(np.asarray(genome["W1"], dtype=np.float64).tobytes())
    h.update(np.asarray(genome["W2"], dtype=np.float64).tobytes())
    return h.hexdigest()


def genome_hash(genome: dict) -> str:
    import hashlib

    h = hashlib.sha256()
    h.update(np.asarray(genome["W1"], dtype=np.float64).tobytes())
    h.update(np.asarray(genome["W2"], dtype=np.float64).tobytes())
    return h.hexdigest()


class SU:
    """The whole Simulated Universe. Start it once; after that it only runs and is updated."""

    VERSION = "0.11"
    WITNESS_EVERY = 400  # ticks of a universe between its witnessings (v0.8, Core 9)

    SU_FLAGS = ("law_descent", "unity", "domain_making", "nested_realms", "epochs")  # switches that live on the SU, not in a world

    def __init__(self):
        self.planes: Dict[str, Plane] = {}
        self.universes: Dict[str, Universe] = {}
        self.founding: List[dict] = []
        self.chain = Chainlet("SU")
        self.started = 0.0
        self.exited: List[dict] = []  # beings who left the SU by its top (only their I goes on)
        self.crossings: List[dict] = []
        self.outflow = 0.0  # energy that left with twins waking up on earth
        self.identities: Dict[int, dict] = {}  # id(rec) -> True Name record, for crossing continuity
        self.names: Dict[Tuple[str, int], dict] = {}  # (universe, uid) -> identity carried in
        self.updates: List[dict] = []
        self.council = govern.RealmCouncil()
        self.owner_public: Optional[str] = None  # the owner's public key, if one was set at start
        self._signer: Optional[Signer] = None  # the steward key; never saved inside the SU
        # v0.9: new physics (the owner's order, 29 November 2026: born from N3, processed through N2,
        # manifest through N1). See _open_universe and physics.py.
        self.law_descent = True  # universes seed daughters whose laws vary from their own (N1)
        self.unity = True  # v0.11 (C16): the realm council's votes weighted by the Parts' accord strength
        self.domain_making = True  # v0.11 (decision 7): beings gain domains by the seven ways at each season
        self.nested_realms = True  # v0.11 (B12, F27): the Reboot Camp, and beings pulling their old system up
        self.epochs = True  # v0.11 (E4 O6): a universe empty for long ends and seeds a daughter with its energy
        self.switches: Dict[str, bool] = {}  # v0.9.1 (G3): world switches the owner set; new universes keep them
        self.law_range: Dict[str, Tuple[float, float]] = {}  # every value each realm law has had (N3)
        self.born_laws: List[dict] = []  # laws first reached in a daughter, and what became of them
        # decision 18 (b): an emergency freeze, signed by the owner and recorded with its reason. A host
        # action like sleep: while it holds, no universe moves on; nothing is said or done to any being (A2).
        self.frozen: Optional[dict] = None
        self.freeze_seen: List[str] = []  # digests of every freeze or thaw applied: a signature counts once

    def __getstate__(self):
        d = dict(self.__dict__)
        d["_signer"] = None
        return d

    def __setstate__(self, d):
        self.__dict__.update(d)

    def attach_signer(self, signer: Optional[Signer]) -> None:
        """From now on every record entry is signed with the steward key (Core 9)."""
        self._signer = signer
        self.chain.attach(signer)
        for u in self.universes.values():
            u.chain.attach(signer)

    def chains(self) -> List[Chainlet]:
        return [self.chain] + [u.chain for u in self.universes.values()]

    # ---------------- genesis ----------------
    @staticmethod
    def start(source=None, planes: Optional[Dict[str, Plane]] = None, founding_ids: List[str] = FOUNDING,
              signer: Optional[Signer] = None, owner_public: Optional[str] = None) -> "SU":
        """SU start. The Word is read (or, offline, addressed), the planes are laid down, and each
        plane opens its first universes. From here it runs on its own."""
        su = SU()
        su.planes = planes or default_planes()
        su.founding = read_founding(source, founding_ids)
        su.started = time.time()
        su.owner_public = owner_public
        su.attach_signer(signer)
        su.chain.append(event="genesis", owner_public=owner_public, steward_public=signer.public if signer else None, version=SU.VERSION, planes=list(su.planes),
                        founding=[{k: w[k] for k in ("id", "ref", "sha256", "read")} for w in su.founding],
                        word_read=all(w["read"] for w in su.founding))
        for p in sorted(su.planes.values(), key=lambda p: p.rank):
            for _ in range(p.first_universes):
                su._open_universe(p.name)
        return su

    def _plane_universes(self, plane: str) -> List[Universe]:
        return sorted((u for u in self.universes.values()  # v0.11: inner and ended universes are not in the row
                       if u.plane == plane and getattr(u, "host", None) is None and not getattr(u, "ended", False)),
                      key=lambda u: u.index)

    def _open_universe(self, plane: str, mother: Optional[Universe] = None) -> Universe:
        p = self.planes[plane]
        index = sum(1 for v in self.universes.values()  # v0.11: ended universes keep their numbers
                    if v.plane == plane and getattr(v, "host", None) is None)
        word = self.founding[(index * 7 + p.rank * 13) % len(self.founding)]
        seed = seed_from(word["sha256"], plane, str(index))
        cfg = laws_for(p, seed)
        uid = f"{plane}:{index}"
        born = None
        if mother is not None:  # v0.9: new physics (physics.py): N1 descent, N3 first reached, N2 the council
            from . import physics

            cfg, born = physics.daughter_laws(self, p, mother, cfg, seed, uid)
        if mother is not None:  # v0.11 (B11 option 4): a daughter's time law comes from its mother's, varied
            law = _dims().time_law(p, seed, getattr(mother.sim.cfg, "time_law", _dims().plane_time(p)))
            cfg = replace(cfg, time_law=law, time_dim=_dims().time_of(p, law, 0)["time"])
        if getattr(self, "switches", None):  # v0.9.1: what the owner switched holds in every universe opened later
            cfg = replace(cfg, **self.switches)
        u = Universe(uid, plane, index, name_from(seed), seed, word, round(random.Random(seed).uniform(0.6, 1.6), 2),
                     Simulation(cfg, seed % (2 ** 32), where=uid), Chainlet(uid), time.time() - self.started,
                     mother=mother.id if mother is not None else None)
        u.chain.attach(self._signer)
        u.chain.append(event="universe opened", plane=plane, index=index, founding=word["ref"],
                       founding_sha256=word["sha256"], seed=seed, title=u.title,
                       mother=u.mother)
        self.universes[uid] = u
        self.chain.append(event="universe opened", universe=uid, founding=word["ref"], mother=u.mother)
        if getattr(self, "law_range", None) is not None:
            from . import physics

            physics.widen_range(self, cfg)
        if born:
            self.born_laws.append(born)
            u.chain.append(event="new law", **born)
            self.chain.append(event="new law", **born)
        return u

    # ---------------- running ----------------
    def advance(self, u: Universe, ticks: int) -> None:
        if getattr(self, "frozen", None):  # decision 18 (b): frozen, as in sleep, no time passes inside
            return
        if getattr(u, "ended", False):  # v0.11 (O6): an ended universe stays on the record; nothing happens in it
            return
        for _ in range(ticks):
            u.sim.step()
            self._record_events(u)
            if u.sim.tick % 20 == 0:
                self.cross_from(u)
            if u.sim.tick % u.sim.cfg.season == 0:
                self._record_season(u)
                _dims().update(u, self.planes[u.plane])  # B11 option 3: time rises with the universe's level
                if getattr(self, "domain_making", False):
                    from . import domains

                    domains.season(u)
                if getattr(self, "nested_realms", False):
                    from . import nested

                    nested.season(self, u)
                if getattr(self, "epochs", False):  # v0.11 (E4 O6): universes end and seed
                    from . import niches

                    if niches.epoch_season(self, u):
                        return
            if u.sim.tick % self.WITNESS_EVERY == 0:
                self.witness(u)
        self._maybe_birth(u)

    def round(self, base_ticks: int = 50) -> None:
        """One round for the host: every open universe moves on by its own pace."""
        for u in list(self.universes.values()):
            self.advance(u, max(1, int(round(base_ticks * u.pace))))

    def _record_events(self, u: Universe) -> None:
        ev = u.sim.events
        k = u.seen.get("events", 0)
        for e in ev[k:]:
            u.chain.append(**{kk: (vv if not isinstance(vv, (np.floating, np.integer)) else vv.item()) for kk, vv in e.items()})
        u.seen["events"] = len(ev)

    def _record_season(self, u: Universe) -> None:
        """At each season turn a universe writes its genealogy and its library into its own chain,
        as a count and a hash (the full lists stay in the world; the chain proves they were not changed)."""
        import hashlib
        import json as _json

        s = u.sim
        gen = sorted(s.parent_uid.items())
        u.chain.append("genealogy", tick=s.tick, links=len(gen),
                       sha256=hashlib.sha256(_json.dumps(gen).encode()).hexdigest())
        lib = [(int(s.uid[i]), int(s.total_condensations(int(i)))) for i in np.flatnonzero(s.alive)]
        u.chain.append("library", tick=s.tick, beings=len(lib), condensations=int(sum(c for _, c in lib)),
                       kernel_condensations=int(s.selves.kernel_condensations), refused=int(s.selves.refused),
                       exchanges=dict(s.exchanges),
                       sha256=hashlib.sha256(_json.dumps(lib).encode()).hexdigest())

    def witness(self, u: Universe) -> None:
        """Universes check one another (CRIEIS 7.4): u records the SU chain's head and its neighbour's,
        and the SU chain records u's head."""
        if getattr(u, "host", None) is not None:  # v0.11: an inner universe and its host witness each other
            u.chain.witness(self.chain)
            u.chain.witness(self.universes[u.host].chain)
            self.chain.witness(u.chain)
            return
        row = self._plane_universes(u.plane)
        k = row.index(u)
        u.chain.witness(self.chain)
        if len(row) > 1:
            u.chain.witness(row[(k + 1) % len(row)].chain)
        self.chain.witness(u.chain)

    def _maybe_birth(self, u: Universe) -> None:
        if getattr(u, "host", None) is not None:  # v0.11: an inner universe seeds no daughters
            return
        p = self.planes[u.plane]
        row = self._plane_universes(u.plane)
        if not getattr(self, "law_descent", False):  # v0.8: the plane's first universe opens the next on a timer
            if u is row[0] and len(row) < p.max_active and u.sim.tick >= p.birth_every * len(row):
                self._open_universe(u.plane)
            return
        # v0.9 (N1): any universe whose natives are alive seeds a daughter, sooner the higher its level
        if len(row) >= p.max_active or not (u.sim.alive & (u.sim.origin == 0)).any():
            return
        if u.sim.tick - getattr(u, "last_seeded", 0) >= p.birth_every / (1 + u.level()):
            if self._open_universe(u.plane, mother=u) is not None:
                u.last_seeded = u.sim.tick  # v0.9.1: only once a daughter has opened

    # ---------------- crossings (ascent) ----------------
    def higher(self, v: Universe, than: Universe) -> bool:
        """Owner, 24 November 2026: "for any being climbing it is assumed they are climbing to
        somewhere higher so the universe should be higher than the one they are about to leave."
        Higher = a higher plane, or the same plane with a higher ceiling. Climbing is its own
        door: it does not wait for the R3 entry gates."""
        pv, pu = self.planes[v.plane].rank, self.planes[than.plane].rank
        return pv > pu or (pv == pu and v.ceiling() > than.ceiling())

    def destinations(self, u: Universe, rung: int) -> List[Universe]:
        """Where a being at the top of `u` may go: only somewhere higher, with its way open.
        First the same plane (a universe that rises higher), then the plane above."""
        same = [v for v in self._plane_universes(u.plane) if v is not u and v.portal_open() and self.higher(v, u)]
        if same:
            return same
        up = [p for p in self.planes.values() if p.rank == self.planes[u.plane].rank + 1]
        return [v for p in up for v in self._plane_universes(p.name) if v.portal_open()]

    def eligible(self, u: Universe, slot: int) -> Tuple[bool, str]:
        s = u.sim
        if not s.alive[slot]:
            return False, "not alive"
        if not u.portal_open():
            return False, "the way out of this universe has not opened"
        rung = u.rung_of(slot)
        if rung < u.ceiling():
            return False, f"rung {rung} is below this universe's ceiling {u.ceiling()} (sufficiency)"
        if int(s.streak[slot]) < COMPLETION_STREAK:
            return False, f"only {int(s.streak[slot])} stages completed in a row; {COMPLETION_STREAK} needed (completion)"
        return True, "ready"

    def cross(self, u: Universe, slot: int, dest: Optional[Universe] = None, force: bool = False) -> Optional[dict]:
        ok, why = self.eligible(u, slot)
        if not ok and not force:
            return None
        rung = u.rung_of(slot)
        uid = int(u.sim.uid[slot])
        rec = u.sim.export_entity(slot)
        carried = self.names.pop((u.id, uid), None)
        rec["true_name"] = carried["true_name"] if carried else true_name(u.id, uid, rec["genome"])
        rec["genome_hash"] = carried["genome_hash"] if carried else genome_hash(rec["genome"])
        rec["path"] = (carried["path"] if carried else []) + [u.id]
        rec["controller"] = carried.get("controller") if carried else None
        if genome_hash(rec["genome"]) != rec["genome_hash"]:  # continuity: C must survive the crossing
            u.sim.world.ledger.exported -= rec["energy"]
            u.sim.world.ledger.heat += rec["energy"]  # cessation: only its I goes in; energy stays as heat
            event = {"event": "cessation at crossing", "from": u.id, "true_name": rec["true_name"][:16]}
            u.chain.append(**event)
            self.crossings.append(event)
            return None
        top = len(RUNGS) - 1
        options = [dest] if dest is not None else self.destinations(u, rung)
        if not options:
            if rung >= top and self.planes[u.plane].rank == max(p.rank for p in self.planes.values()):
                # Leaving the SU by its top: only the I goes on; the energy stays as heat (tension 5).
                u.sim.world.ledger.exported -= rec["energy"]
                u.sim.world.ledger.heat += rec["energy"]
                event = {"event": "left the SU", "from": u.id, "true_name": rec["true_name"][:16], "rung": rung,
                         "mu": rec["mu"], "path": rec["path"]}
                self.exited.append(event)
                u.chain.append(**event)
                self.chain.append(**event)
                return event
            # nowhere to go yet: put it back exactly as it was
            back = u.sim.import_entity(rec, origin=self._origin_code(rec))
            u.sim.world.ledger.exported -= rec["energy"]
            u.sim.world.ledger.inflow -= rec["energy"]
            u.sim.world.ledger.imported -= rec["energy"]
            self._restore(u, back, rec)
            return None
        options = [x for x in options if force or self.higher(x, u)]
        if not options:
            back = u.sim.import_entity(rec, origin=self._origin_code(rec))
            u.sim.world.ledger.exported -= rec["energy"]
            u.sim.world.ledger.inflow -= rec["energy"]
            u.sim.world.ledger.imported -= rec["energy"]
            self._restore(u, back, rec)
            return None
        v = options[0] if dest is not None else max(options, key=lambda x: (x.ceiling(), -x.index))
        slot2 = v.sim.import_entity(rec, origin=self._origin_code(rec))
        if slot2 is None:  # no room: it stays
            back = u.sim.import_entity(rec, origin=self._origin_code(rec))
            u.sim.world.ledger.exported -= rec["energy"]
            u.sim.world.ledger.inflow -= rec["energy"]
            u.sim.world.ledger.imported -= rec["energy"]
            self._restore(u, back, rec)
            return None
        v.sim.streak[slot2] = 0
        self.names[(v.id, int(v.sim.uid[slot2]))] = {"true_name": rec["true_name"], "genome_hash": rec["genome_hash"],
                                                     "path": rec["path"], "controller": rec.get("controller")}
        event = {"event": "crossed", "from": u.id, "to": v.id, "true_name": rec["true_name"][:16], "rung": rung,
                 "mu": rec["mu"], "energy": rec["energy"], "slot": slot2, "uid": int(v.sim.uid[slot2])}
        u.chain.append(**{k: event[k] for k in ("event", "from", "to", "true_name", "rung", "mu")})
        v.chain.append(event="arrived", **{k: event[k] for k in ("from", "true_name", "rung", "mu")})
        v.chain.append("registry", entered=int(v.sim.uid[slot2]), door="crossing", true_name=rec["true_name"][:16],
                       start={"mu": rec["mu"], "energy": rec["energy"], "rung": rung})
        self.crossings.append(event)
        return event

    # ---------------- descent (v0.8, Core 8) ----------------
    def seed_down(self, u: Universe, slot: int, v: Universe, share: float = 0.25) -> Optional[dict]:
        """A higher being sends a seed of itself into a lower universe: "A-VF does not fully go all into
        the cycles; rather it seeds itself and sends that seed, carrying all of it" (N76).

        The seed carries the source's genome and everything it has learned, and a share of its energy
        (exported from u, imported into v: nothing is created). It lives under v's laws. It gets its own
        True Name and Pointe in v, derived from its source's, and one record links it to its source. Its
        identity starts at 0 in the lower world (a decision: see docs/decisions_v0.8.md). The source
        stays where it is, with what it did not send."""
        s = u.sim
        if not s.alive[slot] or not self.higher(u, v):
            return None
        from ..life.life import SEEDED

        g = s.genomes[slot]
        give = float(s.energy[slot]) * share
        src_name = s.selves.names[slot] or ""
        n = sum(1 for e in self.crossings if e.get("event") == "seeded" and e.get("source") == src_name[:16])
        rec = {"uid": -1, "origin": "seeded", "generation": int(s.generation[slot]), "energy": give,
               "capacity": float(v.sim.cfg.max_energy), "mu": 0.0, "condensations": 0, "buried": 0.0,
               "upkeep": float(s.upkeep[slot]), "bite": float(s.bite_f[slot]),  # v0.9.1: "carrying all of it" (N76)
               "genome": {"W1": g.W1.copy(), "W2": g.W2.copy(), "traits": dict(g.traits)},
               "learned": {"W1": s.brains.W1[slot].copy(), "W2": s.brains.W2[slot].copy(), "Wm": s.brains.Wm[slot].copy()},
               "kernel_true_name": __import__("hashlib").sha256(f"seed:{src_name}:{n}".encode()).hexdigest()}
        slot2 = v.sim.import_entity(rec, origin=SEEDED)
        if slot2 is None:
            return None
        s.energy[slot] -= give
        s.world.ledger.exported += give
        event = {"event": "seeded", "from": u.id, "to": v.id, "source": src_name[:16],
                 "seed": rec["kernel_true_name"][:16], "energy": give, "slot": slot2}
        u.chain.append("genealogy", event="sent a seed", to=v.id, source=src_name[:16], seed=rec["kernel_true_name"][:16])
        v.chain.append("registry", entered=int(v.sim.uid[slot2]), door="seeding", seed=rec["kernel_true_name"][:16],
                       source=src_name[:16], source_universe=u.id, start={"energy": give})
        self.crossings.append(event)
        return event

    def _origin_code(self, rec: dict) -> int:
        from ..life.life import ORIGINS

        o = rec.get("origin", "crossed")
        return ORIGINS.index(o) if o in ("human twin", "ai visitor") else CROSSED

    def _restore(self, u: Universe, slot: Optional[int], rec: dict) -> None:
        if slot is None:
            return
        u.sim.streak[slot] = rec.get("streak", 0)
        self.names[(u.id, int(u.sim.uid[slot]))] = {"true_name": rec["true_name"], "genome_hash": rec["genome_hash"],
                                                    "path": rec["path"][:-1], "controller": rec.get("controller")}

    def cross_from(self, u: Universe) -> List[dict]:
        """Natives and foreigners alike cross on their own when they are ready. Beings driven from
        outside (players) cross only when their driver chooses."""
        out = []
        if not u.portal_open() or getattr(u, "host", None) is not None:  # v0.11: inner ones go home, not on
            return out
        s = u.sim
        for slot in np.flatnonzero(s.alive):
            slot = int(slot)
            if slot in s.controlled or self.names.get((u.id, int(s.uid[slot])), {}).get("controller"):
                continue
            if self.eligible(u, slot)[0]:
                e = self.cross(u, slot)
                if e:
                    out.append(e)
        return out

    # ---------------- the law, across the whole SU ----------------
    def check_energy(self) -> dict:
        exp = sum(u.sim.world.ledger.exported for u in self.universes.values())
        imp = sum(u.sim.world.ledger.imported for u in self.universes.values())
        total = 0.0
        for u in self.universes.values():
            L = u.sim.world.ledger
            L.check(u.sim.world.cells_energy(), float(u.sim.body_energy()))
            total += u.sim.world.cells_energy() + float(u.sim.body_energy())
        # What left each universe with a crossing arrived in another, or left the SU with a twin
        # waking on earth (outflow). Nothing appears or vanishes between universes.
        if abs(exp - imp - self.outflow) > 1e-6 * max(1.0, exp):
            raise RuntimeError(f"energy lost between universes: exported {exp}, imported {imp}, outflow {self.outflow}")
        return {"exported": exp, "imported": imp, "outflow": self.outflow, "held": total}

    # ---------------- updates (the only way the SU changes after start) ----------------
    LIVE_FIELDS = ("regrow", "harm_scale", "cost_live", "cost_move", "matter_per_season", "machine_born_per_season",
                   "imitation_rate", "rub_off_rate", "zero_stage_shield", "max_age",
                   "ff_pull", "ff_energy_orders", "ff_info_orders", "ff_refresh", "ff_stall_internal",
                   "ff_stall_external", "ff_weak_floor", "ff_band", "ff_info_weight")

    def update(self, patch: dict) -> dict:
        """The only way the SU changes after start (v0.8: governed, spec Core 1).

        Ground and natural laws are the owner's: when an owner key was set at start, the update must
        carry the owner's signature (govern.sign_patch). Realm laws are voted by the realm's council of
        twelve; whoever proposes is the primary, which discloses the whole proposal on the record first
        and has no vote. Every update must keep the universal C."""
        kind = patch.get("kind")
        layer = govern.layer_of(patch)
        broken = govern.universal_c(patch)
        disclosed = {k: v for k, v in patch.items() if k != "signature"}
        if broken:
            self.chain.append("update", event="update refused", why=broken, proposal=disclosed)
            raise govern.Refused("; ".join(broken))
        verdict = None
        if layer in ("ground", "natural"):
            if self.owner_public and not govern.owner_signed(patch, self.owner_public):
                self.chain.append("update", event="update refused", why="not signed by the owner", layer=layer,
                                  proposal=disclosed)
                raise govern.Refused(f"a {layer} change needs the owner's signature")
        elif kind in ("plane_laws", "plane_size"):
            p = self.planes[patch["plane"]]
            row = self._plane_universes(p.name)
            current = {k: getattr(row[0].sim.cfg, k) for k in (patch.get("set") or {}) if row and hasattr(row[0].sim.cfg, k)}
            current.update({k: v for k, v in p.profile.items() if k not in current})
            if kind == "plane_size":
                current.update(max_active=p.max_active, birth_every=p.birth_every)
            self.chain.append("update", event="proposal disclosed", by=patch.get("source", "unstated"),
                              proposal=disclosed, current={k: current.get(k) for k in (patch.get("set") or {})})
            verdict = self.council.vote(dict(patch, set=patch.get("set") or {
                k: patch[k] for k in ("max_active", "birth_every") if k in patch}), current,
                sims=[u.sim for u in row] if getattr(self, "unity", False) else None)
            if not verdict.passed:
                self.chain.append("update", event="update refused by the realm council", **verdict.as_dict())
                raise govern.Refused(f"the realm council refused it ({verdict.yes} yes, {verdict.no} no)")
        if kind == "plane_laws":
            p = self.planes[patch["plane"]]
            if patch.get("scope") == "all":
                bad = set(patch["set"]) - set(self.LIVE_FIELDS) - set(govern.NATURAL_FIELDS)
                if bad:
                    raise ValueError(f"these laws cannot change in a running universe: {sorted(bad)}")
            p.profile = dict(p.profile, **patch["set"])
            if patch.get("scope") == "all":
                for u in self._plane_universes(p.name):
                    u.sim.cfg = replace(u.sim.cfg, **patch["set"])
                    if "regrow" in patch["set"]:
                        u.sim.world.regrow = patch["set"]["regrow"]
                    u.chain.append(event="law updated", set=patch["set"])
            if getattr(self, "law_range", None) is not None:  # v0.9.1: a value set by update has been had
                from . import physics

                for k, v in patch["set"].items():
                    if k in physics.REALM_LAWS and isinstance(v, (int, float)):
                        lo, hi = self.law_range.get(k, (float(v), float(v)))
                        self.law_range[k] = (min(lo, float(v)), max(hi, float(v)))
        elif kind == "add_plane":
            if patch["name"] in self.planes:
                raise ValueError("that plane already exists")
            self.planes[patch["name"]] = Plane(patch["name"], patch.get("title", patch["name"]), patch.get("meaning", ""),
                                               int(patch["rank"]), dict(EARTH, **patch.get("profile", {})))
            self._open_universe(patch["name"])
        elif kind == "plane_size":
            p = self.planes[patch["plane"]]
            p.max_active = int(patch.get("max_active", p.max_active))
            p.birth_every = int(patch.get("birth_every", p.birth_every))
        elif kind == "bios_deposit":  # v0.10 (E25): only the owner's signed update deposits into bios
            amount = float(patch.get("amount", 0))
            if amount <= 0:
                raise ValueError("a bios deposit needs an amount above zero")
            where = patch.get("universe", "all")
            targets = list(self.universes.values()) if where == "all" else [self.universes[where]]
            for u in targets:
                u.bios = float(getattr(u, "bios", 0.0)) + amount
                u.chain.append(event="bios deposit", amount=amount)
        elif kind == "switch":  # v0.9.1 (G3): the owner switches a version's way of working on, signed
            s = patch.get("set") or {}
            bad = set(s) - set(govern.SWITCHES.values())
            if bad or not s or not all(isinstance(v, bool) for v in s.values()):
                raise ValueError(f"a switch sets one of {sorted(govern.SWITCHES.values())} to true or false")
            if "law_descent" in s:
                self.law_descent = s["law_descent"]
            for flag in self.SU_FLAGS:
                if flag in s:
                    setattr(self, flag, s[flag])
            world = {k: v for k, v in s.items() if k not in self.SU_FLAGS}
            if world:
                self.switches = dict(getattr(self, "switches", {}) or {}, **world)
                for u in self.universes.values():
                    u.sim.cfg = replace(u.sim.cfg, **world)
                    u.chain.append(event="law updated", set=world)
        else:
            raise ValueError(f"unknown update kind: {kind!r}")
        entry = {"event": "update", **disclosed, "layer": layer,
                 "by": "the realm council" if verdict else ("the owner, signed" if patch.get("signature") else "the owner")}
        if verdict:
            entry["council"] = verdict.as_dict()
        self.updates.append(entry)
        self.chain.append(**entry)
        return entry

    def set_owner(self, patch: dict) -> dict:
        """v0.9.1 (decision 17 (b), and his call of 29 November 2026 "Attach once, recorded"): give the SU
        its owner's public key. An SU started without one takes it once, on the record; from then on every
        ground or natural-law change needs the owner's signature. Replacing a key needs a signature from
        the key it replaces. patch = {"kind": "owner_key", "public": "<hex>"}, signed when a key is set."""
        import re

        if (patch.get("kind") != "owner_key" or not isinstance(patch.get("public"), str)
                or not re.fullmatch(r"[0-9a-fA-F]{64}", patch["public"])):
            raise ValueError("an owner-key update gives the new public key: 64 hex characters")
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

        Ed25519PublicKey.from_public_bytes(bytes.fromhex(patch["public"]))  # it must be a real Ed25519 key
        old = getattr(self, "owner_public", None)
        disclosed = {k: v for k, v in patch.items() if k != "signature"}
        if old:
            if patch["public"] == old:
                return {"event": "owner key", "unchanged": True, "public": old}
            if not govern.owner_signed(patch, old):
                self.chain.append("update", event="update refused", why="a new owner key needs the old key's signature",
                                  proposal=disclosed)
                raise govern.Refused("replacing the owner key needs a signature from the key it replaces")
        self.owner_public = patch["public"]
        entry = {"event": "update", "kind": "owner_key", "layer": "ground", "public": patch["public"],
                 "replaces": old, "by": "the owner, signed by the old key" if old else "the owner, first key (trusted on first use)"}
        self.updates.append(entry)
        self.chain.append(**entry)
        return entry

    def freeze(self, patch: dict) -> dict:
        """Decision 18 (b), his call of 29 November 2026: an emergency freeze, signed by the owner and
        recorded with its reason. It is a host action like sleep, never a command to a being, so A2 stays
        whole: while frozen, no universe moves on and no one inside is told anything.

        patch = {"kind": "freeze", "on": true|false, "reason": "...", "at": "<time>"}, signed with the
        owner's key (govern.sign_patch). Freezing needs a reason; thawing records one if given. A signed
        patch counts once, so an old signature cannot be sent again to undo a later freeze or thaw."""
        if patch.get("kind") != "freeze" or not isinstance(patch.get("on"), bool):
            raise ValueError('a freeze update is {"kind": "freeze", "on": true or false, "reason": "..."}')
        reason = str(patch.get("reason") or "").strip()
        disclosed = {k: v for k, v in patch.items() if k != "signature"}
        owner = getattr(self, "owner_public", None)
        if not owner:
            self.chain.append("update", event="update refused", why="a freeze needs the owner's key", proposal=disclosed)
            raise govern.Refused("a freeze needs your key: give the SU your key first with `su owner set`")
        if not govern.owner_signed(patch, owner):
            self.chain.append("update", event="update refused", why="not signed by the owner", layer="ground",
                              proposal=disclosed)
            raise govern.Refused("a freeze or thaw needs the owner's signature")
        d = govern.digest(patch)
        seen = getattr(self, "freeze_seen", None)
        if seen is None:
            seen = self.freeze_seen = []
        if d in seen:
            self.chain.append("update", event="update refused", why="this signed freeze was already used",
                              proposal=disclosed)
            raise govern.Refused("this signed freeze or thaw was already used once; sign a new one")
        if patch["on"] and not reason:
            raise ValueError("a freeze is recorded with its reason: give one (--reason \"...\")")
        seen.append(d)  # used once, even when it changes nothing, so it cannot be replayed later
        current = getattr(self, "frozen", None)
        if bool(current) == patch["on"]:
            return {"event": "freeze", "unchanged": True, "frozen": current}
        entry = {"event": "update", "kind": "freeze", "layer": "ground", "on": patch["on"], "reason": reason,
                 "at": patch.get("at"), "by": "the owner, signed"}
        self.frozen = {"reason": reason, "at": patch.get("at")} if patch["on"] else None
        self.updates.append(entry)
        self.chain.append(**entry)
        return entry

    def read_word(self, source) -> dict:
        """An update: read the founding verses' text now (for an SU started offline). Universes
        already open keep the seeds they were born with; universes opened from now on are
        formed from the text. Recorded like every other update."""
        fresh = read_founding(source, [w["id"] for w in self.founding])
        self.founding = fresh
        entry = {"event": "update", "kind": "read_word", "read": sum(w["read"] for w in fresh),
                 "founding": [{k: w[k] for k in ("id", "ref", "sha256", "read")} for w in fresh]}
        self.updates.append({k: v for k, v in entry.items() if k != "founding"})
        self.chain.append(**entry)
        return entry

    # ---------------- sleep and waking (the host machine) ----------------
    def save(self, path: str | Path) -> None:
        """The host can always save and stop. Inside the SU nothing pauses it (A2); a stopped
        host is sleep, and the SU wakes exactly where it was."""
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        tmp = p.with_suffix(".tmp")
        with tmp.open("wb") as f:
            pickle.dump(self, f, protocol=pickle.HIGHEST_PROTOCOL)
        tmp.replace(p)

    @staticmethod
    def load(path: str | Path) -> "SU":
        # Only load saves this program wrote: pickle runs code from the file it reads.
        with Path(path).open("rb") as f:
            su = pickle.load(f)
        su.upgrade()
        return su

    def upgrade(self) -> None:
        """Wake an SU saved by an older version: add what newer versions keep, change nothing else."""
        import dataclasses

        defaults = {f.name: f.default for f in dataclasses.fields(LifeConfig) if f.default is not dataclasses.MISSING}
        for u in self.universes.values():
            sim = u.sim
            M = len(sim.alive)
            for name in ("watched", "taught"):
                if not hasattr(sim, name):
                    setattr(sim, name, np.zeros(M, dtype=np.int64))
            if not hasattr(sim, "outcome"):
                sim.outcome = {}
            for k, v in defaults.items():
                if not hasattr(sim.cfg, k):
                    setattr(sim.cfg, k, v)
            # v0.8: Whole Selves, zero-stage, genealogy and exchanges for worlds saved by v0.7
            from ..life.whole import attach

            if not hasattr(sim, "where"):
                sim.where = u.id
            if not hasattr(sim, "selves"):
                sim.selves = None
            attach(sim, u.id)
            for name, dt in (("zero", bool), ("like", np.int64), ("unlike", np.int64)):
                if not hasattr(sim, name):
                    setattr(sim, name, np.zeros(M, dtype=dt))
            if not hasattr(sim, "parent_uid"):
                sim.parent_uid = {}
            if not hasattr(sim, "held_still"):
                sim.held_still = set()
            if not hasattr(sim, "exchanges"):
                sim.exchanges = {"love": 0, "light": 0, "life": 0.0}
            # v0.9: refinement that feeds, bonds and specific maps. A world saved earlier keeps its own
            # laws: refine_feeding stays off in it unless the owner switches it on by update.
            sim._v09_arrays(M)
            for name in ("mother", "last_seeded"):
                if not hasattr(u, name):
                    setattr(u, name, None if name == "mother" else 0)
        for k, v in (("council", govern.RealmCouncil()), ("owner_public", None), ("_signer", None)):
            if not hasattr(self, k):
                setattr(self, k, v)
        # v0.9: an SU saved earlier keeps its timer for new universes (law_descent off) until the owner
        # chooses otherwise; it still learns every value its realm laws have had
        if not hasattr(self, "law_descent"):
            self.law_descent = False
        for flag in ("unity", "domain_making", "nested_realms", "epochs"):  # v0.11: an SU saved earlier keeps these off until switched
            if not hasattr(self, flag):  # the last switch the owner recorded wins (review of PR 12)
                value = False
                for e in getattr(self, "updates", []):
                    if e.get("kind") == "switch" and flag in (e.get("set") or {}):
                        value = bool(e["set"][flag])
                setattr(self, flag, value)
        for u in self.universes.values():  # v0.11 (B11): worlds saved earlier get their plane's dimensions
            if "space_dim" not in vars(u.sim.cfg) and u.plane in self.planes:
                p = self.planes[u.plane]
                law = _dims().plane_time(p)
                u.sim.cfg = replace(u.sim.cfg, space_dim=_dims().space_of(p), time_law=law,
                                    time_dim=_dims().time_of(p, law, u.level())["time"])
        if not hasattr(self, "born_laws"):
            self.born_laws = []
        if not hasattr(self, "frozen"):  # decision 18 (b): a world saved before the freeze existed is not frozen
            self.frozen = None
        if not hasattr(self, "freeze_seen"):
            self.freeze_seen = []
        # v0.9.1: an SU saved earlier keeps its own way of working in the universes it opens from now on too:
        # the four-force tick stays off, and refinement that feeds stays as its universes have it, until the
        # owner switches them (su switch)
        # (review of pull request 7): what its universes already run by is read from them, and a switch the
        # owner recorded wins over that
        if not hasattr(self, "switches"):
            us = list(self.universes.values())
            self.switches = {"four_force": any(getattr(u.sim.cfg, "four_force", False) for u in us),
                             "refine_feeding": any(u.sim.cfg.refine_feeding for u in us)}
            for e in getattr(self, "updates", []):
                if e.get("kind") == "switch":
                    self.switches.update({k: v for k, v in (e.get("set") or {}).items()
                                          if k not in self.SU_FLAGS})
        # v0.10: an SU saved earlier keeps the v0.10 ways off in the universes it opens, until the owner switches them
        for k in ("me_mi", "rung_tests", "native_return", "dimension_moves", "niches"):  # v0.11 too
            if k not in self.switches:
                self.switches[k] = any(getattr(u.sim.cfg, k, False) for u in self.universes.values())
        if not hasattr(self, "law_range"):
            from . import physics

            self.law_range = {}
            for u in self.universes.values():
                physics.widen_range(self, u.sim.cfg)

    def verify(self) -> int:
        """Every chain links and every signature holds; then the chains check one another."""
        n = self.chain.verify()
        for u in self.universes.values():
            n += u.chain.verify()
        problems = cross_check(self.chains())
        if problems:
            raise ValueError("records disagree: " + "; ".join(problems[:5]))
        return n

    def unsigned(self) -> int:
        return sum(c.unsigned() for c in self.chains())

    def atlas(self) -> dict:
        return {"version": self.VERSION, "word_read": all(w["read"] for w in self.founding),
                "planes": [{"name": p.name, "title": p.title, "meaning": p.meaning, "rank": p.rank,
                            "universes": [u.summary() for u in self._plane_universes(p.name)]}
                           for p in sorted(self.planes.values(), key=lambda p: -p.rank)],
                "crossings": len([c for c in self.crossings if c.get("event") == "crossed"]),
                "left_the_su": len(self.exited), "updates": len(self.updates),
                "frozen": getattr(self, "frozen", None)}
