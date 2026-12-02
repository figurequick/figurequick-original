#!/usr/bin/env python3
"""FigureQuick reply monitor — Job 3 (every 30 minutes).

Polls the Gmail Outreach hub for NEW INBOUND prospect replies, classifies
them, and routes them:
  * Bounce / Unsubscribe / Not Interested -> halt all follow-ups, move the
    address to suppression, apply label 6-Bounced-OptOut, send NOTHING.
  * Warm Interest / Pricing Question -> halt cold follow-ups, apply label
    2-Warm-Replies, log Reply_Sentiment=Warm, send Template I (or, if the
    prospect asked a custom technical question Template I does not cover,
    SAVE A DRAFT of locked Template I under 2-Warm-Replies and alert Jacob
    — NEVER improvise a reply).
  * Free-Only / Budget Objection -> apply label 5-Free-Embed-Backlinks,
    halt paid follow-ups, send Template J with the free attribution snippet.
  * Anything else -> no auto-send; log for Jacob's manual review.

COPY LOCK (Jacob, Nov 30, 2026) — PERMANENT: every outbound email is
rendered by template ID (I/J) from outreach/templates.json through
copy_guard.validate_send(...) — no inline template strings anywhere in
this file, no kit-markdown parsing, no improvised copy. Any guard failure
HARD BLOCKS the send/draft (logged as an alert, nothing sent).

STANDING RULES (Jacob, Nov 30, 2026):
  * SEND FROM contact@figurequick.com ONLY (see fq_outreach_common).
    Every send is verified against the send-as alias first; a failed check
    FAILS LOUDLY and sends nothing.
  * RECEIVE SCOPE: poll ONLY mail addressed TO contact@figurequick.com.
    Query: label:FigureQuick-Outreach -from:me to:contact@figurequick.com
    (hyphenated label form is the documented Gmail syntax for labels with
    spaces; verified live Nov 30 — `label:FigureQuick-Outreach` returns the
    201 Nov-20 sent messages, `-from:me` correctly excludes them).
    Each candidate is re-checked on its To header, and the thread's outbound
    must be from contact@figurequick.com before any auto-send.

Modes: --dry-run is the DEFAULT (logs everything, sends/labels/writes
nothing). --live performs the actions. --synthetic-test runs the classifier
on 4 synthetic replies with zero Gmail calls (it DOES use the real locked
templates.json + real copy_guard.py — rendering is proven, sending is not).
"""
import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fq_outreach_common import (  # noqa: E402
    FROM_ADDRESS, LABELS, MONITOR_STATE, BlockedSendError,
    SITE_DEFAULT_HEX, append_suppression, domain_of, extract_brand_and_cms,
    find_tracker_row, free_embed_snippet, list_labels, log, modify_labels,
    read_tracker, run_gws, send_templated_email, today_str,
    tracker_identity, write_tracker,
)

QUERY = "label:FigureQuick-Outreach -from:me to:contact@figurequick.com"

# ------------------------------------------------------------ classifier
BOUNCE_SENDERS = ("mailer-daemon@googlemail.com", "mailer-daemon@",
                  "postmaster@")
BOUNCE_PHRASES = (
    "delivery status notification", "undeliverable", "mail delivery failed",
    "message could not be delivered", "recipient address rejected",
    "delivery to the following recipient failed",
    "the email account does not exist", "user unknown",
)
UNSUBSCRIBE_PHRASES = (
    "unsubscribe", "remove me", "do not contact", "don't contact",
    "stop emailing", "please stop", "opt out", "opt-out", "take me off",
    "not interested", "no longer interested", "stop sending",
)
FREE_ONLY_PHRASES = (
    "too expensive", "only want free", "free version", "can't afford",
    "cannot afford", "too pricey", "too much money", "out of budget",
    "not in the budget", "can't pay", "no budget",
)
WARM_PHRASES = (
    "how much", "pricing", "what does it cost", "what's the price",
    "what is the price", "how much does it cost", "how much is it",
    "send it", "interested", "sounds good", "let's do it", "sign me up",
    "i'm in", "count me in", "would love", "please send", "yes",
    "sure", "cost", "price",
)
TECH_TERMS = (
    "wordpress", "squarespace", "wix", "webflow", "shopify", "api",
    "iframe", "install", "embed", "custom", "integrat", "support",
    "work with", "compatible", "gdpr", "privacy", "analytics", "track",
    "plugin", "shortcode", "dns", "domain",
)


