"""The story of the game. Act I: "The School of Servants". Act II (v0.11, his F27 "1"): "The Reboot Camp".
Sourced from the owner's notes.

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
    act: str = "I"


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

ACT_ONE = len(CHAPTERS)
ACT_ONE_END = "You have passed through. Act I ends here. Act II begins: the Reboot Camp."

# Act II, the Reboot Camp (N123, N124; F27). Every saying is his, word for word from the page, struck words
# left out; narration, objectives and hints are Fill.
CHAPTERS += [
    Chapter("camp", "The Reboot Camp", "recorder",
            "AGENDA: TO AWAKEN THE DIVINE IN THE HUMAN",
            "N123, REBOOT CAMP (ROBO SCHOOL)",
            "The old one from the stone is at the school's far door. \"Those who pass through come back here,\" "
            "they say, \"to learn it again by doing it.\"",
            "Enter the Reboot Camp from the school of an earth-type land (Camp button, or K).",
            "The Camp's door is in the lands of The Middle Realm. If you are elsewhere, wake and enter again.",
            _f("in_camp"), "II"),
    Chapter("reverse", "Reverse Learning", "refiner",
            "REVERSE LEARNING; TEACHING YOU ARE LEARNING",
            "N124, FACILITIES III, SCHOOL",
            "\"Here the students teach,\" the Refiner says. \"What you know is not yours until someone learns it "
            "from you.\"",
            "In the Camp, let someone learn from watching you.",
            "Eat well, then Sing (F) beside others. They learn from what feeds you.",
            _f("taught_in_camp"), "II"),
    Chapter("missions", "Missions", "visualizer",
            "MISSIONS, COMPETITIONS, STAR LEVEL RISE",
            "N123, PROCESS, PROJECT",
            "The Visualizer is already running ahead. \"Training is just days. Good ones. In a row.\"",
            "Keep three good days in a row in the Camp.",
            "One spoiled day starts the count again. What burns here burns half as much: it is a training ground.",
            _f("camp_streak"), "II"),
    Chapter("home", "Home Again", "refiner",
            "YOU PRACTICE, PERFORM, EXPLORE AND EXPERIMENT WITH EVERYTHING YOU ARE LEARNING",
            "N124, FACILITIES I, WORKSHOP",
            "\"A stay has an end,\" the Refiner says. \"Then you take it home and use it there.\"",
            "Finish your stay; the Camp sends you home.",
            "Stays last three stages of the Camp's own time. Live them well.",
            _f("camp_home"), "II"),
    Chapter("pull", "Pull It Up", "visualizer",
            "the being that has broken past its old system can provide resources (Authority, Power, Wealth) that "
            "will help its old system",
            "B12, his call of 29 November 2026",
            "\"You got out,\" the Visualizer says. \"Now look back. They can rise too, if someone gives.\"",
            "Once you have passed through, give to the land you came from (Give button, or G).",
            "Give only works from a land higher than the one you left. You give part of your strength; none is made.",
            _f("gave_back"), "II"),
]

EPILOGUE = "You have given back. Act II ends here."
EPILOGUE_SOURCE = ""
ACT_TITLES = {"I": "The School of Servants", "II": "The Reboot Camp"}


def chapter(index: int) -> Optional[Chapter]:
    return CHAPTERS[index] if 0 <= index < len(CHAPTERS) else None


def summary(index: int) -> Dict[str, str]:
    c = chapter(index)
    if c is None:
        return {"key": "end", "title": "End of Act II", "speaker": "", "saying": "", "intro": EPILOGUE,
                "objective": "Act III is not written yet.", "chapter": index - ACT_ONE, "of": len(CHAPTERS) - ACT_ONE,
                "act": "II", "act_title": ACT_TITLES["II"]}
    first, of = (0, ACT_ONE) if c.act == "I" else (ACT_ONE, len(CHAPTERS) - ACT_ONE)
    return {"key": c.key, "title": c.title, "speaker": SPEAKERS[c.speaker], "saying": c.saying, "intro": c.intro,
            "objective": c.objective, "chapter": index - first, "of": of, "act": c.act, "act_title": ACT_TITLES[c.act]}
