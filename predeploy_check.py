#!/usr/bin/env python3
"""Fast pre-deploy visual gate for FigureQuick (Jacob 2026-11-26).

REPLACEMENT for predeploy_check.py — swap it in only after the in-flight
Parts 1-3 deploy lands (the old gate is still running that deploy's checks;
do not overwrite predeploy_check.py until then).

Scope: ONLY the 30 canonical active URLs (15 flagships + 4 legacy winners +
11 core pages), hardcoded below. The list is NOT derived from the sitemap,
from ux_p0, or from changed-pages.txt, so it can never silently re-include
noindex / retired legacy pages — those pages are FROZEN (Jacob 2026-11-26:
no PageSpeed, CLS, or template work on them) and the gate does not check them.

Viewports: exactly 390px (mobile) and 1280px (desktop). The old gate's
360/768/1440px widths are removed.

Execution: the per-slug verify_mobile.py subprocess calls run in parallel
across 5 workers (concurrent.futures.ThreadPoolExecutor, max_workers=5).
ThreadPoolExecutor is correct here because the workers are subprocesses —
the GIL does not block subprocess execution. Results are collected and
printed in SORTED slug order, so output never interleaves. Full 30-page
check is expected to finish in under 3 minutes.

Usage:
  ~/workspace/.venv-playwright/bin/python predeploy_check_fast.py
  ~/workspace/.venv-playwright/bin/python predeploy_check_fast.py --changed-only sip-calculator.html,pricing.html
  ~/workspace/.venv-playwright/bin/python predeploy_check_fast.py --changed-only-file <path-to-file>

--changed-only takes a comma-separated list of page paths/URLs; entries are
normalized to slugs (leading "/" stripped, "site/" prefix stripped, ".html"
suffix stripped, query string / fragment stripped) and only pages in the
canonical 30 are checked — a changed page that is NOT canonical (e.g. a
noindex legacy page) is skipped with a warning line. --changed-only-file
reads one page per line from a file (same normalization/validation). Both
flags always add the homepage ("index") and "calculators" to the run, so a
targeted run checks the changed pages + / + /calculators. A targeted run
uses the same 2 viewports and the same parallel workers.

Exit code 0 = every page passes at 390/1280px; 1 = any page fails
(DO NOT DEPLOY).
Requires: ~/workspace/.venv-playwright (Playwright + stock Chromium).
Verifies the LOCAL built pages (file://) — the verifier cannot load live URLs.
"""
import argparse
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path.home() / "workspace" / "feepilot-calcvault"
VENV_PY = Path.home() / "workspace" / ".venv-playwright" / "bin" / "python"

WIDTHS = [390, 1280]
WIDTHS_ARG = ",".join(str(w) for w in WIDTHS)
MAX_WORKERS = 5
SUBPROCESS_TIMEOUT = 300

# Canonical 30 pages only. Hardcoded by design — never derive from the
# sitemap / ux_p0 / changed-pages.txt, or noindex pages creep back in.
CANONICAL_PAGES = [
    # 15 flagships
    "sip-calculator",
    "mortgage-calculator",
    "dscr-calculator",
    "brrrr-calculator",
    "rental-cash-flow-calculator",
    "sba-loan-calculator",
    "coast-fire-calculator",
    "swp-calculator",
    "401k-calculator",
    "mortgage-payoff-calculator",
    "profit-margin-calculator",
    "compound-interest-calculator",
    "retirement-calculator",
    "tdee-macro-calculator",
    "bmi-calculator",
    # 4 legacy winners
    "personal-loan-calculator",
    "lcm-calculator",
    "height-calculator",
    "heloc-calculator",
    # 11 core pages (Phase 5, 2026-11-29: for-business + login removed —
    # both are dead/quarantined pages, not canonical)
    "index",
    "calculators",
    "guides",
    "pricing",
    "advertise",
    "contact",
    "privacy-policy",
    "terms-of-service",
    "cookie-policy",
    "methodology",
    "guides/cost-of-waiting-2026",
]
CANONICAL_SET = set(CANONICAL_PAGES)

# Always included in a --changed-only run (homepage + calculators index).
ALWAYS_INCLUDE = ("index", "calculators")


