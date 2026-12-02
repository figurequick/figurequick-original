#!/usr/bin/env python3
"""FigureQuick Job 2 — Paced Sender (Touchpoint 1 + follow-ups G/H).

COPY LOCK (Jacob, Nov 30, 2026) — PERMANENT:
  * Templates A–L are the ONLY authorized copy. This script contains NO
    inline email-template strings and never parses the kit markdown.
    Every email renders through outreach/copy_guard.validate_send
    (via fq_outreach_common.send_templated_email) from
    outreach/templates.json (chmod 444, SHA-256 locked). Any guard failure
    HARD BLOCKS the send — never worked around.
  * Every send goes FROM contact@figurequick.com (--from on every +send;
    the send-as alias is verified before any live send). Never from the
    Gmail account default (pro.flowify@gmail.com).

SELECTION (per the Nov 30 Phase 5 spec):
  * Touchpoint 1: Status == ready_to_send, Touch_1_Date empty, max 10/day.
  * Template G: Status == sent, Touch_1_Date + 4 days reached, no reply.
  * Template H: Status == sent, Touch_1_Date + 9 days reached, no reply.
  * Template E (FatFIRE / No-Pitch) prospects NEVER get G or H.
  * Stagger 2–5 min between live sends.

HARD GATE (any failure = HARD SKIP: Status=preview_failed, reason in Notes,
row is never sendable):
  1. Email + domain not in suppression.csv.
  2. Not a Template E prospect on touchpoints G/H.
  3. Brand_Hex valid + Brand_Hex_Verified == TRUE.
  4. Preview_HTTP_200 == 200 + Preview_Visual_Verified == PASS.
  5. 0 replies in Gmail (+triage from:<email> to:contact@figurequick.com).
     An UNVERIFIABLE reply check (triage failure / rate limit) also blocks.

TEMPLATE BY CALC_KEY: mortgage->A, dscr->B, sba-loan->C, tdee-macro->F,
coast-fire->D (E if FatFIRE), brrrr/rental-cash-flow/sip/profit-margin->D.
ORIGINAL_SUBJECT (for G/H) is reconstructed deterministically by rendering
the prospect's Touchpoint-1 template subject through the copy guard.

ON SEND (live only): CSV row + matching Sheet row (sheet row = CSV index + 2)
updated — Status=sent, touch date, Next_Action_Date, Gmail_Thread_Link;
label "FigureQuick Outreach/1-Sent" applied to the sent message.

MODES: --dry-run is the DEFAULT (no sends, no CSV/Sheet writes, no labels).
--live performs the sends. --synthetic-test runs the full gate + render path
on in-memory fake rows (no tracker writes, no sends) and exits 0 only if
every case behaves as specified.
Logs every run to outreach/send-log-YYYY-MM-DD.md.
"""
import csv
import json
import os
import random
import re
import subprocess
import sys
import time
import urllib.parse
from datetime import date, datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fq_outreach_common as C  # noqa: E402
import copy_guard  # noqa: E402

# ---------------------------------------------------------------- constants
OUTREACH_DIR = C.OUTREACH_DIR
TRACKER_CSV = C.TRACKER_CSV
SUPPRESSION_CSV = C.SUPPRESSION_CSV
SHEET_ID = "1vM-Ik3RCKeu_TquOaLjKBhhqipHbNMrLrzWaitGxDZA"
SHEET_TAB = "1_Prospects_Pipeline"
GWS = C.GWS
FROM_ADDRESS = C.FROM_ADDRESS
MAX_NEW_PER_DAY = 10
STAGGER_SECONDS = (120, 300)  # 2–5 min between live sends

TEMPLATE_BY_CALC = {
    "mortgage": "A", "dscr": "B", "sba-loan": "C", "tdee-macro": "F",
    "coast-fire": "D", "brrrr": "D", "rental-cash-flow": "D",
    "sip": "D", "profit-margin": "D",
}

# Niche CTA text for preview URLs — CONV Phase 3 mapping. ENABLED by
# CONV Phase 3 (2026-11-30): Phase 1 (CTA button) is deployed, so the
# sender appends &cta_text to the verified preview URL on every send.
CTA_TEXT_ENABLED = True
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


