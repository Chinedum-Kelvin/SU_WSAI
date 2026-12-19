"""His library, in one place: find every copy, keep one, and carry it away whole.

His words (19 December 2026): "I do not want my works redundant or scattered anywhere and anyhow... I want to
be able to call upon all my work at once and carry them away whenever I want".

Two commands:

    python tools/library.py audit  [--extra DIR ...]
        Reads every file in the repository (and any extra folders, such as his PC folders). For each it finds:
        - whose it is (the knowledge pack's tiers, research/knowledge_pack/00_source_policy/source_hierarchy.md);
        - every other place that holds the same text (txt, md, docx and pdf compared by their words, not bytes);
        - which of his notes a compilation or batch merely repeats.
        It writes docs/library/AUDIT.md (to read) and docs/library/audit.json (for the export). Nothing is moved
        or deleted.

    python tools/library.py export [--out DIR] [--yours-only]
        Builds one folder and one zip, "SU_Library_<date>", with one copy of each text:
          1_Yours/                his own words: notebooks, phone notes, audio (machine text), chat notes
          2_Yours_with_AI_help/   his working documents (theses, drafts), each text once
          3_Built_with_Claude/    the specification, decisions, results and the code, as a git bundle
          4_Others_and_AI/        others' words and AI critiques he kept (tier 3), each text once
        and MANIFEST.md: every file, its sha256, and where its other copies were found. With --yours-only, only
        part 1 is written.

Whose a file is (the knowledge pack's tiers):
- tier 1, his own words: import/tier1 (the 332 notes, one file each), import/tier1_short, import/tier1_chat,
  and the audio machine text.
- tier 2, made by him with AI help: his notes-folder working documents.
- tier 3, others' words and AI critiques: "Case against me", the AI reviews and audits.
- built: what Claude and he built here (code, specification, decisions, results, compilations).
- outside: files in the notes folder that are not about the pursuit (World Doctors Network).
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path
from typing import Dict, List, Optional

ROOT = Path(__file__).resolve().parents[1]
SKIP_DIRS = {".git", "__pycache__", ".pytest_cache", "su_wsai.egg-info", "keys", "su_state", "node_modules", "chain"}
TEXT_EXT = {".txt", ".md", ".toml", ".rs", ".py", ".csv", ".tsv", ".json", ".jsonl", ".html", ".bat", ".cfg", ".ini",
            ".yml", ".yaml"}
NEAR = 0.9  # two texts sharing this much of their five-word runs are drafts of one text
OUTSIDE = ("World Doctors Network", "WDN")
TIER3_NAMES = ("Case against me", "Case_against_me", "Critical Review", "Critical_Review", "Peer Review",
               "Peer_Review", "mini Audit", "public fake thesis")


def words(path: Path) -> Optional[str]:
    """The file's words, whitespace collapsed; None for files with no text to compare."""
    ext = path.suffix.lower()
    try:
        if ext in TEXT_EXT:
            raw = path.read_text(encoding="utf-8", errors="replace")
        elif ext == ".docx":
            import docx

            d = docx.Document(str(path))
            parts = [p.text for p in d.paragraphs]
            for t in d.tables:
                for row in t.rows:
                    parts.extend(c.text for c in row.cells)
            raw = "\n".join(parts)
        elif ext == ".pdf":
            import pypdf

            raw = "\n".join((pg.extract_text() or "") for pg in pypdf.PdfReader(str(path)).pages)
        else:
            return None
    except Exception:
        return None
    w = re.sub(r"\s+", " ", raw).strip()
    return w or None


def whose(rel: str) -> str:
    if rel.startswith(("import/tier1/", "import/tier1_short/", "import/tier1_chat/")):
        return "yours"
    if "audio_raw_machine_text/" in rel:
        return "yours"
    if any(k in rel for k in OUTSIDE):
        return "outside"
    if any(k in rel for k in TIER3_NAMES):
        return "others_and_ai"
    if rel.startswith("research/notes_folder/"):
        return "yours_with_ai"
    return "built"


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def files(base: Path):
    for p in sorted(base.rglob("*")):
        if p.is_file() and not any(part in SKIP_DIRS for part in p.relative_to(base).parts):
            yield p


