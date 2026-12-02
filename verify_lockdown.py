#!/usr/bin/env python3
"""verify_lockdown.py -- FigureQuick MASTER CONVERSION, REVENUE & SECURITY LOCKDOWN.

Run alongside `python3 preflight.py` before every deploy:

    python3 verify_lockdown.py

Exits 0 only when every gate passes; exits 1 on ANY failure.
Prints one clear PASS/FAIL line per gate plus a summary.

Deterministic: no network calls, no randomness, no writes.

ACTIVE-PAGES SCOPING (critical):
  site/ holds 68 HTML files (2026-11-29): the 65 canonical sitemap
  pages plus thank-you.html, 404.html and hq/index.html. The 317
  retired slugs (NOINDEX_SLUGS in build_catalog.py) and the 77
  quarantined old-site files live OUTSIDE site/ and must never be
  scanned as active content -- NOINDEX_SLUGS is parsed out of
  build_catalog.py at runtime as a safety net so that, if a retired
  slug ever reappears under site/, the content gates skip it.
  site/calculator.html (a redirect page) is likewise excluded.
  NOINDEX_SLUGS is parsed out of build_catalog.py at runtime with a
  regex + ast.literal_eval; build_catalog.py is never imported. If
  the set cannot be parsed, the script fails loudly instead of
  scanning everything.

  The JS syntax gate scans netlify/functions/*.js and site/js/*.js, which
  hold no retired files, so all of them are checked.
"""

import ast
import html
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SITE = ROOT / "site"
SCRIPTS = ROOT / "scripts"
FUNCTIONS = ROOT / "netlify" / "functions"
SITE_JS = SITE / "js"
CONFIG_PATH = ROOT / "config.json"
BUILD_CATALOG = ROOT / "build_catalog.py"
REDIRECTS_PATH = SITE / "_redirects"

# Pages whose form the gate checks reference. File names add "-calculator.html".
FLAGSHIP_SLUGS = [
    "retirement",
    "tdee-macro",
    "bmi",
    "mortgage-payoff",
    "profit-margin",
    "compound-interest",
    "coast-fire",
    "swp",
    "401k",
    "brrrr",
    "rental-cash-flow",
    "sba-loan",
    "sip",
    "mortgage",
    "dscr",
]

# Gate 14: legacy calculator slugs (file names add "-calculator.html").
LEGACY_SLUGS = [
    "personal-loan",
    "heloc",
    "lcm",
    "height",
]

# Gate 14: category hub slugs (file names add ".html").
HUB_SLUGS = [
    "investing-calculators",
    "real-estate-calculators",
    "small-business-calculators",
    "fitness-health-calculators",
]

# Gate 14: the <= 65-char title limit. Never raise this to make the
# gate pass. (2026-11-29, Jacob chose SHORTEN: the 24 keyword-plan
# titles were applied verbatim; 6 of them measure 63-64 chars, not
# the <= 62 target stated in the order — index 64, white-label 64,
# mortgage 63, mortgage-payoff 64, real-estate hub 63,
# fitness-health hub 63 — all <= 65, so they PASS this gate as
# written. The 1-2 char gap vs the <= 62 target is a release-note
# matter only; do NOT shorten titles to satisfy it.)
TITLE_LENGTH_LIMIT = 65


def gate14_title_scope_files():
    """Site-relative paths whose <title> must be <= 65 chars: ALL 65
    canonical sitemap pages (2026-11-29, Phase 5 item 9b), derived
    from SITEMAP_CANONICAL_LOCS in build_catalog.py. Zero exemptions:
    the only HTML files outside the scope are thank-you.html,
    404.html and hq/index.html (23-32 chars), which are short by
    construction, not exempted."""
    locs = load_sitemap_locs()
    files = set()
    for loc in locs:
        path = loc.split("figurequick.com/", 1)[-1]
        files.add("index.html" if path == "" else path)
    return files


# Gate 4: claims for features that were never built. Case-sensitive checks.
UNBUILT_CLAIMS = [
    "Shareable client dashboard",
    "Shareable Live Client Dashboard",
    "Unlimited history",
    "Unlimited Report History",
    # Substring of "Professional Financial Templates" too; one check covers both.
    "Professional templates",
    "Save to cloud",
]

# Gate 5: dead placeholder destinations. Any occurrence in an active file fails.
DEAD_URL_FRAGMENTS = [
    "figurequick.com/brokerages",
    "/dscr-lenders",
    "/mortgage-rates",
    "/sba-lenders",
    "/hard-money-lenders",
    "/landlord-banking",
    "/retirement-income",
    "/ira-rollover",
    "/business-accounting",
    "/nutrition-coaching",
]

# Gate 5: redirect sources that must exist in site/_redirects.
REQUIRED_REDIRECT_SOURCES = [
    "/for-business.html",
    "/privacy.html",
    "/terms.html",
]

# Gate 9: old-site creep markers. HTML files only (never stylesheets).
# Per-marker rules live in gate9_old_site_creep: "ph-banner" and
# "Open Main Fee Calculator" are plain substrings; the other three have
# refined rules (see the gate docstring) so legitimate content does not
# false-fail.
OLD_SITE_MARKERS = [
    "ph-banner",
    "monthly car payment",
    "all-calculators.html",
    "Open Main Fee Calculator",
    "#0f2a44",
]

# Gate 9 helpers: a theme-color meta tag, and an <a>...</a> element.
THEME_COLOR_META_RE = re.compile(
    r'<meta\b[^>]*\bname\s*=\s*["\']theme-color["\'][^>]*>', re.IGNORECASE
)
ANCHOR_RE = re.compile(r"<a\b[^>]*>.*?</a>", re.IGNORECASE | re.DOTALL)