class HardSkip(Exception):
    """A prospect failed the hard gate. Message is the reason for Notes."""


# ---------------------------------------------------------------- helpers
def today():
    return date.today()


def parse_day(s):
    try:
        return datetime.strptime((s or "").strip(), "%Y-%m-%d").date()
    except ValueError:
        return None


def is_template_e(row):
    """FatFIRE / No-Pitch prospect: brand or email mentions fatfire, or the
    Notes record Template E / one-touch."""
    brand = (row.get("Company_Brand") or "").lower()
    email = (row.get("Email") or "").lower()
    notes = (row.get("Notes") or "").lower()
    return ("fatfire" in brand or "fatfire" in email
            or "template e" in notes or "one-touch" in notes)


def template_for(row):
    """Touchpoint-1 template for a prospect (E for FatFIRE coast-fire)."""
    calc = (row.get("Calc_Key") or "").strip()
    if calc == "coast-fire" and is_template_e(row):
        return "E"
    return TEMPLATE_BY_CALC.get(calc, "D")


def calc_name(calc_key):
    """Template {{CALC_NAME}} for a calc key (Template D wording)."""
    _, _, name = C.CALC_MAP.get(calc_key, C.CALC_MAP["mortgage"])
    return name


def build_preview_url(row):
    """Rebuild the preview URL from the row (brand + calc key + color),
    so the sent link is deterministic. CONV Phase 3: ALWAYS appends the
    niche &cta_text when CTA_TEXT_ENABLED. The rebuild is deterministic
    (built from row fields, never copied from the stored URL), so
    appending unconditionally cannot duplicate it. The previous
    "only if the stored URL lacks it" condition DROPPED the cta_text
    from exactly the Phase 3 rows whose stored Preview_URL already
    carried it — the flip would have been a no-op for them.
    FINAL-2 Decision 1: the calc param is the exact CALC_MAP short key
    (e.g. calc=sba-loan), NEVER the full *-calculator slug — the
    white-label page resolves ?calc= only against short keys, so a
    slug fell back to the mortgage demo for every non-mortgage email."""
    brand = (row.get("Company_Brand") or "").strip()
    calc_key = (row.get("Calc_Key") or "mortgage").strip()
    if calc_key not in C.CALC_MAP:
        calc_key = "mortgage"
    hex6 = (row.get("Brand_Hex") or "").strip()
    base = "https://figurequick.com/white-label.html"
    q = {"brand": brand, "calc": calc_key, "color": hex6}
    url = base + "?" + urllib.parse.urlencode(q)
    if CTA_TEXT_ENABLED:
        text = CTA_TEXT_BY_CALC.get(calc_key)
        if text:
            url += "&cta_text=" + urllib.parse.quote_plus(text)
    return url


def build_variables(row, template_id, original_subject=None):
    """Exact variables each template needs (copy guard raises on any
    missing/empty one). Extra keys are ignored by the guard."""
    first = (row.get("Contact_First_Name") or "").strip() or "there"
    variables = {
        "NAME": first,
        "BRAND": (row.get("Company_Brand") or "").strip(),
        "PREVIEW_URL": build_preview_url(row),
        "CMS": (row.get("CMS_Platform") or "").strip(),
        "CALC_NAME": calc_name((row.get("Calc_Key") or "mortgage").strip()),
    }
    if original_subject is not None:
        variables["ORIGINAL_SUBJECT"] = original_subject
    return variables


def original_subject_for(row):
    """Deterministically reconstruct the Touchpoint-1 subject by rendering
    the prospect's T1 template subject through the copy guard."""
    tpl = template_for(row)
    variables = build_variables(row, tpl)
    subject, _body = copy_guard.render(tpl, variables, prospect=row)
    return subject


