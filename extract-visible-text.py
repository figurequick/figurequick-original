#!/usr/bin/env python3
"""Extract visible text from every HTML file in the FigureQuick site dir.

Writes one .txt per .html into OUT dir, preserving relative paths.
Strips <script>, <style>, <noscript> content, HTML comments, tags;
unescapes entities; collapses whitespace.
"""
import html as htmlmod
import os
import re
import sys

SITE = os.path.expanduser("~/workspace/feepilot-calcvault/site")
OUT = os.path.expanduser("~/workspace/feepilot-calcvault/hidden_files/spellcheck-text")

os.makedirs(OUT, exist_ok=True)

TAG_RE = re.compile(r"<[^>]+>")
SCRIPT_RE = re.compile(r"<(script|style|noscript)[^>]*>.*?</\1>", re.S | re.I)
COMMENT_RE = re.compile(r"<!--.*?-->", re.S)
WS_RE = re.compile(r"[ \t\r\f\v]+")

def visible_text(raw):
    raw = SCRIPT_RE.sub(" ", raw)
    raw = COMMENT_RE.sub(" ", raw)
    raw = TAG_RE.sub(" ", raw)
    raw = htmlmod.unescape(raw)
    raw = WS_RE.sub(" ", raw)
    lines = [ln.strip() for ln in raw.split("\n")]
    return "\n".join(ln for ln in lines if ln)

count = 0
for root, dirs, files in os.walk(SITE):
    dirs[:] = [d for d in dirs if d != "node_modules"]
    for f in files:
        if not f.endswith(".html"):
            continue
        src = os.path.join(root, f)
        rel = os.path.relpath(src, SITE)
        dst = os.path.join(OUT, rel[:-5] + ".txt")
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        with open(src, encoding="utf-8", errors="replace") as fh:
            txt = visible_text(fh.read())
        with open(dst, "w", encoding="utf-8") as fh:
            fh.write(txt)
        count += 1

print(f"extracted {count} files -> {OUT}")