def audit(extra: List[Path]) -> Dict:
    rows = []
    for base, label in [(ROOT, "")] + [(e, f"[{e.name}]/") for e in extra]:
        for p in files(base):
            rel = label + p.relative_to(base).as_posix()
            w = words(p)
            rows.append({"path": rel, "abs": str(p), "bytes": p.stat().st_size, "sha256": sha(p),
                         "text_key": hashlib.sha256(w.encode()).hexdigest() if w else None,
                         "whose": whose(rel if not label else rel[len(label):]), "words": len(w.split()) if w else 0,
                         "_w": w})
    # the same text in more than one place
    groups: Dict[str, List[dict]] = {}
    for r in rows:
        key = r["text_key"] or ("bytes:" + r["sha256"])
        groups.setdefault(key, []).append(r)
    dupes = [g for g in groups.values() if len(g) > 1]
    # which of his notes another file merely repeats (compilations, batches, transcripts, the corpus)
    notes = [r for r in rows if r["path"].startswith("import/tier1/") and r["_w"] and r["words"] >= 8]
    big = [r for r in rows if r["_w"] and not r["path"].startswith("import/tier1/") and r["words"] >= 40]
    repeats = {}
    for b in big:
        text = b["_w"]
        if b["path"].endswith(".jsonl"):  # the corpus stores text with escapes; read its records
            try:
                text = " ".join(re.sub(r"\s+", " ", json.loads(line).get("text", "")).strip()
                                for line in Path(b["abs"]).read_text(encoding="utf-8").splitlines() if line.strip())
            except Exception:
                pass
        n = sum(1 for nt in notes if nt["_w"] in text)
        if n:
            repeats[b["path"]] = n
    # near copies: drafts and re-saves of one text (outside the code), by shared five-word runs
    def runs(w):
        t = w.lower().split()
        return {" ".join(t[i:i + 5]) for i in range(max(0, len(t) - 4))}
    cand = [r for r in rows if r["_w"] and r["whose"] != "built" and r["words"] >= 50
            and not r["path"].startswith("import/tier1/")]
    sets = {r["path"]: runs(r["_w"]) for r in cand}
    near = []
    for i, a_ in enumerate(cand):
        for b_ in cand[i + 1:]:
            if a_["text_key"] == b_["text_key"]:
                continue
            A, B = sets[a_["path"]], sets[b_["path"]]
            if not A or not B:
                continue
            j = len(A & B) / min(len(A), len(B))
            if j >= NEAR:
                near.append({"a": a_["path"], "b": b_["path"], "shared": round(j, 3),
                             "a_words": a_["words"], "b_words": b_["words"]})
    # the same text in another format: a machine conversion (the knowledge pack's .docx.txt files) or the same
    # name saved as .txt, .docx and .pdf. The export keeps one: the original (docx, then pdf, then txt).
    conv = []
    wd = "research/knowledge_pack/02_secondary_corpus/working_documents/"
    originals = {}
    for r in rows:
        if r["path"].startswith("research/notes_folder/"):
            flat = r["path"][len("research/notes_folder/"):].replace("/", "_").replace(" ", "_")
            originals[flat + ".txt"] = r["path"]
    for r in rows:
        if r["path"].startswith(wd) and r["path"][len(wd):] in originals:
            conv.append({"copy": r["path"], "original": originals[r["path"][len(wd):]], "why": "machine conversion"})
    near_pairs = {(n["a"], n["b"]) for n in near if n["shared"] >= 0.95}
    rank = {".docx": 0, ".pdf": 1, ".txt": 2, ".md": 2}
    for a_, b_ in near_pairs:
        pa, pb = Path(a_), Path(b_)
        if pa.parent == pb.parent and pa.stem == pb.stem and pa.suffix != pb.suffix:
            keep, drop = sorted((a_, b_), key=lambda x: rank.get(Path(x).suffix.lower(), 3))
            conv.append({"copy": drop, "original": keep, "why": "same text, other format"})
    for r in rows:
        r.pop("_w", None)
    by_whose: Dict[str, int] = {}
    for r in rows:
        by_whose[r["whose"]] = by_whose.get(r["whose"], 0) + 1
    return {"made": dt.datetime.now().isoformat(timespec="seconds"), "files": rows, "duplicate_groups": dupes,
            "repeats_his_notes": repeats, "near_copies": near, "other_format": conv, "counts": by_whose, "notes": len(notes)}


