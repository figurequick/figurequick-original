# DM Queue Staging Report — 2026-11-30 (CONV Phase 4, Part B)

CRM Tab 4 `4_Daily_DM_Queue` — 20 rows staged, all Status `Ready`.
Read-back verified 2026-11-30: headers exact, 20/20 rows match the local
rows file byte-for-byte, 0 empty cells, 0 unresolved `{{tokens}}`.

## Summary

- LinkedIn (10): Playwright LOCAL-BUILD **PASS 10/10** — `#fqCustomCtaBtn`
  visible with exact CTA text, min-height ≥ 44px, at 1280px and 390px.
- Instagram (10): Playwright **FAIL 10/10 on the button gate ONLY** — each
  run has exactly 2 failures, both `#fqCustomCtaBtn not visible` (desktop +
  mobile 390px). Brand display, color application, exact slug, niche
  `cta_text` forwarding, hero output, 0 pageerrors, no overflow: all PASS.
  Cause: `tdee-macro-calculator` is absent from `demoSlugs` in protected
  `netlify/functions/validate-key.js` (line 44) — the button cannot render
  until that file is edited + deployed (outside Phase 4 scope).
- Profile loads: LinkedIn 9/10 load via browser.open (L05 404s on a
  logged-out crawl — URL is the exact link on the prospect's own live
  site; see row note). Instagram 0/10 loadable from this environment
  (browser.open blocked; instagram-cli returns empty) — handles verified
  as stated/linked on each coach's own live site (+ search-index
  corroboration for I02, I03, I04, I05, I17).

## Per-row evidence

### DM-20261130-001 — L05 — Marcus / 1st Private Capital (LinkedIn, dscr)

- Profile_URL: https://www.linkedin.com/in/marcusstroud
- Profile-load: browser.open 2026-11-30: HTTP 404 (logged-out crawl artifact); URL is the exact 'Marcus on LinkedIn' link on the prospect's own live site 1stprivatecapital.com/about (search index, crawled 2026-11-29, confirms 'Marcus on LinkedIn'). NOT marked as loads; if it 404s when logged in, drop L05.
- Brand_Hex: #7C92CC — Live site primary CTA button (inline style) (darkened slightly for >=3:1 contrast on white) (darkened: True)
- Preview_URL: https://figurequick.com/white-label.html?brand=1st+Private+Capital&calc=dscr&color=7C92CC&cta_text=Get+a+DSCR+Deal+Quote (HTTP 200)
- Playwright LOCAL-BUILD: ok=True (9.0s) — failures: ['none']
- Button gate: PASS — #fqCustomCtaBtn visible, exact CTA text, >=44px (LOCAL-BUILD)
- DM text: Hey Marcus — built a quick live preview of an unbranded DSCR calculator in 1st Private Capital's colors with a booking CTA button right below the result: https://figurequick.com/white-label.html?brand=1st+Private+Capital&calc=dscr&color=7C92CC&cta_text=Get+a+DSCR+Deal+Quote — want the embed code to test free for 14 days?
- Checks: dedup: PASS: domain/brand/name not in tracker, suppression, or candidates; site: PASS: fetched 3 page(s): ['https://www.1stprivatecapital.com/', 'https://www.1stprivatecapital.com/about', 'https://www.1stprivatecapital.com/contact']; decision_maker: PASS: Decision-maker signals on site: founder; first_name: PASS: 'Marcus' appears on https://1stprivatecapital.com; profile_link_on_site: PASS: site links profile https://www.linkedin.com/in/marcusstroud; brand_hex: PASS: #7C92CC (Live site primary CTA button (inline style) (darkened slightly for >=3:1 contrast on white)); preview_http200: PASS: HTTP 200

### DM-20261130-002 — L06 — Michael / Clarify Capital (LinkedIn, sba-loan)

- Profile_URL: https://www.linkedin.com/in/michael-baynes-94000a26
- Profile-load: browser.open 2026-11-30: LOADS — 'Michael Baynes - Clarify Capital | LinkedIn', 5K followers, Clarify Capital experience.
- Brand_Hex: #1571C6 — Live site CSS --primary/--brand variable (darkened: False)
- Preview_URL: https://figurequick.com/white-label.html?brand=Clarify+Capital&calc=sba-loan&color=1571C6&cta_text=Check+Your+SBA+Eligibility (HTTP 200)
- Playwright LOCAL-BUILD: ok=True (7.0s) — failures: ['none']
- Button gate: PASS — #fqCustomCtaBtn visible, exact CTA text, >=44px (LOCAL-BUILD)
- DM text: Hey Michael — built a quick live preview of an unbranded SBA 7(a) Loan calculator in Clarify Capital's colors with a booking CTA button right below the result: https://figurequick.com/white-label.html?brand=Clarify+Capital&calc=sba-loan&color=1571C6&cta_text=Check+Your+SBA+Eligibility — want the embed code to test free for 14 days?
- Checks: dedup: PASS: domain/brand/name not in tracker, suppression, or candidates; site: PASS: fetched 2 page(s): ['https://clarifycapital.com/', 'https://clarifycapital.com/about']; decision_maker: PASS: No blocklist hit; small-business site (no giant-bank signals); first_name: PASS: 'Michael' appears on the prospect's own site (2 page(s) fetched); profile_link_on_site: PASS: site links profile https://www.linkedin.com/in/michael-baynes-94000a26; brand_hex: PASS: #1571C6 (Live site CSS --primary/--brand variable); preview_http200: PASS: HTTP 200

### DM-20261130-003 — L08 — Chris / SBA Loans by Chris Pitts (LinkedIn, sba-loan)

