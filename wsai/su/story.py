"""The story of the game, Act I: "The School of Servants". Sourced from the owner's notes.

Every saying a guide speaks is the owner's own words, exactly as written in his notes (his
spelling kept); docs/story_bible.md gives the page for each. The narration and objectives
are Fill: written for the game, in ordinary game language, so the depth stays hidden in plain
sight. Every objective is one of the SU's real laws at work, never a scripted trick.

The three guides are the three persons of P21:
    "Visualizer, Imaginator, Visualizes the future -> A CHILD
     Processor, Refiner, Processing the present -> A YOUTH
     Recorder, Collector, Record of the past -> An Elder"
In the world each guide is a real native: the Recorder is the oldest native in sight, the
Refiner one in the middle of life, the Visualizer the youngest.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Dict, List, Optional

SPEAKERS = {
    "recorder": "the Recorder",
    "refiner": "the Refiner",
    "visualizer": "the Visualizer",
}

PROLOGUE = (
    "You were somewhere else a moment ago. Now there is ground under you, and a sky that is not yours. "
    "Somewhere, your name has just been written down; you can feel it. Nearby stands a stone older than the town."
)


@dataclass(frozen=True)
class Chapter:
    key: str
    title: str
    speaker: str
    saying: str  # the owner's words, exactly
    source: str  # where in his notes (shown only in the story bible)
    intro: str  # Fill: narration
    objective: str  # Fill: what to do
    hint: str  # Fill: shown if the being stays long in this chapter (see Door.hint_due)
    done: Callable[[dict], bool]  # reads the being's progress record


def _f(flag: str) -> Callable[[dict], bool]:
    return lambda p: flag in p["flags"]


CHAPTERS: List[Chapter] = [
    Chapter("stone", "The Stone", "recorder",
            "you recieve the WORD, GOD through whatever sense into your soul.",
            "P23, step 1",
            "An old one watches you from beside the stone, as if you were expected. "
            "\"Everyone who comes,\" they say, \"reads it first.\"",
            "Read the stone (Stone button, or I).",
            "The stone is the Stone button at the top of the screen, or the I key.",
            _f("read_stone")),
    Chapter("school", "The School of Servants", "recorder",
            "Everyone passes through this school, where they know better and decide or are decided which part "
            "of the realm to serve in.",
            "phone note #129, SERVANTS",
            "\"You are new,\" the Recorder says. \"New ones begin as servants. Go and meet someone who was born here.\"",
            "Stand beside someone born here (a round one).",
            "The round ones were born in this world; the square ones came from elsewhere, as you did.",
            _f("met_native")),
    Chapter("taste", "Gold and Glimmer", "recorder",
            "Light, here you get to know the subject.",
            "phone note #236, LEARNING (30 August 2022)",
            "\"Gold always feeds,\" the Recorder says. \"Glimmer is everywhere. Learn it with your own mouth.\"",
            "Eat gold, then taste glimmer.",
            "Stand on a gold spot and press Eat gold (1); then find glimmer and press Eat glimmer (2).",
            lambda p: "ate_gold" in p["flags"] and ("ate_glimmer" in p["flags"] or "burned" in p["flags"])),
    Chapter("season", "The Rules Change", "refiner",
            "The rules that you live under change (like you now live in a space with different laws of physics "
            "from where you come from)",
            "P23, step 3",
            "A younger one falls in beside you. \"I am the Refiner. Watch the sky. When it turns, this land turns with it.\"",
            "Live through a turn of the season.",
            "Seasons turn on their own. Stay strong until the sky changes: keep eating gold.",
            lambda p: p["seasons"] >= 1),
    Chapter("day", "A Day Well Lived", "refiner",
            "For each stage, you are born into love, you live in love, thrive through love, die in love, and "
            "resurrected a new person in love, but now in the next stage",
            "N2, Refinement and the True Name",
            "\"Every day here ends,\" the Refiner says. \"If you lived it well, something of it stays.\"",
            "End a day well: your Light grows.",
            "A day settles when you are fed, unhurt and not near empty as it ends. Shadow spoils it.",
            lambda p: p["kept"] >= 1),
    Chapter("relate", "Relate", "refiner",
            "instead of trying to measure (undress) the individual, relate (exchange) with it",
            "N51, Relating with an electron",
            "\"You keep looking at them,\" the Refiner says. \"Don't only look. Give them something.\"",
            "Sing beside someone born here.",
            "Stand within two steps of a round one and press Sing (F).",
            _f("sang_near_native")),
    Chapter("encounters", "Countless Encounters", "visualizer",
            "through each Time-path you elevate and birth a measure of light (glory) which keeps on adding "
            "shining brighter and brighter to the perfect day.",
            "P23, step 7",
            "A child runs up, already looking past you. \"I'm the Visualizer. I can see where you'll be "
            "if you don't stop. Three good days. In a row.\"",
            "Keep three good days in a row.",
            "One spoiled day starts the count again. Avoid what burns, and do not let your strength run low.",
            lambda p: p["streak"] >= 3),
    Chapter("rebirth", "Rebirth", "visualizer",
            "your capability and capacity to acquire and contain energy moves you up",
            "N48, Dimensions (rung 0, how you move up)",
            "\"You hold more than you did,\" the Visualizer says. \"Hold enough, and you won't be new any more.\"",
            "Rise to the rank of Rebirth.",
            "Every three good days raise your rank. Your rank stays with you, even when you wake.",
            lambda p: p["rung"] >= 1),
    Chapter("onward", "The Way Onward", "visualizer",
            "When an entity begins to interact with the highest dimension, in current case 5D, of the System the "
            "entity can begin to percieve Systems outside its current system",
            "N29, Refinement and Dimensions",
            "\"This land only rises so far,\" the Visualizer says, pointing at nothing you can see. "
            "\"Reach its top, keep your days whole, and there is a way through.\"",
            "Rise as high as this land allows, and pass through.",
            "The map shows how high each land rises. When Pass through lights up, press it (C).",
            _f("crossed")),
]

EPILOGUE = (
    "On the far side, a traveller is talking to no one in particular. "
    "\"Star light city is entered into the 'Mara' dimension,\" they say, and will not say how they know."
)
EPILOGUE_SOURCE = "phone note #54 (9 November 2021)"


def chapter(index: int) -> Optional[Chapter]:
    return CHAPTERS[index] if 0 <= index < len(CHAPTERS) else None


def summary(index: int) -> Dict[str, str]:
    c = chapter(index)
    if c is None:
        return {"key": "end", "title": "End of Act I", "speaker": "", "saying": "", "intro": EPILOGUE,
                "objective": "Act II is not written yet.", "chapter": index, "of": len(CHAPTERS)}
    return {"key": c.key, "title": c.title, "speaker": SPEAKERS[c.speaker], "saying": c.saying, "intro": c.intro,
            "objective": c.objective, "chapter": index, "of": len(CHAPTERS)}