STRIPE_URL_RE = re.compile(
    r"https://(?:pay\.figurequick\.com/b|buy\.stripe\.com)/[A-Za-z0-9_-]+"
)
# Gate 2 (bidirectional, 2026-11-29, Phase 5 item 9a): the site-side
# scan accepts the scheme-less form pay.figurequick.com/b/... (the
# white-label page carries it) and normalizes to https:// before
# comparing with config.json.
STRIPE_SITE_URL_RE = re.compile(
    r"(?:https://)?(?:pay\.figurequick\.com/b|buy\.stripe\.com)/[A-Za-z0-9_-]+"
)
HREF_RE = re.compile(r"""href\s*=\s*["']([^"']+)["']""", re.IGNORECASE)
SRC_RE = re.compile(r"""src\s*=\s*["']([^"']+)["']""", re.IGNORECASE)
# Gate 15: strict new-site-only enforcement (2026-11-29, Worker C).
# The quarantine list lives outside the repo (coordinator-owned).
QUARANTINE_JSON = (
    Path.home() / "workspace" / "goals"
    / "feepilot-calcvault-site-launch" / "hidden_files"
    / "newsite_only_classification.json"
)
# Old footer/nav paths, as link targets in any form (absolute /x,
# relative x, ./x, absolute https://figurequick.com/x). Matched on the
# href/src value with fragments/queries stripped; the health rule is
# boundary-aware so /fitness-health-calculators.html never matches.
OLD_PATH_RES = [
    re.compile(r"(?:^|/)for-business\.html$", re.IGNORECASE),
    re.compile(r"(?:^|/)privacy\.html$", re.IGNORECASE),
    re.compile(r"(?:^|/)terms\.html$", re.IGNORECASE),
    re.compile(r"(?:^|/)health-calculators\.html$", re.IGNORECASE),
]
STYLE_BLOCK_RE = re.compile(r"<style\b.*?</style>", re.IGNORECASE | re.DOTALL)
COMMENT_RE = re.compile(r"<!--.*?-->", re.DOTALL)
# Files the payment-integrity gate checks each live Stripe URL against.
PAYMENT_SITE_FILES = [
    SITE / "pricing.html",
    SITE / "white-label.html",
    SITE / "advertise.html",
    SITE_JS / "modals.js",
]

FAILURES = []  # (gate_no, detail) collected for the summary


def load_noindex_slugs():
    """Parse NOINDEX_SLUGS out of build_catalog.py without importing it."""
    try:
        src = BUILD_CATALOG.read_text(encoding="utf-8")
    except OSError as exc:
        raise RuntimeError("cannot read build_catalog.py: %s" % exc)
    match = re.search(
        r"NOINDEX_SLUGS\s*=\s*frozenset\(\s*(\{.*?\})\s*\)", src, re.DOTALL
    )
    if not match:
        raise RuntimeError("NOINDEX_SLUGS literal not found in build_catalog.py")
    try:
        slugs = ast.literal_eval(match.group(1))
    except (SyntaxError, ValueError) as exc:
        raise RuntimeError("NOINDEX_SLUGS literal does not parse: %s" % exc)
    if not isinstance(slugs, (set, frozenset)) or not slugs:
        raise RuntimeError("NOINDEX_SLUGS parsed to an empty/non-set value")
    return set(slugs)


def active_html_files(noindex_slugs):
    """All .html files under site/ except retired slugs and calculator.html."""
    active = []
    for path in sorted(SITE.rglob("*.html")):
        if path.name == "calculator.html":
            continue
        if path.stem in noindex_slugs:
            continue
        active.append(path)
    return active


def active_site_files(noindex_slugs):
    """Active HTML files plus every .js file under site/ (no retired JS)."""
    files = list(active_html_files(noindex_slugs))
    if SITE_JS.is_dir():
        files.extend(sorted(SITE_JS.rglob("*.js")))
    return files


def read_text(path):
    return path.read_text(encoding="utf-8", errors="replace")


def report(gate_no, name, passed, detail=""):
    status = "PASS" if passed else "FAIL"
    line = "GATE %d [%s]: %s" % (gate_no, name, status)
    if detail:
        line += " -- " + detail
    print(line)
    if not passed:
        FAILURES.append((gate_no, detail))
    return passed


def gate1_js_syntax():
    """node --check on every .js file in scripts/, site/js/ and
    netlify/functions/ (ordered gate 1: Week 4)."""
    js_files = []
    for directory in (SCRIPTS, FUNCTIONS, SITE_JS):
        if directory.is_dir():
            js_files.extend(sorted(directory.glob("*.js")))
    if not js_files:
        return report(1, "JS Syntax", False, "no .js files found to check")
    bad = []
    for path in js_files:
        proc = subprocess.run(
            ["node", "--check", str(path)],
            capture_output=True,
            text=True,
        )
        if proc.returncode != 0:
            bad.append(
                "%s: %s"
                % (path.relative_to(ROOT), (proc.stderr or "").strip().splitlines()[-1]
                   if proc.stderr.strip() else "node --check failed")
            )
    if bad:
        return report(
            1, "JS Syntax", False,
            "%d of %d files failed node --check: %s"
            % (len(bad), len(js_files), "; ".join(bad[:10])),
        )
    return report(1, "JS Syntax", True, "%d files checked" % len(js_files))


def collect_stripe_urls(obj, found):
    """Collect live Stripe checkout URLs from config.json. The retired_* lists
    are excluded: a retired URL must NOT be treated as a live URL that the
    site is expected to reference (its absence from the site is correct)."""
    if isinstance(obj, str):
        found.update(STRIPE_URL_RE.findall(obj))
    elif isinstance(obj, dict):
        for key, value in obj.items():
            if key in ("retired_urls", "retired_strings"):
                continue
            collect_stripe_urls(value, found)
    elif isinstance(obj, list):
        for value in obj:
            collect_stripe_urls(value, found)


