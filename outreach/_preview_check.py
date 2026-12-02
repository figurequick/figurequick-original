#!/usr/bin/env python3
"""Playwright LOCAL-BUILD preview display check (helper for
research_prospects.py). Run with the Playwright venv python.

Loads the white-label page from a LOCAL http.server copy of site/ and
verifies, at 1280px and 390px:
  1. the Brand Customizer input displays the exact prospect brand name
  2. the color input + picker reflect the exact Brand_Hex
  3. the button preview background matches the hex
  4. the demo iframe src is the EXACT intended calculator slug
     (never a silent fallback to mortgage) AND carries &accent=<HEX>
  4b. CONV Phase 3: the demo iframe src also carries the niche
      &cta_text= (forwarded by the white-label customizer), without
      which #fqCustomCtaBtn cannot render
  5. the iframe renders #resultsSection with visible computed output
  5b. CONV Phase 3: the iframe renders a VISIBLE #fqCustomCtaBtn with
      the exact CTA text and min-height >= 44px (also re-checked at
      mobile 390px)
  6. zero uncaught pageerrors
  7. no horizontal overflow on parent or iframe at either viewport

The iframe's absolute https://figurequick.com/<slug>.html src is ROUTED
to the matching local file, so this exercises the real page logic
against the byte-identical local build. The calculator page's
/.netlify/functions/validate-key fetch is likewise answered locally by
_validate_key_demo, which mirrors the production function's demo-key
branch verbatim (demo slugs + figurequick.com parent, with 127.0.0.1
as the local stand-in for that parent) — without it the page never
sets data-embed="white-label" and #fqCustomCtaBtn can never render in
LOCAL-BUILD. Third-party requests (GTM,
fonts, etc.) are aborted: the VM egress proxy blocks Chromium's
internet access, so those failures are expected sandbox noise, recorded
separately, and never counted as page failures.

Prints exactly one JSON object (last stdout line) for the caller.
"""
import argparse
import json
import mimetypes
import os
import sys
import urllib.parse

from playwright.sync_api import sync_playwright

CHROMIUM_EXE = ("/home/hatch/.cache/ms-playwright/chromium-1255"
                "/chrome-linux64/chrome")
THIRD_PARTY_OK = ("googletagmanager.com", "google-analytics.com",
                  "fonts.googleapis.com", "fonts.gstatic.com",
                  "connect.facebook.net", "clarity.ms", "cookieyes.com",
                  "bat.bing.com", "snap.licdn.com")

# Demo slugs from netlify/functions/validate-key.js (protected, read-only)
# — copied verbatim. Patched 2026-11-30 (Jacob-authorized): tdee-macro-
# calculator added to the real function's demo list; mirror updated to
# match so TDEE previews gate correctly.
DEMO_SLUGS = ['mortgage-calculator', 'mortgage-payment-calculator',
              'dscr-calculator', 'sba-loan-calculator',
              'brrrr-calculator', 'rental-cash-flow-calculator',
              'profit-margin-calculator', 'sip-calculator',
              'coast-fire-calculator', 'tdee-macro-calculator']


def _validate_key_demo(key, slug, parent):
    """LOCAL-BUILD stand-in for netlify/functions/validate-key.js,
    demo-key branch ONLY, mirroring that (protected, read-only) file:
    the demo key is valid only for a DEMO_SLUGS slug AND only when the
    embedding parent is figurequick.com. The one sandbox adaptation: the
    local parent page is served from 127.0.0.1, which stands in for
    figurequick.com here (the harness already serves the figurequick.com
    pages locally). Non-demo keys always return False locally (paid keys are
    unverifiable here); the harness only ever uses the demo key."""
    if (key or "").strip().upper() != "FIGUREQUICK-WL-DEMO":
        return False
    p = (parent or "").strip().lower()
    p = p.replace("https://", "").replace("http://", "")
    p = p.split("/")[0].split(":")[0]
    parent_ok = p in ("figurequick.com", "www.figurequick.com",
                      "127.0.0.1")
    return parent_ok and (slug or "").strip().lower() in DEMO_SLUGS


