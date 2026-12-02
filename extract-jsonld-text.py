#!/usr/bin/env python3
"""Extract text from JSON-LD script blocks (FAQPage etc.) for spell-checking."""
import html as h
import json
import os
import re

SITE = os.path.expanduser("~/workspace/feepilot-calcvault/site")
OUT = os.path.expanduser("~/workspace/feepilot-calcvault/hidden_files/jsonld-text.txt")

LD_RE = re.compile(
    r'<script[^>]*type=["\']application/ld\+json["\'][^>]*>(.*?)</script>',
    re.S | re.I)

def walk(obj, out):
    if isinstance(obj, dict):
        for v in obj.values():
            walk(v, out)
    elif isinstance(obj, list):
        for v in obj:
            walk(v, out)
    elif isinstance(obj, str):
        s = h.unescape(obj).strip()
        if s:
            out.append(s)

n = 0
with open(OUT, "w", encoding="utf-8") as fh:
    for f in sorted(os.listdir(SITE)):
        if not f.endswith(".html"):
            continue
        raw = open(os.path.join(SITE, f), encoding="utf-8", errors="replace").read()
        lines = []
        for block in LD_RE.findall(raw):
            try:
                data = json.loads(block)
            except Exception:
                continue
            walk(data, lines)
        if lines:
            fh.write("### " + f + "\n" + "\n".join(lines) + "\n")
            n += 1
print("files with JSON-LD text:", n)
