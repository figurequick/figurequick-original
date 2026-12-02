#!/usr/bin/env python3
"""Manual brand-color inspection for sites where Check 4 (extract_brand_color)
returned None. Fetches the live homepage + its stylesheets with curl and
reports every CTA-button background color and brand CSS variable, so a
human can judge whether ONE unambiguous CTA color exists. Never guesses:
a color is only usable if it is tied to a CTA/button selector or a
--primary/--brand/--accent variable on the prospect's own live site.
Usage: python3 inspect_color.py <domain> [<domain> ...]
"""
import re
import subprocess
import sys
import urllib.parse

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0 Safari/537.36")


def curl(url):
    try:
        r = subprocess.run(["curl", "-s", "-m", "25", "-A", UA, "-L", url],
                           capture_output=True, text=True, timeout=40)
        return r.stdout
    except Exception as e:
        return f"__ERR__ {e}"


def main():
    for domain in sys.argv[1:]:
        home_url = f"https://{domain}/"
        html = curl(home_url)
        print(f"\n===== {domain} (html {len(html)} chars) =====")
        m = re.search(r'<meta[^>]+name=["\']theme-color["\'][^>]+content=["\']([^"\']+)',
                      html, re.I)
        print("theme-color:", m.group(1) if m else None)
        sheets = re.findall(
            r'<link[^>]+rel=["\']stylesheet["\'][^>]+href=["\']([^"\']+)',
            html, re.I)
        print("stylesheets:", sheets[:6])
        css_all = []
        for href in sheets[:6]:
            css_url = urllib.parse.urljoin(home_url, href)
            css = curl(css_url)
            if css.startswith("__ERR__") or len(css) < 100:
                print(f"  css {css_url[:80]} -> unreadable ({len(css)})")
                continue
            css_all.append((css_url, css))
            print(f"  css {css_url[:90]} ({len(css)} chars)")
        # CSS variables
        for url, css in css_all:
            for m in re.finditer(
                    r"--(primary|brand|accent|cta|button|action|link)[\w-]*\s*:\s*"
                    r"(#[0-9A-Fa-f]{3,6}\b|rgba?\([^)]+\))", css):
                print(f"  VAR {m.group(0)[:80]}  [{url.split('/')[-1]}]")
        # CTA/button selectors with a background
        pat = re.compile(
            r"([^{}]{0,120}(?:btn|button|cta|apply|book|start|contact|submit)"
            r"[^{}]{0,80})\{\s*([^{}]{0,400})\}", re.I | re.S)
        seen = set()
        for url, css in css_all:
            for m in pat.finditer(css):
                sel, body = m.group(1), m.group(2)
                bg = re.search(r"background(?:-color)?\s*:\s*"
                               r"(#[0-9A-Fa-f]{3,6}\b|var\(--[\w-]+\)"
                               r"|rgba?\([^)]+\))", body)
                if bg and bg.group(1) not in seen:
                    seen.add(bg.group(1))
                    print(f"  CTA {re.sub(r'\\s+', ' ', sel).strip()[:110]} "
                          f"=> {bg.group(1)}  [{url.split('/')[-1]}]")
        # inline-style CTA backgrounds in the HTML itself
        for m in re.finditer(
                r'<(?:a|button)[^>]*style=["\']([^"\']+)["\'][^>]*>'
                r'[^<]{0,60}(?:apply|book|start|contact|call|calculate|'
                r'get started|sign up)', html, re.I):
            print("  INLINE-CTA style:", m.group(1)[:120])
        # any hex that appears very often (dominant brand color heuristic)
        allhex = re.findall(r"#[0-9A-Fa-f]{6}\b",
                            html + "".join(c for _, c in css_all))
        from collections import Counter
        print("  top hexes:", Counter(h.lower() for h in allhex
                                       if h.lower() not in
                                       ("#ffffff", "#000000")).most_common(8))


if __name__ == "__main__":
    main()
