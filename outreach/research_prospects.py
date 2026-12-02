#!/usr/bin/env python3
"""
FigureQuick automated prospect research worker.

Discovers high-purchase-intent prospects (Tier 1 mortgage / DSCR / SBA,
Tier 2 fitness / BRRRR / rental, Tier 3 FIRE / small-business), runs the
7 strict qualification checks from the Nov 30 Phase 3 spec, verifies each
live preview (live HTTP 200 + LOCAL-BUILD Playwright display check), and
appends verified rows to outreach/research-candidates-2026-11-30.csv in the
exact 28-column Tab 1 (1_Prospects_Pipeline) schema.

HARD RULES (never violated by this script):
  * NEVER sends any email. This worker only researches + stages rows.
  * NEVER edits site/ HTML/CSS/JS or netlify/functions/. Read-only on the
    production build; the 21 protected files (chmod 444) are untouched.
  * Playwright verification runs against the LOCAL byte-identical build
    (site/ served over localhost). The live Playwright check is blocked by
    the VM egress proxy, so live verification is HTTP 200 only, and every
    output labels the display check honestly as LOCAL-BUILD.
  * A prospect reaches Status=ready_to_send ONLY if ALL 7 checks pass.
    Any failure -> Preview_Visual_Verified=FAIL, Status=preview_failed,
    exact reason in Notes, and the row is never sendable.
  * CAPTCHA WALL = PERMANENT SKIP, NEVER RETRY (Jacob, Nov 30, 2026). A site
    behind a captcha/challenge wall (Sucuri, Cloudflare, etc.) is dropped
    forever: the domain is recorded in outreach/research-skip-list.csv and
    never re-attempted by any future run. Find ANOTHER prospect that can be
    verified with ALL data (verified email, brand color, CMS, working
    preview). Never guess any of it, and never retry the blocked site
    without Jacob's explicit approval.

Usage:
  python3 research_prospects.py [--tier 1|2|3|all] [--max N]
                                [--seed FILE] [--gate-test]
  --seed FILE : one domain per line (used when DDG discovery is blocked
                or to target specific domains). Seed domains still run
                every check; nothing is trusted blindly. A line may carry
                an explicit calc: `domain,calc_key` or
                `domain,niche label,calc_key` (bare domain = mortgage).
                The CONV Phase 3 daily mix caps still apply to seed runs.
  --gate-test : run the pre-send gate on a synthetic broken prospect
                (bad preview URL + blank hex + wrong calc) and prove the
                HARD SKIP. Appends one clearly-marked TEST row, sends 0.
"""
import argparse
import csv
import json
import os
import re
import socket
import subprocess
import sys
import time
import urllib.parse
from datetime import date

try:
    import requests
    HAVE_REQUESTS = True
except ImportError:  # pragma: no cover
    HAVE_REQUESTS = False

# ---------------------------------------------------------------- paths
PROJECT_ROOT = "/home/hatch/workspace/feepilot-calcvault"
OUTREACH_DIR = os.path.join(PROJECT_ROOT, "outreach")
TRACKER_CSV = os.path.join(OUTREACH_DIR, "prospect-tracker.csv")
MASTER_TRACKER_CSV = os.path.join(
    "/home/hatch/workspace/goals/feepilot-calcvault-site-launch",
    "hidden_files", "outreach-tracker.csv")
SUPPRESSION_CSV = os.path.join(OUTREACH_DIR, "suppression.csv")
CANDIDATES_CSV = os.path.join(
    OUTREACH_DIR, "research-candidates-2026-11-30.csv")
SKIP_LIST_CSV = os.path.join(OUTREACH_DIR, "research-skip-list.csv")
SKIP_COLUMNS = ["Domain", "Date_Skipped", "Reason", "Source"]
SITE_DIR = os.path.join(PROJECT_ROOT, "site")
PLAYWRIGHT_PY = "/home/hatch/workspace/.venv-playwright/bin/python"
PREVIEW_HELPER = os.path.join(OUTREACH_DIR, "_preview_check.py")
CHROMIUM_EXE = ("/home/hatch/.cache/ms-playwright/chromium-1255"
                "/chrome-linux64/chrome")

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
LIVE_PREVIEW_BASE = "https://figurequick.com/white-label.html"

# ---------------------------------------------------------------- schema
CSV_COLUMNS = [
    "Prospect_ID", "Date_Added", "Niche", "Calc_Key", "Contact_First_Name",
    "Contact_Full_Name", "Company_Brand", "Email", "Email_Verified_Source",
    "Website_URL", "Brand_Hex", "Brand_Hex_Source", "Brand_Hex_Verified",
    "CMS_Platform", "Gap_Intel_Note", "Preview_URL", "Preview_HTTP_200",
    "Preview_Visual_Verified", "Status", "Touch_1_Date", "Touch_2_Date",
    "Touch_3_Date", "Last_Reply_Date", "Reply_Sentiment",
    "Gmail_Thread_Link", "Next_Action", "Next_Action_Date", "Notes",
]
SUPPRESSION_COLUMNS = ["Email", "Domain", "Company_Brand",
                       "Reason (Unsubscribed / Bounced / No-Pitch / "
                       "Already-Contacted)", "Date_Added", "Source"]

CALC_MAP = {
    "mortgage": "mortgage-calculator",
    "dscr": "dscr-calculator",
    "sba-loan": "sba-loan-calculator",
    "brrrr": "brrrr-calculator",
    "rental-cash-flow": "rental-cash-flow-calculator",
    "profit-margin": "profit-margin-calculator",
    "sip": "sip-calculator",
    "coast-fire": "coast-fire-calculator",
    "tdee-macro": "tdee-macro-calculator",
}
CALC_DISPLAY = {
    "mortgage": "PITI + PMI & HOA mortgage calculator",
    "dscr": "DSCR calculator",
    "sba-loan": "SBA 7(a) loan calculator",
    "brrrr": "BRRRR calculator",
    "rental-cash-flow": "rental cash-flow calculator",
    "profit-margin": "profit-margin calculator",
    "sip": "SIP calculator",
    "coast-fire": "Coast FIRE calculator",
    "tdee-macro": "TDEE & Macro calculator",
}

# CONV Phase 3 (2026-11-30) — niche CTA text auto-appended to every
# Preview_URL (order §Phase 3.2, verbatim values). "profit-margin" is not
# in the order's map; it keeps the sender's pre-existing value
# ("Start Your Financial Plan", same as coast-fire/sip) so that every
# Preview_URL still carries a CTA text if that calc is ever processed.
CTA_TEXT_BY_CALC = {
    "sba-loan": "Check Your SBA Eligibility",
    "tdee-macro": "Book a Free Macro Consult",
    "dscr": "Get a DSCR Deal Quote",
    "brrrr": "Analyze Your Next Deal",
    "rental-cash-flow": "Analyze Your Next Deal",
    "mortgage": "Get Pre-Approved Today",
    "coast-fire": "Start Your Financial Plan",
    "sip": "Start Your Financial Plan",
    "profit-margin": "Start Your Financial Plan",
}

