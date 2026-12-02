#!/usr/bin/env python3
"""Capture default calculator outputs (pre/post build) via headless Chromium.
Usage: ~/workspace/.venv-playwright/bin/python capture_outputs.py <out.json> [width]
Serves site/ on a local http server, loads the 9 sample pages, extracts the
results-section text, console/page errors, and FAILED REQUESTS (local vs external).
A fresh browser context is used per page so listeners do not accumulate.
"""
import json
import subprocess
import sys
import time
import os

from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(ROOT, 'site')
PORT = 8322

PAGES = ['dscr', 'mortgage', 'sip', 'tdee-macro', 'bmi',
         'heloc', 'personal-loan', 'lcm', 'height']

RESULT_SELECTORS = [
    '#resultsSection', '#result', '#results', '#output', '#resultBox',
    '[id*="result"]', '[class*="result"]', 'output',
]


def extract_result(page):
    for sel in RESULT_SELECTORS:
        try:
            els = page.query_selector_all(sel)
            for el in els:
                try:
                    txt = (el.inner_text() or '').strip()
                except Exception:
                    continue
                if txt and len(txt) > 3:
                    return sel, txt
        except Exception:
            continue
    return '', ''


def main():
    out_path = sys.argv[1] if len(sys.argv) > 1 else '/tmp/pre_build_outputs.json'
    width = int(sys.argv[2]) if len(sys.argv) > 2 else 390
    server = subprocess.Popen(
        ['python3', '-m', 'http.server', str(PORT), '--directory', SITE],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.5)
    results = {}
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(args=['--no-sandbox'])
            for slug in PAGES:
                url = f'http://127.0.0.1:{PORT}/{slug}-calculator.html'
                ctx = browser.new_context(viewport={'width': width, 'height': 844})
                page = ctx.new_page()
                console_errors = []
                page_errors = []
                failed_requests = []
                page.on('console', lambda m: console_errors.append(m.text) if m.type == 'error' else None)
                page.on('pageerror', lambda e: page_errors.append(str(e)))
                page.on('requestfailed', lambda r: failed_requests.append(r.url))
                try:
                    page.goto(url, wait_until='networkidle', timeout=30000)
                    page.wait_for_timeout(1500)
                    sel, txt = extract_result(page)
                    body = page.evaluate("document.body.innerText")
                    # horizontal overflow at this viewport
                    overflow = page.evaluate(
                        "Math.max(document.documentElement.scrollWidth, document.body.scrollWidth) > window.innerWidth")
                    local_failed = [u for u in failed_requests if '127.0.0.1' in u or 'localhost' in u]
                    ext_failed = [u for u in failed_requests if '127.0.0.1' not in u and 'localhost' not in u]
                    results[slug] = {
                        'result_selector': sel,
                        'result_text': txt[:2000],
                        'console_errors': console_errors,
                        'page_errors': page_errors,
                        'failed_requests_local': local_failed,
                        'failed_requests_external': ext_failed,
                        'overflow': overflow,
                        'has_39yr': '$39/yr' in body,
                        'has_790yr': '$790/yr' in body,
                        'has_scientific': 'Built for Scientific Accuracy' in body,
                        'has_shopify_text': 'Shopify' in body,
                    }
                except Exception as e:
                    results[slug] = {'error': str(e)[:500]}
                ctx.close()
            browser.close()
    finally:
        server.terminate()
    with open(out_path, 'w') as f:
        json.dump(results, f, indent=2)
    print(f'wrote {out_path} (viewport {width}px)')
    for slug, r in results.items():
        if 'error' in r:
            print(f'{slug}: ERROR {r["error"][:100]}')
        else:
            print(f'{slug}: sel={r["result_selector"]!r} len={len(r["result_text"])} '
                  f'console_err={len(r["console_errors"])} page_err={len(r["page_errors"])} '
                  f'local_fail={len(r["failed_requests_local"])} ext_fail={len(r["failed_requests_external"])} '
                  f'overflow={r["overflow"]} 39yr={r["has_39yr"]} 790yr={r["has_790yr"]} '
                  f'sci={r["has_scientific"]} shopify={r["has_shopify_text"]}')


if __name__ == '__main__':
    main()
