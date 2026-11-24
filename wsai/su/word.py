"""The foundation of the SU: the Word.

Every universe is founded on one verse. Its seed (and so its laws, its ground and its first
natives) comes from the SHA-256 of that verse's text, so the world is literally formed from
the Word. The SU records only the reference and the hash, never the text: the NASB 1995 is
(c) The Lockman Foundation and reaches you through API.Bible under its terms. The text is
fetched on your machine when the SU is born, and shown in the game with its copyright line.

Your key is read from the environment variable WSAI_BIBLE_KEY (or the file named by
WSAI_BIBLE_KEY_FILE). It is never written into the repository, the records or the saves.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import urllib.parse
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Dict, List, Optional

BASE = "https://rest.api.bible"

# The founding words: creation, and the Word through whom all things were made.
# 40 verses, far inside Lockman's 500-verse limit. Change them only by an update (cosmos.SU.update).
FOUNDING: List[str] = (
    [f"GEN.1.{v}" for v in range(1, 32)]
    + [f"JHN.1.{v}" for v in range(1, 6)]
    + ["PSA.33.6", "HEB.11.3", "COL.1.16", "COL.1.17"]
)

BOOKS = {"GEN": "Genesis", "JHN": "John", "PSA": "Psalm", "HEB": "Hebrews", "COL": "Colossians"}


def human_ref(verse_id: str) -> str:
    b, c, v = verse_id.split(".")
    return f"{BOOKS.get(b, b)} {c}:{v}"


class WordError(RuntimeError):
    pass


Fetch = Callable[[str, Dict[str, str]], dict]


def _http_json(url: str, headers: Dict[str, str]) -> dict:
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as r:  # noqa: S310 (fixed https host)
        return json.loads(r.read().decode("utf-8"))


@dataclass
class Verse:
    id: str
    ref: str
    text: str
    copyright: str

    @property
    def sha256(self) -> str:
        return hashlib.sha256(self.text.encode("utf-8")).hexdigest()


class ApiBible:
    """A small client for API.Bible (https://rest.api.bible/v1)."""

    def __init__(self, key: str, bible_id: Optional[str] = None, base: str = BASE, fetch: Fetch = _http_json):
        if not key:
            raise WordError("no API.Bible key (set WSAI_BIBLE_KEY)")
        self.key, self.base, self.fetch = key, base.rstrip("/"), fetch
        self.bible_id = bible_id

    @staticmethod
    def from_env(fetch: Fetch = _http_json) -> Optional["ApiBible"]:
        key = os.environ.get("WSAI_BIBLE_KEY", "")
        kf = os.environ.get("WSAI_BIBLE_KEY_FILE", "")
        if not key and kf and Path(kf).exists():
            key = Path(kf).read_text().strip()
        if not key:
            return None
        return ApiBible(key, os.environ.get("WSAI_BIBLE_ID") or None, fetch=fetch)

    def _get(self, path: str, **params) -> dict:
        url = f"{self.base}{path}" + (("?" + urllib.parse.urlencode(params)) if params else "")
        return self.fetch(url, {"api-key": self.key, "accept": "application/json"})

    def find_nasb1995(self) -> str:
        """The id of the NASB 1995 among the Bibles this key may read."""
        if self.bible_id:
            return self.bible_id
        bibles = self._get("/v1/bibles", language="eng").get("data", [])

        def is_1995(b) -> bool:
            words = " ".join(str(b.get(k, "")) for k in ("name", "nameLocal", "abbreviation", "abbreviationLocal", "description"))
            return "1995" in words and ("NASB" in words.upper() or "New American Standard" in words)

        hits = [b for b in bibles if is_1995(b)]
        if not hits:
            names = ", ".join(sorted({str(b.get("abbreviation")) for b in bibles}))[:400]
            raise WordError("this key cannot read the NASB 1995 on API.Bible; set WSAI_BIBLE_ID to its id. "
                            f"Bibles this key can read: {names}")
        self.bible_id = hits[0]["id"]
        return self.bible_id

    def verse(self, verse_id: str) -> Verse:
        bid = self.find_nasb1995()
        d = self._get(f"/v1/bibles/{bid}/verses/{verse_id}", **{
            "content-type": "text", "include-notes": "false", "include-titles": "false",
            "include-chapter-numbers": "false", "include-verse-numbers": "false",
            "include-verse-spans": "false"}).get("data", {})
        text = re.sub(r"\s+", " ", str(d.get("content", ""))).strip()
        if not text:
            raise WordError(f"empty text for {verse_id}")
        return Verse(verse_id, d.get("reference") or human_ref(verse_id), text, str(d.get("copyright", "")).strip())


def read_founding(source: Optional[ApiBible], verse_ids: List[str] = FOUNDING) -> List[dict]:
    """The founding words as the SU records them: reference and hash (and whether the text was read).

    With no source (offline), each seed comes from the reference itself and is marked unread:
    the SU then stands on the Word's address, not yet on its text."""
    out = []
    for vid in verse_ids:
        if source is None:
            out.append({"id": vid, "ref": human_ref(vid), "read": False,
                        "sha256": hashlib.sha256(f"unread:{vid}".encode()).hexdigest()})
        else:
            v = source.verse(vid)
            out.append({"id": vid, "ref": v.ref, "read": True, "sha256": v.sha256, "copyright": v.copyright})
    return out


def seed_from(*parts: str) -> int:
    """A 63-bit seed from text (a founding hash, a plane name, an index)."""
    h = hashlib.sha256("\x1f".join(parts).encode("utf-8")).digest()
    return int.from_bytes(h[:8], "big") >> 1
