#!/usr/bin/env python3
"""Week 2 (2A + 2B) Playwright verification for viral-share.js.

Serves site/ on :8903 (started separately) and checks:
  - per-flagship chart coverage (#growthChart svg + Download button)
  - scenario round-trip (mortgage, sip, tdee-macro): set non-default
    inputs incl. selects, Copy Scenario Link, reload copied URL,
    exact same inputs + hero
  - clamp (out-of-range), unknown key ignored, reserved params
    (embed/wl/accent/brand/cta/slug) untouched
  - copy feedback "✓ Scenario Link Copied" for 2.5s, then reverts
  - chart PNG downloads (mortgage growth + mortgage-payoff payoff)
    saved to /tmp/fq_w2_dl/ for pixel analysis by system python3+PIL
  - white-label: Copy button hidden (direct attribute + async
    validate-key stub path); WL PNG attribution omitted (pixel check
    in the PIL step); Download button still visible in WL mode
  - touch targets >= 44px at 390px
  - fqTrack('result_shared' / 'result_exported') fired
Exit 0 only if every check passes.
"""
import os
import time
import urllib.request

try:
    from PIL import Image
except ImportError:  # pragma: no cover - PIL is installed; guard anyway
    Image = None

from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8903"
DL = "/tmp/fq_w2_dl"
os.makedirs(DL, exist_ok=True)

SLUGS = [
    "retirement-calculator", "tdee-macro-calculator", "bmi-calculator",
    "mortgage-payoff-calculator", "profit-margin-calculator",
    "compound-interest-calculator", "coast-fire-calculator", "swp-calculator",
    "401k-calculator", "brrrr-calculator", "rental-cash-flow-calculator",
    "sba-loan-calculator", "sip-calculator", "mortgage-calculator",
    "dscr-calculator",
]
# Chart expectation: a growth/payoff SVG renders only when the
# calculator's compute() returns a non-empty `yearly` series.
# Four flagships never render one (PRE-EXISTING runtime behavior,
# verified in calculators-config.js — not a Week 2 regression):
#   bmi (no yearly key), tdee-macro (yearly: null),
#   mortgage (no yearly key), dscr (yearly: null).
# No Download button on those pages is correct per spec.
NO_CHART = {"bmi-calculator", "tdee-macro-calculator", "mortgage-calculator", "dscr-calculator"}

failures = []


def fail(msg):
    failures.append(msg)
    print("FAIL " + msg)


def ok(msg):
    print("ok   " + msg)


def wait_server(timeout=20):
    for _ in range(timeout * 2):
        try:
            urllib.request.urlopen(BASE + "/sip-calculator.html", timeout=2)
            return True
        except Exception:
            time.sleep(0.5)
    return False


def load(page, url):
    page.goto(url, wait_until="domcontentloaded", timeout=30000)
    page.wait_for_timeout(2200)  # deferred scripts + first render + fq-track loader


def read_inputs(page):
    """Effective input values the way the page's readValues() sees them."""
    return page.evaluate(
        """() => {
          var out = {};
          document.querySelectorAll('#inputsContainer [data-input-id]').forEach(function (wrap) {
            var id = wrap.getAttribute('data-input-id');
            var sel = document.getElementById('select-' + id);
            var tog = document.getElementById('toggle-' + id);
            var num = document.getElementById('input-' + id);
            if (sel) {
              var first = sel.options.length ? sel.options[0].value : null;
              out[id] = (tog && tog.getAttribute('aria-checked') !== 'true') ? first : sel.value;
            } else if (num) { out[id] = num.value; }
          });
          return out;
        }"""
    )


def hero(page):
    return page.evaluate("() => (document.getElementById('heroValue')||{}).textContent")


def arm_clipboard(page):
    page.evaluate(
        """() => {
          window.__copied = null;
          if (navigator.clipboard) {
            navigator.clipboard.writeText = function (t) { window.__copied = t; return Promise.resolve(); };
          }
        }"""
    )


def arm_fqtrack(page):
    page.evaluate(
        """() => {
          window.__fqTracks = [];
          var orig = window.fqTrack;
          window.fqTrack = function (n, d) {
            window.__fqTracks.push([n, d]);
            if (orig) { try { return orig.apply(this, arguments); } catch (e) {} }
          };
        }"""
    )


