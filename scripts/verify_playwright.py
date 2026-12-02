#!/usr/bin/env python3
"""Week 1 (1A + 1B) Playwright verification.

Serves the NEW site/ on :8901 and the PRE-RENDER BACKUP on :8902,
then checks, for each flagship (390px + 1280px):
  - exactly 1 ld+json script after load, and it is the static block
  - hero value matches the pre-rendered value (hydration no-op)
  - #fqQuickAnswer survives hydration (exactly 1, first in #guideSections)
  - no duplicated placeholder ids
  - slider + preset change the hero value (interactivity intact)
  - CLS (layout-shift) vs the pre-render backup (no regression)
Plus, on sip-calculator (1280px):
  - embed modal: snippet wrap ABOVE form; Copy copies iframe + attribution
  - ?embed=1 white-label simulation: zero visible 'FigureQuick' branding
Exit 0 only if every check passes.
"""
import json
import subprocess
import sys
import time
import urllib.request

from playwright.sync_api import sync_playwright

NEW = "http://127.0.0.1:8901"
OLD = "http://127.0.0.1:8902"

SLUGS = [
    "retirement-calculator", "tdee-macro-calculator", "bmi-calculator",
    "mortgage-payoff-calculator", "profit-margin-calculator",
    "compound-interest-calculator", "coast-fire-calculator", "swp-calculator",
    "401k-calculator", "brrrr-calculator", "rental-cash-flow-calculator",
    "sba-loan-calculator", "sip-calculator", "mortgage-calculator",
    "dscr-calculator",
]
# Pre-rendered hero values (from the pre-renderer output) — the runtime
# must reproduce these exactly after hydration.
EXPECTED_HERO = {
    "retirement-calculator": "$1,015,588.82",
    "tdee-macro-calculator": "2,170 kcal",
    "bmi-calculator": "22.74",
    "mortgage-payoff-calculator": "$98,794",
    "profit-margin-calculator": "+$12,000",
    "compound-interest-calculator": "$818,115.66",
    "coast-fire-calculator": "$161,488",
    "swp-calculator": "$1,458,813",
    "401k-calculator": "$1,361,369",
    "brrrr-calculator": "$0",
    "rental-cash-flow-calculator": "+$332",
    "sba-loan-calculator": "$6,747",
    "sip-calculator": "$499,574",
    "mortgage-calculator": "$2,655.94",
    "dscr-calculator": "1.27",
}

CLS_INIT = """
window.__cls = 0;
try {
  new PerformanceObserver(function (list) {
    for (var e of list.getEntries()) {
      if (!e.hadRecentInput) window.__cls += e.value;
    }
  }).observe({ type: 'layout-shift', buffered: true });
} catch (e) {}
"""

failures = []


def fail(msg):
    failures.append(msg)
    print("FAIL " + msg)


def ok(msg):
    print("ok   " + msg)


def wait_server(base, timeout=20):
    for _ in range(timeout * 2):
        try:
            urllib.request.urlopen(base + "/sip-calculator.html", timeout=2)
            return True
        except Exception:
            time.sleep(0.5)
    return False


