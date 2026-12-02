"""Search SEC EDGAR full-text search for filings that mention a deal.

Usage: python code/01_edgar_search.py queries.tsv out.csv
queries.tsv: id <TAB> query <TAB> start YYYY-MM-DD <TAB> end YYYY-MM-DD <TAB> forms (e.g. 8-K,6-K,10-Q)
Output: one row per hit: id, file_date, form, entity, url. Used only to date deals (no prices).
"""
import csv, json, sys, time, urllib.parse, urllib.request
UA = {"User-Agent": "Navid Abdollahzadeh research (academic) navid.research@proton.me"}
def search(q, start, end, forms):
    url = ("https://efts.sec.gov/LATEST/search-index?" + urllib.parse.urlencode(
        {"q": q, "dateRange": "custom", "startdt": start, "enddt": end, "forms": forms}))
    return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40))
rows = []
for line in open(sys.argv[1]):
    if not line.strip() or line.startswith("#"): continue
    qid, q, s, e, f = line.rstrip("\n").split("\t")
    try:
        hits = search(q, s, e, f)["hits"]["hits"]
    except Exception as ex:
        print(qid, "ERROR", ex); continue
    for h in hits[:15]:
        src = h["_source"]; adsh = h["_id"].split(":")[0]; cik = src["ciks"][0]
        rows.append([qid, src.get("file_date"), src.get("form"), src.get("display_names", [""])[0],
                     f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{adsh.replace('-','')}/{h['_id'].split(':')[1]}"])
    time.sleep(0.25)
w = csv.writer(open(sys.argv[2], "w", newline="")); w.writerow(["id","file_date","form","entity","url"]); w.writerows(rows)
print(len(rows), "hits")
