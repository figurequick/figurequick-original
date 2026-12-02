#!/usr/bin/env python3
"""Build outreach/templates.json from outreach/embed-outreach-kit.md (Nov 30, 2026).
Extracts Templates A-L verbatim (exact subject + body), runs verbatim spot-checks,
writes templates.json, locks it chmod 444, and prints its SHA-256.
The kit is the human-readable mirror; templates.json is the machine source of truth
for every automated sender. Re-run only on Jacob's explicit order to change copy.
"""
import hashlib, json, os, re, sys

KIT = "/home/hatch/workspace/feepilot-calcvault/outreach/embed-outreach-kit.md"
OUT = "/home/hatch/workspace/feepilot-calcvault/outreach/templates.json"

EXPECTED_SUBJECTS = {
    "A": "Mortgage calculator for {{BRAND}}",
    "B": "DSCR calculator for {{BRAND}}",
    "C": "SBA 7(a) calculator for {{BRAND}}",
    "D": "{{CALC_NAME}} for {{BRAND}}",
    "E": "Free Coast FIRE calculator for {{BRAND}} readers",
    "F": "TDEE & macro calculator for {{BRAND}}",
    "G": "Re: {{ORIGINAL_SUBJECT}}",
    "H": "Re: {{ORIGINAL_SUBJECT}}",
    "I": "Re: {{ORIGINAL_SUBJECT}}",
    "J": "Re: {{ORIGINAL_SUBJECT}}",
    "K": "Your unbranded {{BRAND}} calculator embed kit + receipt details",
    "L": "Re: Your unbranded {{BRAND}} calculator embed kit + receipt details",
}

# (template, required substring) — verbatim spot-checks incl. dashes/punctuation
CHECKS = [
    ("A", "matched to {{BRAND}}'s colors so you can see how it looks on your site:"),
    ("A", "drops into {{CMS}} with one line of code."),
    ("A", "Want me to send over the unbranded embed snippet so you can test it on a page?"),
    ("B", "thresholds instantly—100% in the browser with no popups or competitor ads."),
    ("B", "Want me to send over the unbranded embed snippet so you can test it on {{CMS}}?"),
    ("C", "FY2026–FY2027 SBA 7(a) loan calculator matched to {{BRAND}}'s colors:"),
    ("C", "strictly to the guaranteed portion (85% up to $150k, 75% above $150k)"),
    ("D", "Readers get instant numbers 100% in the browser—zero sign-up walls, plus a one-click shareable scenario link and downloadable PNG chart."),
    ("E", "I know you don't reply to cold pitches, so nothing is for sale here."),
    ("E", "No reply needed."),
    ("F", "Clients pick Male or Female (Mifflin-St Jeor), enter their stats and goal,"),
    ("G", "Quick bump in case this got buried—did you get a chance to click the {{BRAND}} calculator preview?"),
    ("H", "Last note from me so I don't clutter your inbox."),
    ("H", "it just keeps a small \"Powered by FigureQuick\" link underneath"),
    ("I", "Glad you liked it—here's how it works:"),
    ("I", "White-Label Professional ($29/mo with a 14-day free trial, or $290/yr — save 2 months):"),
    ("I", "matched to {{BRAND}}'s exact colors (`{{BRAND_HEX}}`), custom CTA button linking straight to your booking/application page, URL pre-fill, and access to all 19 FigureQuick calculators."),
    ("I", "White-Label Agency ($79/mo or $790/yr — save $158/yr):"),
    ("I", "Same unbranded access across up to 5 websites."),
    ("I", "**Zero risk:** Cancel anytime in 1 click—nothing on your site ever breaks (it simply reverts to the free attribution version). And as one of our first founding clients, I'll match your colors and help drop it into {{CMS}} in 5 minutes free."),
    ("I", "You can start your 14-day trial here (your license key emails automatically right after checkout):"),
    ("I", "[https://figurequick.com/white-label.html](https://figurequick.com/white-label.html)"),
    ("J", "Totally fair—you're welcome to use the free version on {{BRAND}} for as long as you want."),
    ("J", "{{FREE_EMBED_SNIPPET}}"),
    ("K", "Welcome to FigureQuick—thank you for signing up for **{{PLAN_TIER}}**!"),
    ("K", "just replace `YOUR-LICENSE-KEY` with the key from your license email:"),
    ("K", "{{EMBED_SNIPPET}}"),
    ("K", "https://pay.figurequick.com/p/login/6oU7sK1ve5xUfHC4WUfYY00"),
    ("K", "Best,\nJacob Levy\nFounder, FigureQuick\nhttps://figurequick.com"),
    ("L", "Checking in—did the calculator drop into {{BRAND}} cleanly?"),
]

