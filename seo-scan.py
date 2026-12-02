#!/usr/bin/env python3
"""Full-site SEO scan for FigureQuick — titles, meta, h1, canonical, OG, JSON-LD,
alt, internal links, sitemap/robots, speed factors, content depth.
Prints a findings summary. Run from ~/workspace/feepilot-calcvault."""
import os, re, json, glob
from collections import Counter, defaultdict
from html.parser import HTMLParser

SITE = 'site'
BASE = 'https://figurequick.com'
pages = sorted(glob.glob(os.path.join(SITE, '*.html')))
print(f'pages scanned: {len(pages)}')

class P(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title = ''; self.in_title = False
        self.meta = {}; self.h1 = []; self.in_h1 = False
        self.imgs = []; self.links = []; self.canonical = ''
        self.has_viewport = False; self.jsonld_types = []
        self.scripts = []
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'title': self.in_title = True
        if tag == 'meta':
            if a.get('name'): self.meta[a['name'].lower()] = a.get('content', '')
            if a.get('property'): self.meta[a['property'].lower()] = a.get('content', '')
            if a.get('name', '').lower() == 'viewport': self.has_viewport = True
        if tag == 'h1': self.in_h1 = True
        if tag == 'img': self.imgs.append(a.get('alt'))
        if tag == 'a' and a.get('href'): self.links.append(a['href'])
        if tag == 'link' and a.get('rel') == 'canonical': self.canonical = a.get('href', '')
        if tag == 'script' and a.get('type') == 'application/ld+json':
            self.scripts.append('jsonld')
    def handle_data(self, d):
        if self.in_title: self.title += d
        if self.in_h1: self.h1.append(d.strip())
    def handle_endtag(self, tag):
        if tag == 'title': self.in_title = False
        if tag == 'h1': self.in_h1 = False

rows = {}
for path in pages:
    raw = open(path, encoding='utf-8', errors='ignore').read()
    p = P(); p.feed(raw)
    # JSON-LD types
    types = []
    for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', raw, re.S):
        try:
            d = json.loads(m.group(1))
            nodes = d.get('@graph', [d]) if isinstance(d, dict) else []
            for n in nodes:
                if isinstance(n, dict) and n.get('@type'): types.append(n['@type'])
        except Exception:
            types.append('PARSE-ERROR')
    text = re.sub(r'<script.*?</script>|<style.*?</style>|<!--.*?-->|<[^>]+>', ' ', raw, flags=re.S)
    words = len(re.findall(r"[A-Za-z0-9']+", text))
    rows[path] = dict(
        title=p.title.strip(), tlen=len(p.title.strip()),
        desc=p.meta.get('description', ''), dlen=len(p.meta.get('description', '')),
        h1=[h for h in p.h1 if h], canonical=p.canonical,
        og=bool(p.meta.get('og:title')), ogimg=bool(p.meta.get('og:image')),
        tw=bool(p.meta.get('twitter:card')),
        jsonld=types, imgs=p.imgs, links=p.links,
        viewport=p.has_viewport, words=words,
        size=os.path.getsize(path))

def show(label, items, limit=12):
    print(f'\n## {label}: {len(items)}')
    for it in items[:limit]: print('  -', it)
    if len(items) > limit: print(f'  ... and {len(items)-limit} more')

# Titles
show('missing title', [k for k, r in rows.items() if not r['title']])
show('title >60 chars', [f"{os.path.basename(k)} ({r['tlen']})" for k, r in rows.items() if r['tlen'] > 60])
show('title <30 chars', [f"{os.path.basename(k)} ({r['tlen']})" for k, r in rows.items() if 0 < r['tlen'] < 30])
dup_t = [t for t, c in Counter(r['title'] for r in rows.values() if r['title']).items() if c > 1]
show('duplicate titles', dup_t)
# Meta
show('missing meta description', [os.path.basename(k) for k, r in rows.items() if not r['desc']])
show('meta desc >160 chars', [f"{os.path.basename(k)} ({r['dlen']})" for k, r in rows.items() if r['dlen'] > 160])
show('meta desc <70 chars', [f"{os.path.basename(k)} ({r['dlen']})" for k, r in rows.items() if 0 < r['dlen'] < 70])
dup_d = [d for d, c in Counter(r['desc'] for r in rows.values() if r['desc']).items() if c > 1]
show('duplicate meta descriptions', dup_d)
# H1
show('missing h1', [os.path.basename(k) for k, r in rows.items() if not r['h1']])
show('multiple h1', [f"{os.path.basename(k)} ({len(r['h1'])})" for k, r in rows.items() if len(r['h1']) > 1])
dup_h1 = [h for h, c in Counter(h for r in rows.values() for h in r['h1']).items() if c > 1]
show('duplicate h1 text', dup_h1)
# Canonical
show('missing canonical', [os.path.basename(k) for k, r in rows.items() if not r['canonical']])
bad_c = [f"{os.path.basename(k)} -> {r['canonical']}" for k, r in rows.items()
         if r['canonical'] and not r['canonical'].startswith(BASE)]
show('canonical not absolute figurequick.com', bad_c)
# OG/Twitter/viewport
show('missing og:title', [os.path.basename(k) for k, r in rows.items() if not r['og']])
show('missing og:image', [os.path.basename(k) for k, r in rows.items() if not r['ogimg']])
show('missing twitter:card', [os.path.basename(k) for k, r in rows.items() if not r['tw']])
show('missing viewport', [os.path.basename(k) for k, r in rows.items() if not r['viewport']])
# JSON-LD
show('no JSON-LD at all', [os.path.basename(k) for k, r in rows.items() if not r['jsonld']])
show('JSON-LD parse errors', [os.path.basename(k) for k, r in rows.items() if 'PARSE-ERROR' in r['jsonld']])
no_faq = [os.path.basename(k) for k, r in rows.items()
          if 'calculator' in os.path.basename(k) and 'FAQPage' not in r['jsonld']]
show('calculator pages without FAQPage JSON-LD', no_faq)
# Images / alt
total_imgs = sum(len(r['imgs']) for r in rows.values())
missing_alt = sum(1 for r in rows.values() for a in r['imgs'] if a is None or a.strip() == '')
print(f'\n## images: {total_imgs} total <img>, {missing_alt} missing/empty alt')
alt_by_page = [(os.path.basename(k), sum(1 for a in r['imgs'] if a is None or a.strip() == ''))
               for k, r in rows.items()]
show('pages with missing-alt images', [f'{n} ({c})' for n, c in alt_by_page if c > 0])
# Internal links / orphans
all_targets = set()
for r in rows.values():
    for h in r['links']:
        h = h.split('#')[0].split('?')[0]
        if h and not h.startswith(('http', 'mailto:', 'tel:')):
            all_targets.add(os.path.basename(h) or 'index.html')
orphans = [os.path.basename(k) for k in rows if os.path.basename(k) not in all_targets and os.path.basename(k) != 'index.html']
show('orphan pages (no internal link points to them)', orphans)
# Word count / thin content
thin = sorted([(os.path.basename(k), r['words']) for k, r in rows.items() if r['words'] < 300], key=lambda x: x[1])
show('thin pages (<300 words)', [f'{n} ({w}w)' for n, w in thin])
print(f"\n## word counts: min {min(r['words'] for r in rows.values())}, median {sorted(r['words'] for r in rows.values())[len(rows)//2]}, max {max(r['words'] for r in rows.values())}")
# Page weight
big = sorted([(os.path.basename(k), r['size']) for k, r in rows.items()], key=lambda x: -x[1])[:10]
show('largest HTML files (bytes)', [f'{n} ({s})' for n, s in big])
# sitemap / robots
sm = open(os.path.join(SITE, 'sitemap.xml')).read()
print(f"\n## sitemap: {sm.count('<url>')} <url> entries, {sm.count('<image:image>')} image entries")
print('## robots.txt exists:', os.path.exists(os.path.join(SITE, 'robots.txt')))
print(open(os.path.join(SITE, 'robots.txt')).read() if os.path.exists(os.path.join(SITE, 'robots.txt')) else '')
# Images on disk: sizes / formats
import glob as g
imgs = g.glob(os.path.join(SITE, '*.png')) + g.glob(os.path.join(SITE, '*.jpg')) + g.glob(os.path.join(SITE, '*.jpeg')) + g.glob(os.path.join(SITE, '*.webp')) + g.glob(os.path.join(SITE, '*.svg'))
print(f"\n## image files on disk: {len(imgs)} ({sum(1 for i in imgs if i.endswith('.png'))} png, {sum(1 for i in imgs if i.endswith(('.jpg','.jpeg')))} jpg, {sum(1 for i in imgs if i.endswith('.webp'))} webp)")
bigimg = sorted([(os.path.basename(i), os.path.getsize(i)) for i in imgs], key=lambda x: -x[1])[:10]
show('largest image files (bytes)', [f'{n} ({s})' for n, s in bigimg])
# Unreferenced images (dead weight in zip)
refd = set()
for r in rows.values():
    for h in r['links']:
        refd.add(os.path.basename(h.split('?')[0]))
for raw in [open(p, encoding='utf-8', errors='ignore').read() for p in pages]:
    refd |= set(re.findall(r'(?:src|href)="([^"]+\.(?:png|jpg|jpeg|webp|svg|ico))"', raw))
    refd |= set(re.findall(r"url\(([^)]+\.(?:png|jpg|jpeg|webp|svg))\)", raw))
dead = [os.path.basename(i) for i in imgs if os.path.basename(i) not in refd and os.path.basename(i) not in ('favicon.ico',)]
show('image files not referenced by any page (dead weight)', dead)
print('\nDONE')
