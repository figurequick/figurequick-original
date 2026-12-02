#!/usr/bin/env python3
"""Phase 4 DM-queue verification driver (CONV 2026-11-30, staging only).

Reuses research_prospects.py CHECKS (fetch_site, decision-maker,
extract_brand_color, build_preview_url, HTTP 200, run_playwright_check)
without modifying that file or any sender. NEVER sends email or DMs.
Writes outreach/dm-staging-2026-11-30.json (per-candidate evidence).
"""
import csv
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import research_prospects as rp

OUTREACH = os.path.dirname(os.path.abspath(__file__))
CANDIDATES = os.path.join(OUTREACH, "dm_candidates_2026-11-30.json")
OUT = os.path.join(OUTREACH, "dm-staging-2026-11-30.json")

CALC_NAME = {
    "sba-loan": "SBA 7(a) Loan calculator",
    "dscr": "DSCR calculator",
    "mortgage": "Mortgage calculator",
    "tdee-macro": "Male/Female TDEE & Macro calculator",
}

LI_DM = ("Hey {NAME} \u2014 built a quick live preview of an unbranded "
         "{CALC_NAME} in {BRAND}'s colors with a booking CTA button right "
         "below the result: {PREVIEW_URL} \u2014 want the embed code to "
         "test free for 14 days?")
IG_DM = ("Hey {NAME}! Put together a quick live preview of a Male/Female "
         "TDEE & Macro calculator in {BRAND}'s colors with a coaching CTA "
         "button underneath: {PREVIEW_URL} \u2014 want me to send the "
         "embed code to test free for 14 days?")


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


def load_dedup():
    emails, domains, brands, names = set(), set(), set(), set()
    for path in ("prospect-tracker.csv", "suppression.csv",
                 "research-candidates-2026-11-30.csv"):
        p = os.path.join(OUTREACH, path)
        if not os.path.exists(p):
            continue
        for row in csv.DictReader(open(p, encoding="utf-8")):
            if row.get("Email"):
                emails.add(row["Email"].strip().lower())
            for col in ("Website_URL", "Domain"):
                u = row.get(col) or ""
                if u:
                    host = rp.root_domain(
                        __import__("urllib.parse", fromlist=["urlparse"])
                        .urlparse(u if "://" in u else "https://" + u).netloc)
                    if host:
                        domains.add(host)
            if row.get("Company_Brand"):
                brands.add(norm(row["Company_Brand"]))
            for col in ("Contact_Full_Name", "Company_Brand"):
                if row.get(col):
                    names.add(norm(row[col]))
    return emails, domains, brands, names


def profile_links(pages, platform):
    found = []
    pat = (r"https?://(?:www\.)?linkedin\.com/in/[\w\-%.]+" if platform == "LinkedIn"
           else r"https?://(?:www\.)?instagram\.com/[\w.]+/?")
    for html in pages.values():
        for m in re.findall(pat, html, re.I):
            u = m.rstrip("/").split("?")[0]
            if u not in found:
                found.append(u)
    return found


PLACEHOLDER_NAMES = {"Axis", "Trifecta", "Peak"}