def rgb_of(hex6):
    r, g, b = (int(hex6[i:i + 2], 16) for i in (0, 2, 4))
    return f"rgb({r}, {g}, {b})"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", required=True, help="localhost white-label URL")
    ap.add_argument("--live-url", default="")
    ap.add_argument("--brand", required=True)
    ap.add_argument("--hex", required=True)
    ap.add_argument("--slug", required=True,
                    help="expected calculator slug, e.g. tdee-macro-calculator")
    ap.add_argument("--cta-text", default="",
                    help="CONV Phase 3: expected niche CTA text, e.g. "
                         "'Check Your SBA Eligibility' (falls back to the "
                         "?cta_text= on --url when empty)")
    ap.add_argument("--site-dir", required=True)
    args = ap.parse_args()
    hex6 = args.hex.strip().lstrip("#").upper()
    # CONV Phase 3 expected CTA text: explicit --cta-text wins, else the
    # ?cta_text= on --url.
    expected_cta = (args.cta_text or "").strip()
    if not expected_cta:
        _q0 = urllib.parse.parse_qs(
            urllib.parse.urlparse(args.url).query)
        expected_cta = (_q0.get("cta_text") or [""])[0].strip()
    failures, notes = [], []
    pageerrors, console_errors, failed_requests = [], [], []
    result = {"ok": False, "mode": "LOCAL-BUILD", "failures": failures,
              "notes": notes, "pageerrors": pageerrors,
              "console_errors": console_errors,
              "failed_requests": failed_requests}

    def route_handler(route):
        req = route.request
        url = req.url
        host = urllib.parse.urlparse(url).netloc
        if host == "figurequick.com":
            parsed = urllib.parse.urlparse(url)
            path = parsed.path.lstrip("/")
            # CONV Phase 3: emulate the production validate-key endpoint
            # for the demo key (see _validate_key_demo). The sandbox
            # cannot reach Netlify Functions, and without this the
            # calculator page never sets data-embed="white-label", so
            # #fqCustomCtaBtn could never render in LOCAL-BUILD.
            if path == ".netlify/functions/validate-key":
                q = urllib.parse.parse_qs(parsed.query)
                valid = _validate_key_demo(
                    (q.get("key") or [""])[0],
                    (q.get("slug") or [""])[0],
                    (q.get("parent") or [""])[0])
                route.fulfill(status=200,
                              body=json.dumps({"valid": valid}),
                              content_type="application/json")
                return
            if not path:
                path = "index.html"
            local = os.path.join(args.site_dir, path)
            if os.path.isfile(local):
                ctype, _ = mimetypes.guess_type(local)
                with open(local, "rb") as f:
                    body = f.read()
                route.fulfill(status=200, body=body,
                              content_type=ctype or "text/html")
                return
            route.abort()
            return
        if any(t in host for t in THIRD_PARTY_OK):
            notes.append(f"third-party request aborted (sandbox-blocked, "
                         f"expected): {url[:100]}")
            route.abort()
            return
        route.continue_()

    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=CHROMIUM_EXE,
                                     args=["--no-sandbox"])
        page = browser.new_page(viewport={"width": 1280, "height": 800})
        page.on("pageerror", lambda e: pageerrors.append(str(e)))
        page.on("console",
                lambda m: console_errors.append(m.text)
                if m.type == "error" else None)
        page.on("requestfailed",
                lambda r: failed_requests.append(
                    f"{r.url[:110]} :: {r.failure or ''}"))
        page.route("**://figurequick.com/**", route_handler)
        try:
            page.goto(args.url, wait_until="domcontentloaded", timeout=30000)
            page.wait_for_selector("iframe.demo-frame", timeout=15000)
            frame_el = page.locator("#fqDemoFrame")
            frame_el.scroll_into_view_if_needed(timeout=10000)
            page.wait_for_timeout(2500)
            # CONV Phase 3: wait until the customizer has settled the
            # iframe on its FINAL src (slug + cta_text) before any
            # in-iframe check — the src changes twice on load (preview
            # engine, then customizer), and checks raced the reload
            # (flaky #resultsSection / #fqCustomCtaBtn timeouts).
            try:
                page.wait_for_function(
                    """(args) => {
                      const f = document.querySelector(
                        'iframe.demo-frame');
                      if (!f) return false;
                      const s = f.getAttribute('src') || '';
                      if (!s.includes(args.slug + '.html')) return false;
                      if (args.cta && !s.includes('cta_text=')) {
                        return false;
                      }
                      return true;
                    }""",
                    arg={"slug": args.slug, "cta": expected_cta},
                    timeout=20000)
            except Exception:
                pass  # the per-check failures below report specifics
            # FrameLocator for all in-iframe checks. (In Playwright
            # Python, Locator.content_frame is a PROPERTY, not a method —
            # calling it raises TypeError. FrameLocator.locator() +
            # Locator.evaluate() is the supported path.)
            frame = page.frame_locator("iframe.demo-frame")

            # --- 1. brand name displayed
            brand_val = page.input_value("#fqCustBrand")
            if brand_val != args.brand:
                failures.append(
                    f"brand input shows {brand_val!r}, expected "
                    f"{args.brand!r}")
            try:
                brand_line = page.inner_text("#fqDemoBrandName").strip()
                if brand_line != args.brand:
                    failures.append(
                        f"demo brand line shows {brand_line!r}, expected "
                        f"{args.brand!r}")
                if not page.locator("#fqDemoBrandLine").is_visible():
                    failures.append("demo brand line not visible")
            except Exception as e:
                failures.append(f"could not read demo brand line: {e}")

            # --- 2. color input + picker reflect the hex
            color_val = page.input_value("#fqCustColor")
            if color_val.upper() != hex6:
                failures.append(f"color input shows {color_val!r}, "
                                f"expected {hex6!r}")
            picker_val = page.input_value("#fqCustColorPicker")
            if picker_val.lower() != ("#" + hex6).lower():
                failures.append(f"color picker shows {picker_val!r}, "
                                f"expected #{hex6!r}")

            # --- 3. button preview background matches the hex
            btn_bg = page.locator("#fqCustBtnPreview").evaluate(
                "el => getComputedStyle(el).backgroundColor")
            if btn_bg != rgb_of(hex6):
                failures.append(f"button preview background is {btn_bg}, "
                                f"expected {rgb_of(hex6)}")

            # --- 4. iframe src = exact intended slug + accent, no fallback
            src = page.get_attribute("iframe.demo-frame", "src") or ""
            if f"{args.slug}.html" not in src:
                failures.append(
                    f"iframe src is {src[:140]!r} — does NOT contain "
                    f"expected slug {args.slug}.html (possible silent "
                    f"fallback to mortgage)")
            if args.slug != "mortgage-calculator" and \
                    "mortgage-calculator.html" in src:
                failures.append(
                    f"iframe src fell back to mortgage: {src[:140]!r}")
            if f"accent={hex6}" not in src and \
                    f"accent={hex6.lower()}" not in src:
                failures.append(
                    f"iframe src lacks &accent={hex6}: {src[:140]!r}")

            # --- 4b. CONV Phase 3: iframe src carries the niche &cta_text
            #     (the white-label customizer forwards the page's
            #     ?cta_text= into the demo iframe src). Without it the
            #     CTA button cannot render at all.
            if not expected_cta:
                failures.append(
                    "no &cta_text on the preview URL — #fqCustomCtaBtn "
                    "cannot render (CONV Phase 3 requires a niche CTA)")
            else:
                # Compare DECODED values: the customizer emits %20
                # (encodeURIComponent) while the research worker emits +
                # (urlencode) — both decode to the same text.
                src_q = urllib.parse.parse_qs(
                    urllib.parse.urlparse(src).query)
                src_cta = (src_q.get("cta_text") or [""])[0]
                if src_cta != expected_cta:
                    failures.append(
                        f"iframe src cta_text is {src_cta!r}, expected "
                        f"{expected_cta!r}: {src[:160]!r}")

            # --- 5. iframe renders computed hero output
            try:
                frame.locator("#resultsSection").wait_for(
                    state="visible", timeout=20000)
                res_text = frame.locator("#resultsSection").inner_text(
                    timeout=5000)
                if len(res_text.strip()) < 5 or not any(
                        ch.isdigit() for ch in res_text):
                    failures.append(
                        "iframe #resultsSection has no visible computed "
                        f"output (text={res_text[:80]!r})")
                else:
                    notes.append("iframe hero output visible: "
                                 + res_text.strip().splitlines()[0][:80])
            except Exception as e:
                failures.append(f"iframe #resultsSection not visible: {e}")

            # --- 5b. CONV Phase 3: visible #fqCustomCtaBtn in the iframe
            #     with the exact CTA text and min-height >= 44px.
            if expected_cta:
                try:
                    btn = frame.locator("#fqCustomCtaBtn")
                    btn.wait_for(state="visible", timeout=15000)
                    info = btn.evaluate(
                        "el => ({text: el.textContent.trim(), "
                        "minH: parseFloat(getComputedStyle(el).minHeight), "
                        "h: el.getBoundingClientRect().height})")
                    if info["text"] != expected_cta:
                        failures.append(
                            f"#fqCustomCtaBtn text is {info['text']!r}, "
                            f"expected {expected_cta!r}")
                    if info["minH"] < 44 and info["h"] < 44:
                        failures.append(
                            "#fqCustomCtaBtn too short: min-height "
                            f"{info['minH']}px, height {info['h']}px "
                            "(must be >= 44px)")
                    else:
                        notes.append(
                            "#fqCustomCtaBtn visible: "
                            f"{info['text']!r} "
                            f"(min-height {info['minH']}px)")
                except Exception as e:
                    failures.append(
                        "#fqCustomCtaBtn not visible in iframe: "
                        f"{type(e).__name__}: {e}")

            # --- 6. zero uncaught pageerrors (checked at the end)
            # --- 7. overflow at 1280px (parent + iframe)
            for label, w in (("desktop 1280px", 1280),):
                ov = page.evaluate(
                    "() => ({sw: document.documentElement.scrollWidth,"
                    " iw: window.innerWidth})")
                if ov["sw"] > ov["iw"]:
                    failures.append(
                        f"horizontal overflow at {label}: scrollWidth "
                        f"{ov['sw']} > innerWidth {ov['iw']}")
                try:
                    fov = frame.locator("html").evaluate(
                        "el => ({sw: el.scrollWidth,"
                        " iw: window.innerWidth})")
                    if fov["sw"] > fov["iw"]:
                        failures.append(
                            f"iframe horizontal overflow at {label}: "
                            f"scrollWidth {fov['sw']} > innerWidth "
                            f"{fov['iw']}")
                except Exception as e:
                    failures.append(f"could not measure iframe overflow "
                                    f"at {label}: {e}")

            # --- mobile 390px: resize and re-check overflow + visibility
            page.set_viewport_size({"width": 390, "height": 844})
            page.wait_for_timeout(1200)
            ov = page.evaluate(
                "() => ({sw: document.documentElement.scrollWidth,"
                " iw: window.innerWidth})")
            if ov["sw"] > ov["iw"]:
                failures.append(
                    f"horizontal overflow at mobile 390px: scrollWidth "
                    f"{ov['sw']} > innerWidth {ov['iw']}")
            try:
                fov = frame.locator("html").evaluate(
                    "el => ({sw: el.scrollWidth,"
                    " iw: window.innerWidth})")
                if fov["sw"] > fov["iw"]:
                    failures.append(
                        "iframe horizontal overflow at mobile 390px: "
                        f"scrollWidth {fov['sw']} > innerWidth {fov['iw']}")
            except Exception as e:
                failures.append("could not measure iframe overflow at "
                                f"mobile 390px: {e}")
            if expected_cta:
                try:
                    if not frame.locator(
                            "#fqCustomCtaBtn").is_visible():
                        failures.append(
                            "#fqCustomCtaBtn not visible at mobile 390px")
                except Exception as e:
                    failures.append(
                        "could not check #fqCustomCtaBtn at mobile "
                        f"390px: {e}")
            if not page.locator("#fqCustBrand").is_visible():
                failures.append("brand input not visible at 390px")
            if not page.locator("#fqCustColor").is_visible():
                failures.append("color input not visible at 390px")
        except Exception as e:
            import traceback
            tb = traceback.format_exc().strip().splitlines()
            failures.append(f"Playwright run exception: {type(e).__name__}: "
                            f"{e} | traceback: {' // '.join(tb[-3:])}")
        finally:
            if pageerrors:
                failures.append(
                    f"{len(pageerrors)} uncaught pageerror(s): "
                    + "; ".join(pageerrors[:3]))
            # Console 'error' entries that are only failed third-party
            # network loads are sandbox noise, not site errors.
            real_console = [c for c in console_errors
                            if "figurequick.com" in c
                            or "127.0.0.1" in c
                            or "Uncaught" in c
                            or "TypeError" in c or "ReferenceError" in c]
            if real_console:
                failures.append(
                    f"{len(real_console)} site console error(s): "
                    + "; ".join(real_console[:3]))
            result["ok"] = not failures
            result["iframe_src"] = ""
            try:
                result["iframe_src"] = (
                    page.get_attribute("iframe.demo-frame", "src") or "")
            except Exception:
                pass
            browser.close()
    print(json.dumps(result))
    sys.exit(0)


if __name__ == "__main__":
    main()
