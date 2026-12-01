"""Generate crisp white-background publication figures from the native MATLAB/Simscape CSV outputs."""
import csv
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = "Report/ICTM_Tetris/figures"
os.makedirs(OUT, exist_ok=True)
plt.rcParams.update({"font.size": 9.5, "font.family": "DejaVu Sans"})

CTRLS = ["SITRA", "Webster", "Actuated", "MaxPressure", "ICTM_Tetris"]
DISP = {"SITRA": "SITRA MPC", "Webster": "Webster", "Actuated": "Actuated",
        "MaxPressure": "Max-Pressure", "ICTM_Tetris": "ICTM-Tetris"}
COL = {"SITRA": "#7a3fa0", "Webster": "#9a9a9a", "Actuated": "#22aa77",
       "MaxPressure": "#ee6633", "ICTM_Tetris": "#111111"}


def plot_t1_t14():
    rows = list(csv.DictReader(open("Results/baselines/baseline_comparison.csv", encoding="utf-8")))
    scns = [f"T{i}" for i in range(1, 15)]
    val = {(r["Scenario"], r["Controller"]): float(r["AvgDelay_s"]) for r in rows}

    fig, ax = plt.subplots(figsize=(10.5, 4.6))
    x = np.arange(len(scns))
    w = 0.82 / len(CTRLS)
    for i, c in enumerate(CTRLS):
        ys = [val[(s, c)] for s in scns]
        ax.bar(x + (i - len(CTRLS) / 2 + 0.5) * w, ys, w, label=DISP[c], color=COL[c])
    ax.set_xticks(x)
    ax.set_xticklabels(scns, fontsize=9)
    ax.set_ylabel("Average control delay (s/veh)")
    ax.set_title("Native MATLAB Benchmark (T1–T14): Average Control Delay Across All 5 Controllers", loc="left", fontsize=10.5)
    ax.legend(ncol=5, frameon=False, loc="upper right", fontsize=8.8)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig_matlab_t1_t14.png"), dpi=180)
    plt.close(fig)


def plot_s5_physical():
    rows = list(csv.DictReader(open("Results/S5_physical/controller_clearance_physical.csv", encoding="utf-8")))
    scns = []
    for r in rows:
        if r["Scenario"] not in scns:
            scns.append(r["Scenario"])
    ex = {(r["Scenario"], r["Controller"]): float(r["ExcessVehS"]) for r in rows}
    tc = {(r["Scenario"], r["Controller"]): (float(r["tClear_Circuit_s"]) if r["tClear_Circuit_s"] != "NaN" else np.nan)
          for r in rows}

    short_s = [s.replace(" (deterministic)", "\n(det.)").replace(" (Poisson)", "\n(Pois.)")
                .replace(" (spill-back)", "\n(spill)").replace("Signal stuck off B3", "Signal off\nB3")
                .replace("Congested start", "Congested\nstart").replace("Step demand", "Step\ndemand")
                .replace("Part 8 surge", "T6/T7 surge") for s in scns]

    fig, axs = plt.subplots(2, 1, figsize=(10.5, 7.2))
    x = np.arange(len(scns))
    w = 0.82 / len(CTRLS)

    # Panel (a): Excess vehicle-seconds on physical Simscape circuit
    ax = axs[0]
    for i, c in enumerate(CTRLS):
        ys = [ex[(s, c)] for s in scns]
        ax.bar(x + (i - len(CTRLS) / 2 + 0.5) * w, ys, w, label=DISP[c], color=COL[c])
    ax.set_yscale("log")
    ax.set_xticks(x)
    ax.set_xticklabels(short_s, fontsize=8.5)
    ax.set_ylabel("Excess vehicle-seconds (log scale)")
    ax.set_title("(a) Physical Simscape Circuit (SITRA_S5_Physical.slx): Integrated Excess Queue (40 runs)", loc="left", fontsize=10)
    ax.legend(ncol=5, frameon=False, loc="upper right", fontsize=8.5)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", alpha=0.25)

    # Panel (b): Clearance time on physical Simscape circuit
    ax = axs[1]
    for i, c in enumerate(CTRLS):
        ys = [0.0 if np.isnan(tc[(s, c)]) else tc[(s, c)] for s in scns]
        bars = ax.bar(x + (i - len(CTRLS) / 2 + 0.5) * w, ys, w, label=DISP[c], color=COL[c])
        for j, s in enumerate(scns):
            if np.isnan(tc[(s, c)]):
                ax.text(x[j] + (i - len(CTRLS) / 2 + 0.5) * w, 12, "NC", ha="center", va="bottom",
                        fontsize=6.5, color="#b00020", rotation=90, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(short_s, fontsize=8.5)
    ax.set_ylabel("Physical circuit clearance time (s)")
    ax.set_title("(b) Physical Simscape Circuit: Twin-Run Clearance Time (NC = Not Cleared within Horizon)", loc="left", fontsize=10)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", alpha=0.25)

    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig_matlab_s5_clearance.png"), dpi=180)
    plt.close(fig)


if __name__ == "__main__":
    plot_t1_t14()
    plot_s5_physical()
    print("Generated crisp MATLAB/Simscape figures in", OUT)
