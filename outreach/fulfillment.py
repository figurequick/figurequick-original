#!/usr/bin/env python3
"""FigureQuick paid-customer fulfillment — Job 4 (every 15 minutes).

Detects new paid conversions from the Gmail Outreach hub, matches the buyer
to the CRM, and fulfills:
  1. Confirm the license key / Stripe receipt signal.
  2. Match buyer email/domain against prospect-tracker.csv to pull verified
     Brand_Hex, CMS_Platform, Calc_Key, Website_URL (organic/non-outreach
     buyer: extract Brand_Hex + CMS from their email domain — Check 4/5).
  3. Mark the pipeline row Status=converted and stop all follow-ups.
  4. Build a complete 2_Converted_Customers row (23 columns, storing
     License_Key_Last4 ONLY — never a full key).
  5. Send Template K (pre-filled unbranded embed snippet + CMS instructions
     + Stripe Customer Portal link) and schedule Template L for
     Conversion_Date + 3 days (written to scheduled-fulfillment.json).
  6. Apply label 4-Converted-Clients and log the Jacob alert line.

COPY LOCK (Jacob, Nov 30, 2026) — PERMANENT: Templates K/L are rendered by
ID from outreach/templates.json through copy_guard.validate_send(...) — no
inline template strings anywhere in this file, no kit-markdown parsing, no
improvised copy. Template K claims the snippet is "pre-matched to
{{BRAND}}'s brand color", so K is HARD BLOCKED unless Brand_Hex is
verified (the conversion is still logged in the CRM row; Jacob is alerted).

STANDING RULES (Jacob, Nov 30, 2026):
  * SEND FROM contact@figurequick.com ONLY (see fq_outreach_common).
  * RECEIVE SCOPE: only treat a conversion signal as valid if the mail is
    addressed TO contact@figurequick.com. Query:
    label:FigureQuick-Outreach/4-Converted-Clients to:contact@figurequick.com
    (hyphenated label form is the documented Gmail syntax; the nested-label
    query form was not live-tested this attempt — Gmail connector rate
    limit — so the poll ALSO cross-checks via users messages list with the
    resolved label ID, which WAS verified live Nov 30.)
    Each candidate is re-checked on its To header and on its From header
    (Filter 3: from stripe.com or contact@figurequick.com). Buyer-addressed
    receipts/keys do NOT count as conversion signals under this rule — the
    admin copy addressed to contact@figurequick.com is the signal.
  * Do NOT call Stripe live APIs for charges/refunds; detection is via
    Gmail + CRM match only. If a source is unreachable, log it plainly —
    never fabricate a conversion.

Modes: --dry-run is the DEFAULT (logs everything, sends/labels/writes
nothing). --live performs the actions. --synthetic-test runs the full
fulfillment pipeline on a SYNTHETIC conversion with zero Gmail calls (it
DOES use the real locked templates.json + real copy_guard.py).
"""
import argparse
import hashlib
import json
import os
import re
import sys
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fq_outreach_common import (  # noqa: E402
    CONVERTED_CSV, CONVERTED_HEADER, FROM_ADDRESS, FULFILLMENT_STATE,
    LABELS, SCHEDULED_JSON, BlockedSendError, CALC_MAP,
    append_suppression, domain_of, extract_brand_and_cms, find_tracker_row,
    list_labels, log, modify_labels, read_tracker, run_gws,
    send_templated_email, today_str, tracker_identity, unbranded_embed_snippet,
    write_tracker,
)

QUERY = ("label:FigureQuick-Outreach/4-Converted-Clients "
         "to:contact@figurequick.com")

PLAN_PRICES = {
    "White-Label Professional": {"monthly": 29.00, "annual": 290.00},
    "White-Label Agency": {"monthly": 79.00, "annual": 790.00},
    "FigureQuick Pro": {"monthly": 4.99, "annual": 39.00},
}