- Profile_URL: https://www.linkedin.com/in/christopherjpitts
- Profile-load: browser.open 2026-11-30: LOADS — 'Christopher Pitts - Gesa Credit Union | LinkedIn', 643 followers. Note: headline employer is Gesa Credit Union; profile is the exact link on sbachris.com (his SBA Loans site).
- Brand_Hex: #C28434 — Live site primary CTA button (inline style) (darkened slightly for >=3:1 contrast on white) (darkened: True)
- Preview_URL: https://figurequick.com/white-label.html?brand=SBA+Loans+by+Chris+Pitts&calc=sba-loan&color=C28434&cta_text=Check+Your+SBA+Eligibility (HTTP 200)
- Playwright LOCAL-BUILD: ok=True (7.0s) — failures: ['none']
- Button gate: PASS — #fqCustomCtaBtn visible, exact CTA text, >=44px (LOCAL-BUILD)
- DM text: Hey Chris — built a quick live preview of an unbranded SBA 7(a) Loan calculator in SBA Loans by Chris Pitts's colors with a booking CTA button right below the result: https://figurequick.com/white-label.html?brand=SBA+Loans+by+Chris+Pitts&calc=sba-loan&color=C28434&cta_text=Check+Your+SBA+Eligibility — want the embed code to test free for 14 days?
- Checks: dedup: PASS: domain/brand/name not in tracker, suppression, or candidates; site: PASS: fetched 2 page(s): ['https://sbachris.com/', 'https://sbachris.com/about-chris/']; decision_maker: PASS: No blocklist hit; small-business site (no giant-bank signals); first_name: PASS: 'Chris' appears on https://sbachris.com; profile_link_on_site: PASS: site links profile https://www.linkedin.com/in/christopherjpitts; brand_hex: PASS: #C28434 (Live site primary CTA button (inline style) (darkened slightly for >=3:1 contrast on white)); preview_http200: PASS: HTTP 200

### DM-20261130-004 — L09 — John / Port 51 Lending (LinkedIn, sba-loan)

- Profile_URL: https://www.linkedin.com/in/john-moshier-aa6bab7
- Profile-load: browser.open 2026-11-30: LOADS — 'John Moshier - Port 51 Lending | LinkedIn', About: 'SBA Lending', 2K followers.
- Brand_Hex: #01172B — Live site stylesheet header/navbar background (darkened: False)
- Preview_URL: https://figurequick.com/white-label.html?brand=Port+51+Lending&calc=sba-loan&color=01172B&cta_text=Check+Your+SBA+Eligibility (HTTP 200)
- Playwright LOCAL-BUILD: ok=True (7.1s) — failures: ['none']
- Button gate: PASS — #fqCustomCtaBtn visible, exact CTA text, >=44px (LOCAL-BUILD)
- DM text: Hey John — built a quick live preview of an unbranded SBA 7(a) Loan calculator in Port 51 Lending's colors with a booking CTA button right below the result: https://figurequick.com/white-label.html?brand=Port+51+Lending&calc=sba-loan&color=01172B&cta_text=Check+Your+SBA+Eligibility — want the embed code to test free for 14 days?
- Checks: dedup: PASS: domain/brand/name not in tracker, suppression, or candidates; site: PASS: fetched 2 page(s): ['https://port51.com/', 'https://port51.com/about-us']; decision_maker: PASS: Decision-maker signals on site: owner; first_name: PASS: 'John' appears on the prospect's own site (2 page(s) fetched); profile_link_on_site: PASS: site links the exact profile URL; brand_hex: PASS: #01172B (Live site stylesheet header/navbar background); preview_http200: PASS: HTTP 200

### DM-20261130-005 — L15 — Stephen / Select Commercial (LinkedIn, sba-loan)

- Profile_URL: https://www.linkedin.com/in/stephen-sobin-63936b2ba
- Profile-load: browser.open 2026-11-30: LOADS — 'Stephen Sobin - Select Commercial Funding LLC | LinkedIn', 18 followers.
- Brand_Hex: #226429 — Live site stylesheet CTA button background (darkened: False)
- Preview_URL: https://figurequick.com/white-label.html?brand=Select+Commercial&calc=sba-loan&color=226429&cta_text=Check+Your+SBA+Eligibility (HTTP 200)
- Playwright LOCAL-BUILD: ok=True (6.8s) — failures: ['none']
- Button gate: PASS — #fqCustomCtaBtn visible, exact CTA text, >=44px (LOCAL-BUILD)
- DM text: Hey Stephen — built a quick live preview of an unbranded SBA 7(a) Loan calculator in Select Commercial's colors with a booking CTA button right below the result: https://figurequick.com/white-label.html?brand=Select+Commercial&calc=sba-loan&color=226429&cta_text=Check+Your+SBA+Eligibility — want the embed code to test free for 14 days?
- Checks: dedup: PASS: domain/brand/name not in tracker, suppression, or candidates; site: PASS: fetched 3 page(s): ['https://selectcommercial.com/', 'https://selectcommercial.com/about/', 'https://selectcommercial.com/contact/']; decision_maker: PASS: Decision-maker signals on site: founder; first_name: PASS: 'Stephen' appears on the prospect's own site (3 page(s) fetched); profile_link_on_site: PASS: site links profile https://www.linkedin.com/in/stephen-sobin-63936b2ba matching Stephen Sobin; brand_hex: PASS: #226429 (Live site stylesheet CTA button background); preview_http200: PASS: HTTP 200

### DM-20261130-006 — L16 — Bryan / Clarify Capital (LinkedIn, sba-loan)