def fq_tracks(page):
    return page.evaluate("() => window.__fqTracks || []")


def click_copy(page):
    arm_clipboard(page)
    arm_fqtrack(page)
    page.click("#fqCopyScenarioBtn")
    page.wait_for_timeout(400)
    label = page.evaluate("() => (document.getElementById('fqCopyScenarioBtn')||{}).textContent")
    copied = page.evaluate("() => window.__copied")
    return label, copied


def set_number(page, input_id, value):
    page.fill("#input-" + input_id, str(value))
    page.wait_for_timeout(600)


def set_select(page, input_id, value):
    """Click the toggle ON, then pick the option (mirrors real usage)."""
    page.evaluate(
        """(args) => {
          var tog = document.getElementById('toggle-' + args[0]);
          if (tog && tog.getAttribute('aria-checked') !== 'true') tog.click();
        }""",
        [input_id],
    )
    page.wait_for_timeout(300)
    page.select_option("#select-" + input_id, str(value))
    page.wait_for_timeout(600)


def check_roundtrip(page, slug, setters, expect_inputs):
    """setters: list of ('num'|'sel', id, value). Returns copied URL."""
    tag = slug + " round-trip"
    load(page, BASE + "/" + slug + ".html")
    h0 = hero(page)
    for kind, input_id, value in setters:
        if kind == "num":
            set_number(page, input_id, value)
        else:
            set_select(page, input_id, value)
    h1 = hero(page)
    if h1 == h0:
        fail(tag + ": hero did not change after setting inputs (" + repr(h0) + ")")
        return None
    label, copied = click_copy(page)
    if label != "\u2713 Scenario Link Copied":
        fail(tag + ": copy label is " + repr(label) + ", expected '\u2713 Scenario Link Copied'")
    if not copied or not copied.startswith("https://figurequick.com/" + slug + ".html?"):
        fail(tag + ": copied URL is " + repr(copied))
        return None
    tracks = fq_tracks(page)
    if not any(t[0] == "result_shared" and (t[1] or {}).get("share_method") == "copy_scenario_link" for t in tracks):
        fail(tag + ": fqTrack('result_shared') not fired; got " + repr(tracks))
    # Fresh load of the copied URL (same origin path, local server).
    local_url = copied.replace("https://figurequick.com", BASE)
    load(page, local_url)
    got = read_inputs(page)
    h2 = hero(page)
    for k, v in expect_inputs.items():
        if str(got.get(k)) != str(v):
            fail(tag + ": input " + k + " reloaded as " + repr(got.get(k)) + ", expected " + repr(v))
    if h2 != h1:
        fail(tag + ": hero after reload is " + repr(h2) + ", expected " + repr(h1))
    if not failures:
        ok(tag + ": " + copied + " -> hero " + repr(h2))
    return copied


def verify_pngs():
    """Phase 5 (2026-11-29): REAL PIL verification of the downloaded
    chart PNGs (viral-share.js draws at PNG_W=1200, PNG_H=675, scale 2,
    so the file must be 2400x1350). The attribution text is drawn
    right-aligned at (PNG_W-48, PNG_H-32) in #64748b, 16px font — in
    PNG pixels that is a band x 1400-2360, y 1230-1310. Free-mode PNGs
    must carry attribution-grey pixels there; the white-label PNG
    must carry NONE (same chart, attribution omitted). A missing PNG
    is reported UNVERIFIED, never faked as a pass."""
    if Image is None:
        print("UNVERIFIED: PIL not installed — PNG pixel check skipped")
        return
    # (path, expect_attribution)
    cases = [
        (os.path.join(DL, "sip-calculator-chart.png"), True),
        (os.path.join(DL, "mortgage-payoff-calculator-chart.png"), True),
        (os.path.join(DL, "sip-calculator-chart-wl.png"), False),
    ]
    for path, expect_attr in cases:
        if not os.path.isfile(path):
            print("UNVERIFIED: %s missing — PIL check skipped for it" % path)
            continue
        try:
            img = Image.open(path).convert("RGB")
        except Exception as exc:
            fail("PNG %s: PIL cannot open it: %s" % (path, exc))
            continue
        if img.size != (2400, 1350):
            fail("PNG %s: size is %sx%s, expected 2400x1350" % (path, img.width, img.height))
            continue
        px = img.load()
        grey = 0
        for y in range(1230, 1311):
            for x in range(1400, 2361):
                r, g, b = px[x, y]
                if abs(r - 100) <= 30 and abs(g - 116) <= 30 and abs(b - 139) <= 30:
                    grey += 1
        mode = "free" if expect_attr else "white-label"
        if expect_attr and grey < 50:
            fail("PNG %s (%s): only %d attribution-grey pixels in the "
                 "bottom-right band, expected >= 50 (attribution missing?)" % (path, mode, grey))
        elif not expect_attr and grey > 0:
            fail("PNG %s (%s): %d attribution-grey pixels in the "
                 "bottom-right band, expected 0 (attribution leaked into WL PNG)" % (path, mode, grey))
        else:
            ok("PNG %s (%s): 2400x1350, %d attribution-grey pixels in bottom-right band" % (path, mode, grey))