def main():
    text = open(KIT, encoding="utf-8").read()
    starts = [(m.group(1), m.start()) for m in re.finditer(r"#### TEMPLATE ([A-L]) —", text)]
    assert [s[0] for s in starts] == list("ABCDEFGHIJKL"), f"template headers found: {[s[0] for s in starts]}"
    templates = {}
    for idx, (letter, start) in enumerate(starts):
        end = starts[idx + 1][1] if idx + 1 < len(starts) else text.find("\n## Staging", start)
        chunk = text[start:end]
        sm = re.search(r"^Subject: (.*)$", chunk, re.M)
        assert sm, f"{letter}: no Subject line"
        subject = sm.group(1).strip()
        body = chunk[sm.end():]
        # cut at the first --- separator line
        body = re.split(r"\n---\n", body, maxsplit=1)[0]
        body = body.strip("\n").strip()
        templates[letter] = {"subject": subject, "body": body}

    # --- verbatim checks ---
    errors = []
    for letter, subj in EXPECTED_SUBJECTS.items():
        if templates[letter]["subject"] != subj:
            errors.append(f"{letter} subject mismatch: {templates[letter]['subject']!r} != {subj!r}")
    for letter, needle in CHECKS:
        if needle not in templates[letter]["body"]:
            errors.append(f"{letter} body missing: {needle[:60]!r}")
    for letter in "ABCDEFGH":
        for bad in ("$29", "$79", "$290", "$790", "I'm Jacob Levy"):
            if bad in templates[letter]["body"]:
                errors.append(f"{letter} body must not contain {bad!r} (no pricing / no Jacob open in Email #1)")
    for letter in "ABCDEFGHIJKL":
        if "I'm Jacob Levy" in templates[letter]["body"]:
            errors.append(f"{letter} body must not open with I'm Jacob Levy")
    dash_signoffs = sum(1 for l in "ABCDEFGHIJKL" if "— Jacob Levy" in templates[l]["body"])
    if dash_signoffs != 11:
        errors.append(f"'— Jacob Levy' sign-off count {dash_signoffs} != 11 (K uses 'Best,')")
    if templates["K"]["body"].count("Best,") != 1:
        errors.append("K must contain exactly one 'Best,'")
    if errors:
        print("VERBATIM CHECK FAILURES:")
        for e in errors: print(" -", e)
        sys.exit(1)
    print("verbatim checks: all pass (12 subjects exact, %d body spot-checks, no pricing in A-H, 11 dash sign-offs)" % len(CHECKS))

    # --- write + lock ---
    if os.path.exists(OUT):
        os.chmod(OUT, 0o644)  # unlock briefly to rewrite
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(templates, f, ensure_ascii=False, indent=2)
        f.write("\n")
    os.chmod(OUT, 0o444)
    h = hashlib.sha256(open(OUT, "rb").read()).hexdigest()
    print("wrote:", OUT)
    print("mode:", oct(os.stat(OUT).st_mode & 0o777))
    print("SHA-256:", h)
    print("templates:", sorted(templates.keys()))

if __name__ == "__main__":
    main()
