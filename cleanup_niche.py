#!/usr/bin/env python3
"""FigureQuick cleanup: fix 'FigureQuick & FigureQuick' remnants and remove
user-visible 'niche' wording from text nodes only (attributes/classes/IDs kept).
Run from ~/workspace/feepilot-calcvault/site/
"""
import re, glob, sys

# Ordered niche replacements (most specific first). Applied to TEXT nodes only.
NICHE_RULES = [
    ("Enterprise E-Commerce, Payment & 11-Niche Calculator Suite",
     "Enterprise E-Commerce & Payment Calculator Suite"),
    ("Enterprise E-Commerce, Payment & 11-Niche Calculator",
     "Enterprise E-Commerce & Payment Calculator"),
    ("across all 57+ calculators in all 11 niches",
     "across all 57+ calculators"),
    ("Across 11 Financial & Business Niches",
     "for Finance & Business"),
    ("All 11 Niches", "All Calculators"),
    ("All 11 niches", "All calculators"),
    (" Across 11 Niches", ""),
    ("across all 11 niches", "across all 57+ calculators"),
    ("in all 11 niches", "across all 57+ calculators"),
    ("11-Niche ", ""),
    ("11-Niche", ""),
    ("11-niche ", ""),
    ("11-niche", ""),
    ("11 Niches", "57+ calculators"),
    ("11 niches", "57+ calculators"),
    ("Niche-Specific ", ""),
    ("niche-specific ", ""),
    ("Single Niche Placement", "Single Placement"),
    ("Reserve Niche Sponsorship", "Reserve Sponsorship"),
    ("1 Niche Category", "1 Category"),
    ("Niches", "Categories"),
    ("niches", "categories"),
    ("Niche", "Category"),
    ("niche", "category"),
]

def clean_text(seg, in_script):
    """Apply niche rules to a text segment. in_script=True for JSON-LD/script content."""
    out = seg
    for old, new in NICHE_RULES:
        if old in out:
            out = out.replace(old, new)
    if not in_script:
        # Collapse double spaces created by removals (safe in rendered HTML text).
        out = re.sub(r' {2,}', ' ', out)
    return out

def process_file(path):
    html = open(path, encoding='utf-8').read()
    before_fq = html.count('FigureQuick &amp; FigureQuick') + html.count('FigureQuick & FigureQuick')
    # 1) Brand fix everywhere (text + attributes).
    html = html.replace('FigureQuick &amp; FigureQuick', 'FigureQuick')
    html = html.replace('FigureQuick & FigureQuick', 'FigureQuick')
    # 2) Split into tag / text segments; clean text only.
    parts = re.split(r'(<[^>]*>)', html)
    in_script = False
    niche_before = 0
    niche_after = 0
    for i, p in enumerate(parts):
        if not p:
            continue
        if p.startswith('<'):
            # Track whether we are inside a <script> block (JSON-LD).
            low = p.lower()
            if low.startswith('<script') and not low.startswith('</script'):
                in_script = True
            elif low.startswith('</script'):
                in_script = False
            continue
        niche_before += len(re.findall(r'niche', p, re.I))
        parts[i] = clean_text(p, in_script)
        niche_after += len(re.findall(r'niche', parts[i], re.I))
    out = ''.join(parts)
    open(path, 'w', encoding='utf-8').write(out)
    return before_fq, niche_before, niche_after

def main():
    files = sorted(glob.glob('*.html'))
    tot_fq = tot_nb = tot_na = 0
    changed = []
    for f in files:
        fq, nb, na = process_file(f)
        tot_fq += fq; tot_nb += nb; tot_na += na
        if fq or nb != na:
            changed.append((f, fq, nb, na))
    print(f"files processed: {len(files)}")
    print(f"'FigureQuick & FigureQuick' fixed: {tot_fq}")
    print(f"text-node 'niche' before: {tot_nb}  after: {tot_na}")
    print(f"files changed: {len(changed)}")
    for f, fq, nb, na in changed[:20]:
        print(f"  {f}: brand={fq} niche {nb}->{na}")

if __name__ == '__main__':
    main()
