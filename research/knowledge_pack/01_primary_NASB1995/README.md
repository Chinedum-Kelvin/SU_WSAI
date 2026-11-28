# NASB 1995: the primary source

The Bible text is not included in this pack. The New American Standard Bible is copyrighted by The Lockman Foundation, and putting the full text into your AI needs their permission.

## What the licence allows without asking
Lockman's published terms let you quote up to 500 verses without written permission, as long as the verses are not a complete book of the Bible and are not more than 25% of the work they appear in. A full-text copy inside an AI is well beyond that, so ask Lockman for permission first (lockman.org, the permissions page). If your AI is only for your own private study, say that in your request.

## Notice to show with any quoted verse
Scripture quotations taken from the (NASB®) New American Standard Bible®, Copyright © 1960, 1971, 1977, 1995 by The Lockman Foundation. Used by permission. All rights reserved. lockman.org

## Format the tools expect
Put the licensed text in this folder as `nasb1995.jsonl`, one verse per line:

```json
{"book": "John", "chapter": 1, "verse": 14, "ref": "John 1:14", "text": "…", "translation": "NASB1995"}
```

Book names follow `books.json` in this folder (66 books, Protestant order). When the file is present, `06_tools/build_index.py` indexes it as tier 0 and every search returns Scripture first.

## Your own verse links
`04_knowledge/scripture_references.csv` lists every Bible reference found in your notes and working documents, with the record it came from. Once the NASB text is loaded, these become links from your words to the verses.
