#!/usr/bin/env python3
"""Render the FigureQuick Reddit profile banner (600x128).

Design (matches the approved header wordmark, LIGHT theme — the site logo
as seen on the live site, light theme default):
  background: white #FFFFFF — the site background (the homepage body is #fff)
  wordmark: 'Figure' ink black #0F0F0F, 'Quick' money green #1E7A34,
            '.com' ink black, 'uick' underlined in ink black;
            Liberation Sans Bold.
  tagline:  '"Solving all Your Problems"' in quotes, Liberation Sans
            Regular, #555555, centered under the wordmark.
  Rendered at 4x supersampling and downsampled with LANCZOS for crisp text.
  The wordmark + tagline ink block is centered on the 600x128 canvas.
  The underline sits just BELOW the wordmark baseline (never through the
  letters) — computed from the font's ascent, not a guessed fraction.
"""
import os
from PIL import Image, ImageDraw, ImageFont
import numpy as np

BOLD = '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'
REG = '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf'
GREEN = (30, 122, 52)          # #1E7A34 money green
BG = (255, 255, 255)           # #FFFFFF white — the site background (home.css body is #fff)
INK = (15, 15, 15)             # #0F0F0F ink black
TAGLINE = (85, 85, 85)         # #555555
W, H = 600, 128               # Reddit profile banner — half the width of the 1200 version, per Jacob 2026-11-16
SS = 4                          # supersampling factor
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                   'brand-assets', 'figurequick-reddit-banner.png')

WM_SIZE = 48.0   # wordmark font size (1x) — 386px wide wordmark, ~64% of canvas
TG_SIZE = 12.0   # tagline font size (1x)
GAP = 8          # gap between wordmark ink bottom and tagline ink top (1x)

f_wm = ImageFont.truetype(BOLD, int(round(WM_SIZE * SS)))
f_tg = ImageFont.truetype(REG, int(round(TG_SIZE * SS)))
# font metrics (4x space): anchor 'la' puts y at the ascender top;
# the baseline is at y + ascent. The underline goes just below the baseline.
ASCENT, _DESCENT = f_wm.getmetrics()
UL_GAP = int(round(2.5 * SS))       # gap from baseline to underline top (4x)
UL_THICK = max(2, int(round(3 * SS)))  # underline thickness (4x)

def ink_bbox(im):
    """Bounding box of non-transparent pixels in an RGBA image."""
    a = np.array(im)
    m = a[:, :, 3] > 60
    ys, xs = np.where(m)
    return xs.min(), ys.min(), xs.max(), ys.max()

# ---- measure the wordmark ink (4x space) ----
tmp = Image.new('RGBA', (W * SS, H * SS), (0, 0, 0, 0))
d = ImageDraw.Draw(tmp)
x = 0
for text, color in (('Figure', INK), ('Quick', GREEN), ('.com', INK)):
    d.text((x, 0), text, font=f_wm, fill=color + (255,), anchor='la')
    x += f_wm.getlength(text)
wm_left, wm_top, wm_right, wm_bottom = ink_bbox(tmp)
wm_w = wm_right - wm_left + 1
wm_h = wm_bottom - wm_top + 1
# underline: x-range of 'uick' (Quick minus the 'Q'), y just below the baseline
ul_x0 = f_wm.getlength('Figure') + f_wm.getlength('Q')
ul_x1 = f_wm.getlength('Figure') + f_wm.getlength('Quick')
ul_y = ASCENT + UL_GAP   # 4x space, relative to the wordmark draw top

# ---- measure the tagline ink (4x space) ----
tmp2 = Image.new('RGBA', (W * SS, H * SS), (0, 0, 0, 0))
d2 = ImageDraw.Draw(tmp2)
d2.text((0, 0), '"Solving all Your Problems"', font=f_tg,
        fill=TAGLINE + (255,), anchor='la')
tg_left, tg_top, tg_right, tg_bottom = ink_bbox(tmp2)
tg_w = tg_right - tg_left + 1
tg_h = tg_bottom - tg_top + 1

# ---- lay out the group, ink-centered ----
gap = GAP * SS
group_h = wm_h + gap + tg_h
top = (H * SS - group_h) // 2          # ink top of the wordmark

out = Image.new('RGBA', (W * SS, H * SS), BG + (255,))
dr = ImageDraw.Draw(out)
# wordmark: ink centered horizontally, ink top at `top`
wm_x = (W * SS - wm_w) // 2 - wm_left
wm_y = top - wm_top
x = wm_x
for text, color in (('Figure', INK), ('Quick', GREEN), ('.com', INK)):
    dr.text((x, wm_y), text, font=f_wm, fill=color + (255,), anchor='la')
    x += f_wm.getlength(text)
# underline under 'uick', just below the baseline
dr.rectangle([wm_x + ul_x0, wm_y + ul_y,
              wm_x + ul_x1 - 1, wm_y + ul_y + UL_THICK - 1],
             fill=INK + (255,))
# tagline: ink centered horizontally, ink top at top + wm_h + gap
tg_x = (W * SS - tg_w) // 2 - tg_left
tg_y = top + wm_h + gap - tg_top
dr.text((tg_x, tg_y), '"Solving all Your Problems"', font=f_tg,
        fill=TAGLINE + (255,), anchor='la')

im = out.resize((W, H), Image.LANCZOS)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
im.save(OUT)
print(f'wrote {OUT} ({W}x{H})')
# verify the ink is centered on the background
a = np.array(im.convert('RGBA'))
al = a[:, :, 3:4] / 255.0
comp = (a[:, :, :3] * al + np.array(BG) * (1 - al)).astype(np.uint8)
dd = np.abs(comp.astype(int) - np.array(BG)).sum(axis=2)
mask = dd > 60
ys, xs = np.where(mask)
print(f'ink bbox x {xs.min()}-{xs.max()} (center {(xs.min()+xs.max())/2:.1f} vs {W/2}), '
      f'y {ys.min()}-{ys.max()} (center {(ys.min()+ys.max())/2:.1f} vs {H/2})')
print(f'wordmark width {wm_w/SS:.0f}px ({wm_w/SS/W*100:.1f}% of canvas), underline y (1x) {(ul_y/SS):.1f} (baseline {(ASCENT/SS):.1f})')
