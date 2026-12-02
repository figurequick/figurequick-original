#!/usr/bin/env python3
"""Apply the 2026-11-21 spelling/grammar audit fixes to FigureQuick sources.

Scope: keyword-data/*.json, build_catalog.py, site/*.html, site/home.js,
netlify/functions/lib.js. Prints a per-replacement report; writes a JSON log.
Backups live in hidden_files/audit-fix-backup-2026-11-21/.

Phrase replacements run first (exact strings), then UK->US word replacements
(word-boundary, case-preserving). "investment adviser" is deliberately NOT
touched: it is the legal term of art under the US Investment Advisers Act.
"""
import json
import os
import re
import sys

ROOT = os.path.expanduser("~/workspace/feepilot-calcvault")

# --- exact phrase replacements (old -> new) ---
PHRASES = [
    ("MERCHANTIBILITY", "MERCHANTABILITY"),
    ("FIGUREQUICK &amp; FIGUREQUICK", "FIGUREQUICK"),
    ("lender, adviser, CPA firm", "lender, advisor, CPA firm"),
    ("$9/month", "$9/mo"),
    ("$29/month", "$29/mo"),
    ("$79/month", "$79/mo"),
    ("$90/year", "$90/yr"),
    ("$290/year", "$290/yr"),
    ("$790/year", "$790/yr"),
    ("$4.99/month", "$4.99/mo"),
    ("$4.99 / month", "$4.99/mo"),
    ("$9 / month", "$9/mo"),
    ("$29 / month", "$29/mo"),
    ("$79 / month", "$79/mo"),
    ("period:'/ month'", "period:'/mo'"),
    ("period:'/ year'", "period:'/yr'"),
    ('class="wl-price-period">/ month</span>', 'class="wl-price-period">/mo</span>'),
    ("sitewide", "site-wide"),
    ("Private - runs in browser", "Private — runs in browser"),
    ("devine formula", "Devine formula"),
    # fee'd -> charged a fee / incurs the fee
    ("the shipping billed to the customer is fee'd as well as the price",
     "the shipping billed to the customer is charged a fee as well as the price"),
    ("shipping charged to the buyer is fee'd,",
     "shipping charged to the buyer also incurs the fee,"),
    # BMI / VAT FAQ word order
    ("Yes — this BMI calculator UK users can use with metric or imperial units:",
     "Yes — UK users can use this BMI calculator with metric or imperial units:"),
    ("Yes — this VAT calculator UK users can use with the UK standard rate",
     "Yes — UK users can use this VAT calculator with the UK standard rate"),
]

# --- UK -> US word map (whole words, case-preserving) ---
WORDS = {
    "favour": "favor", "favours": "favors", "favourable": "favorable",
    "favouring": "favoring",
    "instalment": "installment", "instalments": "installments",
    "kilometre": "kilometer", "kilometres": "kilometers",
    "metre": "meter", "metres": "meters",
    "centimetre": "centimeter", "centimetres": "centimeters",
    "litre": "liter", "litres": "liters",
    "millimetre": "millimeter", "millimetres": "millimeters",
    "millilitre": "milliliter", "millilitres": "milliliters",
    "fulfilment": "fulfillment",
    "annualised": "annualized", "annualising": "annualizing",
    "amortisation": "amortization", "amortise": "amortize",
    "amortised": "amortized", "amortising": "amortizing",
    "travelling": "traveling", "travelled": "traveled",
    "traveller": "traveler", "travellers": "travelers",
    "labour": "labor",
    "centre": "center",
    "cheque": "check", "paycheque": "paycheck",
    "enrolment": "enrollment",
    "summarise": "summarize", "summarising": "summarizing",
    "summarises": "summarizes", "summarised": "summarized",
    "neighbour": "neighbor", "neighbouring": "neighboring",
    "neighbourhood": "neighborhood",
    "jewellery": "jewelry",
    "tyre": "tire", "tyres": "tires",
    "honour": "honor", "honours": "honors",
    "maths": "math",
    "optimise": "optimize", "optimising": "optimizing", "optimised": "optimized",
    "recognise": "recognize", "recognising": "recognizing",
    "recognised": "recognized",
    "unrealised": "unrealized", "unrealise": "unrealize",
    "itemise": "itemize", "itemising": "itemizing", "itemised": "itemized",
    "factorisation": "factorization",
    "normalised": "normalized", "normalise": "normalize",
    "capitalisation": "capitalization", "capitalise": "capitalize",
    "labelled": "labeled", "labelling": "labeling",
}

WORD_RES = []
for uk, us in WORDS.items():
    pat = re.compile(r"\b" + re.escape(uk) + r"\b", re.I)

    def _repl(m, us=us):
        w = m.group(0)
        if w.isupper():
            return us.upper()
        if w[0].isupper():
            return us[0].upper() + us[1:]
        return us

    WORD_RES.append((uk, us, pat, _repl))

# 7-day money-back badge -> full phrase (unless already followed by " guarantee")
BADGE_RE = re.compile(r"7-day money-back(?! guarantee)")

TARGETS = []
for f in sorted(os.listdir(os.path.join(ROOT, "keyword-data"))):
    if f.endswith(".json"):
        TARGETS.append(os.path.join(ROOT, "keyword-data", f))
TARGETS.append(os.path.join(ROOT, "build_catalog.py"))
for f in sorted(os.listdir(os.path.join(ROOT, "site"))):
    if f.endswith(".html"):
        TARGETS.append(os.path.join(ROOT, "site", f))
TARGETS.append(os.path.join(ROOT, "site", "home.js"))
TARGETS.append(os.path.join(ROOT, "netlify", "functions", "lib.js"))

report = {}
total = 0
for path in TARGETS:
    with open(path, encoding="utf-8", errors="replace") as fh:
        text = fh.read()
    orig = text
    changes = {}
    for old, new in PHRASES:
        n = text.count(old)
        if n:
            text = text.replace(old, new)
            changes[f"phrase:{old[:40]}"] = changes.get(f"phrase:{old[:40]}", 0) + n
    for uk, us, pat, repl in WORD_RES:
        text, n = pat.subn(repl, text)
        if n:
            changes[f"word:{uk}->{us}"] = changes.get(f"word:{uk}->{us}", 0) + n
    text, n = BADGE_RE.subn("7-day money-back guarantee", text)
    if n:
        changes["badge:7-day money-back"] = changes.get("badge:7-day money-back", 0) + n
    if text != orig:
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        report[os.path.relpath(path, ROOT)] = changes
        total += sum(changes.values())

print(f"files changed: {len(report)}")
print(f"total replacements: {total}")
grand = {}
for f, ch in report.items():
    for k, v in ch.items():
        grand[k] = grand.get(k, 0) + v
for k in sorted(grand, key=lambda k: -grand[k]):
    print(f"{grand[k]:5d}  {k}")
with open(os.path.join(ROOT, "hidden_files", "audit-fix-report-2026-11-21.json"),
          "w", encoding="utf-8") as fh:
    json.dump(report, fh, indent=1)
print("detail log: hidden_files/audit-fix-report-2026-11-21.json")
