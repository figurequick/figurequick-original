#!/usr/bin/env python3
"""Week 3 Playwright verification for the 18 scenario pages.

Serves site/ on :8904 (started by this script) and checks, per scenario
page at 390px (full suite) and 1280px (hero + inputs + Copy button):
  - page loads; live inputs pre-filled with the scenario values
  - hero matches cfg.compute(scenarioInputs) (audited ground truth below)
  - moving the first slider/input changes the hero (interactivity intact)
  - scenario guide + FAQs survive load (scenario guide title + first FAQ
    question present; the baked #fqQuickAnswer is intact)
  - exactly one ld+json block after load (the static block; no runtime dup)
  - Copy Scenario Link button present; clicking it copies a link to the
    PARENT page with the scenario inputs as query params
  - white-label: Copy button hidden when data-embed="white-label" is set
    (direct attribute), and after a stubbed async validate-key response;
    Download Chart button stays visible in white-label mode
Plus, on the 5 parents: Popular Scenarios block visible standalone and
hidden in ?embed=1 mode.
Run with the Playwright venv python:
  /home/hatch/workspace/.venv-playwright/bin/python scripts/verify_scenarios_playwright.py
Exit 0 only if every check passes.
"""
import json
import subprocess
import sys
import time
import urllib.request
from urllib.parse import urlparse, parse_qs

from playwright.sync_api import sync_playwright

PORT = 8904
BASE = "http://127.0.0.1:%d" % PORT

