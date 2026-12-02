#!/usr/bin/env python3
"""Integrate Wave-1 brand/preview proof (Nov 30, 2026) into the local CRM mirror.
Updates prospect-tracker.csv rows W1-001..W1-010 with verified Brand_Hex, source,
CMS, gap note, color preview URL, HTTP 200, Visual PASS. Statuses are NOT flipped
to ready_to_send: the CONV order (Nov 30) adds the #fqCustomCtaBtn to the preview
gate, so passers stay staged_verified until the CTA-button re-verification after
CONV Phase 1/3. Matt stays held_already_contacted. Casey stays staged (no hex).
Mirror the same values to the Google Sheet (1_Prospects_Pipeline, rows 2-11).
"""
import csv, sys

PATH = "/home/hatch/workspace/feepilot-calcvault/outreach/prospect-tracker.csv"

DATA = {
    # id: (hex, hex_source, cms, gap, preview_url)
    "W1-002": ("059669",
        "Site's own --accent-dark (live CTA --accent #10B981 failed 3:1 at 2.54; contrast 3.77)",
        "Custom", "Already has a live mortgage payment calculator on the homepage",
        "https://figurequick.com/white-label.html?brand=Brandon%20Huynh&calc=mortgage&color=059669"),
    "W1-003": ("8A6A1F",
        "Site's own --pp-gold-dark (live CTA gold #C9A44C failed 3:1 at 2.36; contrast 5.05)",
        "Custom", "Already has a /calculators hub",
        "https://figurequick.com/white-label.html?brand=Dominick%20Prevete&calc=dscr&color=8A6A1F"),
    "W1-004": ("E05414",
        "WordPress/Astra .ast-button bg = --ast-global-color-0 (contrast 3.85)",
        "WordPress", "Already has /mortgage-calculator/ and /calculators/ pages",
        "https://figurequick.com/white-label.html?brand=Matt%20Mergo&calc=dscr&color=E05414"),
    "W1-005": ("DA2128",
        "Webflow .button-primary background-color #DA2128 (contrast 4.97)",
        "Webflow", "No calculator on site (0 mentions)",
        "https://figurequick.com/white-label.html?brand=SBA%20Loan%20Guy&calc=sba-loan&color=DA2128"),
    "W1-006": ("0A66C2",
        ".btn-primary { background: var(--blue); } --blue: #0A66C2 (contrast 5.69)",
        "Custom", "No calculator on site",
        "https://figurequick.com/white-label.html?brand=Adelante%20Group&calc=sba-loan&color=0A66C2"),
    "W1-007": ("B75000",
        "Site's own --color-amber-700 (live CTA amber #F99C00 failed 3:1 at 2.15; contrast 5.05)",
        "Custom", "Already has free FIRE calculators",
        "https://figurequick.com/white-label.html?brand=The%20FIRE%20Pathway&calc=coast-fire&color=B75000"),
    "W1-008": ("B8862A",
        "Site's own active-state gold active:bg-[#B8862A] (live CTA gold #AE9877 failed 3:1 at 2.78; contrast 3.24)",
        "Custom", "Already has a Calculators & Tools section",
        "https://figurequick.com/white-label.html?brand=FatFIRE&calc=coast-fire&color=B8862A"),
    "W1-009": ("C85400",
        "Site's own --orange-dim (.btn orange #FF6B00 failed 3:1 at 2.86; contrast 4.45)",
        "Custom", "Links out to calculator.net for macros",
        "https://figurequick.com/white-label.html?brand=Gut%20Check%20Coaching&calc=tdee-macro&color=C85400"),
    "W1-010": ("293B97",
        "Wix 'TRY THE CALCULATOR' button bg #293B97 (contrast 9.69)",
        "Wix", "Already has a /macro-calculator page",
        "https://figurequick.com/white-label.html?brand=Nelly%20F%20Fitness&calc=tdee-macro&color=293B97"),
}

PASS_NEXT = "Re-verify preview with &cta_text + #fqCustomCtaBtn after CONV Phase 1 deploy; then flip to ready_to_send"
PASS_NOTE = "Wave-1 proof Nov 30: Brand_Hex + CMS + Playwright PASS (1280+390, 0 errors, 0 overflow). Held at staged_verified pending CTA-button re-verification (CONV P1/P3)."

def main():
    rows = list(csv.DictReader(open(PATH, encoding="utf-8")))
    fields = list(rows[0].keys())
    assert len(fields) == 28, fields
    by_id = {r["Prospect_ID"]: r for r in rows}
    for pid, (hexv, src, cms, gap, url) in DATA.items():
        r = by_id[pid]
        r["Brand_Hex"] = hexv
        r["Brand_Hex_Source"] = src
        r["Brand_Hex_Verified"] = "TRUE"
        r["CMS_Platform"] = cms
        r["Gap_Intel_Note"] = gap
        r["Preview_URL"] = url
        r["Preview_HTTP_200"] = "200"
        r["Preview_Visual_Verified"] = "PASS"
        if pid == "W1-004":
            r["Next_Action"] = "HELD — already contacted Nov 20; DSCR follow-up only if Jacob approves"
        else:
            r["Next_Action"] = PASS_NEXT
        r["Notes"] = (r["Notes"].rstrip() + " | " + PASS_NOTE) if r["Notes"].strip() else PASS_NOTE
    casey = by_id["W1-001"]
    casey["Next_Action"] = "Retry Brand_Hex when Sucuri wall lifts (site unreachable Nov 30)"
    casey["Notes"] = (casey["Notes"].rstrip() + " | Wave-1 proof Nov 30: FAIL — loanguide.com behind Sucuri captcha wall (HTTP 202); no hex verified, no color guessed.") if casey["Notes"].strip() else "Wave-1 proof Nov 30: FAIL — loanguide.com behind Sucuri captcha wall (HTTP 202); no hex verified, no color guessed."
    with open(PATH, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    print("CSV updated:", PATH)
    for pid in ["W1-001"] + sorted(DATA):
        r = by_id[pid]
        print(f"{pid} | hex={r['Brand_Hex'] or '-'} verified={r['Brand_Hex_Verified']} cms={r['CMS_Platform'] or '-'} visual={r['Preview_Visual_Verified'] or '-'} status={r['Status']}")

if __name__ == "__main__":
    main()