def gate2_payment_integrity(noindex_slugs):
    """Bidirectional payment integrity (2026-11-29, Phase 5 item 9a):
    (a) every config.json Stripe URL must be referenced on the site;
    (b) every Stripe URL on active site files must exist in
    config.json -- a live checkout link the config does not know
    about fails; (c) no retired URL or retired string from
    config.json may appear on active pages."""
    try:
        config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return report(2, "Payment Integrity", False,
                       "cannot read config.json: %s" % exc)
    stripe_urls = set()
    collect_stripe_urls(config, stripe_urls)
    retired_urls = config.get("retired_urls") or []
    retired_strings = config.get("retired_strings") or []
    retired_terms = list(retired_urls) + list(retired_strings)
    site_texts = {}
    for path in PAYMENT_SITE_FILES:
        site_texts[path] = read_text(path) if path.is_file() else ""
    missing = sorted(
        url for url in stripe_urls
        if not any(url in text for text in site_texts.values())
    )
    problems = []
    if missing:
        problems.append(
            "Stripe URL(s) from config.json not referenced in pricing / "
            "white-label / advertise / modals.js: %s" % ", ".join(missing)
        )
    # (b) Site side: every Stripe URL on active files (HTML + site/js),
    # scheme-less forms normalized to https://, must be in config.
    site_urls = set()
    for path in active_site_files(noindex_slugs):
        for raw in STRIPE_SITE_URL_RE.findall(read_text(path)):
            site_urls.add(raw if raw.startswith("https://")
                          else "https://" + raw)
    site_not_in_config = sorted(
        site_urls - stripe_urls - set(retired_urls))
    if site_not_in_config:
        problems.append(
            "Stripe URL(s) on active site files missing from "
            "config.json: %s" % ", ".join(site_not_in_config)
        )
    if retired_terms:
        hits = []
        for path in active_site_files(noindex_slugs):
            text = read_text(path)
            for term in retired_terms:
                if term and term in text:
                    hits.append("%s in %s" % (term, path.relative_to(ROOT)))
        if hits:
            problems.append(
                "retired term(s) present on active pages: %s"
                % "; ".join(hits[:10])
            )
    if problems:
        return report(2, "Payment Integrity", False, " | ".join(problems))
    return report(
        2, "Payment Integrity", True,
        "%d config Stripe URLs referenced on site; %d Stripe URLs found "
        "on active site files, all in config; %d retired terms absent "
        "from active pages"
        % (len(stripe_urls), len(site_urls), len(retired_terms)),
    )


def gate3_contact_form():
    """contact.html must carry a Netlify form wired to a fetch POST submit."""
    path = SITE / "contact.html"
    if not path.is_file():
        return report(3, "Contact Form", False, "site/contact.html missing")
    text = read_text(path)
    missing = []
    if 'data-netlify="true"' not in text:
        missing.append('data-netlify="true"')
    if 'name="form-name"' not in text:
        missing.append('name="form-name"')
    has_fetch = "fetch(" in text
    has_post = re.search(r"""method\s*:\s*['"]POST['"]""", text) is not None
    if not (has_fetch and has_post):
        missing.append("fetch( POST in the submit handler")
    if missing:
        return report(3, "Contact Form", False,
                       "missing in site/contact.html: %s" % ", ".join(missing))
    return report(3, "Contact Form", True,
                   "Netlify attrs + fetch POST submit present")


def gate4_unbuilt_claims(noindex_slugs):
    """No active HTML/JS file may claim an unbuilt feature."""
    hits = []
    for path in active_site_files(noindex_slugs):
        text = read_text(path)
        for claim in UNBUILT_CLAIMS:
            if claim in text:
                hits.append("%s in %s" % (claim, path.relative_to(ROOT)))
    if hits:
        return report(4, "No Unbuilt Claims", False,
                       "; ".join(hits[:10]))
    return report(4, "No Unbuilt Claims", True,
                   "none of %d claims on active pages" % len(UNBUILT_CLAIMS))


def parse_redirects():
    """Return (set of 301! redirect sources, set of 410! sources,
    set of all sources)."""
    sources_301 = set()
    sources_410 = set()
    all_sources = set()
    if not REDIRECTS_PATH.is_file():
        return sources_301, sources_410, all_sources
    for line in read_text(REDIRECTS_PATH).splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        if len(parts) < 2:
            continue
        source, status = parts[0], parts[-1]
        all_sources.add(source)
        if status.startswith("301"):
            sources_301.add(source)
        elif status.startswith("410"):
            sources_410.add(source)
    return sources_301, sources_410, all_sources


def gate5_dead_links(noindex_slugs):
    """No dead placeholder URL on active pages; required _redirects present."""
    problems = []
    hits = []
    for path in active_site_files(noindex_slugs):
        text = read_text(path)
        for fragment in DEAD_URL_FRAGMENTS:
            if fragment in text:
                hits.append("%s in %s" % (fragment, path.relative_to(ROOT)))
    if hits:
        problems.append("dead placeholder URL(s): %s" % "; ".join(hits[:10]))
    _, _, all_sources = parse_redirects()
    missing = [s for s in REQUIRED_REDIRECT_SOURCES if s not in all_sources]
    if missing:
        problems.append(
            "site/_redirects missing source(s): %s" % ", ".join(missing)
        )
    if problems:
        return report(5, "No Dead Affiliate / Footer Links", False,
                       " | ".join(problems))
    return report(5, "No Dead Affiliate / Footer Links", True,
                   "no dead placeholders; required redirects present")


