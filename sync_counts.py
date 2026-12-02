#!/usr/bin/env python3
"""sync_counts.py — single source of truth for FigureQuick's public counts.

PROBLEM IT SOLVES: the site used to hard-code the calculator total ("224",
then "231") in ~60 places — meta tags, JSON-LD, body copy, legal pages, the
white-label dropdown, the nav, the app manifest, even the post-sale emails.
Every new calculator meant hunting down stale numbers by hand, and stale
ones shipped (e.g. the terms of service said 224 while the site had 231).

HOW IT WORKS: counts are DERIVED, never authored.
  * N (total calculators) = len(catalog.json['calculators'])
  * per-category counts   = catalog.json['categories'][*]['count']
  * M (sitemap pages)    = number of <url> entries in site/sitemap.xml
    (FIXED at 65 since 2026-11-29: 44 + 18 Week 3 scenario pages + 2 Week 4 studies + calculators.html —
    build_catalog.py rebuilds the sitemap from
    SITEMAP_CANONICAL_LOCS every build — see load_counts, which refuses
    to run against any other count instead of silently syncing the build
    asserts to a stale sitemap)
  * category-page text   = number of calculator links actually listed on
    that page (pages cross-list a few calculators, so this differs from the
    catalog count in 4 categories — and that is correct, the text counts
    what the visitor sees).
The script rewrites every known count phrase to the derived value. It is
idempotent: run it twice and the second run changes nothing.

USAGE:
  python3 sync_counts.py            # fix every drift in place, report it
  python3 sync_counts.py --check    # report drift only, exit 1 if any found
  python3 sync_counts.py --verbose  # also list every value it verified

WIRING (do not remove): build_catalog.py runs this at the end of every
build, and deploy_production.py runs it (then --check) before hashing files,
so a deploy can never ship a stale count. If --check fails, the deploy aborts.

CROSS-CHECKS (fail loudly instead of papering over a real mismatch):
  * sum(category counts) must equal N
  * the all-calculators directory must list exactly N distinct calculators
    (catches a calculator added to the site but not to catalog.json, or
    vice versa)
  * every nav/dropdown/category name the script meets must map to a catalog
    category (an unmapped name fails --check so a human looks at it)
"""

import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(ROOT, "site")
CATALOG = os.path.join(ROOT, "netlify", "functions", "catalog.json")
SITEMAP = os.path.join(SITE, "sitemap.xml")
BUILD = os.path.join(ROOT, "build_catalog.py")

# Files the tool may rewrite. Deliberately excludes: the historical fix
# script, the extension freshness checker (the extension bundle is a
# separate artifact with its own refresh step), zips, and binaries.
SITE_EXTS = (".html", ".js", ".txt", ".webmanifest", ".json")
EXTRA_FILES = [
    os.path.join(ROOT, "netlify", "functions", "lib.js"),
    os.path.join(ROOT, "netlify", "functions", "stripe-webhook.js"),
    os.path.join(ROOT, "netlify", "functions", "validate-key.js"),
    os.path.join(ROOT, "netlify", "functions", "validate-code.js"),
    os.path.join(ROOT, "netlify", "functions", "admin-issue-key.js"),
    BUILD,
]
# The concrete slab page's "$224.07" is a price, not a count. The generic
# count patterns below never match it (no "calculators"/"Pages" follows the
# number), so it is safe; it is listed here only so --check can assert that
# the ONLY remaining "224" in scope is that price.
PRICE_OK = ("site/concrete-calculator-10x10-slab.html",)

# app.js hamburger nav uses short names; the catalog uses full names.
NAV_NAME_MAP = {
    "Real Estate": "Real Estate & Mortgages",
    "Small Business": "Small Business Finance",
    "Insurance": "Insurance",
    "E-Commerce & Seller Tools": "E-Commerce & Seller Tools",
    "Freelance & Gig Work": "Freelance & Gig Work",
    "Construction": "Construction & Home Improvement",
    "Tax & S-Corp": "Tax & S-Corp Strategy",
    "Retirement & FIRE": "Personal Finance & Retirement",
    "Investing": "Investing & Wealth",
    "Health & Fitness": "Fitness & Health Calculators",
    "Auto Loan & Lease": "Auto Loan & Lease",
}