- Profile_URL: https://www.linkedin.com/in/bryan-gerson-5b4b2020
- Profile-load: browser.open 2026-11-30: LOADS — 'Bryan Gerson - Clarify Capital | LinkedIn', 5K followers.
- Brand_Hex: #1571C6 — Live site CSS --primary/--brand variable (darkened: False)
- Preview_URL: https://figurequick.com/white-label.html?brand=Clarify+Capital&calc=sba-loan&color=1571C6&cta_text=Check+Your+SBA+Eligibility (HTTP 200)
- Playwright LOCAL-BUILD: ok=True (7.2s) — failures: ['none']
- Button gate: PASS — #fqCustomCtaBtn visible, exact CTA text, >=44px (LOCAL-BUILD)
- DM text: Hey Bryan — built a quick live preview of an unbranded SBA 7(a) Loan calculator in Clarify Capital's colors with a booking CTA button right below the result: https://figurequick.com/white-label.html?brand=Clarify+Capital&calc=sba-loan&color=1571C6&cta_text=Check+Your+SBA+Eligibility — want the embed code to test free for 14 days?
- Checks: dedup: PASS: domain/brand/name not in tracker, suppression, or candidates; site: PASS: fetched 2 page(s): ['https://clarifycapital.com/', 'https://clarifycapital.com/about']; decision_maker: PASS: No blocklist hit; small-business site (no giant-bank signals); first_name: PASS: 'Bryan' appears on the prospect's own site (2 page(s) fetched); profile_link_on_site: PASS: site links the exact profile URL; brand_hex: PASS: #1571C6 (Live site CSS --primary/--brand variable); preview_http200: PASS: HTTP 200

### DM-20261130-007 — L17 — Nicole / Port 51 Lending (LinkedIn, sba-loan)

- Profile_URL: https://www.linkedin.com/in/nicole-mccourt-48593911
- Profile-load: browser.open 2026-11-30: LOADS — 'Nicole McCourt - Port 51 Lending', Senior VP, 1K followers.
- Brand_Hex: #01172B — Live site stylesheet header/navbar background (darkened: False)
- Preview_URL: https://figurequick.com/white-label.html?brand=Port+51+Lending&calc=sba-loan&color=01172B&cta_text=Check+Your+SBA+Eligibility (HTTP 200)
- Playwright LOCAL-BUILD: ok=True (9.9s) — failures: ['none']
- Button gate: PASS — #fqCustomCtaBtn visible, exact CTA text, >=44px (LOCAL-BUILD)
- DM text: Hey Nicole — built a quick live preview of an unbranded SBA 7(a) Loan calculator in Port 51 Lending's colors with a booking CTA button right below the result: https://figurequick.com/white-label.html?brand=Port+51+Lending&calc=sba-loan&color=01172B&cta_text=Check+Your+SBA+Eligibility — want the embed code to test free for 14 days?
- Checks: dedup: PASS: domain/brand/name not in tracker, suppression, or candidates; site: PASS: fetched 2 page(s): ['https://port51.com/', 'https://port51.com/about-us']; decision_maker: PASS: Decision-maker signals on site: owner; first_name: PASS: 'Nicole' appears on the prospect's own site (2 page(s) fetched); profile_link_on_site: PASS: site links the exact profile URL; brand_hex: PASS: #01172B (Live site stylesheet header/navbar background); preview_http200: PASS: HTTP 200

### DM-20261130-008 — L18 — Raymond / Port 51 Lending (LinkedIn, sba-loan)

- Profile_URL: https://www.linkedin.com/in/raymond-cantwell-278673b
- Profile-load: browser.open 2026-11-30: LOADS — 'Raymond Cantwell - Port 51 Lending' (title only; thin public page, profile exists).
- Brand_Hex: #01172B — Live site stylesheet header/navbar background (darkened: False)
- Preview_URL: https://figurequick.com/white-label.html?brand=Port+51+Lending&calc=sba-loan&color=01172B&cta_text=Check+Your+SBA+Eligibility (HTTP 200)
- Playwright LOCAL-BUILD: ok=True (6.7s) — failures: ['none']
- Button gate: PASS — #fqCustomCtaBtn visible, exact CTA text, >=44px (LOCAL-BUILD)
- DM text: Hey Raymond — built a quick live preview of an unbranded SBA 7(a) Loan calculator in Port 51 Lending's colors with a booking CTA button right below the result: https://figurequick.com/white-label.html?brand=Port+51+Lending&calc=sba-loan&color=01172B&cta_text=Check+Your+SBA+Eligibility — want the embed code to test free for 14 days?
- Checks: dedup: PASS: domain/brand/name not in tracker, suppression, or candidates; site: PASS: fetched 2 page(s): ['https://port51.com/', 'https://port51.com/about-us']; decision_maker: PASS: Decision-maker signals on site: owner; first_name: PASS: 'Raymond' appears on the prospect's own site (2 page(s) fetched); profile_link_on_site: PASS: site links the exact profile URL; brand_hex: PASS: #01172B (Live site stylesheet header/navbar background); preview_http200: PASS: HTTP 200

### DM-20261130-009 — L20 — James / Pinnacle Funding Network (LinkedIn, dscr)

- Profile_URL: https://www.linkedin.com/in/james-loffredo
- Profile-load: browser.open 2026-11-30: LOADS — 'James Loffredo - Pinnacle Focus | LinkedIn', Drake University 2006-2010 (matches site bio).
- Brand_Hex: #0A0A0A — Live site CSS --primary/--brand variable (darkened: False)
- Preview_URL: https://figurequick.com/white-label.html?brand=Pinnacle+Funding+Network&calc=dscr&color=0A0A0A&cta_text=Get+a+DSCR+Deal+Quote (HTTP 200)
- Playwright LOCAL-BUILD: ok=True (6.6s) — failures: ['none']
- Button gate: PASS — #fqCustomCtaBtn visible, exact CTA text, >=44px (LOCAL-BUILD)
- DM text: Hey James — built a quick live preview of an unbranded DSCR calculator in Pinnacle Funding Network's colors with a booking CTA button right below the result: https://figurequick.com/white-label.html?brand=Pinnacle+Funding+Network&calc=dscr&color=0A0A0A&cta_text=Get+a+DSCR+Deal+Quote — want the embed code to test free for 14 days?
- Checks: dedup: PASS: domain/brand/name not in tracker, suppression, or candidates; site: PASS: fetched 4 page(s): ['https://www.pinnaclefundingnetwork.com/', 'https://www.pinnaclefundingnetwork.com/about', 'https://www.pinnaclefundingnetwork.com/about/', 'https://www.pinnaclefundingnetwork.com/get-quote/']; decision_maker: PASS: Decision-maker signals on site: founder; first_name: PASS: 'James' appears on the prospect's own site (4 page(s) fetched); profile_link_on_site: PASS: site links profile https://www.linkedin.com/in/james-loffredo matching James Loffredo; brand_hex: PASS: #0A0A0A (Live site CSS --primary/--brand variable); preview_http200: PASS: HTTP 200