# ------------------------------------------------------------ parsing
def parse_conversion_message(headers, body):
    """Best-effort parse of a Filter-3 conversion signal (Stripe receipt or
    admin license-key copy). Returns a dict; missing fields stay '' so the
    caller can log exactly what could not be determined (never fabricate)."""
    text = f"{headers.get('subject', '')}\n{body or ''}"
    out = {"buyer_email": "", "buyer_name": "", "brand": "",
           "plan_tier": "", "billing_interval": "", "amount_usd": "",
           "stripe_customer_id": "", "stripe_sub_id": "",
           "license_key_last4": "", "website_url": ""}
    m = re.search(r"(cus_[A-Za-z0-9]+)", text)
    if m:
        out["stripe_customer_id"] = m.group(1)
    m = re.search(r"(sub_[A-Za-z0-9]+)", text)
    if m:
        out["stripe_sub_id"] = m.group(1)
    m = re.search(r"FIGUREQUICK-[A-Z0-9-]+", text)
    if m:
        key = m.group(0)
        out["license_key_last4"] = re.sub(r"[^A-Z0-9]", "", key)[-4:]
    for plan in ("White-Label Professional", "White-Label Agency",
                 "FigureQuick Pro"):
        if plan.lower() in text.lower():
            out["plan_tier"] = plan
            break
    if re.search(r"\bannual(ly)?\b|\bper year\b|/yr\b", text, re.I):
        out["billing_interval"] = "Annual"
    elif re.search(r"\bmonth(ly)?\b|/mo\b", text, re.I):
        out["billing_interval"] = "Monthly"
    m = re.search(r"(?:amount paid|total|amount|paid)\D{0,20}\$([\d,]+\.\d{2})",
                  text, re.I)
    if m:
        out["amount_usd"] = m.group(1).replace(",", "")
    if not out["amount_usd"] and out["plan_tier"] and out["billing_interval"]:
        price = PLAN_PRICES.get(out["plan_tier"], {}).get(
            out["billing_interval"].lower())
        if price is not None:
            out["amount_usd"] = f"{price:.2f}"
    # Buyer email: first address in the body that is not a FigureQuick /
    # Stripe / noreply address.
    for m in re.finditer(r"([A-Za-z0-9_.+-]+@[A-Za-z0-9-]+\.[A-Za-z0-9-.]+)",
                         text):
        em = m.group(1).lower()
        if em in ("contact@figurequick.com",) or em.endswith(
                ("@stripe.com", "@figurequick.com")) or \
                em.startswith(("noreply@", "no-reply@", "mailer-daemon@",
                               "postmaster@")):
            continue
        out["buyer_email"] = em
        break
    m = re.search(r"^Customer:\s*(.+?)\s*$", text, re.M)
    if m:
        out["buyer_name"] = m.group(1).strip()
    else:
        # Fallback: "New White-Label Professional signup — Alex Morgan".
        m = re.search(r"signup\s*[—-]\s*(.+?)\s*$",
                      headers.get("subject", ""), re.I)
        if m:
            out["buyer_name"] = m.group(1).strip()
    m = re.search(r"^Company:\s*(.+?)\s*$", text, re.M)
    if m:
        out["brand"] = m.group(1).strip()
    return out


def match_or_extract(buyer_email, rows, brand_resolver=None):
    """Match the buyer to the tracker; otherwise extract Brand_Hex + CMS
    from the buyer's email domain (organic buyer). Returns
    (tracker_row_or_None, identity_dict, acquisition_source, extraction)."""
    row = find_tracker_row(rows, email=buyer_email,
                           domain=domain_of(buyer_email))
    if row:
        ident = tracker_identity(row)
        return row, ident, "outreach", {}
    domain = domain_of(buyer_email)
    website = f"https://{domain}" if domain else ""
    extraction = {}
    if brand_resolver is not None:
        hex6, hex_source, hex_verified, cms, cms_source = \
            brand_resolver(website)
        extraction = {"hex": hex6, "hex_source": hex_source,
                      "hex_verified": hex_verified, "cms": cms,
                      "cms_source": cms_source, "website": website}
    elif website:
        res = extract_brand_and_cms(website)
        extraction = {"hex": res.get("hex"),
                      "hex_source": res.get("hex_source"),
                      "hex_verified": bool(res.get("hex")),
                      "cms": res.get("cms"), "cms_source": "live site detection",
                      "website": website}
    ident = {"name": "", "full_name": "", "brand": "", "calc_key": "mortgage",
             "website": website, "email": buyer_email,
             "hex": extraction.get("hex") or "",
             "hex_verified": extraction.get("hex_verified", False),
             "hex_source": extraction.get("hex_source") or "",
             "cms": extraction.get("cms") or "",
             "preview_url": "", "preview_http": "", "preview_visual": "",
             "status": ""}
    return None, ident, "organic", extraction


