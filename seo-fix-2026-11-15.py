#!/usr/bin/env python3
"""FigureQuick SEO fix pass — 2026-11-15.
Applies the 12-item optimization brief to ~/workspace/feepilot-calcvault/site/*.html.
Idempotent where possible; prints a per-file change log.
"""
import glob, json, os, re, sys

SITE = os.path.expanduser("~/workspace/feepilot-calcvault/site")
OG_IMAGE = "https://figurequick.com/og-image.png"
BASE = "https://figurequick.com"

# --- description fixes: filename pattern -> new full description -------------
DESC_REPLACEMENTS = {
    "index.html": "Compare Stripe, PayPal, Shopify, Etsy & Amazon fees side-by-side. 57+ free calculators for real estate, small business, tax, retirement, investing and more.",
    "privacy-policy.html": "FigureQuick Privacy Policy: 100% client-side calculations, zero server tracking, and CCPA/CPRA, GDPR, and COPPA compliance — your data never leaves your browser.",
    "affiliate-disclosure.html": "Federal Trade Commission (FTC 16 CFR Part 255) Material Connection and Advertiser Disclosure for FigureQuick — Mathematical Independence Guarantee.",
}
# filename pattern -> sentence appended to the (fixed) description
DESC_APPENDS = [
    ("shopify-vs-etsy-fees-on-", " Free, instant, and private."),
    ("auto-loan-payment-on-", " Compare 36, 48, 60 & 72 month terms instantly."),
    ("fire-retirement-number-for-", " — free and private."),
    ("ebay-fee-calculator.html", " Free, instant, and private — no sign-up required."),
    ("shopify-vs-amazon-calculator.html", " See the exact break-even sales volume, free and instant."),
    ("tiktok-shop-fee-calculator.html", " Free, instant, and private."),
    ("gumroad-vs-shopify-calculator.html", " Free, instant, and private."),
    ("gumroad-vs-lemonsqueezy-calculator.html", " Free, instant, and private."),
    ("ecommerce-profit-margin-calculator.html", " — free and instant."),
    ("auto-lease-vs-buy-calculator.html", " Free, instant, and private."),
    ("etsy-vs-ebay-calculator.html", " — free and instant."),
    ("shopify-vs-etsy-calculator.html", " — free and instant."),
]
# title trims: (pattern in <title>, old substring, new substring)
TITLE_TRIMS = [
    ("1099-self-employment-tax-on-", "(2026 Quarterly Estimator)", "(2026)"),
    ("auto-loan-payment-on-", "(36, 48, 60 & 72 Months)", "(2026)"),
    ("mortgage-payment-on-", "(2026 PITI Breakdown)", "(2026)"),
    ("stripe-vs-paypal-fee-on-", " — Exact Payout & Reverse Invoice Amount", " — Exact Payout"),
    ("tdee-calories-for-", "(Maintenance & Fat Loss)", "(2026)"),
    ("fire-retirement-number-for-", "(4% Safe Withdrawal Rule)", "(2026)"),
]
NESTED_META = '<meta name="description" content="Compare Stripe (2.9% + $0.30) vs PayPal (3.49% + $0.49) side-by-side on your exact order size, volume, and international sales." />'

log = []
def note(f, msg):
    log.append(f"{f}: {msg}")

def set_meta(content, name, value, prop=False):
    """Replace or insert a <meta name|property=... content=...> tag in <head>.
    Returns (new_content, changed_bool)."""
    attr = "property" if prop else "name"
    pat = re.compile(r'<meta ' + attr + r'="' + re.escape(name) + r'" content="[^"]*"[^>]*/?>')
    if pat.search(content):
        new = pat.sub(f'<meta {attr}="{name}" content="{value}" />', content, count=1)
        return new, (new != content)
    return content, False

def get_meta(content, name, prop=False):
    attr = "property" if prop else "name"
    m = re.search(r'<meta ' + attr + r'="' + re.escape(name) + r'" content="([^"]*)"', content)
    return m.group(1) if m else None

def get_title(content):
    m = re.search(r"<title>(.*?)</title>", content, re.S)
    return m.group(1).strip() if m else None

def get_canonical(content):
    m = re.search(r'<link rel="canonical" href="([^"]*)"', content)
    return m.group(1) if m else None

def validate_jsonld(content, fname):
    bad = 0
    for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', content, re.S):
        try:
            json.loads(m.group(1))
        except Exception as e:
            bad += 1
            note(fname, f"JSON-LD PARSE ERROR: {e}")
    return bad