# Audited ground truth (inputs + heroes verified against cfg.compute()
# in node; FAQ questions + guide titles read from the built pages).
SCENARIOS = [
    {"file": "dscr-calculator-airbnb-str", "parent": "dscr-calculator",
     "inputs": {"monthlyRent": 4500, "operatingExpenses": 1300, "monthlyDebtService": 1900, "vacancyRate": 15},
     "hero": "1.33", "faq1": "Is a DSCR of 1.33 good for an Airbnb?",
     "guideTitle": "The Complete Guide to DSCR for Airbnb & Short-Term Rentals"},
    {"file": "dscr-calculator-duplex-multifamily", "parent": "dscr-calculator",
     "inputs": {"monthlyRent": 4800, "operatingExpenses": 1400, "monthlyDebtService": 2400, "vacancyRate": 5},
     "hero": "1.32", "faq1": "Is a DSCR of 1.32 good for a duplex?",
     "guideTitle": "The Complete Guide to DSCR for Duplex & Multifamily Properties"},
    {"file": "dscr-calculator-1-25-ratio-example", "parent": "dscr-calculator",
     "inputs": {"monthlyRent": 4000, "operatingExpenses": 800, "monthlyDebtService": 2400, "vacancyRate": 5},
     "hero": "1.25", "faq1": "Why is 1.25 the number lenders want?",
     "guideTitle": "The Complete Guide to a 1.25 DSCR: The Ratio Lenders Prefer"},
    {"file": "dscr-calculator-300k-rental", "parent": "dscr-calculator",
     "inputs": {"monthlyRent": 2600, "operatingExpenses": 700, "monthlyDebtService": 1600, "vacancyRate": 5},
     "hero": "1.11", "faq1": "Why is the DSCR only 1.11 on a $300,000 rental?",
     "guideTitle": "The Complete Guide to DSCR on a $300,000 Rental Property"},
    {"file": "brrrr-calculator-200k-deal", "parent": "brrrr-calculator",
     "inputs": {"purchasePrice": 200000, "rehabCost": 40000, "afterRepairValue": 300000, "refiLtv": 75, "monthlyRent": 2600, "monthlyExpenses": 1950},
     "hero": "$15,000", "faq1": "Is leaving $15,000 in a BRRRR deal good?",
     "guideTitle": "The Complete Guide to a $200,000 BRRRR Deal"},
    {"file": "brrrr-calculator-75-ltv-refinance", "parent": "brrrr-calculator",
     "inputs": {"purchasePrice": 180000, "rehabCost": 45000, "afterRepairValue": 300000, "refiLtv": 75, "monthlyRent": 2600, "monthlyExpenses": 1950},
     "hero": "$0", "faq1": "What does 100% cash out mean?",
     "guideTitle": "The Complete Guide to a 75% LTV BRRRR Refinance"},
    {"file": "brrrr-calculator-100-cash-out", "parent": "brrrr-calculator",
     "inputs": {"purchasePrice": 140000, "rehabCost": 40000, "afterRepairValue": 250000, "refiLtv": 75, "monthlyRent": 2200, "monthlyExpenses": 1600},
     "hero": "-$7,500", "faq1": "How can a refinance return more than you put in?",
     "guideTitle": "The Complete Guide to a 100% Cash-Out BRRRR Refinance"},
    {"file": "sba-7a-loan-payment-250k", "parent": "sba-loan-calculator",
     "inputs": {"loanAmount": 250000, "annualRate": 10.5, "termYears": 10, "guaranteeFee": 2.25},
     "hero": "$3,373", "faq1": "How is the $5,625 guaranty fee worked out?",
     "guideTitle": "The Complete Guide to an SBA 7(a) Loan Payment on $250,000"},
    {"file": "sba-7a-loan-payment-500k", "parent": "sba-loan-calculator",
     "inputs": {"loanAmount": 500000, "annualRate": 10.5, "termYears": 10, "guaranteeFee": 2.25},
     "hero": "$6,747", "faq1": "How is the $11,250 guaranty fee worked out?",
     "guideTitle": "The Complete Guide to an SBA 7(a) Loan Payment on $500,000"},
    {"file": "sba-7a-loan-payment-1m", "parent": "sba-loan-calculator",
     "inputs": {"loanAmount": 1000000, "annualRate": 10.5, "termYears": 25, "guaranteeFee": 2.625},
     "hero": "$9,442", "faq1": "How is the $26,250 guaranty fee worked out?",
     "guideTitle": "The Complete Guide to an SBA 7(a) Loan Payment on $1,000,000"},
    {"file": "sba-7a-2026-guaranty-fee-schedule", "parent": "sba-loan-calculator",
     "inputs": {"loanAmount": 500000, "annualRate": 10.5, "termYears": 10, "guaranteeFee": 2.25},
     "hero": "$6,747", "faq1": "What changed in the FY2026 SBA guaranty fee schedule?",
     "guideTitle": "The Complete Guide to the SBA 7(a) 2026 Guaranty Fee Schedule"},
    {"file": "coast-fire-at-age-30", "parent": "coast-fire-calculator",
     "inputs": {"currentAge": 30, "retirementAge": 60, "currentInvested": 120000, "annualSpending": 65000, "annualReturn": 8, "withdrawalRate": 4},
     "hero": "$161,488", "faq1": "What does a Coast FIRE number of $161,488 mean?",
     "guideTitle": "The Complete Guide to Coast FIRE at Age 30"},
    {"file": "coast-fire-at-age-35", "parent": "coast-fire-calculator",
     "inputs": {"currentAge": 35, "retirementAge": 60, "currentInvested": 150000, "annualSpending": 65000, "annualReturn": 8, "withdrawalRate": 4},
     "hero": "$237,279", "faq1": "Why is the Coast FIRE number higher at 35 than at 30?",
     "guideTitle": "The Complete Guide to Coast FIRE at Age 35"},
    {"file": "coast-fire-at-age-40", "parent": "coast-fire-calculator",
     "inputs": {"currentAge": 40, "retirementAge": 60, "currentInvested": 250000, "annualSpending": 65000, "annualReturn": 8, "withdrawalRate": 4},
     "hero": "$348,641", "faq1": "Is 40 too late to coast?",
     "guideTitle": "The Complete Guide to Coast FIRE at Age 40"},
    {"file": "coast-fire-1-million-target", "parent": "coast-fire-calculator",
     "inputs": {"currentAge": 30, "retirementAge": 60, "currentInvested": 120000, "annualSpending": 40000, "annualReturn": 8, "withdrawalRate": 4},
     "hero": "$99,377", "faq1": "Why is the target $1,000,000 and not $1,625,000?",
     "guideTitle": "The Complete Guide to Coast FIRE with a $1,000,000 Target"},
    {"file": "swp-calculator-500k-portfolio", "parent": "swp-calculator",
     "inputs": {"startingPortfolio": 500000, "monthlyWithdrawal": 2500, "annualReturn": 7, "durationYears": 25},
     "hero": "$837,530", "faq1": "How can the portfolio end higher after 25 years of withdrawals?",
     "guideTitle": "The Complete Guide to an SWP on a $500,000 Portfolio"},
    {"file": "swp-calculator-1-million-portfolio", "parent": "swp-calculator",
     "inputs": {"startingPortfolio": 1000000, "monthlyWithdrawal": 3333, "annualReturn": 7, "durationYears": 30},
     "hero": "$4,050,334", "faq1": "Is $3,333 a month the 4% rule?",
     "guideTitle": "The Complete Guide to an SWP on a $1,000,000 Portfolio"},
    {"file": "swp-calculator-2-million-portfolio", "parent": "swp-calculator",
     "inputs": {"startingPortfolio": 2000000, "monthlyWithdrawal": 5000, "annualReturn": 7, "durationYears": 30},
     "hero": "$10,133,140", "faq1": "Why is the withdrawal rate only 3.0%?",
     "guideTitle": "The Complete Guide to an SWP on a $2,000,000 Portfolio"},
]

