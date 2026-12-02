# FigureQuick Build Playbook — Permanent Standing Rules

The coordinator and all build subagents MUST read this file before starting any task. These rules are permanent. Do not reinterpret, skip, or deviate from them.

## 1. Mandatory Step 0 Scan Rule (Sitewide Edits)

Before modifying any recurring copy, price, or link, run a read-only `grep` across the entire repo (templates, static HTML, JSON-LD, and `build_catalog.py`) and report *every* matching file and snippet in one single message for approval before editing.

## 2. Pricing & Stripe Link Integrity

Never change visible pricing text without updating its underlying Stripe `href` in the same change. Always source prices and Stripe URLs from `config.json` and verify `HTTP 200` on every live Stripe link before deploying. Never fabricate or guess a Stripe URL.

## 3. Protected Systems (Do Not Touch Without Explicit Order)

`fq-track.js` (verify md5 unchanged), CookieYes banner (`429/429`), `<head>` Consent Mode v2 (`40/40`), `sitemap.xml` (`65` URLs), 68 HTML files on disk (65 canonical sitemap pages + thank-you + 404 + hq/index), 77 quarantined old-site files (outside site/, 0 retired in site/), `16` bidirectional `"Related Guide"` links, and all calculator math formulas.

## 4. UI Touch-Target Standard

Every interactive `<input>`, checkbox, `<button>`, and primary link must measure at least `44×44px` at both `390px` and `1280px` viewports.

## 5. Forbidden & Phantom Strings (`0` Tolerance on Indexed Pages)

`"$9/mo"`, `"$0%"`, `"/brrrr-method-calculator"`, `"Embed all"`, `"Start Free"`, `">Login<"`, `"32 calculators"`, `"Solving all Your Problems"`, `\bROI\b`, `\bCAGR\b`, `\bDRIP\b`, `bond calculator`, `mutual fund calculator`, `\bCD calculator\b`.

## 6. Weekly Batching Policy

Deploy immediately ONLY for broken revenue paths (Stripe checkout errors, broken email/lead forms, tracking outages). Queue all non-urgent UI, border/color polish, copy tweaks, and new FAQs in `NEXT_RELEASE.md` for one single weekly batched deploy.

## 7. Mandatory Preflight Before Heavy Gate

Always run `python preflight.py` immediately after `build_catalog.py` and fix any failure locally before invoking the full `5113`-test suite or independent `30/30` fast gate.