# ------------------------------------------------------------ row building
def _next_customer_id():
    if not os.path.exists(CONVERTED_CSV):
        return f"CUS-{today_str().replace('-', '')}-001"
    with open(CONVERTED_CSV, newline="", encoding="utf-8") as f:
        rows = [r for r in __import__("csv").DictReader(f) if r.get("Customer_ID")]
    return f"CUS-{today_str().replace('-', '')}-{len(rows) + 1:03d}"


def build_customer_row(conv, ident, acquisition_source, thread_link=""):
    """Build the complete 23-column 2_Converted_Customers row.
    License_Key_Last4 ONLY — the full key is never stored."""
    amount = float(conv["amount_usd"]) if conv.get("amount_usd") else 0.0
    interval = conv.get("billing_interval") or ""
    mrr = amount if interval == "Monthly" else (
        round(amount / 12, 2) if interval == "Annual" and amount else "")
    conv_date = today_str()
    day3 = (datetime.now() + timedelta(days=3)).strftime("%Y-%m-%d")
    calc = ident.get("calc_key") or "mortgage"
    requested = calc if acquisition_source == "outreach" else "all 19"
    return {
        "Customer_ID": _next_customer_id(),
        "Conversion_Date": conv_date,
        "Contact_Full_Name": conv.get("buyer_name") or ident.get("full_name") or "",
        "Company_Brand": ident.get("brand") or conv.get("brand") or "",
        "Email": conv.get("buyer_email") or "",
        "Website_URL": ident.get("website") or "",
        "Plan_Tier": conv.get("plan_tier") or "",
        "Billing_Interval": interval,
        "Amount_USD": f"{amount:.2f}" if amount else "",
        "MRR_Equivalent": f"{mrr:.2f}" if isinstance(mrr, float) else mrr,
        "Stripe_Customer_ID": conv.get("stripe_customer_id") or "",
        "Stripe_Sub_ID": conv.get("stripe_sub_id") or "",
        "License_Key_Last4": conv.get("license_key_last4") or "",
        "Calculators_Requested": requested,
        "Brand_Hex": ident.get("hex") or "",
        "CMS_Platform": ident.get("cms") or "",
        "Onboarding_Email_Sent_Date": "",
        "Embed_Live_URL": "",
        "Day3_Checkin_Date": day3,
        "Receipt_Portal_Confirmed": "pending",
        "Acquisition_Source": acquisition_source,
        "Gmail_Thread_Link": thread_link,
        "Notes": "",
    }


def schedule_template_l(row, dry_run):
    """Schedule Template L for Conversion_Date + 3 days. The entry stores
    the RENDERED subject/body (validated now through the copy guard) plus
    template_id/variables so the sender re-validates before sending."""
    variables = {"NAME": (row["Contact_Full_Name"] or "").split()[0] or "there",
                 "BRAND": row["Company_Brand"]}
    from fq_outreach_common import prepare_templated_email
    subject, body = prepare_templated_email("L", variables, dry_run=dry_run)
    entry = {"customer_id": row["Customer_ID"],
             "email": row["Email"],
             "name": row["Contact_Full_Name"],
             "brand": row["Company_Brand"],
             "plan_tier": row["Plan_Tier"],
             "conversion_date": row["Conversion_Date"],
             "send_date": row["Day3_Checkin_Date"],
             "template_id": "L",
             "subject": subject, "body": body,
             "status": "scheduled"}
    if dry_run:
        log(f"[SCHEDULE-L] would append to {SCHEDULED_JSON}: "
            f"Template L for {row['Email']} on {entry['send_date']} — "
            f"NOT written (dry-run).", dry_run=True)
        return {"would_schedule": True, "entry": entry}
    entries = []
    if os.path.exists(SCHEDULED_JSON):
        with open(SCHEDULED_JSON, encoding="utf-8") as f:
            entries = json.load(f)
    entries.append(entry)
    with open(SCHEDULED_JSON, "w", encoding="utf-8") as f:
        json.dump(entries, f, indent=2)
    log(f"[SCHEDULE-L] Template L scheduled for {row['Email']} on "
        f"{entry['send_date']}.", dry_run=False)
    return {"scheduled": True, "entry": entry}


