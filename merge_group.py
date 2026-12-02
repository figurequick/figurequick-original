#!/usr/bin/env python3
"""Merge one conversion-specs/<group>/ batch into build_catalog.py.

Usage: python3 merge_group.py <group>
- Validates each <group>/*.py (SPEC + CATKEY), transforms SPEC = {...} into
  SPECS.append({...}), inserts the block before AFF_CSS, and adds the
  CATKEY entries to SLUG_TO_CATKEY. Does NOT run the build — run
  `python3 build_catalog.py && node test_catalog.js` after.
- Safe to re-run for a different group; refuses duplicate slugs.
"""
import os, re, sys, ast

ROOT = os.path.dirname(os.path.abspath(__file__))
group = sys.argv[1]
gdir = os.path.join(ROOT, 'conversion-specs', group)
spec_files = sorted(f for f in os.listdir(gdir) if f.endswith('.py'))
# Mains must merge before their variants (variant assert requires base present).
# Sorted order alone does not guarantee this ('1099-...' < 'self-employment-...',
# 'roof-replacement-...' < 'roofing-...'), so order by base-presence.
def _has_base(fn):
    return "'base'" in open(os.path.join(gdir, fn)).read()
spec_files = [f for f in spec_files if not _has_base(f)] + [f for f in spec_files if _has_base(f)]
assert spec_files, f'no spec files in {gdir}'

path = os.path.join(ROOT, 'build_catalog.py')
src = open(path).read()
existing_slugs = set(re.findall(r"SPECS\.append\(\{\n 'slug': '([^']+)'", src))
blocks, catkeys = [], {}
for fn in spec_files:
    fpath = os.path.join(gdir, fn)
    text = open(fpath).read()
    ns = {}
    exec(compile(text, fpath, 'exec'), ns)
    spec, catkey = ns['SPEC'], ns['CATKEY']
    slug = spec['slug']
    assert slug == fn[:-3], (slug, fn)
    assert slug not in existing_slugs, f'DUPLICATE slug {slug}'
    assert 'title' in spec and 'desc' in spec and 'blurb' in spec and 'test' in spec, slug
    if 'base' in spec:
        assert 'js' not in spec and 'how' not in spec, f'variant {slug} must not carry js/how'
        assert spec['base'] in existing_slugs, f"variant {slug} base {spec['base']} not merged yet"
    else:
        assert ('js' in spec) or ('custom_body' in spec and 'custom_script' in spec), f'main {slug} needs js or custom_body/custom_script'
        assert 'how' in spec, f'main {slug} needs how'
        assert 'catname' in spec and 'catpage' in spec, slug
    body = text.replace('SPEC = {', 'SPECS.append({', 1)
    body = re.sub(r"^CATKEY = '[^']*'\s*$", '', body, flags=re.M)
    body = body.rstrip()
    assert body.endswith('}'), 'spec does not end with dict close: ' + slug
    body = body[:-1] + '})'   # close the append() call
    blocks.append(body + '\n')
    catkeys[slug] = catkey
    existing_slugs.add(slug)

anchor = '\n\nAFF_CSS = """'
assert anchor in src, 'AFF_CSS anchor not found'
new_specs = '\n# ================= Converted old-format pages: %s =================\n' % group + '\n'.join(blocks)
src = src.replace(anchor, '\n' + new_specs + anchor, 1)

ck_anchor = " 'debt-payoff-calculator': 'retirement',\n"
assert ck_anchor in src, 'SLUG_TO_CATKEY anchor not found'
ck_lines = ''.join(" '%s': '%s',\n" % (s, k) for s, k in sorted(catkeys.items()))
src = src.replace(ck_anchor, ck_anchor + ck_lines, 1)

open(path, 'w').write(src)
ast.parse(src)
print(f'merged {len(blocks)} specs from {group}; build_catalog.py parses OK')
print('catkeys:', catkeys)