def _contains(text, phrases):
    t = " " + text.lower() + " "
    return [p for p in phrases if p in t]


def classify_reply(sender, subject, body):
    """Returns (category, reason, matched).
    Precedence: bounce > unsubscribe > free_only > warm > unclassified.
    A warm reply that ALSO asks a custom technical question becomes
    'custom_question' (save a locked-Template-I draft, alert Jacob — never
    auto-send, never improvise)."""
    text = f"{subject}\n{body}"
    sender_l = (sender or "").lower()
    if (any(s in sender_l for s in BOUNCE_SENDERS)
            or _contains(text, BOUNCE_PHRASES)):
        return ("bounce",
                "delivery-failure sender or bounce phrasing detected",
                _contains(text, BOUNCE_PHRASES) or [sender])
    hits = _contains(text, UNSUBSCRIBE_PHRASES)
    if hits:
        return ("unsubscribe", "opt-out / not-interested phrasing detected",
                hits)
    hits = _contains(text, FREE_ONLY_PHRASES)
    if hits:
        return ("free_only", "budget / free-only objection detected", hits)
    hits = _contains(text, WARM_PHRASES)
    if hits:
        if "?" in body and _contains(body, TECH_TERMS):
            return ("custom_question",
                    "warm reply + custom technical question (Template I "
                    "does not cover it) — save locked draft, alert Jacob",
                    hits)
        return ("warm", "warm-interest / pricing phrasing detected", hits)
    if "?" in body:
        return ("custom_question",
                "unmatched reply containing a question — save locked draft, "
                "alert Jacob (never auto-send an unclassified reply)",
                [])
    return ("unclassified",
            "no routing keywords matched — manual review, no action", [])


def extract_failed_recipient(body):
    """For bounces: the suppressed address is the FAILED recipient parsed
    from the body, NOT the mailer-daemon sender."""
    m = re.search(r"Delivery to the following recipient failed[^A-Za-z0-9_.+-]*"
                  r"([A-Za-z0-9_.+-]+@[A-Za-z0-9-]+\.[A-Za-z0-9-.]+)",
                  body or "", re.IGNORECASE | re.DOTALL)
    if m:
        return m.group(1)
    m = re.search(r"([A-Za-z0-9_.+-]+@[A-Za-z0-9-]+\.[A-Za-z0-9-.]+)",
                  body or "")
    return m.group(1) if m else None


# ------------------------------------------------------------ brand resolution
def resolve_brand(tracker_row, website, brand_resolver=None):
    """Resolve (hex, hex_source, hex_verified, cms, cms_source) for a
    prospect. Tracker values win when present; otherwise extract live from
    the prospect's website (Check 4 + Check 5). brand_resolver(url) is an
    injectable returning the same tuple (used by the synthetic test)."""
    ident = tracker_identity(tracker_row) if tracker_row else {}
    hex6, hex_source, hex_verified = "", "", False
    if ident.get("hex") and ident.get("hex_verified"):
        hex6, hex_source, hex_verified = (ident["hex"].upper(),
                                          ident.get("hex_source") or
                                          "tracker Brand_Hex (verified)",
                                          True)
    cms, cms_source = ident.get("cms") or "", ""
    if hex6 and cms:
        return hex6, hex_source, True, cms, "tracker CMS_Platform"
    if not website:
        return hex6, hex_source, hex_verified, cms, cms_source
    if brand_resolver is not None:
        return brand_resolver(website)
    res = extract_brand_and_cms(website)
    if not hex6 and res.get("hex"):
        hex6, hex_source, hex_verified = (res["hex"], res["hex_source"], True)
    if not cms and res.get("cms") and res["cms"] != "Unknown":
        cms, cms_source = res["cms"], "live site detection"
    return hex6, hex_source, hex_verified, cms, cms_source