def verify_candidate(c, dedup):
    emails, domains, brands, names = dedup
    rec = {"candidate": c, "checks": {}, "stage": False}
    domain = c["domain"]
    rd = rp.root_domain(domain)
    if rd in domains:
        rec["checks"]["dedup"] = f"FAIL: domain {rd} already in tracker/suppression/candidates"
        return rec
    if norm(c["brand"]) in brands:
        rec["checks"]["dedup"] = f"FAIL: brand {c['brand']!r} already known"
        return rec
    if norm(c["full_name"]) in names:
        rec["checks"]["dedup"] = f"FAIL: name {c['full_name']!r} already known"
        return rec
    rec["checks"]["dedup"] = "PASS: domain/brand/name not in tracker, suppression, or candidates"
    pages, captcha = rp.fetch_site(domain)
    if not captcha and not pages:
        # transient egress/proxy failures happen (cf. L01/L03 first run);
        # one retry before calling the site unreachable.
        pages, captcha = rp.fetch_site(domain)
        if pages:
            rec["checks"]["site_retry"] = "INFO: site reachable on 2nd fetch attempt"
    # extra known pages (exact URLs from search results, e.g. a real
    # /about page when the generic /about path is a different page)
    for extra in c.get("extra_pages") or []:
        status, html, final = rp.http_get(extra, timeout=20)
        if status == 200 and html and not rp.is_captcha_wall(status, html):
            pages[final] = html
            rec["checks"].setdefault(
                "extra_pages", f"fetched {extra} (HTTP 200)")
    if captcha:
        rec["checks"]["site"] = "FAIL: captcha wall (permanent skip, never retry)"
        rp.record_skip(domain, "captcha-wall")
        return rec
    if not pages:
        rec["checks"]["site"] = "FAIL: site unreachable (no HTTP 200 homepage/contact/about)"
        return rec
    rec["checks"]["site"] = f"PASS: fetched {len(pages)} page(s): {sorted(pages)}"
    home = next(iter(pages.values()))
    ok, ev = rp.check_decision_maker(domain, home)
    rec["checks"]["decision_maker"] = ("PASS: " + ev) if ok else ("FAIL: " + ev)
    if not ok:
        return rec
    # first name must be a real person's first name AND appear on any of
    # the prospect's own fetched pages (homepage, about, contact — not
    # homepage alone; team names live on /about for most broker sites)
    if c["first_name"] in PLACEHOLDER_NAMES:
        rec["checks"]["first_name"] = (
            f"FAIL: {c['first_name']!r} is a brand placeholder, not a "
            "verified personal first name — needs a named person from the site")
        return rec
    all_text = " ".join(re.sub(r"<[^>]+>", " ", h) for h in pages.values())
    if re.search(r"\b" + re.escape(c["first_name"]) + r"\b", all_text, re.I):
        rec["checks"]["first_name"] = (f"PASS: {c['first_name']!r} appears on "
                                       f"the prospect's own site "
                                       f"({len(pages)} page(s) fetched)")
    else:
        rec["checks"]["first_name"] = (f"FAIL: {c['first_name']!r} NOT found on "
                                       f"any fetched page of https://{domain}")
        return rec
    # profile link corroboration from the prospect's own site
    links = profile_links(pages, c["platform"])
    rec["site_profile_links"] = links
    known = (c.get("profile_url") or "").rstrip("/")
    if known:
        match = [u for u in links if u.rstrip("/").lower() == known.lower()]
        rec["checks"]["profile_link_on_site"] = (
            "PASS: site links the exact profile URL" if match else
            "INFO: site does not link this profile URL (profile URL verified "
            "from search-result source text instead)")
    elif links:
        # never take the first link blindly (L09 first run took a teammate's
        # profile): the slug/handle must contain the candidate's name.
        def _slug(u):
            u = u.rstrip("/").split("?")[0]
            last = [p for p in u.split("/") if p][-1].lower()
            return re.sub(r"[-_.]", "", last)
        want = norm(c["full_name"]).replace(" ", "")
        first = norm(c["first_name"])
        match = [u for u in links if want and want in _slug(u)]
        if not match:
            match = [u for u in links if first and first in _slug(u)]
        if match:
            c["profile_url"] = match[0]
            c["profile_url_source"] = (f"link on https://{domain} (own site) "
                                       f"matching {c['full_name']}")
            rec["checks"]["profile_link_on_site"] = (
                f"PASS: site links profile {match[0]} matching "
                f"{c['full_name']}")
        else:
            rec["checks"]["profile_link_on_site"] = (
                "FAIL: site links profiles but none matches "
                f"{c['full_name']}: {links}")
            return rec
    else:
        rec["checks"]["profile_link_on_site"] = (
            "FAIL: no profile URL supplied and none linked on site")
        return rec
    hex6, color_src, darkened = rp.extract_brand_color(pages, domain)
    if not hex6 and c.get("manual_hex"):
        # Manual fallback ONLY when Check 4 returns None AND the color was
        # verified by hand from the live site's own CSS (CTA button
        # background or --primary/--brand variable, CTA-first priority,
        # same WCAG >=3:1 darkening). Full provenance in manual_hex_source.
        orig = c["manual_hex"].upper()
        contrast = rp._contrast_vs_white(orig)
        if contrast >= 3.0:
            hex6, darkened = orig, False
        else:
            hex6, ok = rp._darken_to_contrast(orig)
            darkened = True
            if not ok:
                rec["checks"]["brand_hex"] = (
                    f"FAIL: manual #{orig} cannot reach 3:1 even darkened")
                return rec
        color_src = (f"MANUAL (Check 4 returned None): {c['manual_hex_source']} "
                     f"| original #{orig} contrast {contrast:.2f}"
                     + (f" -> darkened to #{hex6} for WCAG >=3:1"
                        if darkened else " (contrast >=3:1, no darkening)"))
    if not hex6:
        rec["checks"]["brand_hex"] = f"FAIL: {color_src}"
        return rec
    rec["brand_hex"] = hex6
    rec["brand_hex_source"] = color_src
    rec["brand_hex_darkened"] = darkened
    rec["checks"]["brand_hex"] = f"PASS: #{hex6} ({color_src})"
    site_brand = rp.company_brand_from(home, domain)
    rec["site_brand"] = site_brand
    brand = c["brand"]
    rec["brand_used"] = brand
    preview = rp.build_preview_url(brand, c["calc"], hex6)
    rec["preview_url"] = preview
    status = rp.check_live_http200(preview)
    rec["preview_http200"] = status
    rec["checks"]["preview_http200"] = (
        f"PASS: HTTP {status}" if status == 200 else f"FAIL: HTTP {status}")
    if status != 200:
        return rec
    rec["stage"] = True  # pending Playwright (run separately)
    return rec


def main():
    only = sys.argv[1] if len(sys.argv) > 1 else None
    cands = json.load(open(CANDIDATES, encoding="utf-8"))
    dedup = load_dedup()
    results = []
    if os.path.exists(OUT):
        results = json.load(open(OUT, encoding="utf-8"))
    done = {r["candidate"]["key"] for r in results}
    for c in cands:
        if only and c["key"] != only:
            continue
        if c["key"] in done:
            print(f"SKIP {c['key']} (already verified)")
            continue
        print(f"== {c['key']}: {c['full_name']} / {c['brand']} [{c['calc']}]")
        rec = verify_candidate(c, dedup)
        for k, v in rec["checks"].items():
            print(f"   {k}: {v}")
        results.append(rec)
        json.dump(results, open(OUT, "w", encoding="utf-8"), indent=2,
                  ensure_ascii=False)
    print(f"\nwrote {OUT} ({len(results)} records)")


if __name__ == "__main__":
    main()