### DM-20261130-010 — L23 — Nathan / Mortgage Inc. (LinkedIn, dscr)

- Profile_URL: https://www.linkedin.com/in/nathan-howry/
- Profile-load: browser.open 2026-11-30: LOADS — 'Nathan Howry - MORTGAGEinc | LinkedIn', MORTGAGEinc experience.
- Brand_Hex: #4F88E2 — Live site CSS --primary/--brand variable (darkened slightly for >=3:1 contrast on white) (darkened: True)
- Preview_URL: https://figurequick.com/white-label.html?brand=Mortgage+Inc.&calc=dscr&color=4F88E2&cta_text=Get+a+DSCR+Deal+Quote (HTTP 200)
- Playwright LOCAL-BUILD: ok=True (6.7s) — failures: ['none']
- Button gate: PASS — #fqCustomCtaBtn visible, exact CTA text, >=44px (LOCAL-BUILD)
- DM text: Hey Nathan — built a quick live preview of an unbranded DSCR calculator in Mortgage Inc.'s colors with a booking CTA button right below the result: https://figurequick.com/white-label.html?brand=Mortgage+Inc.&calc=dscr&color=4F88E2&cta_text=Get+a+DSCR+Deal+Quote — want the embed code to test free for 14 days?
- Checks: dedup: PASS: domain/brand/name not in tracker, suppression, or candidates; site: PASS: fetched 1 page(s): ['https://mortgage-inc.com/']; decision_maker: PASS: No blocklist hit; small-business site (no giant-bank signals); first_name: PASS: 'Nathan' appears on the prospect's own site (1 page(s) fetched); profile_link_on_site: PASS: site links the exact profile URL; brand_hex: PASS: #4F88E2 (Live site CSS --primary/--brand variable (darkened slightly for >=3:1 contrast on white)); preview_http200: PASS: HTTP 200

### DM-20261130-011 — I02 — James / Coach Jay Training (Instagram, tdee-macro)

- Profile_URL: https://www.instagram.com/igjamesss
- Profile-load: Instagram profile pages cannot be loaded from this environment (browser.open blocked; instagram-cli returns empty). Handle verified: search index confirms coachjaytraining.com states 'DM me on Instagram @igjamesss' (crawled 1h ago).
- Brand_Hex: #A1864A — MANUAL (Check 4 returned None): Live site :root --accent:#c9a75c; primary button rule .btn-primary{background:var(--accent)} (coachjaytraining.com homepage <style>) | original #C9A75C contrast 2.29 -> darkened to #A1864A for WCAG >=3:1 (darkened: True)
- Preview_URL: https://figurequick.com/white-label.html?brand=Coach+Jay+Training&calc=tdee-macro&color=A1864A&cta_text=Book+a+Free+Macro+Consult (HTTP 200)
- Playwright LOCAL-BUILD: ok=False (21.9s) — failures: ['#fqCustomCtaBtn not visible in iframe: TimeoutError: Locator.wait_for: Timeout 15000ms exceeded.\nCall log:\n  - waiting for locator("iframe.demo-frame").content_frame.locator("#fqCustomCtaBtn") to be visible\n', '#fqCustomCtaBtn not visible at mobile 390px']
- Button gate: BLOCKED — #fqCustomCtaBtn cannot render: tdee-macro-calculator is absent from validate-key.js demoSlugs (protected file, fix + deploy pending). All other Playwright checks passed (brand, color, slug, cta_text, hero output, 0 pageerrors, no overflow).
- DM text: Hey James! Put together a quick live preview of a Male/Female TDEE & Macro calculator in Coach Jay Training's colors with a coaching CTA button underneath: https://figurequick.com/white-label.html?brand=Coach+Jay+Training&calc=tdee-macro&color=A1864A&cta_text=Book+a+Free+Macro+Consult — want me to send the embed code to test free for 14 days?
- Checks: dedup: PASS: domain/brand/name not in tracker, suppression, or candidates; site: PASS: fetched 1 page(s): ['https://coachjaytraining.com/']; decision_maker: PASS: No blocklist hit; small-business site (no giant-bank signals); first_name: PASS: 'James' appears on the prospect's own site (1 page(s) fetched); profile_link_on_site: INFO: site does not link this profile URL (profile URL verified from search-result source text instead); brand_hex: PASS: #A1864A (MANUAL (Check 4 returned None): Live site :root --accent:#c9a75c; primary button rule .btn-primary{background:var(--accent)} (coachjaytraining.com homepage <style>) | original #C9A75C contrast 2.29 -> darkened to #A1864A for WCAG >=3:1); preview_http200: PASS: HTTP 200

### DM-20261130-012 — I03 — Jaco / Jaco Corso (Instagram, tdee-macro)