def check_no_replies(email):
    """Return (ok, detail). ok=True only when Gmail triage proves 0 replies
    from this address to contact@figurequick.com. Any triage failure
    (including a rate limit) returns ok=False — the send is blocked."""
    query = f"from:{email} to:{FROM_ADDRESS}"
    rc, out, err = C.run_gws(["+triage", "--max", "5", "--query", query,
                              "--format", "json"])
    if rc != 0:
        return False, (f"reply check unavailable: +triage failed "
                       f"(rc={rc}): {err.strip()[:200]}")
    # Zero matches come back as plain text on STDERR, not JSON:
    # "No messages found matching query: ..." — that IS the 0-reply proof.
    if "No messages found" in out or "No messages found" in err:
        return True, "0 replies in Gmail"
    try:
        messages = json.loads(out).get("messages", [])
    except json.JSONDecodeError:
        return False, "reply check unavailable: +triage returned unparsable JSON"
    if messages:
        return False, (f"{len(messages)} replie(s) already in Gmail from "
                       f"{email} to {FROM_ADDRESS} — do not send")
    return True, "0 replies in Gmail"


def hard_gate(row, touchpoint, suppression):
    """All 5 checks. Raises HardSkip(reason) on the first failure."""
    email = (row.get("Email") or "").strip().lower()
    domain = C.domain_of(row.get("Website_URL") or email)
    sup_emails, sup_domains = suppression
    if email in sup_emails:
        raise HardSkip(f"suppressed email {email} (in suppression.csv)")
    if domain and domain in sup_domains:
        raise HardSkip(f"suppressed domain {domain} (in suppression.csv)")
    if touchpoint in ("G", "H") and is_template_e(row):
        raise HardSkip("Template E (FatFIRE / No-Pitch) prospect — "
                       "no follow-up touchpoints, ever")
    hex6 = (row.get("Brand_Hex") or "").strip()
    if not re.fullmatch(r"[0-9A-Fa-f]{6}", hex6):
        raise HardSkip(f"Brand_Hex invalid: {hex6!r}")
    if (row.get("Brand_Hex_Verified") or "").strip().upper() != "TRUE":
        raise HardSkip("Brand_Hex_Verified != TRUE")
    if str(row.get("Preview_HTTP_200") or "").strip() != "200":
        raise HardSkip(f"Preview_HTTP_200 != 200 "
                       f"({row.get('Preview_HTTP_200')!r})")
    if (row.get("Preview_Visual_Verified") or "").strip().upper() != "PASS":
        raise HardSkip("Preview_Visual_Verified != PASS")
    ok, detail = check_no_replies(email)
    if not ok:
        raise HardSkip(detail)
    return detail


def load_suppression():
    """(set of emails, set of domains) from suppression.csv."""
    emails, domains = set(), set()
    for r in C.read_suppression():
        em = (r.get("Email") or "").strip().lower()
        if em and "@" in em:
            emails.add(em)
        dom = (r.get("Domain") or "").strip().lower()
        if dom:
            domains.add(C.domain_of(dom))
        site = (r.get("Website_URL") or "").strip()
        if site:
            domains.add(C.domain_of(site))
    return emails, domains


def parse_send_response(response_text):
    """Extract (message_id, thread_id) from a Gmail +send response.
    Returns (None, None) when nothing parses — caller logs it plainly."""
    if not response_text:
        return None, None
    try:
        data = json.loads(response_text)
        if isinstance(data, dict):
            mid = data.get("id")
            tid = data.get("threadId")
            if isinstance(data.get("message"), dict):
                mid = mid or data["message"].get("id")
                tid = tid or data["message"].get("threadId")
            if mid:
                return str(mid), (str(tid) if tid else None)
    except (json.JSONDecodeError, AttributeError):
        pass
    m = re.search(r"\b([0-9a-f]{16,})\b", response_text)
    if m:
        return m.group(1), None
    return None, None


def sheet_update_row(row_idx, row, header):
    """Write one full tracker row to the Sheet (row = CSV index + 2)."""
    sheet_row = row_idx + 2
    values = [[row.get(c, "") for c in header]]
    proc = subprocess.run(
        [GWS, "sheets", "spreadsheets", "values", "update", "--params",
         json.dumps({"spreadsheetId": SHEET_ID,
                     "range": f"{SHEET_TAB}!A{sheet_row}:AB{sheet_row}",
                     "valueInputOption": "RAW"}),
         "--json", json.dumps({"values": values})],
        capture_output=True, text=True, timeout=120)
    if proc.returncode != 0:
        raise RuntimeError(f"Sheet update failed for row {sheet_row}: "
                           f"{proc.stderr.strip()[:300]}")
    return sheet_row


