"""Robustness inputs, downloaded after the freeze: Kenneth French daily factors (FF5 + momentum)
and shares outstanding from SEC XBRL (dei:EntityCommonStockSharesOutstanding) for the dollar effect.
Output: data/factors/ff5_mom_daily.csv, data/prices/shares_outstanding.csv; log appended to data/prices/download_log.csv
Usage: python code/18_download_factors_shares.py
"""
import csv, io, json, zipfile, time, datetime as dt, urllib.request, pathlib, re
ROOT = pathlib.Path(__file__).resolve().parents[1]
UA = {"User-Agent": "circular-deals-research-script/1.0"}
now = lambda: dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
log = []
def get(url): return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()
base = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/"
def ff(name):
    z = zipfile.ZipFile(io.BytesIO(get(base + name))); txt = z.read(z.namelist()[0]).decode("latin1")
    rows = {}
    hdr = None
    for line in txt.splitlines():
        p = [x.strip() for x in line.split(",")]
        if len(p) > 1 and p[0] == "" : hdr = p[1:]; continue
        if hdr and re.fullmatch(r"\d{8}", p[0] or ""):
            rows[p[0]] = dict(zip(hdr, [float(x) / 100 for x in p[1:]]))
    log.append([now(), name, "ok", len(rows)]); return rows
f5 = ff("F-F_Research_Data_5_Factors_2x3_daily_CSV.zip"); mo = ff("F-F_Momentum_Factor_daily_CSV.zip")
with open(ROOT / "data/factors/ff5_mom_daily.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["date", "mktrf", "smb", "hml", "rmw", "cma", "rf", "mom"])
    for d in sorted(f5):
        if d < "20210101" or d not in mo: continue
        v = f5[d]; w.writerow([f"{d[:4]}-{d[4:6]}-{d[6:]}", v["Mkt-RF"], v["SMB"], v["HML"], v["RMW"], v["CMA"], v["RF"], list(mo[d].values())[0]])
# CIKs as in code/02_earnings_dates.py
src = (ROOT / "code/02_earnings_dates.py").read_text()
m = eval(re.search(r"m = (\{.*?\})", src, re.S).group(1))
out = []
for t, cik in sorted(m.items()):
    try:
        try:
            j = json.loads(get(f"https://data.sec.gov/api/xbrl/companyconcept/CIK{cik}/dei/EntityCommonStockSharesOutstanding.json"))
        except Exception:
            # multi-class filers report dei shares only by class (dimensional facts); fall back to diluted weighted-average shares
            j = json.loads(get(f"https://data.sec.gov/api/xbrl/companyconcept/CIK{cik}/us-gaap/WeightedAverageNumberOfDilutedSharesOutstanding.json"))
            j["units"] = {k: [x for x in v if x.get("form") in ("10-Q", "10-K")] for k, v in j["units"].items()}
        agg = {}; fallback = j.get("taxonomy") == "us-gaap"
        for unit in j["units"].values():
            for x in unit:
                k = (x["end"], x.get("accn", ""))
                # dei: sum share classes reported for the same date and filing; us-gaap fallback: quarter and
                # year-to-date averages share an end date, so take one value, not the sum
                agg[k] = max(agg.get(k, 0), x["val"]) if fallback else agg.get(k, 0) + x["val"]
        best = {}
        for (end, accn), v in agg.items(): best[end] = max(best.get(end, 0), v)
        for end, v in sorted(best.items()): out.append([t, end, v])
        log.append([now(), f"SEC dei {t}", "ok", len(best)])
    except Exception as e:
        log.append([now(), f"SEC dei {t}", f"error: {e}", 0])
    time.sleep(0.2)
with open(ROOT / "data/prices/shares_outstanding.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["ticker", "date", "shares"]); w.writerows(out)
with open(ROOT / "data/prices/download_log.csv", "a", newline="") as f:
    w = csv.writer(f)
    for l in log: w.writerow([l[0], l[1], l[2], l[3], "", ""])
for l in log: print(*l[1:])