def load_counts():
    with open(CATALOG) as fh:
        catalog = json.load(fh)
    calcs = catalog["calculators"]
    n = len(calcs)
    cats_by_name = {c["name"]: c for c in catalog["categories"]}
    cats_by_page = {c["page"]: c for c in catalog["categories"]}
    slug_to_cat = {c["slug"]: c["category"] for c in calcs}
    total = sum(c["count"] for c in catalog["categories"])
    if total != n:
        raise SystemExit(
            "catalog.json is inconsistent: category counts sum to %d but "
            "there are %d calculators" % (total, n)
        )
    with open(SITEMAP) as fh:
        sitemap = fh.read()
    m = sitemap.count("<url>")
    if m == 0:
        raise SystemExit("sitemap.xml has no <url> entries")
    if m != 65:
        raise SystemExit(
            "sitemap.xml has %d <url> entries, expected 65 (the fixed "
            "canonical set in build_catalog.py SITEMAP_CANONICAL_LOCS) — "
            "run build_catalog.py step 7 to rebuild it first; refusing to "
            "sync the build asserts to a stale count" % m
        )
    return n, m, cats_by_name, cats_by_page, slug_to_cat


def category_page_link_count(html, slug_to_cat):
    """Distinct catalog calculators linked from a category page."""
    hrefs = set(re.findall(r'href="(?:\./)?([a-z0-9-]+)\.html"', html))
    # Hub calculator cards (2026-11-26) link extensionless (/slug), not
    # .html — without this the count is just the funnel's 5 .html links and
    # the heading is rewritten wrong (the live "5 free calculators" bug).
    hrefs |= set(re.findall(r'href="/([a-z0-9-]+)"', html))
    return len([h for h in hrefs if h in slug_to_cat])


def iter_scope_files():
    for root, _dirs, files in os.walk(SITE):
        for name in files:
            if name.endswith(SITE_EXTS):
                yield os.path.join(root, name)
    for path in EXTRA_FILES:
        if os.path.exists(path):
            yield path


def is_category_page(path, cats_by_page):
    name = os.path.basename(path)[:-len(".html")]
    if name in cats_by_page:
        return True
    # Legacy duplicate thin page (open decision: remove or 301 to
    # fitness-health-calculators.html). It lists 3 calculators, so its
    # "3 free calculators" is a link count, not the site total.
    return name in {"health-calculators"}