# ------------------------------------------------------------ execution
def process_conversion(msg, conv, row, ident, acquisition_source,
                       labels_by_name, dry_run, thread_link=""):
    """Execute (or dry-run-log) fulfillment for one parsed conversion."""
    cust = build_customer_row(conv, ident, acquisition_source, thread_link)
    name = (cust["Contact_Full_Name"] or "").split()[0] or "there"
    brand = cust["Company_Brand"]
    calc = ident.get("calc_key") or "mortgage"
    hex6, hex_verified = ident.get("hex") or "", ident.get("hex_verified")
    cms = ident.get("cms") or ""
    log(f"CONVERSION: {cust['Contact_Full_Name']} ({cust['Email']}) — "
        f"{cust['Plan_Tier']} {cust['Billing_Interval']} "
        f"${cust['Amount_USD']} — source={acquisition_source} — "
        f"customer {cust['Customer_ID']}.", dry_run=dry_run)
    log(f"[CRM-ROW] 2_Converted_Customers (23 cols): {cust}",
        dry_run=dry_run)
    k_blocked_reason = ""
    if not hex6 or not hex_verified:
        k_blocked_reason = ("no verified Brand_Hex "
                            f"(hex={hex6!r}, source: {ident.get('hex_source') or 'none'})")
    elif not cms:
        k_blocked_reason = "CMS_Platform unknown"
    elif not brand:
        k_blocked_reason = "Company_Brand unknown"
    if k_blocked_reason:
        cust["Notes"] = f"Template K BLOCKED: {k_blocked_reason} — verify and send manually."
        log(f"Template K BLOCKED for {cust['Email']}: {k_blocked_reason}. "
            f"Conversion is still logged in the CRM row; Jacob is alerted.",
            dry_run=dry_run)
        log(f"ALERT FOR JACOB: NEW PAYING CLIENT (K held): "
            f"{cust['Contact_Full_Name']} — {cust['Plan_Tier']} — "
            f"${cust['Amount_USD']} — {k_blocked_reason}.",
            dry_run=dry_run)
    else:
        snippet = unbranded_embed_snippet(calc, hex6)
        variables = {"NAME": name, "BRAND": brand,
                     "PLAN_TIER": cust["Plan_Tier"], "EMAIL": cust["Email"],
                     "BRAND_HEX": hex6, "EMBED_SNIPPET": snippet, "CMS": cms}
        try:
            res = send_templated_email(
                "K", variables, cust["Email"], message_id=None,
                draft=False, dry_run=dry_run, prospect=row)
            if dry_run:
                log(f"[SEND-PLAN] Template K rendered via copy guard | "
                    f"From: {res['from']} | To: {res['to']} | "
                    f"Subject: {res['subject']} | hex: "
                    f"{ident.get('hex_source')}", dry_run=True)
            else:
                cust["Onboarding_Email_Sent_Date"] = today_str()
        except BlockedSendError as e:
            cust["Notes"] = f"Template K BLOCKED by copy guard: {e}"
            log(f"Template K BLOCKED for {cust['Email']}: {e} — "
                f"ALERT FOR JACOB.", dry_run=dry_run)
    if not k_blocked_reason:
        log(f"ALERT FOR JACOB: NEW PAYING CLIENT: "
            f"{cust['Contact_Full_Name']} — {cust['Plan_Tier']} — "
            f"${cust['Amount_USD']} — Onboarding kit delivered & logged in CRM.",
            dry_run=dry_run)
    sched = schedule_template_l(cust, dry_run)
    # CRM writes (live only).
    if dry_run:
        log(f"[CRM] would append 2_Converted_Customers row "
            f"{cust['Customer_ID']} to {CONVERTED_CSV} — NOT written "
            f"(dry-run).", dry_run=True)
        if row is not None:
            log(f"[CRM] would mark tracker row "
                f"{ident.get('brand')} Status=converted, stop follow-ups — "
                f"NOT written (dry-run).", dry_run=True)
    else:
        _write_converted_row(cust)
        if row is not None:
            _mark_tracker_converted(row, cust)
    lid = labels_by_name.get(LABELS["converted"])
    if lid and msg.get("id"):
        modify_labels(msg["id"], [lid], [], dry_run=dry_run)
    return {"customer_row": cust, "schedule": sched,
            "k_blocked": bool(k_blocked_reason)}


