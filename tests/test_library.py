"""The library tool (tools/library.py): one copy of each text, his words kept apart."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import library  # noqa: E402


def test_whose_follows_the_knowledge_pack_tiers():
    assert library.whose("import/tier1/N13.txt") == "yours"
    assert library.whose("import/tier1_chat/Chat_2026-12-19.txt") == "yours"
    assert library.whose("research/notes_folder/SU/THE WHOLE SELF.docx") == "yours_with_ai"
    assert library.whose("research/notes_folder/Case against me/x.docx") == "others_and_ai"
    assert library.whose("research/notes_folder/WDN/x.txt") == "outside"
    assert library.whose("wsai/su/realm.py") == "built"


def test_the_export_holds_each_text_once(tmp_path):
    a = library.audit([])
    assert a["counts"]["yours"] >= 332
    zpath = library.export(tmp_path, yours_only=True)
    assert zpath.exists()
    out = next(p for p in tmp_path.glob("SU_Library_*") if p.is_dir())
    texts = {}
    for p in (out / "1_Yours").rglob("*"):
        if p.is_file():
            w = library.words(p)
            key = w if w else p.read_bytes()
            assert key not in texts, f"{p} repeats {texts.get(key)}"
            texts[key] = p
    assert (out / "1_Yours" / "notes" / "N13.txt").exists()
    assert (out / "1_Yours" / "chat_notes" / "Chat_2026-12-19.txt").exists()
    assert not (out / "2_Yours_with_AI_help").exists()  # yours only