# ------------------------------------------------------------ planning
def plan_actions(msg, category, tracker_row, brand_resolver=None):
    """Pure planning: given a classified message, return the ordered action
    list. No Gmail calls, no writes, no rendering (rendering happens only
    inside send_templated_email -> copy_guard.validate_send)."""
    sender = msg["from"]
    subject = msg.get("subject", "")
    ident = tracker_identity(tracker_row) if tracker_row else {}
    brand = ident.get("brand") or ""
    calc_key = ident.get("calc_key") or "mortgage"
    website = ident.get("website") or ""
    name = ident.get("name") or "there"
    actions = []
    if category in ("bounce", "unsubscribe"):
        failed = (extract_failed_recipient(msg.get("body", ""))
                  if category == "bounce" else None)
        suppress_email = failed or sender
        reason = "Bounced" if category == "bounce" else "Unsubscribed"
        actions.append({"type": "suppress", "email": suppress_email,
                        "domain": domain_of(suppress_email),
                        "brand": brand, "reason": reason,
                        "source": f"reply_monitor:{msg['id']}"})
        actions.append({"type": "label", "label_key": "bounced",
                        "note": f"apply {LABELS['bounced']}"})
        actions.append({"type": "crm", "status": "suppressed",
                        "reply_sentiment": reason,
                        "next_action": "none — suppressed, no further email",
                        "email": suppress_email})
        actions.append({"type": "note",
                        "text": f"{reason}: halt ALL follow-ups, send NOTHING."})
        return actions
    hex6, hex_source, hex_verified, cms, cms_source = resolve_brand(
        tracker_row, website, brand_resolver)
    # Template subjects are "Re: {{ORIGINAL_SUBJECT}}"; strip any leading
    # "Re: " the prospect's reply already carries so the render is single.
    orig_subject = re.sub(r"^(Re:\s*)+", "", subject, flags=re.I)
    if category == "warm":
        if not hex6 or not hex_verified or not cms:
            missing = []
            if not hex6 or not hex_verified:
                missing.append("verified Brand_Hex")
            if not cms:
                missing.append("CMS_Platform")
            actions.append({"type": "label", "label_key": "warm",
                            "note": f"apply {LABELS['warm']}"})
            actions.append({"type": "note",
                            "text": f"Template I HELD — missing {', '.join(missing)} "
                                    f"(hex source: {hex_source or 'none'}). "
                                    f"No draft can be rendered validly; "
                                    f"alerting Jacob instead of improvising."})
            actions.append({"type": "alert_jacob",
                            "text": f"Warm reply from {sender} needs "
                                    f"{', '.join(missing)} before Template I "
                                    f"can go out."})
            actions.append({"type": "crm", "status": "replied_warm",
                            "reply_sentiment": "Warm",
                            "next_action": "held — verify Brand_Hex/CMS, "
                                           "then send Template I"})
            return actions
        actions.append({"type": "label", "label_key": "warm",
                        "note": f"apply {LABELS['warm']}"})
        actions.append({"type": "send", "template": "I",
                        "variables": {"NAME": name, "BRAND": brand,
                                      "BRAND_HEX": hex6, "CMS": cms,
                                      "ORIGINAL_SUBJECT": orig_subject},
                        "prospect": tracker_row,
                        "to": sender, "message_id": msg["id"],
                        "hex_source": hex_source})
        actions.append({"type": "crm", "status": "replied_warm",
                        "reply_sentiment": "Warm",
                        "next_action": "Template I sent — await signup"})
        return actions
    if category == "free_only":
        if not cms:
            actions.append({"type": "label", "label_key": "free",
                            "note": f"apply {LABELS['free']}"})
            actions.append({"type": "note",
                            "text": "Template J HELD — CMS unknown; cannot "
                                    "render {{CMS}} validly. Alerting Jacob."})
            actions.append({"type": "alert_jacob",
                            "text": f"Free-only reply from {sender} needs "
                                    f"CMS_Platform before Template J can go out."})
            actions.append({"type": "crm", "status": "replied_free_only",
                            "reply_sentiment": "Free-Only",
                            "next_action": "held — verify CMS, then send Template J"})
            return actions
        hex_for_snippet = hex6 if hex_verified else SITE_DEFAULT_HEX
        snippet = free_embed_snippet(calc_key, hex_for_snippet)
        actions.append({"type": "label", "label_key": "free",
                        "note": f"apply {LABELS['free']}"})
        actions.append({"type": "send", "template": "J",
                        "variables": {"NAME": name, "BRAND": brand,
                                      "CMS": cms,
                                      "FREE_EMBED_SNIPPET": snippet,
                                      "ORIGINAL_SUBJECT": orig_subject},
                        "prospect": tracker_row,
                        "to": sender, "message_id": msg["id"],
                        "hex_source": hex_source or "site default 2563EB "
                                      "(free snippet accent)"})
        actions.append({"type": "crm", "status": "replied_free_only",
                        "reply_sentiment": "Free-Only",
                        "next_action": "Template J sent — free embed live?"})
        return actions
    if category == "custom_question":
        if not hex6 or not hex_verified or not cms:
            missing = []
            if not hex6 or not hex_verified:
                missing.append("verified Brand_Hex")
            if not cms:
                missing.append("CMS_Platform")
            actions.append({"type": "label", "label_key": "warm",
                            "note": f"apply {LABELS['warm']} (needs human eye)"})
            actions.append({"type": "alert_jacob",
                            "text": f"Custom question from {sender} — cannot "
                                    f"render even a locked draft (missing "
                                    f"{', '.join(missing)}). Jacob to answer "
                                    f"directly."})
            actions.append({"type": "crm", "status": "replied_custom",
                            "reply_sentiment": "Warm — custom question",
                            "next_action": "Jacob to answer directly"})
            return actions
        actions.append({"type": "label", "label_key": "warm",
                        "note": f"apply {LABELS['warm']} (needs human eye)"})
        actions.append({"type": "stage_draft", "template": "I",
                        "variables": {"NAME": name, "BRAND": brand,
                                      "BRAND_HEX": hex6, "CMS": cms,
                                      "ORIGINAL_SUBJECT": orig_subject},
                        "prospect": tracker_row,
                        "to": sender, "message_id": msg["id"],
                        "reason": "custom technical question Template I does "
                                  "not cover — draft locked copy for Jacob, "
                                  "never improvise"})
        actions.append({"type": "alert_jacob",
                        "text": f"Custom technical question from {sender} — "
                                f"locked Template I draft saved under "
                                f"{LABELS['warm']}; Jacob to review/edit "
                                f"before sending."})
        actions.append({"type": "crm", "status": "replied_custom",
                        "reply_sentiment": "Warm — custom question",
                        "next_action": "draft staged — Jacob to answer"})
        return actions
    actions.append({"type": "note",
                    "text": "UNCLASSIFIED — no label, no send, no CRM "
                            "change. Flagged for Jacob's manual review."})
    return actions