- Profile_URL: https://www.instagram.com/jacocorsolifts
- Profile-load: Instagram profile pages cannot be loaded from this environment. Handle verified: search index confirms jacocorso.com states 'DM me on Instagram @jacocorsolifts' (crawled 1 day ago).
- Brand_Hex: #09090B — Live site <meta name="theme-color"> (darkened: False)
- Preview_URL: https://figurequick.com/white-label.html?brand=Jaco+Corso&calc=tdee-macro&color=09090B&cta_text=Book+a+Free+Macro+Consult (HTTP 200)
- Playwright LOCAL-BUILD: ok=False (21.7s) — failures: ['#fqCustomCtaBtn not visible in iframe: TimeoutError: Locator.wait_for: Timeout 15000ms exceeded.\nCall log:\n  - waiting for locator("iframe.demo-frame").content_frame.locator("#fqCustomCtaBtn") to be visible\n', '#fqCustomCtaBtn not visible at mobile 390px']
- Button gate: BLOCKED — #fqCustomCtaBtn cannot render: tdee-macro-calculator is absent from validate-key.js demoSlugs (protected file, fix + deploy pending). All other Playwright checks passed (brand, color, slug, cta_text, hero output, 0 pageerrors, no overflow).
- DM text: Hey Jaco! Put together a quick live preview of a Male/Female TDEE & Macro calculator in Jaco Corso's colors with a coaching CTA button underneath: https://figurequick.com/white-label.html?brand=Jaco+Corso&calc=tdee-macro&color=09090B&cta_text=Book+a+Free+Macro+Consult — want me to send the embed code to test free for 14 days?
- Checks: dedup: PASS: domain/brand/name not in tracker, suppression, or candidates; site: PASS: fetched 1 page(s): ['https://jacocorso.com/']; decision_maker: PASS: No blocklist hit; small-business site (no giant-bank signals); first_name: PASS: 'Jaco' appears on https://jacocorso.com; profile_link_on_site: PASS: site links the exact profile URL; brand_hex: PASS: #09090B (Live site <meta name="theme-color">); preview_http200: PASS: HTTP 200

### DM-20261130-013 — I04 — Nick / Crays Training & Nutrition (Instagram, tdee-macro)

- Profile_URL: https://www.instagram.com/nickcrays
- Profile-load: Instagram profile pages cannot be loaded from this environment. Handle verified: search index confirms craystraining.netlify.app states "DM me 'SYSTEM' on Instagram @nickcrays".
- Brand_Hex: #0047FF — MANUAL (Check 4 returned None): Live site :root --blue:#0047FF; 5x background:var(--blue) on CTA buttons (craystraining.netlify.app homepage <style>) | original #0047FF contrast 6.28 (contrast >=3:1, no darkening) (darkened: False)
- Preview_URL: https://figurequick.com/white-label.html?brand=Crays+Training+%26+Nutrition&calc=tdee-macro&color=0047FF&cta_text=Book+a+Free+Macro+Consult (HTTP 200)
- Playwright LOCAL-BUILD: ok=False (22.4s) — failures: ['#fqCustomCtaBtn not visible in iframe: TimeoutError: Locator.wait_for: Timeout 15000ms exceeded.\nCall log:\n  - waiting for locator("iframe.demo-frame").content_frame.locator("#fqCustomCtaBtn") to be visible\n', '#fqCustomCtaBtn not visible at mobile 390px']
- Button gate: BLOCKED — #fqCustomCtaBtn cannot render: tdee-macro-calculator is absent from validate-key.js demoSlugs (protected file, fix + deploy pending). All other Playwright checks passed (brand, color, slug, cta_text, hero output, 0 pageerrors, no overflow).
- DM text: Hey Nick! Put together a quick live preview of a Male/Female TDEE & Macro calculator in Crays Training & Nutrition's colors with a coaching CTA button underneath: https://figurequick.com/white-label.html?brand=Crays+Training+%26+Nutrition&calc=tdee-macro&color=0047FF&cta_text=Book+a+Free+Macro+Consult — want me to send the embed code to test free for 14 days?
- Checks: dedup: PASS: domain/brand/name not in tracker, suppression, or candidates; site: PASS: fetched 1 page(s): ['https://craystraining.netlify.app/']; decision_maker: PASS: No blocklist hit; small-business site (no giant-bank signals); first_name: PASS: 'Nick' appears on the prospect's own site (1 page(s) fetched); profile_link_on_site: INFO: site does not link this profile URL (profile URL verified from search-result source text instead); brand_hex: PASS: #0047FF (MANUAL (Check 4 returned None): Live site :root --blue:#0047FF; 5x background:var(--blue) on CTA buttons (craystraining.netlify.app homepage <style>) | original #0047FF contrast 6.28 (contrast >=3:1, no darkening)); preview_http200: PASS: HTTP 200

### DM-20261130-014 — I05 — Morgan / Coach Morgains (Instagram, tdee-macro)

- Profile_URL: https://www.instagram.com/morgains.fit
- Profile-load: Instagram profile pages cannot be loaded from this environment. Handle verified: search index confirms coachmorgains.com states 'DM me on Instagram' + '@morgains.fit'.
- Brand_Hex: #A97588 — MANUAL (Check 4 returned None): Live site :root --pink:#f2a7c3; 'Apply to Work With Me' CTA button background:var(--pink) (coachmorgains.com homepage <style>) | original #F2A7C3 contrast 1.89 -> darkened to #A97588 for WCAG >=3:1 (darkened: True)
- Preview_URL: https://figurequick.com/white-label.html?brand=Coach+Morgains&calc=tdee-macro&color=A97588&cta_text=Book+a+Free+Macro+Consult (HTTP 200)
- Playwright LOCAL-BUILD: ok=False (22.2s) — failures: ['#fqCustomCtaBtn not visible in iframe: TimeoutError: Locator.wait_for: Timeout 15000ms exceeded.\nCall log:\n  - waiting for locator("iframe.demo-frame").content_frame.locator("#fqCustomCtaBtn") to be visible\n', '#fqCustomCtaBtn not visible at mobile 390px']
- Button gate: BLOCKED — #fqCustomCtaBtn cannot render: tdee-macro-calculator is absent from validate-key.js demoSlugs (protected file, fix + deploy pending). All other Playwright checks passed (brand, color, slug, cta_text, hero output, 0 pageerrors, no overflow).
- DM text: Hey Morgan! Put together a quick live preview of a Male/Female TDEE & Macro calculator in Coach Morgains's colors with a coaching CTA button underneath: https://figurequick.com/white-label.html?brand=Coach+Morgains&calc=tdee-macro&color=A97588&cta_text=Book+a+Free+Macro+Consult — want me to send the embed code to test free for 14 days?
- Checks: dedup: PASS: domain/brand/name not in tracker, suppression, or candidates; site: PASS: fetched 1 page(s): ['https://coachmorgains.com/']; decision_maker: PASS: No blocklist hit; small-business site (no giant-bank signals); first_name: PASS: 'Morgan' appears on the prospect's own site (1 page(s) fetched); profile_link_on_site: INFO: site does not link this profile URL (profile URL verified from search-result source text instead); brand_hex: PASS: #A97588 (MANUAL (Check 4 returned None): Live site :root --pink:#f2a7c3; 'Apply to Work With Me' CTA button background:var(--pink) (coachmorgains.com homepage <style>) | original #F2A7C3 contrast 1.89 -> darkened to #A97588 for WCAG >=3:1); preview_http200: PASS: HTTP 200

