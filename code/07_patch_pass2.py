"""Pass-2 corrections after re-reading preregistration Section 3 (2 Nov 2026). No price data used.

- Section 3: a deal is circular only if the financing leg is reported within 24 months of the
  commercial leg. E43 (Google-SpaceX, stake from 2015) is therefore a control deal.
- Section 3, robustness (b) uses all deals with no size threshold, so deals that fail only the size
  test stay in their class with flag R3_SIZE_UNDISCLOSED instead of class 'excluded' (K05).
- Confound flags for Nebius share/convertible offerings announced the day after an event.
Usage: python code/07_patch_pass2.py
"""
import csv, pathlib
P = pathlib.Path("data/deals/deals.csv"); LOG = pathlib.Path("data/deals/verification_log.csv")
rows = list(csv.DictReader(open(P, encoding="utf-8"))); cols = list(rows[0]); byid = {r["event_id"]: r for r in rows}
log = []
def setf(eid, **kw):
    r = byid[eid]
    for k, v in kw.items():
        if k == "add_flags":
            fl = [f for f in r["flags"].split(";") if f]
            fl += [f for f in v if f not in fl]; k, v = "flags", ";".join(fl)
        if r[k] != v: log.append([eid, k, r[k], v]); r[k] = v

setf("E43", **{"class": "control"}, financing_leg="none within 24 months (Google's SpaceX stake dates from 2015)",
     financing_direction="", flags="OLD_STAKE;BUYER_INVESTS_IN_SUPPLIER",
     coder_notes="Section 3 counts a financing leg only if reported within 24 months of the commercial leg; Google's 2015 SpaceX stake is older, so this is a control deal (event id kept for the audit trail). SpaceX was not yet listed on the event date, so only the GOOGL firm-event exists. Robustness: drop.")
setf("K05", **{"class": "control"}, flags="R3_SIZE_UNDISCLOSED",
     coder_notes="50,000 MI450 GPUs from Q3 2026. No dollar value disclosed or reported: fails the $1B size test, so it is outside the main sample but enters robustness (b) (no size threshold).")
setf("K01", add_flags=["CONFOUND_EQUITY_OFFERING"],
     coder_notes=byid["K01"]["coder_notes"] + " Nebius announced a share and convertible offering on 10 Sep 2025 (day +1).")
setf("K14", add_flags=["CONFOUND_CONVERTIBLE_OFFERING"],
     coder_notes=(byid["K14"]["coder_notes"] + " " if byid["K14"]["coder_notes"] else "") + "Nebius launched a $3.75B convertible offering on 17 Mar 2026 (day +1).")

w = csv.DictWriter(open(P, "w", newline="", encoding="utf-8"), fieldnames=cols); w.writeheader(); w.writerows(rows)
with open(LOG, "a", newline="", encoding="utf-8") as f:
    lw = csv.writer(f); [lw.writerow(["2026-11-02", "patch_pass2"] + x) for x in log]
print(len(log), "changes logged")