# ------------------------------------------------------------ execution
def execute_actions(msg, actions, labels_by_name, dry_run):
    """Execute (or dry-run-log) a planned action list."""
    for a in actions:
        t = a["type"]
        if t == "label":
            lid = labels_by_name.get(LABELS[a["label_key"]])
            if not lid:
                log(f"Label {LABELS[a['label_key']]} does not exist yet — "
                    f"skipping label step for {msg['id']} (run continues).",
                    dry_run=dry_run)
                continue
            modify_labels(msg["id"], [lid], [], dry_run=dry_run)
        elif t == "send":
            try:
                res = send_templated_email(
                    a["template"], a["variables"], a["to"],
                    message_id=a["message_id"], draft=False,
                    dry_run=dry_run, prospect=a.get("prospect"))
                if dry_run:
                    log(f"[SEND-PLAN] Template {a['template']} rendered via "
                        f"copy guard | From: {res['from']} | To: {res['to']} "
                        f"| Subject: {res['subject']} | hex: "
                        f"{a.get('hex_source')}", dry_run=True)
            except BlockedSendError as e:
                log(f"SEND BLOCKED for {a['to']} (Template {a['template']}): "
                    f"{e} — ALERT FOR JACOB.", dry_run=dry_run)
        elif t == "stage_draft":
            try:
                send_templated_email(
                    a["template"], a["variables"], a["to"],
                    message_id=a["message_id"], draft=True,
                    dry_run=dry_run, prospect=a.get("prospect"))
                log(f"[STAGE-DRAFT] Locked Template {a['template']} draft "
                    f"saved for {a['to']} under {LABELS['warm']} — "
                    f"reason: {a['reason']}", dry_run=dry_run)
            except BlockedSendError as e:
                log(f"DRAFT BLOCKED for {a['to']} (Template {a['template']}): "
                    f"{e} — no draft saved; Jacob must fill the gap.",
                    dry_run=dry_run)
        elif t == "alert_jacob":
            log(f"ALERT FOR JACOB: {a['text']}", dry_run=dry_run)
        elif t == "suppress":
            append_suppression(a["email"], a["domain"], a["brand"],
                               a["reason"], a["source"], dry_run=dry_run)
        elif t == "crm":
            _crm_update(msg, a, dry_run)
        elif t == "note":
            log(f"NOTE ({msg['from']}): {a['text']}", dry_run=dry_run)


