#!/usr/bin/env python3
"""Pre-deploy verification gate for FigureQuick (standing rule, Jacob 2026-11-22).

Every page either chat changed must get the same verification treatment before
it ships in a deploy — main-chat SEO reworks and side-chat UX P0 alike. This
script runs the mobile verifier (exact 360/390/768/1440px: every interactive
element >=44x44px, button text centred, no horizontal overflow, no console
errors) on every page in the set, and fails the deploy gate if any page fails.

Usage:
  ~/workspace/.venv-playwright/bin/python predeploy_check.py [slug ...]
  No slugs given -> all pages with 'ux_p0': True in build_catalog.py, plus
  every slug listed in hidden_files/changed-pages.txt (one per line; either
  chat appends a slug there when it changes a page).

Exit code 0 = every page passes; 1 = any page fails (do NOT deploy).
Requires: ~/workspace/.venv-playwright (Playwright + stock Chromium).
Verifies the LOCAL built pages (file://) — the verifier cannot load live URLs.
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path.home() / "workspace" / "feepilot-calcvault"
GOAL = Path.home() / "workspace" / "goals" / "feepilot-calcvault-site-launch"
CHANGED = GOAL / "hidden_files" / "changed-pages.txt"
VENV_PY = Path.home() / "workspace" / ".venv-playwright" / "bin" / "python"


def ux_p0_slugs():
    text = (ROOT / "build_catalog.py").read_text()
    slugs = set()
    for chunk in text.split("SPECS.append({"):
        if "'ux_p0': True" in chunk:
            m = re.search(r"'slug':\s*'([^']+)'", chunk)
            if m:
                slugs.add(m.group(1))
    return slugs


def main():
    pages = set(sys.argv[1:])
    if not pages:
        pages |= ux_p0_slugs()
        if CHANGED.exists():
            pages |= {l.strip() for l in CHANGED.read_text().splitlines() if l.strip() and not l.startswith("#")}
    pages = sorted(pages)
    if not pages:
        print("predeploy_check: no pages to verify (no ux_p0 pages, no changed-pages.txt)")
        return 0
    print(f"predeploy_check: verifying {len(pages)} page(s): {', '.join(pages)}")
    failed = []
    for slug in pages:
        r = subprocess.run(
            [str(VENV_PY), str(ROOT / "verify_mobile.py"), slug],
            capture_output=True, text=True, timeout=300,
        )
        print(f"--- {slug} (exit {r.returncode}) ---")
        print(r.stdout.strip())
        if r.returncode != 0:
            failed.append(slug)
            if r.stderr.strip():
                print(r.stderr.strip()[-1000:])
    if failed:
        print(f"predeploy_check: FAIL — {len(failed)} page(s) failed: {', '.join(failed)}. DO NOT DEPLOY.")
        return 1
    print(f"predeploy_check: PASS — all {len(pages)} page(s) pass at 360/390/768/1440px.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