def gate6_mobile_menu(noindex_slugs):
    """Each active page binds #mobileMenuBtn exactly once: the literal
    string appears twice (id + one binding). More than 2 = duplicate
    binding; the id present with fewer than 2 = button with no binding."""
    problems = []
    checked = 0
    for path in active_html_files(noindex_slugs):
        text = read_text(path)
        count = text.count("mobileMenuBtn")
        if count == 0:
            continue
        checked += 1
        has_button = ('id="mobileMenuBtn"' in text
                      or "id='mobileMenuBtn'" in text)
        if count > 2:
            problems.append(
                "%s: 'mobileMenuBtn' appears %d times (id + 1 binding = 2)"
                % (path.relative_to(ROOT), count)
            )
        elif has_button and count < 2:
            problems.append(
                "%s: button present but no listener binding found"
                % path.relative_to(ROOT)
            )
    if problems:
        return report(6, "Single Mobile Menu Listener", False,
                       "; ".join(problems[:10]))
    return report(6, "Single Mobile Menu Listener", True,
                   "%d pages with a mobile menu button, each bound once" % checked)


def gate7_flagship_ratings():
    """All 15 flagship pages must reference the submit-rating function."""
    missing = []
    for slug in FLAGSHIP_SLUGS:
        path = SITE / ("%s-calculator.html" % slug)
        if not path.is_file():
            missing.append("%s (file missing)" % path.name)
        elif "/.netlify/functions/submit-rating" not in read_text(path):
            missing.append(path.name)
    if missing:
        return report(7, "Flagship Rating", False,
                       "missing submit-rating reference: %s" % ", ".join(missing))
    return report(7, "Flagship Rating", True,
                   "all %d flagship pages reference submit-rating" % len(FLAGSHIP_SLUGS))


# Ordered gate 5 (Week 4): file-name patterns of the GENERATED pages --
# the 18 Week 3 scenario pages and the Week 4 studies in site/guides/.
# Only these pages get the 410!-link check: the 15 flagships' baked guide
# prose is build-generated from build_catalog.py templates and carries one
# PRE-EXISTING 410 link (retirement -> social-security-calculator, from
# build_catalog.py:2713), which this order does not authorize fixing;
# the check below therefore scopes the 410 rule to generated pages.
GENERATED_PAGE_RES = [
    re.compile(r".*-calculator-[^/]+\.html$"),
    re.compile(r"sba-7a-[^/]+\.html$"),
    re.compile(r"coast-fire-[^/]+\.html$"),
    re.compile(r"swp-calculator-[^/]+\.html$"),
    re.compile(r"guides/[^/]+\.html$"),
]


def load_sitemap_locs():
    """Parse SITEMAP_CANONICAL_LOCS out of build_catalog.py (same
    read-only regex + ast technique as load_noindex_slugs)."""
    src = BUILD_CATALOG.read_text(encoding="utf-8")
    match = re.search(r"SITEMAP_CANONICAL_LOCS\s*=\s*\[(.*?)\n\]", src, re.DOTALL)
    if not match:
        raise RuntimeError("SITEMAP_CANONICAL_LOCS literal not found in build_catalog.py")
    try:
        locs = ast.literal_eval("[" + match.group(1) + "]")
    except (SyntaxError, ValueError) as exc:
        raise RuntimeError("SITEMAP_CANONICAL_LOCS literal does not parse: %s" % exc)
    if not isinstance(locs, list) or not locs:
        raise RuntimeError("SITEMAP_CANONICAL_LOCS parsed to an empty/non-list value")
    return locs


def gate8_broken_internal_links(noindex_slugs):
    """Every internal .html link on active pages must exist on disk or be
    covered by a 301! redirect source. Fragments are stripped first."""
    sources_301, sources_410, _ = parse_redirects()
    broken = []
    checked = 0
    # Ordered gate 5a: no sitemap (live) URL may collide with a 301!/410!
    # redirect source -- this covers all 18 scenario pages + 2 studies.
    try:
        locs = load_sitemap_locs()
    except RuntimeError as exc:
        return report(8, "No Broken Internal Links", False, str(exc))
    for loc in locs:
        url_path = "/" + loc.split("figurequick.com/", 1)[-1]
        if url_path in sources_301:
            broken.append("%s collides with a 301! rule" % url_path)
        if url_path in sources_410:
            broken.append("%s collides with a 410! rule" % url_path)
    for path in active_html_files(noindex_slugs):
        text = read_text(path)
        for raw_href in HREF_RE.findall(text):
            href = raw_href.strip()
            if not href or href.startswith("#"):
                continue
            lower = href.lower()
            if lower.startswith(("http://", "https://", "//", "mailto:",
                                 "tel:", "javascript:", "data:")):
                continue
            # Any other URI scheme (fb-messenger://, sms:, etc.) is an
            # external/app link, not an internal page link.
            if re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", href):
                continue
            if not (href.startswith("/") or href.startswith("./")
                    or href.startswith("../")):
                # Bare filename: only a page link counts as internal.
                if not lower.endswith(".html"):
                    continue
            target = href.split("#", 1)[0].split("?", 1)[0]
            if not target:
                continue
            checked += 1
            if href.startswith("/"):
                resolved = (SITE / target.lstrip("/")).resolve()
            else:
                resolved = (path.parent / target).resolve()
            exists = False
            if resolved.is_file():
                exists = True
            elif resolved.is_dir() and (resolved / "index.html").is_file():
                exists = True
            elif Path(str(resolved) + ".html").is_file():
                # Netlify pretty URLs: /pricing is served from pricing.html.
                exists = True
            if exists:
                continue
            # Redirect coverage: exact source match (slash-insensitive).
            url_path = "/" + str(resolved.relative_to(SITE.resolve())) \
                if str(resolved).startswith(str(SITE.resolve())) else target
            url_path = "/" + url_path.strip("/")
            covered = url_path in sources_301
            if not covered:
                broken.append(
                    "%s links to %s (missing, no 301! cover)"
                    % (path.relative_to(ROOT), href)
                )
            # Ordered gate 5b: generated pages must never link to a 410!
            # (retired) destination, even though the file still exists
            # on disk -- live, Netlify serves the 410 first.
            rel = str(path.relative_to(SITE))
            if any(rx.match(rel) for rx in GENERATED_PAGE_RES):
                if url_path in sources_410:
                    broken.append(
                        "%s links to 410! destination %s"
                        % (path.relative_to(ROOT), href)
                    )
    if broken:
        shown = "; ".join(broken[:10])
        extra = " (+%d more)" % (len(broken) - 10) if len(broken) > 10 else ""
        return report(8, "No Broken Internal Links", False,
                       "%d broken of %d internal links checked: %s%s"
                       % (len(broken), checked, shown, extra))
    return report(8, "No Broken Internal Links", True,
                   "%d internal links checked, none broken; %d sitemap URLs clear of 301!/410!"
                   % (checked, len(locs)))