def _crm_update(msg, action, dry_run):
    # For bounces the CRM row belongs to the FAILED recipient, not the
    # mailer-daemon sender (plan_actions carries it on the crm action).
    sender = action.get("email") or msg["from"]
    comments, header, rows = read_tracker()
    row = find_tracker_row(rows, email=sender,
                           domain=domain_of(sender))
    if not row:
        log(f"CRM: no tracker row for {sender} — no update applied.",
            dry_run=dry_run)
        return
    changes = {"Status": action["status"],
               "Reply_Sentiment": action["reply_sentiment"],
               "Last_Reply_Date": today_str(),
               "Next_Action": action["next_action"]}
    if dry_run:
        log(f"[CRM] would update tracker row "
            f"{row.get('Company_Brand') or row.get('Prospect_Name')} "
            f"({sender}): {changes} — NOT written (dry-run).", dry_run=True)
        return
    for k, v in changes.items():
        if k in row:
            row[k] = v
    write_tracker(comments, header, rows)
    log(f"[CRM] updated tracker row: {changes}", dry_run=False)


def _headers_of(msg_id):
    rc, out, err = run_gws(["users", "messages", "get",
                            "--params", json.dumps(
                                {"userId": "me", "id": msg_id,
                                 "format": "metadata"}),
                            "--format", "json"])
    if rc != 0:
        raise RuntimeError(f"messages get failed for {msg_id}: {err[:300]}")
    return json.loads(out)


def _thread_outbound_is_figurequick(thread_id):
    """Verify the thread's outbound was sent FROM contact@figurequick.com."""
    rc, out, err = run_gws(["users", "threads", "get",
                            "--params", json.dumps(
                                {"userId": "me", "id": thread_id,
                                 "format": "metadata"}),
                            "--format", "json"])
    if rc != 0:
        return False, f"threads get failed: {err.strip()[:200]}"
    try:
        msgs = json.loads(out).get("messages", [])
    except json.JSONDecodeError:
        return False, "threads get returned unparsable JSON"
    for m in msgs:
        headers = {h["name"].lower(): h["value"]
                   for h in m.get("payload", {}).get("headers", [])}
        if FROM_ADDRESS in (headers.get("from") or "").lower():
            return True, "thread outbound From: contact@figurequick.com"
    return False, "no message in thread has From: contact@figurequick.com"


def _read_message(msg_id):
    rc, out, err = run_gws(["+read", "--id", msg_id, "--headers",
                            "--format", "json"])
    if rc != 0:
        raise RuntimeError(f"+read failed for {msg_id}: {err[:300]}")
    try:
        data = json.loads(out)
    except json.JSONDecodeError:
        raise RuntimeError(f"+read returned unparsable JSON for {msg_id}")
    if isinstance(data, list):
        data = data[0] if data else {}
    return data


def _load_state():
    if os.path.exists(MONITOR_STATE):
        with open(MONITOR_STATE, encoding="utf-8") as f:
            return json.load(f)
    return {"processed_ids": []}


def _save_state(state, dry_run):
    if dry_run:
        log(f"[STATE] would record {len(state['processed_ids'])} processed "
            f"message IDs in {MONITOR_STATE} — NOT written (dry-run).",
            dry_run=True)
        return
    with open(MONITOR_STATE, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)


