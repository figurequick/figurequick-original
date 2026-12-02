# FigureQuick — Official Brand Colors (permanent)

Set by Jacob 2026-11-16. These are the FigureQuick official colors. Use them
everywhere — the site, the logo, banners, the media kit, social profiles, and
any new asset. Do not introduce a new color without Jacob's say-so.

## UPDATE 2026-11-16 ~21:51 — THE LOGO'S COLORS ARE THE OFFICIAL COLORS

Jacob directed: "make the colors of the new logo's that i uploaded the official
company colors." The colors below are now measured from the new circular logo
he uploaded (Image 2, the deployed logo). The logo's green is Logo Green
`#199D17` (measured average of the "Quick" text green) and its dark is Logo Ink
`#121418`. Gold `#F2C14E` is OUT — the logo has no gold. Money Green `#1E7A34`
and Ink Black `#0F0F0F` are superseded by the logo's own colors. The media kit
was updated to these colors 2026-11-16.

## NAVY IS NOT A FIGUREQUICK COLOR

**Navy `#0F2A44` is NOT a FigureQuick color anywhere.** Jacob 2026-11-16:
"the logo is not navy" and "navy is not a color anywhere." Do not use navy
for the logo, a background, a header, an icon, or any asset. The dark color
in this palette is Ink Black `#0F0F0F`, not navy. (The site and some older
assets still contain navy from before this rule — those are to be replaced
with Ink Black, not kept.)

## Core palette

| Name | Hex | RGB | Use |
|---|---|---|---|
| Logo Green | `#199D17` | 25, 157, 23 | The "Quick" in the logo. The brand green, measured from the uploaded circular logo. Never use for body text. |
| Logo Ink | `#121418` | 18, 20, 24 | The "Figure" in the logo on light backgrounds. Body text. The dark color (replaces navy and the old Ink Black `#0F0F0F`). |
| White | `#FFFFFF` | 255, 255, 255 | The "Figure" in the wordmark on dark backgrounds. Text on dark. |
| Pale Green | `#EAF6EA` | 234, 246, 234 | Light green tint for box/card backgrounds (media kit stat, offer, and category boxes). NOT the site background — the site background is White `#FFFFFF` (the homepage body is `#fff`). |
| Gold | `#F2C14E` | 242, 193, 78 | REMOVED 2026-11-16 — the new logo has no gold. Do not use gold anywhere. |

## Supporting text colors

| Name | Hex | Use |
|---|---|---|
| Slate | `#555555` | Tagline on light backgrounds. Secondary text on light. |
| Light Slate | `#CBD5E1` | Tagline on dark backgrounds. Secondary text on dark. |
| Dark Green (text on light) | `#0E5A0E` | Green text on light backgrounds. Used for small green headings/labels (media kit eyebrows). Replaces Dark Gold `#8A6100`. |

## The wordmark (approved, do not change)

- **The wordmark is NEVER navy.** Navy `#0F2A44` is not a FigureQuick color anywhere — not the logo, not a background, not a header, not an icon. The logo text is Logo Ink (light) or White (dark) plus Logo Green — never navy.
- **Light (site default):** "Figure" Logo Ink `#121418`, "Quick" Logo Green `#199D17`, ".com" Logo Ink, "uick" underlined in Logo Ink. Tagline `"Solving all Your Problems"` in Slate `#555555`. On Off-White `#FAF8F2` or white.
- **Dark:** "Figure" White, "Quick" Logo Green `#199D17`, ".com" White, "uick" underlined in White. Tagline in Light Slate `#CBD5E1`. On Ink Black `#0F0F0F`.
- Font: Liberation Sans Bold (wordmark), Liberation Sans Regular (tagline).
- The header logos are `site/figurequick-header-light.png` and `site/figurequick-header-dark.png` (1004×282, transparent, re-rendered by `make-wordmark.py`).
- The profile-picture logo is `figurequick-com-logo-v5-512.png` (light, on Off-White).

## The FQ icon

- Ink Black rounded square, gold ring, "FQ" in gold. Script: `make-icon.py`. The favicon stays the FQ monogram. (Was navy — changed 2026-11-16 when navy left the palette.)

## Assets that use these colors

- Site: `site/home.css`, `site/styles.css` (ink-black + gold UI, light theme default — navy is still present in the CSS from before the rule and is to be swapped for Ink Black, not kept).
- Header logos: `site/figurequick-header-light.png`, `site/figurequick-header-dark.png`.
- Reddit profile banner: `brand-assets/figurequick-reddit-banner.png` (1200×128, light logo on White `#FFFFFF`).
- Media kit: `~/workspace/your_files/figurequick-media-kit/media-kit.html` + `media-kit.pdf` (and the live `site/media-kit.html` + `site/media-kit.pdf`).
- Scripts: `make-wordmark.py` (header logos), `make-icon.py` (FQ icon), `make-reddit-banner.py` (Reddit banner).
