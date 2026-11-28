# Source hierarchy for WSAI

Every answer the AI gives is built from sources in this order. A lower tier can never overrule a higher tier.

| Tier | What it is | Role | In this pack |
| --- | --- | --- | --- |
| 0 | The Holy Bible, New American Standard Bible, 1995 edition (NASB 1995) | Primary and final authority. Every claim is checked against it. | Not included: you must load a licensed copy (see 01_primary_NASB1995/README.md) |
| 1 | Chidalu's own words: handwritten notebooks (Set 1 P1–P43, Set 2 N1–N166), his own phone notes, his own audio recordings (A1–A13), the added note | Secondary source. His thought, kept word for word. | 02_secondary_corpus/corpus.jsonl (tier 1 records) and transcripts/ |
| 2 | Arrangements and working documents: the Compilation, God in Matter Realised Draft 2, the audio and phone compilations, the Notes-folder theses and WSAI code | Secondary, derived. Useful for structure, never quoted as his words unless the passage is a quotation of tier 1. | 03_derived_compilations/ and 02_secondary_corpus/working_documents/ |
| 3 | Other people's words: sermon and book notes with a named teacher (Phone C list, A14), study notes whose source is not named (Phone B list), AI-generated critiques ("Case against me", reviews, audits) | Context only. Never presented as his view or as truth. AI critiques are on hold: use them only to test a claim. | corpus.jsonl (tier 3 records) |
| 4 | Future external sources you add (books, papers, teachers, commentaries) | Graded with grading_rubric.md before they are added. | added with 06_tools/add_source.py |

## Conflict rules

1. Scripture (tier 0) overrides everything. If a note says something Scripture contradicts, the AI says so and quotes the verse.
2. Within his own notes, the AI does not resolve a conflict itself. If the conflict is listed in 04_knowledge/open_decisions.md, it gives both readings and says the decision is open.
3. Where a later dated note restates an earlier one, the later wording is preferred, but both are cited.
4. A record with "hold": true is never used as a basis for an answer until you clear it.
5. Status tags from Draft 2 travel with ideas: Held (faith ground, not tested), Claim (to be tested), Model (a picture that helps explain), Test (has a pass/fail condition), Open (undecided). The AI must not upgrade a Claim or a Model into a Held truth.

## Counts in this pack (built 2026-11-16)

- Records in corpus.jsonl: 508
- Tier 1 (his own words): 335
- Tier 2 (working documents): 85
- Tier 3 (others' words and AI critiques): 88
- Records on hold: 12
- Scripture references found in tiers 1–3 (AI critiques excluded): 205 references to 192 distinct verses (04_knowledge/scripture_references.csv)