def write_audit(a: Dict) -> None:
    out = ROOT / "docs" / "library"
    out.mkdir(parents=True, exist_ok=True)
    keep = dict(a, files=[{k: v for k, v in r.items() if k != "abs"} for r in a["files"]],
                duplicate_groups=[[{k: v for k, v in r.items() if k != "abs"} for r in g] for g in a["duplicate_groups"]])
    (out / "audit.json").write_text(json.dumps(keep, indent=1, ensure_ascii=False), encoding="utf-8")
    L = ["# Library audit", "",
         f"Made {a['made']} by `python tools/library.py audit`. Nothing was moved or deleted.", "",
         "## Whose the files are", "", "| Whose | Files |", "| --- | --- |"]
    names = {"yours": "Yours (tier 1, your own words)", "yours_with_ai": "Yours, with AI help (tier 2)",
             "others_and_ai": "Others' words and AI critiques (tier 3)", "built": "Built here (code, docs)",
             "outside": "Outside the pursuit"}
    for k in ("yours", "yours_with_ai", "others_and_ai", "built", "outside"):
        L.append(f"| {names[k]} | {a['counts'].get(k, 0)} |")
    texty = [g for g in a["duplicate_groups"] if any(r["whose"] != "built" for r in g)]
    L += ["", f"## The same text in more than one place ({len(texty)} groups touching your works)", "",
          "Each group is one text. The first is the copy the export keeps; the others are repeats.", ""]
    for g in sorted(texty, key=lambda g: g[0]["path"]):
        g = sorted(g, key=keep_order)
        L.append(f"- **{g[0]['path']}** ({g[0]['whose']}), also at: " + "; ".join(f"`{r['path']}`" for r in g[1:]))
    L += ["", f"## Files that repeat your notes (of {a['notes']} notes in import/tier1)", "",
          "| File | Your notes it repeats word for word |", "| --- | --- |"]
    for path, n in sorted(a["repeats_his_notes"].items(), key=lambda kv: -kv[1]):
        L.append(f"| `{path}` | {n} |")
    L += ["", f"## The same text in another format ({len(a['other_format'])}; the export keeps the original only)", ""]
    for c in sorted(a["other_format"], key=lambda c: c["original"]):
        L.append(f"- `{c['original']}` kept; `{c['copy']}` is its {c['why']}")
    L += ["", f"## Near copies: drafts or re-saves of one text ({len(a['near_copies'])} pairs)", "",
          "Share means: of the shorter text's five-word runs, how many the other holds. 1.0 means the shorter is "
          "wholly inside the longer. These are not removed by the export; each needs your eye.", "",
          "| One | The other | Share | Words |", "| --- | --- | --- | --- |"]
    for n in sorted(a["near_copies"], key=lambda n: (-n["shared"], n["a"])):
        L.append(f"| `{n['a']}` | `{n['b']}` | {n['shared']} | {n['a_words']} / {n['b_words']} |")
    (out / "AUDIT.md").write_text("\n".join(L) + "\n", encoding="utf-8")


def keep_order(r: dict):
    """Which copy to keep: his canonical folders first, then originals over converted text, then the shortest path."""
    p = r["path"]
    rank = 0 if p.startswith("import/tier1") else 1 if p.startswith("research/notes_folder/") else 2
    copyish = any(k in p.lower() for k in (" - copy", "duplicate", "copy of", ".docx.txt", ".txt.txt"))
    fmt = 0 if p.lower().endswith((".docx", ".pdf")) else 1
    return (rank, copyish, fmt, len(p), p)


