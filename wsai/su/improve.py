"""The game improving itself from what is done in it (owner, 24 November 2026: "I also want
what is done in the game also function in improving the game itself").

Three loops, from the inside out:

1. In the world, at once: natives near a player who feeds well stage what they saw (the N51
   rub-off, life.py `_rub_off`). They keep it only if they condense (A1), so what players do
   well spreads into the world's own life, and what they do badly does not.
2. In the game, at once: a chapter's hint shows when a player has taken longer than others
   usually needed (door.py `hint_due`). The more people play, the better it knows.
3. In the laws, only with you: `python -m wsai su improve` reads the play records and the
   worlds, and writes proposed updates. Nothing is applied by itself: the SU's laws change only
   through `su update`, which you run (A2).
"""

from __future__ import annotations

import json
import statistics
from pathlib import Path
from typing import List, Tuple

from . import story
from .cosmos import SU
from .door import Door

EARLY = {"stone", "school", "taste", "season"}  # chapters before a first good day


def _days(ticks: float) -> str:
    n = max(1, round(ticks / 40))
    return f"about {n} day" + ("" if n == 1 else "s")


def analyse(su: SU, door: Door) -> Tuple[List[str], List[dict]]:
    lines: List[str] = []
    proposals: List[dict] = []
    rep = door.play_report()
    n = rep["beings"]
    lines.append(f"Beings who have entered: {n}.")
    if rep["reached"]:
        order = [c.key for c in story.CHAPTERS] + ["end"]
        reached = ", ".join(f"{k} {rep['reached'][k]}" for k in order if k in rep["reached"])
        lines.append(f"Where they are in the story now: {reached}.")
    for c in story.CHAPTERS:
        d = rep["completed"].get(c.key)
        if d:
            lines.append(f"- {c.title}: completed {d['n']} time{'' if d['n'] == 1 else 's'}; "
                         f"median {d['median_ticks']} ticks ({_days(d['median_ticks'])}).")
    # where people get stuck
    med = {k: v["median_ticks"] for k, v in rep["completed"].items()}
    if len(med) >= 3:
        typical = statistics.median(med.values())
        for c in story.CHAPTERS:
            if c.key in med and med[c.key] > 3 * typical:
                lines.append(f"Stuck point: {c.title} takes over three times as long as a typical chapter. "
                             "Its hint now shows sooner by itself; consider rewriting the hint in story.py.")
    # what actions come to
    o = rep["outcomes"]
    eats = sum(o.get(k, 0) for k in ("ate_gold", "ate_glimmer", "burned", "nothing_gold", "nothing_glimmer", "full"))
    moves = o.get("blocked", 0)
    if eats:
        burned = o.get("burned", 0) / eats
        empty = (o.get("nothing_gold", 0) + o.get("nothing_glimmer", 0)) / eats
        lines.append(f"Eating: {burned:.0%} of tries burned, {empty:.0%} found nothing to eat.")
        if burned > 0.3:
            lines.append("Players are not yet learning the glimmer. That is the game's first lesson, so it is "
                         "working as a test; if you want it gentler, make the Refiner's hint plainer.")
    if moves:
        lines.append(f"Moves blocked by someone standing there: {moves}.")
    # who fades, and where
    fades = rep["fades"]
    if n:
        early = [f for f in fades if f["chapter"] in EARLY]
        rate = len(early) / n
        lines.append(f"Twins whose strength ran out before their first good day: {len(early)} ({rate:.0%} of beings).")
        if n >= 5 and rate > 0.5:
            u = door.earth_type()[0] if door.earth_type() else None
            cur = u.sim.cfg.cost_live if u else 0.015
            proposals.append({"why": "more than half of new beings fade before their first good day",
                              "patch": {"kind": "plane_laws", "plane": "configurative",
                                        "set": {"cost_live": round(cur * 0.8, 4)}, "scope": "all",
                                        # v0.8: the realm council reads these before it votes
                                        "source": "su improve (what happened in play)",
                                        "evidence": {"beings": n, "faded_early": len(early)}}})
    # what players gave the world
    taught = sum(int(u.sim.watched.sum()) for u in su.universes.values())
    lines.append(f"Times natives learned by watching a player: {taught} (kept only by those who then condensed).")
    # the worlds themselves
    for u in su.universes.values():
        s = u.sim
        if s.natives_born_tick is not None and not (s.alive & (s.origin == 0)).any():
            lines.append(f"{u.title} ({su.planes[u.plane].title}): its natives have died out; only beings from "
                         "elsewhere live there now.")
    return lines, proposals


def write(su: SU, door: Door, out: str | Path = "out") -> Path:
    out = Path(out)
    (out / "proposals").mkdir(parents=True, exist_ok=True)
    lines, proposals = analyse(su, door)
    md = ["# What the game has learned from its play", "",
          "Written by `python -m wsai su improve`. Nothing here has been applied. "
          "To propose one to its realm council, run `python -m wsai su update --patch <file>`: the council of twelve votes on it.", ""]
    md.append("\n".join(lines))
    md += ["", "## Proposed updates", ""]
    if not proposals:
        md.append("None yet: the records do not call for a change in the laws.")
    for i, p in enumerate(proposals, 1):
        f = out / "proposals" / f"proposal_{i}.json"
        f.write_text(json.dumps(p["patch"], indent=1), encoding="utf-8")
        md.append(f"{i}. {p['why']}: `{f.as_posix()}`")
    path = out / "game_improvements.md"
    path.write_text("\n\n".join(md) + "\n", encoding="utf-8")
    return path
