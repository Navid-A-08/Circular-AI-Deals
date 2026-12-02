"""Earnings release dates and times from SEC EDGAR (8-K Item 2.02; 6-K for foreign filers).

Used only for the exclusion rule in Section 5 of the preregistration (no prices).
Tickers are looked up in SEC's company_tickers.json. Covers filings from 1 Jan 2022.
Foreign private issuers (e.g. Nokia, Nebius if 6-K) file results on Form 6-K, which has no
item codes; those are listed separately and checked by hand.

Output: data/events/earnings_8k.csv, data/events/earnings_6k_candidates.csv
"""
import csv, json, os, sys, time, urllib.request
from pathlib import Path
UA = {"User-Agent": os.environ.get("SEC_USER_AGENT", "circular-deals-research-script/1.0")}
ROOT = Path(__file__).resolve().parents[1]
TICKERS = sys.argv[1:] or ["MSFT","AMZN","GOOGL","NVDA","AMD","AVGO","ORCL","META","INTC","CRWV",
    "NBIS","IREN","NOK","SNPS","LITE","COHR","MRVL","GLW","CIFR","APLD","WULF","CORZ","DELL","HPE","SMCI","QCOM","AKAM","HUT","SPCX","MU"]

def get(url):
    return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60))

def main():
    # www.sec.gov/files/company_tickers.json refuses scripted clients; CIKs are fixed here and
    # each one is checked against the company name EDGAR returns (printed below).
    m = {"MSFT":"0000789019","AMZN":"0001018724","GOOGL":"0001652044","NVDA":"0001045810","AMD":"0000002488",
         "AVGO":"0001730168","ORCL":"0001341439","META":"0001326801","INTC":"0000050863","CRWV":"0001769628",
         "NBIS":"0001513845","IREN":"0001878848","NOK":"0000924613","SNPS":"0000883241","LITE":"0001633978",
         "COHR":"0000820318","MRVL":"0001835632","GLW":"0000024741","CIFR":"0001819989","APLD":"0001144879",
         "WULF":"0001083301",
         "CORZ":"0001839341","DELL":"0001571996","HPE":"0001645590","SMCI":"0001375365",
         "QCOM":"0000804328","AKAM":"0001086222","HUT":"0001964789","SPCX":"0001181412","MU":"0000723125"}
    rows8, rows6 = [], []
    for tk in TICKERS:
        cik = m.get(tk)
        if not cik:
            print("no CIK", tk); continue
        sub = get(f"https://data.sec.gov/submissions/CIK{cik}.json")
        print(tk, cik, sub.get("name"), sub.get("tickers"))
        blocks = [sub["filings"]["recent"]]
        for extra in sub["filings"].get("files", []):
            blocks.append(get("https://data.sec.gov/submissions/" + extra["name"]))
        for r in blocks:
            for form, fdate, acc, items, accno in zip(r["form"], r["filingDate"], r["acceptanceDateTime"], r["items"], r["accessionNumber"]):
                if fdate < "2022-01-01": continue
                if form == "8-K" and "2.02" in items: rows8.append([tk, fdate, acc, accno, items])
                if form == "6-K": rows6.append([tk, fdate, acc, accno])
        time.sleep(0.3)
    (ROOT/"data"/"events").mkdir(parents=True, exist_ok=True)
    with open(ROOT/"data"/"events"/"earnings_8k.csv","w",newline="") as f:
        w=csv.writer(f); w.writerow(["ticker","filing_date","acceptance_utc","accession_number","items"]); w.writerows(sorted(set(map(tuple,rows8))))
    with open(ROOT/"data"/"events"/"earnings_6k_candidates.csv","w",newline="") as f:
        w=csv.writer(f); w.writerow(["ticker","filing_date","acceptance_utc","accession_number"]); w.writerows(sorted(set(map(tuple,rows6))))
    from collections import Counter
    print("8-K 2.02:", Counter(r[0] for r in rows8)); print("6-K:", Counter(r[0] for r in rows6))

if __name__ == "__main__": main()
