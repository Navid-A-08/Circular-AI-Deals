"""Download daily prices from the Yahoo Finance chart API (preregistration Section 2), after the data freeze.
Saves data/prices/<TICKER>.csv (date, close, adjclose, volume) and logs every request with a UTC timestamp
in data/prices/download_log.csv. Raw data are not redistributed; this script reproduces them.
Usage: python code/17_download_prices.py
"""
import csv, json, time, datetime as dt, urllib.request, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]; OUT = ROOT / "data/prices"; OUT.mkdir(exist_ok=True)
UA = {"User-Agent": "circular-deals-research-script/1.0"}
tk = set()
for r in csv.DictReader(open(ROOT / "data/deals/deals.csv", encoding="utf-8")):
    for t in (r["supplier_ticker"] + ";" + r["buyer_ticker"]).split(";"):
        t = t.strip()
        if t and "?" not in t and "(" not in t and not t.endswith(".KS"): tk.add(t)
tk |= {"NVDA", "AMD", "AVGO", "INTC", "ORCL", "CRWV", "NBIS", "MSFT", "GOOGL", "AMZN", "QQQ", "SMH"}
p1 = int(dt.datetime(2022, 1, 1, tzinfo=dt.timezone.utc).timestamp()); p2 = int(dt.datetime(2026, 12, 2, tzinfo=dt.timezone.utc).timestamp())
log = []
for t in sorted(tk):
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{t}?period1={p1}&period2={p2}&interval=1d&events=div%2Csplit&includeAdjustedClose=true"
    ts = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    try:
        j = json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60))["chart"]["result"][0]
        q = j["indicators"]["quote"][0]; adj = j["indicators"]["adjclose"][0]["adjclose"]
        tz = dt.timezone(dt.timedelta(seconds=j["meta"]["gmtoffset"]))
        rows = []
        for i, s in enumerate(j["timestamp"]):
            if q["close"][i] is None or adj[i] is None: continue
            rows.append([dt.datetime.fromtimestamp(s, tz).date().isoformat(), q["close"][i], adj[i], q["volume"][i]])
        with open(OUT / f"{t}.csv", "w", newline="") as f:
            w = csv.writer(f); w.writerow(["date", "close", "adjclose", "volume"]); w.writerows(rows)
        log.append([ts, t, "ok", len(rows), rows[0][0] if rows else "", rows[-1][0] if rows else ""])
    except Exception as e:
        log.append([ts, t, f"error: {e}", 0, "", ""])
    time.sleep(0.5)
with open(OUT / "download_log.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["utc_time", "ticker", "status", "rows", "first_date", "last_date"]); w.writerows(log)
for l in log: print(*l[1:])