for path in sorted(glob.glob(os.path.join(SITE, "*.html"))):
    f = os.path.basename(path)
    s = open(path, encoding="utf-8-sig").read()
    orig = s
    changes = []

    # 1. theme-color
    if "#0b1020" in s:
        s = s.replace("#0b1020", "#0F2A44")
        changes.append("theme-color -> #0F2A44")

    # 2. remove fabricated aggregateRating from JSON-LD
    if "aggregateRating" in s:
        s2 = re.sub(r',\s*"aggregateRating":\s*\{ "@type": "AggregateRating", "ratingValue": "4\.9", "ratingCount": "148" \}', "", s)
        if "aggregateRating" in s2:
            note(f, "WARNING aggregateRating still present after removal")
        else:
            s = s2
            changes.append("removed fabricated aggregateRating from JSON-LD")

    # 3. fix duplicated year "(2026) (2026)"
    if "(2026) (2026)" in s:
        s = s.replace("(2026) (2026)", "(2026)")
        changes.append("fixed duplicated (2026) (2026)")

    # 4. homepage JSON-LD + visible suite name -> FigureQuick (index only)
    if f == "index.html" and "Enterprise E-Commerce & Payment Calculator Suite" in s:
        n = s.count("Enterprise E-Commerce & Payment Calculator Suite")
        s = s.replace("Enterprise E-Commerce & Payment Calculator Suite", "FigureQuick")
        changes.append(f"renamed old suite name -> FigureQuick ({n} occurrences, JSON-LD + visible FAQ/H2)")

    # 5. fix corrupted nested-meta descriptions (13 programmatic pages)
    if NESTED_META in s:
        s = s.replace(NESTED_META, "")
        changes.append("removed nested <meta> tag corrupting the description")

    # 6. title fixes: drop boilerplate suffix, then targeted trims
    title = get_title(s)
    if title:
        new_title = title
        if new_title.endswith(" — Free Precision Calculator"):
            new_title = new_title[: -len(" — Free Precision Calculator")]
        for pat, old, new in TITLE_TRIMS:
            if pat in f and old in new_title:
                new_title = new_title.replace(old, new)
        if new_title != title:
            s = s.replace(f"<title>{title}</title>", f"<title>{new_title}</title>", 1)
            changes.append(f"title {len(title)} -> {len(new_title)} chars: '{new_title}'")
            title = new_title

    # 7. meta description fixes
    desc = get_meta(s, "description")
    if f in DESC_REPLACEMENTS:
        nd = DESC_REPLACEMENTS[f]
        if desc != nd:
            s, ch = set_meta(s, "description", nd)
            if ch:
                changes.append(f"description rewritten ({len(desc) if desc else 0} -> {len(nd)} chars)")
                desc = nd
    elif desc is not None:
        nd = desc
        for pat, app in DESC_APPENDS:
            if pat in f and nd is not None:
                nd = nd + app
                break
        if nd != desc:
            if len(nd) > 160:
                # trim base at word boundary to fit
                budget = 160 - len(nd[len(desc):])
                base = desc[:budget].rsplit(" ", 1)[0].rstrip(" ,;")
                nd = base + nd[len(desc):]
            s, ch = set_meta(s, "description", nd)
            if ch:
                changes.append(f"description extended ({len(desc)} -> {len(nd)} chars)")
                desc = nd

    # 8. homepage og/twitter title: drop "Niches"
    if f == "index.html":
        for attr in ["og:title", "twitter:title"]:
            prop = attr.startswith("og:")
            cur = get_meta(s, attr, prop=prop)
            if cur and "Niches" in cur:
                nt = "FigureQuick — 57+ Free Calculators for Finance & Business"
                s, ch = set_meta(s, attr, nt, prop=prop)
                if ch:
                    changes.append(f"{attr} -> '{nt}'")

    # 9. og:url = canonical
    canon = get_canonical(s)
    if canon:
        cur = get_meta(s, "og:url", prop=True)
        if cur != canon:
            s, ch = set_meta(s, "og:url", canon, prop=True)
            if ch:
                changes.append(f"og:url -> canonical {canon}")
            elif cur is None:
                # insert after canonical link
                s = s.replace(f'<link rel="canonical" href="{canon}" />',
                              f'<link rel="canonical" href="{canon}" />\n <meta property="og:url" content="{canon}" />', 1)
                changes.append(f"og:url added {canon}")

    # 10. sync og:title / twitter:title to <title>; og:description / twitter:description to meta description
    title = get_title(s)
    desc = get_meta(s, "description")
    if title:
        for attr in ["og:title", "twitter:title"]:
            prop = attr.startswith("og:")
            cur = get_meta(s, attr, prop=prop)
            if cur is not None and cur != title:
                s, ch = set_meta(s, attr, title, prop=prop)
                if ch:
                    changes.append(f"{attr} synced to title")
    if desc:
        for attr in ["og:description", "twitter:description"]:
            prop = attr.startswith("og:")
            cur = get_meta(s, attr, prop=prop)
            if cur is not None and cur != desc:
                s, ch = set_meta(s, attr, desc, prop=prop)
                if ch:
                    changes.append(f"{attr} synced to description")

    # 11. add og:image / twitter:image (+ dimensions) to every page
    if "og:image" not in s:
        img_tags = (f'<meta property="og:image" content="{OG_IMAGE}" />\n'
                    f' <meta property="og:image:width" content="1200" />\n'
                    f' <meta property="og:image:height" content="630" />\n'
                    f' <meta name="twitter:image" content="{OG_IMAGE}" />')
        # insert after og:url if present, else after twitter:description, else after <title>
        if '<meta property="og:url"' in s:
            s = re.sub(r'(<meta property="og:url" content="[^"]*" />)', r'\1\n ' + img_tags, s, count=1)
            changes.append("added og:image + twitter:image (after og:url)")
        elif '<meta name="twitter:description"' in s:
            s = re.sub(r'(<meta name="twitter:description" content="[^"]*" />)', r'\1\n ' + img_tags, s, count=1)
            changes.append("added og:image + twitter:image (after twitter:description)")
        else:
            s = re.sub(r'(<title>.*?</title>)', r'\1\n ' + img_tags, s, count=1, flags=re.S)
            changes.append("added og:image + twitter:image (after title)")

    # 12. pages with no OG block at all: add og:title/og:description/twitter tags
    if "og:title" not in s and title:
        block = (f'<meta property="og:type" content="website" />\n'
                 f' <meta property="og:site_name" content="FigureQuick" />\n'
                 f' <meta property="og:title" content="{title}" />\n')
        if desc:
            block += f' <meta property="og:description" content="{desc}" />\n'
        if canon:
            block += f' <meta property="og:url" content="{canon}" />\n'
        block += (f' <meta property="og:image" content="{OG_IMAGE}" />\n'
                  f' <meta property="og:image:width" content="1200" />\n'
                  f' <meta property="og:image:height" content="630" />\n'
                  f' <meta name="twitter:card" content="summary_large_image" />\n'
                  f' <meta name="twitter:title" content="{title}" />\n')
        if desc:
            block += f' <meta name="twitter:description" content="{desc}" />\n'
        block += f' <meta name="twitter:image" content="{OG_IMAGE}" />'
        # insert after meta description if present else after title
        if '<meta name="description"' in s:
            s = re.sub(r'(<meta name="description" content="[^"]*" />)', r'\1\n ' + block, s, count=1)
        else:
            s = re.sub(r'(<title>.*?</title>)', r'\1\n ' + block, s, count=1, flags=re.S)
        changes.append("added full OG/Twitter block (page had none)")
        # remove the duplicate og:image tags added in step 11 (they were inserted after title)
        # count occurrences and drop extras
        while s.count('property="og:image" content="https://figurequick.com/og-image.png"') > 1:
            s = s.replace(f' <meta property="og:image" content="{OG_IMAGE}" />\n <meta property="og:image:width" content="1200" />\n <meta property="og:image:height" content="630" />\n <meta name="twitter:image" content="{OG_IMAGE}" />\n ', '', 1)
            changes.append("removed duplicate og:image block")

    # 13. 404: ensure noindex (already present) + confirm
    if f == "404.html":
        if 'content="noindex' not in s:
            s = s.replace('<meta charset="UTF-8" />', '<meta charset="UTF-8" />\n <meta name="robots" content="noindex" />', 1)
            changes.append("added robots noindex to 404")
        else:
            changes.append("404 robots noindex already present — kept")

    # validate JSON-LD after edits
    validate_jsonld(s, f)

    if s != orig:
        open(path, "w", encoding="utf-8").write(s)
        for c in changes:
            note(f, c)
    elif changes:
        for c in changes:
            note(f, c + " (no file write — content unchanged?)")

print("\n".join(log))
print(f"\nTOTAL lines: {len(log)}")