# CONV Phase 3 (2026-11-30) — daily prospect mix, applied whenever
# ready_to_send < 30 (10-15 verified prospects/day):
#   40% SBA 7(a) Brokers & Commercial Loan Consultants (sba-loan)
#   30% Independent Fitness & Nutrition Coaches (tdee-macro)
#   20% DSCR & Real Estate Investor Lenders (dscr 10% + brrrr 10%)
#   10% Independent Mortgage Brokers & FIRE Creators
#       (mortgage 5% + coast-fire 5%)
# Order of keys is the deterministic tie-break order for mix_caps().
DAILY_MIX_SHARES = {
    "sba-loan": 0.40,
    "tdee-macro": 0.30,
    "dscr": 0.10,
    "brrrr": 0.10,
    "mortgage": 0.05,
    "coast-fire": 0.05,
}
DAILY_MIX_NICHE = {
    "sba-loan": "SBA 7(a) Brokers & Commercial Loan Consultants",
    "tdee-macro": "Independent Fitness & Nutrition Coaches",
    "dscr": "DSCR & Real Estate Investor Lenders",
    "brrrr": "DSCR & Real Estate Investor Lenders",
    "mortgage": "Independent Mortgage Brokers",
    "coast-fire": "Independent Mortgage Brokers & FIRE Creators",
}

# tier -> list of (niche label, calc key, [search queries])
# CONV Phase 3 (2026-11-30) — discovery tiers re-weighted to the daily
# mix: Tier 1 SBA + DSCR (60% of the mix), Tier 2 fitness + BRRRR (40%
# of the mix via tdee-macro 30% + brrrr 10%), Tier 3 mortgage + FIRE
# (10%). profit-margin has no share in the Phase 3 mix and is no longer
# a discovery niche (its CALC_MAP entry is kept for old rows / the gate).
NICHE_QUERIES = {
    1: [
        ("SBA 7(a) Brokers & Commercial Loan Consultants", "sba-loan",
         ["SBA 7(a) loan broker", "SBA loan broker California",
          "SBA 7(a) commercial loan consultant"]),
        ("DSCR & Real Estate Investor Lenders", "dscr",
         ["DSCR lender direct investor loans",
          "DSCR loan broker California"]),
    ],
    2: [
        ("Independent Fitness & Nutrition Coaches", "tdee-macro",
         ["online fitness nutrition coach macro coaching",
          "nutrition coach TDEE macros online",
          "independent fitness coach macro nutrition coach"]),
        ("DSCR & Real Estate Investor Lenders", "brrrr",
         ["BRRRR real estate investing blog",
          "rental property cash flow blog"]),
    ],
    3: [
        ("Independent Mortgage Brokers", "mortgage",
         ["independent mortgage broker Texas",
          "independent mortgage broker Florida",
          "independent mortgage broker California"]),
        ("Independent Mortgage Brokers & FIRE Creators", "coast-fire",
         ["Coast FIRE blog", "financial independence retire early blog"]),
    ],
}

# Check 1 — giant banks / aggregators that are NEVER prospects.
BLOCKLIST_DOMAINS = {
    "chase.com", "jpmorganchase.com", "bankofamerica.com", "wellsfargo.com",
    "usbank.com", "citibank.com", "capitalone.com", "rocketmortgage.com",
    "quickenloans.com", "zillow.com", "bankrate.com", "nerdwallet.com",
    "lendingtree.com", "creditkarma.com", "realtor.com", "redfin.com",
    "trulia.com", "homes.com", "guaranteedrate.com", "loanDepot.com",
    "better.com", "sofi.com", "ally.com", "navyfederal.org", "usaa.com",
    "penfed.org", "veteransunited.com", "freedommortgage.com",
    "mrcooper.com", "newrez.com", "caliberhomeloans.com",
}
BLOCKLIST_KEYWORDS = [
    "chase", "rocket mortgage", "bank of america", "wells fargo",
    "zillow", "bankrate", "nerdwallet", "lendingtree", "credit karma",
    "quicken loans", "guaranteed rate", "loandepot", "better mortgage",
]
EMAIL_EXCLUDE_LOCAL = {"noreply", "no-reply", "postmaster", "abuse",
                       "mailer-daemon", "donotreply", "do-not-reply"}
REJECT_HEXES = {"FFFFFF", "000000", "0000EE"}

TODAY = date.today().isoformat()


def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


# ---------------------------------------------------------------- http
def http_get(url, timeout=20):
    """GET with browser UA. Returns (status:int|None, text:str, final_url)."""
    if HAVE_REQUESTS:
        try:
            r = requests.get(url, headers={"User-Agent": UA}, timeout=timeout)
            return r.status_code, r.text, r.url
        except Exception as e:
            log(f"  GET failed {url[:90]}: {type(e).__name__}: {e}")
            return None, "", url
    import urllib.request
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read().decode("utf-8", "ignore"), r.geturl()
    except Exception as e:
        log(f"  GET failed {url[:90]}: {type(e).__name__}: {e}")
        return None, "", url


def root_domain(host):
    """Naive registrable-domain extraction (handles common 2-level TLDs)."""
    host = host.lower().strip().lstrip("www.")
    parts = host.split(".")
    if len(parts) <= 2:
        return host
    two_level = {"co.uk", "com.au", "co.nz", "com.br", "co.za", "org.uk",
                 "net.au", "com.mx", "co.in"}
    if ".".join(parts[-2:]) in two_level and len(parts) >= 3:
        return ".".join(parts[-3:])
    return ".".join(parts[-2:])


# ---------------------------------------------------------------- dedup
def _read_csv_rows(path):
    """Read a CSV, skipping leading '#' comment lines. Returns list[dict]."""
    if not os.path.exists(path):
        return []
    with open(path, newline="", encoding="utf-8-sig") as f:
        lines = [ln for ln in f if not ln.lstrip().startswith("#")]
    if not lines:
        return []
    import io
    return list(csv.DictReader(io.StringIO("".join(lines))))


def ensure_suppression_file():
    if not os.path.exists(SUPPRESSION_CSV):
        with open(SUPPRESSION_CSV, "w", newline="",
                  encoding="utf-8") as f:
            csv.writer(f).writerow(SUPPRESSION_COLUMNS)
        log(f"Created empty suppression list: {SUPPRESSION_CSV}")


def load_dedup_sets():
    """Emails + root domains already contacted / suppressed.

    Sources: outreach/prospect-tracker.csv (Wave 1 staged + placeholders),
    the 224-row master outreach-tracker.csv (Batches 1-8, if present),
    outreach/suppression.csv (Tab 3 mirror), today's candidates file
    (so a re-run never stages the same prospect twice), and
    outreach/research-skip-list.csv (captcha-wall permanent skips, Jacob
    Nov 30 — never re-attempted)."""
    ensure_suppression_file()
    ensure_skip_list()
    emails, domains = set(), set()
    for path, email_col, site_col in (
            (TRACKER_CSV, "Email", "Website_URL"),
            (MASTER_TRACKER_CSV, "Email", "Website"),
            (SUPPRESSION_CSV, "Email", "Domain"),
            (CANDIDATES_CSV, "Email", "Website_URL"),
            (SKIP_LIST_CSV, "Email", "Domain")):
        for row in _read_csv_rows(path):
            em = (row.get(email_col) or "").strip().lower()
            if em and "@" in em and "example.com" not in em:
                emails.add(em)
            site = (row.get(site_col) or "").strip()
            if site:
                host = urllib.parse.urlparse(
                    site if "://" in site else "https://" + site).netloc
                if host:
                    domains.add(root_domain(host))
            dom = (row.get("Domain") or "").strip().lower() if \
                "Domain" in (row or {}) else ""
            if dom:
                domains.add(root_domain(dom))
    return emails, domains


def count_ready_to_send():
    """Ready-to-send pipeline depth (tracker + today's candidates file)."""
    n = 0
    for path in (TRACKER_CSV, CANDIDATES_CSV):
        for row in _read_csv_rows(path):
            if (row.get("Status") or "").strip() == "ready_to_send":
                n += 1
    return n


