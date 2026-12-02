#!/usr/bin/env python3
"""FigureQuick outreach automation — shared helpers (reply monitor + fulfillment).

COPY LOCK (Jacob, Nov 30, 2026) — PERMANENT:
  * Templates A–L are the ONLY authorized copy. This module contains NO
    inline email-template strings and never parses the kit markdown for
    templates. Every template is loaded by ID from
    outreach/templates.json (keys A–L, exact subject + body; file is
    chmod 444, SHA-256 recorded by the lock). If templates.json is missing
    or unparsable, template loading FAILS LOUDLY and no email can be built.
  * Every outbound email runs through the shared pre-send validator
    outreach/copy_guard.py BEFORE any send: send paths call
    copy_guard.validate_send(...) (see send_templated_email). If the module
    is missing, lacks validate_send, or the call reports failure, the send
    is HARD BLOCKED (BlockedSendError) — never worked around by inlining
    copy or by sending unvalidated text.
  * Custom technical questions from prospects are NEVER answered by
    improvisation: the reply monitor saves a draft of locked Template I
    (only if it validates fully) under 2-Warm-Replies and alerts Jacob.

SENDER + RECEIVER RULES (Jacob, Nov 30, 2026) — PERMANENT:
  * SEND SIDE: every email the system sends (Templates I, J, K, L and any
    other outreach-system send) MUST go FROM contact@figurequick.com.
    Every +send / +reply / +draft call passes --from contact@figurequick.com.
    Never send from the Gmail account default (pro.flowify@gmail.com).
    Before any send, verify_send_as() confirms the contact@figurequick.com
    send-as alias exists and is accepted; if it cannot be verified, the
    send is BLOCKED (fail loudly, log the exact reason, send nothing).
  * RECEIVE SIDE: the workflow scopes ALL Gmail polling to mail addressed
    TO contact@figurequick.com. Triage queries include
    to:contact@figurequick.com and every candidate message is re-checked
    on its To header. Never read, label, classify, or act on mail
    addressed to pro.flowify@gmail.com or any other address.
  * No live sends in --dry-run (the default). --live performs the actions.
  * Never store a full license key anywhere — License_Key_Last4 only.
"""
import csv
import importlib
import json
import os
import re
import subprocess
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timedelta

# ---------------------------------------------------------------- constants
GWS = "/opt/hatch/bin/hatch_gws_cli"
FROM_ADDRESS = "contact@figurequick.com"          # ONLY permitted sender
DEFAULT_ACCOUNT = "pro.flowify@gmail.com"         # NEVER send from / act on
OUTREACH_DIR = "/home/hatch/workspace/feepilot-calcvault/outreach"
TEMPLATES_JSON = OUTREACH_DIR + "/templates.json"
TRACKER_CSV = OUTREACH_DIR + "/prospect-tracker.csv"
SUPPRESSION_CSV = OUTREACH_DIR + "/suppression.csv"
CONVERTED_CSV = OUTREACH_DIR + "/converted-customers.csv"
SCHEDULED_JSON = OUTREACH_DIR + "/scheduled-fulfillment.json"
MONITOR_STATE = OUTREACH_DIR + "/monitor-state.json"
FULFILLMENT_STATE = OUTREACH_DIR + "/fulfillment-state.json"
PORTAL_URL = "https://pay.figurequick.com/p/login/6oU7sK1ve5xUfHC4WUfYY00"
SITE_DEFAULT_HEX = "2563EB"  # FigureQuick site default accent (NOT a brand guess)

if OUTREACH_DIR not in sys.path:
    sys.path.insert(0, OUTREACH_DIR)

LABELS = {
    "hub": "FigureQuick Outreach",
    "sent": "FigureQuick Outreach/1-Sent",
    "warm": "FigureQuick Outreach/2-Warm-Replies",
    "followup": "FigureQuick Outreach/3-Follow-Up-Due",
    "converted": "FigureQuick Outreach/4-Converted-Clients",
    "free": "FigureQuick Outreach/5-Free-Embed-Backlinks",
    "bounced": "FigureQuick Outreach/6-Bounced-OptOut",
}

