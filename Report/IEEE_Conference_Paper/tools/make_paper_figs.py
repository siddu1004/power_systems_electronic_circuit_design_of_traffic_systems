"""Paper figures generated from the repository's result files (no hand-typed numbers)."""
import csv, json, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
root, out = sys.argv[1], sys.argv[2]
plt.rcParams.update({"font.family": "serif", "font.size": 8, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": "#e3e3e3", "grid.linewidth": 0.6, "axes.axisbelow": True,
                     "legend.frameon": False, "savefig.dpi": 300})
COL = {"SITRA": "#1f4fbf", "Webster": "#d9662b", "Actuated": "#2e9a50", "MaxPressure": "#7f3fa0", "ICTMTetris": "#e8a100",
       "Fixed": "#9a9a9a", "SOTL": "#c23b5a", "CycleMP": "#4aa3c9", "CapBP": "#6b6b6b"}
LBL = {"SITRA": "SITRA MPC", "Webster": "Webster", "Actuated": "Actuated", "MaxPressure": "Max-Pressure", "ICTMTetris": "ICTM-Tetris",
       "SOTL": "SOTL", "CycleMP": "Cycle MP", "CapBP": "Cap.-aware BP"}

# 1) MATLAB T1-T14 average delay -------------------------------------------------------------
R = list(csv.DictReader(open(f"{root}/Results/baselines/literature_baselines_tuning.csv")))
C = ["SITRA", "Webster", "Actuated", "MaxPressure", "SOTL", "CycleMP", "CapBP", "ICTMTetris"]
d = {(r["Scenario"], c): float(r[c]) for r in R for c in C}
S = [f"T{i}" for i in range(1, 15)]
fig, ax = plt.subplots(figsize=(7.16, 2.6))
x = np.arange(len(S)); w = 0.105
for i, c in enumerate(C):
    ax.bar(x + (i - 3.5) * w, [d[(s, c)] for s in S], w, color=COL[c], label=LBL[c], edgecolor="none")
ax.set_yscale("log"); ax.set_ylabel("Average delay (s/veh, log)")
ax.set_xticks(x, ["T1\nlow", "T2\nmoderate", "T3\nhigh", "T4\noversat.", "T5\nstep", "T6\nsurge D", "T7\nsurge P",
                  "T8\ncongest.", "T9\nincident", "T10\nblock", "T11\nplatoon", "T12\nstuck", "T13\nnoise", "T14\nlamp off"], fontsize=6.5)
ax.set_yticks([10, 20, 50, 100]); ax.set_yticklabels(["10", "20", "50", "100"])
ax.legend(ncol=8, loc="lower center", bbox_to_anchor=(0.5, 1.0), fontsize=6.5, handlelength=1.2, columnspacing=0.8)
ax.set_ylim(7, 400)
mm = {c: np.mean([d[(s, c)] for s in S]) for c in C}
ax.text(0.995, 0.97, "Mean T1–T14 (s/veh): " + ", ".join(f"{LBL[c]} {mm[c]:.1f}" for c in C), transform=ax.transAxes, ha="right", va="top", fontsize=6.6, bbox=dict(fc="white", ec="none", alpha=0.85))
fig.tight_layout(); fig.savefig(f"{out}/fig_matlab_t1_t14.png"); plt.close(fig)

# 2) SUMO corridor / city summary --------------------------------------------------------------
St = json.load(open(f"{root}/Report/ICTM_Tetris/stats.json"))
F = "Block-Tetris v13-final"
sets = [("Corridor, peak (0.07)", St["corridor"]["0.07"]), ("Corridor, oversat. (0.10)", St["corridor"]["0.1"]), ("City, 333 signals (0.03)", St["city"])]
names = [("Fixed-40", "Fixed"), ("SITRA-MPC", "SITRA"), ("Actuated", "Actuated"), ("MaxPressure", "MaxPressure"), (F, "ICTMTetris")]
fig, axs = plt.subplots(1, 3, figsize=(7.16, 2.3))
for ax, (title, blk) in zip(axs, sets):
    T, P = blk["table"], blk["paired"]
    vals = [T[n]["mean"] for n, _ in names]
    bars = ax.bar(range(5), vals, color=[COL[k] for _, k in names], edgecolor="none")
    for j, (n, _) in enumerate(names[:-1]):
        ch = P[f"{F}|{n}"]["change"]
        ax.text(j, vals[j], f"{ch:+.1f}%", ha="center", va="bottom", fontsize=6.3)
    ax.text(4, vals[4], f"{vals[4]:.0f} s", ha="center", va="bottom", fontsize=6.5, fontweight="bold")
    ax.set_xticks(range(5), ["Fixed", "SITRA\nMPC", "Actu-\nated", "Max-\nPressure", "ICTM-\nTetris"], fontsize=6.3)
    ax.set_title(title, fontsize=7.8); ax.set_ylim(0, max(vals) * 1.15)
axs[0].set_ylabel("Mean time loss per vehicle (s)")
fig.tight_layout(); fig.savefig(f"{out}/fig_sumo_summary.png"); plt.close(fig)

# 3) RESCO -----------------------------------------------------------------------------------------
Rs = json.load(open(f"{root}/Results/BlockTetris/resco/results.json"))
P = {"cologne1": "Cologne\nsingle (1)", "cologne3": "Cologne\ncorridor (3)", "cologne8": "Cologne\nregion (8)",
     "ingolstadt1": "Ingolstadt\nsingle (1)", "ingolstadt7": "Ingolstadt\ncorridor (7)", "ingolstadt21": "Ingolstadt\nregion (21)",
     "grid4x4": "4×4 grid\n(16)", "arterial4x4": "4×4 avenues\n(16)"}
RC = [("SUMO-static", "Fixed", "Fixed (map)"), ("Actuated", "Actuated", "Actuated"), ("MaxPressure", "MaxPressure", "Max-Pressure"), ("ICTM-Tetris", "ICTMTetris", "ICTM-Tetris")]
fig, ax = plt.subplots(figsize=(7.16, 2.2))
x = np.arange(len(Rs["maps"])); w = 0.2
for i, (k, ck, lab) in enumerate(RC):
    rel = [Rs["table"][m][k]["mean"] / min(Rs["table"][m][kk]["mean"] for kk, _, _ in RC) for m in Rs["maps"]]
    ax.bar(x + (i - 1.5) * w, rel, w, color=COL[ck], label=lab, edgecolor="none")
ax.axhline(1, color="k", lw=0.6)
ax.set_xticks(x, [P[m] for m in Rs["maps"]], fontsize=6.6)
ax.set_ylabel("Delay / best controller"); ax.set_ylim(0.8, 3.9)
ax.legend(ncol=4, loc="upper left", fontsize=7)

for j, m in enumerate(Rs["maps"]):
    ax.text(j + 1.5 * w, min(3.8, Rs["table"][m]["ICTM-Tetris"]["mean"] / min(Rs["table"][m][kk]["mean"] for kk, _, _ in RC)) + 0.03,
            f"{Rs['table'][m]['ICTM-Tetris']['mean']:.1f}s", ha="center", va="bottom", fontsize=5.8, rotation=90)
fig.tight_layout(); fig.savefig(f"{out}/fig_resco.png"); plt.close(fig)
print("ok", {c: round(mm[c], 2) for c in C})