# ---------------------------------------------------------------- discovery
def ddg_search(query):
    """DuckDuckGo HTML search (primary discovery, per spec).

    NOTE (verified Nov 30, 2026): from this VM, html.duckduckgo.com
    returns HTTP 202 + the DDG homepage (bot-mitigation for the egress
    proxy IP) with zero result links, even with full browser headers.
    The function still implements the spec exactly and returns whatever
    domains it can parse; callers fall back to --seed when it is empty.
    """
    url = "https://html.duckduckgo.com/html/?q=" + urllib.parse.quote_plus(query)
    status, html, _ = http_get(url, timeout=25)
    if status != 200 or not html:
        log(f"  DDG '{query}' -> HTTP {status} (no results page)")
        return []
    domains = []
    # result__a anchors carry the redirect href; uddg= carries the target.
    for href in re.findall(r'class="result__a"[^>]*href="([^"]+)"', html):
        m = re.search(r"[?&]uddg=([^&]+)", href)
        target = urllib.parse.unquote(m.group(1)) if m else href
        host = urllib.parse.urlparse(
            target if "://" in target else "https://" + target).netloc
        host = host.lower().lstrip("www.")
        if host and host not in domains and "." in host:
            domains.append(host)
    log(f"  DDG '{query}' -> {len(domains)} domains")
    return domains


def discover(tiers):
    """Run tiered niche queries. Returns ordered [(domain, niche, calc)]."""
    seen, out = set(), []
    for tier in tiers:
        for niche, calc, queries in NICHE_QUERIES.get(tier, []):
            for q in queries:
                for dom in ddg_search(q):
                    if dom in seen or dom in BLOCKLIST_DOMAINS:
                        continue
                    seen.add(dom)
                    out.append((dom, niche, calc))
    return out


def mix_caps(target):
    """Per-calc ready_to_send caps for one day's `target` (10-15), from
    DAILY_MIX_SHARES by largest remainder (floors, then the leftover
    seats go to the largest fractional parts, ties broken by
    DAILY_MIX_SHARES order). Caps always sum to `target`.
    E.g. target=10 -> sba-loan 4, tdee-macro 3, dscr 1, brrrr 1,
    mortgage 1, coast-fire 0; target=15 -> 6, 5, 1, 1, 1, 1."""
    raw = {c: s * target for c, s in DAILY_MIX_SHARES.items()}
    caps = {c: int(v) for c, v in raw.items()}
    leftover = target - sum(caps.values())
    order = sorted(DAILY_MIX_SHARES,
                   key=lambda c: (-(raw[c] - caps[c]),
                                  list(DAILY_MIX_SHARES).index(c)))
    for c in order[:leftover]:
        caps[c] += 1
    return caps


def load_seed(path):
    """Seed file: one domain per line, optionally with an explicit calc:
    `domain`, `domain,calc_key`, or `domain,niche label,calc_key`.
    A bare domain keeps the historic default (mortgage). An unknown calc
    falls back to mortgage with a warning — the mix caps in main() still
    apply, so a bare-mortgage seed cannot flood the day's mix."""
    domains = []
    with open(path, encoding="utf-8") as f:
        for ln in f:
            ln = ln.strip()
            if not ln or ln.startswith("#"):
                continue
            parts = [p.strip() for p in ln.split(",")]
            d = parts[0].lower().lstrip("www.")
            d = re.sub(r"^https?://", "", d).split("/")[0]
            if not d or "." not in d or d in [x[0] for x in domains]:
                continue
            calc = "mortgage"
            niche = DAILY_MIX_NICHE.get(calc, "Independent Mortgage Brokers")
            if len(parts) >= 2 and parts[-1] in CALC_MAP:
                calc = parts[-1]
                niche = DAILY_MIX_NICHE.get(
                    calc, CALC_DISPLAY.get(calc, calc))
            elif len(parts) >= 2 and parts[-1]:
                log(f"  seed: unknown calc {parts[-1]!r} for {d} — "
                    f"defaulting to mortgage")
            if len(parts) >= 3 and parts[-2]:
                niche = parts[-2]
            domains.append((d, niche, calc))
    return domains


# ---------------------------------------------------------------- site fetch
# ---------------------------------------------------------------- captcha wall
# PERMANENT SKIP rule (Jacob, Nov 30, 2026): a site behind a captcha /
# challenge wall is dropped forever and never retried. The wall is
# detected on the homepage fetch; the domain is recorded in
# research-skip-list.csv and loaded into the dedup sets, so no future
# run (DDG discovery or --seed) ever re-attempts it.
CAPTCHA_MARKERS = (
    "sgcaptcha", "sucuri", "cf-challenge", "cf-turnstile", "cloudflare",
    "attention required", "verify you are human", "are you a robot",
    "please verify", "ddos protection", "incapsula", "akamai",
    "perimeterx", "datadome", "captcha", "challenge-platform",
    "well-known/sgcaptcha", "g-recaptcha", "h-captcha",
)

def is_captcha_wall(status, html):
    """True when the fetch returned a challenge/captcha wall, not the site.
    A real page that merely CONTAINS a captcha widget (e.g. a contact form)
    is NOT a wall: the wall is a challenge page served instead of content
    (HTTP 202/403/503, or a tiny challenge document)."""
    if not html:
        return False
    low = html.lower()
    if status in (202, 403, 503) and any(m in low for m in CAPTCHA_MARKERS):
        return True
    if len(html) < 3000 and any(m in low for m in (
            "sgcaptcha", "sucuri", "cloudflare", "attention required",
            "verify you are human", "are you a robot", "captcha")):
        return True
    return False

