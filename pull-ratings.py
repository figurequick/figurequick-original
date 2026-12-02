#!/usr/bin/env python3
"""pull-ratings.py — fetch real star-rating aggregates from the live
get-ratings endpoint and write hidden_files/ratings-aggregates.json.

Honest pipeline only (2026-12-01 Semrush remediation):
- Reads the calculator slug list from netlify/functions/catalog.json
  (the same source the get-ratings endpoint validates against).
- Queries the LIVE endpoint https://figurequick.com/.netlify/functions/get-ratings
  with curl (the Python HTTP client hits IncompleteRead through the egress
  proxy; curl is the reliable path for live figurequick.com reads).
- Writes {slug: {"count": N, "average": X | null}} exactly as
  build_catalog.py:_load_ratings() expects. Zeroes are written as zeroes:
  a slug with fewer than 3 ratings contributes NOTHING to the schema
  (the >=3 gate in _load_ratings and in get-ratings itself), so an empty
  aggregate file is the honest result until real visitors rate pages.
- Fails LOUD (exit 1, no file written) on any unreachable endpoint,
  non-200 status, malformed JSON, or out-of-range value. Never seeds,
  never invents, never rounds up.

Run: python3 pull-ratings.py
"""
import argparse
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
CATALOG = os.path.join(ROOT, 'netlify', 'functions', 'catalog.json')
OUT = os.path.join(ROOT, '..', 'goals', 'feepilot-calcvault-site-launch',
                   'hidden_files', 'ratings-aggregates.json')
ENDPOINT = 'https://figurequick.com/.netlify/functions/get-ratings?slug=%s'
CURL_TIMEOUT = 20


def fetch(slug):
    url = ENDPOINT % slug
    last_err = None
    for attempt in (1, 2):
        r = subprocess.run(['curl', '-s', '--max-time', str(CURL_TIMEOUT),
                            '-w', '\n%{http_code}', url],
                           capture_output=True, text=True)
        if r.returncode != 0:
            last_err = 'curl exit %d: %s' % (r.returncode, r.stderr.strip())
            continue
        lines = r.stdout.rstrip('\n').split('\n')
        status = lines[-1].strip()
        body = '\n'.join(lines[:-1])
        if status != '200':
            last_err = 'HTTP %s: %s' % (status, body[:200])
            continue
        try:
            data = json.loads(body)
        except ValueError:
            last_err = 'malformed JSON: %r' % body[:200]
            continue
        return data
    raise SystemExit('pull-ratings: FAILED for %s after 2 attempts (%s)' % (slug, last_err))


def main():
    with open(CATALOG, encoding='utf-8') as fh:
        catalog = json.load(fh)
    slugs = sorted(c['slug'] for c in catalog['calculators'])
    print('pull-ratings: %d slugs from catalog.json' % len(slugs))
    out = {}
    rated = 0
    for slug in slugs:
        data = fetch(slug)
        count = data.get('count')
        avg = data.get('average')
        if not isinstance(count, int) or isinstance(count, bool) or count < 0:
            raise SystemExit('pull-ratings: bad count for %r: %r' % (slug, count))
        if avg is not None and (not isinstance(avg, (int, float)) or isinstance(avg, bool)
                                or not 1 <= avg <= 5):
            raise SystemExit('pull-ratings: bad average for %r: %r' % (slug, avg))
        if count >= 3:
            rated += 1
        out[slug] = {'count': count, 'average': avg}
        print('  %-28s count=%d average=%s' % (slug, count, avg))
    tmp = OUT + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as fh:
        json.dump(out, fh, indent=2, sort_keys=True)
        fh.write('\n')
    os.replace(tmp, OUT)
    print('pull-ratings: wrote %s (%d slugs, %d with 3+ ratings)'
          % (OUT, len(out), rated))
    if rated == 0:
        print('pull-ratings: no slug has real ratings yet — schema stays '
              'without aggregateRating (honest empty result).')


if __name__ == '__main__':
    # --help exits here, before main() — no catalog read, no network
    # calls, no ratings-aggregates.json write.
    _parser = argparse.ArgumentParser(
        description='Fetch real star-rating aggregates from the live '
                    'get-ratings endpoint and write '
                    'hidden_files/ratings-aggregates.json.')
    _parser.parse_args()
    main()
