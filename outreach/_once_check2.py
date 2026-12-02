#!/usr/bin/env python3
"""One-off: inline-style hexes for I16/I17 homepages."""
import re
import sys
from collections import Counter

sys.path.insert(0, ".")
import research_prospects as rp

for url in ["https://kaylatheory.com/",
            "https://nutritioncoachingwithnicole.com/"]:
    html = rp.http_get(url)[1] or ""
    print("===", url, "chars:", len(html))
    # inline <style> blocks
    styles = re.findall(r"<style[^>]*>(.*?)</style>", html, re.S)
    print("style blocks:", len(styles), "chars:", sum(len(s) for s in styles))
    blob = "\n".join(styles)
    hexes = Counter(h.lower() for h in re.findall(r"#([0-9a-fA-F]{6})\b", blob))
    print("inline-style top hexes:", hexes.most_common(15))
    vars_ = re.findall(r"--([a-z0-9\-]+)\s*:\s*(#[0-9a-fA-F]{3,6})", blob)
    print("css vars:", vars_[:15])
    btns = re.findall(r"(?i)([.\w\-]*(?:btn|button|cta)[^{]{0,60}\{[^}]{0,300})", blob)
    print("button rules:", [b[:200] for b in btns[:6]])
    # theme-color / body background
    print("theme-color:", re.findall(r'theme-color[^>]{0,60}', html)[:2])
    print("body bg:", re.findall(r"(?i)background(?:-color)?:\s*(#[0-9a-fA-F]{3,6})", blob)[:5])