def ensure_skip_list():
    if not os.path.exists(SKIP_LIST_CSV):
        with open(SKIP_LIST_CSV, "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow(SKIP_COLUMNS)

def record_skip(domain, reason):
    """Permanently record a skipped domain (captcha wall). Never retried."""
    ensure_skip_list()
    with open(SKIP_LIST_CSV, "a", newline="", encoding="utf-8") as f:
        csv.writer(f).writerow([root_domain(domain), TODAY, reason,
                                "research_prospects.py"])
    log(f"  recorded permanent skip: {root_domain(domain)} ({reason})")


def fetch_site(domain):
    """Homepage + contact/about pages.
    Returns (pages dict of url->html, captcha_wall: bool). A captcha wall
    on the homepage means the whole site is unverifiable: pages is empty
    and captcha_wall is True (permanent skip, never retry)."""
    pages = {}
    for path in ("", "/contact", "/contact-us", "/about", "/about-us"):
        url = f"https://{domain}{path}"
        status, html, final = http_get(url, timeout=20)
        if path == "" and is_captcha_wall(status, html):
            return {}, True
        if is_captcha_wall(status, html):
            continue  # a walled subpage is skipped, not fatal
        if status == 200 and html:
            pages[final] = html
        elif path == "" and status in (301, 302, 308):
            pass  # requests follows redirects; handled above
        if path == "" and status is None:
            # try plain http as a last resort
            status, html, final = http_get(f"http://{domain}", timeout=20)
            if is_captcha_wall(status, html):
                return {}, True
            if status == 200 and html:
                pages[final] = html
    return pages, False


def site_title(html):
    m = re.search(r"<title[^>]*>(.*?)</title>", html, re.S | re.I)
    if not m:
        return ""
    t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", m.group(1))).strip()
    return t


def company_brand_from(html, domain):
    """Brand name for the preview: og:site_name, else cleaned <title>,
    else prettified domain."""
    m = re.search(
        r'<meta[^>]+property=["\']og:site_name["\'][^>]+content=["\']([^"\']+)',
        html, re.I)
    if m:
        return re.sub(r"\s+", " ", m.group(1)).strip()[:60]
    t = site_title(html)
    t = re.split(r"\s*[|\-–—]\s*", t)[0].strip()
    t = re.sub(r"(?i)\s*(home|welcome|homepage)\s*$", "", t).strip()
    if t:
        return t[:60]
    base = domain.split(".")[0].replace("-", " ").title()
    return base[:60]


# ---------------------------------------------------------------- check 1
def check_decision_maker(domain, html):
    """FAIL only for giant banks / aggregators. PASS = independent operator
    (owner, broker-owner, loan officer, solo coach)."""
    if domain in BLOCKLIST_DOMAINS:
        return False, f"Blocklisted aggregator/bank domain: {domain}"
    hay = (site_title(html) + " " + html[:8000]).lower()
    hay = re.sub(r"<[^>]+>", " ", hay)
    for kw in BLOCKLIST_KEYWORDS:
        if kw in hay and ("independent" not in hay or kw in ("zillow",)):
            # a mention of a big brand in passing is not a fail unless the
            # site IS that brand; the domain check above is authoritative.
            if domain.replace(".", "") in kw.replace(" ", ""):
                return False, f"Site is a major brand/aggregator ({kw})"
    evidence = []
    for sig in ("owner", "founder", "broker-owner", "loan officer",
                "independent", "principal broker", "solo"):
        if sig in hay:
            evidence.append(sig)
    ev = ("Decision-maker signals on site: " + ", ".join(evidence)
          if evidence else
          "No blocklist hit; small-business site (no giant-bank signals)")
    return True, ev


# ---------------------------------------------------------------- check 2
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")


def extract_emails(pages, domain):
    """(email, source_url, score). mailto: first, then visible text.
    Score: same-domain personal 3, same-domain generic 2,
    off-domain personal 1.5, off-domain generic 1. Never noreply@."""
    found = {}
    for url, html in pages.items():
        for m in re.finditer(
                r'href=["\']mailto:([^"\'>?]+)', html, re.I):
            em = m.group(1).strip().lower()
            _score_email(em, url, domain, found, base=3.0)
        for m in EMAIL_RE.finditer(re.sub(r"<[^>]+>", " ", html)):
            _score_email(m.group(0).lower(), url, domain, found, base=2.0)
    return sorted(found.values(), key=lambda x: -x[2])


def _score_email(em, url, domain, found, base):
    local, _, host = em.partition("@")
    if not host or "." not in host:
        return
    if local in EMAIL_EXCLUDE_LOCAL or local.startswith("noreply"):
        return
    if host in BLOCKLIST_DOMAINS:
        return
    same = (host == domain or host.endswith("." + domain)
            or root_domain(host) == root_domain(domain))
    personal = "." in local and local not in (
        "info", "hello", "contact", "support", "sales", "team", "office")
    score = base + (1.0 if same else 0.0) + (1.0 if personal else 0.0)
    if em not in found or score > found[em][2]:
        found[em] = (em, url, score)


def name_from_email(email):
    """firstname.lastname@ -> (First, Full) best-effort; generic -> ('','')."""
    local = email.split("@")[0]
    local = re.sub(r"[^a-z.]", "", local.lower())
    parts = [p for p in local.split(".") if p]
    generic = {"info", "hello", "contact", "support", "sales", "team",
               "office", "admin", "inquiries", "enquiries"}
    if len(parts) >= 2 and parts[0] not in generic:
        return parts[0].capitalize(), " ".join(
            p.capitalize() for p in parts[:2])
    if len(parts) == 1 and parts[0] not in generic:
        return parts[0].capitalize(), parts[0].capitalize()
    return "", ""


# ---------------------------------------------------------------- check 4
def _rel_lum(hex6):
    def lin(v):
        v = v / 255.0
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = (int(hex6[i:i + 2], 16) for i in (0, 2, 4))
    return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)


def _contrast_vs_white(hex6):
    lum = _rel_lum(hex6)
    return 1.05 / (lum + 0.05)


def _darken_to_contrast(hex6, target=3.0):
    """Darken (keeping hue) until WCAG contrast vs white >= target."""
    r, g, b = (int(hex6[i:i + 2], 16) for i in (0, 2, 4))
    f = 0.9
    while f >= 0.45:
        cand = "".join(f"{max(0, int(round(c * f))):02X}" for c in (r, g, b))
        if _contrast_vs_white(cand) >= target:
            return cand, True
        f -= 0.1
    return hex6, False


def _valid_hex(raw):
    if not raw:
        return None
    c = raw.strip().lstrip("#").upper()
    if not re.fullmatch(r"[0-9A-F]{6}", c):
        return None
    if c in REJECT_HEXES:
        return None
    if _rel_lum(c) > 0.85:  # near-white
        return None
    return c


def _hex_from_style(style):
    if not style:
        return None
    m = re.search(r"background(?:-color)?\s*:\s*#([0-9A-Fa-f]{6})\b", style)
    if m:
        return _valid_hex(m.group(1))
    m = re.search(r"(?:^|[;{])\s*color\s*:\s*#([0-9A-Fa-f]{6})\b", style)
    if m:
        return _valid_hex(m.group(1))
    return None


def _parse_color_value(raw):
    """Parse '#rrggbb', '#rgb', or 'rgb(r, g, b)' -> 6-digit hex or None."""
    if not raw:
        return None
    v = raw.strip()
    m = re.match(r"#([0-9A-Fa-f]{6})\b", v)
    if m:
        return _valid_hex(m.group(1))
    m = re.match(r"#([0-9A-Fa-f])([0-9A-Fa-f])([0-9A-Fa-f])\b", v)
    if m:
        return _valid_hex("".join(c * 2 for c in m.groups()))
    m = re.match(r"rgba?\(\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})",
                 v)
    if m:
        try:
            return _valid_hex("".join(f"{int(c):02X}" for c in m.groups()))
        except ValueError:
            return None
    return None


def _resolve_bg_token(token, var_map):
    """Resolve a Tailwind-style bg-<name> / bg-[#hex] class token."""
    if not token.startswith("bg-") or ":" in token:
        return None
    name = token[3:].split("/")[0]  # strip /opacity modifiers
    if not name:
        return None
    m = re.match(r"\[#([0-9A-Fa-f]{6})\]", name)
    if m:
        return _valid_hex(m.group(1))
    for var in (f"--color-{name}", f"--{name}"):
        if var in var_map:
            return var_map[var]
    return None


_CTA_VERBS = ("apply", "get started", "get pre-approved", "pre-approv",
              "book", "contact", "call", "calculate", "get a quote",
              "get my rate", "check my rate", "learn more", "sign up",
              "start", "get your", "request")


def _cta_score(class_str, text):
    score = 0
    t = (text or "").lower()
    if any(v in t for v in _CTA_VERBS):
        score += 3
    if "rounded" in class_str and ("px-" in class_str
                                   or "py-" in class_str):
        score += 2
    if "shadow" in class_str or "font-semibold" in class_str:
        score += 1
    return score


