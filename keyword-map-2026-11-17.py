#!/usr/bin/env python3
"""Map the 143 Planner keywords to FigureQuick pages (2026-11-17).

For each keyword: find the best-matching page by token overlap against
slug + title + H1, then classify MATCH / PARTIAL / GAP / SKIP.
Output: keyword-map-2026-11-17.csv + summary on stdout.
"""
import csv
import json
import re

PAGES = json.load(open('/tmp/page-inventory.json'))
KW = list(csv.DictReader(open('/home/hatch/workspace/user/files/KeywordStats_11_17_2026__2.csv',
                              encoding='utf-8-sig')))

STOP = {'calculator', 'calculators', 'online', 'free', 'app', 'college', 'the', 'a', 'an', 'for', 'to', 'my', 'best'}

FOREIGN = {'calculadora', 'kalkulator'}
BRAND = {'desmos'}
GENERIC = {'calc', 'cal', 'calcu', 'calcul', 'calculate', 'calculation', 'calc solver'}


def tokens(s):
    s = s.lower().replace("'", '').replace('-', ' ')
    return [t for t in re.split(r'[^a-z0-9]+', s) if t and t not in STOP]


def score(kw_tokens, slug, title, h1):
    hay = set(tokens(slug.replace('-', ' ')) + tokens(title) + tokens(h1))
    if not kw_tokens:
        return 0.0, 0
    hit = sum(1 for t in kw_tokens if t in hay)
    return hit / len(kw_tokens), hit


rows = []
for k in KW:
    kw = k['Keyword']
    imp = int(k['Impressions'])
    kl = kw.lower().strip()
    kt = tokens(kw)
    best, best_score, best_hits = None, 0.0, 0
    for slug, p in PAGES.items():
        s, h = score(kt, slug, p['title'], p['h1'])
        if (s, h) > (best_score, best_hits):
            best, best_score, best_hits = slug, s, h
    if kl in FOREIGN:
        cls = 'SKIP-foreign'
    elif kl in BRAND or 'desmos' in kl:
        cls = 'SKIP-brand'
    elif kl in GENERIC:
        cls = 'SKIP-generic'
    elif best_score >= 1.0:
        cls = 'MATCH'
    elif best_score >= 0.5:
        cls = 'PARTIAL'
    else:
        cls = 'GAP'
    rows.append({'keyword': kw, 'impressions': imp, 'class': cls,
                 'page': best or '', 'score': round(best_score, 2)})

rows.sort(key=lambda r: r['impressions'], reverse=True)
with open('/home/hatch/workspace/goals/feepilot-calcvault-site-launch/hidden_files/keyword-map-2026-11-17.csv',
          'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=['keyword', 'impressions', 'class', 'page', 'score'])
    w.writeheader()
    w.writerows(rows)

from collections import Counter
print('total:', len(rows), '| total impressions:', sum(r['impressions'] for r in rows))
print(Counter(r['class'] for r in rows))
for cls in ['MATCH', 'PARTIAL', 'GAP', 'SKIP-foreign', 'SKIP-brand', 'SKIP-generic']:
    sub = [r for r in rows if r['class'] == cls]
    print(f"\n== {cls} ({len(sub)}, {sum(r['impressions'] for r in sub):,} impressions) ==")
    for r in sub:
        print(f"  {r['impressions']:>8,}  {r['keyword']:<42} -> {r['page']} ({r['score']})")