# calc key -> (file slug, page title, template calc name)
CALC_MAP = {
    "mortgage": ("mortgage-calculator", "Mortgage Calculator",
                 "PITI + PMI & HOA mortgage calculator"),
    "dscr": ("dscr-calculator", "DSCR Calculator", "DSCR calculator"),
    "sba-loan": ("sba-loan-calculator", "SBA 7(a) Loan Calculator",
                 "SBA 7(a) loan calculator"),
    "brrrr": ("brrrr-calculator", "BRRRR Calculator", "BRRRR calculator"),
    "rental-cash-flow": ("rental-cash-flow-calculator",
                         "Rental Cash Flow Calculator",
                         "Rental Cash Flow calculator"),
    "profit-margin": ("profit-margin-calculator", "Profit Margin Calculator",
                      "Profit Margin calculator"),
    "sip": ("sip-calculator", "SIP Calculator", "SIP calculator"),
    "coast-fire": ("coast-fire-calculator", "Coast FIRE Calculator",
                   "Coast FIRE calculator"),
    "tdee-macro": ("tdee-macro-calculator", "TDEE & Macro Calculator",
                   "TDEE & Macro calculator"),
}

SUPPRESSION_HEADER = ["Email", "Domain", "Company_Brand", "Reason",
                      "Date_Added", "Source"]
CONVERTED_HEADER = [
    "Customer_ID", "Conversion_Date", "Contact_Full_Name", "Company_Brand",
    "Email", "Website_URL", "Plan_Tier", "Billing_Interval", "Amount_USD",
    "MRR_Equivalent", "Stripe_Customer_ID", "Stripe_Sub_ID",
    "License_Key_Last4", "Calculators_Requested", "Brand_Hex",
    "CMS_Platform", "Onboarding_Email_Sent_Date", "Embed_Live_URL",
    "Day3_Checkin_Date", "Receipt_Portal_Confirmed", "Acquisition_Source",
    "Gmail_Thread_Link", "Notes",
]

# Preview-bearing templates (A–H): the copy guard additionally requires
# Brand_Hex_Verified == TRUE and Preview_Visual_Verified == PASS for these.
PREVIEW_TEMPLATES = set("ABCDEFGH")


class BlockedSendError(Exception):
    """Raised when a send/draft is refused by a hard gate (copy lock,
    From-address rule, or send-as verification). Fail loudly, send nothing."""


def log(msg, dry_run=True):
    tag = "DRY-RUN" if dry_run else "LIVE"
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{ts}] [{tag}] {msg}", flush=True)


def today_str():
    return datetime.now().strftime("%Y-%m-%d")


def domain_of(email_or_url):
    """Root domain of an email address or URL, lowercased, no www."""
    s = (email_or_url or "").strip().lower()
    if "@" in s and "://" not in s:
        s = s.split("@", 1)[1]
    s = re.sub(r"^https?://", "", s).split("/")[0].split("?")[0]
    s = s.split(":")[0]
    if s.startswith("www."):
        s = s[4:]
    return s


# ------------------------------------------------- locked template loading
# There is NO local template loader/renderer in this module on purpose:
# Templates A–L live ONLY in outreach/templates.json and are loaded, hashed,
# rendered, and gated exclusively by the shared validator
# outreach/copy_guard.py (copy_guard.validate_send). Any direct read of
# templates.json from a sender would bypass the SHA-256 lock, so senders
# must go through prepare_templated_email() below.