def send_one(row, row_idx, header, template_id, touchpoint, suppression,
             dry_run, log_lines):
    """Gate -> render -> send -> record. Returns True if sent (or would-send
    in dry-run), False if hard-skipped. Raises on fatal transport errors."""
    email = row.get("Email", "")
    ident = f"{row.get('Prospect_ID', '?')} {email} ({template_id}/{touchpoint})"
    try:
        gate_detail = hard_gate(row, touchpoint, suppression)
    except HardSkip as e:
        reason = str(e)
        row["Status"] = "preview_failed"
        row["Notes"] = ((row.get("Notes") or "") + f" | HARD SKIP {today()}: "
                        f"{reason}").strip(" |")
        log_lines.append(f"HARD SKIP {ident}: {reason}")
        C.log(f"HARD SKIP {ident}: {reason}", dry_run=dry_run)
        return False
    variables = build_variables(row, template_id)
    if touchpoint in ("G", "H"):
        try:
            variables["ORIGINAL_SUBJECT"] = original_subject_for(row)
        except Exception as e:  # noqa: BLE001 - guard failure = hard skip
            reason = f"ORIGINAL_SUBJECT render failed: {e}"
            row["Status"] = "preview_failed"
            row["Notes"] = ((row.get("Notes") or "") + f" | HARD SKIP "
                            f"{today()}: {reason}").strip(" |")
            log_lines.append(f"HARD SKIP {ident}: {reason}")
            C.log(f"HARD SKIP {ident}: {reason}", dry_run=dry_run)
            return False
    C.log(f"GATE PASS {ident}: {gate_detail}", dry_run=dry_run)
    try:
        result = C.send_templated_email(template_id, variables, email,
                                        dry_run=dry_run, prospect=row)
    except C.BlockedSendError as e:
        reason = f"copy-guard/From block: {e}"
        row["Status"] = "preview_failed"
        row["Notes"] = ((row.get("Notes") or "") + f" | HARD SKIP {today()}: "
                        f"{reason}").strip(" |")
        log_lines.append(f"HARD SKIP {ident}: {reason}")
        C.log(f"HARD SKIP {ident}: {reason}", dry_run=dry_run)
        return False
    # Record the send (live) or the would-send (dry-run).
    touch_col = {"1": "Touch_1_Date", "G": "Touch_2_Date",
                 "H": "Touch_3_Date"}[touchpoint]
    t1 = parse_day(row.get("Touch_1_Date"))
    row[touch_col] = today().isoformat()
    if touchpoint == "1":
        row["Next_Action"] = "Touchpoint 2 due (Template G) — Day 4 follow-up"
        row["Next_Action_Date"] = (today() + timedelta(days=4)).isoformat()
    elif touchpoint == "G":
        row["Next_Action"] = "Touchpoint 3 due (Template H) — Day 9 breakup"
        base = t1 or today()
        row["Next_Action_Date"] = (base + timedelta(days=9)).isoformat()
    else:
        row["Next_Action"] = ("All 3 touchpoints sent — await reply; "
                              "no further automated touches")
        row["Next_Action_Date"] = ""
    if dry_run:
        row["Status"] = row.get("Status", "")
        log_lines.append(f"WOULD SEND {ident}: subject would be rendered "
                         f"via copy guard (dry-run, nothing sent)")
        C.log(f"WOULD SEND {ident} (dry-run)", dry_run=True)
        return True
    row["Status"] = "sent"
    resp = result.get("response", "") if isinstance(result, dict) else ""
    mid, tid = parse_send_response(resp)
    if tid or mid:
        row["Gmail_Thread_Link"] = (
            f"https://mail.google.com/mail/u/0/#inbox/{tid or mid}")
    else:
        C.log(f"WARN {ident}: could not parse a message/thread id from the "
              f"+send response — Gmail_Thread_Link left blank.",
              dry_run=False)
    if mid:
        try:
            labels = C.list_labels()
            sent_id = labels.get(LABELS["sent"])
            if sent_id:
                C.modify_labels(mid, [sent_id], [], dry_run=False)
            else:
                C.log(f"WARN {ident}: label {LABELS['sent']!r} not found — "
                      f"sent message left unlabeled.", dry_run=False)
        except Exception as e:  # noqa: BLE001 - label failure never unsends
            C.log(f"WARN {ident}: label apply failed ({e}) — send stands.",
                  dry_run=False)
    log_lines.append(f"SENT {ident}: thread "
                     f"{row.get('Gmail_Thread_Link', '(no link parsed)')}")
    C.log(f"SENT {ident}", dry_run=False)
    return True


