#!/usr/bin/env python3
"""WSAI knowledge-base tool (standard library only, Python 3.8+).

Commands (run from the pack's top folder):
  python3 06_tools/wsai_kb.py validate
  python3 06_tools/wsai_kb.py build                 # builds 06_tools/index.json
  python3 06_tools/wsai_kb.py search "translated transformed" [-k 8] [--include-hold]
  python3 06_tools/wsai_kb.py add --file new.txt --title "..." --author "..." --tier 4 \
        --provenance B --scripture Silent --kind Doctrine --transcription Exact [--hold] [--date 2026-11-20]

Search order: NASB 1995 (tier 0, if 01_primary_NASB1995/nasb1995.jsonl is present) first,
then the secondary corpus by tier (1, 2, 3, 4). Records on hold are left out unless asked.
"""
import argparse, csv, json, math, os, re, sys, datetime
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORPUS = os.path.join(ROOT, '02_secondary_corpus', 'corpus.jsonl')
NASB = os.path.join(ROOT, '01_primary_NASB1995', 'nasb1995.jsonl')
INDEX = os.path.join(ROOT, '06_tools', 'index.json')
REGISTRY = os.path.join(ROOT, '00_source_policy', 'sources_registry.csv')
REQ = ['id', 'tier', 'source_set', 'ref', 'text', 'voice', 'hold']
VOICES = {'own', 'own_spoken', 'study_note_source_not_named', 'attributed', 'working_document', 'external_ai', 'external'}
TAGS = {None, 'Held', 'Claim', 'Model', 'Test', 'Open'}
WORD = re.compile(r"[a-z0-9]+")


def load(path):
    out = []
    if not os.path.exists(path):
        return out
    with open(path, encoding='utf-8') as f:
        for n, line in enumerate(f, 1):
            line = line.strip()
            if line:
                try:
                    out.append(json.loads(line))
                except json.JSONDecodeError as e:
                    sys.exit(f'{path} line {n}: bad JSON ({e})')
    return out


def validate(_=None):
    recs, errs, ids = load(CORPUS), [], set()
    for i, r in enumerate(recs, 1):
        for k in REQ:
            if k not in r:
                errs.append(f'line {i}: missing {k}')
        if r.get('id') in ids:
            errs.append(f'line {i}: duplicate id {r.get("id")}')
        ids.add(r.get('id'))
        if not isinstance(r.get('tier'), int) or not 0 <= r['tier'] <= 4:
            errs.append(f'line {i}: tier must be 0-4')
        if r.get('voice') not in VOICES:
            errs.append(f'line {i}: unknown voice {r.get("voice")}')
        if r.get('status_tag') not in TAGS:
            errs.append(f'line {i}: unknown status_tag {r.get("status_tag")}')
        if r.get('date') and not re.fullmatch(r'\d{4}-\d{2}-\d{2}', r['date']):
            errs.append(f'line {i}: date must be YYYY-MM-DD')
        if r.get('tier') == 1 and r.get('voice') not in ('own', 'own_spoken'):
            errs.append(f'line {i}: tier 1 is only for his own words')
    nasb = load(NASB)
    print(f'corpus records: {len(recs)}; NASB verses loaded: {len(nasb)}')
    print('\n'.join(errs[:50]) if errs else 'valid')
    return not errs


def chunks(text, size=180, step=150):
    w = text.split()
    if len(w) <= size:
        yield ' '.join(w)
        return
    for s in range(0, len(w), step):
        yield ' '.join(w[s:s + size])
        if s + size >= len(w):
            break


def build(_=None):
    docs = []
    for v in load(NASB):
        docs.append({'tier': 0, 'ref': v['ref'], 'id': 'NASB:' + v['ref'], 'hold': False, 'voice': 'scripture', 'text': v['text']})
    for r in load(CORPUS):
        for j, c in enumerate(chunks(r['text'])):
            docs.append({'tier': r['tier'], 'ref': r['ref'], 'id': f"{r['id']}#{j}", 'hold': r['hold'], 'voice': r['voice'],
                         'title': r.get('title'), 'date': r.get('date'), 'text': c})
    df = Counter()
    for d in docs:
        toks = WORD.findall(d['text'].lower())
        d['tf'] = Counter(toks)
        d['len'] = len(toks)
        df.update(set(toks))
    idx = {'built': datetime.datetime.now().isoformat(timespec='seconds'), 'N': len(docs), 'df': df,
           'avgdl': sum(d['len'] for d in docs) / max(1, len(docs)), 'docs': docs}
    with open(INDEX, 'w', encoding='utf-8') as f:
        json.dump(idx, f, ensure_ascii=False)
    print(f'indexed {len(docs)} passages ({sum(d["tier"] == 0 for d in docs)} NASB verses) -> {INDEX}')