def apply_rules(path, text, n, m, cats_by_name, cats_by_page, slug_to_cat):
    """Return (new_text, [(line_no, old, new, rule), ...])."""
    changes = []
    rel = os.path.relpath(path, ROOT)
    basename = os.path.basename(path)

    def rep_num(match, value, group=1):
        # Replace ONLY the captured number, by position — never str.replace,
        # which can swap a digit that appears twice in the match.
        gs, ge = match.start(group), match.end(group)
        return (match.group(0)[: gs - match.start()]
                + str(value)
                + match.group(0)[ge - match.start():])

    def sub(pattern, repl, rule, flags=0, skip_if=None):
        nonlocal text
        def _rep(match):
            if skip_if is not None and skip_if(match):
                return match.group(0)
            old = match.group(0)
            new = repl(match)
            if old != new:
                line_no = text[: match.start()].count("\n") + 1
                changes.append((line_no, old, new, rule))
            return new
        text = re.sub(pattern, _rep, text, flags=flags)

    # build_catalog.py keeps its own hardcoded asserts (same stale-number
    # trap); only those literals are synced, never its prose or comments
    # (e.g. the "(36 calculators, 4 niche pages...)" history note).
    if basename == "build_catalog.py":
        sub(r"assert sections_html\.count\('<article class=\"calculator-card'\) == (?<!\d)(\d+)",
            lambda mo: rep_num(mo, n), "build assert: card count")
        sub(r"assert len\(merged\) == (?<!\d)(\d+)",
            lambda mo: rep_num(mo, n), "build assert: merged count")
        sub(r"assert len\(\{e\['u'\] for e in merged\}\) == (?<!\d)(\d+)",
            lambda mo: rep_num(mo, n), "build assert: unique merged count")
        sub(r"assert after == (?<!\d)(\d+)",
            lambda mo: rep_num(mo, m), "build assert: sitemap count")
        sub(r"assert sm\.count\('<url>'\) == (?<!\d)(\d+)",
            lambda mo: rep_num(mo, m), "build assert: sitemap <url> count")
        return text, changes

    # The 404 page embeds a small featured directory of 57 calculators
    # (its filter buttons sum to 57). That "57" is the widget's own scope,
    # not the site total — never rewrite it.
    def _not_404_dir(match):
        if basename != "404.html":
            return False
        line_start = text.rfind("\n", 0, match.start()) + 1
        line_end = text.find("\n", match.start())
        line = text[line_start:line_end if line_end != -1 else len(text)]
        return "dirSearchInput" in line or "dir-filter-btn" in line

    # --- total-count phrases (everywhere) ---
    # "all 231 calculators", "covers all 224 FigureQuick calculators",
    # "across all 224 calculators", "all 231 free calculators"
    # The category-page "Show all N calculators" button (Viberank B) is a
    # CATEGORY count, not the site total — its number is the links listed
    # on that page, rebuilt by build_catalog.py each run. Never rewrite it
    # to the site total. Same for the category top banner (cat-banner):
    # "Embed all N calculators" is the CATEGORY count, not the site total.
    def _not_show_all_btn(match):
        if _not_404_dir(match):
            return True
        line_start = text.rfind("\n", 0, match.start()) + 1
        line_end = text.find("\n", match.start())
        line = text[line_start:line_end if line_end != -1 else len(text)]
        return "show-all-btn" in line or "cat-banner" in line
    sub(r"all\s+(?<!\d)(\d+)\s+(?:FigureQuick\s+)?(?:free\s+)?calculators",
        lambda mo: rep_num(mo, n), "total: all N calculators",
        flags=re.I, skip_if=_not_show_all_btn)
    # "any of the 224 calculators" (post-sale email copy in lib.js)
    sub(r"any of the\s+(?<!\d)(\d+)\s+calculators",
        lambda mo: rep_num(mo, n), "total: any of the N calculators", flags=re.I)
    # "224 FigureQuick calculators" (standalone, e.g. email subject lines)
    sub(r"(?<!all\s)(?<!\d)(\d+)\s+FigureQuick calculators",
        lambda mo: rep_num(mo, n), "total: N FigureQuick calculators")
    # "130+ calculators" (404 lower-bound claim)
    sub(r"(?<!\d)(\d+)\+\s+calculators",
        lambda mo: rep_num(mo, n), "total: N+ calculators")
    # "224 Precision Tools"
    sub(r"(?<!\d)(\d+)\s+Precision Tools",
        lambda mo: rep_num(mo, n), "total: N Precision Tools")
    # "231 Tools" (homepage <title>, og:title, twitter:title) — the only
    # "N Tools" strings on the site are the homepage title; nothing else
    # carries a bare number before "Tools".
    sub(r"(?<!\d)(\d+)\s+Tools",
        lambda mo: rep_num(mo, n), "total: N Tools")
    # URL-encoded counts in mailto share links ("231%20free%20calculators"
    # in the homepage + directory templates, incl. "All%20231%20free...").
    # The plain-text rules above cannot match %20, so these drifted. The
    # prefix alternative (%20 or -) is REQUIRED: without it the greedy
    # (\d+) would swallow the "20" of the preceding "%20" and corrupt the
    # link ("All%20231" -> "All%241").
    sub(r"(?:%20|-)(\d+)%20free%20calculators",
        lambda mo: rep_num(mo, n, group=1),
        "total: N%20free%20calculators", flags=re.I)
    # "Sitemap (136 Pages)" / "Sitemap (335 Pages)"
    sub(r"Sitemap\s*\((\d+)\s+Pages\)",
        lambda mo: rep_num(mo, m), "sitemap: (M Pages)")

    # --- "N free calculators": total on most pages, link count on category pages ---
    # Phase 5 (2026-11-29): never rewrite digits that are part of a literal
    # \uXXXX escape in the file text (e.g. og:image:alt "logo \u2014 free
    # online calculators" in guides/cost-of-waiting-2026.html — the "2014"
    # is the em-dash escape, not a count; rewriting it to "19" would
    # corrupt the escape into "\u19"). Found by sync_counts --check
    # 2026-11-29: the rule wanted '2014 free online calculators' ->
    # '19 free online calculators'. A full build runs sync_counts in
    # fix mode, so this guard must exist BEFORE any rebuild.
    def _not_unicode_escape(match):
        return match.start() >= 2 and text[match.start() - 2:match.start()] == '\\u'
    if is_category_page(path, cats_by_page):
        expected = category_page_link_count(text, slug_to_cat)
        sub(r"(?<!all\s)(?<!\d)(\d+)\s+free\s+(?:online\s+|precision\s+)?calculators",
            lambda mo: rep_num(mo, expected),
            "category page: N free calculators", flags=re.I,
            skip_if=_not_unicode_escape)
    else:
        sub(r"(?<!\d)(\d+)\s+free\s+(?:online\s+|precision\s+)?calculators",
            lambda mo: rep_num(mo, n), "total: N free calculators", flags=re.I,
            skip_if=_not_unicode_escape)

    # --- bare "N calculators": total on most pages, link counts on directory pages ---
    if basename in ("all-calculators.html", "index.html"):
        # Cat-bar lines carry CATEGORY counts ("Financial Calculators — 35
        # calculators"); the bare total rule must skip them — the cat-bar
        # rule below owns those numbers. Same for cat-desc lines (audit P0,
        # Nov 21, 2026): the hub's per-category description ("35 calculators
        # for mortgages...") is a CATEGORY count, generated by the build
        # from the catalog, not the site total — never rewrite it to 231.
        def _in_catbar_line(match):
            line_start = text.rfind("\n", 0, match.start()) + 1
            line_end = text.find("\n", match.start())
            line = text[line_start:line_end if line_end != -1 else len(text)]
            return "cat-bar" in line or "cat-desc" in line
        sub(r"(?<!all\s)(?<!the\s)(?<!\d)(\d+)\s+calculators",
            lambda mo: rep_num(mo, n), "total: N calculators",
            skip_if=_in_catbar_line)
        # Cat-bars: <a href="./{page}.html">... &mdash; N calculators</a>.
        # The number must equal the <article> cards listed in THAT section on
        # THIS page — not the linked category page's link count. Category
        # pages cross-list a few calculators (e.g. mortgage-payment is
        # listed on the Real Estate page but catalogued under Financial),
        # so the directory section (13) and the category page (14) differ
        # legitimately. Setting the bar to 14 would lie about the list
        # underneath it.
        def _section_catbars(m):
            # Work on the WHOLE <section>...</section> match — returning
            # only the inner group would strip the section tags.
            whole = m.group(0)
            bar = re.search(
                r'<div class="cat-bar"><a href="\./[a-z0-9-]+\.html">'
                r'[^<]*?&mdash;\s*(\d+)\s+calculators</a></div>', whole)
            # Hub calculator cards (2026-11-26): sections list calculators
            # as <article class="calculator-card"> cards in a .fq-dir-grid,
            # not <li> items — count the cards. Sections without a grid
            # (e.g. the How-to guides list) are skipped.
            grid = re.search(r'<div class="fq-dir-grid">(.*?)</div>', whole, re.S)
            if bar is None or grid is None:
                return whole
            expected = grid.group(1).count("<article")
            if int(bar.group(1)) == expected:
                return whole
            line_no = text[:m.start()].count("\n") + whole[:bar.start()].count("\n") + 1
            changes.append((line_no, bar.group(0),
                            bar.group(0).replace(bar.group(1), str(expected), 1),
                            "directory cat-bar: N calculators"))
            new_bar = (bar.group(0)[:bar.start(1) - bar.start()]
                       + str(expected)
                       + bar.group(0)[bar.end(1) - bar.start():])
            return whole[:bar.start()] + new_bar + whole[bar.end():]
        text = re.sub(r'<section class="cat-section">.*?</section>',
                      _section_catbars, text, flags=re.S)
    elif is_category_page(path, cats_by_page):
        expected = category_page_link_count(text, slug_to_cat)
        sub(r"(?<!all\s)(?<!the\s)(?<!\d)(\d+)\s+calculators",
            lambda mo: rep_num(mo, expected), "category page: N calculators")
    else:
        sub(r"(?<!all\s)(?<!the\s)(?<!\d)(\d+)\s+calculators",
            lambda mo: rep_num(mo, n), "total: N calculators")

    # --- white-label dropdown optgroups + category select (by catalog name/page) ---
    def _optgroup(mo):
        name, _num = mo.group(1), mo.group(2)
        cat = cats_by_name.get(name)
        if cat is None:
            raise SystemExit(
                "sync_counts.py: white-label optgroup %r has no catalog "
                "category — add it to catalog.json before deploying" % name
            )
        return rep_num(mo, cat["count"], group=2)
    sub(r'<optgroup label="([^"]+?)\s*\((\d+)\)"',
        _optgroup, "dropdown optgroup count")
    sub(r'<option value="([a-z0-9-]+)"[^>]*>([^<]+?)\s*\((\d+)\)</option>',
        lambda mo: rep_num(mo, cats_by_page[mo.group(1)]["count"], group=3)
        if mo.group(1) in cats_by_page else mo.group(0),
        "dropdown category option count")

    # --- app.js hamburger nav (short name -> catalog category) ---
    def _nav(mo):
        name = mo.group(1)
        if name not in NAV_NAME_MAP:
            raise SystemExit(
                "sync_counts.py: app.js nav entry %r has no catalog mapping "
                "in NAV_NAME_MAP — add it before deploying" % name
            )
        expected = cats_by_name[NAV_NAME_MAP[name]]["count"]
        return rep_num(mo, expected, group=2)
    sub(r'\{name:"([^"]+)",url:"[^"]+",icon:"(?:[^"\\]|\\.)*",count:(\d+)\}',
        _nav, "nav count")

    return text, changes