def select_work(rows):
    """(t1_rows, followup_rows) with (row_idx, row, template_id, touchpoint).
    T1 capped at MAX_NEW_PER_DAY; follow-ups: H supersedes G at day 9+."""
    t1, follow = [], []
    for i, row in enumerate(rows):
        status = (row.get("Status") or "").strip()
        t1d = parse_day(row.get("Touch_1_Date"))
        t2d = (row.get("Touch_2_Date") or "").strip()
        t3d = (row.get("Touch_3_Date") or "").strip()
        if status == "ready_to_send" and not (row.get("Touch_1_Date") or "").strip():
            t1.append((i, row, template_for(row), "1"))
        elif status == "sent" and t1d:
            days = (today() - t1d).days
            if days >= 9 and not t3d:
                follow.append((i, row, "H", "H"))
            elif days >= 4 and not t2d:
                follow.append((i, row, "G", "G"))
    t1.sort(key=lambda x: (x[1].get("Date_Added", ""), x[1].get("Prospect_ID", "")))
    return t1[:MAX_NEW_PER_DAY], follow


def write_log(log_lines, mode, counts):
    path = os.path.join(OUTREACH_DIR, f"send-log-{today().isoformat()}.md")
    with open(path, "a", encoding="utf-8") as f:
        f.write(f"\n## Run {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} "
                f"({mode})\n")
        f.write(f"Counts: {counts}\n\n")
        for line in log_lines:
            f.write(f"- {line}\n")
    return path