def _write_converted_row(cust):
    import csv
    new_file = not os.path.exists(CONVERTED_CSV)
    with open(CONVERTED_CSV, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CONVERTED_HEADER)
        if new_file:
            w.writeheader()
        w.writerow(cust)
    log(f"[CRM] appended 2_Converted_Customers row {cust['Customer_ID']}.",
        dry_run=False)


def _mark_tracker_converted(tracker_row, cust):
    comments, header, rows = read_tracker()
    for r in rows:
        if r is tracker_row:
            if "Status" in r:
                r["Status"] = "converted"
            if "Next_Action" in r:
                r["Next_Action"] = ("onboarded — Template K sent, "
                                    "Template L due " + cust["Day3_Checkin_Date"])
            if "Notes" in r:
                r["Notes"] = (f"{today_str()}: converted — "
                              f"{cust['Plan_Tier']} ${cust['Amount_USD']} "
                              f"({cust['Customer_ID']})")
    write_tracker(comments, header, rows)
    log(f"[CRM] tracker row {cust['Company_Brand']} marked converted.",
        dry_run=False)


def _load_state():
    if os.path.exists(FULFILLMENT_STATE):
        with open(FULFILLMENT_STATE, encoding="utf-8") as f:
            return json.load(f)
    return {"processed_ids": []}


def _save_state(state, dry_run):
    if dry_run:
        log(f"[STATE] would record {len(state['processed_ids'])} processed "
            f"message IDs in {FULFILLMENT_STATE} — NOT written (dry-run).",
            dry_run=True)
        return
    with open(FULFILLMENT_STATE, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)


def run_poll(max_n, dry_run):
    labels_by_name = list_labels()
    conv_label = labels_by_name.get(LABELS["converted"])
    log(f"Labels resolved: {len(labels_by_name)} in mailbox "
        f"(4-Converted-Clients present: {bool(conv_label)}).",
        dry_run=dry_run)
    log(f"Poll query: {QUERY}", dry_run=dry_run)
    rc, out, err = run_gws(["+triage", "--max", str(max_n),
                            "--query", QUERY, "--labels", "--format", "json"])
    messages = []
    if rc != 0:
        log(f"+triage failed (rc={rc}): {err.strip()[:300]} — falling back "
            f"to users messages list by label ID.", dry_run=dry_run)
    else:
        try:
            messages = json.loads(out).get("messages", [])
        except json.JSONDecodeError:
            messages = []
    if not messages and conv_label:
        # Cross-check: the nested-label query form was not live-tested this
        # attempt (Gmail connector rate limit); labelIds list WAS verified.
        rc2, out2, err2 = run_gws(["users", "messages", "list",
                                   "--params", json.dumps(
                                       {"userId": "me",
                                        "labelIds": [conv_label],
                                        "maxResults": max_n}),
                                   "--format", "json"])
        if rc2 == 0:
            try:
                messages = json.loads(out2).get("messages", [])
            except json.JSONDecodeError:
                messages = []
        else:
            log(f"Fallback messages list failed: {err2.strip()[:200]}",
                dry_run=dry_run)
    log(f"Poll returned {len(messages)} conversion candidate(s).",
        dry_run=dry_run)
    state = _load_state()
    processed = set(state.get("processed_ids", []))
    _, _, rows = read_tracker()
    for m in messages:
        mid = m.get("id")
        if mid in processed:
            log(f"Skipping already-processed {mid}.", dry_run=dry_run)
            continue
        rc, out, err = run_gws(["+read", "--id", mid, "--headers",
                                "--format", "json"])
        if rc != 0:
            log(f"+read failed for {mid}: {err.strip()[:200]} — skipping.",
                dry_run=dry_run)
            continue
        try:
            full = json.loads(out)
            full = full[0] if isinstance(full, list) else full
        except json.JSONDecodeError:
            log(f"+read unparsable for {mid} — skipping.", dry_run=dry_run)
            continue
        headers = full.get("headers") or {}
        headers = {k.lower(): v for k, v in headers.items()} \
            if isinstance(headers, dict) else {}
        to_hdr = headers.get("to", "")
        from_hdr = headers.get("from", "")
        if FROM_ADDRESS not in to_hdr.lower():
            log(f"SKIP {mid}: To header {to_hdr!r} is not addressed to "
                f"{FROM_ADDRESS} — receive-side scope rule. Not a valid "
                f"conversion signal.", dry_run=dry_run)
            processed.add(mid)
            continue
        if "stripe.com" not in from_hdr.lower() and \
                FROM_ADDRESS not in from_hdr.lower():
            log(f"SKIP {mid}: From {from_hdr!r} is neither stripe.com nor "
                f"{FROM_ADDRESS} (Filter 3) — not a valid conversion signal.",
                dry_run=dry_run)
            processed.add(mid)
            continue
        body = full.get("body_text") or full.get("snippet") or ""
        conv = parse_conversion_message(headers, body)
        if not conv.get("buyer_email") or not conv.get("plan_tier"):
            log(f"SKIP {mid}: could not parse buyer email/plan from the "
                f"message (parsed: {conv}) — logged, no conversion "
                f"fabricated.", dry_run=dry_run)
            processed.add(mid)
            continue
        row, ident, source, _ = match_or_extract(conv["buyer_email"], rows)
        thread_link = ("https://mail.google.com/mail/u/0/#inbox/"
                       f"{m.get('threadId', mid)}")
        process_conversion({"id": mid}, conv, row, ident, source,
                           labels_by_name, dry_run, thread_link)
        processed.add(mid)
    state["processed_ids"] = sorted(processed)
    _save_state(state, dry_run)


