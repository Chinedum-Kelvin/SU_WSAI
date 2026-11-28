# WSAI Knowledge Pack

Built 16 November 2026 for Chidalu Kelvin Chinedum, to move the work extracted so far (handwritten notebooks, phone notes, audio recordings, the added note, and the Notes-folder working documents) into WSAI as its secondary source, with the Holy Bible, NASB 1995, as its primary source.

Nothing in this pack is invented. Every record carries a reference back to the page, note or recording it came from. Where Claude arranged or summarised, the file says so and is tagged tier 2.

## What is inside

| Folder | What it holds | Start with |
| --- | --- | --- |
| 00_source_policy | The order of authority, how to grade new sources, and a register of every source set | source_hierarchy.md |
| 01_primary_NASB1995 | The slot for the Bible text (not included: it needs Lockman's permission), the file format, and the 66 book names | README.md |
| 02_secondary_corpus | corpus.jsonl: 508 records, about 428,990 words; 335 records (about 53,736 words) are his own words. Also the full typed transcripts, the 29 raw audio machine texts, and the Notes-folder documents as plain text | corpus.jsonl |
| 03_derived_compilations | The Compilation of All Notes, God in Matter Realised Draft 2, the audio compilation, and the phone-notes extract, as Markdown | God_in_Matter_Realised_Working_Draft_2.md |
| 04_knowledge | Glossary (45 terms, wording as written, with references), first dated appearance of 20 concepts, the 16 open decisions, and every Bible reference found in the notes | glossary.json |
| 05_memory | Who the work belongs to, the core summary, a draft system prompt for WSAI, and notes on how he writes | system_prompt.md |
| 06_tools | wsai_kb.py: validate, index, search (Scripture first, then by tier), and add new graded sources. Python 3, standard library only | see below |
| 07_schemas | JSON schemas for a corpus record and an NASB verse | |

## How to use it

```bash
cd WSAI_Knowledge_Pack
python3 06_tools/wsai_kb.py validate
python3 06_tools/wsai_kb.py build
python3 06_tools/wsai_kb.py search "translated transformed transfigured"
```

Search prints results grouped by tier: NASB first (once loaded), then his own words, then working documents, then others' words. Records on hold are left out unless you add `--include-hold`.

To add a new source later (a book, a teacher, a paper), save it as a text file and grade it as you add it:

```bash
python3 06_tools/wsai_kb.py add --file notes/new_teaching.txt --title "Teaching on covenant" \
  --author "Name of teacher" --provenance A --scripture Agrees --kind Doctrine
python3 06_tools/wsai_kb.py build
```

New sources go in at tier 4 by default. Your own new notes go in at tier 1 with `--tier 1 --own`.

## Moving it into WSAI

1. Load the NASB 1995 text, once you have permission, as `01_primary_NASB1995/nasb1995.jsonl`.
2. Give WSAI `05_memory/system_prompt.md` (edit it first) and `00_source_policy/source_hierarchy.md` as its standing instructions.
3. Use `corpus.jsonl` as the retrieval store. Each record is one page, note or recording, with its tier, date, voice and hold flag, so the AI can cite exactly and keep his words apart from others'.
4. Load `04_knowledge/glossary.json` and `open_decisions.md` so the AI knows his terms and knows which questions are still his to decide.
5. Keep `03_derived_compilations` for structure and overview only; when quoting, go back to the tier 1 record.

## Things to know before use

- **Bible text.** The NASB is © The Lockman Foundation. Their terms allow up to 500 verses quoted without written permission (not a complete book, and not more than 25% of the work). A full copy inside an AI needs their permission. Details in 01_primary_NASB1995/README.md.
- **On hold (12 records).** Audio A10 holds one passage that names ethnic and religious groups as partners of another kingdom; review and restate it before use. The 11 AI-generated critiques and reviews are on hold too: use them only to test a claim.
- **Audio is low confidence.** The recordings were machine-transcribed. Words in [brackets] are guesses at mishearings, not his words. Re-transcribing is suggestion 1 in the suggestions doc.
- **Left out.** Personal letters ("My Love Languages"), private phone notes (accounts, keys, personal messages), the 2022 coursework recording and one duplicate recording. Email addresses were removed from the working documents.
- **Phone dates** are the phone's saved time unless the note title gives a date, so a phone date may be a later edit.

## Counts

| Source | Tier | Records |
| --- | --- | --- |
| added_note | 1 | 1 |
| audio_recordings_2022 | 1 | 13 |
| handwritten_set1 | 1 | 41 |
| handwritten_set2 | 1 | 165 |
| phone_notes_tecno_spark_7p | 1 | 115 |
| working_documents_notes_folder | 2 | 85 |
| audio_recordings_2022 | 3 | 1 |
| phone_notes_tecno_spark_7p | 3 | 76 |
| working_documents_notes_folder | 3 | 11 |