def normalize_entry(entry):
    """Normalize one changed-page entry (path, URL, or slug) to a slug.

    "sip-calculator.html" -> "sip-calculator"
    "/pricing.html" -> "pricing"
    "site/guides/cost-of-waiting-2026.html" -> "guides/cost-of-waiting-2026"
    """
    s = entry.strip()
    # Strip any fragment, then any query string.
    s = s.split("#", 1)[0].split("?", 1)[0].strip()
    # Full URL -> path only (https://figurequick.com/pricing.html -> /pricing.html).
    if "://" in s:
        s = "/" + s.split("://", 1)[1].split("/", 1)[1] if "/" in s.split("://", 1)[1] else ""
    s = s.lstrip("/")
    if s.startswith("site/"):
        s = s[len("site/"):]
    if s.endswith(".html"):
        s = s[: -len(".html")]
    return s.strip()


def changed_only_slugs(entries):
    """Normalize + validate a list of raw changed-page entries.

    Returns (slugs, skipped): slugs are the canonical pages to check
    (sorted, always including index + calculators); skipped are the raw
    entries that normalized to a page outside the canonical 30.
    """
    slugs = set(ALWAYS_INCLUDE)
    skipped = []
    for entry in entries:
        slug = normalize_entry(entry)
        if not slug:
            continue
        if slug in CANONICAL_SET:
            slugs.add(slug)
        else:
            skipped.append(entry.strip())
    return sorted(slugs), skipped


def run_one(slug):
    """Run verify_mobile.py for one slug; return (slug, exit_code, stdout, stderr)."""
    r = subprocess.run(
        [str(VENV_PY), str(ROOT / "verify_mobile.py"), slug, f"--widths={WIDTHS_ARG}"],
        capture_output=True, text=True, timeout=SUBPROCESS_TIMEOUT,
    )
    return slug, r.returncode, r.stdout, r.stderr


def main():
    parser = argparse.ArgumentParser(
        description="Fast pre-deploy visual gate: 30 canonical pages at 390/1280px, 5 parallel workers."
    )
    parser.add_argument(
        "--changed-only",
        metavar="PAGES",
        help="Comma-separated list of changed page paths/URLs (e.g. sip-calculator.html,pricing.html). "
             "Only canonical pages are checked; the homepage and /calculators are always added.",
    )
    parser.add_argument(
        "--changed-only-file",
        metavar="FILE",
        help="File with one changed page per line (same normalization/validation as --changed-only).",
    )
    args = parser.parse_args()

    if args.changed_only is not None and args.changed_only_file is not None:
        print("predeploy_check_fast: --changed-only and --changed-only-file are mutually exclusive.")
        return 1

    if args.changed_only is not None:
        entries = [e for e in args.changed_only.split(",") if e.strip()]
        pages, skipped = changed_only_slugs(entries)
    elif args.changed_only_file is not None:
        path = Path(args.changed_only_file)
        if not path.exists():
            print(f"predeploy_check_fast: --changed-only-file not found: {path}")
            return 1
        entries = [l for l in path.read_text().splitlines() if l.strip() and not l.strip().startswith("#")]
        pages, skipped = changed_only_slugs(entries)
    else:
        pages, skipped = sorted(CANONICAL_PAGES), []

    if not pages:
        print("predeploy_check_fast: no pages to verify.")
        return 0

    for entry in skipped:
        print(f"predeploy_check_fast: WARNING — skipping non-canonical page (noindex/frozen, not gated): {entry}")

    mode = "changed-only" if (args.changed_only is not None or args.changed_only_file is not None) else "full"
    print(f"predeploy_check_fast ({mode}): verifying {len(pages)} page(s) at 390/1280px: {', '.join(pages)}")

    start = time.monotonic()
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as pool:
        results = list(pool.map(run_one, pages))
    elapsed = time.monotonic() - start

    # pool.map preserves input order, but sort explicitly so output is
    # deterministic regardless of worker completion order.
    results.sort(key=lambda r: r[0])

    failed = []
    for slug, code, stdout, stderr in results:
        print(f"--- {slug} (exit {code}) ---")
        print(stdout.strip())
        if code != 0:
            failed.append(slug)
            if stderr.strip():
                print(stderr.strip()[-1000:])

    if failed:
        print(f"predeploy_check_fast: FAIL — {len(failed)} page(s) failed: {', '.join(failed)}. DO NOT DEPLOY.")
        print(f"predeploy_check_fast: completed in {elapsed:.1f}s")
        return 1
    print(f"predeploy_check_fast: PASS — all {len(pages)} page(s) pass at 390/1280px.")
    print(f"predeploy_check_fast: completed in {elapsed:.1f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