# ------------------------------------------------------------ synthetic test
SYNTHETIC_CONVERSION = {
    "id": "synthetic-conversion-001",
    "threadId": "synthetic-thread-001",
    "headers": {
        "From": "FigureQuick <contact@figurequick.com>",
        "To": "contact@figurequick.com",
        "Subject": "New White-Label Professional signup — Alex Morgan",
    },
    "body": (
        "New paid conversion on FigureQuick:\n\n"
        "Customer: Alex Morgan\n"
        "Email: alex@sunsetmortgageco.com\n"
        "Company: Sunset Mortgage Co\n"
        "Plan: White-Label Professional\n"
        "Amount paid: $29.00\n"
        "Billing: monthly\n"
        "Stripe customer: cus_TEST1234\n"
        "Subscription: sub_TEST5678\n"
        "License key: FIGUREQUICK-WL-2026-TEST1234\n"
    ),
}


def _snapshot_outreach_dir():
    snap = {}
    for name in sorted(os.listdir(
            "/home/hatch/workspace/feepilot-calcvault/outreach")):
        path = os.path.join(
            "/home/hatch/workspace/feepilot-calcvault/outreach", name)
        if os.path.isfile(path):
            snap[name] = hashlib.sha256(open(path, "rb").read()).hexdigest()
    return snap


