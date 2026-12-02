#!/usr/bin/env python3
"""Re-render the FigureQuick wordmark header logos crisply.

The original header logos were rendered once at 1004x282 (dark) and the
light one was later downscaled to 424x120, which softened the text. This
script re-renders both from scratch at 4x supersampling (4016x1128) and
downsamples to 1004x282 with LANCZOS, so the text has crisp edges.

Design (measured from the original dark header, 1004x282):
  wordmark: 'Figure' fg, 'Quick' money green #1E7A34, '.com' fg,
            'uick' underlined in fg; Liberation Sans Bold.
  tagline:  '"Solving all Your Problems"' in quotes, Liberation Sans
            Regular, centered under the wordmark.
  light: fg #0F0F0F, tagline #555555.  dark: fg #FFFFFF, tagline #CBD5E1.
  transparent background (RGBA) in both.
Geometry is calibrated iteratively against the original: the script
renders, measures the ink bounding boxes, and adjusts font size and
position until the wordmark and tagline land within 1px of the original.
"""
import os
from PIL import Image, ImageDraw, ImageFont
import numpy as np

SITE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'site')
BOLD = '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'
REG = '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf'
GREEN = (30, 122, 52)          # #1E7A34 money green
W, H = 1004, 282               # delivery size (matches original dark)
SS = 4                          # supersampling factor


def measure(im, bg):
    """Return (wordmark bbox, tagline bbox) of the ink on background bg."""
    a = np.array(im.convert('RGBA'))
    al = a[:, :, 3:4] / 255.0
    comp = (a[:, :, :3] * al + np.array(bg) * (1 - al)).astype(np.uint8)
    d = np.abs(comp.astype(int) - np.array(bg)).sum(axis=2)
    mask = d > 60
    ys = np.where(mask.any(axis=1))[0]
    xs = np.where(mask.any(axis=0))[0]
    wm_rows = [y for y in ys if y < 200]
    tg_rows = [y for y in ys if y >= 200]
    wm = (int(xs.min()), int(min(wm_rows)), int(xs.max()), int(max(wm_rows)))
    tg_mask = mask[200:]
    tys, txs = np.where(tg_mask)
    tg = (int(txs.min()), int(tys.min()) + 200, int(txs.max()), int(tys.max()) + 200)
    return wm, tg


# ---- measure the original dark header (the design reference) ----
orig = Image.open(os.path.join(SITE, 'figurequick-header-dark.png'))
wm_orig, tg_orig = measure(orig, (15, 42, 68))
# underline: thin horizontal run just below the wordmark text
a = np.array(orig.convert('RGBA'))
al = a[:, :, 3:4] / 255.0
comp = (a[:, :, :3] * al + np.array([15, 42, 68]) * (1 - al)).astype(np.uint8)
d = np.abs(comp.astype(int) - np.array([15, 42, 68])).sum(axis=2)
mask = d > 60
ul_rows = []
for y in range(120, 160):
    row = mask[y]
    best = cur = 0
    start = best_start = 0
    for i, v in enumerate(row):
        if v:
            if cur == 0:
                start = i
            cur += 1
            if cur > best:
                best, best_start = cur, start
        else:
            cur = 0
    if best > 100:
        ul_rows.append((y, best_start, best_start + best - 1))
UL = (min(r[0] for r in ul_rows), max(r[0] for r in ul_rows),
      min(r[1] for r in ul_rows), max(r[2] for r in ul_rows))
print(f'original wordmark bbox {wm_orig}, tagline bbox {tg_orig}, underline {UL}')