def validate_send_via_guard(template_id, variables, prospect=None,
                            dry_run=True):
    """Call the shared pre-send validator outreach/copy_guard.py.
    CONFIRMED interface (module landed Nov 30, 2026; 23 unit tests pass):
        copy_guard.validate_send(template_id, variables, prospect=None)
            -> (subject, body); raises CopyGuardError on ANY failure.
    The validator checks: templates.json SHA-256 matches LOCKED_SHA256
    (5dbfd4d4bc27f54420a267922c8c742de1ad9bf84bf48e10ff6ee8e7e3fa41a1);
    0 unresolved {{...}} tokens; every substituted variable present and
    non-empty; and for preview-bearing templates (A–H) the prospect row
    must have Brand_Hex_Verified == TRUE and Preview_Visual_Verified == PASS.
    Any failure (missing module, missing function, signature mismatch, or
    CopyGuardError) -> BlockedSendError: HARD BLOCK, never worked around."""
    try:
        guard = importlib.import_module("copy_guard")
    except ImportError as e:
        raise BlockedSendError(
            f"COPY-GUARD UNAVAILABLE: outreach/copy_guard.py cannot be "
            f"imported ({e}). Template {template_id} send HARD BLOCKED — "
            f"no email may go out until the shared validator is present.")
    fn = getattr(guard, "validate_send", None)
    if not callable(fn):
        raise BlockedSendError(
            f"COPY-GUARD INCOMPLETE: copy_guard.py has no callable "
            f"validate_send(...). Template {template_id} send HARD BLOCKED.")
    try:
        subject, body = fn(template_id, variables, prospect)
    except BlockedSendError:
        raise
    except Exception as e:  # noqa: BLE001 - any validator failure = hard block
        raise BlockedSendError(
            f"COPY-GUARD REJECTED template {template_id}: "
            f"{type(e).__name__}: {e}")
    log(f"COPY-GUARD PASS: template {template_id} validated "
        f"(sha/token/vars{' + hex/preview gate' if template_id in PREVIEW_TEMPLATES else ''}).",
        dry_run=dry_run)
    return subject, body


def prepare_templated_email(template_id, variables, prospect=None,
                            dry_run=True):
    """Render one locked template by ID through the copy guard.
    Returns (subject, body). Sends NOTHING — the single choke point every
    outbound email must pass through before send_email()."""
    return validate_send_via_guard(template_id, variables, prospect,
                                   dry_run=dry_run)


def send_templated_email(template_id, variables, to, message_id=None,
                         draft=False, dry_run=True, prospect=None):
    """The ONLY send path: locked template -> copy guard -> From
    enforcement (send_email). Raises BlockedSendError on any gate failure."""
    subject, body = prepare_templated_email(template_id, variables, prospect,
                                            dry_run=dry_run)
    return send_email(to, subject, body, dry_run=dry_run,
                      message_id=message_id, draft=draft)


# ------------------------------------------------------------ embed snippets
def free_embed_snippet(calc_key, hex6):
    """Free (attribution) iframe, as generated on calculator pages:
    ?embed=1&accent=<hex>, no wl key — 'Powered by FigureQuick' shows."""
    slug, title, _ = CALC_MAP.get(calc_key, CALC_MAP["mortgage"])
    return (f'<iframe src="https://figurequick.com/{slug}.html'
            f'?embed=1&accent={hex6}" width="100%" height="600" '
            f'style="border:0" title="{title} — FigureQuick" '
            f'loading="lazy"></iframe>')


def unbranded_embed_snippet(calc_key, hex6, key="YOUR-LICENSE-KEY"):
    """Paid white-label iframe, as generated by white-label.html customizer."""
    slug, _, _ = CALC_MAP.get(calc_key, CALC_MAP["mortgage"])
    return (f'<iframe src="https://figurequick.com/{slug}.html'
            f'?embed=1&wl={key}&accent={hex6}" width="100%" height="680" '
            f'style="border:1px solid #243252;border-radius:14px;" '
            f'loading="lazy"></iframe>')