def gate9_old_site_creep(noindex_slugs):
    """No active HTML page may carry old-site markers. HTML only: the old
    navy hex may legitimately live in a stylesheet, so CSS is not scanned.
    Per-marker rules (a plain substring check false-fails on legitimate
    uses, so each marker is checked precisely):

      ph-banner / "Open Main Fee Calculator": plain substring -- a
        specific old class name / button text.
      "monthly car payment": fails only if it appears in site/home.js
        (the retired-calculator reference in emptyState) or inside an
        <a>...</a> in an active HTML file. Plain guide prose (e.g. an
        auto-loan guide describing monthly car payments) is legitimate.
      "all-calculators.html": fails only as an href value in an active
        HTML file other than all-calculators.html itself, whose own
        canonical URL, JSON-LD @id, embed iframe and share links are
        legitimate self-references.
      "#0f2a44": fails only as the sticky mini-bar, i.e. an inline
        style attribute containing BOTH position:sticky (or fixed)
        AND the navy hex. Button/category styles (.btn-primary,
        .cat-bar, etc.) legitimately use the color in <style> rules
        and are not sticky bars, so a bare color-value check
        false-fails on them. Theme-color metas are also excluded."""
    hits = []
    # "monthly car payment" in site/home.js (retired emptyState link).
    home_js = SITE / "home.js"
    if home_js.is_file() and "monthly car payment" in read_text(home_js).lower():
        hits.append('"monthly car payment" in site/home.js')
    for path in active_html_files(noindex_slugs):
        text = read_text(path)
        # Plain-substring markers.
        for marker in ("ph-banner", "Open Main Fee Calculator"):
            if marker in text:
                hits.append("%s in %s" % (marker, path.relative_to(ROOT)))
        # "monthly car payment": only inside an <a> tag.
        for anchor in ANCHOR_RE.findall(text):
            if "monthly car payment" in anchor.lower():
                hits.append(
                    '"monthly car payment" inside <a> in %s'
                    % path.relative_to(ROOT)
                )
                break
        # "all-calculators.html": only as an href, and never the page's
        # own self-references inside all-calculators.html itself.
        if path.name != "all-calculators.html":
            for href in HREF_RE.findall(text):
                if "all-calculators.html" in href:
                    hits.append(
                        'href to all-calculators.html in %s'
                        % path.relative_to(ROOT)
                    )
                    break
        # "#0f2a44" sticky mini-bar: an inline style attribute
        # containing BOTH position:sticky (or fixed) AND the navy hex.
        # Theme-color metas are stripped first (browser-chrome color,
        # not a bar). Button/category <style> rules that merely use
        # the color do not match -- they carry no position:sticky.
        stripped = THEME_COLOR_META_RE.sub("", text)
        bar_found = False
        for style_attr in re.findall(
                r'style\s*=\s*"([^"]*)"', stripped, re.IGNORECASE):
            low = style_attr.lower()
            if "#0f2a44" in low and (
                    "position:sticky" in low or "position:fixed" in low):
                bar_found = True
                break
        if not bar_found:
            for style_attr in re.findall(
                    r" style\s*=\s*'([^']*)'", stripped, re.IGNORECASE):
                low = style_attr.lower()
                if "#0f2a44" in low and (
                        "position:sticky" in low
                        or "position:fixed" in low):
                    bar_found = True
                    break
        if bar_found:
            hits.append(
                "#0f2a44 sticky mini-bar in %s"
                % path.relative_to(ROOT)
            )
    if hits:
        return report(9, "No Old-Site Creep", False, "; ".join(hits[:10]))
    return report(9, "No Old-Site Creep", True,
                   "none of %d markers on active HTML pages" % len(OLD_SITE_MARKERS))


def extract_inner_by_id(html, element_id):
    """Inner HTML of the element with the given id, via tag-depth
    counting (same pattern as scripts/build_scenarios.js). Returns
    None when the id is absent."""
    safe = re.escape(element_id)
    open_re = re.compile(
        r"<([a-zA-Z][a-zA-Z0-9]*)\b[^>]*\bid=\"" + safe + r"\"[^>]*>", re.IGNORECASE)
    m = open_re.search(html)
    if not m:
        return None
    tag = m.group(1).lower()
    open_end = m.end()
    scan_re = re.compile(r"<(/?)" + tag + r"(\s[^>]*)?>", re.IGNORECASE)
    depth = 1
    for sm in scan_re.finditer(html, open_end):
        if sm.group(1):
            depth -= 1
            if depth == 0:
                return html[open_end:sm.start()]
        else:
            depth += 1
    return None


