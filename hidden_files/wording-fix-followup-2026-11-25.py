#!/usr/bin/env python3
"""Wording fixes — follow-up pass (same 33 items, extra locations the prep pack missed).
All targets are hand-maintained built pages the build preserves (verified: the
2026-11-25 rebuild did not touch the guide/marketplace pages and preserved direct
edits to about.html / white-label.html / terms-of-service.html / index.html).
Two-phase: verify every anchor count first; apply only if all pass.
NOT touched (verified intentional): white-label.html guarantee badges (P0-10,
correct — white-label IS an embed product); the credit-card interest-rate answer
(P1-26, kept per prep pack) and the payoff page's correct PMT body text."""
import sys

BASE = "/home/hatch/workspace/feepilot-calcvault/"
OPS = []

def op(item, path, old, new, count=1):
    OPS.append((item, path, old, new, count))

# P1-7 construction bullet (missed op in the main script)
op("P1-7 construction", "site/about.html",
   "Concrete Slab Yards &amp; Bags, Roofing Squares &amp; Pitch Multiplier, Flooring &amp; Tile Waste Factor, Contractor Markup vs. Gross Margin.",
   "Concrete Slab Yards &amp; Bags, Roofing Squares &amp; Pitch Multiplier, Contractor Markup vs. Gross Margin.", 1)

# P0-12 marketplace page's own Pro line (same false claim as the modal)
op("P0-12 marketplace", "site/marketplace-fee-comparison-chart.html",
   "Export unlimited client-ready CSV reports on all 242 calculators. $4.99/mo, cancel anytime.",
   "Export unlimited client-ready CSV reports on the Marketplace Fee Comparison chart, plus unlimited print/PDF report exports on all 242 calculators. $4.99/mo, cancel anytime.", 1)

# P0-12 + P1-25 homepage FAQ JSON-LD (head block; visible FAQ already fixed)
op("P0-12 hpJSON-LD", "site/index.html",
   "An optional Pro subscription ($4.99/mo) adds unlimited CSV report exports \u2014 the calculators themselves are free either way.",
   "An optional Pro subscription ($4.99/mo) adds unlimited CSV report exports on the Marketplace Fee Comparison chart, plus unlimited print/PDF report exports \u2014 the calculators themselves are free either way.", 1)
op("P1-25 hpJSON-LD", "site/index.html",
   "Use Share Scenario Link at the top of any calculator to copy a link with your exact inputs, or Print / Save PDF, or Email My Results to send the breakdown to yourself.",
   "Use 'Copy link to this result' on any calculator to copy a link with your exact inputs, or Print / Save PDF, or Email My Results to send the breakdown to yourself.", 1)

# P1-18 guide page (3 copies: JSON-LD, body, FAQ item)
op("P1-18 guide", "site/fitness-health-guide.html",
   "only about 5% of babies are born on it",
   "fewer than 4% of babies are born on it", 3)

# P1-21 guide pages (2 in fitness guide, 3 in calories-burn page)
op("P1-21 guide fitness", "site/fitness-health-guide.html",
   "three workouts a week is lightly active",
   "one or two workouts a week is lightly active", 2)
op("P1-21 guide calories", "site/how-many-calories-do-i-burn-a-day.html",
   "three workouts a week is lightly active",
   "one or two workouts a week is lightly active", 3)

def main():
    cache = {}
    def load(p):
        if p not in cache:
            cache[p] = open(BASE + p, encoding="utf-8").read()
        return cache[p]
    fails = []
    for item, path, old, new, count in OPS:
        got = load(path).count(old)
        if got != count:
            fails.append(f"{item} {path}: expected {count}, got {got} for {old[:70]!r}")
    if fails:
        print("ANCHOR FAILURES \u2014 nothing written:")
        for f in fails:
            print("  " + f)
        sys.exit(1)
    print(f"Phase 1 OK: {len(OPS)} replacements verified.")
    for item, path, old, new, count in OPS:
        cache[path] = cache[path].replace(old, new, count)
    for path, text in cache.items():
        open(BASE + path, "w", encoding="utf-8").write(text)
    print(f"Phase 2 OK: wrote {len(cache)} files: {sorted(cache)}")

if __name__ == "__main__":
    main()