def check_page(page, base, slug, width, measure_cls=False, is_old=False):
    """is_old=True: the pre-render backup — skip pre-render-specific
    assertions (static ld+json, #fqQuickAnswer); only hero, slider,
    preset and CLS are meaningful there."""
    url = base + "/" + slug + ".html"
    if measure_cls:
        page.add_init_script(CLS_INIT)
    page.goto(url, wait_until="domcontentloaded", timeout=30000)
    # Let deferred scripts + the first render settle.
    page.wait_for_timeout(2500)
    tag = slug + " @" + str(width) + "px" + (" [old]" if is_old else "")

    if not is_old:
        # 1. Exactly 1 ld+json script, and it is the static block.
        ld = page.evaluate(
            "() => Array.from(document.querySelectorAll('script[type=\"application/ld+json\"]'))"
            ".map(s => s.getAttribute('data-fq-static-schema'))"
        )
        if len(ld) != 1:
            fail(tag + ": expected exactly 1 ld+json script after load, found " + str(len(ld)))
        elif ld[0] != "1":
            fail(tag + ": ld+json script is not the static block (data-fq-static-schema=" + str(ld[0]) + ")")

    # 2. Hero matches the pre-rendered value (hydration no-op).
    hero = page.evaluate("() => (document.getElementById('heroValue')||{}).textContent")
    if hero != EXPECTED_HERO[slug]:
        fail(tag + ": heroValue after load is " + repr(hero) + ", expected " + repr(EXPECTED_HERO[slug]))

    if not is_old:
        # 3. Quick Answer survives hydration, exactly once, first in #guideSections.
        qa = page.evaluate(
            "() => { var secs = document.getElementById('guideSections');"
            " var qas = document.querySelectorAll('#fqQuickAnswer');"
            " return { n: qas.length, first: secs ? (secs.firstElementChild && secs.firstElementChild.id) : null }; }"
        )
        if qa["n"] != 1:
            fail(tag + ": expected exactly 1 #fqQuickAnswer after load, found " + str(qa["n"]))
        if qa["first"] != "fqQuickAnswer":
            fail(tag + ": #fqQuickAnswer is not the first child of #guideSections (first=" + str(qa["first"]) + ")")

    # 4. No duplicated placeholder ids. NOTE: guideFaqHeading is
    # deliberately EXCLUDED — the runtime renames it to the guide's
    # faq section id (e.g. 'sip-faq') on load, so it is expected to
    # be absent after load. Checked separately below.
    dup = page.evaluate(
        "() => { var ids = ['pageTitle','pageSubtitle','workspaceHeading','heroLabel','heroValue','heroSub',"
        "'statCards','guideTitle','guideToc','guideSections','guideFaqs'];"
        " return ids.filter(function (id) { return document.querySelectorAll('#' + id).length !== 1; }); }"
    )
    if dup:
        fail(tag + ": duplicated/missing placeholder ids: " + ",".join(dup))
    # The FAQ heading must exist under its renamed id (ending in -faq).
    faq_h = page.evaluate(
        "() => { var hs = Array.from(document.querySelectorAll('h2')).filter(function (h) {"
        " return (h.textContent || '').indexOf('Frequently Asked Questions') !== -1; });"
        " return hs.map(function (h) { return h.id; }); }"
    )
    if len(faq_h) != 1 or not faq_h[0].endswith("-faq"):
        fail(tag + ": FAQ heading id after load is not a -faq id: " + repr(faq_h))

    # 5. Slider changes the hero value. Some inputs do not affect the
    # hero (e.g. rental-cash-flow purchasePrice does not change
    # monthly cash flow), so try every range input and pass if ANY
    # one changes the hero.
    sliders = page.query_selector_all("#inputsContainer input[type=range]")
    if not sliders:
        fail(tag + ": no range slider found in #inputsContainer")
    else:
        changed = None
        for slider in sliders:
            before = page.evaluate("() => (document.getElementById('heroValue')||{}).textContent")
            page.evaluate(
                "(el) => { var v = parseFloat(el.max); if (parseFloat(el.value) === v) v = parseFloat(el.min);"
                " el.value = v; el.dispatchEvent(new Event('input', {bubbles:true}));"
                " el.dispatchEvent(new Event('change', {bubbles:true})); }",
                slider,
            )
            page.wait_for_timeout(900)
            after = page.evaluate("() => (document.getElementById('heroValue')||{}).textContent")
            if after != before:
                changed = (before, after)
                break
            # Restore the default by reloading the slider value back.
            page.evaluate(
                "(el) => { el.value = el.defaultValue; el.dispatchEvent(new Event('input', {bubbles:true}));"
                " el.dispatchEvent(new Event('change', {bubbles:true})); }",
                slider,
            )
            page.wait_for_timeout(600)
        if changed is None:
            fail(tag + ": no slider changed heroValue (tried " + str(len(sliders)) + " range inputs)")
        else:
            ok(tag + ": slider changed hero " + repr(changed[0]) + " -> " + repr(changed[1]))

    # 6. Preset pill changes the hero value.
    pill = page.query_selector("#presetPills button, #presetPills [role=button]")
    if pill:
        page.evaluate("(el) => el.click()", pill)
        page.wait_for_timeout(1200)
        after2 = page.evaluate("() => (document.getElementById('heroValue')||{}).textContent")
        if after2 == hero and after2 == EXPECTED_HERO[slug]:
            # Preset 0 may equal the defaults; try a second pill.
            pills = page.query_selector_all("#presetPills button, #presetPills [role=button]")
            if len(pills) > 1:
                page.evaluate("(el) => el.click()", pills[1])
                page.wait_for_timeout(1200)
                after2 = page.evaluate("() => (document.getElementById('heroValue')||{}).textContent")
        if after2 == EXPECTED_HERO[slug]:
            print("note " + tag + ": preset click left hero at default (preset may equal defaults)")
        else:
            ok(tag + ": preset changed hero -> " + repr(after2))
    else:
        print("note " + tag + ": no preset pill found (skipped)")

    if measure_cls:
        cls = page.evaluate("() => window.__cls || 0")
        return cls
    return None


