"""Author's decisions on the open coding calls at the freeze (2 Dec 2026). No price data.
Usage: python code/16_author_calls.py
"""
import csv, pathlib
P = pathlib.Path("data/deals/deals.csv"); NP = pathlib.Path("data/events/news_days_candidates.csv"); LOG = pathlib.Path("data/deals/verification_log.csv")
rows = list(csv.DictReader(open(P, encoding="utf-8"))); cols = list(rows[0].keys()); byid = {r["event_id"]: r for r in rows}; log = []
notes = {
 "E55": "Author 2 Dec 2026: kept circular (new money; the filing ties only Google's purchase to an earlier commitment).",
 "E53": "Author 2 Dec 2026: kept circular; commercial leg via E17 accepted (robustness without it, flag R15_CHECK).",
 "E30": "Author 2 Dec 2026: AMD's $2.5B placement kept as part of the earlier $5B commitment (no new event); robustness: add it as a new event dated 10 Nov 2026.",
}
for eid, n in notes.items():
    byid[eid]["coder_notes"] += " | " + n; log.append([eid, "author_confirmed", "", n.split(": ", 1)[1][:60]])
w = csv.DictWriter(open(P, "w", newline="", encoding="utf-8"), fieldnames=cols); w.writeheader(); w.writerows(rows)
nr = list(csv.DictReader(open(NP, encoding="utf-8"))); nc = list(nr[0].keys())
for r in nr:
    if r["candidate_id"] == "X15":
        r["reason"] = r["reason"].replace("Borderline: for author confirmation", "Confirmed by the author 2 Dec 2026"); log.append(["X15", "author_confirmed", "", "exclude"])
    if r["candidate_id"] == "X18":
        r["reason"] = r["reason"].replace("for author confirmation", "kept, confirmed by the author 2 Dec 2026"); log.append(["X18", "author_confirmed", "", "include"])
    if r["candidate_id"] == "X19":
        r["reason"] += "; same borderline as X18, kept on subject by the author 2 Dec 2026 (dropped by the earnings rule)"; log.append(["X19", "author_confirmed", "", "include (earnings drop)"])
w = csv.DictWriter(open(NP, "w", newline="", encoding="utf-8"), fieldnames=nc); w.writeheader(); w.writerows(nr)
with open(LOG, "a", newline="", encoding="utf-8") as f:
    lw = csv.writer(f)
    for x in log: lw.writerow(["2026-12-02", "author_calls"] + x)
print(len(log), "confirmations logged")