def synthetic_test():
    """Full gate + render path on in-memory fake rows. No tracker writes,
    no sends, no Sheet calls. Exit 0 only if every case behaves as specified."""
    print("SYNTHETIC TEST — send_outreach.py (dry-run, in-memory rows)")
    suppression = ({"suppressed@example.com"}, {"badsite.com"})
    cases = []
    # 1) Valid T1 mortgage prospect: gate must PASS, render must succeed.
    good = {
        "Prospect_ID": "TEST-001", "Date_Added": "2026-11-30",
        "Niche": "Independent Mortgage Brokers", "Calc_Key": "mortgage",
        "Contact_First_Name": "Test", "Contact_Full_Name": "Test Broker",
        "Company_Brand": "Test Brokerage", "Email": "test@example.com",
        "Email_Verified_Source": "https://testbrokerage.example/",
        "Website_URL": "https://testbrokerage.example", "Brand_Hex": "059669",
        "Brand_Hex_Source": "Live site primary CTA button",
        "Brand_Hex_Verified": "TRUE", "CMS_Platform": "WordPress",
        "Gap_Intel_Note": "", "Preview_URL": "https://figurequick.com/white-label.html?brand=Test+Brokerage&calc=mortgage-calculator&color=059669",
        "Preview_HTTP_200": "200", "Preview_Visual_Verified": "PASS",
        "Status": "ready_to_send", "Touch_1_Date": "", "Touch_2_Date": "",
        "Touch_3_Date": "", "Notes": "",
    }
    try:
        detail = hard_gate(good, "1", suppression)
        variables = build_variables(good, "A")
        subject, _ = copy_guard.validate_send("A", variables, prospect=good)
        cases.append(("T1 valid mortgage -> gate PASS + Template A renders",
                      True, f"gate: {detail}; subject: {subject!r}"))
    except Exception as e:  # noqa: BLE001
        cases.append(("T1 valid mortgage -> gate PASS + Template A renders",
                      False, f"{type(e).__name__}: {e}"))
    # 2) Same prospect, Template E (FatFIRE) on touchpoint G: HARD SKIP.
    fat = dict(good)
    fat.update({"Prospect_ID": "TEST-002", "Calc_Key": "coast-fire",
                "Company_Brand": "FatFIRE", "Email": "hello@fatfire.com",
                "Status": "sent", "Touch_1_Date": "2026-11-26",
                "Notes": "Template E one-touch — never follow up"})
    try:
        hard_gate(fat, "G", suppression)
        cases.append(("Template E prospect on G -> HARD SKIP", False,
                      "gate passed (WRONG — G must never go to FatFIRE)"))
    except HardSkip as e:
        cases.append(("Template E prospect on G -> HARD SKIP", True, str(e)))
    # 3) Suppressed email on T1: HARD SKIP.
    sup = dict(good)
    sup.update({"Prospect_ID": "TEST-003",
                "Email": "suppressed@example.com"})
    try:
        hard_gate(sup, "1", suppression)
        cases.append(("Suppressed email on T1 -> HARD SKIP", False,
                      "gate passed (WRONG)"))
    except HardSkip as e:
        cases.append(("Suppressed email on T1 -> HARD SKIP", True, str(e)))
    # 4) Unverified hex on T1: HARD SKIP.
    bad_hex = dict(good)
    bad_hex.update({"Prospect_ID": "TEST-004", "Brand_Hex_Verified": "FALSE"})
    try:
        hard_gate(bad_hex, "1", suppression)
        cases.append(("Brand_Hex_Verified FALSE on T1 -> HARD SKIP", False,
                      "gate passed (WRONG)"))
    except HardSkip as e:
        cases.append(("Brand_Hex_Verified FALSE on T1 -> HARD SKIP", True,
                      str(e)))
    # 5) ORIGINAL_SUBJECT reconstruction for a G follow-up.
    g_row = dict(good)
    g_row.update({"Prospect_ID": "TEST-005", "Status": "sent",
                  "Touch_1_Date": "2026-11-26"})
    try:
        subj = original_subject_for(g_row)
        variables = build_variables(g_row, "G", original_subject=subj)
        g_subject, _ = copy_guard.validate_send("G", variables, prospect=g_row)
        cases.append(("G follow-up renders with reconstructed ORIGINAL_SUBJECT",
                      True, f"original: {subj!r}; G subject: {g_subject!r}"))
    except Exception as e:  # noqa: BLE001
        cases.append(("G follow-up renders with reconstructed ORIGINAL_SUBJECT",
                      False, f"{type(e).__name__}: {e}"))
    # 6) Template selection: coast-fire non-FatFIRE -> D; FatFIRE -> E.
    cf = dict(good)
    cf.update({"Calc_Key": "coast-fire", "Company_Brand": "FIRE Pathway",
               "Email": "hello@thefirepathway.com"})
    sel = (template_for(cf), template_for(fat))
    cases.append(("Template selection coast-fire D / FatFIRE E",
                  sel == ("D", "E"), f"got {sel}"))
    # 7) CONV Phase 3: the sender's rebuilt preview URL carries the
    # niche &cta_text — including when the stored Preview_URL already
    # carries it (the old "only if the stored URL lacks it" condition
    # dropped it for exactly those rows).
    sba = dict(good)
    sba.update({"Prospect_ID": "TEST-007", "Calc_Key": "sba-loan",
                "Company_Brand": "SBA Loan Guy",
                "Email": "info@sbaloanguy.com",
                "Preview_URL": "https://figurequick.com/white-label.html"
                               "?brand=SBA+Loan+Guy&calc=sba-loan"
                               "&color=DA2128"
                               "&cta_text=Check+Your+SBA+Eligibility"})
    rebuilt = build_preview_url(sba)
    cases.append(("Phase 3 rebuild appends &cta_text (stored URL "
                  "already has it)",
                  rebuilt.endswith("&cta_text=Check+Your+SBA+Eligibility"),
                  f"rebuilt: {rebuilt}"))
    cases.append(("Phase 3 rebuild appends &cta_text (stored URL "
                  "lacks it)",
                  build_preview_url(good).endswith(
                      "&cta_text=Get+Pre-Approved+Today"),
                  f"rebuilt: {build_preview_url(good)}"))
    # 9) FINAL-2 Decision 1: the sender's rebuilt preview URL uses the
    # exact CALC_MAP short key — NEVER the full *-calculator slug and
    # NEVER a silent fallback to mortgage.
    _calc_cases = [
        ("sba-loan", "Check+Your+SBA+Eligibility"),
        ("dscr", "Get+a+DSCR+Deal+Quote"),
        ("coast-fire", "Start+Your+Financial+Plan"),
        ("tdee-macro", "Book+a+Free+Macro+Consult"),
    ]
    _calc_ok = True
    _calc_detail = []
    for _ck, _cta in _calc_cases:
        _row = dict(good)
        _row.update({"Prospect_ID": f"TEST-9-{_ck}", "Calc_Key": _ck,
                     "Company_Brand": f"Test {_ck}",
                     "Email": f"test-{_ck}@example.com"})
        _u = build_preview_url(_row)
        _good = (f"calc={_ck}" in _u
                 and f"calc={_ck}-calculator" not in _u
                 and "calc=mortgage" not in _u
                 and _u.endswith(f"&cta_text={_cta}"))
        _calc_ok = _calc_ok and _good
        _calc_detail.append(f"{_ck}: {_u}")
    cases.append(("Decision 1 rebuild uses exact CALC_MAP key "
                  "(sba-loan/dscr/coast-fire/tdee-macro, never "
                  "*-calculator, never mortgage)",
                  _calc_ok, "; ".join(_calc_detail)))
    failed = 0
    for name, ok, detail in cases:
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}\n        {detail}")
        failed += 0 if ok else 1
    print(f"SYNTHETIC TEST: {len(cases) - failed}/{len(cases)} passed")
    return 0 if failed == 0 else 1