# ------------------------------------------------- brand hex (Check 4)
def _luminance(hex6):
    def chan(c):
        c = c / 255.0
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (int(hex6[i:i + 2], 16) for i in (0, 2, 4))
    return 0.2126 * chan(r) + 0.7152 * chan(g) + 0.0722 * chan(b)


def _contrast_on_white(hex6):
    return 1.05 / (_luminance(hex6) + 0.05)


def _reject_hex(hex6):
    h = hex6.upper()
    if h in ("FFFFFF", "000000", "0000EE"):
        return f"rejected {h} (white/black/browser-default)"
    if _luminance(h) > 0.85:
        return f"rejected {h} (near-white, luminance > 0.85)"
    return None


def _darken_until_legible(hex6):
    """Darken slightly until WCAG contrast vs white >= 3:1, else give up."""
    r, g, b = (int(hex6[i:i + 2], 16) for i in (0, 2, 4))
    for _ in range(12):
        h = f"{r:02X}{g:02X}{b:02X}"
        if _contrast_on_white(h) >= 3.0:
            return h, (h != hex6.upper())
        r, g, b = (max(0, int(c * 0.85)) for c in (r, g, b))
    return None, False


def _validate_candidate(hex6):
    """Returns (hex, darkened_bool) or (None, reason)."""
    h = hex6.upper()
    reason = _reject_hex(h)
    if reason:
        return None, reason
    fixed, darkened = _darken_until_legible(h)
    if fixed is None:
        return None, f"rejected {h} (cannot reach 3:1 contrast on white)"
    return fixed, darkened


