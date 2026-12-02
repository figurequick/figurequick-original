#!/usr/bin/env python3
"""One-time seed for the FigureQuick Outreach & Client CRM (Nov 30, 2026).
Creates the Google Sheet (3 tabs, exact headers), seeds Tab 1 with Wave 1 (10)
+ Batches 7-8 (44 not_sent with emails) and Tab 3 with the 125 already-sent
suppression rows, and writes the local CSV mirror + suppression.csv.
Run: python3 outreach/seed_crm_2026-11-30.py
"""
import csv, json, re, subprocess, sys, urllib.parse, urllib.request

CLI = "/opt/hatch/bin/hatch_gws_cli"
BASE = "/home/hatch/workspace"
HIDDEN = f"{BASE}/goals/feepilot-calcvault-site-launch/hidden_files"
OUTREACH = f"{BASE}/feepilot-calcvault/outreach"

TAB1 = ["Prospect_ID","Date_Added","Niche","Calc_Key","Contact_First_Name","Contact_Full_Name","Company_Brand","Email","Email_Verified_Source","Website_URL","Brand_Hex","Brand_Hex_Source","Brand_Hex_Verified","CMS_Platform","Gap_Intel_Note","Preview_URL","Preview_HTTP_200","Preview_Visual_Verified","Status","Touch_1_Date","Touch_2_Date","Touch_3_Date","Last_Reply_Date","Reply_Sentiment","Gmail_Thread_Link","Next_Action","Next_Action_Date","Notes"]
TAB2 = ["Customer_ID","Conversion_Date","Contact_Full_Name","Company_Brand","Email","Website_URL","Plan_Tier","Billing_Interval","Amount_USD","MRR_Equivalent","Stripe_Customer_ID","Stripe_Sub_ID","License_Key_Last4","Calculators_Requested","Brand_Hex","CMS_Platform","Onboarding_Email_Sent_Date","Embed_Live_URL","Day3_Checkin_Date","Receipt_Portal_Confirmed","Acquisition_Source","Gmail_Thread_Link","Notes"]
TAB3 = ["Email","Domain","Company_Brand","Reason (Unsubscribed / Bounced / No-Pitch / Already-Contacted)","Date_Added","Source"]

WAVE2_EMAILS = {
 "rstout@texasmortgageconsultants.com","joel@championsmortgageteam.com",
 "dperez@directpartnermortgage.com","mmoody@directionshomeloan.com",
 "craig@azmortgagebroker.com","tarnaiz@arnaizmortgage.com","didier@ddamortgage.com",
 "clint@highlakeslending.com","dave@stephenslending.com","pauline@indmortgage.com",
 "brock@imbrokers.net","adriana@clearkc.com","trish@plantedlocallending.com",
 "linda@independentmortgageiowa.com","kim@kptmortgage.com",
}

def cli(*args):
    r = subprocess.run([CLI, "sheets", *args], capture_output=True, text=True)
    if r.returncode != 0:
        print("CLI FAILED:", args, "\n", r.stdout, r.stderr); sys.exit(1)
    return json.loads(r.stdout) if r.stdout.strip().startswith("{") else r.stdout

def http_status(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=20) as resp: return resp.status
    except Exception as e:
        return f"ERR {e}"

def norm_site(w):
    w = (w or "").strip()
    if not w: return ""
    if not w.startswith("http"): w = "https://" + w
    return w.rstrip("/")

def first_name(full):
    full = (full or "").strip()
    if not full or full.lower().startswith("(contact") or "@" in full: return "there"
    return full.split()[0]