def main():
    global MAX_NEW_PER_DAY
    import argparse
    ap = argparse.ArgumentParser(description="FigureQuick Job 2 paced sender")
    ap.add_argument("--live", action="store_true",
                    help="perform real sends (default is --dry-run)")
    ap.add_argument("--dry-run", action="store_true",
                    help="explicit dry-run (the default; no sends, no writes)")
    ap.add_argument("--max-new", type=int, default=MAX_NEW_PER_DAY)
    ap.add_argument("--synthetic-test", action="store_true")
    args = ap.parse_args()
    if args.synthetic_test:
        return synthetic_test()
    dry_run = args.dry_run or not args.live
    mode = "LIVE" if args.live else "DRY-RUN"
    MAX_NEW_PER_DAY = args.max_new
    C.log(f"Job 2 sender starting ({mode}, max {MAX_NEW_PER_DAY} new T1)",
          dry_run=dry_run)
    comments, header, rows = C.read_tracker()
    suppression = load_suppression()
    C.log(f"Tracker: {len(rows)} rows; suppression: {len(suppression[0])} "
          f"emails / {len(suppression[1])} domains.", dry_run=dry_run)
    t1, follow = select_work(rows)
    C.log(f"Selected: {len(t1)} Touchpoint-1, {len(follow)} follow-ups "
          f"(G/H).", dry_run=dry_run)
    log_lines = []
    sent = skipped = 0
    work = [(i, r, t, tp) for (i, r, t, tp) in t1]
    work += [(i, r, t, tp) for (i, r, t, tp) in follow]
    for n, (i, row, template_id, touchpoint) in enumerate(work):
        ok = send_one(row, i, header, template_id, touchpoint, suppression,
                      dry_run, log_lines)
        if ok:
            sent += 1
            if not dry_run and n < len(work) - 1:
                pause = random.randint(*STAGGER_SECONDS)
                C.log(f"Stagger: sleeping {pause}s before the next send.",
                      dry_run=False)
                time.sleep(pause)
        else:
            skipped += 1
    counts = {"selected_t1": len(t1), "selected_followups": len(follow),
              "sent_or_would_send": sent, "hard_skipped": skipped}
    if not dry_run:
        C.write_tracker(comments, header, rows)
        for (i, row, _t, _tp) in work:
            try:
                sheet_update_row(i, row, header)
            except Exception as e:  # noqa: BLE001 - CSV is the mirror of record
                C.log(f"WARN: Sheet sync failed for row {i + 2} "
                      f"({row.get('Prospect_ID')}) — {e}. CSV mirror updated; "
                      f"re-sync the Sheet before the next run.",
                      dry_run=False)
    path = write_log(log_lines, mode, counts)
    C.log(f"Job 2 done ({mode}): {counts}. Log: {path}", dry_run=dry_run)
    print(f"SUMMARY {mode}: {counts}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
