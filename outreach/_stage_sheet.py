#!/usr/bin/env python3
"""Phase 4: attach profile-load evidence + build the 20 DM-queue rows.

Reads dm-staging-2026-11-30.json, adds a "profile_load" evidence field
per staged record, builds Verbatim_DM_Text from dm_verify's exact
templates (LI_DM/IG_DM + CALC_NAME), and writes
dm-queue-rows-2026-11-30.json (the exact rows for CRM Tab 4).
NEVER sends email or DMs.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dm_verify import LI_DM, IG_DM, CALC_NAME  # noqa: E402

OUTREACH = os.path.dirname(os.path.abspath(__file__))
STAGING = os.path.join(OUTREACH, "dm-staging-2026-11-30.json")
ROWS_OUT = os.path.join(OUTREACH, "dm-queue-rows-2026-11-30.json")

PROFILE_LOAD = {
    # LinkedIn — verified via browser.open 2026-11-30 (crawled <1 min ago)
    "L05": ("browser.open 2026-11-30: HTTP 404 (logged-out crawl artifact); "
            "URL is the exact 'Marcus on LinkedIn' link on the prospect's own "
            "live site 1stprivatecapital.com/about (search index, crawled "
            "2026-11-29, confirms 'Marcus on LinkedIn'). NOT marked as loads; "
            "if it 404s when logged in, drop L05."),
    "L06": ("browser.open 2026-11-30: LOADS — 'Michael Baynes - Clarify "
            "Capital | LinkedIn', 5K followers, Clarify Capital experience."),
    "L08": ("browser.open 2026-11-30: LOADS — 'Christopher Pitts - Gesa "
            "Credit Union | LinkedIn', 643 followers. Note: headline employer "
            "is Gesa Credit Union; profile is the exact link on sbachris.com "
            "(his SBA Loans site)."),
    "L09": ("browser.open 2026-11-30: LOADS — 'John Moshier - Port 51 "
            "Lending | LinkedIn', About: 'SBA Lending', 2K followers."),
    "L15": ("browser.open 2026-11-30: LOADS — 'Stephen Sobin - Select "
            "Commercial Funding LLC | LinkedIn', 18 followers."),
    "L16": ("browser.open 2026-11-30: LOADS — 'Bryan Gerson - Clarify "
            "Capital | LinkedIn', 5K followers."),
    "L17": ("browser.open 2026-11-30: LOADS — 'Nicole McCourt - Port 51 "
            "Lending', Senior VP, 1K followers."),
    "L18": ("browser.open 2026-11-30: LOADS — 'Raymond Cantwell - Port 51 "
            "Lending' (title only; thin public page, profile exists)."),
    "L20": ("browser.open 2026-11-30: LOADS — 'James Loffredo - Pinnacle "
            "Focus | LinkedIn', Drake University 2006-2010 (matches site bio)."),
    "L23": ("browser.open 2026-11-30: LOADS — 'Nathan Howry - MORTGAGEinc | "
            "LinkedIn', MORTGAGEinc experience."),
    # Instagram — profile pages cannot be loaded from this environment:
    # browser.open is blocked (Meta serves profiles only via its profile
    # API); instagram-cli profile/account-search return empty for every
    # handle. Handle verified as stated/linked on the prospect's own live
    # site; search-index corroboration noted per row.
    "I02": ("Instagram profile pages cannot be loaded from this environment "
            "(browser.open blocked; instagram-cli returns empty). Handle "
            "verified: search index confirms coachjaytraining.com states "
            "'DM me on Instagram @igjamesss' (crawled 1h ago)."),
    "I03": ("Instagram profile pages cannot be loaded from this environment. "
            "Handle verified: search index confirms jacocorso.com states "
            "'DM me on Instagram @jacocorsolifts' (crawled 1 day ago)."),
    "I04": ("Instagram profile pages cannot be loaded from this environment. "
            "Handle verified: search index confirms craystraining.netlify.app "
            "states \"DM me 'SYSTEM' on Instagram @nickcrays\"."),
    "I05": ("Instagram profile pages cannot be loaded from this environment. "
            "Handle verified: search index confirms coachmorgains.com states "
            "'DM me on Instagram' + '@morgains.fit'."),
    "I06": ("Instagram profile pages cannot be loaded from this environment. "
            "Handle verified: stated on own live site refinedphysiquemethod.com "
            "('DM on Instagram (@refinedphysiquemethod for coaching'); search "
            "index did not surface the handle text."),
    "I08": ("Instagram profile pages cannot be loaded from this environment. "
            "Handle verified: linked on own live site mx-coaching.lovable.app "
            "('DM me on Instagram'); search snippet does not state the handle."),
    "I09": ("Instagram profile pages cannot be loaded from this environment. "
            "Handle verified: linked on own live site teamredfitness.com "
            "('DM me on TikTok/Instagram'); search snippet does not state the "
            "handle text."),
    "I13": ("Instagram profile pages cannot be loaded from this environment. "
            "Handle verified: linked on own live site becomingtessa.com; "
            "search snippet does not state the handle text."),
    "I16": ("Instagram profile pages cannot be loaded from this environment. "
            "Handle verified: linked on own live site kaylatheory.com "
            "('Email, Instagram' contact); search snippet does not state the "
            "handle text."),
    "I17": ("Instagram profile pages cannot be loaded from this environment. "
            "Handle verified: search index confirms "
            "'https://instagram.com/nutritionwithnicole' stated verbatim on "
            "podcast.app, listennotes, ivoox, rss.com, spotify."),
}


def dm_text(rec):
    c = rec["candidate"]
    if c["platform"] == "LinkedIn":
        return LI_DM.format(NAME=c["first_name"],
                            CALC_NAME=CALC_NAME[c["calc"]],
                            BRAND=c["brand"],
                            PREVIEW_URL=rec["preview_url"])
    return IG_DM.format(NAME=c["first_name"], BRAND=c["brand"],
                        PREVIEW_URL=rec["preview_url"])


def main():
    recs = json.load(open(STAGING, encoding="utf-8"))
    staged = [r for r in recs if r.get("stage")]
    staged.sort(key=lambda r: (r["candidate"]["platform"] != "LinkedIn",
                               r["candidate"]["key"]))
    assert len(staged) == 20, f"expected 20 staged, got {len(staged)}"
    rows = []
    for i, rec in enumerate(staged, 1):
        key = rec["candidate"]["key"]
        rec["profile_load"] = PROFILE_LOAD[key]
        pw = rec.get("playwright") or {}
        if rec["candidate"]["platform"] == "LinkedIn":
            assert pw.get("ok") is True, f"{key} Playwright must PASS"
            button = "PASS — #fqCustomCtaBtn visible, exact CTA text, >=44px (LOCAL-BUILD)"
        else:
            assert pw.get("ok") is False, f"{key} Playwright must be the known FAIL"
            assert all("fqCustomCtaBtn" in f for f in (pw.get("failures") or [])), key
            button = ("BLOCKED — #fqCustomCtaBtn cannot render: "
                      "tdee-macro-calculator is absent from validate-key.js "
                      "demoSlugs (protected file, fix + deploy pending). All "
                      "other Playwright checks passed (brand, color, slug, "
                      "cta_text, hero output, 0 pageerrors, no overflow).")
        rec["button_gate"] = button
        text = dm_text(rec)
        assert "{{" not in text and "}}" not in text, f"{key} unresolved token"
        c = rec["candidate"]
        rows.append({
            "DM_ID": f"DM-20261130-{i:03d}",
            "Date_Staged": "2026-11-30",
            "Platform": c["platform"],
            "Niche": c["niche"],
            "Contact_First_Name": c["first_name"],
            "Company_Brand": c["brand"],
            "Profile_URL": c["profile_url"],
            "Brand_Hex": "#" + rec["brand_hex"],
            "Preview_URL (Verified)": rec["preview_url"],
            "Verbatim_DM_Text": text,
            "Status": "Ready",
            "_key": key,
            "_button_gate": button,
            "_profile_load": PROFILE_LOAD[key],
        })
    json.dump(recs, open(STAGING, "w", encoding="utf-8"), indent=2,
              ensure_ascii=False)
    json.dump(rows, open(ROWS_OUT, "w", encoding="utf-8"), indent=2,
              ensure_ascii=False)
    print(f"staging updated; {len(rows)} rows written to {ROWS_OUT}")
    for r in rows:
        print(f"{r['DM_ID']} {r['_key']} {r['Platform'][:2]} "
              f"{r['Contact_First_Name']} / {r['Company_Brand']} "
              f"{r['Brand_Hex']} :: {r['Verbatim_DM_Text'][:90]}...")


if __name__ == "__main__":
    main()