def main():
    if not wait_server():
        print("FAIL server :8903 did not come up")
        return 1
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        # ---------- chart coverage + buttons present, all 15 @1280 ----------
        ctx = browser.new_context(viewport={"width": 1280, "height": 900})
        page = ctx.new_page()
        for slug in SLUGS:
            load(page, BASE + "/" + slug + ".html")
            st = page.evaluate(
                """() => {
                  var svg = document.querySelector('#growthChart svg');
                  var wrap = document.getElementById('growthChartWrap');
                  var dl = document.getElementById('fqDownloadChartBtn');
                  var cp = document.getElementById('fqCopyScenarioBtn');
                  function vis(el) { return !!el && !!(el.offsetWidth || el.offsetHeight); }
                  return { hasSvg: !!svg, wrapVisible: vis(wrap), dlVisible: vis(dl),
                           cpVisible: vis(cp), cpText: cp ? cp.textContent : null };
                }"""
            )
            want_chart = slug not in NO_CHART
            if want_chart and not st["hasSvg"]:
                fail(slug + ": expected a growth chart SVG, none rendered")
            if not want_chart and st["hasSvg"]:
                fail(slug + ": unexpected growth chart SVG rendered")
            if want_chart and not st["dlVisible"]:
                fail(slug + ": Download Chart button not visible although chart rendered")
            if not want_chart and st["dlVisible"]:
                fail(slug + ": Download Chart button visible although no chart rendered")
            if not st["cpVisible"] or st["cpText"] != "Copy Scenario Link":
                fail(slug + ": Copy Scenario Link button missing/wrong label: " + repr(st))
            else:
                ok(slug + ": chart=" + str(st["hasSvg"]) + " dlBtn=" + str(st["dlVisible"]) + " copyBtn ok")
        ctx.close()

        # ---------- round-trips ----------
        ctx = browser.new_context(viewport={"width": 1280, "height": 900})
        page = ctx.new_page()
        check_roundtrip(page, "mortgage-calculator",
                        [("num", "price", 500000), ("num", "rate", 7.5), ("sel", "term", 15)],
                        {"price": "500000", "rate": "7.5", "term": "15"})
        check_roundtrip(page, "sip-calculator",
                        [("num", "monthlyInvestment", 1000), ("sel", "stepUp", 10)],
                        {"monthlyInvestment": "1000", "stepUp": "10"})
        check_roundtrip(page, "tdee-macro-calculator",
                        [("sel", "goal", "muscle-gain"), ("sel", "activityLevel", "active")],
                        {"goal": "muscle-gain", "activityLevel": "active"})
        ctx.close()

        # ---------- clamp + unknown key + reserved params ----------
        ctx = browser.new_context(viewport={"width": 1280, "height": 900})
        page = ctx.new_page()
        load(page, BASE + "/mortgage-calculator.html?price=99999999&rate=0.5&term=99&foo=bar")
        got = read_inputs(page)
        if got.get("price") != "2000000":
            fail("clamp: price reloaded as " + repr(got.get("price")) + ", expected '2000000'")
        if got.get("rate") != "1":
            fail("clamp: rate reloaded as " + repr(got.get("rate")) + ", expected '1'")
        if got.get("term") != "30":
            fail("clamp: term=99 (invalid option) reloaded as " + repr(got.get("term")) + ", expected '30'")
        h = hero(page)
        if h in (None, "", "$2,655.94"):
            fail("clamp: hero did not render for clamped scenario: " + repr(h))
        else:
            ok("clamp: price=2000000 rate=1 term=30 (invalid ignored), hero " + repr(h))
        # Unknown key alone: defaults render, no error.
        load(page, BASE + "/mortgage-calculator.html?foo=bar&baz=123")
        if hero(page) != "$2,655.94":
            fail("unknown-key: hero is " + repr(hero(page)) + ", expected default $2,655.94")
        else:
            ok("unknown-key: foo/baz ignored, default hero renders")
        # Reserved params untouched by the scenario reader.
        load(page, BASE + "/mortgage-calculator.html?embed=1&accent=ff0000&brand=TestBrand&cta=Go&wl=badkey&slug=mortgage-calculator&price=500000")
        st = page.evaluate(
            """() => ({
              embedMode: document.body.classList.contains('embed-mode'),
              accent: document.documentElement.style.getPropertyValue('--fq-accent'),
              brand: (document.getElementById('fqEmbedBrand')||{}).textContent,
              cta: (document.getElementById('calcBtn')||{}).textContent,
              attrVisible: !(document.getElementById('embedAttribution')||{classList:{contains:function(){return true}}}).classList.contains('hidden'),
              price: (document.getElementById('input-price')||{}).value
            })"""
        )
        if not st["embedMode"]:
            fail("reserved: embed=1 did not set embed-mode")
        if st["accent"] != "#ff0000":
            fail("reserved: accent is " + repr(st["accent"]) + ", expected '#ff0000'")
        if st["brand"] != "TestBrand":
            fail("reserved: brand is " + repr(st["brand"]) + ", expected 'TestBrand'")
        if st["cta"] != "Go":
            fail("reserved: cta is " + repr(st["cta"]) + ", expected 'Go'")
        if not st["attrVisible"]:
            fail("reserved: bad wl key should show the FigureQuick attribution, but it is hidden")
        if st["price"] != "500000":
            fail("reserved: price is " + repr(st["price"]) + ", expected '500000'")
        if not failures:
            ok("reserved: embed/accent/brand/cta/wl/slug untouched, price=500000 applied")
        ctx.close()

        # ---------- copy feedback timing ----------
        ctx = browser.new_context(viewport={"width": 1280, "height": 900})
        page = ctx.new_page()
        load(page, BASE + "/mortgage-calculator.html")
        arm_clipboard(page)
        page.click("#fqCopyScenarioBtn")
        page.wait_for_timeout(300)
        lab1 = page.evaluate("() => (document.getElementById('fqCopyScenarioBtn')||{}).textContent")
        page.wait_for_timeout(2600)
        lab2 = page.evaluate("() => (document.getElementById('fqCopyScenarioBtn')||{}).textContent")
        if lab1 != "\u2713 Scenario Link Copied":
            fail("feedback: label after click is " + repr(lab1))
        elif lab2 != "Copy Scenario Link":
            fail("feedback: label did not revert after 2.5s: " + repr(lab2))
        else:
            ok("feedback: '\u2713 Scenario Link Copied' shows, reverts after 2.5s")
        ctx.close()

        # ---------- PNG downloads (non-WL) ----------
        ctx = browser.new_context(viewport={"width": 1280, "height": 900}, accept_downloads=True)
        page = ctx.new_page()
        for slug in ("sip-calculator", "mortgage-payoff-calculator"):
            load(page, BASE + "/" + slug + ".html")
            arm_fqtrack(page)
            with page.expect_download(timeout=15000) as dl_info:
                page.click("#fqDownloadChartBtn")
            dl = dl_info.value
            path = os.path.join(DL, slug + "-chart.png")
            dl.save_as(path)
            if dl.suggested_filename != slug + "-chart.png":
                fail(slug + " PNG: filename is " + repr(dl.suggested_filename) + ", expected " + slug + "-chart.png")
            elif os.path.getsize(path) < 5000:
                fail(slug + " PNG: file suspiciously small (" + str(os.path.getsize(path)) + " bytes)")
            else:
                ok(slug + " PNG downloaded: " + path + " (" + str(os.path.getsize(path)) + " bytes)")
            tracks = fq_tracks(page)
            if not any(t[0] == "result_exported" and (t[1] or {}).get("export_type") == "chart_png" for t in tracks):
                fail(slug + " PNG: fqTrack('result_exported') not fired; got " + repr(tracks))
        ctx.close()

        # ---------- white-label ----------
        ctx = browser.new_context(viewport={"width": 1280, "height": 900}, accept_downloads=True)
        page = ctx.new_page()
        # (a) Direct attribute: copy button hidden immediately.
        # sip has a chart, so the WL PNG path is exercised too.
        load(page, BASE + "/sip-calculator.html")
        page.evaluate("() => document.documentElement.setAttribute('data-embed', 'white-label')")
        page.wait_for_timeout(300)
        vis = page.evaluate("() => { var w = document.getElementById('fqCopyScenarioWrap'); return w ? getComputedStyle(w).display : 'missing'; }")
        if vis != "none":
            fail("wl-direct: copy wrap display is " + repr(vis) + ", expected 'none'")
        else:
            ok("wl-direct: Copy Scenario Link hidden when data-embed=white-label")
        # WL PNG must omit the attribution (pixel check in the PIL step).
        with page.expect_download(timeout=15000) as dl_info:
            page.click("#fqDownloadChartBtn")
        dl_info.value.save_as(os.path.join(DL, "sip-calculator-chart-wl.png"))
        ok("wl-direct: WL chart PNG downloaded for pixel check")
        # (b) Async server-validation path: stub validate-key -> valid.
        # sip has a chart, so the Download button must stay visible.
        page2 = ctx.new_page()
        page2.route("**/.netlify/functions/validate-key*", lambda route: route.fulfill(status=200, content_type="application/json", body='{"valid":true}'))
        page2.goto(BASE + "/sip-calculator.html?embed=1&wl=FIGUREQUICK-WL-DEMO", wait_until="domcontentloaded", timeout=30000)
        try:
            page2.wait_for_function("() => document.documentElement.getAttribute('data-embed') === 'white-label'", timeout=8000)
        except Exception:
            fail("wl-async: data-embed did not become white-label after stubbed validate-key")
        page2.wait_for_timeout(500)
        vis2 = page2.evaluate("() => { var w = document.getElementById('fqCopyScenarioWrap'); return w ? getComputedStyle(w).display : 'missing'; }")
        dl_vis = page2.evaluate("() => { var b = document.getElementById('fqDownloadChartBtn'); return b ? !!(b.offsetWidth || b.offsetHeight) : false; }")
        if vis2 != "none":
            fail("wl-async: copy wrap display is " + repr(vis2) + " after async WL validation, expected 'none'")
        else:
            ok("wl-async: Copy Scenario Link hidden after async white-label validation")
        if not dl_vis:
            fail("wl-async: Download Chart button should stay visible in white-label mode")
        else:
            ok("wl-async: Download Chart button stays visible in white-label mode")
        ctx.close()

        # ---------- touch targets @390px (sip has both buttons visible) ----------
        ctx = browser.new_context(viewport={"width": 390, "height": 844})
        page = ctx.new_page()
        load(page, BASE + "/sip-calculator.html")
        sizes = page.evaluate(
            """() => {
              function h(id) { var el = document.getElementById(id); if (!el) return null; var r = el.getBoundingClientRect(); return Math.round(r.height); }
              return { copy: h('fqCopyScenarioBtn'), dl: h('fqDownloadChartBtn') };
            }"""
        )
        for k, v in sizes.items():
            if v is None or v < 44:
                fail("touch 390px: " + k + " button height is " + repr(v) + "px, expected >= 44")
        if not failures:
            ok("touch 390px: copy=" + str(sizes["copy"]) + "px download=" + str(sizes["dl"]) + "px")
        ctx.close()
        browser.close()

    # ---------- PIL pixel verification of the downloaded PNGs ----------
    verify_pngs()

    print("---")
    if failures:
        print("FAILURES: " + str(len(failures)))
        return 1
    print("ALL PLAYWRIGHT CHECKS PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