def gate10_static_prerender():
    """Ordered gate 2 (Week 4): every flagship .html file has its true
    #pageTitle in raw HTML (never 'SIP Calculator' on a non-SIP page),
    non-empty #guideSections and #guideFaqs, and a
    data-fq-static-schema="1" JSON-LD block."""
    problems = []
    for slug in FLAGSHIP_SLUGS:
        path = SITE / ("%s-calculator.html" % slug)
        if not path.is_file():
            problems.append("%s (file missing)" % path.name)
            continue
        text = read_text(path)
        title_m = re.search(
            r"<[^>]*\bid=\"pageTitle\"[^>]*>(.*?)</", text, re.IGNORECASE | re.DOTALL)
        title = re.sub(r"<[^>]+>", "", title_m.group(1)).strip() if title_m else ""
        if not title:
            problems.append("%s: empty #pageTitle" % path.name)
        elif slug != "sip" and title == "SIP Calculator":
            problems.append("%s: #pageTitle is 'SIP Calculator'" % path.name)
        for element_id in ("guideSections", "guideFaqs"):
            inner = extract_inner_by_id(text, element_id)
            if inner is None:
                problems.append("%s: #%s missing" % (path.name, element_id))
            elif not re.sub(r"<[^>]+>", "", inner).strip():
                problems.append("%s: #%s empty" % (path.name, element_id))
        if 'data-fq-static-schema="1"' not in text:
            problems.append("%s: no data-fq-static-schema=\"1\" JSON-LD" % path.name)
    if problems:
        return report(10, "Static Pre-Render", False, "; ".join(problems[:10]))
    return report(10, "Static Pre-Render", True,
                   "all %d flagships: true #pageTitle, non-empty guide + FAQs, static schema"
                   % len(FLAGSHIP_SLUGS))


def gate11_backlink_attribution():
    """Ordered gate 3 (Week 4): modals.js buildEmbedSnippet() renders
    the attribution <a href="https://figurequick.com/ OUTSIDE the
    <iframe>, and #embed-demo-snippet-wrap appears before
    #embed-demo-form."""
    path = SITE_JS / "modals.js"
    if not path.is_file():
        return report(11, "Backlink Attribution", False, "site/js/modals.js missing")
    text = read_text(path)
    problems = []
    start = text.find("function buildEmbedSnippet")
    if start == -1:
        problems.append("buildEmbedSnippet() not found in modals.js")
    else:
        body = text[start:start + 1500]
        iframe_i = body.find("</iframe>")
        anchor_i = body.find('<a href="https://figurequick.com/')
        if iframe_i == -1 or anchor_i == -1:
            problems.append("buildEmbedSnippet lacks iframe and/or figurequick.com attribution link")
        elif anchor_i < iframe_i:
            problems.append("attribution <a> is inside the <iframe>, not outside it")
    wrap_i = text.find("embed-demo-snippet-wrap")
    form_i = text.find("embed-demo-form")
    if wrap_i == -1 or form_i == -1:
        problems.append("#embed-demo-snippet-wrap / #embed-demo-form missing from modals.js")
    elif wrap_i > form_i:
        problems.append("#embed-demo-snippet-wrap appears AFTER #embed-demo-form")
    if problems:
        return report(11, "Backlink Attribution", False, "; ".join(problems))
    return report(11, "Backlink Attribution", True,
                   "embed snippet links back outside the iframe; snippet wrap precedes the form")


def gate12_whitelabel_zero_leak():
    """Ordered gate 4 (Week 4): site/js/viral-share.js checks
    data-embed="white-label" to suppress both PNG watermarks and
    scenario share buttons in paid white-label embeds."""
    path = SITE_JS / "viral-share.js"
    if not path.is_file():
        return report(12, "White-Label Zero-Leak", False, "site/js/viral-share.js missing")
    text = read_text(path)
    problems = []
    if "getAttribute('data-embed') === 'white-label'" not in text \
            and 'getAttribute("data-embed") === "white-label"' not in text:
        problems.append("no data-embed=\"white-label\" check in viral-share.js")
    if "if (!isWhiteLabel())" not in text:
        problems.append("PNG watermark is not guarded by isWhiteLabel()")
    if "isWhiteLabel() ? 'none'" not in text:
        problems.append("scenario share button is not hidden in white-label mode")
    if "if (isWhiteLabel()) return;" not in text:
        problems.append("copy path has no white-label early return")
    if problems:
        return report(12, "White-Label Zero-Leak", False, "; ".join(problems))
    return report(12, "White-Label Zero-Leak", True,
                   "PNG watermark + scenario share buttons suppressed in white-label mode")