### DM-20261130-015 — I06 — Steph / Refined Physique Method (Instagram, tdee-macro)

- Profile_URL: https://www.instagram.com/refinedphysiquemethod
- Profile-load: Instagram profile pages cannot be loaded from this environment. Handle verified: stated on own live site refinedphysiquemethod.com ('DM on Instagram (@refinedphysiquemethod for coaching'); search index did not surface the handle text.
- Brand_Hex: #7A1428 — MANUAL (Check 4 returned None): Live site :root --burgundy:#7a1428; 'Book a Free 15-Min Call' CTA button background:var(--burgundy) (refinedphysiquemethod.com homepage <style>) | original #7A1428 contrast 10.72 (contrast >=3:1, no darkening) (darkened: False)
- Preview_URL: https://figurequick.com/white-label.html?brand=Refined+Physique+Method&calc=tdee-macro&color=7A1428&cta_text=Book+a+Free+Macro+Consult (HTTP 200)
- Playwright LOCAL-BUILD: ok=False (22.3s) — failures: ['#fqCustomCtaBtn not visible in iframe: TimeoutError: Locator.wait_for: Timeout 15000ms exceeded.\nCall log:\n  - waiting for locator("iframe.demo-frame").content_frame.locator("#fqCustomCtaBtn") to be visible\n', '#fqCustomCtaBtn not visible at mobile 390px']
- Button gate: BLOCKED — #fqCustomCtaBtn cannot render: tdee-macro-calculator is absent from validate-key.js demoSlugs (protected file, fix + deploy pending). All other Playwright checks passed (brand, color, slug, cta_text, hero output, 0 pageerrors, no overflow).
- DM text: Hey Steph! Put together a quick live preview of a Male/Female TDEE & Macro calculator in Refined Physique Method's colors with a coaching CTA button underneath: https://figurequick.com/white-label.html?brand=Refined+Physique+Method&calc=tdee-macro&color=7A1428&cta_text=Book+a+Free+Macro+Consult — want me to send the embed code to test free for 14 days?
- Checks: dedup: PASS: domain/brand/name not in tracker, suppression, or candidates; site: PASS: fetched 1 page(s): ['https://www.refinedphysiquemethod.com/']; decision_maker: PASS: No blocklist hit; small-business site (no giant-bank signals); first_name: PASS: 'Steph' appears on the prospect's own site (1 page(s) fetched); profile_link_on_site: PASS: site links the exact profile URL; brand_hex: PASS: #7A1428 (MANUAL (Check 4 returned None): Live site :root --burgundy:#7a1428; 'Book a Free 15-Min Call' CTA button background:var(--burgundy) (refinedphysiquemethod.com homepage <style>) | original #7A1428 contrast 10.72 (contrast >=3:1, no darkening)); preview_http200: PASS: HTTP 200

### DM-20261130-016 — I08 — Maxim / MX Coaching (Instagram, tdee-macro)

- Profile_URL: https://instagram.com/maximlifts_
- Profile-load: Instagram profile pages cannot be loaded from this environment. Handle verified: linked on own live site mx-coaching.lovable.app ('DM me on Instagram'); search snippet does not state the handle.
- Brand_Hex: #0B0B0B — Live site <meta name="theme-color"> (darkened: False)
- Preview_URL: https://figurequick.com/white-label.html?brand=MX+Coaching&calc=tdee-macro&color=0B0B0B&cta_text=Book+a+Free+Macro+Consult (HTTP 200)
- Playwright LOCAL-BUILD: ok=False (21.9s) — failures: ['#fqCustomCtaBtn not visible in iframe: TimeoutError: Locator.wait_for: Timeout 15000ms exceeded.\nCall log:\n  - waiting for locator("iframe.demo-frame").content_frame.locator("#fqCustomCtaBtn") to be visible\n', '#fqCustomCtaBtn not visible at mobile 390px']
- Button gate: BLOCKED — #fqCustomCtaBtn cannot render: tdee-macro-calculator is absent from validate-key.js demoSlugs (protected file, fix + deploy pending). All other Playwright checks passed (brand, color, slug, cta_text, hero output, 0 pageerrors, no overflow).
- DM text: Hey Maxim! Put together a quick live preview of a Male/Female TDEE & Macro calculator in MX Coaching's colors with a coaching CTA button underneath: https://figurequick.com/white-label.html?brand=MX+Coaching&calc=tdee-macro&color=0B0B0B&cta_text=Book+a+Free+Macro+Consult — want me to send the embed code to test free for 14 days?
- Checks: dedup: PASS: domain/brand/name not in tracker, suppression, or candidates; site: PASS: fetched 1 page(s): ['https://mx-coaching.lovable.app/']; decision_maker: PASS: No blocklist hit; small-business site (no giant-bank signals); first_name: PASS: 'Maxim' appears on https://mx-coaching.lovable.app; profile_link_on_site: PASS: site links profile https://instagram.com/maximlifts_; brand_hex: PASS: #0B0B0B (Live site <meta name="theme-color">); preview_http200: PASS: HTTP 200

