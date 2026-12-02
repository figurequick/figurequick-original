#!/usr/bin/env python3
"""Phase 4: Playwright LOCAL-BUILD check for all stage-pending DM rows.

Reuses research_prospects.run_playwright_check (read-only; does not
modify research_prospects.py or any sender). Writes the result into
each record's "playwright" field in dm-staging-2026-11-30.json and
saves after every record. NEVER sends email or DMs.

Instagram (tdee-macro) rows are EXPECTED to fail the #fqCustomCtaBtn
check: tdee-macro-calculator is absent from validate-key.js demoSlugs
(protected file, outside Phase 4 scope). The failure is recorded
honestly, never faked as a pass.
"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import research_prospects as rp

OUTREACH = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(OUTREACH, "dm-staging-2026-11-30.json")


def main():
    only = set(sys.argv[1].split(",")) if len(sys.argv) > 1 else None
    recs = json.load(open(OUT, encoding="utf-8"))
    for rec in recs:
        key = rec["candidate"]["key"]
        if not rec.get("stage"):
            continue
        if only and key not in only:
            continue
        if rec.get("playwright"):
            print(f"SKIP {key} (playwright already recorded)", flush=True)
            continue
        t0 = time.time()
        print(f"== {key} {rec['candidate']['brand']} "
              f"[{rec['candidate']['calc']}] hex={rec['brand_hex']} ...",
              flush=True)
        try:
            res = rp.run_playwright_check(
                rec["preview_url"], rec["candidate"]["brand"],
                rec["brand_hex"], rec["candidate"]["calc"])
        except Exception as e:
            res = {"ok": False, "error": f"{type(e).__name__}: {e}"}
        res["elapsed_s"] = round(time.time() - t0, 1)
        res["ran_at"] = time.strftime("%Y-%m-%d %H:%M:%S")
        rec["playwright"] = res
        json.dump(recs, open(OUT, "w", encoding="utf-8"), indent=2,
                  ensure_ascii=False)
        ok = res.get("ok")
        fails = res.get("failures") or ([res.get("error")] if res.get("error") else [])
        print(f"   -> ok={ok} ({res['elapsed_s']}s) "
              f"failures={fails[:3]}", flush=True)
    print("DONE")


if __name__ == "__main__":
    main()