def extract_brand_color(pages, domain):
    """Priority order per spec. Returns (hex6|None, source|reason,
    darkened:bool). hex is 6-digit, no '#'. Brand_Hex_Verified=TRUE only
    when the hex was confirmed from the prospect's own live site."""
    home = ""
    for url, html in pages.items():
        if url.rstrip("/").endswith(domain) or url == f"https://{domain}":
            home = html
            break
    if not home:
        home = next(iter(pages.values()), "")
    home_url = next(iter(pages.keys()), f"https://{domain}")
    candidates = []  # (score, hex, source) — higher score wins per step

    # --- linked same-origin stylesheets + CSS variable map (needed by
    # --- the Tailwind/utility resolution below)
    css_texts = []
    var_map = {}
    for href in re.findall(
            r'<link[^>]+rel=["\']stylesheet["\'][^>]+href=["\']([^"\']+)',
            home, re.I)[:3]:
        css_url = urllib.parse.urljoin(home_url, href)
        if urllib.parse.urlparse(css_url).netloc != \
                urllib.parse.urlparse(home_url).netloc:
            continue
        status, css, _ = http_get(css_url, timeout=15)
        if status == 200 and css:
            css_texts.append(css[:200000])
    for css in css_texts:
        for m in re.finditer(
                r"--([\w\-]+)\s*:\s*(#[0-9A-Fa-f]{3,6}\b|"
                r"rgba?\([^)]+\))", css):
            h = _parse_color_value(m.group(2))
            if h:
                var_map["--" + m.group(1)] = h

    def _add(hex6, source, score=0):
        if hex6:
            candidates.append((score, hex6, source))

    # 1) Primary CTA button background (inline style on a/btn/cta elements)
    for m in re.finditer(
            r'<(?:a|button)[^>]*class=["\'][^"\']*(?:btn|cta|button)[^"\']*'
            r'["\'][^>]*style=["\']([^"\']+)["\']', home, re.I):
        _add(_hex_from_style(m.group(1)),
             "Live site primary CTA button (inline style)", 10)
    # 1b) any element with a background in an inline style, CTA-ish text
    for m in re.finditer(
            r'<(?:a|button)[^>]*style=["\']([^"\']+)["\'][^>]*>'
            r'[^<]{0,60}(?:apply|get (?:a |my |your )?rate|contact|call|'
            r'start|book|calculate|sign up|get started)', home, re.I):
        _add(_hex_from_style(m.group(1)),
             "Live site primary CTA button (inline style)", 10)
    # 1c) Tailwind/utility CTA buttons: bg-<name> class resolved through
    #     the site's own CSS variables (e.g. bg-burgundy -> #5c1a18).
    for m in re.finditer(
            r'<(a|button)\b[^>]*class="([^"]+)"[^>]*>(.*?)</\1>',
            home, re.S | re.I):
        cls, inner = m.group(2), re.sub(r"<[^>]+>", "", m.group(3))
        score = _cta_score(cls, inner)
        for token in cls.split():
            h = _resolve_bg_token(token, var_map)
            if h:
                _add(h, f"Live site primary CTA button "
                        f"(Tailwind bg-{token[3:].split('/')[0]} -> "
                        f"{'#' + h})", 5 + score)
                break
    # 2) header / navbar accent (inline style)
    for m in re.finditer(
            r'<(?:header|nav)[^>]*style=["\']([^"\']+)["\']', home, re.I):
        _add(_hex_from_style(m.group(1)),
             "Live site header/navbar accent", 4)
    # 2b) header / navbar accent via utility bg- class
    for m in re.finditer(
            r'<(?:header|nav)\b[^>]*class="([^"]+)"', home, re.I):
        for token in m.group(1).split():
            h = _resolve_bg_token(token, var_map)
            if h:
                _add(h, f"Live site header/navbar accent "
                        f"(Tailwind bg-{token[3:].split('/')[0]})", 4)
                break
    # 3) logo / SVG fill
    for m in re.finditer(r'<svg[^>]*fill=["\']#([0-9A-Fa-f]{6})["\']',
                          home, re.I):
        _add(_valid_hex(m.group(1)), "Live site logo/SVG fill", 3)
    for m in re.finditer(
            r'<(?:path|circle|rect)[^>]*fill=["\']#([0-9A-Fa-f]{6})["\']',
            home, re.I):
        _add(_valid_hex(m.group(1)), "Live site logo/SVG fill", 3)
        break
    # 4) <meta name="theme-color">
    m = re.search(r'<meta[^>]+name=["\']theme-color["\'][^>]+'
                  r'content=["\']#?([0-9A-Fa-f]{6})["\']', home, re.I)
    if m:
        _add(_valid_hex(m.group(1)),
             'Live site <meta name="theme-color">', 2)
    # 5) CSS vars: --primary / --brand / --accent (incl. --color-* forms)
    for css in css_texts:
        for m in re.finditer(
                r"--[\w\-]*(?:primary|brand|accent)[\w\-]*\s*:\s*"
                r"(#[0-9A-Fa-f]{6}\b|rgba?\([^)]+\))", css):
            h = _parse_color_value(m.group(1))
            if h:
                _add(h, "Live site CSS --primary/--brand variable", 1)
                break
        for m in re.finditer(
                r"\.(?:btn|button|cta)[^{]*\{[^}]*background(?:-color)?"
                r"\s*:\s*#([0-9A-Fa-f]{6})", css):
            _add(_valid_hex(m.group(1)),
                 "Live site stylesheet CTA button background", 6)
            break
    # 5b) stylesheet .bg-<name> rules resolved through the var map
    for css in css_texts:
        for m in re.finditer(
                r"\.bg-([\w\-]+)\{[^}]*background(?:-color)?\s*:\s*"
                r"var\(--([\w\-]+)\)", css):
            if f"--{m.group(2)}" in var_map:
                _add(var_map[f"--{m.group(2)}"],
                     f"Live site stylesheet .bg-{m.group(1)} background",
                     1)
                break
    # 2c) header/nav background from stylesheets
    for css in css_texts:
        for m in re.finditer(
                r"(?:header|nav|\.site-header|\.navbar)[^{]*\{[^}]*"
                r"background(?:-color)?\s*:\s*#([0-9A-Fa-f]{6})", css):
            _add(_valid_hex(m.group(1)),
                 "Live site stylesheet header/navbar background", 4)
            break

    if not candidates:
        return None, ("No usable brand color found on live site "
                      "(CTA/header/logo/theme-color/CSS vars all "
                      "missing, white/black, or near-white)"), False
    # Highest score wins; ties keep document order (stable sort).
    candidates.sort(key=lambda c: -c[0])
    _score, hex6, source = candidates[0]
    darkened = False
    if _contrast_vs_white(hex6) < 3.0:
        darker, ok = _darken_to_contrast(hex6)
        if ok:
            hex6, darkened = darker, True
            source += " (darkened slightly for >=3:1 contrast on white)"
        else:
            return None, (f"Brand color #{hex6} from {source} cannot "
                          "reach WCAG 3:1 contrast vs white even when "
                          "darkened"), False
    return hex6, source, darkened

# ---------------------------------------------------------------- check 5
def detect_cms(html):
    if re.search(r'<meta[^>]+name=["\']generator["\'][^>]+'
                 r'content=["\']WordPress', html, re.I) or \
            "wp-content" in html or "wp-includes" in html:
        return "WordPress"
    if "squarespace" in html.lower() or "static1.squarespace" in html:
        return "Squarespace"
    if "wix.com" in html or "_wix" in html or "wixsite" in html:
        return "Wix"
    if "webflow" in html.lower():
        return "Webflow"
    if "shopify" in html.lower() or "cdn.shopify" in html:
        return "Shopify"
    return "Custom"


def gap_note(calc_key, html):
    text = re.sub(r"<[^>]+>", " ", html).lower()
    has_calc = "calculator" in text
    label = CALC_DISPLAY.get(calc_key, "calculator")
    if not has_calc:
        return f"No {label} on site"
    return (f"Has a calculator on site — verify depth vs FigureQuick "
            f"{label}")


