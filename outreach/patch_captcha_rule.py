#!/usr/bin/env python3
"""One-off patch (Nov 30, 2026): captcha-wall permanent-skip rule (Jacob).
- Detects captcha/challenge walls in fetch_site; process_domain records the
  domain in outreach/research-skip-list.csv and never retries it.
- load_dedup_sets() now also loads the skip list, and fixes the tracker CSV
  column names (Email / Website_URL — the old Contact_Email / Website
  matched nothing, so Wave 1 + Batch 7-8 prospects were not deduped).
Re-run safe: asserts each anchor exists exactly once before replacing.
"""
import sys

P = "/home/hatch/workspace/feepilot-calcvault/outreach/research_prospects.py"
src = open(P, encoding="utf-8").read()

def rep(old, new, label):
    global src
    assert src.count(old) == 1, f"{label}: anchor found {src.count(old)}x"
    src = src.replace(old, new)
    print("patched:", label)

rep(
"""  * A prospect reaches Status=ready_to_send ONLY if ALL 7 checks pass.
    Any failure -> Preview_Visual_Verified=FAIL, Status=preview_failed,
    exact reason in Notes, and the row is never sendable.
""",
"""  * A prospect reaches Status=ready_to_send ONLY if ALL 7 checks pass.
    Any failure -> Preview_Visual_Verified=FAIL, Status=preview_failed,
    exact reason in Notes, and the row is never sendable.
  * CAPTCHA WALL = PERMANENT SKIP, NEVER RETRY (Jacob, Nov 30, 2026). A site
    behind a captcha/challenge wall (Sucuri, Cloudflare, etc.) is dropped
    forever: the domain is recorded in outreach/research-skip-list.csv and
    never re-attempted by any future run. Find ANOTHER prospect that can be
    verified with ALL data (verified email, brand color, CMS, working
    preview). Never guess any of it, and never retry the blocked site
    without Jacob's explicit approval.
""", "docstring rule")

rep(
"""CANDIDATES_CSV = os.path.join(
    OUTREACH_DIR, "research-candidates-2026-11-30.csv")""",
"""CANDIDATES_CSV = os.path.join(
    OUTREACH_DIR, "research-candidates-2026-11-30.csv")
SKIP_LIST_CSV = os.path.join(OUTREACH_DIR, "research-skip-list.csv")
SKIP_COLUMNS = ["Domain", "Date_Skipped", "Reason", "Source"]""",
"skip-list constants")

rep(
"""def fetch_site(domain):
    \"\"\"Homepage + contact/about pages. Returns dict of url->html.\"\"\"
    pages = {}
    for path in ("", "/contact", "/contact-us", "/about", "/about-us"):
        url = f"https://{domain}{path}"
        status, html, final = http_get(url, timeout=20)
        if status == 200 and html:
            pages[final] = html
        elif path == "" and status in (301, 302, 308):
            pass  # requests follows redirects; handled above
        if path == "" and status is None:
            # try plain http as a last resort
            status, html, final = http_get(f"http://{domain}", timeout=20)
            if status == 200 and html:
                pages[final] = html
    return pages""",
"""# ---------------------------------------------------------------- captcha wall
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
    \"\"\"True when the fetch returned a challenge/captcha wall, not the site.
    A real page that merely CONTAINS a captcha widget (e.g. a contact form)
    is NOT a wall: the wall is a challenge page served instead of content
    (HTTP 202/403/503, or a tiny challenge document).\"\"\"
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
    \"\"\"Permanently record a skipped domain (captcha wall). Never retried.\"\"\"
    ensure_skip_list()
    with open(SKIP_LIST_CSV, "a", newline="", encoding="utf-8") as f:
        csv.writer(f).writerow([root_domain(domain), TODAY, reason,
                                "research_prospects.py"])
    log(f"  recorded permanent skip: {root_domain(domain)} ({reason})")


def fetch_site(domain):
    \"\"\"Homepage + contact/about pages.
    Returns (pages dict of url->html, captcha_wall: bool). A captcha wall
    on the homepage means the whole site is unverifiable: pages is empty
    and captcha_wall is True (permanent skip, never retry).\"\"\"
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
    return pages, False""",
"captcha helpers + fetch_site")

rep(
"""    Sources: outreach/prospect-tracker.csv (Wave 1 staged + placeholders),
    the 224-row master outreach-tracker.csv (Batches 1-8, if present),
    outreach/suppression.csv (Tab 3 mirror), and today's candidates file
    (so a re-run never stages the same prospect twice).\"\"\"
    ensure_suppression_file()
    emails, domains = set(), set()
    for path, email_col, site_col in (
            (TRACKER_CSV, "Contact_Email", "Website"),
            (MASTER_TRACKER_CSV, "Email", "Website"),
            (SUPPRESSION_CSV, "Email", "Domain"),
            (CANDIDATES_CSV, "Email", "Website_URL")):""",
"""    Sources: outreach/prospect-tracker.csv (Wave 1 staged + placeholders),
    the 224-row master outreach-tracker.csv (Batches 1-8, if present),
    outreach/suppression.csv (Tab 3 mirror), today's candidates file
    (so a re-run never stages the same prospect twice), and
    outreach/research-skip-list.csv (captcha-wall permanent skips, Jacob
    Nov 30 — never re-attempted).\"\"\"
    ensure_suppression_file()
    ensure_skip_list()
    emails, domains = set(), set()
    for path, email_col, site_col in (
            (TRACKER_CSV, "Email", "Website_URL"),
            (MASTER_TRACKER_CSV, "Email", "Website"),
            (SUPPRESSION_CSV, "Email", "Domain"),
            (CANDIDATES_CSV, "Email", "Website_URL"),
            (SKIP_LIST_CSV, "Email", "Domain")):""",
"dedup sets (skip list + fixed tracker columns)")

rep(
"""    pages = fetch_site(domain)
    if not pages:""",
"""    pages, captcha_wall = fetch_site(domain)
    if captcha_wall:
        row["Status"] = "preview_failed"
        row["Notes"] = ("CAPTCHA WALL — site behind a captcha/challenge "
                        "wall (e.g. Sucuri/Cloudflare). PERMANENT SKIP per "
                        "Jacob Nov 30: never retry; find another prospect.")
        record_skip(domain, "captcha-wall")
        log("  FAIL: captcha wall — permanent skip, no retry")
        return row, False, "captcha-wall"
    if not pages:""",
"process_domain captcha branch")

open(P, "w", encoding="utf-8").write(src)
print("OK — all 5 patches applied")