def search(a):
    if not os.path.exists(INDEX):
        build()
    idx = json.load(open(INDEX, encoding='utf-8'))
    q = WORD.findall(a.query.lower())
    N, avg, df = idx['N'], idx['avgdl'], idx['df']
    k1, b = 1.5, 0.75
    by_tier = defaultdict(list)
    for d in idx['docs']:
        if d['hold'] and not a.include_hold:
            continue
        s = 0.0
        for t in q:
            f = d['tf'].get(t, 0)
            if f:
                idf = math.log(1 + (N - df[t] + 0.5) / (df[t] + 0.5))
                s += idf * f * (k1 + 1) / (f + k1 * (1 - b + b * d['len'] / avg))
        if s > 0:
            by_tier[d['tier']].append((s, d))
    names = {0: 'NASB 1995 (primary)', 1: 'His own words', 2: 'Working documents and arrangements', 3: "Others' words / AI critiques (context only)", 4: 'Added external sources'}
    if not by_tier:
        print('No matches.')
    for t in sorted(by_tier):
        hits = sorted(by_tier[t], key=lambda x: -x[0])[:a.k]
        print(f'\n== Tier {t}: {names.get(t)} ==')
        for s, d in hits:
            flag = ' [HOLD]' if d['hold'] else ''
            print(f"- {d['ref']}{flag} ({d.get('date') or 'undated'}) score {s:.2f}\n  {d['text'][:300]}")


def add(a):
    text = open(a.file, encoding='utf-8').read().strip()
    if a.tier in (0, 1) and not a.own:
        sys.exit('Tier 0 is only the NASB file; tier 1 is only your own words (pass --own to confirm).')
    recs = load(CORPUS)
    base = 'Ext_' + re.sub(r'[^A-Za-z0-9]+', '_', a.title)[:60]
    rid, n = base, 2
    ids = {r['id'] for r in recs}
    while rid in ids:
        rid, n = f'{base}_{n}', n + 1
    r = {'id': rid, 'tier': a.tier, 'source_set': a.source_set, 'ref': a.title, 'title': a.title, 'date': a.date,
         'date_basis': 'given when added' if a.date else None, 'author': a.author,
         'voice': 'own' if a.own else 'external', 'text': text, 'transcription': a.transcription, 'confidence': a.transcription,
         'status_tag': a.status, 'hold': a.hold, 'hold_reason': a.hold_reason, 'see_also': [], 'file': os.path.relpath(a.file, ROOT),
         'grade': {'provenance': a.provenance, 'scripture_agreement': a.scripture, 'kind': a.kind,
                   'graded_on': datetime.date.today().isoformat()}}
    if a.scripture == 'Contradicts' and not a.hold:
        r['hold'], r['hold_reason'] = True, 'graded as contradicting Scripture'
    with open(CORPUS, 'a', encoding='utf-8') as f:
        f.write(json.dumps(r, ensure_ascii=False) + '\n')
    with open(REGISTRY, 'a', newline='', encoding='utf-8') as f:
        csv.writer(f).writerow([a.source_set, a.tier, a.provenance, a.scripture, a.kind, a.transcription, 1, int(r['hold']), a.title])
    print(f'added {rid} (tier {a.tier}{", on hold" if r["hold"] else ""}). Run "build" to re-index.')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = p.add_subparsers(dest='cmd', required=True)
    sp.add_parser('validate').set_defaults(fn=validate)
    sp.add_parser('build').set_defaults(fn=build)
    s = sp.add_parser('search'); s.add_argument('query'); s.add_argument('-k', type=int, default=5)
    s.add_argument('--include-hold', action='store_true'); s.set_defaults(fn=search)
    d = sp.add_parser('add'); d.add_argument('--file', required=True); d.add_argument('--title', required=True)
    d.add_argument('--author', required=True); d.add_argument('--tier', type=int, default=4); d.add_argument('--own', action='store_true')
    d.add_argument('--source-set', default='external_added'); d.add_argument('--date')
    d.add_argument('--provenance', choices=['A', 'B', 'C'], required=True)
    d.add_argument('--scripture', choices=['Agrees', 'Silent', 'Tension', 'Contradicts'], required=True)
    d.add_argument('--kind', choices=['Testimony', 'Doctrine', 'Model', 'Data', 'Method'], required=True)
    d.add_argument('--transcription', choices=['Exact', 'High', 'Low'], default='Exact')
    d.add_argument('--status', choices=['Held', 'Claim', 'Model', 'Test', 'Open'])
    d.add_argument('--hold', action='store_true'); d.add_argument('--hold-reason')
    d.set_defaults(fn=add)
    a = p.parse_args()
    ok = a.fn(a)
    if a.cmd == 'validate' and not ok:
        sys.exit(1)