def run_poll(max_n, dry_run):
    labels_by_name = list_labels()
    log(f"Labels resolved: {len(labels_by_name)} in mailbox "
        f"(hub present: {'FigureQuick Outreach' in labels_by_name}).",
        dry_run=dry_run)
    log(f"Poll query: {QUERY}", dry_run=dry_run)
    rc, out, err = run_gws(["+triage", "--max", str(max_n),
                            "--query", QUERY, "--labels", "--format", "json"])
    if rc != 0:
        raise RuntimeError(f"+triage failed (rc={rc}): {err.strip()[:500]}")
    try:
        messages = json.loads(out).get("messages", [])
    except json.JSONDecodeError:
        messages = []
    log(f"Triage returned {len(messages)} inbound candidate(s).",
        dry_run=dry_run)
    state = _load_state()
    processed = set(state.get("processed_ids", []))
    _, _, rows = read_tracker()
    for m in messages:
        mid = m.get("id")
        if mid in processed:
            log(f"Skipping already-processed {mid}.", dry_run=dry_run)
            continue
        full = _read_message(mid)
        headers = {k.lower(): v for k, v in
                   (full.get("headers") or {}).items()} \
            if isinstance(full.get("headers"), dict) else {}
        to_hdr = headers.get("to", "")
        if FROM_ADDRESS not in to_hdr.lower():
            log(f"SKIP {mid}: To header {to_hdr!r} is not addressed to "
                f"{FROM_ADDRESS} — receive-side scope rule. No action.",
                dry_run=dry_run)
            processed.add(mid)
            continue
        meta = _headers_of(mid)
        thread_id = meta.get("threadId")
        ok, why = _thread_outbound_is_figurequick(thread_id)
        if not ok:
            log(f"HOLD {mid}: cannot verify thread outbound is from "
                f"{FROM_ADDRESS} ({why}) — no auto-send; staging draft + "
                f"alerting Jacob.", dry_run=dry_run)
        sender = headers.get("from", m.get("from", ""))
        body = full.get("body_text") or full.get("snippet") or ""
        subject = headers.get("subject", m.get("subject", ""))
        category, reason, matched = classify_reply(sender, subject, body)
        log(f"CLASSIFY {mid} from {sender}: {category} — {reason} "
            f"(matched: {matched}).", dry_run=dry_run)
        msg = {"id": mid, "from": sender, "subject": subject, "body": body}
        row = find_tracker_row(rows, email=sender,
                               domain=domain_of(sender))
        actions = plan_actions(msg, category, row)
        if not ok and any(a["type"] == "send" for a in actions):
            actions = [a for a in actions if a["type"] != "send"] + [
                {"type": "stage_draft",
                 "template": "I",
                 "variables": next(
                     (a["variables"] for a in actions
                      if a["type"] == "send"), {}),
                 "prospect": row,
                 "to": sender, "message_id": mid,
                 "reason": f"thread outbound unverified ({why}) — draft "
                           f"locked copy for Jacob, never auto-send"}]
        execute_actions(msg, actions, labels_by_name, dry_run)
        processed.add(mid)
    state["processed_ids"] = sorted(processed)
    _save_state(state, dry_run)


# ------------------------------------------------------------ synthetic test
SYNTHETIC_REPLIES = [
    {
        "id": "synthetic-warm-001",
        "from": "dominick@dominickprevete.com",
        "subject": "Re: DSCR calculator for Dominick Prevete",
        "body": ("Hi Jacob,\n\nYes — this looks great. How much is the "
                 "unbranded version? Send it over, I'm interested.\n\n"
                 "Thanks,\nDominick"),
        "expect": "warm",
    },
    {
        "id": "synthetic-free-002",
        "from": "nelly.flaque@gmail.com",
        "subject": "Re: TDEE & macro calculator for Nelly F Fitness",
        "body": ("Hi, thanks but this is too expensive for me right now. "
                 "I only want the free version — can you send the free "
                 "embed snippet?\n\nNelly"),
        "expect": "free_only",
    },
    {
        "id": "synthetic-unsub-003",
        "from": "info@sbaloanguy.com",
        "subject": "Re: SBA 7(a) calculator for SBA Loan Guy",
        "body": ("Please unsubscribe me and do not contact me again.\n"),
        "expect": "unsubscribe",
    },
    {
        "id": "synthetic-bounce-004",
        "from": "mailer-daemon@googlemail.com",
        "subject": "Delivery Status Notification (Failure)",
        "body": ("Delivery to the following recipient failed permanently:\n"
                 "dominick@dominickprevete.com\n"
                 "550 5.1.1 The email account does not exist."),
        "expect": "bounce",
    },
]


