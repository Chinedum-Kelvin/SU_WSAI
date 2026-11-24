"""Records (Core 9), v0.8: hash-linked, signed and witnessed.

There is no central record ("no authoritative global snapshot", Framework 2.1, 9). Each universe keeps
its own chain, and the SU keeps one for its own events. v0.8 adds what the gap list found missing:

- **Signed.** Every entry carries an Ed25519 signature over its hash, by the SU's steward key. The
  steward key lives in its own file beside the save (su_state/steward.key), never inside the save and
  never in the repository. An entry made while no key was attached is marked unsigned, and `verify`
  counts it.
- **Witnessed.** "Nodes check one another's chains ... redundant checking" (CRIEIS 7.4). From time to
  time each universe writes the current head of its neighbours' chains into its own, and the SU chain
  writes every universe's head. `cross_check` then proves that what each witness saw is still in the
  chain it saw: a chain rewritten or cut short after it was witnessed is caught by the others.
- **Four kinds** (spec, Core 9): registry, life record, genealogy, library. Each entry says its kind
  in `rec` (an entry without one is a plain event, as in v0.7).
- **Three time zones** (N151): `zones` gives an entity's history (past decisions), real time (now) and
  prediction (what its world model expects next).
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Dict, Iterable, List, Optional

KINDS = ("registry", "life", "genealogy", "library", "event", "witness", "update")


def _h(prev: str, body: dict) -> str:
    return hashlib.sha256((prev + json.dumps(body, sort_keys=True, default=str)).encode()).hexdigest()


class Signer:
    """The steward's Ed25519 key. Not pickled: the key never goes into a save."""

    def __init__(self, private_key):
        from cryptography.hazmat.primitives import serialization

        self._k = private_key
        self.public = private_key.public_key().public_bytes(serialization.Encoding.Raw,
                                                            serialization.PublicFormat.Raw).hex()

    @staticmethod
    def generate() -> "Signer":
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

        return Signer(Ed25519PrivateKey.generate())

    @staticmethod
    def load_or_create(path: str | Path) -> "Signer":
        from cryptography.hazmat.primitives import serialization

        p = Path(path)
        if p.exists():
            return Signer(serialization.load_pem_private_key(p.read_bytes(), password=None))
        s = Signer.generate()
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(s._k.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                                         serialization.NoEncryption()))
        try:
            p.chmod(0o600)
        except OSError:
            pass
        return s

    def sign(self, digest_hex: str) -> str:
        return self._k.sign(bytes.fromhex(digest_hex)).hex()

    def __getstate__(self):
        raise TypeError("the steward key is never saved inside the SU")


def verify_sig(public_hex: str, digest_hex: str, sig_hex: str) -> bool:
    from cryptography.exceptions import InvalidSignature
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(public_hex)).verify(bytes.fromhex(sig_hex),
                                                                             bytes.fromhex(digest_hex))
        return True
    except (InvalidSignature, ValueError):
        return False


class Chainlet:
    def __init__(self, name: str):
        self.name = name
        self.entries: List[dict] = []
        self.signer: Optional[Signer] = None
        self.public: Optional[str] = None  # the steward's public key, kept in the chain itself

    def __getstate__(self):
        d = dict(self.__dict__)
        d["signer"] = None  # the private key stays out of every save
        return d

    def __setstate__(self, d):
        d.setdefault("signer", None)
        d.setdefault("public", None)
        self.__dict__.update(d)

    def attach(self, signer: Optional[Signer]) -> None:
        self.signer = signer
        if signer is not None:
            if self.public and self.public != signer.public:
                raise ValueError(f"chain {self.name} was signed by another steward key")
            self.public = signer.public

    @property
    def head(self) -> str:
        return self.entries[-1]["hash"] if self.entries else "0" * 64

    def append(self, _rec: str = "event", **body) -> dict:
        """Add one entry. `_rec` is its record kind (KINDS); events keep v0.7's shape."""
        if _rec not in KINDS:
            raise ValueError(f"unknown record kind {_rec!r}")
        body = dict(body, rec=_rec) if _rec != "event" else body
        e = {"n": len(self.entries), "prev": self.head, "body": body}
        e["hash"] = _h(e["prev"], body)
        if self.signer is not None:
            e["sig"] = self.signer.sign(e["hash"])
        self.entries.append(e)
        return e

    def verify(self) -> int:
        prev = "0" * 64
        for i, e in enumerate(self.entries):
            if e["n"] != i or e["prev"] != prev or e["hash"] != _h(prev, e["body"]):
                raise ValueError(f"record {self.name} broken at entry {i}")
            if "sig" in e and not (self.public and verify_sig(self.public, e["hash"], e["sig"])):
                raise ValueError(f"record {self.name}: bad signature at entry {i}")
            prev = e["hash"]
        return len(self.entries)

    def unsigned(self) -> int:
        return sum(1 for e in self.entries if "sig" not in e)

    def witness(self, other: "Chainlet") -> Optional[dict]:
        if not other.entries:
            return None
        return self.append("witness", of=other.name, at=len(other.entries) - 1, head=other.head)

    def tail(self, n: int = 20) -> List[dict]:
        return [dict(e["body"], n=e["n"]) for e in self.entries[-n:]]

    def of_kind(self, kind: str) -> List[dict]:
        return [e["body"] for e in self.entries if e["body"].get("rec", "event") == kind]


def cross_check(chains: Iterable[Chainlet]) -> List[str]:
    """Every witnessed head must still be in the chain that was witnessed. Returns the problems found."""
    by_name: Dict[str, Chainlet] = {c.name: c for c in chains}
    problems = []
    for c in by_name.values():
        for e in c.entries:
            b = e["body"]
            if b.get("rec") != "witness":
                continue
            other = by_name.get(b["of"])
            if other is None:
                problems.append(f"{c.name} witnessed {b['of']}, which no longer exists")
            elif b["at"] >= len(other.entries):
                problems.append(f"{c.name} witnessed {b['of']} at entry {b['at']}, but it now ends at {len(other.entries) - 1}")
            elif other.entries[b["at"]]["hash"] != b["head"]:
                problems.append(f"{c.name} witnessed {b['of']} entry {b['at']} with a different hash: it was rewritten")
    return problems


def zones(history: List[dict], now: dict, predicted: dict) -> dict:
    """History, real time and prediction (N151): the record of one entity seen three ways."""
    return {"history": history, "real_time": now, "prediction": predicted}
