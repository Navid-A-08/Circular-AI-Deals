import json, pandas as pd, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
S = "../../"  # run from paper/source/
r = json.load(open(S + "results/results.json")); d = pd.read_csv(S + "data/deals/deals.csv"); m = pd.read_csv(S + "results/h1_main_sample.csv")
h3 = pd.read_csv(S + "results/h3_firms.csv").dropna()
plt.rcParams.update({"font.family": "serif", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
# Figure 1: deals by half-year and class
d["half"] = d.first_report_date.str[:4] + np.where(d.first_report_date.str[5:7].astype(int) <= 6, " H1", " H2")
ct = pd.crosstab(d.half, d["class"]).reindex(columns=["circular", "control", "ambiguous", "excluded"], fill_value=0)
fig, ax = plt.subplots(figsize=(6, 2.6)); bottom = np.zeros(len(ct))
for c, col in zip(ct.columns, ["#b2182b", "#2166ac", "#bdbdbd", "#f0f0f0"]):
    ax.bar(ct.index, ct[c], bottom=bottom, color=col, edgecolor="#555", linewidth=.4, label=c); bottom += ct[c].values
ax.axvline(list(ct.index).index("2025 H2") - .5, color="k", ls=":", lw=.8); ax.text(list(ct.index).index("2025 H2") - .55, bottom.max() * .55, "8 Oct 2025", fontsize=7, ha="right")
ax.set_ylabel("Deals (first report)"); ax.legend(frameon=False, ncol=4, fontsize=7, loc="lower center", bbox_to_anchor=(.5, 1.0)); plt.xticks(rotation=0, fontsize=7)
plt.tight_layout(); plt.savefig("fig_deals.pdf"); plt.close()
# Figure 2: CARs by class, before and after 8 Oct 2025
fig, axs = plt.subplots(1, 2, figsize=(6, 2.8), sharey=True); rng = np.random.default_rng(1)
for ax, p, title in zip(axs, (0, 1), ("Before 8 Oct 2025", "From 8 Oct 2025")):
    for k, (c, col) in enumerate((("circular", "#b2182b"), ("control", "#2166ac"))):
        y = 100 * m[(m.post == p) & (m.cls == c)].car.values; x = k + rng.uniform(-.12, .12, len(y))
        ax.scatter(x, y, s=12, color=col, alpha=.75, lw=0); ax.hlines(y.mean(), k - .25, k + .25, color="k", lw=1.2)
        ax.text(k + .28, y.mean(), f"{y.mean():.1f}", va="center", fontsize=7)
    sub = m[(m.post == p) & (m.cls == "control") & m.ticker.eq("CORZ")]
    if len(sub): ax.scatter(np.ones(len(sub)), 100 * sub.car, s=40, facecolors="none", edgecolors="k", lw=.6)
    ax.axhline(0, color="#999", lw=.5); ax.set_xticks([0, 1]); ax.set_xticklabels([f"circular\n(n={((m.post==p)&(m.cls=='circular')).sum()})", f"control\n(n={((m.post==p)&(m.cls=='control')).sum()})"]); ax.set_title(title, fontsize=9)
axs[0].set_ylabel("CAR[−1, +1], %"); plt.tight_layout(); plt.savefig("fig_cars.pdf"); plt.close()
# Figure 3: H3
fig, ax = plt.subplots(figsize=(4.2, 2.8)); ax.scatter(h3.n_circ, 100 * h3.car, s=14, color="#333")
for _, z in h3.iterrows():
    if z.n_circ >= 4 or z.car < -.3: ax.annotate(z.ticker, (z.n_circ, 100 * z.car), fontsize=6, xytext=(3, 2), textcoords="offset points")
ax.set_xscale("symlog", linthresh=1); ax.set_xlabel("Circular deals up to 30 Sep 2026 (symlog scale)"); ax.set_ylabel("CAR, 7–30 Oct 2026, %"); ax.axhline(0, color="#999", lw=.5)
plt.tight_layout(); plt.savefig("fig_h3.pdf"); plt.close()
# LaTeX numbers and tables
f = lambda x, k=2: f"{100*x:.{k}f}".replace("-", "$-$"); g = lambda c: f"[{f(c[0],1)}, {f(c[1],1)}]"
h1, h2, H3, h4, h5, hm = r["H1"], r["H2"], r["H3"], r["H4"], r["H5"], r["Holm"]
mac = {"Nmain": h1["n"], "Ncirc": h1["n_circ"], "Nctrl": h1["n_ctrl"], "Bone": f(h1["b"]), "Pone": f"{h1['p_perm']:.3f}", "CIone": g(h1["ci_perm"]),
 "CIlo": f(h1["ci_perm"][0], 1), "CIhi": f(h1["ci_perm"][1], 1), "MeanCirc": f(h1["mean_circ"], 1), "MeanCtrl": f(h1["mean_ctrl"], 1),
 "SEcl": f(h1["se_cluster"]), "Pcl": f"{h1['p_cluster']:.3f}", "Mcap": f"{h1['median_mcap_circ_bn']/1000:.1f}", "Dollar": f"{abs(h1['dollar_effect_median_mcap_bn']):.0f}",
 "Btwo": f(h2["interaction"]), "Ptwo": f"{h2['p_wcr']:.3f}", "Bpre": f(h2["b_pre"]), "Bpost": f(h2["b_post"]), "Holmtwo": f"{hm['H2']:.2f}",
 "Bthree": f(H3["b"]), "Pthree": f"{H3['p_perm']:.3f}", "Nthree": H3["n_firms"], "MeanThree": f(H3["mean_car"], 1),
 "Bfour": f(h4["b"]), "Pfour": f"{h4['p_wcr']:.3f}", "Nfour": h4["n_obs"], "Dfour": h4["n_days"],
 "Bfive": f(h5["diff"]), "Pfive": f"{h5['p_perm']:.3f}", "Nfivec": h5["n_circ"], "Nfivek": h5["n_ctrl"],
 "Ndeals": len(d), "Ncircdeals": (d["class"] == "circular").sum(), "Nctrldeals": (d["class"] == "control").sum(),
 "Namb": (d["class"] == "ambiguous").sum(), "Nexcl": (d["class"] == "excluded").sum(),
 "LeakMean": f(r["leak_mean_circ"]["mean"]), "LeakSE": f(r["leak_mean_circ"]["se"]), "Merged": r["sample_notes"]["merged_3day"]}
for c in r["checks_H1"]:
    key = {"Leaks: CAR[-5,-2]": "Leak", "Placebo: day 0 moved 30 trading days earlier": "Plac", "Without buyer prepayment / buyer-funded capex flags": "Prepay",
           "(a) Strict BIS: equity only": "Bis", "Same-day merges only (as firm_events.csv)": "Sameday", "(c) Vendor-financed circular vs control": "Vendor"}.get(c["label"])
    if key: mac["B" + key] = f(c["b"]); mac["P" + key] = f"{c['p_perm']:.3f}"; mac["CI" + key] = g(c["ci_perm"])
mac["BSep"] = f(r["checks_H2"][0]["interaction"]); mac["PSep"] = f"{r['checks_H2'][0]['p_wcr']:.3f}"
with open("numbers.tex", "w") as o:
    for k, v in mac.items(): o.write(f"\\newcommand{{\\{k}}}{{{v}}}\n")
rows = []
for c in r["checks_H1"]:
    lab = c["label"].replace("CAR[-5,-2]", "CAR[$-5$, $-2$]").replace("[0,+5]", "[0, +5]").replace("1st/99th", "1st/99th").replace("&", "\\&").replace("$2.5B", "\\$2.5B").replace("firm_events.csv", "pre-freeze counts")
    rows.append(f"{lab} & {c['n']} ({c['n_circ']}/{c['n_ctrl']}) & {f(c['b'])} & {c['p_perm']:.3f} & {g(c['ci_perm'])} \\\\")
open("tab_checks.tex", "w").write("\n".join(rows) + "\n")
rows = [f"{c['label']} & & {f(c['interaction'])} & {c['p_wcr']:.3f} & \\\\" for c in r["checks_H2"]] + [f"{c['label']} & & {f(c['b'])} & {c['p_wcr']:.3f} & \\\\" for c in r["checks_H4"]]
open("tab_checks2.tex", "w").write("\n".join(rows) + "\n")
# sample table by year and class
ct2 = pd.crosstab(d["class"], d.first_report_date.str[:4]); ct2["Total"] = ct2.sum(1)
lines = [" & ".join(["Class"] + list(ct2.columns)) + " \\\\ \\midrule"] + [" & ".join([i] + [str(x) for x in ct2.loc[i]]) + " \\\\" for i in ["circular", "control", "ambiguous", "excluded"]]
lines.append("\\midrule " + " & ".join(["Total"] + [str(x) for x in ct2.sum(0)]) + " \\\\")
open("tab_sample.tex", "w").write("\n".join(lines) + "\n")
print(mac)