def render(fg, tagline_color, wm_size, tg_size, wm_x, tg_cx):
    """Render one header at 4x and downsample. wm_x = wordmark ink left (1x),
    tg_cx = tagline ink center (1x). Returns the 1004x282 image."""
    big = Image.new('RGBA', (W * SS, H * SS), (0, 0, 0, 0))
    dr = ImageDraw.Draw(big)
    f_wm = ImageFont.truetype(BOLD, int(round(wm_size * SS)))
    f_tg = ImageFont.truetype(REG, int(round(tg_size * SS)))
    baseline = (UL[0] - 12) * SS
    # wordmark: draw segments, then shift so the INK starts at wm_x
    # (draw once on a scratch canvas to find the ink offset)
    scratch = Image.new('RGBA', (W * SS, H * SS), (0, 0, 0, 0))
    ds = ImageDraw.Draw(scratch)
    x = 0
    for text, color in (('Figure', fg), ('Quick', GREEN), ('.com', fg)):
        ds.text((x, baseline), text, font=f_wm, fill=color + (255,), anchor='ls')
        x += f_wm.getlength(text)
    sa = np.array(scratch)
    sal = sa[:, :, 3:4] / 255.0
    smask = (sa[:, :, 3] > 60)
    sys_, sxs = np.where(smask)
    ink_left = sxs.min()
    shift = int(round(wm_x * SS)) - ink_left
    x = shift
    for text, color in (('Figure', fg), ('Quick', GREEN), ('.com', fg)):
        dr.text((x, baseline), text, font=f_wm, fill=color + (255,), anchor='ls')
        x += f_wm.getlength(text)
    # underline (fixed at the original's measured geometry)
    dr.rectangle([UL[2] * SS, UL[0] * SS, (UL[3] + 1) * SS - 1, (UL[1] + 1) * SS - 1],
                 fill=fg + (255,))
    # tagline: draw once, measure its ink center, then shift to tg_cx
    tg_scratch = Image.new('RGBA', (W * SS, H * SS), (0, 0, 0, 0))
    dt = ImageDraw.Draw(tg_scratch)
    tg_baseline = (tg_orig[3] - int(round(0.21 * tg_size))) * SS
    dt.text((0, tg_baseline), '"Solving all Your Problems"', font=f_tg,
            fill=tagline_color + (255,), anchor='ls')
    ta = np.array(tg_scratch)
    tmask = ta[:, :, 3] > 60
    tys, txs = np.where(tmask)
    ink_cx = (txs.min() + txs.max()) / 2
    dr.text((int(round(tg_cx * SS)) - ink_cx, tg_baseline),
            '"Solving all Your Problems"', font=f_tg,
            fill=tagline_color + (255,), anchor='ls')
    return big.resize((W, H), Image.LANCZOS)


def build(fg, tagline_color, out_name, bg):
    wm_size, tg_size = 118.0, 53.0
    wm_x, tg_cx = float(wm_orig[0]), (tg_orig[0] + tg_orig[2]) / 2
    for it in range(5):
        im = render(fg, tagline_color, wm_size, tg_size, wm_x, tg_cx)
        wm, tg = measure(im, bg)
        wm_w = wm[2] - wm[0] + 1
        tg_w = tg[2] - tg[0] + 1
        tgt_wm_w = wm_orig[2] - wm_orig[0] + 1
        tgt_tg_w = tg_orig[2] - tg_orig[0] + 1
        print(f'  iter {it}: wm {wm} (target w {tgt_wm_w}), tg {tg} (target w {tgt_tg_w})')
        if abs(wm_w - tgt_wm_w) <= 1 and abs(wm[0] - wm_orig[0]) <= 1 and \
           abs(tg_w - tgt_tg_w) <= 1 and abs((tg[0] + tg[2]) / 2 - (tg_orig[0] + tg_orig[2]) / 2) <= 1:
            break
        wm_size *= tgt_wm_w / max(wm_w, 1)
        wm_x += wm_orig[0] - wm[0]
        tg_size *= tgt_tg_w / max(tg_w, 1)
        tg_cx += (tg_orig[0] + tg_orig[2]) / 2 - (tg[0] + tg[2]) / 2
    im.save(os.path.join(SITE, out_name))
    print(f'wrote {out_name} (wm_size {wm_size:.1f}, tg_size {tg_size:.1f})')
    return im


build((15, 15, 15), (85, 85, 85), 'figurequick-header-light.png', (255, 255, 255))
build((255, 255, 255), (203, 213, 225), 'figurequick-header-dark.png', (15, 42, 68))
