"""Render the #1 Featured Provider slot (Shopify featured card) as a PNG.
Data is the REAL featured-card content from site/config.js affiliates.shopify
(badge, headline, OfferText, ctaText). This is a data-faithful rendering, not a
browser screenshot: no headless browser is available in this environment.
"""
from PIL import Image, ImageDraw, ImageFont
import textwrap

W = 760
PAD = 28
GREEN = (25, 157, 23)      # FigureQuick Logo Green #199D17
DARK = (18, 20, 24)        # Logo Ink #121418
GRAY = (85, 85, 85)        # Slate #555555
BORDER = (203, 213, 225)   # #cbd5e1
WHITE = (255, 255, 255)
LIGHT = (234, 246, 234)    # #eaf6ea

F_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

f_badge = ImageFont.truetype(F_BOLD, 15)
f_head = ImageFont.truetype(F_BOLD, 21)
f_body = ImageFont.truetype(F_REG, 16)
f_cta = ImageFont.truetype(F_BOLD, 16)

badge = "Pay $0% Marketplace Commission"
headline = "Cut Marketplace Referral Fees to 0% With Your Own Store"
offer = "Start your own store for $1/month for 3 months and stop losing 6.5%\u201315% per order to marketplace commissions."
cta = "Claim $1/Mo Shopify Trial \u2192"

# measure / wrap
tmp = Image.new("RGB", (10, 10))
d = ImageDraw.Draw(tmp)

def wrap(text, font, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

inner = W - 2 * PAD
head_lines = wrap(headline, f_head, inner)
body_lines = wrap(offer, f_body, inner)

y = PAD
# badge
bw = int(d.textlength(badge, font=f_badge)) + 24
bh = 32
badge_h = y + bh
y = badge_h + 16
# headline
for ln in head_lines:
    y += 27
y += 8
# offer text
for ln in body_lines:
    y += 23
y += 18
# cta button
cta_w = int(d.textlength(cta, font=f_cta)) + 36
cta_h = 44
y += cta_h
H = y + PAD

img = Image.new("RGB", (W, H), WHITE)
d = ImageDraw.Draw(img)
# border (rounded)
d.rounded_rectangle([1, 1, W - 2, H - 2], radius=14, outline=BORDER, width=2)

y = PAD
# badge pill
d.rounded_rectangle([PAD, y, PAD + bw, y + bh], radius=16, fill=GREEN)
d.text((PAD + 12, y + 8), badge, font=f_badge, fill=WHITE)
y += bh + 16
# headline
for ln in head_lines:
    d.text((PAD, y), ln, font=f_head, fill=DARK)
    y += 27
y += 8
# offer
for ln in body_lines:
    d.text((PAD, y), ln, font=f_body, fill=GRAY)
    y += 23
y += 18
# cta button
d.rounded_rectangle([PAD, y, PAD + cta_w, y + cta_h], radius=8, fill=GREEN)
d.text((PAD + 18, y + 12), cta, font=f_cta, fill=WHITE)

img.save("/home/hatch/workspace/feepilot-calcvault/site/featured-provider-slot.png")
print("saved", W, "x", H)
