#!/usr/bin/env python3
"""Dry-run unit tests for the outreach copy lock (Nov 30, 2026).
Proves: (1) valid Templates A-L render with 0 unresolved placeholders;
(2) tampered/freeform/unresolved renders are HARD BLOCKED before send.
Sends NOTHING. Run: python3 outreach/test_copy_guard.py
"""
import copy, json, os, shutil, sys, tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import copy_guard
from copy_guard import CopyGuardError, render, validate_send, load_templates, LOCKED_SHA256

VARS = {
    "NAME": "Test", "BRAND": "Test Brand",
    "PREVIEW_URL": "https://figurequick.com/white-label.html?brand=Test%20Brand&calc=mortgage&color=059669",
    "BRAND_HEX": "#059669", "CMS": "WordPress", "CALC_NAME": "Coast FIRE calculator",
    "PLAN_TIER": "White-Label Professional", "EMAIL": "test@example.com",
    "EMBED_SNIPPET": '<iframe src="https://figurequick.com/embed/mortgage-calculator.html"></iframe>',
    "FREE_EMBED_SNIPPET": '<iframe src="https://figurequick.com/mortgage-calculator.html"></iframe>',
    "ORIGINAL_SUBJECT": "Mortgage calculator for Test Brand",
}
GOOD_PROSPECT = {"Email": "test@example.com", "Brand_Hex_Verified": "TRUE", "Preview_Visual_Verified": "PASS"}

passed, failed = [], []
def check(name, fn, expect_block=False):
    try:
        out = fn()
        if expect_block:
            failed.append(f"{name}: NOT BLOCKED (returned {str(out)[:80]!r})")
        else:
            passed.append(name)
    except CopyGuardError as e:
        if expect_block:
            passed.append(f"{name} [blocked: {str(e)[:70]}]")
        else:
            failed.append(f"{name}: wrongly blocked: {e}")
    except Exception as e:
        failed.append(f"{name}: unexpected error {type(e).__name__}: {e}")

def main():
    # 1. valid renders for all 12 templates
    for t in "ABCDEFGHIJKL":
        check(f"render {t} valid",
              lambda t=t: validate_send(t, dict(VARS), dict(GOOD_PROSPECT)))
    # 1b. rendered output has zero {{ }} leftovers (checked inside validate_send,
    # but assert explicitly on one render)
    def no_leftovers():
        s, b = validate_send("A", dict(VARS), dict(GOOD_PROSPECT))
        assert "{{" not in s + b and "}}" not in s + b, "leftover tokens"
        assert "Test Brand" in b and "https://figurequick.com/white-label.html?brand=Test%20Brand" in b
        return True
    check("render A output clean + substituted", no_leftovers)
    # 1c. locked hash + mode
    def locked():
        assert load_templates()
        import stat
        assert stat.S_IMODE(os.stat(copy_guard.TEMPLATES_PATH).st_mode) == 0o444, "not 444"
        return True
    check("templates.json locked 444 + hash matches", locked)

    # 2a. unresolved {{BRAND}} token (variable missing) -> HARD BLOCK
    check("render A missing BRAND -> BLOCK",
          lambda: validate_send("A", {k: v for k, v in VARS.items() if k != "BRAND"}, dict(GOOD_PROSPECT)),
          expect_block=True)
    # 2b. empty variable -> HARD BLOCK
    check("render A empty PREVIEW_URL -> BLOCK",
          lambda: validate_send("A", {**VARS, "PREVIEW_URL": ""}, dict(GOOD_PROSPECT)),
          expect_block=True)
    # 2c. freeform / unknown template id -> HARD BLOCK (no raw-string send path)
    check("template_id FREEFORM -> BLOCK",
          lambda: validate_send("FREEFORM", dict(VARS), dict(GOOD_PROSPECT)),
          expect_block=True)
    check("template_id Z -> BLOCK",
          lambda: validate_send("Z", dict(VARS), dict(GOOD_PROSPECT)),
          expect_block=True)
    # 2d. tampered templates file (hash mismatch) -> HARD BLOCK
    def tampered():
        tmp = tempfile.mktemp(suffix=".json")
        data = json.load(open(copy_guard.TEMPLATES_PATH, encoding="utf-8"))
        data["A"]["body"] = data["A"]["body"].replace("live preview", "AMAZING live preview")
        json.dump(data, open(tmp, "w", encoding="utf-8"), ensure_ascii=False)
        try:
            load_templates(tmp)
        finally:
            os.unlink(tmp)
    check("tampered templates.json (hash mismatch) -> BLOCK", tampered, expect_block=True)
    # 2e. preview gate failures -> HARD BLOCK
    check("gate: Brand_Hex_Verified FALSE -> BLOCK",
          lambda: validate_send("A", dict(VARS), {**GOOD_PROSPECT, "Brand_Hex_Verified": "FALSE"}),
          expect_block=True)
    check("gate: Preview_Visual_Verified FAIL -> BLOCK",
          lambda: validate_send("A", dict(VARS), {**GOOD_PROSPECT, "Preview_Visual_Verified": "FAIL"}),
          expect_block=True)
    check("gate: no prospect row for template A -> BLOCK",
          lambda: validate_send("A", dict(VARS), None),
          expect_block=True)
    # 2f. non-preview templates do not need the preview gate (I renders without it)
    check("render I without preview gate still passes",
          lambda: validate_send("I", dict(VARS), {"Email": "test@example.com"}))

    print(f"\nCOPY GUARD UNIT TEST: {len(passed)} passed, {len(failed)} failed")
    for p in passed: print("  PASS:", p)
    for f in failed: print("  FAIL:", f)
    print("LOCKED_SHA256:", LOCKED_SHA256)
    sys.exit(1 if failed else 0)

if __name__ == "__main__":
    main()
