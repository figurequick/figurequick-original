#!/usr/bin/env python3
"""Validate JSON-LD structured data across the FigureQuick site.

Usage:
    python3 validate-jsonld.py [--site SITE_DIR] [--quiet]

Checks every <script type="application/ld+json"> block in every .html
file under SITE_DIR (default: site/ next to this script):

  1. PARSE: every block must be valid JSON. Any parse error is a failure.
  2. COVERAGE: the right @types must be present on the right pages:
       - index.html (homepage): Organization + WebSite
         (WebSite must carry a SearchAction whose target is a real
         search URL the site supports, i.e. https://figurequick.com/?q=...)
       - calculator pages (the 213 slugs listed in site/home.js
         FIGUREQUICK_CALCULATORS): WebPage + BreadcrumbList + FAQPage
       - category pages (*-calculators.html + all-calculators.html):
         WebPage + BreadcrumbList + FAQPage
     Other pages (info pages, 404, variant/SEO pages not in home.js)
     are parse-checked and their @types are reported, but no coverage
     expectation is enforced for them.

Output: one compact line per page listing the @types found, then a
PASS/FAIL summary. Exit code is 0 only when there are zero parse
errors AND zero coverage gaps; otherwise non-zero. (Use --quiet to
suppress the per-page lines and print only problems + summary.)

Stdlib only. Re-run after every build.
"""

import argparse
import json
import re
import sys
from pathlib import Path

LDJSON_RE = re.compile(
    r'<script\s+type="application/ld\+json">(.*?)</script>', re.S | re.I
)
HOMEJS_RE = re.compile(r"var FIGUREQUICK_CALCULATORS = (\[.*?\]);", re.S)

CALC_REQUIRED = ("WebPage", "BreadcrumbList", "FAQPage")
CAT_REQUIRED = ("WebPage", "BreadcrumbList", "FAQPage")
HOME_REQUIRED = ("Organization", "WebSite")
# Pages exempt from coverage: health-calculators.html 301-redirects to
# fitness-health-calculators.html (forced 301! in site/_redirects) and is
# never served, so its JSON-LD is never read.
EXEMPT = {"health-calculators.html"}
SEARCHACTION_TARGET = "https://figurequick.com/?q={search_term_string}"


def collect_types(node, out):
    """Recursively collect every @type value in a parsed JSON-LD doc."""
    if isinstance(node, dict):
        t = node.get("@type")
        if isinstance(t, str):
            out.add(t)
        elif isinstance(t, list):
            out.update(x for x in t if isinstance(x, str))
        for v in node.values():
            collect_types(v, out)
    elif isinstance(node, list):
        for v in node:
            collect_types(v, out)


def top_level_types(doc):
    """@types of the top-level nodes (the @graph entries, or the doc itself)."""
    if isinstance(doc, dict) and isinstance(doc.get("@graph"), list):
        types = set()
        for node in doc["@graph"]:
            if isinstance(node, dict) and isinstance(node.get("@type"), str):
                types.add(node["@type"])
        return types
    if isinstance(doc, dict) and isinstance(doc.get("@type"), str):
        return {doc["@type"]}
    return set()