def gate14_keyword_uniqueness(noindex_slugs):
    """Ordered gate (keyword pass): (a) zero duplicate <title> tags
    across all HTML files in site/; (b) every <title> on the 65
    canonical sitemap pages (derived from SITEMAP_CANONICAL_LOCS)
    <= 65 characters (decoded, whitespace-collapsed -- the length
    Google sees), ZERO exemptions; (c) every active calculator
    page's raw HTML <h1 id="pageTitle"> is its own calculator's H1,
    never another calculator's H1.

    The 65-char limit is NOT relaxed anywhere. Titles outside the
    65-page canonical scope (thank-you.html, 404.html,
    hq/index.html) are listed as informational only when over
    length; at last count there were none."""
    problems = []
    titles = {}
    for path in sorted(SITE.rglob("*.html")):
        text = read_text(path)
        m = re.search(r"<title>(.*?)</title>", text, re.IGNORECASE | re.DOTALL)
        if not m:
            problems.append("%s: no <title>" % path.relative_to(ROOT))
            continue
        title = re.sub(r"\s+", " ", html.unescape(m.group(1))).strip()
        titles.setdefault(title, []).append(path.relative_to(SITE))
    for title, paths in sorted(titles.items()):
        if len(paths) > 1:
            problems.append(
                "duplicate <title> %r on %s"
                % (title, ", ".join("site/" + str(p) for p in paths))
            )
    try:
        scope = gate14_title_scope_files()
    except RuntimeError as exc:
        return report(14, "Keyword Uniqueness", False, str(exc))
    over_scope = []
    outside_scope = []
    for title, paths in titles.items():
        if len(title) > TITLE_LENGTH_LIMIT:
            for p in paths:
                entry = (len(title), str(p), title)
                if str(p) in scope:
                    over_scope.append(entry)
                else:
                    outside_scope.append(entry)
    if outside_scope:
        print("GATE 14 [Keyword Uniqueness] (info): %d over-length <title> "
              "outside the 65-page canonical scope (informational only, "
              "not gated):" % len(outside_scope))
        for n, rel, title in sorted(outside_scope, reverse=True):
            print("    site/%s (%d chars): %s" % (rel, n, title))
    if over_scope:
        problems.append(
            "%d in-scope title(s) over %d chars: %s"
            % (len(over_scope), TITLE_LENGTH_LIMIT, "; ".join(
                "site/%s (%d chars)" % (p, n)
                for n, p, _ in sorted(over_scope, reverse=True)))
        )
    # (c) H1 uniqueness across active calculator pages.
    flagship_h1 = {}
    for slug in FLAGSHIP_SLUGS:
        path = SITE / ("%s-calculator.html" % slug)
        if not path.is_file():
            problems.append("%s (file missing)" % path.name)
            continue
        m = re.search(
            r"<[^>]*\bid=\"pageTitle\"[^>]*>(.*?)</",
            read_text(path), re.IGNORECASE | re.DOTALL)
        h1 = re.sub(r"<[^>]+>", "", m.group(1)).strip() if m else ""
        h1 = re.sub(r"\s+", " ", html.unescape(h1)).strip()
        if not h1:
            problems.append("%s: empty #pageTitle H1" % path.name)
        else:
            flagship_h1[str(path.relative_to(ROOT))] = h1
    h1_to_owner = {h: p for p, h in flagship_h1.items()}
    for path in active_html_files(noindex_slugs):
        if not path.stem.endswith("-calculator"):
            continue
        rel = str(path.relative_to(ROOT))
        m = re.search(
            r"<[^>]*\bid=\"pageTitle\"[^>]*>(.*?)</",
            read_text(path), re.IGNORECASE | re.DOTALL)
        if not m:
            continue
        h1 = re.sub(r"\s+", " ", html.unescape(
            re.sub(r"<[^>]+>", "", m.group(1))).strip()).strip()
        if h1 in h1_to_owner and h1_to_owner[h1] != rel:
            problems.append(
                "%s: H1 %r belongs to %s" % (rel, h1, h1_to_owner[h1])
            )
    if problems:
        return report(14, "Keyword Uniqueness", False, " | ".join(problems))
    return report(14, "Keyword Uniqueness", True,
                   "no duplicate <title>; all %d canonical <title> <= %d "
                   "chars, 0 exemptions; %d over-length title(s) outside "
                   "the canonical scope (info only); "
                   "all %d flagship H1s unique to their own page"
                   % (len(scope), TITLE_LENGTH_LIMIT, len(outside_scope),
                      len(FLAGSHIP_SLUGS)))


def gate13_no_public_outreach():
    """Ordered gate 7 (Week 4): site/outreach must NOT exist -- the
    outreach kit lives at project-root outreach/ only, never published."""
    if (SITE / "outreach").exists():
        return report(13, "No Public Outreach Leak", False,
                       "site/outreach exists -- the private outreach kit would be published")
    return report(13, "No Public Outreach Leak", True,
                   "site/outreach absent; outreach/ stays outside site/")


