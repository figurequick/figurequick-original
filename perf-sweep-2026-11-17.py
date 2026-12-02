#!/usr/bin/env python3
"""Full-site performance sweep (2026-11-17).

Fetches every URL in the live sitemap and records timing + weight signals:
TTFB, total time, HTML bytes, img/script/css counts, and whether the page
carries the third-party scripts (GTM / Impact / AdSense). Writes a CSV
sorted by slowest total time, plus a summary. Live site only; no changes.
"""
import concurrent.futures
import csv
import re
import urllib.request
import xml.etree.ElementTree as ET

SITEMAP = '/home/hatch/workspace/feepilot-calcvault/site/sitemap.xml'
OUT = '/home/hatch/workspace/goals/feepilot-calcvault-site-launch/hidden_files/pagespeed-sweep-2026-11-17.csv'

NS = {'s': 'http://www.sitemaps.org/schemas/sitemap/0.9'}
urls = [u.text for u in ET.parse(SITEMAP).getroot().findall('s:url/s:loc', NS)]
print(f'{len(urls)} URLs in sitemap')


def check(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'FigureQuickPerfSweep/1.0'})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            body = r.read()
            html = body.decode('utf-8', 'replace')
            return {
                'url': url,
                'status': r.status,
                'ttfb_ms': '',
                'total_ms': '',
                'html_kb': round(len(body) / 1024, 1),
                'imgs': html.count('<img'),
                'scripts': html.count('<script'),
                'css': html.count('stylesheet'),
                'gtm': 'googletagmanager.com' in html,
                'impact': 'impactcdn.com' in html,
                'adsense': 'adsbygoogle.js' in html,
                'error': '',
            }
    except Exception as e:
        return {'url': url, 'status': '', 'ttfb_ms': '', 'total_ms': '',
                'html_kb': '', 'imgs': '', 'scripts': '', 'css': '',
                'gtm': '', 'impact': '', 'adsense': '', 'error': str(e)[:80]}


# Time with curl per URL for TTFB/total (urllib above doesn't expose timings).
import subprocess


def timed(url):
    out = subprocess.run(
        ['curl', '-s', '-o', '/dev/null', '-w', '%{time_starttransfer} %{time_total} %{http_code}',
         '--max-time', '30', url],
        capture_output=True, text=True)
    parts = out.stdout.split()
    if len(parts) == 3:
        try:
            return int(float(parts[0]) * 1000), int(float(parts[1]) * 1000), parts[2]
        except ValueError:
            return '', '', parts[2]
    return '', '', ''


results = []
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
    for row in ex.map(check, urls):
        ttfb, total, code = timed(row['url'])
        row['ttfb_ms'] = ttfb
        row['total_ms'] = total
        if row['status'] == '':
            row['status'] = code
        results.append(row)
        if len(results) % 50 == 0:
            print(f'{len(results)}/{len(urls)} done')

results.sort(key=lambda r: (r['total_ms'] if isinstance(r['total_ms'], int) else 99999), reverse=True)
with open(OUT, 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=['url', 'status', 'ttfb_ms', 'total_ms', 'html_kb',
                                      'imgs', 'scripts', 'css', 'gtm', 'impact', 'adsense', 'error'])
    w.writeheader()
    w.writerows(results)

totals = [r['total_ms'] for r in results if isinstance(r['total_ms'], int)]
ttfbs = [r['ttfb_ms'] for r in results if isinstance(r['ttfb_ms'], int)]
htmls = [r['html_kb'] for r in results if isinstance(r['html_kb'], (int, float))]
print(f"wrote {OUT} ({len(results)} rows)")
print(f"total_ms: median {sorted(totals)[len(totals)//2]} max {max(totals)} "
      f"pages>2000ms: {sum(1 for t in totals if t > 2000)}")
print(f"ttfb_ms: median {sorted(ttfbs)[len(ttfbs)//2]} max {max(ttfbs)}")
print(f"html_kb: median {sorted(htmls)[len(htmls)//2]} max {max(htmls)}")
print('slowest 10:')
for r in results[:10]:
    print(f"  {r['total_ms']}ms ttfb={r['ttfb_ms']} html={r['html_kb']}kb imgs={r['imgs']} {r['url']}")
print('heaviest 5 by HTML:')
for r in sorted(results, key=lambda r: r['html_kb'] if isinstance(r['html_kb'], (int, float)) else 0, reverse=True)[:5]:
    print(f"  {r['html_kb']}kb {r['url']}")