def find_searchaction_target(doc):
    """Return the SearchAction urlTemplate on a WebSite node, or None."""
    nodes = []
    if isinstance(doc, dict) and isinstance(doc.get("@graph"), list):
        nodes = doc["@graph"]
    elif isinstance(doc, dict):
        nodes = [doc]
    for node in nodes:
        if not isinstance(node, dict) or node.get("@type") != "WebSite":
            continue
        action = node.get("potentialAction")
        if isinstance(action, dict) and action.get("@type") == "SearchAction":
            target = action.get("target")
            if isinstance(target, dict):
                return target.get("urlTemplate")
            if isinstance(target, str):
                return target
    return None


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--site", default=None,
                    help="site directory (default: site/ next to this script)")
    ap.add_argument("--quiet", action="store_true",
                    help="only print problems and the summary, not every page")
    args = ap.parse_args()

    here = Path(__file__).resolve().parent
    site = Path(args.site) if args.site else here / "site"
    if not site.is_dir():
        print(f"FAIL: site directory not found: {site}")
        return 2

    # Calculator slugs come from the homepage search index in home.js.
    calc_slugs = set()
    homejs = site / "home.js"
    if homejs.is_file():
        m = HOMEJS_RE.search(homejs.read_text(errors="ignore"))
        if m:
            try:
                calc_slugs = {"%s.html" % e["u"][2:-5]
                              for e in json.loads(m.group(1))}
            except Exception as exc:  # noqa: BLE001 - report, don't crash
                print(f"WARNING: could not parse FIGUREQUICK_CALCULATORS "
                      f"in {homejs}: {exc}")
        else:
            print(f"WARNING: FIGUREQUICK_CALCULATORS not found in {homejs}")
    else:
        print(f"WARNING: {homejs} not found; calculator coverage skipped")

    homejs_supports_q = False
    if homejs.is_file():
        js = homejs.read_text(errors="ignore")
        homejs_supports_q = ("URLSearchParams" in js
                             and "get('q')" in js)

    files = sorted(site.glob("*.html"))
    parse_errors = []   # (file, block_no, error, snippet)
    coverage_gaps = []  # (file, missing types, note)
    per_page = []       # (file, sorted types, n_blocks)
    search_target = None

    for path in files:
        text = path.read_text(errors="ignore")
        blocks = LDJSON_RE.findall(text)
        types = set()
        for i, raw in enumerate(blocks, 1):
            try:
                doc = json.loads(raw)
            except json.JSONDecodeError as exc:
                parse_errors.append((path.name, i, str(exc),
                                     raw.strip()[:160]))
                continue
            collect_types(doc, types)
            if path.name == "index.html":
                found = find_searchaction_target(doc)
                if found:
                    search_target = found
        per_page.append((path.name, sorted(types), len(blocks)))

        # --- coverage expectations ---
        if path.name == "index.html":
            missing = [t for t in HOME_REQUIRED if t not in types]
            if missing:
                coverage_gaps.append((path.name, missing,
                                      "homepage must carry Organization + WebSite"))
            elif search_target != SEARCHACTION_TARGET:
                coverage_gaps.append(
                    (path.name, ["SearchAction:" + str(search_target)],
                     "WebSite SearchAction target must be %s"
                     % SEARCHACTION_TARGET))
        elif path.name in calc_slugs:
            missing = [t for t in CALC_REQUIRED if t not in types]
            if missing:
                coverage_gaps.append((path.name, missing,
                                      "calculator page must carry WebPage + "
                                      "BreadcrumbList + FAQPage"))
        elif path.name in EXEMPT:
            pass  # redirect-only legacy page; never served, no expectation
        elif path.name.endswith("-calculators.html") or \
                path.name == "all-calculators.html":
            missing = [t for t in CAT_REQUIRED if t not in types]
            if missing:
                coverage_gaps.append((path.name, missing,
                                      "category page must carry WebPage + "
                                      "BreadcrumbList + FAQPage"))
        # Other pages: parse-checked only, types reported, no expectation.

    # --- report ---
    if not args.quiet:
        for name, types, n_blocks in per_page:
            print("%-55s blocks=%d  types: %s"
                  % (name, n_blocks, ", ".join(types) if types else "(none)"))
        print()

    total_blocks = sum(n for _, _, n in per_page)
    print("Pages checked: %d  |  ld+json blocks: %d  |  parse errors: %d"
          % (len(files), total_blocks, len(parse_errors)))
    for name, i, err, snippet in parse_errors:
        print("  PARSE ERROR %s block %d: %s\n    %.160s" % (name, i, err, snippet))
    print("Coverage gaps: %d" % len(coverage_gaps))
    for name, missing, note in coverage_gaps:
        print("  GAP %s: missing %s (%s)" % (name, ", ".join(missing), note))
    print("Homepage SearchAction target: %s" % (search_target or "(none)"))
    print("home.js ?q= support: %s" % ("yes" if homejs_supports_q else "NO"))

    ok = not parse_errors and not coverage_gaps
    if search_target and search_target != SEARCHACTION_TARGET:
        ok = False
    if search_target and not homejs_supports_q:
        # A SearchAction pointing at ?q= is only real if home.js honours it.
        print("FAIL: SearchAction target exists but home.js has no ?q= support")
        ok = False
    print("JSON-LD validation: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
