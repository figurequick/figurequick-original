#!/usr/bin/env python3
"""One-off checks: LinkedIn links on L19/L21 sites; stylesheet colors for I16/I17."""
import re
import sys

sys.path.insert(0, ".")
import research_prospects as rp

for url in ["https://russellandsonscapitalgroup.com/",
            "https://www.lendrelationalcapital.com/"]:
    html = rp.http_get(url)[1] or ""
    links = sorted(set(re.findall(r"linkedin\.com/in/[A-Za-z0-9\-_%]+", html)))
    print("===", url, "chars:", len(html), "linkedin:", links)

for url in ["https://kaylatheory.com/",
            "https://nutritioncoachingwithnicole.com/"]:
    html = rp.http_get(url)[1] or ""
    print("===", url, "chars:", len(html))
    sheets = sorted(set(re.findall(r'href="([^"]+\.css[^"]*)"', html)))
    print("stylesheets:", sheets[:6])
    for s in sheets[:4]:
        css = rp.http_get(s if s.startswith("http") else url.rstrip("/") + s)[1] or ""
        print("  css", s[:90], "chars:", len(css))
        hexes = re.findall(r"#([0-9a-fA-F]{6})\b", css)
        from collections import Counter
        print("  top hexes:", Counter(h.lower() for h in hexes).most_common(12))
        btns = re.findall(r"(?i)(button|btn|cta)[^{]{0,40}\{[^}]{0,200}background[^;}]{0,40}", css)
        print("  button-bg rules:", btns[:5])
