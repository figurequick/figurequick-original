#!/usr/bin/env python3
"""Integrate Phase 2 Batch 1 (40 calculators) into the build.
Steps: (1) add 'niche' to the 18 Financial specs; (2) add the 18 to
CATS['Financial']['calcs']; (3) pre-seed home.js with the 22 niche entries;
(4) update the hardcoded counts 93->133 and 188->228, and step-7 sitemap
to include all spec slugs; (5) update the homepage intro 93->133.
Run once, then run build_catalog.py twice (the build converges on run 2
because several steps read the pre-build home.js).
"""
import ast, json, os, re, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
FIN_SLUGS = ['annuity-calculator', 'annuity-payout-calculator', 'apr-calculator',
    'budget-calculator', 'college-cost-calculator', 'credit-card-calculator',
    'credit-card-payoff-calculator', 'debt-consolidation-calculator',
    'debt-ratio-calculator', 'discount-calculator', 'future-value-calculator',
    'personal-loan-calculator', 'present-value-calculator', 'repayment-calculator',
    'savings-calculator', 'simple-interest-calculator', 'student-loan-calculator',
    'take-home-pay-calculator']
NICHE_NEW = {  # slug -> home.js 'n' value
    'down-payment-calculator': 'Real Estate & Mortgages',
    'fha-loan-calculator': 'Real Estate & Mortgages',
    'heloc-calculator': 'Real Estate & Mortgages',
    'home-equity-loan-calculator': 'Real Estate & Mortgages',
    'house-affordability-calculator': 'Real Estate & Mortgages',
    'mortgage-payoff-calculator': 'Real Estate & Mortgages',
    'rent-calculator': 'Real Estate & Mortgages',
    'rent-vs-buy-calculator': 'Real Estate & Mortgages',
    'va-mortgage-calculator': 'Real Estate & Mortgages',
    'ira-calculator': 'Personal Finance & Retirement',
    'pension-calculator': 'Personal Finance & Retirement',
    'rmd-calculator': 'Personal Finance & Retirement',
    'roth-ira-calculator': 'Personal Finance & Retirement',
    'social-security-calculator': 'Personal Finance & Retirement',
    'average-return-calculator': 'Investing & Wealth',
    'bond-calculator': 'Investing & Wealth',
    'cd-calculator': 'Investing & Wealth',
    'irr-calculator': 'Investing & Wealth',
    'margin-calculator': 'Investing & Wealth',
    'mutual-fund-calculator': 'Investing & Wealth',
    'payback-period-calculator': 'Investing & Wealth',
    'roi-calculator': 'Investing & Wealth',
}

def load_spec(slug):
    ns = {}
    p = os.path.join(ROOT, 'conversion-specs', 'phase2-batch1', slug + '.py')
    exec(compile(open(p).read(), p, 'exec'), ns)
    return ns['SPEC']

# ---- 1. niche on the 18 Financial specs ----
for slug in FIN_SLUGS:
    p = os.path.join(ROOT, 'conversion-specs', 'phase2-batch1', slug + '.py')
    t = open(p).read()
    assert "'niche'" not in t, slug
    assert "'catpage': 'financial-calculators.html'," in t, slug
    t = t.replace(" 'catpage': 'financial-calculators.html',\n",
                  " 'catpage': 'financial-calculators.html',\n 'niche': 'Financial Calculators',\n", 1)
    open(p, 'w').write(t)
    ast.parse(t)
print('1. niche added to 18 Financial specs')

# ---- 2. CATS Financial calcs ----
bpath = os.path.join(ROOT, 'build_catalog.py')
src = open(bpath).read()
anchor = ("     {'slug': 'sales-tax-calculator', 'title': 'Sales Tax Calculator',\n"
          "      'blurb': 'Calculate sales tax on a price, or work backward from a tax-included price.'},\n")
assert anchor in src, 'CATS Financial anchor not found'
new_entries = ''
for slug in FIN_SLUGS:
    s = load_spec(slug)
    new_entries += ("     {'slug': %s, 'title': %s,\n      'blurb': %s},\n"
                    % (repr(slug), repr(s['title']), repr(s['blurb'])))
src = src.replace(anchor, anchor + new_entries, 1)
print('2. 18 Financial calcs added to CATS')

# ---- 4. counts + step 7 ----
repls = [
    ("assert sections_html.count('<li>') == 93, sections_html.count('<li>')  # 43 main + 50 niche, no duplicates",
     "assert sections_html.count('<li>') == 133, sections_html.count('<li>')  # 61 main + 72 niche, no duplicates"),
    ("print('all-calculators.html written (14 categories in homepage format, E-Commerce last, 93 calculators)')",
     "print('all-calculators.html written (14 categories in homepage format, E-Commerce last, 133 calculators)')"),
    ("    assert len(merged) == 93, len(merged)",
     "    assert len(merged) == 133, len(merged)"),
    ("    assert len({e['u'] for e in merged}) == 93",
     "    assert len({e['u'] for e in merged}) == 133"),
    ("    print('home.js search index: 93 calculators')",
     "    print('home.js search index: 133 calculators')"),
    ("    # 7. Sitemap: +41 URLs (36 calculators, 4 niche pages, all-calculators)",
     "    # 7. Sitemap: +41 URLs originally (36 calculators, 4 niche pages, all-calculators); now + all spec slugs"),
    ("    add_slugs = sorted(set(cats_slugs + [c['page'] for c in CATS] + ['all-calculators']) -",
     "    add_slugs = sorted(set(cats_slugs + [s['slug'] for s in SPECS if 'base' not in s] + [c['page'] for c in CATS] + ['all-calculators']) -"),
    ("    assert after == 188, (before, after)",
     "    assert after == 228, (before, after)"),
]
for old, new in repls:
    assert old in src, 'NOT FOUND: ' + old[:70]
    src = src.replace(old, new, 1)
open(bpath, 'w').write(src)
ast.parse(src)
print('4. counts updated (93->133, 188->228) + step-7 sitemap covers all spec slugs')

# ---- 3. pre-seed home.js with the 22 niche entries ----
hpath = os.path.join(ROOT, 'site', 'home.js')
hj = open(hpath).read()
m = re.search(r'var FIGUREQUICK_CALCULATORS = (\[.*?\]);', hj, re.S)
entries = json.loads(m.group(1))
have = {e['u'] for e in entries}
assert len(entries) == 93, len(entries)
added = 0
for slug, n in NICHE_NEW.items():
    u = './%s.html' % slug
    assert u not in have, 'already in home.js: ' + slug
    s = load_spec(slug)
    entries.append({'t': s['title'], 'u': u, 'n': n})
    added += 1
assert len(entries) == 115, len(entries)
new_js = hj[:m.start(1)] + json.dumps(entries, separators=(',', ':')) + hj[m.end(1):]
open(hpath, 'w').write(new_js)
print('3. home.js pre-seeded with 22 niche entries (93 -> 115; build 1 takes it to 133)')

# ---- 5. homepage intro 93 -> 133 ----
ipath = os.path.join(ROOT, 'site', 'index.html')
idx = open(ipath).read()
assert '93 free online calculators' in idx
idx = idx.replace('93 free online calculators', '133 free online calculators', 1)
open(ipath, 'w').write(idx)
print('5. homepage intro 93 -> 133 (button is generated by the build; converges to 133 on build 2)')
print('DONE — now run: python3 build_catalog.py && python3 build_catalog.py && node test_catalog.js')