def load_quarantined_names():
    """Basenames with verdict QUARANTINE in the coordinator's list."""
    try:
        data = json.loads(QUARANTINE_JSON.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise RuntimeError("cannot read quarantine list %s: %s"
                           % (QUARANTINE_JSON, exc))
    items = data if isinstance(data, list) else data.get("files", [])
    names = set()
    for entry in items:
        if isinstance(entry, dict) and entry.get("verdict") == "QUARANTINE":
            name = entry.get("file") or entry.get("slug") or entry.get("path")
            if name:
                names.add(str(name).rsplit("/", 1)[-1])
    if not names:
        raise RuntimeError("quarantine list parsed to zero names")
    return names


def gate15_new_site_only(noindex_slugs):
    """Ordered gate 15 (strict new-site-only, 2026-11-29): no old-site
    remnant may render on active pages. FAILS on:
      (a) a quarantined file present under site/ (resurrection);
      (b) a link (href/src, any form) to /for-business.html,
          /privacy.html, /terms.html or /health-calculators.html,
          or a raw occurrence of any of those four absolute paths
          (relative forms are caught by the link check);
      (c) rendered old-site classes/colours: `.ph-banner`,
          `.gen-calc` as a rendered class, `#0066cc` / `#f2c14e`
          as rendered output, `#0f2a44` as a sticky/fixed mini-bar
          (inline style with BOTH position:sticky/fixed AND the
          navy hex -- gate 9 precedent; theme-color metas are
          browser chrome, not a bar). Dead CSS inside <style>
          blocks and HTML comments is stripped before matching and
          never fails;
      (d) a link to a quarantined file with NO 301! cover in
          site/_redirects (a dead-end link to removed content).
    INFO only (never fails): links to quarantined files that
    _redirects 301-covers -- the deliberate scenario links
    (e.g. mortgage-payment-on-250k-house.html -> the mortgage
    calculator), which ride the redirect by design. Non-link
    mentions (data-calculator-catpage, pageCat JS strings, HTML
    comments) are likewise tracked, never failed: catpage feeds
    the white-label key category scope and must not be renamed
    by this gate.
    """
    try:
        quarantined = load_quarantined_names()
    except RuntimeError as exc:
        return report(15, "Strict New-Site-Only", False, str(exc))
    sources_301, _, _ = parse_redirects()
    hits = []
    info_hrefs = []
    # (a) Resurrection: no quarantined file may exist under site/.
    for path in sorted(SITE.rglob("*.html")):
        if path.name in quarantined:
            hits.append("quarantined file resurrected: %s"
                        % path.relative_to(ROOT))
    # (b)+(c)+(d) per active file.
    for path in active_html_files(noindex_slugs):
        text = read_text(path)
        rel = str(path.relative_to(ROOT))
        # (b) raw occurrences of the four absolute old paths.
        for old in ("/for-business.html", "/privacy.html",
                    "/terms.html", "/health-calculators.html"):
            if old in text:
                hits.append("old-site path %s in %s" % (old, rel))
        # (b) link targets in any form (href + src).
        for raw in HREF_RE.findall(text) + SRC_RE.findall(text):
            val = raw.strip().split("#", 1)[0].split("?", 1)[0]
            if not val:
                continue
            for rx in OLD_PATH_RES:
                if rx.search(val):
                    hits.append("old-site link %s in %s" % (raw, rel))
                    break
            # (d) quarantined target: fail unless 301-covered.
            base = val.rsplit("/", 1)[-1]
            if base in quarantined:
                url_path = "/" + base
                if url_path in sources_301:
                    info_hrefs.append("%s -> %s" % (rel, raw))
                else:
                    hits.append("link to quarantined %s (no 301! cover) "
                                "in %s" % (raw, rel))
        # (c) rendered old-site classes/colours: strip <style> blocks
        # and comments first (dead CSS is allowed and left alone);
        # <script> stays -- JS runs, so its output counts as rendered.
        stripped = STYLE_BLOCK_RE.sub("", text)
        stripped = COMMENT_RE.sub("", stripped)
        low = stripped.lower()
        if "ph-banner" in low:
            hits.append(".ph-banner in %s" % rel)
        if "gen-calc" in low:
            hits.append("rendered .gen-calc in %s" % rel)
        if "#0066cc" in low:
            hits.append("rendered #0066cc in %s" % rel)
        if "#f2c14e" in low:
            hits.append("rendered #f2c14e in %s" % rel)
        no_theme = THEME_COLOR_META_RE.sub("", stripped)
        bar = False
        for style_attr in re.findall(r'style\s*=\s*"([^"]*)"',
                                     no_theme, re.IGNORECASE):
            attr = style_attr.lower()
            if "#0f2a44" in attr and ("position:sticky" in attr
                                     or "position:fixed" in attr):
                bar = True
                break
        if not bar:
            for style_attr in re.findall(r" style\s*=\s*'([^']*)'",
                                         no_theme, re.IGNORECASE):
                attr = style_attr.lower()
                if "#0f2a44" in attr and ("position:sticky" in attr
                                         or "position:fixed" in attr):
                    bar = True
                    break
        if bar:
            hits.append("#0f2a44 sticky mini-bar in %s" % rel)
    # (b) site JS files: old paths as link/data targets only.
    if SITE_JS.is_dir():
        for path in sorted(SITE_JS.rglob("*.js")):
            text = read_text(path)
            for raw in re.findall(r"""["']([^"']+\.html)["']""", text):
                val = raw.split("#", 1)[0].split("?", 1)[0]
                for rx in OLD_PATH_RES:
                    if rx.search(val):
                        hits.append("old-site link %s in %s"
                                    % (raw, path.relative_to(ROOT)))
                        break
    if info_hrefs:
        print("GATE 15 [Strict New-Site-Only] (info): %d href(s) to "
              "quarantined files, all 301-covered by site/_redirects "
              "(deliberate scenario links, not failures):"
              % len(info_hrefs))
        for item in sorted(set(info_hrefs)):
            print("    %s" % item)
    if hits:
        return report(15, "Strict New-Site-Only", False,
                      "; ".join(hits[:10]))
    return report(15, "Strict New-Site-Only", True,
                   "%d quarantined names guarded, 0 resurrected; "
                   "0 old-site links; 0 rendered old classes/colours"
                   % len(quarantined))


def main():
    print("FigureQuick lockdown verification -- %s" % ROOT)
    try:
        noindex_slugs = load_noindex_slugs()
    except RuntimeError as exc:
        print("GATE 0 [Active-Page Scoping]: FAIL -- %s" % exc)
        print("SUMMARY: 0/15 gates passed -- scoping failed, cannot trust any scan")
        return 1
    active = active_html_files(noindex_slugs)
    print("Active pages scoped: %d HTML files (%d retired slugs excluded)"
          % (len(active), len(noindex_slugs)))
    gate1_js_syntax()
    gate2_payment_integrity(noindex_slugs)
    gate3_contact_form()
    gate4_unbuilt_claims(noindex_slugs)
    gate5_dead_links(noindex_slugs)
    gate6_mobile_menu(noindex_slugs)
    gate7_flagship_ratings()
    gate8_broken_internal_links(noindex_slugs)
    gate9_old_site_creep(noindex_slugs)
    gate10_static_prerender()
    gate11_backlink_attribution()
    gate12_whitelabel_zero_leak()
    gate13_no_public_outreach()
    gate14_keyword_uniqueness(noindex_slugs)
    gate15_new_site_only(noindex_slugs)
    passed = 15 - len(FAILURES)
    print("SUMMARY: %d/15 gates passed" % passed)
    if FAILURES:
        print("Failing gates: %s"
              % ", ".join("GATE %d" % num for num, _ in FAILURES))
        return 1
    print("All gates passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
