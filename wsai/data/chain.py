"""The data chain: the only door through which training data enters the Whole Self.

Every batch of data passes seven stages, in order, and each stage is logged with a digest
of what it produced:

  1. searched    pages crawled from the web (crawler.py) or files collected from you
  2. audited     each page checked: robots allowed, fetched cleanly, enough text, not a
                 duplicate of anything already registered; personal data and unknown
                 licences flagged
  3. compiled    kept pages cut into training records (paragraph groups), each with its source
  4. processed   text normalised, emails and phone numbers redacted, records hashed and
                 de-duplicated, a Merkle root computed over them
  5. approved    a council of auditors votes on the block (majority of decided votes, as in
                 the mind's council); a refused block ceases and is kept for you to read
  6. signed      the signers named in the genesis policy sign the block hash (Ed25519);
                 the owner's signature is always required, plus a quorum
  7. registered  the block is appended: it names the previous block's hash, so changing any
                 earlier record breaks every later link

Training reads only registered records, and only from a chain that verifies end to end.

Why a chain and not a database: every record can be traced to a block, a source URL, an
audit and a signature, and nothing can be changed afterwards without the change showing.
It is a *permissioned* chain: no mining, no coin, no public network. The signers in the
genesis policy are the only ones who can add blocks. More signers (reviewers, a second
machine) can be named at genesis to spread approval across people.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import unicodedata
import urllib.parse
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Callable, Dict, Iterator, List, Optional, Tuple

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey

STAGES = ["searched", "audited", "compiled", "processed", "approved", "signed", "registered"]
ZERO = "0" * 64
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
PHONE = re.compile(r"(?<!\w)\+?\d[\d\s().-]{7,}\d(?!\w)")


class ChainError(Exception):
    pass


def canon(obj) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def sha(obj) -> str:
    return hashlib.sha256(obj if isinstance(obj, bytes) else canon(obj)).hexdigest()


def merkle_root(hashes: List[str]) -> str:
    if not hashes:
        return ZERO
    level = list(hashes)
    while len(level) > 1:
        if len(level) % 2:
            level.append(level[-1])
        level = [sha(bytes.fromhex(level[i]) + bytes.fromhex(level[i + 1])) for i in range(0, len(level), 2)]
    return level[0]


def utcnow() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


# ---------- keys ----------

def keygen(name: str, directory: str | Path, overwrite: bool = False) -> Tuple[Path, Path]:
    """Write <name>.key (private, keep it secret, never commit it) and <name>.pub.

    v0.9.1: refuses if either file is already there, unless `overwrite` is given: a new key would
    otherwise silently replace the one your chain and your SU already trust."""
    d = Path(directory)
    d.mkdir(parents=True, exist_ok=True)
    priv, pub = d / f"{name}.key", d / f"{name}.pub"
    if not overwrite and (priv.exists() or pub.exists()):
        raise FileExistsError(f"{priv} or {pub} already exists; keep it (it is the key your records trust). "
                              "To make a new one anyway, move the old pair somewhere safe first.")
    k = Ed25519PrivateKey.generate()
    body = k.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption())
    if overwrite:
        priv.write_bytes(body)
        os.chmod(priv, 0o600)
        pub.write_text(public_hex(k) + "\n", encoding="utf-8")
        return priv, pub
    # v0.9.1 (review of pull request 7): each file is created only if it is not there, in one step, so two
    # runs at once cannot mix a pair; if the public half cannot be written, the private half is taken back,
    # so a retry can make the whole pair
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0)
    made = []  # only the files this call created are taken back on a failure
    try:
        for path, data, mode in ((priv, body, 0o600), (pub, (public_hex(k) + "\n").encode("utf-8"), 0o644)):
            try:
                fd = os.open(path, flags, mode)
            except FileExistsError:
                raise FileExistsError(f"{path} already exists; keep it (it is the key your records trust).")
            made.append(path)
            with os.fdopen(fd, "wb") as f:
                f.write(data)
    except BaseException:
        for path in made:
            try:
                os.remove(path)
            except OSError:
                pass
        raise
    return priv, pub


def load_key(path: str | Path) -> Ed25519PrivateKey:
    return serialization.load_pem_private_key(Path(path).read_bytes(), password=None)


def public_hex(k: Ed25519PrivateKey) -> str:
    return k.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw).hex()


def verify_sig(pub_hex: str, sig_hex: str, message: bytes) -> bool:
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(pub_hex)).verify(bytes.fromhex(sig_hex), message)
        return True
    except (InvalidSignature, ValueError):
        return False


# ---------- policy ----------

DEFAULT_AUDIT = {
    "min_page_chars": 200,  # less visible text than this is not worth keeping
    "min_record_chars": 40,  # shorter paragraphs (menus, buttons) are dropped
    "max_record_chars": 1200,  # records are paragraph groups up to this size
    "max_records": 10000,  # one block's limit
    "max_host_share": 1.0,  # balance: largest share of a block one host may supply (1.0 = off)
    "max_age_days": 30,  # a search older than this must be redone before approval
    "web_tier": 3,  # tier given to web text (Graded): never above your own words or Scripture
}


@dataclass
class Policy:
    signers: Dict[str, str]  # name -> public key (hex)
    required: List[str] = field(default_factory=lambda: ["owner"])
    quorum: int = 1
    audit: Dict[str, float] = field(default_factory=lambda: dict(DEFAULT_AUDIT))

    def to_json(self):
        return {"signers": self.signers, "required": self.required, "quorum": self.quorum, "audit": self.audit}

    @staticmethod
    def from_json(d) -> "Policy":
        return Policy(dict(d["signers"]), list(d["required"]), int(d["quorum"]), {**DEFAULT_AUDIT, **d["audit"]})


# ---------- the chain ----------

class Chain:
    def __init__(self, root: str | Path, now: Callable[[], str] = utcnow):
        self.root = Path(root)
        self.now = now
        self.blocks_dir, self.pending_dir, self.ceased_dir = (self.root / x for x in ("blocks", "pending", "ceased"))

    # -- genesis --

    def init(self, policy: Policy, keys: Dict[str, Ed25519PrivateKey]) -> dict:
        if self.blocks_dir.exists() and any(self.blocks_dir.iterdir()):
            raise ChainError(f"{self.root} already has a chain")
        for d in (self.blocks_dir, self.pending_dir, self.ceased_dir):
            d.mkdir(parents=True, exist_ok=True)
        if not set(policy.required) <= set(policy.signers):
            raise ChainError("every required signer must be named in the policy")
        header = {"height": 0, "prev_hash": ZERO, "merkle_root": ZERO, "records": 0, "kind": "genesis",
                  "policy": policy.to_json(), "created_at": self.now()}
        h = sha(header)
        block = {"header": header, "block_hash": h, "signatures": self._sign_all(h, policy, keys),
                 "records": [], "stages": []}
        self._check_signatures(block, policy)
        self._write_block(block)
        return block

    def _sign_all(self, h, policy, keys):
        sigs = {}
        for name, k in keys.items():
            if policy.signers.get(name) != public_hex(k):
                raise ChainError(f"key for {name} does not match the policy")
            sigs[name] = k.sign(bytes.fromhex(h)).hex()
        return sigs

    # -- reading --

    def blocks(self) -> List[dict]:
        return [json.loads(p.read_text(encoding="utf-8")) for p in sorted(self.blocks_dir.glob("*.json"))]

    def head(self) -> dict:
        files = sorted(self.blocks_dir.glob("*.json"))
        if not files:
            raise ChainError(f"no chain at {self.root}: run `wsai data init` first")
        return json.loads(files[-1].read_text(encoding="utf-8"))

    def policy(self) -> Policy:
        first = self.blocks_dir / "000000.json"
        if not first.exists():
            raise ChainError(f"no chain at {self.root}: run `wsai data init` first")
        return Policy.from_json(json.loads(first.read_text(encoding="utf-8"))["header"]["policy"])

    def registered_ids(self) -> set:
        return {r["id"] for b in self.blocks() for r in b["records"]}

    def registered_pages(self) -> set:
        return {r["source"]["page_sha256"] for b in self.blocks() for r in b["records"]}

    def _write_block(self, block):
        p = self.blocks_dir / f"{block['header']['height']:06d}.json"
        if p.exists():
            raise ChainError(f"block {block['header']['height']} already exists")
        p.write_text(json.dumps(block, indent=1, ensure_ascii=False), encoding="utf-8")

    # -- batches --

    def _batch_path(self, bid: str) -> Path:
        return self.pending_dir / f"{bid}.json"

    def load(self, bid: str) -> dict:
        p = self._batch_path(bid)
        if not p.exists():
            raise ChainError(f"no pending batch {bid}")
        return json.loads(p.read_text(encoding="utf-8"))

    def _save(self, b: dict) -> None:
        self._batch_path(b["batch_id"]).write_text(json.dumps(b, indent=1, ensure_ascii=False), encoding="utf-8")

    @staticmethod
    def _expect(b: dict, stage: str) -> None:
        last = b["stages"][-1]["stage"] if b["stages"] else None
        expected = STAGES[STAGES.index(last) + 1] if last else "searched"
        if stage != expected:
            raise ChainError(f"batch {b['batch_id']} is at '{last}'; next stage is '{expected}', not '{stage}'")

    def _advance(self, b: dict, stage: str, payload, note: str = "") -> None:
        self._expect(b, stage)
        b["stages"].append({"stage": stage, "at": self.now(), "digest": sha(payload), "note": note})

    def pending(self) -> List[dict]:
        return [json.loads(p.read_text(encoding="utf-8")) for p in sorted(self.pending_dir.glob("*.json"))]

    # 1. search
    def search(self, pages: List[dict], kind: str, note: str = "") -> str:
        self.policy()
        bid = sha([p["sha256"] for p in pages] + [self.now(), kind])[:16]
        b = {"batch_id": bid, "kind": kind, "pages": pages, "stages": []}
        self._advance(b, "searched", pages, note or f"{len(pages)} pages")
        self._save(b)
        return bid

    # 2. audit
    def audit(self, bid: str) -> dict:
        b, pol = self.load(bid), self.policy().audit
        self._expect(b, "audited")
        seen, done = set(), self.registered_pages()
        result = {"kept": [], "rejected": {}, "flags": {}}
        for p in b["pages"]:
            pid, why, flags = p["sha256"], [], []
            text = "\n".join(p["paragraphs"])
            if p.get("robots") not in ("allowed", "owner-supplied"):
                why.append("robots did not allow it")
            if p.get("status", 200) != 200:
                why.append(f"HTTP status {p.get('status')}")
            floor = pol["min_page_chars"] if b["kind"] == "web" else pol["min_record_chars"]  # your notes may be short
            if len(text) < floor:
                why.append(f"too little text ({len(text)} chars)")
            if pid in done:
                why.append("already registered")
            if pid in seen:
                why.append("duplicate in this batch")
            seen.add(pid)
            n_pii = len(EMAIL.findall(text)) + len(PHONE.findall(text))
            if n_pii:
                flags.append(f"personal data: {n_pii} email/phone matches (will be redacted)")
            if p.get("licence", "unknown") == "unknown":
                flags.append("licence unknown")
            if why:
                result["rejected"][pid] = why
            else:
                result["kept"].append(pid)
            if flags:
                result["flags"][pid] = flags
        b["audit"] = result
        self._advance(b, "audited", result, f"{len(result['kept'])} kept, {len(result['rejected'])} rejected")
        self._save(b)
        return result

    # 3. compile
    def compile(self, bid: str) -> int:
        b, pol = self.load(bid), self.policy().audit
        self._expect(b, "compiled")
        kept = set(b["audit"]["kept"])
        tier = int(pol["web_tier"]) if b["kind"] == "web" else None
        records = []
        for p in b["pages"]:
            if p["sha256"] not in kept:
                continue
            chunk = ""
            size = int(pol["max_record_chars"])
            paras = [x[i:i + size] for x in p["paragraphs"] if len(x) >= pol["min_record_chars"]
                     for i in range(0, len(x), size)]  # a long paragraph is split, never cut short
            for para in paras + [None]:
                if para is not None and len(chunk) + len(para) + 1 <= pol["max_record_chars"]:
                    chunk = f"{chunk}\n{para}" if chunk else para
                    continue
                if chunk:
                    records.append({"text": chunk, "source": {
                        "tier": tier if tier is not None else int(p.get("tier", 1)),
                        "ref": p["final_url"], "title": p.get("title", ""), "fetched_at": p["fetched_at"],
                        "licence": p.get("licence", "unknown"), "page_sha256": p["sha256"]}})
                chunk = para or ""
        b["records"] = records
        self._advance(b, "compiled", records, f"{len(records)} records")
        self._save(b)
        return len(records)

    # 4. process
    def process(self, bid: str) -> str:
        b = self.load(bid)
        self._expect(b, "processed")
        known, out, seen = self.registered_ids(), [], set()
        for r in b["records"]:
            t = unicodedata.normalize("NFC", r["text"])
            t = PHONE.sub("[phone]", EMAIL.sub("[email]", t))
            t = re.sub(r"[ \t]+", " ", t).strip()
            rid = sha(t.encode())[:24]
            if rid in known or rid in seen:
                continue
            seen.add(rid)
            out.append({"id": rid, "text": t, "source": r["source"]})
        b["records"] = out
        b["merkle_root"] = merkle_root([sha(r) for r in out])
        self._advance(b, "processed", {"merkle_root": b["merkle_root"]}, f"{len(out)} records after de-duplication")
        self._save(b)
        return b["merkle_root"]

    # 5. approve
    def approve(self, bid: str) -> dict:
        b, pol = self.load(bid), self.policy().audit
        self._expect(b, "approved")
        recs = b["records"]
        hosts: Dict[str, int] = {}
        for r in recs:
            h = urllib.parse.urlsplit(r["source"]["ref"]).netloc or r["source"]["ref"]
            hosts[h] = hosts.get(h, 0) + 1
        top_share = max(hosts.values()) / len(recs) if recs else 0.0
        unknown = sum(1 for r in recs if r["source"]["licence"] == "unknown")
        searched = datetime.fromisoformat(b["stages"][0]["at"])
        age = datetime.fromisoformat(self.now()) - searched
        pii_left = sum(len(EMAIL.findall(r["text"])) + len(PHONE.findall(r["text"])) for r in recs)
        Y, N, A = "yes", "no", "abstain"
        votes = {
            "digestion": (Y if recs else N, f"{len(recs)} records"),
            "excretion": (Y if len({r['id'] for r in recs}) == len(recs) else N, "no duplicates"),
            "immunity": (N if pii_left else Y, f"{pii_left} personal-data matches left after redaction"),
            "respiration": (Y if len(recs) <= pol["max_records"] else N, f"limit {int(pol['max_records'])}"),
            "balance": (Y if top_share <= pol["max_host_share"] else N, f"largest host share {top_share:.0%}"),
            "endocrine": (Y if age <= timedelta(days=pol["max_age_days"]) else N, f"searched {age.days} days ago"),
            "instincts": (Y if unknown == 0 else A, f"{unknown} records with unknown licence (owner to judge)"),
            "reproduction": (Y if b["merkle_root"] == merkle_root([sha(r) for r in recs]) else N, "Merkle root holds"),
        }
        yes = sum(v == Y for v, _ in votes.values())
        no = sum(v == N for v, _ in votes.values())
        passed = yes + no >= 5 and yes > no and bool(recs)
        decision = {"passed": passed, "yes": yes, "no": no, "abstain": len(votes) - yes - no,
                    "votes": {k: {"vote": v, "why": w} for k, (v, w) in votes.items()}}
        b["decision"] = decision
        if not passed:
            b["stages"].append({"stage": "ceased", "at": self.now(), "digest": sha(decision), "note": "refused"})
            self.ceased_dir.mkdir(exist_ok=True)
            (self.ceased_dir / f"{bid}.json").write_text(json.dumps(b, indent=1, ensure_ascii=False), encoding="utf-8")
            self._batch_path(bid).unlink()
            return decision
        self._advance(b, "approved", decision, f"{yes} yes, {no} no")
        head = self.head()
        b["header"] = {"height": head["header"]["height"] + 1, "prev_hash": head["block_hash"],
                       "merkle_root": b["merkle_root"], "records": len(recs), "kind": b["kind"],
                       "batch_id": bid, "stage_log": sha(b["stages"]), "policy_hash": sha(self.policy().to_json()),
                       "decision": {k: decision[k] for k in ("yes", "no", "abstain")}, "created_at": self.now()}
        b["block_hash"] = sha(b["header"])
        b["signatures"] = {}
        self._save(b)
        return decision

    # 6. sign
    def sign(self, bid: str, name: str, key: Ed25519PrivateKey) -> bool:
        """Add one signature. Returns True once the required signers and the quorum have signed."""
        b, policy = self.load(bid), self.policy()
        if b["stages"][-1]["stage"] not in ("approved", "signed"):
            raise ChainError(f"batch {bid} is not approved")
        if policy.signers.get(name) != public_hex(key):
            raise ChainError(f"{name} is not a signer in the genesis policy, or the key does not match")
        b["signatures"][name] = key.sign(bytes.fromhex(b["block_hash"])).hex()
        done = self._quorum(b["signatures"], policy)
        if done and b["stages"][-1]["stage"] == "approved":
            self._advance(b, "signed", sorted(b["signatures"]), ", ".join(sorted(b["signatures"])))
        self._save(b)
        return done

    @staticmethod
    def _quorum(sigs, policy) -> bool:
        return set(policy.required) <= set(sigs) and len(sigs) >= policy.quorum

    # 7. register
    def register(self, bid: str) -> dict:
        b, policy = self.load(bid), self.policy()
        if b["stages"][-1]["stage"] != "signed":
            raise ChainError(f"batch {bid} is not fully signed")
        head = self.head()
        if b["header"]["prev_hash"] != head["block_hash"]:
            raise ChainError("another block was registered since approval: approve this batch again")
        b["stages"].append({"stage": "registered", "at": self.now(), "digest": b["block_hash"], "note": ""})
        block = {"header": b["header"], "block_hash": b["block_hash"], "signatures": b["signatures"],
                 "records": b["records"], "stages": b["stages"], "audit": b["audit"], "decision": b["decision"]}
        self._check_block(block, head, policy)
        self._write_block(block)
        self._batch_path(bid).unlink()
        return block

    # -- verification --

    def _check_signatures(self, block, policy) -> None:
        for name, sig in block["signatures"].items():
            pub = policy.signers.get(name)
            if pub is None or not verify_sig(pub, sig, bytes.fromhex(block["block_hash"])):
                raise ChainError(f"block {block['header']['height']}: bad signature from {name}")
        # genesis needs the required signers (the owner founds the chain); every later block needs the quorum too
        enough = (set(policy.required) <= set(block["signatures"]) if block["header"]["height"] == 0
                  else self._quorum(block["signatures"], policy))
        if not enough:
            raise ChainError(f"block {block['header']['height']}: required signers or quorum missing")

    def _check_block(self, block, prev, policy) -> None:
        h = block["header"]
        if sha(h) != block["block_hash"]:
            raise ChainError(f"block {h['height']}: header does not match its hash")
        if prev is not None:
            if h["prev_hash"] != prev["block_hash"] or h["height"] != prev["header"]["height"] + 1:
                raise ChainError(f"block {h['height']}: does not follow block {prev['header']['height']}")
            if h["policy_hash"] != sha(policy.to_json()):
                raise ChainError(f"block {h['height']}: signed under a different policy")
            if h["stage_log"] != sha([s for s in block["stages"] if STAGES.index(s["stage"]) <= 4]):
                raise ChainError(f"block {h['height']}: stage log altered")
        if merkle_root([sha(r) for r in block["records"]]) != h["merkle_root"] or len(block["records"]) != h["records"]:
            raise ChainError(f"block {h['height']}: records do not match the Merkle root")
        self._check_signatures(block, policy)

    def verify(self) -> int:
        """Check every block, every link, every record and every signature. Returns the height."""
        blocks = self.blocks()
        if not blocks:
            raise ChainError("empty chain")
        policy = Policy.from_json(blocks[0]["header"]["policy"])
        prev, ids = None, set()
        for i, blk in enumerate(blocks):
            if blk["header"]["height"] != i:
                raise ChainError(f"block file {i} holds height {blk['header']['height']}")
            self._check_block(blk, prev, policy)
            for r in blk["records"]:
                if r["id"] in ids:
                    raise ChainError(f"record {r['id']} registered twice")
                ids.add(r["id"])
            prev = blk
        return len(blocks) - 1

    def records(self) -> Iterator[Tuple[int, dict]]:
        """Registered records, for training. Refuses to read a chain that does not verify."""
        self.verify()
        for b in self.blocks():
            for r in b["records"]:
                yield b["header"]["height"], r


def collect_files(paths: List[str | Path], tier: int, ref: Optional[str] = None, now: Callable[[], str] = utcnow
                  ) -> List[dict]:
    """The other search: your own files (notes, transcriptions) as pages for the chain."""
    pages = []
    for p in map(Path, paths):
        text = p.read_text(encoding="utf-8")
        paras = [re.sub(r"\s+", " ", x).strip() for x in re.split(r"\n\s*\n", text) if x.strip()]
        joined = "\n".join(paras)
        pages.append({"url": str(p), "final_url": ref or p.name, "fetched_at": now(), "status": 200,
                      "content_type": "text/plain", "title": p.stem, "lang": "", "licence": "owner",
                      "paragraphs": paras, "sha256": hashlib.sha256(joined.encode()).hexdigest(),
                      "robots": "owner-supplied", "tier": tier})
    return pages


def to_sids(records):
    """Registered records as SIDs, for the encoder and `ask`. Web text is tier 3 (Graded), status Open."""
    from ..mind.sid import Sid, SourceRef, Status, Tier

    out = []
    for height, r in records:
        s = r["source"]
        term = s.get("title") or urllib.parse.urlsplit(s["ref"]).netloc or s["ref"]
        out.append(Sid.new(f"b{height}:{r['id'][:12]}", term, r["text"], Status.Open, False,
                           [SourceRef.new(Tier(s["tier"]), s["ref"])]))
    return out
