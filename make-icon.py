#!/usr/bin/env python3
"""Build the FigureQuick brand icon (navy #0F2A44 + gold #F2C14E 'FQ' mark).

Outputs into ~/workspace/feepilot-calcvault/site/ :
  figurequick-icon-1024.png  master (rounded square, gold ring, FQ)
  figurequick-icon-512.png   profile-pic / header size
  figurequick-icon-400.png   X profile size
  figurequick-icon-300.png   LinkedIn company-logo size
  figurequick-icon.svg       vector source (same design)
  apple-touch-icon.png       180x180
  favicon-32x32.png / favicon-16x16.png   simplified (no ring, bigger FQ)
  favicon.ico                16/32/48 simplified
"""
import os
from PIL import Image, ImageDraw, ImageFont

NAVY = (15, 42, 68)
GOLD = (242, 193, 78)
FONT = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"

OUT = os.path.expanduser("~/workspace/feepilot-calcvault/site")
os.makedirs(OUT, exist_ok=True)


def draw_mark(size, ring=True):
    """Navy rounded square, optional gold ring, gold 'FQ' centered."""
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    r = int(size * 0.20)
    d.rounded_rectangle([0, 0, size - 1, size - 1], radius=r, fill=NAVY + (255,))
    if ring:
        inset = int(size * 0.055)
        rr = int(size * 0.15)
        w = max(2, int(size * 0.025))
        d.rounded_rectangle([inset, inset, size - 1 - inset, size - 1 - inset],
                            radius=rr, outline=GOLD + (255,), width=w)
        fsize = int(size * 0.46)
    else:
        fsize = int(size * 0.56)
    font = ImageFont.truetype(FONT, fsize)
    text = "FQ"
    bbox = d.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    x = (size - tw) / 2 - bbox[0]
    y = (size - th) / 2 - bbox[1]
    d.text((x, y), text, font=font, fill=GOLD + (255,))
    return img


def save(img, name):
    p = os.path.join(OUT, name)
    img.save(p)
    print("wrote", p, img.size)


master = draw_mark(1024, ring=True)
save(master, "figurequick-icon-1024.png")
save(master.resize((512, 512), Image.LANCZOS), "figurequick-icon-512.png")
save(master.resize((400, 400), Image.LANCZOS), "figurequick-icon-400.png")
save(master.resize((300, 300), Image.LANCZOS), "figurequick-icon-300.png")
save(master.resize((180, 180), Image.LANCZOS), "apple-touch-icon.png")

small = draw_mark(256, ring=False)
save(small.resize((32, 32), Image.LANCZOS), "favicon-32x32.png")
save(small.resize((16, 16), Image.LANCZOS), "favicon-16x16.png")
ico = draw_mark(48, ring=False)
ico.save(os.path.join(OUT, "favicon.ico"),
         sizes=[(16, 16), (32, 32), (48, 48)])
print("wrote", os.path.join(OUT, "favicon.ico"))

svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024">
<rect x="2" y="2" width="1020" height="1020" rx="205" fill="#0f2a44"/>
<rect x="58" y="58" width="908" height="908" rx="150" fill="none" stroke="#f2c14e" stroke-width="26"/>
<text x="512" y="512" font-family="Liberation Sans, Arial, sans-serif" font-size="470" font-weight="900" fill="#f2c14e" text-anchor="middle" dominant-baseline="central">FQ</text>
</svg>
"""
with open(os.path.join(OUT, "figurequick-icon.svg"), "w") as f:
    f.write(svg)
print("wrote", os.path.join(OUT, "figurequick-icon.svg"))
print("done")
