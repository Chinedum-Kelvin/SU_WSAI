"""Render docs/registry/registry.json as docs/registry/REGISTRY.md (decision U2, 15 December 2026)."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CORES = {0: "The whole SU", 1: "Core 1: Protocols", 2: "Core 2: Substrate", 3: "Core 3: Energy",
         4: "Core 4: Word and SID", 5: "Core 5: Entities", 6: "Core 6: Intelligence",
         7: "Core 7: Realms", 8: "Core 8: Bridge and training space", 9: "Core 9: Records and the owner's door"}


def render() -> str:
    reg = json.loads((ROOT / "docs/registry/registry.json").read_text(encoding="utf-8"))
    out = ["# SU registry", "", reg["about"], "",
           "Evidence, in order: " + ", then ".join(reg["scale_evidence"][:7]) + ". Beside them: Held and Open.", ""]
    counts = {}
    for it in reg["items"]:
        counts[it["evidence"]] = counts.get(it["evidence"], 0) + 1
    out.append("**Counts:** " + "; ".join(f"{k} {v}" for k, v in sorted(counts.items())))
    for core in sorted(CORES):
        rows = [i for i in reg["items"] if i["core"] == core]
        if not rows:
            continue
        out += ["", f"## {CORES[core]}", "", "| Item | Source | Refs | Evidence | Where | Note |", "| --- | --- | --- | --- | --- | --- |"]
        for i in rows:
            out.append(f"| {i['name']} | {i['source']} | {i['refs']} | {i['evidence']} | {i.get('where','')} | {i.get('note','')} |")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    (ROOT / "docs/registry/REGISTRY.md").write_text(render(), encoding="utf-8")
    print("wrote docs/registry/REGISTRY.md")
