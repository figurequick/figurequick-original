#!/usr/bin/env python3
"""Place the FigureQuick icon on the site (local files only, NOT deployed):
1. favicon <link> tags before </head> in all 136 HTML files
2. header .brand-badge text span -> icon <img> in all 136 HTML files
3. .brand-icon CSS rule in styles.css (right after .brand-badge)
"""
import glob
import os

SITE = os.path.expanduser("~/workspace/feepilot-calcvault/site")

FAVICON_LINKS = (
    '<link rel="icon" type="image/x-icon" href="/favicon.ico">\n'
    '<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32x32.png">\n'
    '<link rel="icon" type="image/png" sizes="16x16" href="/favicon-16x16.png">\n'
    '<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">\n'
)
OLD_BADGE = '<span class="brand-badge">FQ</span>'
NEW_BADGE = ('<img class="brand-icon" src="./figurequick-icon-512.png" '
             'alt="FigureQuick" width="36" height="36">')

files = sorted(glob.glob(os.path.join(SITE, "*.html")))
assert len(files) == 136, f"expected 136 html files, got {len(files)}"
fav_done = badge_done = 0
for path in files:
    with open(path, encoding="utf-8") as f:
        html = f.read()
    assert html.count("</head>") == 1, f"{path}: </head> count != 1"
    assert "favicon" not in html.lower(), f"{path}: favicon already present"
    assert html.count(OLD_BADGE) == 1, f"{path}: brand-badge count != 1"
    html = html.replace("</head>", FAVICON_LINKS + "</head>", 1)
    html = html.replace(OLD_BADGE, NEW_BADGE, 1)
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)
    fav_done += 1
    badge_done += 1
print(f"favicon links inserted: {fav_done}/136")
print(f"header badge -> icon img: {badge_done}/136")

css_path = os.path.join(SITE, "styles.css")
with open(css_path, encoding="utf-8") as f:
    css = f.read()
old_rule = (".brand-badge{width:36px;height:36px;border-radius:10px;"
            "background:#0f2a44;display:inline-flex;align-items:center;"
            "justify-content:center;font-weight:900;color:#f2c14e;"
            "font-size:.95rem;box-shadow:0 4px 12px #0f2a4459}")
assert css.count(old_rule) == 1, "brand-badge CSS rule count != 1"
assert ".brand-icon{" not in css, ".brand-icon already in CSS"
new_rule = (".brand-icon{width:36px;height:36px;border-radius:10px;"
            "box-shadow:0 4px 12px #0f2a4459;display:block}")
css = css.replace(old_rule, old_rule + new_rule, 1)
with open(css_path, "w", encoding="utf-8") as f:
    f.write(css)
print("brand-icon CSS rule added")
print("done")