def export(out_dir: Path, yours_only: bool) -> Path:
    a_path = ROOT / "docs" / "library" / "audit.json"
    a = json.loads(a_path.read_text(encoding="utf-8")) if a_path.exists() else audit([])
    stamp = dt.date.today().isoformat()
    dest = out_dir / f"SU_Library_{stamp}"
    if dest.exists():
        shutil.rmtree(dest)
    part = {"yours": "1_Yours", "yours_with_ai": "2_Yours_with_AI_help", "others_and_ai": "4_Others_and_AI"}
    seen: Dict[str, dict] = {}
    copies: Dict[str, List[str]] = {}
    skip = {c["copy"]: c["original"] for c in a.get("other_format", [])}
    for r in sorted(a["files"], key=keep_order):
        if r["whose"] not in part or (yours_only and r["whose"] != "yours"):
            continue
        if r["path"].startswith("["):  # extra folders are audited, not exported
            continue
        if r["path"] in skip:
            copies.setdefault(skip[r["path"]], []).append(r["path"])
            continue
        key = r["text_key"] or ("bytes:" + r["sha256"])
        if key in seen:
            copies.setdefault(seen[key]["path"], []).append(r["path"])
            continue
        seen[key] = r
        target = dest / part[r["whose"]] / tidy(r["path"])
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / r["path"], target)
    if not yours_only:
        b = dest / "3_Built_with_Claude"
        b.mkdir(parents=True, exist_ok=True)
        subprocess.run(["git", "-C", str(ROOT), "bundle", "create", str(b / "SU_WSAI_all_branches.bundle"), "--all"],
                       check=True, capture_output=True)
        (b / "README.md").write_text("The whole repository with every branch and tag. To open it:\n\n"
                                     "    git clone SU_WSAI_all_branches.bundle SU_WSAI\n", encoding="utf-8")
    M = ["# SU Library manifest", "", f"Made {dt.datetime.now().isoformat(timespec='seconds')}. One copy of each text.",
         "", "| File | sha256 | Other copies found (not included) |", "| --- | --- | --- |"]
    for key, r in sorted(seen.items(), key=lambda kv: (part[kv[1]["whose"]], tidy(kv[1]["path"]))):
        M.append(f"| {part[r['whose']]}/{tidy(r['path'])} | {r['sha256'][:16]} | "
                 + ("; ".join(copies.get(r["path"], [])) or "") + " |")
    (dest / "MANIFEST.md").write_text("\n".join(M) + "\n", encoding="utf-8")
    zpath = out_dir / f"SU_Library_{stamp}.zip"
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(dest.rglob("*")):
            if p.is_file():
                z.write(p, p.relative_to(out_dir).as_posix())
    return zpath


def tidy(rel: str) -> str:
    """Where a file sits inside its part: the notes keep their folders, others lose the repository prefix."""
    for prefix, to in (("import/tier1/", "notes/"), ("import/tier1_short/", "notes_short/"),
                       ("import/tier1_chat/", "chat_notes/"), ("research/notes_folder/", ""),
                       ("research/knowledge_pack/02_secondary_corpus/audio_raw_machine_text/", "audio_machine_text/"),
                       ("research/knowledge_pack/02_secondary_corpus/working_documents/", "working_documents_text/")):
        if rel.startswith(prefix):
            return to + rel[len(prefix):]
    return rel


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    s1 = sub.add_parser("audit")
    s1.add_argument("--extra", nargs="*", default=[], type=Path)
    s2 = sub.add_parser("export")
    s2.add_argument("--out", default=ROOT.parent / "SU_Library_exports", type=Path)  # outside the repository
    s2.add_argument("--yours-only", action="store_true")
    a = ap.parse_args(argv)
    if a.cmd == "audit":
        res = audit(a.extra)
        write_audit(res)
        print(json.dumps(res["counts"]), len(res["duplicate_groups"]), "duplicate groups;",
              len(res["repeats_his_notes"]), "files repeat his notes")
    else:
        a.out.mkdir(parents=True, exist_ok=True)
        print(export(a.out, a.yours_only))
    return 0


if __name__ == "__main__":
    sys.exit(main())
