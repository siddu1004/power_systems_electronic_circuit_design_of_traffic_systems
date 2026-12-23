"""Shared style and helpers for the evolution-journal figures (drawn at print size, 6.7 in wide)."""
import csv, json, os, pickle, sys
import numpy as np
import scipy.io as sio
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(HERE, "..", "figures")
DATA = os.path.join(HERE, "..", "data")
J = f"{ROOT}/Results/Journal_Final/data"
B = f"{ROOT}/Results/BlockTetris"
W = 6.7
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9.5, "axes.labelsize": 9.5, "axes.titlesize": 10,
    "xtick.labelsize": 9, "ytick.labelsize": 9, "legend.fontsize": 9,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": "#e3e3e3",
    "grid.linewidth": 0.6, "axes.axisbelow": True, "legend.frameon": False, "savefig.dpi": 250,
    "lines.linewidth": 1.4, "axes.titleweight": "bold", "axes.titlelocation": "left"})
C8 = ["SITRA", "Webster", "Actuated", "MaxPressure", "SOTL", "CycleMP", "CapBP", "ICTMTetris"]
COL = {"SITRA": "#1f4fbf", "Webster": "#d9662b", "Actuated": "#2e9a50", "MaxPressure": "#7f3fa0", "SOTL": "#c23b5a",
       "CycleMP": "#4aa3c9", "CapBP": "#8a8a8a", "ICTMTetris": "#e8a100"}
LBL = {"SITRA": "SITRA MPC", "Webster": "Webster", "Actuated": "Actuated", "MaxPressure": "Max-Pressure", "SOTL": "SOTL",
       "CycleMP": "Cycle MP", "CapBP": "Cap.-aware BP", "ICTMTetris": "ICTM-Tetris"}
BC = ["#d9662b", "#1f77b4", "#2e9a50", "#7f3fa0"]
BN = ["B1 Hope College", "B2 Kalapatti", "B3 Airport Road", "B4 Goldwins exit"]
TN = ["low demand", "moderate demand", "high demand", "oversaturated demand", "step demand", "B1 surge, deterministic",
      "B1 surge, Poisson", "congested start", "incident on B1", "exit blockage on B4", "platoons on B2",
      "stuck camera on B1", "camera noise", "signal lamp off on B3"]
WIN = {5: (300, 600), 6: (200, 400), 7: (200, 400), 9: (200, 400), 10: (200, 350), 11: (200, 500), 12: (200, 500), 14: (300, 360)}


def norm(c):
    return {"Max-Pressure": "MaxPressure", "ICTM-Tetris": "ICTMTetris"}.get(c, c)


def rows(path):
    return list(csv.DictReader(open(path)))


def mat(path):
    return sio.loadmat(path, squeeze_me=True, struct_as_record=False)


def js(path):
    return json.load(open(path))


def save(fig, stage, name):
    d = os.path.join(OUT, stage)
    os.makedirs(d, exist_ok=True)
    fig.savefig(os.path.join(d, name + ".png"), bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)
    print(stage, name)


def legend_top(fig, handles, labels, ncol=4, y=0.98):
    fig.legend(handles, labels, ncol=ncol, loc="lower center", bbox_to_anchor=(0.5, y), columnspacing=1.3, handlelength=1.5)


def patches(cols):
    return [Rectangle((0, 0), 1, 1, color=c) for c in cols]


def smooth(x, n=25):
    x = np.asarray(x, float)
    return np.convolve(np.pad(x, (n // 2, n - 1 - n // 2), mode="edge"), np.ones(n) / n, "valid")


def heat(ax, M, xl, yl, fmt="{:.0f}", cmap="OrRd", vmin=None, vmax=None, bold="min", fs=8.5, dark=0.62):
    im = ax.imshow(M, cmap=cmap, aspect="auto", vmin=vmin, vmax=vmax)
    lo, hi = im.get_clim()
    for i in range(M.shape[0]):
        for j in range(M.shape[1]):
            v = M[i, j]
            if np.isnan(v):
                ax.text(j, i, "–", ha="center", va="center", fontsize=fs); continue
            b = bold == "min" and v == np.nanmin(M[i])
            ax.text(j, i, fmt.format(v), ha="center", va="center", fontsize=fs, fontweight="bold" if b else "normal",
                    color="white" if (v - lo) / (hi - lo + 1e-9) > dark else "black")
    ax.set_xticks(range(len(xl)), xl, rotation=35, ha="right"); ax.set_yticks(range(len(yl)), yl)
    ax.tick_params(length=0); ax.grid(False)
    for s in ax.spines.values():
        s.set_visible(False)
    return im


def barlab(ax, x, v, fmt="{:.0f}", fs=8.5, **k):
    for a, b in zip(x, v):
        ax.text(a, b, fmt.format(b), ha="center", va="bottom", fontsize=fs, **k)