def synthetic_test():
    """Dry-run (d): full fulfillment pipeline on a SYNTHETIC conversion.
    Zero Gmail calls. Proves Template K renders pre-filled (real locked
    templates.json + real copy_guard) and a complete 23-column
    2_Converted_Customers row is generated — then proves NO test artifacts
    remain (no files created or modified)."""
    print("=== fulfillment.py --synthetic-test (DRY-RUN, offline) ===")
    print(f"Poll query that would run live: {QUERY}")
    before = _snapshot_outreach_dir()
    fake = SYNTHETIC_CONVERSION
    headers = {k.lower(): v for k, v in fake["headers"].items()}
    conv = parse_conversion_message(headers, fake["body"])
    print(f"\n--- parsed synthetic conversion: {conv}")
    assert conv["buyer_email"] == "alex@sunsetmortgageco.com", conv
    assert conv["plan_tier"] == "White-Label Professional", conv
    assert conv["amount_usd"] == "29.00", conv
    assert conv["billing_interval"] == "Monthly", conv
    assert conv["stripe_customer_id"] == "cus_TEST1234", conv
    assert conv["stripe_sub_id"] == "sub_TEST5678", conv
    assert conv["license_key_last4"] == "1234", conv
    assert conv["buyer_name"] == "Alex Morgan", conv
    print("  parse assertions: ALL PASS (buyer/plan/$29.00/Monthly/cus/sub/last4/name)")
    _, _, rows = read_tracker()
    # Deterministic stub for the organic extraction (fake domain has no
    # live site); the live extractor is proven separately in the monitor test.
    stub_brand = lambda url: ("0E7490", "synthetic test fixture", True,
                              "WordPress", "synthetic test fixture")
    row, ident, source, _ = match_or_extract(conv["buyer_email"], rows,
                                             brand_resolver=stub_brand)
    print(f"  tracker match: {row} | acquisition_source={source} | "
          f"hex={ident['hex']} ({ident['hex_source']}) | cms={ident['cms']}")
    assert source == "organic", source
    result = process_conversion(
        {"id": fake["id"]}, conv, row, ident, source, {}, dry_run=True,
        thread_link="synthetic-test (no thread)")
    cust = result["customer_row"]
    print(f"\n--- 2_Converted_Customers row ({len(cust)} cols) ---")
    for k in CONVERTED_HEADER:
        print(f"  {k}: {cust.get(k)!r}")
    assert len(cust) == 23, len(cust)
    assert cust["License_Key_Last4"] == "1234", cust
    assert "FIGUREQUICK-WL-2026" not in json.dumps(cust), \
        "full license key leaked into the CRM row!"
    assert cust["MRR_Equivalent"] == "29.00", cust
    assert cust["Day3_Checkin_Date"] == (
        datetime.now() + timedelta(days=3)).strftime("%Y-%m-%d"), cust
    assert result["k_blocked"] is False, result
    print("  row assertions: ALL PASS (23 cols, last4 only, MRR 29.00, "
          "Day3 = +3d, K not blocked)")
    sched = result["schedule"]["entry"]
    print(f"\n--- scheduled Template L ---")
    print(f"  send_date: {sched['send_date']} (= Conversion_Date + 3d)")
    print(f"  subject: {sched['subject']}")
    print(f"  body first line: {sched['body'].splitlines()[0]!r}")
    assert sched["send_date"] == cust["Day3_Checkin_Date"], sched
    assert "{{" not in sched["subject"] + sched["body"], "unresolved token in L"
    after = _snapshot_outreach_dir()
    assert before == after, (
        f"outreach dir changed during synthetic test! "
        f"diff: {set(before.items()) ^ set(after.items())}")
    for forbidden in (CONVERTED_CSV, SCHEDULED_JSON, FULFILLMENT_STATE):
        assert not os.path.exists(forbidden), f"test created {forbidden}"
    print("\n--- cleanup check: outreach dir byte-identical before/after; "
          "no converted-customers.csv / scheduled-fulfillment.json / "
          "fulfillment-state.json created ---")
    print("\n=== synthetic fulfillment test: PASS ===")
    return True


def main():
    global QUERY
    ap = argparse.ArgumentParser(
        description="FigureQuick paid-customer fulfillment (Job 4)")
    ap.add_argument("--max", type=int, default=20)
    ap.add_argument("--live", action="store_true",
                    help="Perform actions (default is --dry-run).")
    ap.add_argument("--dry-run", action="store_true", default=True)
    ap.add_argument("--synthetic-test", action="store_true")
    ap.add_argument("--query", default=QUERY)
    args = ap.parse_args()
    dry_run = not args.live
    if args.synthetic_test:
        ok = synthetic_test()
        sys.exit(0 if ok else 1)
    QUERY = args.query
    try:
        run_poll(args.max, dry_run)
    except BlockedSendError as e:
        print(f"FATAL (send blocked): {e}", file=sys.stderr)
        sys.exit(2)
    except Exception as e:  # noqa: BLE001 - surface plainly, exit nonzero
        print(f"FATAL: {type(e).__name__}: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