def main():
    # ---- load sources ----
    w1 = list(csv.DictReader(open(f"{BASE}/your_files/outreach-prospects-verified-2026-11-29.csv", newline='', encoding='utf-8-sig')))
    b78 = []
    for f in ("outreach-targets-batch7.csv", "outreach-targets-batch8.csv"):
        b78 += list(csv.DictReader(open(f"{HIDDEN}/{f}", newline='', encoding='utf-8-sig')))
    from collections import Counter
    print("batch7/8 status counts:", Counter(r.get("status","") for r in b78))
    tracker = list(csv.DictReader(open(f"{HIDDEN}/outreach-tracker.csv", newline='', encoding='utf-8-sig')))
    sent = [r for r in tracker if r.get("status") == "sent"]

    # ---- build Tab 1 rows ----
    rows1 = []
    for i, r in enumerate(w1, 1):
        name = r["Prospect_Name"].strip()
        email = r["Contact_Email"].strip()
        held = email.lower() == "matt@foresthillsmortgage.com"
        src_m = re.search(r"Email verified on (\S+)", r.get("Notes",""))
        rows1.append([
            f"W1-{i:03d}", "2026-11-30", r["Niche"].strip(), r["Calc_Key"].strip(),
            first_name(name) if not name.startswith(("SBA", "Adelante", "The FIRE", "FatFIRE", "Gut Check")) else "there",
            name if not name.startswith(("SBA", "Adelante", "The FIRE", "FatFIRE", "Gut Check")) else "",
            name, email,
            src_m.group(1) if src_m else "",
            norm_site(r["Website"]), "", "", "FALSE", "", "",
            r["Preview_URL"].strip(), "", "",
            "held_already_contacted" if held else "staged_verified",
            "", "", "", "", "", "", "Verify Brand_Hex + CMS + Playwright preview", "",
            ("HELD — already emailed Fri Nov 20, 2026 (Gmail Sent 1a1f9efc273bbf9a). " if held else "") + r.get("Notes","").strip(),
        ])
    n_b78 = 0
    for r in b78:
        email = (r.get("email") or "").strip()
        if r.get("status") != "not_sent" or not email: continue
        n_b78 += 1
        company = (r.get("company") or "").strip()
        contact = (r.get("contact_name") or "").strip()
        site = norm_site(r.get("website") or "")
        url = "https://figurequick.com/white-label.html?brand=" + urllib.parse.quote(company) + "&calc=mortgage"
        rows1.append([
            f"B78-{n_b78:03d}", "2026-11-30", "Mortgage Brokers", "mortgage",
            first_name(contact), "" if first_name(contact) == "there" else contact,
            company, email,
            f"{(r.get('confidence') or '').strip()} ({site})" if site else (r.get("confidence") or "").strip(),
            site, "", "", "FALSE", "", "",
            url, "", "",
            "not_sent", "", "", "", "", "", "",
            "Verify Brand_Hex + CMS + Playwright preview", "",
            ("Wave 2 top 15. " if email.lower() in WAVE2_EMAILS else "") + f"Location: {(r.get('location') or '').strip()}; confidence: {(r.get('confidence') or '').strip()}",
        ])
    print(f"Tab1 rows: Wave1={len(w1)} Batches7-8={n_b78} total={len(rows1)}")

    # ---- build Tab 3 suppression rows (dedupe by email) ----
    seen, rows3 = set(), []
    for r in sent:
        email = (r.get("contact_email") or "").strip().lower()
        if not email or email in seen: continue
        seen.add(email)
        dom = email.split("@")[-1]
        rows3.append([email, dom, (r.get("company") or "").strip(), "Already-Contacted",
                      (r.get("date_sent") or "").strip(), "master outreach-tracker.csv (sent)"])
    print(f"Tab3 suppression rows: {len(rows3)} unique sent emails")

    # ---- assert no pipeline/suppression email overlap (except Matt, held) ----
    pipe_emails = {row[7].lower() for row in rows1}
    overlap = (set(seen) & pipe_emails) - {"matt@foresthillsmortgage.com"}
    print("pipeline∩suppression overlap (excl. Matt):", overlap or "none")
    assert not overlap, f"overlap: {overlap}"

    # ---- HTTP-check every preview URL ----
    for row in rows1:
        row[16] = http_status(row[15])
    ok = sum(1 for row in rows1 if row[16] == 200)
    print(f"preview HTTP: {ok}/{len(rows1)} return 200")
    for row in rows1:
        if row[16] != 200: print("  NON-200:", row[7], row[15], row[16])

    # ---- create spreadsheet ----
    created = cli("spreadsheets", "create", "--json", json.dumps({"properties": {"title": "FigureQuick Outreach & Client CRM"}}))
    sid = created["spreadsheetId"]
    url = created.get("spreadsheetUrl", f"https://docs.google.com/spreadsheets/d/{sid}/edit")
    print("spreadsheet:", sid, url)
    sheet1_id = created["sheets"][0]["properties"]["sheetId"]
    cli("spreadsheets", "batchUpdate", "--params", json.dumps({"spreadsheetId": sid}), "--json", json.dumps({"requests": [
        {"updateSheetProperties": {"properties": {"sheetId": sheet1_id, "title": "1_Prospects_Pipeline"}, "fields": "title"}},
        {"addSheet": {"properties": {"title": "2_Converted_Customers"}}},
        {"addSheet": {"properties": {"title": "3_Suppression_OptOut"}}},
    ]}))
    # headers
    for tab, hdr in (("1_Prospects_Pipeline", TAB1), ("2_Converted_Customers", TAB2), ("3_Suppression_OptOut", TAB3)):
        ncols = len(hdr)
        end = chr(64 + ncols) if ncols <= 26 else "A" + chr(64 + ncols - 26)
        cli("spreadsheets", "values", "update", "--params", json.dumps({"spreadsheetId": sid, "range": f"{tab}!A1:{end}1", "valueInputOption": "RAW"}), "--json", json.dumps({"values": [hdr]}))
    # seed rows
    cli("spreadsheets", "values", "append", "--params", json.dumps({"spreadsheetId": sid, "range": "1_Prospects_Pipeline!A:AB", "valueInputOption": "RAW"}), "--json", json.dumps({"values": rows1}))
    cli("spreadsheets", "values", "append", "--params", json.dumps({"spreadsheetId": sid, "range": "3_Suppression_OptOut!A:F", "valueInputOption": "RAW"}), "--json", json.dumps({"values": rows3}))
    print("seeded Tab1:", len(rows1), "rows; Tab3:", len(rows3), "rows; Tab2: headers only")

    # ---- local mirror: backup old tracker, write new 28-col CSV ----
    import shutil, os
    old = f"{OUTREACH}/prospect-tracker.csv"
    if os.path.exists(old):
        shutil.copy2(old, f"{OUTREACH}/prospect-tracker-2026-11-29-backup.csv")
        print("backed up old prospect-tracker.csv")
    with open(old, "w", newline='', encoding='utf-8') as f:
        w = csv.writer(f); w.writerow(TAB1); w.writerows(rows1)
    with open(f"{OUTREACH}/suppression.csv", "w", newline='', encoding='utf-8') as f:
        w = csv.writer(f); w.writerow(TAB3); w.writerows(rows3)
    print("local mirror written:", old, f"({len(rows1)} rows); suppression.csv ({len(rows3)} rows)")
    print("SHEET_URL:", url)
    print("SHEET_ID:", sid)

if __name__ == "__main__":
    main()