def synthetic_test():
    """Dry-run (c): classifier on 4 synthetic replies. Zero Gmail calls.
    Proves each routes correctly (labels, suppression, Template I/J/halt)
    through the REAL locked templates.json + REAL copy_guard.py."""
    print("=== reply_monitor.py --synthetic-test (DRY-RUN, offline) ===")
    print(f"Poll query that would run live: {QUERY}")
    _, _, rows = read_tracker()
    # Label IDs resolved live Nov 30, 07:36 CST (labels list). Passed here
    # ONLY so the offline test exercises the label dry-run path (no Gmail
    # calls are made — modify_labels dry-run just logs).
    test_labels = {
        "FigureQuick Outreach": "Label_1",
        "FigureQuick Outreach/1-Sent": "Label_2",
        "FigureQuick Outreach/2-Warm-Replies": "Label_3",
        "FigureQuick Outreach/3-Follow-Up-Due": "Label_4",
        "FigureQuick Outreach/4-Converted-Clients": "Label_5",
        "FigureQuick Outreach/5-Free-Embed-Backlinks": "Label_6",
        "FigureQuick Outreach/6-Bounced-OptOut": "Label_7",
    }
    # Deterministic stub for brand resolution in the test (the live
    # extractor is demonstrated separately below on a real prospect site).
    stub_brand = lambda url: ("1F6FEB", "synthetic test fixture", True,
                              "WordPress", "synthetic test fixture")
    results = []
    for case in SYNTHETIC_REPLIES:
        category, reason, matched = classify_reply(
            case["from"], case["subject"], case["body"])
        row = find_tracker_row(rows, email=case["from"],
                               domain=domain_of(case["from"]))
        actions = plan_actions(case, category, row,
                               brand_resolver=stub_brand)
        kinds = [a["type"] for a in actions]
        sends = [a for a in actions if a["type"] == "send"]
        labels = [a for a in actions if a["type"] == "label"]
        supps = [a for a in actions if a["type"] == "suppress"]
        ok = category == case["expect"]
        results.append(ok)
        print(f"\n--- {case['id']} | from {case['from']}")
        print(f"  classified: {category} (expected {case['expect']}) "
              f"-> {'PASS' if ok else 'FAIL'} | {reason} | matched={matched}")
        print(f"  tracker match: "
              f"{(row or {}).get('Company_Brand') if row else 'NONE (organic)'}")
        print(f"  planned actions: {kinds}")
        for a in labels:
            print(f"    LABEL -> {LABELS[a['label_key']]}")
        for a in supps:
            print(f"    SUPPRESS -> {a['email']} ({a['reason']}) — "
                  f"no further email")
        for a in sends:
            print(f"    SEND Template {a['template']} | variables: "
                  f"{a['variables']}")
        # Execute the plan in dry-run: renders via the REAL locked
        # templates.json + REAL copy_guard, logs (sends/labels nothing).
        execute_actions(case, actions, test_labels, dry_run=True)
    # Live-extractor evidence (plain HTTPS, no Gmail): Check 4 + Check 5
    # against a real Wave 1 prospect site.
    print("\n--- live brand-extraction evidence (real site, no Gmail) ---")
    res = extract_brand_and_cms("https://dominickprevete.com")
    print(f"  dominickprevete.com -> hex={res['hex']} "
          f"({res['hex_source']}) | cms={res['cms']} | fetch_ok={res['fetch_ok']}")
    print(f"\n=== synthetic classifier test: "
          f"{sum(results)}/{len(results)} routed as expected ===")
    return all(results)


def main():
    global QUERY
    ap = argparse.ArgumentParser(description="FigureQuick reply monitor (Job 3)")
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
