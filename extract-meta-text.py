#!/usr/bin/env python3
"""Extract <title>, meta descriptions, and alt text using HTMLParser (fast, no regex)."""
import html as h
import os
from html.parser import HTMLParser

SITE = os.path.expanduser("~/workspace/feepilot-calcvault/site")
OUT = os.path.expanduser("~/workspace/feepilot-calcvault/hidden_files/meta-text.txt")

WANTED = {"description", "og:description", "og:title", "twitter:description", "twitter:title"}

class P(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title = None
        self.in_title = False
        self.metas = []
        self.alts = []

    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        if tag == "title":
            self.in_title = True
        elif tag == "meta":
            key = (d.get("name") or d.get("property") or "").lower()
            if key in WANTED and d.get("content"):
                self.metas.append(d["content"].strip())
        elif tag == "img":
            if d.get("alt"):
                self.alts.append(d["alt"].strip())

    def handle_data(self, data):
        if self.in_title:
            self.title = (self.title or "") + data

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False

n = 0
with open(OUT, "w", encoding="utf-8") as out:
    for f in sorted(os.listdir(SITE)):
        if not f.endswith(".html"):
            continue
        raw = open(os.path.join(SITE, f), encoding="utf-8", errors="replace").read()
        p = P()
        p.feed(raw)
        lines = []
        if p.title:
            lines.append("TITLE: " + h.unescape(p.title).strip())
        for m in p.metas:
            lines.append("META: " + h.unescape(m).strip())
        for a in p.alts:
            lines.append("ALT: " + a)
        if lines:
            out.write("### " + f + "\n" + "\n".join(lines) + "\n")
            n += 1
print("files with meta/alt text:", n)