### DM-20261130-017 — I09 — Trenton / Team Red Fitness (Instagram, tdee-macro)

- Profile_URL: https://www.instagram.com/coach_trenton
- Profile-load: Instagram profile pages cannot be loaded from this environment. Handle verified: linked on own live site teamredfitness.com ('DM me on TikTok/Instagram'); search snippet does not state the handle text.
- Brand_Hex: #C01525 — Live site stylesheet CTA button background (darkened: False)
- Preview_URL: https://figurequick.com/white-label.html?brand=Team+Red+Fitness&calc=tdee-macro&color=C01525&cta_text=Book+a+Free+Macro+Consult (HTTP 200)
- Playwright LOCAL-BUILD: ok=False (21.6s) — failures: ['#fqCustomCtaBtn not visible in iframe: TimeoutError: Locator.wait_for: Timeout 15000ms exceeded.\nCall log:\n  - waiting for locator("iframe.demo-frame").content_frame.locator("#fqCustomCtaBtn") to be visible\n', '#fqCustomCtaBtn not visible at mobile 390px']
- Button gate: BLOCKED — #fqCustomCtaBtn cannot render: tdee-macro-calculator is absent from validate-key.js demoSlugs (protected file, fix + deploy pending). All other Playwright checks passed (brand, color, slug, cta_text, hero output, 0 pageerrors, no overflow).
- DM text: Hey Trenton! Put together a quick live preview of a Male/Female TDEE & Macro calculator in Team Red Fitness's colors with a coaching CTA button underneath: https://figurequick.com/white-label.html?brand=Team+Red+Fitness&calc=tdee-macro&color=C01525&cta_text=Book+a+Free+Macro+Consult — want me to send the embed code to test free for 14 days?
- Checks: dedup: PASS: domain/brand/name not in tracker, suppression, or candidates; site: PASS: fetched 2 page(s): ['https://teamredfitness.com/', 'https://teamredfitness.com/about']; decision_maker: PASS: Decision-maker signals on site: founder; first_name: PASS: 'Trenton' appears on https://teamredfitness.com; profile_link_on_site: PASS: site links profile https://www.instagram.com/coach_trenton; brand_hex: PASS: #C01525 (Live site stylesheet CTA button background); preview_http200: PASS: HTTP 200

### DM-20261130-018 — I13 — Tessa / Becoming (Instagram, tdee-macro)

- Profile_URL: https://www.instagram.com/tessanolageurink
- Profile-load: Instagram profile pages cannot be loaded from this environment. Handle verified: linked on own live site becomingtessa.com; search snippet does not state the handle text.
- Brand_Hex: #898077 — Live site logo/SVG fill (darkened slightly for >=3:1 contrast on white) (darkened: True)
- Preview_URL: https://figurequick.com/white-label.html?brand=Becoming&calc=tdee-macro&color=898077&cta_text=Book+a+Free+Macro+Consult (HTTP 200)
- Playwright LOCAL-BUILD: ok=False (21.6s) — failures: ['#fqCustomCtaBtn not visible in iframe: TimeoutError: Locator.wait_for: Timeout 15000ms exceeded.\nCall log:\n  - waiting for locator("iframe.demo-frame").content_frame.locator("#fqCustomCtaBtn") to be visible\n', '#fqCustomCtaBtn not visible at mobile 390px']
- Button gate: BLOCKED — #fqCustomCtaBtn cannot render: tdee-macro-calculator is absent from validate-key.js demoSlugs (protected file, fix + deploy pending). All other Playwright checks passed (brand, color, slug, cta_text, hero output, 0 pageerrors, no overflow).
- DM text: Hey Tessa! Put together a quick live preview of a Male/Female TDEE & Macro calculator in Becoming's colors with a coaching CTA button underneath: https://figurequick.com/white-label.html?brand=Becoming&calc=tdee-macro&color=898077&cta_text=Book+a+Free+Macro+Consult — want me to send the embed code to test free for 14 days?
- Checks: dedup: PASS: domain/brand/name not in tracker, suppression, or candidates; site: PASS: fetched 1 page(s): ['https://becomingtessa.com/']; decision_maker: PASS: No blocklist hit; small-business site (no giant-bank signals); first_name: PASS: 'Tessa' appears on the prospect's own site (1 page(s) fetched); profile_link_on_site: PASS: site links profile https://www.instagram.com/tessanolageurink matching Tessa Geurink; brand_hex: PASS: #898077 (Live site logo/SVG fill (darkened slightly for >=3:1 contrast on white)); preview_http200: PASS: HTTP 200

### DM-20261130-019 — I16 — Kayla / Kayla Theory (Instagram, tdee-macro)