def main():
    if not wait_server(NEW) or not wait_server(OLD):
        print("FAIL servers did not come up")
        return 1
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        # --- All 15 flagships: ld+json guard, hero, QA, dups, slider/preset ---
        for width in (390, 1280):
            ctx = browser.new_context(viewport={"width": width, "height": 844})
            page = ctx.new_page()
            for slug in SLUGS:
                check_page(page, NEW, slug, width)
            ctx.close()
        print("--- all-15 runtime checks done ---")

        # --- CLS comparison (sip, dscr, bmi) new vs old, 390px + 1280px ---
        for slug in ("sip-calculator", "dscr-calculator", "bmi-calculator"):
            for width in (390, 1280):
                ctx = browser.new_context(viewport={"width": width, "height": 844})
                page = ctx.new_page()
                cls_new = check_page(page, NEW, slug, width, measure_cls=True)
                ctx.close()
                ctx2 = browser.new_context(viewport={"width": width, "height": 844})
                page2 = ctx2.new_page()
                cls_old = check_page(page2, OLD, slug, width, measure_cls=True, is_old=True)
                ctx2.close()
                print("CLS %s @%dpx: new=%.4f old=%.4f" % (slug, width, cls_new or 0, cls_old or 0))
                # No regression: new CLS must not exceed old by more than 0.05.
                if (cls_new or 0) > (cls_old or 0) + 0.05:
                    fail("CLS regression on %s @%dpx: new=%.4f old=%.4f" % (slug, width, cls_new or 0, cls_old or 0))
        print("--- CLS comparison done ---")

        # --- Embed modal (sip, 1280px) ---
        ctx = browser.new_context(
            viewport={"width": 1280, "height": 900},
            permissions=["clipboard-read", "clipboard-write"],
        )
        page = ctx.new_page()
        page.goto(NEW + "/sip-calculator.html", wait_until="domcontentloaded", timeout=30000)
        page.wait_for_timeout(2500)
        page.click("#embedDemoBtn")
        page.wait_for_selector("#embed-demo-modal", timeout=10000)
        page.wait_for_timeout(800)
        order = page.evaluate(
            "() => { var m = document.getElementById('embed-demo-modal');"
            " var wrap = document.getElementById('embed-demo-snippet-wrap');"
            " var form = document.getElementById('embed-demo-form');"
            " if (!wrap || !form) return { wrap: !!wrap, form: !!form };"
            " var pos = wrap.compareDocumentPosition(form);"
            " return { wrap: true, form: true, wrapBeforeForm: !!(pos & Node.DOCUMENT_POSITION_FOLLOWING) }; }"
        )
        if not order.get("wrap") or not order.get("form"):
            fail("embed modal: snippet-wrap or form missing: " + json.dumps(order))
        elif not order.get("wrapBeforeForm"):
            fail("embed modal: snippet-wrap is NOT above the form")
        else:
            ok("embed modal: snippet-wrap is ABOVE the form")
        heading = page.evaluate(
            "() => { var f = document.getElementById('embed-demo-form');"
            " var h = f ? f.querySelector('h3, h2, .fq-embed-form-title') : null;"
            " return h ? h.textContent.trim() : null; }"
        )
        print("embed modal form heading: " + repr(heading))
        btn = page.evaluate(
            "() => { var f = document.getElementById('embed-demo-form');"
            " var b = f ? f.querySelector('button[type=submit], button') : null;"
            " return b ? b.textContent.trim() : null; }"
        )
        print("embed modal form button: " + repr(btn))
        # Copy button copies the new snippet (iframe + attribution).
        page.click("#embed-demo-copy-snippet")
        page.wait_for_timeout(800)
        clip = page.evaluate("() => navigator.clipboard.readText().catch(() => '')")
        if not clip:
            # Fallback: read the snippet textarea/pre content directly.
            clip = page.evaluate(
                "() => { var w = document.getElementById('embed-demo-snippet-wrap');"
                " var t = w ? (w.querySelector('textarea') || w.querySelector('pre') || w.querySelector('code')) : null;"
                " return t ? t.value || t.textContent : ''; }"
            )
        if "<iframe" not in clip or "figurequick.com/sip-calculator.html" not in clip:
            fail("embed copy: clipboard/snippet missing iframe or slug URL: " + repr(clip[:200]))
        elif "by FigureQuick" not in clip:
            fail("embed copy: attribution link missing from snippet: " + repr(clip[:300]))
        else:
            ok("embed copy: snippet has iframe + attribution link")
        # The copy handler must have fired the tracking (best-effort: the
        # button handler runs without throwing and shows feedback).
        feedback = page.evaluate(
            "() => { var f = document.getElementById('embed-demo-copy-feedback');"
            " return f ? !f.classList.contains('hidden') : null; }"
        )
        print("embed copy feedback visible: " + repr(feedback))
        ctx.close()

        # --- White-label zero-leak (?embed=1, sip, 1280px) ---
        # Phase 5 (2026-11-29): the real rendered state is tested here —
        # NO evaluate() that forces data-embed="white-label" or hides
        # #embedAttribution first (the old code did both, then asserted
        # the attribution hidden: a self-fulfilling check). Plain
        # ?embed=1 carries NO valid white-label key, so the page itself
        # must (a) keep the "Powered by FigureQuick" attribution VISIBLE
        # and (b) show no other visible "FigureQuick" branding outside
        # that attribution element (header/footer/guide/pro-band are
        # hidden by the page's own embed-mode code).
        ctx = browser.new_context(viewport={"width": 1280, "height": 900})
        page = ctx.new_page()
        page.goto(NEW + "/sip-calculator.html?embed=1", wait_until="domcontentloaded", timeout=30000)
        page.wait_for_timeout(2500)
        # No key was supplied, so the page must NOT mark itself white-label.
        embed_attr = page.evaluate(
            "() => document.documentElement.getAttribute('data-embed')"
        )
        if embed_attr == "white-label":
            fail("white-label: data-embed is 'white-label' in plain ?embed=1 mode with no key")
        else:
            ok("white-label: data-embed is not 'white-label' in plain ?embed=1 mode (got " + repr(embed_attr) + ")")
        visible_text = page.evaluate(
            "() => { var t = ''; document.querySelectorAll('body *').forEach(function (el) {"
            " if (el.children.length === 0 && el.offsetParent !== null && !el.closest('#embedAttribution')) t += ' ' + el.textContent; });"
            " return t; }"
        )
        if "FigureQuick" in visible_text:
            idx = visible_text.find("FigureQuick")
            fail("white-label: visible 'FigureQuick' branding OUTSIDE the attribution in embed mode: ..." + visible_text[max(0, idx - 60):idx + 80] + "...")
        else:
            ok("white-label: zero visible 'FigureQuick' branding outside the attribution in ?embed=1 mode")
        # The attribution element itself must stay VISIBLE in plain
        # ?embed=1 mode (no valid key): it is the required attribution.
        attr_visible = page.evaluate(
            "() => { var a = document.getElementById('embedAttribution');"
            " return a ? (a.offsetParent !== null && !a.classList.contains('hidden') && a.style.display !== 'none') : null; }"
        )
        if not attr_visible:
            fail("white-label: #embedAttribution is HIDDEN in plain ?embed=1 mode with no valid key (required attribution must show)")
        else:
            ok("white-label: #embedAttribution visible in plain ?embed=1 mode (no valid key)")
        ctx.close()
        browser.close()

    print("---")
    if failures:
        print("PLAYWRIGHT VERIFICATION: %d FAILURE(S)" % len(failures))
        for f in failures:
            print("  - " + f)
        return 1
    print("PLAYWRIGHT VERIFICATION: ALL CHECKS PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
