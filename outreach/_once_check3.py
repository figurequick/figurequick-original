#!/usr/bin/env python3
"""One-off: hex contexts in I17 HTML; John Loffredo LinkedIn on Pinnacle site."""
import re
import sys

sys.path.insert(0, ".")
import research_prospects as rp

html = rp.http_get("https://nutritioncoachingwithnicole.com/")[1] or ""
print("I17 chars:", len(html))
# all hex codes with context
for m in re.finditer(r"#([0-9a-fA-F]{6})\b", html):
    ctx = html[max(0, m.start() - 60):m.end() + 40].replace("\n", " ")
    print("HEX", m.group(0), "::", ctx[:150])
print("--- accent mentions ---")
for m in re.finditer(r"(?i)accent.{0,80}", html):
    print(m.group(0)[:120])
print("--- tweak color values ---")
for m in re.finditer(r"(?i)(tweak-[a-z\-]*color[a-z\-]*)[\"':\s]+([^\",}]{0,30})", html):
    print(m.group(0)[:120])

print("=== Pinnacle: John Loffredo ===")
for u in ["https://www.pinnaclefundingnetwork.com/about/",
          "https://www.pinnaclefundingnetwork.com/"]:
    h = rp.http_get(u)[1] or ""
    print(u, "chars:", len(h))
    print("  linkedin links:", sorted(set(re.findall(r"linkedin\.com/in/[A-Za-z0-9\-_%]+", h))))
    print("  'John' occurrences:", len(re.findall(r"\bJohn\b", h)))
