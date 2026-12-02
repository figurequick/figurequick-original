#!/usr/bin/env python3
"""Sweep visible text for words missing from the spellchecker dictionary.

Prints unknown words sorted by total frequency, with up to 3 example files.
A curated allowlist suppresses known-good technical terms, names, units,
currency codes, and common web words.
"""
import os
import re
import sys
from collections import Counter, defaultdict


from spellchecker import SpellChecker

TEXT_DIR = os.path.expanduser("~/workspace/feepilot-calcvault/hidden_files/spellcheck-text")

ALLOW = set("""
figurequick fq netlify stripe brevo gtm ga4 gtag adsense pinterest tiktok whatsapp
instagram linkedin youtube reddit quora xai openai anthropic
api apis url urls uri html css js json xml csv pdf svg png jpg jpeg webp ico
http https www com org net io dev app co uk us usa uk eu
seo sem ppc cta ctas faq faqs roi roas cac ltv apr apy emi pmi fha va usda
401k ira roth hsa fsa 529 sep simple keogh tsp
bah gi pcs bah cola oasdi ssi ssdi medicare medicaid
irs ssa fafsa studentaid ed.gov
gfr bmi bmr tdee rmr ree vo2max hr hrv macros kcal kj
gpa sat act gre gmat lsat mcat
gmat cfa cfp cpa cia cma ea cfp
sql nosql crud rest graphql oauth jwt ssl tls dns cdn cname txt mx spf dkim dmarc
utm utm_source utm_medium utm_campaign gclid fbclid
wp wordpress squarespace webflow wix shopify woocommerce etsy ebay amazon
paypal venmo zelle cashapp plaid quickbooks xero freshbooks wave
visa mastercard amex discover diners jcb unionpay
kwh kw mw gw wh mwh btu therm ccf gallon gallons litre liter liters
sqft sq ft mph kph knots knots
usd eur gbp jpy aud cad chf cny inr zar brl mxn krw sgd hkd nzd sek nok dkk pln
btc eth usdt usdc sol ada xrp doge ltc
aarp aaa aarp
llc scorp ccorp scorporation dba ein itin ssn
w2 w-2 1099 1099-nec 1099-misc 1099-k 1099-r 1099-div 1099-int 1099-b
k1 schedule c schedule d schedule e
ftm fha
sde ebitda ebit caprate noi gross net
mifflin st jeor harris benedict katch mcardle
devine robinson miller hamwi
aci nrc astm aisc asce
fifo lifo wacc irr npv payback breakeven
cagr ytd mtd qoq yoy
html5 css3 es6
iphone android ios macos windows linux
gmail outlook yahoo icloud protonmail
xlsx docx pptx
sba sba.gov sba loan ppp eidl
fannie freddie ginnie
escrow title deed lien foreclosure shortsale
amortization amortization
refi refinance heloc home equity
condo townhouse duplex triplex
piti hoa hoa dues
underwriting underwriter
actuarial annuity annuitant beneficiary
vested vesting cliff graded
custodial custodial
utma ugma
kiddie tax amt niit pease
qbi deduction 199a 199
depletion depreciation amortisation
accrual cash basis
fob cif ddp ddu incoterms
sku upc ean asin isbn issn doi
moq oem odm
dropshipping dropship
affiliate affiliates
webhook webhooks
sdk sdks
ui ux a11y i18n l10n
cta ctas
tld ssl
whois
gdpr ccpa cpra hipaa ferpa coppa
ada wcag
aria
json-ld schema.org
og twitter card
utm
sitemap robots txt
canonical hreflang
lcp cls inp fcp ttfb
webp avif
pwa spa ssr csr
cms crm erp pos
saas paas iaas
b2b b2c b2b2c dtc
sme smb
kpi kpis okr okrs
mrr arr arpu churn cac
ltv cac
freemium
upsell crosssell
dunning
chargeback chargebacks
pci dss
soc2 iso
""".split())

# add single letters, numbers handled separately
ALLOW |= set("abcdefghijklmnopqrstuvwxyz")

spell = SpellChecker()
word_re = re.compile(r"[A-Za-z][A-Za-z'’-]*[A-Za-z]|[A-Za-z]")
counts = Counter()
examples = defaultdict(list)

for root, dirs, files in os.walk(TEXT_DIR):
    for f in files:
        if not f.endswith(".txt"):
            continue
        path = os.path.join(root, f)
        with open(path, encoding="utf-8", errors="replace") as fh:
            text = fh.read()
        words = word_re.findall(text)
        for w in words:
            lw = w.lower().strip("’'")
            if len(lw) < 2 or lw.isdigit():
                continue
            if lw in ALLOW:
                continue
            counts[lw] += 1
            if len(examples[lw]) < 3:
                examples[lw].append(f)

unknown = spell.unknown(counts.keys())
print(f"total distinct unknown words: {len(unknown)}")
for w in sorted(unknown, key=lambda x: -counts[x]):
    print(f"{counts[w]:5d}  {w:28s} {', '.join(examples[w])}")