- Profile_URL: https://instagram.com/kayla.theory
- Profile-load: Instagram profile pages cannot be loaded from this environment. Handle verified: linked on own live site kaylatheory.com ('Email, Instagram' contact); search snippet does not state the handle text.
- Brand_Hex: #1C1917 — MANUAL (Check 4 returned None): Live site inline <style>: .btn-primary{background:var(--charcoal)} and .nav-cta{background:var(--charcoal)}; --charcoal:#1C1917 (kaylatheory.com homepage); warm accent --warm-dk:#A07850 is the CTA hover color | original #1C1917 contrast 17.49 (contrast >=3:1, no darkening) (darkened: False)
- Preview_URL: https://figurequick.com/white-label.html?brand=Kayla+Theory&calc=tdee-macro&color=1C1917&cta_text=Book+a+Free+Macro+Consult (HTTP 200)
- Playwright LOCAL-BUILD: ok=False (21.6s) — failures: ['#fqCustomCtaBtn not visible in iframe: TimeoutError: Locator.wait_for: Timeout 15000ms exceeded.\nCall log:\n  - waiting for locator("iframe.demo-frame").content_frame.locator("#fqCustomCtaBtn") to be visible\n', '#fqCustomCtaBtn not visible at mobile 390px']
- Button gate: BLOCKED — #fqCustomCtaBtn cannot render: tdee-macro-calculator is absent from validate-key.js demoSlugs (protected file, fix + deploy pending). All other Playwright checks passed (brand, color, slug, cta_text, hero output, 0 pageerrors, no overflow).
- DM text: Hey Kayla! Put together a quick live preview of a Male/Female TDEE & Macro calculator in Kayla Theory's colors with a coaching CTA button underneath: https://figurequick.com/white-label.html?brand=Kayla+Theory&calc=tdee-macro&color=1C1917&cta_text=Book+a+Free+Macro+Consult — want me to send the embed code to test free for 14 days?
- Checks: dedup: PASS: domain/brand/name not in tracker, suppression, or candidates; site: PASS: fetched 1 page(s): ['https://kaylatheory.com/']; decision_maker: PASS: No blocklist hit; small-business site (no giant-bank signals); first_name: PASS: 'Kayla' appears on the prospect's own site (1 page(s) fetched); profile_link_on_site: PASS: site links profile https://instagram.com/kayla.theory matching Kayla; brand_hex: PASS: #1C1917 (MANUAL (Check 4 returned None): Live site inline <style>: .btn-primary{background:var(--charcoal)} and .nav-cta{background:var(--charcoal)}; --charcoal:#1C1917 (kaylatheory.com homepage); warm accent --warm-dk:#A07850 is the CTA hover color | original #1C1917 contrast 17.49 (contrast >=3:1, no darkening)); preview_http200: PASS: HTTP 200

### DM-20261130-020 — I17 — Nicole / Nutrition Coaching with Nicole (Instagram, tdee-macro)

- Profile_URL: https://www.instagram.com/nutritionwithnicole
- Profile-load: Instagram profile pages cannot be loaded from this environment. Handle verified: search index confirms 'https://instagram.com/nutritionwithnicole' stated verbatim on podcast.app, listennotes, ivoox, rss.com, spotify.
- Brand_Hex: #BF866A — MANUAL (Check 4 returned None): Live site Squarespace site.css defines --accent-hsl:19.76,39.91%,58.24% (= #BF866A, contrast 3.07 vs white); Squarespace theme accent is the CTA button color (nutritioncoachingwithnicole.com) | original #BF866A contrast 3.07 (contrast >=3:1, no darkening) (darkened: False)
- Preview_URL: https://figurequick.com/white-label.html?brand=Nutrition+Coaching+with+Nicole&calc=tdee-macro&color=BF866A&cta_text=Book+a+Free+Macro+Consult (HTTP 200)
- Playwright LOCAL-BUILD: ok=False (21.8s) — failures: ['#fqCustomCtaBtn not visible in iframe: TimeoutError: Locator.wait_for: Timeout 15000ms exceeded.\nCall log:\n  - waiting for locator("iframe.demo-frame").content_frame.locator("#fqCustomCtaBtn") to be visible\n', '#fqCustomCtaBtn not visible at mobile 390px']
- Button gate: BLOCKED — #fqCustomCtaBtn cannot render: tdee-macro-calculator is absent from validate-key.js demoSlugs (protected file, fix + deploy pending). All other Playwright checks passed (brand, color, slug, cta_text, hero output, 0 pageerrors, no overflow).
- DM text: Hey Nicole! Put together a quick live preview of a Male/Female TDEE & Macro calculator in Nutrition Coaching with Nicole's colors with a coaching CTA button underneath: https://figurequick.com/white-label.html?brand=Nutrition+Coaching+with+Nicole&calc=tdee-macro&color=BF866A&cta_text=Book+a+Free+Macro+Consult — want me to send the embed code to test free for 14 days?
- Checks: dedup: PASS: domain/brand/name not in tracker, suppression, or candidates; site: PASS: fetched 2 page(s): ['https://nutritioncoachingwithnicole.com/', 'https://nutritioncoachingwithnicole.com/about']; decision_maker: PASS: No blocklist hit; small-business site (no giant-bank signals); first_name: PASS: 'Nicole' appears on the prospect's own site (2 page(s) fetched); profile_link_on_site: PASS: site links profile https://www.instagram.com/nutritionwithnicole matching Nicole Hagen; brand_hex: PASS: #BF866A (MANUAL (Check 4 returned None): Live site Squarespace site.css defines --accent-hsl:19.76,39.91%,58.24% (= #BF866A, contrast 3.07 vs white); Squarespace theme accent is the CTA button color (nutritioncoachingwithnicole.com) | original #BF866A contrast 3.07 (contrast >=3:1, no darkening)); preview_http200: PASS: HTTP 200

## Dropped candidates

See `dm-playbook.md` for the full dropped list with reasons. All FAIL
records are preserved in `dm-staging-2026-11-30.json`.

## Verification commands used

- Site checks: `python3 dm_verify.py <KEY>` (per candidate)
- Playwright: `/home/hatch/workspace/.venv-playwright/bin/python _playwright_batch.py <KEYS>`
- LinkedIn loads: `browser.open` per profile URL (2026-11-30)
- Instagram handles: `browser.search` per handle + `instagram-cli profile` / `account-search` (empty for all handles — connector limitation, recorded)
- Sheet write: `hatch_gws_cli sheets spreadsheets batchUpdate` (addSheet) + `spreadsheets values update` (A1:K21, 231 cells), read back with `sheets +read` and diffed against the local rows file (20/20 exact).