# ---------------------------------------------------------------- check 6
def build_preview_url(brand, calc_key, hex6):
    """Preview URL with the CONV Phase 3 niche &cta_text auto-appended
    (urlencode renders spaces as '+', e.g.
    &cta_text=Check+Your+SBA+Eligibility). Every calc in
    CTA_TEXT_BY_CALC carries one; a calc with no entry gets no cta_text
    (none exists in CALC_MAP today)."""
    q = {"brand": brand, "calc": calc_key, "color": hex6}
    text = CTA_TEXT_BY_CALC.get(calc_key)
    if text:
        q["cta_text"] = text
    return LIVE_PREVIEW_BASE + "?" + urllib.parse.urlencode(q)


def check_live_http200(url):
    status, _, _ = http_get(url, timeout=20)
    return status


# ---------------------------------------------------------------- check 7
def _free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


def run_playwright_check(preview_url, brand, hex6, calc_key):
    """LOCAL-BUILD Playwright display check.

    Serves the byte-identical local site/ over localhost, loads the
    white-label page with the prospect's params, and verifies brand
    display, color application, exact calculator slug in the iframe
    (never a silent mortgage fallback), visible hero output, zero
    pageerrors and no horizontal overflow at 1280px and 390px.

    The iframe's absolute https://figurequick.com/<slug>.html src is
    routed to the matching local file, so the check exercises the real
    page logic against the real build. Live Playwright is impossible
    from this VM (egress proxy blocks Chromium); live verification is
    the separate HTTP 200 check above. CONV Phase 3: the local URL
    carries the same &cta_text as the live Preview_URL, and the helper
    additionally requires a VISIBLE #fqCustomCtaBtn in the iframe with
    the exact CTA text and min-height >= 44px. Returns a result dict.
    """
    if not os.path.exists(PREVIEW_HELPER):
        return {"ok": False, "error": "preview helper missing: "
                + PREVIEW_HELPER}
    if not os.path.exists(CHROMIUM_EXE):
        return {"ok": False, "error": "Chromium binary missing: "
                + CHROMIUM_EXE}
    port = _free_port()
    server = subprocess.Popen(
        [sys.executable, "-m", "http.server", str(port),
         "--directory", SITE_DIR, "--bind", "127.0.0.1"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(30):
            try:
                s = socket.create_connection(("127.0.0.1", port), timeout=1)
                s.close()
                break
            except OSError:
                time.sleep(0.2)
        local_url = (f"http://127.0.0.1:{port}/white-label.html?"
                     + urllib.parse.urlencode(
                         {"brand": brand, "calc": calc_key,
                          "color": hex6,
                          "cta_text": CTA_TEXT_BY_CALC.get(calc_key, "")}))
        cmd = [PLAYWRIGHT_PY, PREVIEW_HELPER,
               "--url", local_url,
               "--live-url", preview_url,
               "--brand", brand, "--hex", hex6,
               "--slug", CALC_MAP[calc_key],
               "--cta-text", CTA_TEXT_BY_CALC.get(calc_key, ""),
               "--site-dir", SITE_DIR]
        try:
            proc = subprocess.run(cmd, capture_output=True, text=True,
                                  timeout=240)
        except subprocess.TimeoutExpired:
            return {"ok": False, "error": "Playwright check timed out "
                    "(240s)"}
        out = (proc.stdout or "").strip()
        result = None
        for line in reversed(out.splitlines()):
            line = line.strip()
            if line.startswith("{"):
                try:
                    result = json.loads(line)
                    break
                except json.JSONDecodeError:
                    continue
        if result is None:
            return {"ok": False,
                    "error": "Playwright helper produced no JSON "
                             f"(rc={proc.returncode}): "
                             f"{(proc.stderr or '')[-400:]}"}
        result["mode"] = "LOCAL-BUILD"
        return result
    finally:
        server.terminate()
        try:
            server.wait(timeout=5)
        except subprocess.TimeoutExpired:
            server.kill()


# ---------------------------------------------------------------- gate
def pre_send_gate(row):
    """Mandatory pre-send hard gate (Phase 5 Job 2). Returns
    (pass:bool, failures:[str]). A row that fails MUST NOT be sent.

    1. Calc_Key valid in CALC_MAP.
    2. Brand_Hex is a valid 6-digit hex AND Brand_Hex_Verified == TRUE.
    3. Preview_URL live HTTP 200 AND carries the CONV Phase 3 niche
       &cta_text for its Calc_Key (a URL without it can never render
       #fqCustomCtaBtn, so it fails here before any Playwright run).
    4. Playwright LOCAL-BUILD verification PASS (only run if 1-3 pass),
       confirming exact brand name, accurate brand hex, correct
       calculator slug, AND a visible #fqCustomCtaBtn with the exact
       CTA text (see _preview_check.py checks 4b + 5b).
    """
    failures = []
    calc = (row.get("Calc_Key") or "").strip()
    if calc not in CALC_MAP:
        failures.append(f"invalid Calc_Key '{calc}' (not in CALC_MAP)")
    hex6 = (row.get("Brand_Hex") or "").strip().lstrip("#").upper()
    verified = str(row.get("Brand_Hex_Verified") or "").strip().upper()
    if not hex6 or not re.fullmatch(r"[0-9A-F]{6}", hex6):
        failures.append("Brand_Hex blank or not a valid 6-digit hex")
    if verified != "TRUE":
        failures.append(f"Brand_Hex_Verified={verified or 'blank'} "
                        "(must be TRUE)")
    url = row.get("Preview_URL") or ""
    if not url:
        failures.append("Preview_URL blank")
    else:
        expected_cta = CTA_TEXT_BY_CALC.get(calc)
        if expected_cta:
            want = ("cta_text="
                    + urllib.parse.quote_plus(expected_cta))
            if want not in url:
                failures.append(
                    "Preview_URL lacks &cta_text="
                    f"{expected_cta.replace(' ', '+')} for calc "
                    f"'{calc}' (CONV Phase 3: #fqCustomCtaBtn cannot "
                    "render without it)")
        status = check_live_http200(url)
        if status != 200:
            failures.append(f"Preview_URL live HTTP {status} "
                            "(expected 200)")
    if failures:
        # Gate already failed: do not spend a Playwright run on a row
        # that can never send.
        return False, failures
    pw = run_playwright_check(url, row.get("Company_Brand") or "",
                              hex6, calc)
    if not pw.get("ok"):
        failures.append("Playwright LOCAL-BUILD verification FAILED: "
                        + (pw.get("error") or "; ".join(
                            pw.get("failures", []))))
    return (not failures), failures


# ---------------------------------------------------------------- pipeline
def next_prospect_id():
    n = 0
    if os.path.exists(CANDIDATES_CSV):
        for row in _read_csv_rows(CANDIDATES_CSV):
            pid = (row.get("Prospect_ID") or "")
            m = re.search(r"(\d+)$", pid)
            if m:
                n = max(n, int(m.group(1)))
    return f"RQ-{TODAY.replace('-', '')}-{n + 1:03d}"


def append_row(row):
    exists = os.path.exists(CANDIDATES_CSV) and \
        os.path.getsize(CANDIDATES_CSV) > 0
    with open(CANDIDATES_CSV, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CSV_COLUMNS)
        if not exists:
            w.writeheader()
        w.writerow({c: row.get(c, "") for c in CSV_COLUMNS})


def blank_row():
    return {c: "" for c in CSV_COLUMNS}


def process_domain(domain, niche, calc_key, dedup_emails, dedup_domains):
    """Runs Checks 1-7 in order. Returns (row, added:bool, note)."""
    row = blank_row()
    row["Date_Added"] = TODAY
    row["Niche"] = niche
    row["Calc_Key"] = calc_key
    row["Website_URL"] = f"https://{domain}"
    log(f"== {domain} [{niche} / {calc_key}]")
    pages, captcha_wall = fetch_site(domain)
    if captcha_wall:
        row["Status"] = "preview_failed"
        row["Notes"] = ("CAPTCHA WALL — site behind a captcha/challenge "
                        "wall (e.g. Sucuri/Cloudflare). PERMANENT SKIP per "
                        "Jacob Nov 30: never retry; find another prospect.")
        record_skip(domain, "captcha-wall")
        log("  FAIL: captcha wall — permanent skip, no retry")
        return row, False, "captcha-wall"
    if not pages:
        row["Status"] = "preview_failed"
        row["Notes"] = "Check 1-2: site unreachable (no HTTP 200 on " \
                       "homepage/contact/about)"
        log("  FAIL: site unreachable")
        return row, False, "unreachable"
    home = next(iter(pages.values()))
    # Check 1 — real decision maker
    ok, ev = check_decision_maker(domain, home)
    if not ok:
        row["Status"] = "preview_failed"
        row["Notes"] = f"Check 1 FAILED: {ev}"
        log(f"  FAIL check 1: {ev}")
        return row, False, "check1"
    log(f"  check 1 PASS: {ev}")
    # Check 2 — verified direct email on the prospect's own site
    emails = extract_emails(pages, domain)
    if not emails:
        row["Status"] = "preview_failed"
        row["Notes"] = "Check 2 FAILED: no direct email found on the " \
                       "prospect's own site (homepage/contact/about)"
        log("  FAIL check 2: no email on site")
        return row, False, "check2"
    email, email_src, _score = emails[0]
    first, full = name_from_email(email)
    row["Email"] = email
    row["Email_Verified_Source"] = email_src
    row["Contact_First_Name"] = first
    row["Contact_Full_Name"] = full
    log(f"  check 2 PASS: {email} (from {email_src})")
    # Check 3 — strict dedup (email AND root domain)
    rd = root_domain(domain)
    if email.lower() in dedup_emails:
        row["Status"] = "preview_failed"
        row["Notes"] = f"Check 3 FAILED: email {email} already in " \
                       "tracker/suppression/master list"
        log("  FAIL check 3: email already known")
        return row, False, "check3-email"
    if rd in dedup_domains:
        row["Status"] = "preview_failed"
        row["Notes"] = f"Check 3 FAILED: root domain {rd} already in " \
                       "tracker/suppression/master list"
        log("  FAIL check 3: domain already known")
        return row, False, "check3-domain"
    log("  check 3 PASS: email + domain not in any list")
    # Check 4 — accurate brand color from the live site
    hex6, color_src, _dark = extract_brand_color(pages, domain)
    if not hex6:
        row["Status"] = "preview_failed"
        row["Notes"] = f"Check 4 FAILED: {color_src}"
        log(f"  FAIL check 4: {color_src}")
        return row, False, "check4"
    row["Brand_Hex"] = hex6
    row["Brand_Hex_Source"] = color_src
    row["Brand_Hex_Verified"] = "TRUE"
    log(f"  check 4 PASS: #{hex6} ({color_src})")
    # Check 5 — CMS + gap intel
    row["CMS_Platform"] = detect_cms(home)
    row["Gap_Intel_Note"] = gap_note(calc_key, home)
    log(f"  check 5: CMS={row['CMS_Platform']} | "
        f"{row['Gap_Intel_Note']}")
    # Brand + name
    brand = company_brand_from(home, domain)
    row["Company_Brand"] = brand
    if not row["Contact_Full_Name"]:
        row["Contact_Full_Name"] = brand
    # Check 6 — preview URL construction
    row["Preview_URL"] = build_preview_url(brand, calc_key, hex6)
    log(f"  check 6: {row['Preview_URL']}")
    # Check 7 — verification: live HTTP 200 + LOCAL-BUILD Playwright
    status = check_live_http200(row["Preview_URL"])
    row["Preview_HTTP_200"] = str(status) if status else ""
    if status != 200:
        row["Preview_Visual_Verified"] = "FAIL"
        row["Status"] = "preview_failed"
        row["Notes"] = f"Check 7 FAILED: preview URL live HTTP {status} " \
                       "(expected 200)"
        log(f"  FAIL check 7: live HTTP {status}")
        return row, False, "check7-http"
    log("  check 7a PASS: live preview HTTP 200")
    pw = run_playwright_check(row["Preview_URL"], brand, hex6, calc_key)
    if not pw.get("ok"):
        row["Preview_Visual_Verified"] = "FAIL"
        row["Status"] = "preview_failed"
        detail = pw.get("error") or "; ".join(pw.get("failures", []))
        row["Notes"] = "Check 7 FAILED (Playwright LOCAL-BUILD): " + detail
        log(f"  FAIL check 7b: {detail}")
        return row, False, "check7-playwright"
    row["Preview_Visual_Verified"] = "PASS"
    row["Status"] = "ready_to_send"
    row["Next_Action"] = "Send Touchpoint 1 (Template " + \
        {"mortgage": "A", "dscr": "B", "sba-loan": "C",
         "coast-fire": "D", "tdee-macro": "F"}.get(calc_key, "D") + ")"
    row["Notes"] = ("All 7 checks PASS. Live preview HTTP 200; "
                    "Playwright LOCAL-BUILD display check PASS "
                    "(1280px + 390px: brand shown, color applied, "
                    f"exact slug {CALC_MAP[calc_key]}.html in iframe, "
                    "hero output visible, visible #fqCustomCtaBtn with "
                    f"exact text "
                    f"'{CTA_TEXT_BY_CALC.get(calc_key, '')}', "
                    "0 pageerrors, no overflow).")
    log("  check 7b PASS: Playwright LOCAL-BUILD verified")
    return row, True, "ready"


def run_gate_test():
    """Dry-run (b): synthetic broken prospect -> HARD SKIP proof."""
    log("GATE-TEST: synthetic broken/unverified prospect")
    row = blank_row()
    row["Prospect_ID"] = f"RQ-{TODAY.replace('-', '')}-GATE-TEST"
    row["Date_Added"] = TODAY
    row["Niche"] = "Independent Mortgage Brokers"
    row["Calc_Key"] = "wrongcalc"          # invalid key, not in CALC_MAP
    row["Company_Brand"] = "Broken Test Co"
    row["Email"] = "gate-test@example.com"  # .example.com: never real
    row["Email_Verified_Source"] = "synthetic gate test (not a real site)"
    row["Website_URL"] = "https://broken-test-example.com"
    row["Brand_Hex"] = ""                  # blank hex
    row["Brand_Hex_Source"] = ""
    row["Brand_Hex_Verified"] = "FALSE"
    # Bad preview URL: nonexistent path on the live domain -> HTTP 404.
    row["Preview_URL"] = ("https://figurequick.com/no-such-page-404.html"
                          "?brand=Broken%20Test%20Co&calc=mortgage&color=")
    ok, failures = pre_send_gate(row)
    row["Preview_HTTP_200"] = "404"
    row["Preview_Visual_Verified"] = "FAIL"
    row["Status"] = "preview_failed"
    row["Notes"] = ("GATE-TEST SYNTHETIC — pre-send gate HARD SKIP: "
                    + "; ".join(failures) +
                    ". Playwright verification skipped — gate already "
                    "failed. 0 emails sent.")
    append_row(row)
    print()
    print("GATE-TEST RESULT")
    print(f"  Prospect_ID : {row['Prospect_ID']}")
    print(f"  Gate passed : {ok}")
    print(f"  Failures    : {len(failures)}")
    for f in failures:
        print(f"    - {f}")
    print(f"  Status      : {row['Status']}")
    print(f"  Row written : {CANDIDATES_CSV}")
    # CONV Phase 3 case 2 (in-memory only, no row written): a prospect
    # that passes checks 1-2 and whose preview URL is live HTTP 200,
    # but whose Preview_URL carries NO &cta_text — the gate must HARD
    # SKIP it, because #fqCustomCtaBtn cannot render without cta_text.
    row2 = blank_row()
    row2["Prospect_ID"] = f"RQ-{TODAY.replace('-', '')}-GATE-TEST-CTA"
    row2["Date_Added"] = TODAY
    row2["Niche"] = "Independent Mortgage Brokers"
    row2["Calc_Key"] = "mortgage"
    row2["Company_Brand"] = "No CTA Test Co"
    row2["Email"] = "gate-test-cta@example.com"
    row2["Website_URL"] = "https://figurequick.com"
    row2["Brand_Hex"] = "059669"
    row2["Brand_Hex_Verified"] = "TRUE"
    row2["Preview_URL"] = ("https://figurequick.com/white-label.html"
                           "?brand=No%20CTA%20Test%20Co&calc=mortgage"
                           "&color=059669")
    ok2, failures2 = pre_send_gate(row2)
    print()
    print("GATE-TEST CASE 2 — valid prospect, Preview_URL without &cta_text")
    print(f"  Gate passed : {ok2}")
    print(f"  Failures    : {len(failures2)}")
    for f in failures2:
        print(f"    - {f}")
    print("  Row written : none (in-memory case only)")
    print("  Emails sent : 0 (this worker never sends email)")
    case1_ok = (not ok and row["Status"] == "preview_failed")
    case2_ok = (not ok2 and any("cta_text" in f for f in failures2))
    return 0 if (case1_ok and case2_ok) else 1


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(
        description="FigureQuick prospect research worker (research only; "
                    "never sends email).")
    ap.add_argument("--tier", choices=["1", "2", "3", "all"], default="all",
                    help="niche tier to research (default: all)")
    ap.add_argument("--max", type=int, default=10,
                    help="max NEW ready_to_send rows to add (default 10; "
                         "daily quota is 10-15)")
    ap.add_argument("--seed", help="file with one domain per line "
                    "(used when DDG discovery is blocked)")
    ap.add_argument("--gate-test", action="store_true",
                    help="dry-run (b): prove the pre-send gate HARD SKIPs "
                         "a synthetic broken prospect")
    args = ap.parse_args()

    if args.gate_test:
        return run_gate_test()

    tiers = [1, 2, 3] if args.tier == "all" else [int(args.tier)]
    ready = count_ready_to_send()
    log(f"Pipeline ready_to_send count: {ready} (quota: add 10-15/day "
        f"while < 30)")
    if ready >= 30:
        log("Quota satisfied (>= 30 ready_to_send). Nothing to add.")
        return 0

    dedup_emails, dedup_domains = load_dedup_sets()
    log(f"Dedup loaded: {len(dedup_emails)} emails, "
        f"{len(dedup_domains)} domains "
        f"(tracker + master tracker + suppression)")

    candidates = []  # [(domain, niche, calc_key)]
    if args.seed:
        seeds = load_seed(args.seed)
        log(f"Seed file {args.seed}: {len(seeds)} domains "
            f"(domain[,niche],calc per line; bare domain = mortgage)")
        for c in seeds:
            candidates.append(c)
    log("Discovery: DuckDuckGo HTML search (primary, per spec)...")
    found = discover(tiers)
    log(f"Discovery yielded {len(found)} candidate domains")
    seen = {c[0] for c in candidates}
    for c in found:
        if c[0] not in seen:
            candidates.append(c)
            seen.add(c[0])
    if not candidates:
        print()
        print("NO CANDIDATES: DDG discovery returned 0 domains (verified "
              "Nov 30: html.duckduckgo.com answers HTTP 202 + homepage "
              "from this VM) and no --seed file was given.")
        print("Re-run with: --seed <file>  (one domain per line)")
        return 2

    added, failed, skipped = 0, 0, 0
    target = min(args.max, 30 - ready)
    # CONV Phase 3 daily mix: per-calc caps on ready_to_send ADDS
    # (a failed check consumes no quota). Calcs with no mix share
    # (rental-cash-flow, sip, profit-margin) cap at 0 and are only
    # reached by the spillover pass below.
    caps = mix_caps(target)
    added_per_calc = {c: 0 for c in DAILY_MIX_SHARES}
    log("CONV Phase 3 daily mix "
        f"(target {target} new ready_to_send): " +
        ", ".join(f"{c} {caps[c]} ({int(DAILY_MIX_SHARES[c] * 100)}%)"
                  for c in DAILY_MIX_SHARES))
    log(f"Processing up to {target} new ready_to_send rows "
        f"from {len(candidates)} candidates...")
    deferred = []  # mix-capped candidates, retried in the spillover pass
    mix_deferred = 0

    def process_one(domain, niche, calc_key):
        """Dedup pre-check + full Checks 1-7 + append. Mutates the
        run counters above; a ready row consumes one mix-cap seat."""
        nonlocal added, failed, skipped
        # Skip domains already fully known before spending fetches.
        if root_domain(domain) in dedup_domains:
            log(f"== {domain} — SKIP (domain already in dedup lists)")
            skipped += 1
            return
        row, is_ready, _why = process_domain(
            domain, niche, calc_key, dedup_emails, dedup_domains)
        row["Prospect_ID"] = next_prospect_id()
        append_row(row)
        dedup_emails.add((row.get("Email") or "").lower())
        dedup_domains.add(root_domain(domain))
        if is_ready:
            added += 1
            added_per_calc[calc_key] = \
                added_per_calc.get(calc_key, 0) + 1
        else:
            failed += 1

    # Pass 1: mix-capped — a calc that already filled its cap is
    # deferred, never processed, so one niche cannot flood the day.
    for domain, niche, calc_key in candidates:
        if added >= target:
            break
        if added_per_calc.get(calc_key, 0) >= caps.get(calc_key, 0):
            deferred.append((domain, niche, calc_key))
            mix_deferred += 1
            continue
        process_one(domain, niche, calc_key)
    # Pass 2 (spillover): a niche that could not fill its cap must not
    # stall the day — fill the remaining seats from deferred candidates
    # in original order, regardless of cap.
    spillover_done = 0
    if added < target and deferred:
        log(f"Spillover pass: {target - added} seat(s) unfilled by mix "
            f"caps; processing {len(deferred)} deferred candidate(s)...")
        for domain, niche, calc_key in deferred:
            if added >= target:
                break
            before = added + failed + skipped
            process_one(domain, niche, calc_key)
            if added + failed + skipped > before:
                spillover_done += 1
    print()
    print("RUN SUMMARY")
    print(f"  Candidates processed : {added + failed + skipped}")
    print(f"  ready_to_send added  : {added} -> {CANDIDATES_CSV}")
    print("  Mix added by calc    : " + ", ".join(
        f"{c} {added_per_calc.get(c, 0)}/{caps.get(c, 0)}"
        for c in DAILY_MIX_SHARES))
    print(f"  preview_failed rows  : {failed} (staged with reasons, "
          f"never sendable)")
    print(f"  skipped (dedup)      : {skipped}")
    print(f"  deferred by mix cap  : {mix_deferred} "
          f"({spillover_done} processed in spillover, "
          f"{len(deferred) - spillover_done} left unprocessed)")
    print(f"  Pipeline ready now   : {count_ready_to_send()}")
    print("  Emails sent          : 0 (this worker never sends email)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
