#!/usr/bin/env python3
"""Mirror the Wave-1 CRM integration (update_wave1_crm.py) to the Google Sheet.
Writes 3 ranges on 1_Prospects_Pipeline, then reads them back to verify.
Sheet ID 1vM-Ik3RCKeu_TquOaLjKBhhqipHbNMrLrzWaitGxDZA. Rows 2-11 = W1-001..W1-010.
"""
import csv, json, subprocess, sys

SID = "1vM-Ik3RCKeu_TquOaLjKBhhqipHbNMrLrzWaitGxDZA"
TAB = "1_Prospects_Pipeline"
CSV = "/home/hatch/workspace/feepilot-calcvault/outreach/prospect-tracker.csv"
CLI = "/opt/hatch/bin/hatch_gws_cli"

def cli(*args):
    r = subprocess.run([CLI, *args], capture_output=True, text=True, timeout=120)
    if r.returncode != 0:
        print("CLI FAILED:", " ".join(args), "\n", r.stdout[-2000:], r.stderr[-2000:])
        sys.exit(1)
    return r.stdout

def update(range_, values):
    out = cli("sheets", "spreadsheets", "values", "update", "--params",
              json.dumps({"spreadsheetId": SID, "range": f"{TAB}!{range_}", "valueInputOption": "RAW"}),
              "--json", json.dumps({"values": values}))
    print(f"update {range_}: {out.strip()[:200]}")

def main():
    rows = list(csv.DictReader(open(CSV, encoding="utf-8")))[:10]
    assert [r["Prospect_ID"] for r in rows] == [f"W1-{i:03d}" for i in range(1, 11)]
    # K-R for the 9 passers (rows 3-11)
    kr = [[r["Brand_Hex"], r["Brand_Hex_Source"], r["Brand_Hex_Verified"], r["CMS_Platform"],
           r["Gap_Intel_Note"], r["Preview_URL"], r["Preview_HTTP_200"], r["Preview_Visual_Verified"]]
          for r in rows[1:]]
    update("K3:R11", kr)
    # Z Next_Action rows 2-11
    update("Z2:Z11", [[r["Next_Action"]] for r in rows])
    # AB Notes rows 2-11
    update("AB2:AB11", [[r["Notes"]] for r in rows])
    # read-back verification
    back = cli("sheets", "+read", "--spreadsheet", SID, "--range", f"{TAB}!K2:R11", "--format", "csv")
    print("--- read-back K2:R11 (csv):")
    print(back)
    back2 = cli("sheets", "+read", "--spreadsheet", SID, "--range", f"{TAB}!S2:S11", "--format", "csv")
    print("--- read-back S2:S11 (Status, must be unchanged):")
    print(back2)

if __name__ == "__main__":
    main()