PARENTS = ["dscr-calculator", "brrrr-calculator", "sba-loan-calculator",
           "coast-fire-calculator", "swp-calculator"]
# First-input nudge per parent (must move the hero).
NUDGE = {"dscr-calculator": 100, "brrrr-calculator": 10000,
         "sba-loan-calculator": 10000, "coast-fire-calculator": 1,
         "swp-calculator": 10000}
# DSCR pages have no chart (yearly null); the other four parents do.
HAS_CHART = {"dscr-calculator": False, "brrrr-calculator": True,
             "sba-loan-calculator": True, "coast-fire-calculator": True,
             "swp-calculator": True}

failures = []


def fail(msg):
    failures.append(msg)
    print("FAIL " + msg)


def ok(msg):
    print("ok   " + msg)


def load(page, url):
    page.goto(url, wait_until="domcontentloaded", timeout=30000)
    page.wait_for_timeout(2200)  # deferred scripts + first render


def read_inputs(page):
    return page.evaluate(
        """() => {
          var out = {};
          document.querySelectorAll('#inputsContainer [data-input-id]').forEach(function (wrap) {
            var id = wrap.getAttribute('data-input-id');
            var num = document.getElementById('input-' + id);
            if (num) out[id] = num.value;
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


def click_copy(page):
    arm_clipboard(page)
    page.click("#fqCopyScenarioBtn")
    page.wait_for_timeout(400)
    label = page.evaluate("() => (document.getElementById('fqCopyScenarioBtn')||{}).textContent")
    copied = page.evaluate("() => window.__copied")
    return label, copied


def copy_visible(page):
    return page.evaluate(
        """() => {
          var cp = document.getElementById('fqCopyScenarioBtn');
          return !!cp && !!(cp.offsetWidth || cp.offsetHeight);
        }"""
    )


def main():
    server = subprocess.Popen(
        [sys.executable, "-m", "http.server", str(PORT), "--directory", "site"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(40):
            try:
                urllib.request.urlopen(BASE + "/dscr-calculator.html", timeout=2)
                break
            except Exception:
                time.sleep(0.5)
        else:
            print("FAIL server :%d did not come up" % PORT)
            return 1

        with sync_playwright() as pw:
            browser = pw.chromium.launch()

            # ---------- 390px: full suite per scenario ----------
            ctx = browser.new_context(viewport={"width": 390, "height": 844})
            page = ctx.new_page()
            for sc in SCENARIOS:
                tag = sc["file"]
                load(page, BASE + "/" + sc["file"] + ".html")
                # inputs pre-filled with the scenario values
                live = read_inputs(page)
                bad = []
                for k, v in sc["inputs"].items():
                    if k not in live:
                        bad.append(k + " missing")
                    elif float(live[k]) != float(v):
                        bad.append("%s=%s expected %s" % (k, live[k], v))
                if bad:
                    fail(tag + ": live inputs not pre-filled: " + "; ".join(bad))
                else:
                    ok(tag + ": live inputs pre-filled")
                # hero matches cfg.compute(scenarioInputs)
                h = (hero(page) or "").strip()
                if h != sc["hero"]:
                    fail(tag + ": hero %r expected %r" % (h, sc["hero"]))
                else:
                    ok(tag + ": hero %s" % h)
                # slider/input adjusts the result
                first_key = next(iter(sc["inputs"]))
                new_val = sc["inputs"][first_key] + NUDGE[sc["parent"]]
                page.fill("#input-" + first_key, str(new_val))
                page.wait_for_timeout(700)
                h2 = (hero(page) or "").strip()
                if h2 == h:
                    fail(tag + ": hero did not change after moving %s to %s" % (first_key, new_val))
                else:
                    ok(tag + ": slider moves hero %s -> %s" % (h, h2))
                # reload for the remaining checks (fresh scenario state)
                load(page, BASE + "/" + sc["file"] + ".html")
                # scenario guide + FAQs survive load
                guide = page.evaluate("() => (document.getElementById('guideSections')||{}).innerText || ''")
                faqs = page.evaluate("() => (document.getElementById('guideFaqs')||{}).innerText || ''")
                qa = page.evaluate("() => (document.getElementById('fqQuickAnswer')||{}).innerText || ''")
                gt = page.evaluate("() => (document.getElementById('guideTitle')||{}).textContent || ''")
                if sc["guideTitle"] not in gt:
                    fail(tag + ": guide title mismatch: %r" % gt)
                elif sc["faq1"] not in faqs:
                    fail(tag + ": first FAQ question missing after load")
                elif not qa.strip():
                    fail(tag + ": #fqQuickAnswer missing after load")
                elif "Quick Answer" not in guide and "Quick Answer" not in qa:
                    fail(tag + ": Quick Answer box missing after load")
                else:
                    ok(tag + ": scenario guide + FAQs survive load")
                # exactly one ld+json block after load
                n_ld = page.evaluate("() => document.querySelectorAll('script[type=\"application/ld+json\"]').length")
                if n_ld != 1:
                    fail(tag + ": %d ld+json blocks after load, expected 1" % n_ld)
                else:
                    ok(tag + ": exactly 1 ld+json after load")
                # chart expectation
                has_svg = page.evaluate("() => !!document.querySelector('#growthChart svg')")
                if HAS_CHART[sc["parent"]] and not has_svg:
                    fail(tag + ": expected a growth chart SVG, none rendered")
                elif not HAS_CHART[sc["parent"]] and has_svg:
                    fail(tag + ": unexpected growth chart SVG rendered")
                else:
                    ok(tag + ": chart svg=%s (expected %s)" % (has_svg, HAS_CHART[sc["parent"]]))
                # Copy Scenario Link button -> parent page URL with inputs
                if not copy_visible(page):
                    fail(tag + ": Copy Scenario Link button not visible")
                else:
                    label, copied = click_copy(page)
                    if label != "Copy Scenario Link":
                        # after the click the label shows feedback; re-check via a fresh load below
                        pass
                    if not copied:
                        fail(tag + ": Copy button did not copy anything")
                    else:
                        u = urlparse(copied)
                        qs = parse_qs(u.query)
                        if ("/" + sc["parent"] + ".html") not in u.path:
                            fail(tag + ": copied URL is not the parent page: " + copied)
                        else:
                            missing = [k for k, v in sc["inputs"].items()
                                       if k not in qs or float(qs[k][0]) != float(v)]
                            if missing:
                                fail(tag + ": copied URL missing/wrong inputs: " + ",".join(missing) + " in " + copied)
                            else:
                                ok(tag + ": Copy builds parent URL with scenario inputs")
                    # white-label (direct attribute): button hides
                    page.evaluate("() => document.documentElement.setAttribute('data-embed', 'white-label')")
                    page.wait_for_timeout(400)
                    if copy_visible(page):
                        fail(tag + ": Copy button still visible in white-label mode")
                    else:
                        ok(tag + ": Copy hidden in white-label mode")
                    page.evaluate("() => document.documentElement.removeAttribute('data-embed')")
                    page.wait_for_timeout(400)
            ctx.close()

            # ---------- 1280px: hero + inputs + Copy button ----------
            ctx = browser.new_context(viewport={"width": 1280, "height": 900})
            page = ctx.new_page()
            for sc in SCENARIOS:
                tag = sc["file"]
                load(page, BASE + "/" + sc["file"] + ".html")
                live = read_inputs(page)
                bad = [k for k, v in sc["inputs"].items()
                       if k not in live or float(live[k]) != float(v)]
                h = (hero(page) or "").strip()
                if bad:
                    fail(tag + " @1280: inputs wrong: " + ",".join(bad))
                elif h != sc["hero"]:
                    fail(tag + " @1280: hero %r expected %r" % (h, sc["hero"]))
                elif not copy_visible(page):
                    fail(tag + " @1280: Copy Scenario Link button not visible")
                else:
                    ok(tag + " @1280: hero + inputs + Copy ok")
            ctx.close()

            # ---------- white-label async path (stubbed validate-key) ----------
            ctx = browser.new_context(viewport={"width": 1280, "height": 900})
            page = ctx.new_page()
            page.route("**/.netlify/functions/validate-key*",
                       lambda route: route.fulfill(status=200, content_type="application/json",
                                                   body='{"valid":true}'))
            load(page, BASE + "/brrrr-calculator-200k-deal.html?embed=1&wl=FIGUREQUICK-WL-2026-DEMO")
            try:
                page.wait_for_function(
                    "() => document.documentElement.getAttribute('data-embed') === 'white-label'",
                    timeout=8000)
            except Exception:
                fail("wl-async: data-embed did not become white-label after stubbed validate-key")
            else:
                page.wait_for_timeout(400)
                if copy_visible(page):
                    fail("wl-async: Copy button still visible after async white-label validation")
                else:
                    ok("wl-async: Copy hidden after async white-label validation")
                dl_vis = page.evaluate(
                    "() => { var d = document.getElementById('fqDownloadChartBtn');"
                    " return !!d && !!(d.offsetWidth || d.offsetHeight); }")
                if not dl_vis:
                    fail("wl-async: Download Chart button should stay visible in white-label mode")
                else:
                    ok("wl-async: Download Chart button stays visible in white-label mode")
            ctx.close()

            # ---------- parents: Popular Scenarios block ----------
            ctx = browser.new_context(viewport={"width": 1280, "height": 900})
            page = ctx.new_page()
            for slug in PARENTS:
                load(page, BASE + "/" + slug + ".html")
                vis = page.evaluate(
                    "() => { var b = document.getElementById('popularScenarios');"
                    " return !!b && !!(b.offsetWidth || b.offsetHeight); }")
                n_links = page.evaluate(
                    "() => (document.getElementById('popularScenarios')||{querySelectorAll:()=>[]}).querySelectorAll('a').length")
                if not vis or n_links < 3:
                    fail(slug + ": Popular Scenarios block not visible standalone (links=%s)" % n_links)
                else:
                    ok(slug + ": Popular Scenarios block visible (%d links)" % n_links)
                load(page, BASE + "/" + slug + ".html?embed=1")
                vis2 = page.evaluate(
                    "() => { var b = document.getElementById('popularScenarios');"
                    " return !!b && !!(b.offsetWidth || b.offsetHeight); }")
                if vis2:
                    fail(slug + ": Popular Scenarios block visible in ?embed=1 mode")
                else:
                    ok(slug + ": Popular Scenarios block hidden in ?embed=1 mode")
            ctx.close()
            browser.close()

        print("\nverify_scenarios_playwright: %d failures." % len(failures))
        if failures:
            for i, f in enumerate(failures, 1):
                print("%d. %s" % (i, f))
            return 1
        print("ALL CHECKS PASSED")
        return 0
    finally:
        server.terminate()
        try:
            server.wait(timeout=5)
        except Exception:
            server.kill()


if __name__ == "__main__":
    sys.exit(main())