def fetch_url(url, timeout=20):
    req = urllib.request.Request(
        url, headers={"User-Agent": "Mozilla/5.0 (FigureQuick outreach verifier)"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.status, resp.read().decode("utf-8", "replace"), resp.headers


def extract_brand_hex(url):
    """Check 4: accurate per-prospect brand color from the live website.
    Priority: primary CTA button bg -> header/navbar accent -> logo/SVG fill
    -> <meta theme-color> -> CSS vars (--primary/--brand/--accent).
    Returns (hex6_or_None, source_or_reason). Never guesses."""
    try:
        status, html, _ = fetch_url(url)
    except Exception as e:  # noqa: BLE001 - report plainly, never fabricate
        return None, f"fetch failed for {url}: {type(e).__name__}: {e}"
    if status != 200:
        return None, f"fetch returned HTTP {status} for {url}"

    def first(pattern, source):
        m = re.search(pattern, html, re.IGNORECASE | re.DOTALL)
        if not m:
            return None
        fixed, reason = _validate_candidate(m.group(1))
        if fixed is None:
            return ("REJECTED", f"{source}: candidate #{m.group(1)} {reason}")
        return (fixed, source + (" (darkened for 3:1 legibility)"
                                 if reason else ""))

    c = first(r'<(?:button|a)[^>]*(?:class|id)="[^"]*(?:btn|cta|button)[^"]*"'
              r'[^>]*style="[^"]*background(?:-color)?:\s*#([0-9a-fA-F]{6})',
              "Live site primary CTA button")
    if c:
        return c if c[0] != "REJECTED" else (None, c[1])
    c = first(r'<(?:header|nav)[^>]*style="[^"]*background(?:-color)?:\s*'
              r'#([0-9a-fA-F]{6})', "Live site header/navbar accent")
    if c:
        return c if c[0] != "REJECTED" else (None, c[1])
    c = first(r'<svg[^>]*fill="#([0-9a-fA-F]{6})"',
              "Live site logo/SVG fill")
    if c:
        return c if c[0] != "REJECTED" else (None, c[1])
    c = first(r'<meta[^>]*name="theme-color"[^>]*content="#([0-9a-fA-F]{6})"',
              "Live site <meta theme-color>")
    if c:
        return c if c[0] != "REJECTED" else (None, c[1])
    for var in ("--primary", "--brand", "--accent"):
        c = first(re.escape(var) + r'\s*:\s*#([0-9a-fA-F]{6})',
                  f"Live site CSS variable {var}")
        if c:
            return c if c[0] != "REJECTED" else (None, c[1])
    return None, "no usable brand accent found on live site (all candidates rejected or absent)"


def detect_cms(html, url=""):
    """Check 5: CMS detection from page markup / URL."""
    h = html or ""
    if re.search(r"wp-content|wp-includes|generator[^>]*WordPress", h, re.I):
        return "WordPress"
    if re.search(r"squarespace", h, re.I):
        return "Squarespace"
    if re.search(r"wix\.com|_wix|wix-static", h, re.I):
        return "Wix"
    if re.search(r"webflow|w-webflow", h, re.I):
        return "Webflow"
    if re.search(r"shopify|cdn\.shopify", h, re.I):
        return "Shopify"
    return "Custom"


def extract_brand_and_cms(url):
    """Combined Check 4 + Check 5 for one prospect website.
    Returns dict with hex/source/cms (hex None + reason when unverifiable)."""
    try:
        status, html, _ = fetch_url(url)
    except Exception as e:  # noqa: BLE001
        return {"hex": None, "hex_source": f"fetch failed: {e}",
                "cms": "Unknown", "fetch_ok": False}
    if status != 200:
        return {"hex": None, "hex_source": f"HTTP {status}",
                "cms": "Unknown", "fetch_ok": False}
    hex6, source = extract_brand_hex(url)
    return {"hex": hex6, "hex_source": source,
            "cms": detect_cms(html, url), "fetch_ok": True}


# ------------------------------------------------------------ Gmail CLI
def run_gws(args, timeout=120):
    """Run a hatch_gws_cli gmail command. Returns (rc, stdout, stderr)."""
    proc = subprocess.run([GWS, "gmail"] + args, capture_output=True,
                          text=True, timeout=timeout)
    return proc.returncode, proc.stdout, proc.stderr


def list_labels():
    """Resolve Gmail labels by name. Returns {name: id}. Empty on failure."""
    rc, out, err = run_gws(["users", "labels", "list",
                            "--params", '{"userId":"me"}', "--format", "json"])
    if rc != 0:
        print(f"[WARN] labels list failed (rc={rc}): {err.strip()[:300]}",
              file=sys.stderr)
        return {}
    try:
        data = json.loads(out)
    except json.JSONDecodeError:
        return {}
    return {l.get("name"): l.get("id") for l in data.get("labels", [])
            if l.get("name") and l.get("id")}


def verify_send_as(dry_run=True):
    """Confirm the contact@figurequick.com send-as alias exists and is
    accepted. Returns (ok, detail). In dry-run the check is LOGGED, not run
    (the synthetic-test path must stay offline; the live run verifies)."""
    if dry_run:
        log("Would verify send-as alias contact@figurequick.com via "
            "`users settings sendAs list` before any send.", dry_run=True)
        return True, "dry-run: alias check deferred to live run"
    rc, out, err = run_gws(["users", "settings", "sendAs", "list",
                            "--params", '{"userId":"me"}',
                            "--format", "json"])
    if rc != 0:
        return False, f"sendAs list failed (rc={rc}): {err.strip()[:300]}"
    try:
        entries = json.loads(out).get("sendAs", [])
    except json.JSONDecodeError:
        return False, "sendAs list returned unparsable JSON"
    for entry in entries:
        if entry.get("sendAsEmail", "").lower() == FROM_ADDRESS:
            status = entry.get("verificationStatus", "")
            if status == "accepted":
                return True, f"alias {FROM_ADDRESS} verified (accepted)"
            return False, (f"alias {FROM_ADDRESS} present but "
                           f"verificationStatus={status!r} (not 'accepted')")
    return False, (f"alias {FROM_ADDRESS} NOT FOUND in sendAs list — "
                   f"sends are BLOCKED until Jacob adds/verifies it")


def _assert_from():
    if FROM_ADDRESS != "contact@figurequick.com":
        raise BlockedSendError(
            f"From-address rule violated: FROM_ADDRESS={FROM_ADDRESS!r} "
            f"is not contact@figurequick.com — refusing to build any send.")


def send_email(to, subject, body, dry_run=True, message_id=None, draft=False):
    """Send (or draft) one email, ALWAYS --from contact@figurequick.com.
    If message_id is given, replies in-thread via +reply; else +send.
    In dry-run: logs the full From/To/Subject and returns a would-send dict.
    In live: verifies the send-as alias first; FAILS LOUDLY (BlockedSendError)
    if the alias cannot be verified — sends nothing.
    NOTE: callers must route through send_templated_email() so the copy
    guard runs first; this is the low-level transport only."""
    _assert_from()
    action = "DRAFT" if draft else "SEND"
    if dry_run:
        log(f"[{action}] From: {FROM_ADDRESS} | To: {to} | "
            f"Subject: {subject} | "
            f"{'in-thread reply to ' + message_id if message_id else 'new message'} "
            f"| body {len(body)} chars — NOT sent (dry-run).", dry_run=True)
        return {"would_send": True, "from": FROM_ADDRESS, "to": to,
                "subject": subject, "draft": draft,
                "message_id": message_id}
    ok, detail = verify_send_as(dry_run=False)
    if not ok:
        raise BlockedSendError(
            f"BLOCKED SEND to {to} ({subject!r}): send-as alias check "
            f"failed — {detail}. Nothing was sent.")
    if message_id:
        cmd = ["+reply", "--message-id", message_id, "--body", body,
               "--from", FROM_ADDRESS]
        if draft:
            cmd.append("--draft")
    else:
        cmd = ["+send", "--to", to, "--subject", subject, "--body", body,
               "--from", FROM_ADDRESS]
        if draft:
            cmd.append("--draft")
    rc, out, err = run_gws(cmd)
    if rc != 0:
        raise RuntimeError(f"Gmail {action.lower()} failed (rc={rc}): "
                           f"{err.strip()[:500]}")
    log(f"[{action}] From: {FROM_ADDRESS} | To: {to} | Subject: {subject} "
        f"| Gmail response: {out.strip()[:200]}", dry_run=False)
    return {"sent": True, "from": FROM_ADDRESS, "to": to,
            "subject": subject, "draft": draft, "response": out}


def modify_labels(message_id, add_ids, remove_ids, dry_run=True):
    """Apply/remove Gmail label IDs on one message. Missing/empty lists are
    skipped (logged), never fatal."""
    add_ids = [i for i in (add_ids or []) if i]
    remove_ids = [i for i in (remove_ids or []) if i]
    if not add_ids and not remove_ids:
        log(f"Label modify skipped for {message_id}: no label IDs resolved.",
            dry_run=dry_run)
        return {"skipped": True, "message_id": message_id}
    if dry_run:
        log(f"[LABEL] message {message_id}: would add {add_ids}, "
            f"remove {remove_ids} — NOT applied (dry-run).", dry_run=True)
        return {"would_modify": True, "message_id": message_id,
                "add": add_ids, "remove": remove_ids}
    params = json.dumps({"userId": "me", "id": message_id})
    body = json.dumps({"addLabelIds": add_ids, "removeLabelIds": remove_ids})
    rc, out, err = run_gws(["users", "messages", "modify",
                            "--params", params, "--json", body])
    if rc != 0:
        raise RuntimeError(f"Label modify failed for {message_id} "
                           f"(rc={rc}): {err.strip()[:300]}")
    log(f"[LABEL] message {message_id}: added {add_ids}, removed "
        f"{remove_ids}.", dry_run=False)
    return {"modified": True, "message_id": message_id,
            "add": add_ids, "remove": remove_ids}


# ------------------------------------------------------------ CSV helpers
def _col(row, *names):
    for n in names:
        v = row.get(n)
        if v is not None and str(v).strip() != "":
            return v
    return ""


def read_tracker():
    """Read the local tracker mirror, preserving leading '#' comment lines.
    Returns (comment_lines, header, rows[list of dict])."""
    comments, header, rows = [], None, []
    with open(TRACKER_CSV, newline="", encoding="utf-8") as f:
        lines = f.readlines()
    body = []
    for line in lines:
        if line.startswith("#") and header is None:
            comments.append(line.rstrip("\n"))
        else:
            body.append(line)
    reader = csv.DictReader(body)
    header = reader.fieldnames or []
    rows = [r for r in reader if any((v or "").strip() for v in r.values())]
    return comments, header, rows


def write_tracker(comments, header, rows):
    """Write the tracker back, preserving the leading comment lines."""
    with open(TRACKER_CSV, "w", newline="", encoding="utf-8") as f:
        for c in comments:
            f.write(c + "\n")
        w = csv.DictWriter(f, fieldnames=header)
        w.writeheader()
        w.writerows(rows)


def find_tracker_row(rows, email=None, domain=None):
    """Match a tracker row by exact email first, then by website domain."""
    if email:
        for r in rows:
            if _col(r, "Email", "Contact_Email").strip().lower() == email.lower():
                return r
    if domain:
        for r in rows:
            if domain_of(_col(r, "Website_URL", "Website")) == domain.lower():
                return r
    return None


def tracker_identity(row):
    """Normalize one tracker row to the fields the scripts need (works with
    both the 28-column CRM schema and the older 11-column mirror)."""
    if not row:
        return {}
    brand = _col(row, "Company_Brand", "Prospect_Name")
    first = _col(row, "Contact_First_Name")
    if not first and brand:
        first = brand.split()[0]
    hexv = _col(row, "Brand_Hex_Verified").strip().lower() == "true"
    return {
        "name": first or "there",
        "full_name": _col(row, "Contact_Full_Name", "Prospect_Name"),
        "brand": brand,
        "calc_key": _col(row, "Calc_Key") or "mortgage",
        "website": _col(row, "Website_URL", "Website"),
        "email": _col(row, "Email", "Contact_Email"),
        "hex": _col(row, "Brand_Hex"),
        "hex_verified": hexv,
        "hex_source": _col(row, "Brand_Hex_Source"),
        "cms": _col(row, "CMS_Platform"),
        "preview_url": _col(row, "Preview_URL"),
        "preview_http": _col(row, "Preview_HTTP_200"),
        "preview_visual": _col(row, "Preview_Visual_Verified"),
        "status": _col(row, "Status"),
    }


def read_suppression():
    if not os.path.exists(SUPPRESSION_CSV):
        return []
    with open(SUPPRESSION_CSV, newline="", encoding="utf-8") as f:
        return [r for r in csv.DictReader(f)
                if any((v or "").strip() for v in r.values())]


def append_suppression(email, domain, brand, reason, source, dry_run=True):
    """Append one suppression row (deduped by email). Dry-run logs only."""
    existing = read_suppression()
    if any((r.get("Email") or "").lower() == email.lower()
           for r in existing):
        log(f"Suppression: {email} already present — no duplicate row.",
            dry_run=dry_run)
        return {"duplicate": True, "email": email}
    row = {"Email": email, "Domain": domain, "Company_Brand": brand,
           "Reason": reason, "Date_Added": today_str(), "Source": source}
    if dry_run:
        log(f"[SUPPRESSION] would append: {row} — NOT written (dry-run).",
            dry_run=True)
        return {"would_append": True, "row": row}
    new_file = not os.path.exists(SUPPRESSION_CSV)
    with open(SUPPRESSION_CSV, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=SUPPRESSION_HEADER)
        if new_file:
            w.writeheader()
        w.writerow(row)
    log(f"[SUPPRESSION] appended {email} ({reason}).", dry_run=False)
    return {"appended": True, "row": row}