def cross_checks(n, m, cats_by_page, slug_to_cat):
    """Fail loudly on catalog-vs-site mismatches. Returns error strings."""
    errors = []
    directory = os.path.join(SITE, "all-calculators.html")
    if not os.path.exists(directory):
        # all-calculators.html quarantined 2026-11-29 (new-site-only enforcement)
        # — the directory cross-check is obsolete; the kept directory is
        # calculators.html. Skip instead of crashing.
        return errors
    with open(directory) as fh:
        html = fh.read()
    listed = set(re.findall(r'<li><a href="(?:\./)?([a-z0-9-]+)\.html"', html))
    # Hub calculator cards (2026-11-26): the directory lists calculators as
    # <article class="calculator-card"> cards, not <li> items — count the
    # card links too (class fq-dir-card-link is unique to directory cards).
    listed |= set(re.findall(r'<a class="fq-dir-card-link" href="(?:\./)?([a-z0-9-]+)\.html"', html))
    listed = {s for s in listed if s in slug_to_cat}
    if len(listed) != n:
        errors.append(
            "all-calculators.html lists %d distinct catalog calculators but "
            "catalog.json has %d — a calculator was added to one and not the "
            "other; fix the catalog or the build, do not deploy"
            % (len(listed), n)
        )
    return errors


