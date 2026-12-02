# Pre-Deploy Closure Lock — Worker A (Fix 1 + Fix 2) — 2026-12-01

Disk-only, NO DEPLOY. All mtimes UTC. MD5s are of file bytes.

## Results summary
- Fix 1(a): 4/4 migrated pages — verbatim plusCta/proCta block inserted after fqBarPro wiring.
- Fix 1(b): 32/32 editable non-migrated pages — plusCta handler `openCheckout('plus')` -> `openCheckout('pro')`, exactly 1 occurrence each; 0 `'plus'` literals remain on those pages.
- Fix 2: 32/32 editable non-migrated pages — WebPage node prepended to ld+json @graph (graph[0]), values verbatim from each page title/meta description/canonical; existing FAQPage/BreadcrumbList node bytes preserved.
- build_scenarios.js: Fix 1 needs NO change (no plusCta wiring in file — scenario pages inherit it from parents, verified); Fix 2 adds WebPage node to buildJsonLd + seoTitle param at call site. node --check OK; isolated buildJsonLd harness PASS (emits WebPage/FAQPage/BreadcrumbList, exact values).
- Validation (36 pages excl. mortgage): every ld+json block parses as JSON; WebPage 36/36, BreadcrumbList 36/36, FAQPage 36/36, SoftwareApplication 0/36, aggregateRating/review nodes 0; 0 `href="#"` in edited files.
- Playwright (local http://127.0.0.1:8137, never live): 12/12 button checks green — #plusCta, #proCta, #fqBarPro on all 4 migrated pages each call openCheckout with exactly `{plan: "pro"}` and open a visible #checkout-modal, 0 pageerrors. #plusCta via Playwright pointer click; #proCta/#fqBarPro via element.click() fallback (Playwright click timed out — buttons off-screen/hidden bar — the real listener still fired and the modal opened). 4 failed requests per load are third-party only (Google Fonts, GTM, CookieYes, Impact — sandbox tunnel blocked), unrelated to these edits.

## GAP — mortgage-calculator.html (read-only per task, NOT modified)
- Still has `openCheckout('plus')` on the #plusCta handler (line ~1525) and NO WebPage node (FAQPage + BreadcrumbList only).
- Consequence: family-wide counts are 36/37 for pro wiring and 36/37 for WebPage presence, NOT 37/37. Needs a decision to lift the read-only hold (or a separate fix) before the closure lock can claim 37/37.
- Pre-existing note (not introduced here): the 4 migrated pages' older WebPage nodes have no isPartOf block, @id = canonical without `#webpage`, and name ending "— FigureQuick" while <title> ends "| FigureQuick". Out of Fix 2 scope; left untouched.

## Other notes for the parent
- Fix 1(b) form: the 33 non-migrated pages do NOT call `window.FQModals.openCheckout({plan: ...})` directly; they call a local `openCheckout(plan)` wrapper that builds a payload `{plan, billing: "annual", deliverable, result, slug, inputs, calculatorTitle}` and passes it to window.FQModals.openCheckout. The faithful minimal edit is `openCheckout('plus')` -> `openCheckout('pro')` on the plusCta line only, preserving the deliverable payload. Rewriting the handler to call window.FQModals.openCheckout({plan:"pro"}) directly would have dropped the deliverable/result/slug/inputs from the checkout. Playwright confirms the recorded argument is `{plan: "pro"}` on the migrated pages (which call window.FQModals.openCheckout directly).
- build_catalog.py references the flagship slugs (e.g. sip-calculator x18) — a future build_catalog.py run may regenerate flagship pages from specs and revert the direct HTML edits on the 14 flagships. No build was run in this task; flagging so the parent can decide whether the specs need the same patch.
- No changes to site/_redirects, site/sitemap.xml, site/mortgage-calculator.html. No SoftwareApplication/aggregateRating/review nodes added. No empty href="#" links. No old-palette hex touched.

## Before / after (bytes, MD5, UTC mtime)

| File | Before bytes | After bytes | Delta | Before MD5 | After MD5 | After mtime (UTC) |
|---|---:|---:|---:|---|---|---|
| `site/heloc-calculator.html` | 83273 | 83558 | +285 | `1a0b0ae3b08b7fdea9c6db36b5d78c1e` | `1141da4b3d8b992128e32870abef7ca6` | 2026-12-01 20:55:15 UTC |
| `site/personal-loan-calculator.html` | 90120 | 90405 | +285 | `ad5de98ab3e6a7d6a69b73c1aa05a84b` | `54d8d495976773e3d9cc951037af7f1f` | 2026-12-01 20:55:15 UTC |
| `site/lcm-calculator.html` | 74704 | 74989 | +285 | `4ff1cbbcf970dcea2f5c5b16dc3d4785` | `db00d5422067465f802413fb55b65395` | 2026-12-01 20:55:15 UTC |
| `site/height-calculator.html` | 83892 | 84177 | +285 | `2c4148533c2c62214cf6d777ef3df570` | `774d21bac49b41abfd958f99d1334d34` | 2026-12-01 20:55:15 UTC |
| `site/sip-calculator.html` | 139579 | 140237 | +658 | `abdbd5f746131537b78c30cb3b9e1b85` | `ead4964f53d38f683d72d5355a94651a` | 2026-12-01 20:55:15 UTC |
| `site/dscr-calculator.html` | 138139 | 138793 | +654 | `9619dbced1302bb11a0f38f583e2ad1c` | `02c3561ca055cad873ad7104bda20e58` | 2026-12-01 20:55:15 UTC |
| `site/brrrr-calculator.html` | 138140 | 138785 | +645 | `83b53cf4dc134873705820474274a402` | `c59f04c89169ae61fbff99ee389b34da` | 2026-12-01 20:55:15 UTC |
| `site/rental-cash-flow-calculator.html` | 133007 | 133691 | +684 | `d43b69f907211c1bae64d3b812f3c7f4` | `22c3cbaffa4e3e7d224cc9f89f02be39` | 2026-12-01 20:55:15 UTC |
| `site/sba-loan-calculator.html` | 141318 | 141983 | +665 | `67ef36dd8a268e1080e90f8567ee1480` | `c2c062bfd015a800138449bc4d3b2bf7` | 2026-12-01 20:55:15 UTC |
| `site/coast-fire-calculator.html` | 137144 | 137818 | +674 | `0c540477cb0a66fc6118559ec233e760` | `16ae813472f4adefd8939bb47891acf7` | 2026-12-01 20:55:15 UTC |
| `site/swp-calculator.html` | 134260 | 134916 | +656 | `c3a5605bc01b28078f3d523cacd7fb34` | `596b9efa966e52dc6a0b1597a28e8342` | 2026-12-01 20:55:15 UTC |
| `site/401k-calculator.html` | 137391 | 138052 | +661 | `86e84494a3c56341ef2e1a842373d1de` | `628114a0ac59c7ab7650c93f0ed2f01d` | 2026-12-01 20:55:15 UTC |
| `site/mortgage-payoff-calculator.html` | 137179 | 137861 | +682 | `ab4ef153f7a7785a31760da69577b3f2` | `2689627fa933f056f2f5ef4693d49d3c` | 2026-12-01 20:55:15 UTC |
| `site/profit-margin-calculator.html` | 137164 | 137843 | +679 | `2a5eebcf32765e1c09c5140f2a5f7335` | `1c71f67da8ef66f9eef5bbd3081510f5` | 2026-12-01 20:55:15 UTC |
| `site/compound-interest-calculator.html` | 132102 | 132786 | +684 | `e5474944cc7b63a5b93183ad946477eb` | `203a46444b90b7fe538d914cb2528473` | 2026-12-01 20:55:15 UTC |
| `site/retirement-calculator.html` | 127971 | 128643 | +672 | `5f089e8cab18245d40a8d94e3577343f` | `e621dec5538b87166321262a69f95966` | 2026-12-01 20:55:15 UTC |
| `site/tdee-macro-calculator.html` | 136213 | 136887 | +674 | `19f2522d52de44911a3cbca3013dda18` | `2ecefb7579cc56f409980485bbd5dd92` | 2026-12-01 20:55:15 UTC |
| `site/bmi-calculator.html` | 122860 | 123508 | +648 | `cfb5e4ad88be857bdb5b8dfecefaabd9` | `97d4a3bc8ea1699b0726568ea88228dc` | 2026-12-01 20:55:15 UTC |
| `site/dscr-calculator-airbnb-str.html` | 129803 | 130386 | +583 | `1acb5b6aa9e1d73f84f2d0818ed4a36c` | `1e747d53a61eabe0aff5ca73364a79cd` | 2026-12-01 20:55:15 UTC |
| `site/dscr-calculator-duplex-multifamily.html` | 129535 | 130116 | +581 | `fe280292150feda7154206a7151364aa` | `9d98aed49fe2aaa11543b2503fc2f7ed` | 2026-12-01 20:55:15 UTC |
| `site/dscr-calculator-1-25-ratio-example.html` | 129187 | 129775 | +588 | `51bf3c97f19f67e2329d8cb78070363b` | `6bb3d0aa8a47b26e5534e4513b15b215` | 2026-12-01 20:55:15 UTC |
| `site/dscr-calculator-300k-rental.html` | 129198 | 129773 | +575 | `180692c1cfd2d814f134282e66e59b43` | `5f72af41259dddbb9884fc10e98bb313` | 2026-12-01 20:55:15 UTC |
| `site/brrrr-calculator-200k-deal.html` | 129152 | 129716 | +564 | `6ac6ef966609b372d4ae5006372d36d6` | `b5d31f6597a95a0c7acead868e17545c` | 2026-12-01 20:55:15 UTC |
| `site/brrrr-calculator-75-ltv-refinance.html` | 129535 | 130114 | +579 | `aca83b473866c7f1fe9ff8a1122613c0` | `661d71cf046ad2c378608d9b4905dfd2` | 2026-12-01 20:55:15 UTC |
| `site/brrrr-calculator-100-cash-out.html` | 129620 | 130188 | +568 | `4fbf8c0849ed101573f8371bf0455d4e` | `27d908e0609ee9267f57edf6bb37375c` | 2026-12-01 20:55:15 UTC |
| `site/sba-7a-loan-payment-250k.html` | 130681 | 131263 | +582 | `c3272be3e792fe803a05110ecce86d8a` | `4ac44a39f1e1f5e359aa48083a541dcd` | 2026-12-01 20:55:15 UTC |
| `site/sba-7a-loan-payment-500k.html` | 130805 | 131389 | +584 | `1a1493500e550331d0504f79530266b2` | `f373b392e43532bf63bb900daa670907` | 2026-12-01 20:55:15 UTC |
| `site/sba-7a-loan-payment-1m.html` | 130924 | 131505 | +581 | `ec0d28493b17b3572a33cc7fb73588bd` | `735fd0b5752b0105f267e29e670aaa08` | 2026-12-01 20:55:15 UTC |
| `site/sba-7a-2026-guaranty-fee-schedule.html` | 131642 | 132275 | +633 | `0bed701548808fd206b80ba7efe9aea2` | `adc77f36177c352cd82ed76e837c1bd7` | 2026-12-01 20:55:15 UTC |
| `site/coast-fire-at-age-30.html` | 126958 | 127521 | +563 | `eb060d1c9b538f72ee76d30be80bc47a` | `a75a129854cb99cfeccf54c2f31b4e91` | 2026-12-01 20:55:15 UTC |
| `site/coast-fire-at-age-35.html` | 127089 | 127652 | +563 | `8c317a45c871c2889c29d2f75a170841` | `1ccb2aee76819bcc244176d7df78f0d0` | 2026-12-01 20:55:15 UTC |
| `site/coast-fire-at-age-40.html` | 127270 | 127833 | +563 | `ceb3dfb857894482990f84be6099f9a6` | `e5fef98b3736ed3861580e1696ec0f02` | 2026-12-01 20:55:15 UTC |
| `site/coast-fire-1-million-target.html` | 127303 | 127877 | +574 | `13ee3d6bd3139493625d6555e38860a6` | `7aef661c52fcacf8f15930b0cb098619` | 2026-12-01 20:55:15 UTC |
| `site/swp-calculator-500k-portfolio.html` | 124991 | 125568 | +577 | `fd4904e674788ed853690bdc444d2736` | `eefcce2c090dc0834581b962bd57ffa7` | 2026-12-01 20:55:15 UTC |
| `site/swp-calculator-1-million-portfolio.html` | 124764 | 125353 | +589 | `51e52c96fa32bd4564b279f3ff0f5f39` | `9f729452d99755cabd148c4394c1a9be` | 2026-12-01 20:55:15 UTC |
| `site/swp-calculator-2-million-portfolio.html` | 125163 | 125756 | +593 | `b6c12e1410659a129355300d19529083` | `ea40c4eb5156d8f1655bac40ab9faa0e` | 2026-12-01 20:55:15 UTC |
| `scripts/build_scenarios.js` | 157673 | 158061 | +388 | `fa664306609b83d9cd29e47c6efa3aad` | `985efa516aee07ffc9b64785f022dac1` | 2026-12-01 20:55:15 UTC |
| `site/mortgage-calculator.html` | 135829 | 135829 | +0 | `9f1c2e3d1e21991775177cba37a7ef77` | `9f1c2e3d1e21991775177cba37a7ef77` | 2026-12-01 18:13:07 UTC |
