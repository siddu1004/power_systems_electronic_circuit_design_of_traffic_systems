"""python3 summarise.py RUN_DIR OUT_DIR : joins the CSV files of run_two_way_sitra.m (s_*.csv) and run_resco.m (r_*.csv), prints tables, draws figures."""
import glob, json, os, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, numpy as np, pandas as pd
I, O = sys.argv[1:3]; os.makedirs(O, exist_ok=True); plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False})
COL = {"Fixed": "#9aa0a6", "Webster": "#9aa0a6", "SumoActuated": "#2a78d6", "Actuated": "#2a78d6", "MaxPressure": "#4a3aa7", "ICTM": "#eb6834", "ICTMcity": "#1baf7a"}
NM = {"Fixed": "Fixed (map's own)", "Webster": "Webster (fixed)", "SumoActuated": "Actuated (SUMO)", "ICTM": "ICTM-Tetris", "ICTMcity": "ICTM-Tetris, planned greens"}


def bars(ax, T, E, C, w=.16):
    for j, c in enumerate(C): ax.bar(np.arange(len(T)) + (j - (len(C) - 1) / 2) * w, T[c], w * .88, yerr=E[c], color=COL[c], label=NM.get(c, c), error_kw=dict(lw=.8, ecolor="#444"))
    ax.set_xticks(range(len(T)), [str(k).replace("_", " ") for k in T.index]); ax.grid(axis="y", lw=.5, alpha=.4); ax.set_axisbelow(True)


pd.set_option("display.width", 200); s = pd.concat(map(pd.read_csv, sorted(glob.glob(f"{I}/s_*.csv")))); C = ["Webster", "Actuated", "MaxPressure", "ICTM", "ICTMcity"]; K = ["low", "medium", "high", "more_turns", "fewer_turns", "surge_SW"]
print("two-way SITRA runs", len(s), "balance error", s.queue_balance_error.max(), "conflicts", s.conflicts.max()); s.to_csv(f"{O}/two_way_sitra_runs.csv", index=False)
fig, ax = plt.subplots(2, 1, figsize=(9.5, 7.2), sharex=True, sharey=True)
for a, p, t in zip(ax, "AB", ("Plan A: one road at a time", "Plan B: opposite roads together")):
    g = s[s.plan == p].groupby(["case", "controller"]).delay_s; T, E = g.mean().unstack().loc[K, C], g.std().unstack().loc[K, C]; bars(a, T, E, C); a.set_title(t, loc="left", fontsize=11); a.set_ylabel("Mean delay (s)")
    print(f"\nPlan {p}: mean delay (s)\n", T.round(1), "\nmean", T.mean().round(1).to_dict(), "\nlongest wait of any vehicle", s[s.plan == p].groupby("controller").longest_wait_s.max().to_dict())
    pv = s[s.plan == p].pivot_table(index=["case", "seed"], columns="controller", values="delay_s"); print("runs in which ICTM-Tetris is lower than", {c: f"{int((pv.ICTM < pv[c]).sum())}/{len(pv)}" for c in C if c != "ICTM"})
ax[0].legend(ncol=3, frameon=False, fontsize=9.5, loc="upper left"); fig.tight_layout(); fig.savefig(f"{O}/two_way_sitra.png", dpi=200)
F = sorted(glob.glob(f"{I}/r_*.csv"))
if F:
    r = pd.concat(map(pd.read_csv, F)); r.to_csv(f"{O}/resco_runs.csv", index=False); C = ["Fixed", "SumoActuated", "MaxPressure", "ICTM", "ICTMcity"]; K = [m for m in ("cologne1", "cologne3", "cologne8", "ingolstadt1", "ingolstadt7", "ingolstadt21", "grid4x4", "arterial4x4") if m in set(r.map)] if False else [m for m in ("cologne1", "cologne3", "cologne8", "ingolstadt1", "ingolstadt7", "ingolstadt21", "grid4x4", "arterial4x4") if m in set(r["map"])]
    g = r.groupby(["map", "controller"]).delay_s; T, E = g.mean().unstack().loc[K, C], g.std().unstack().loc[K, C]; print("\nRESCO runs", len(r), "balance", r.queue_balance_error.max(), "conflicts", r.groupby("map").conflicts.max().to_dict(), "\n", T.round(1), "\nseeds\n", g.count().unstack().loc[K, C])
    old = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../Results/BlockTetris/resco/results.json")))["table"]; print("stored (Python, version 13)\n", pd.DataFrame({m: {c: old[m][c]["mean"] for c in ("SUMO-static", "Actuated", "MaxPressure", "ICTM-Tetris")} for m in K}).T.round(1))
    M = g.median().unstack().loc[K, C]; print("median\n", M.round(1)); B = M[C[:3]].min(axis=1)
    for c in ("ICTM", "ICTMcity"): print(c, "median against the best of the three others (%):", ((M[c] / B - 1) * 100).round(0).astype(int).to_dict())
    fig, ax = plt.subplots(figsize=(10.5, 4.8))                    # one dot per run, line = median: single gridlocked runs stay visible
    for j, c in enumerate(C):
        for i, m in enumerate(K):
            x = i + (j - 2) * .16; v = r[(r["map"] == m) & (r.controller == c)].delay_s; ax.plot(np.linspace(x - .04, x + .04, len(v)), v, "o", ms=4.5, color=COL[c], mec="white", mew=.4, label=NM.get(c, c) if i == 0 else None); ax.plot([x - .07, x + .07], [v.median()] * 2, color=COL[c], lw=2.5)
    ax.set_yscale("log"); ax.set_yticks([15, 30, 60, 100, 200, 500, 1000], ["15", "30", "60", "100", "200", "500", "1000"]); ax.minorticks_off(); ax.set_xticks(range(len(K)), K); ax.set_ylabel("Mean delay of a run (s), log scale"); ax.grid(axis="y", lw=.5, alpha=.4); ax.legend(frameon=False, fontsize=9.5, loc="upper left"); fig.tight_layout(); fig.savefig(f"{O}/resco.png", dpi=200)