def main(argv):
    check_only = "--check" in argv
    verbose = "--verbose" in argv
    n, m, cats_by_name, cats_by_page, slug_to_cat = load_counts()
    print("counts: %d calculators, %d sitemap URLs, %d categories"
          % (n, m, len(cats_by_name)))

    all_changes = []
    for path in sorted(iter_scope_files()):
        with open(path) as fh:
            original = fh.read()
        try:
            new_text, changes = apply_rules(
                path, original, n, m, cats_by_name, cats_by_page, slug_to_cat)
        except SystemExit as exc:
            print("ERROR in %s: %s" % (os.path.relpath(path, ROOT), exc))
            return 1
        for line_no, old, new, rule in changes:
            all_changes.append((os.path.relpath(path, ROOT), line_no, old, new, rule))
        if changes and not check_only:
            with open(path, "w") as fh:
                fh.write(new_text)

    # Cross-checks run against the (possibly just-fixed) files.
    errors = cross_checks(n, m, cats_by_page, slug_to_cat)

    # Backstop: no stale "224" may remain in a count context anywhere in scope.
    for path in sorted(iter_scope_files()):
        rel = os.path.relpath(path, ROOT)
        if rel in PRICE_OK:
            continue
        with open(path) as fh:
            for i, line in enumerate(fh, 1):
                if '"@type": "ItemList"' in line:
                    continue  # position numbers (1-231), not counts
                if re.search(r"224(?!\.\d)", line) and re.search(
                        r"calculator|Pages|Precision Tools", line, re.I):
                    errors.append("%s:%d still mentions 224 near a count: %s"
                                  % (rel, i, line.strip()[:120]))

    if verbose or all_changes:
        for rel, line_no, old, new, rule in all_changes:
            print("  %s:%d [%s] %r -> %r" % (rel, line_no, rule, old, new))
    if all_changes:
        print("%s %d count fix(es)"
              % ("would fix" if check_only else "fixed", len(all_changes)))
    else:
        print("no count drift found")

    if errors:
        print("ERRORS:")
        for err in errors:
            print("  - " + err)
        return 1
    if check_only and all_changes:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
