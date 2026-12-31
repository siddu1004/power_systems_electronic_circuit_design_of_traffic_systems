"""All data figures of the short paper: one graph per file, drawn at print size. Run: python3 tools/make_figures.py"""
import json, os
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, LogNorm
from matplotlib.collections import LineCollection
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, FancyBboxPatch
from matplotlib.ticker import FixedLocator, NullLocator, FuncFormatter
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = f"{H}/figures"; ROOT = os.path.abspath(f"{H}/../..")
Z = np.load(f"{H}/data/bench_T1_T14_rerun.npz"); V = np.load(f"{H}/data/versions_T1_T14.npz")
N = list(Z["names"]); VN = list(V["names"]); U, T = Z["unseen"], Z["tuning"]; VU, VT = V["unseen"], V["tuning"]
C8 = ["SITRA", "Webster", "Actuated", "MaxPressure", "SOTL", "CycleMP", "CapBP", "ICTMTetris"]
LB = dict(SITRA="SITRA MPC", Webster="Webster", Actuated="Actuated", MaxPressure="Max-Pressure", SOTL="SOTL", CycleMP="Cycle MP", CapBP="Cap.-aware BP", ICTMTetris="ICTM-Tetris")
BLUE, ORA, AQ, INK, SUB, GRID, GREY, RED = "#2a78d6", "#eb6834", "#1baf7a", "#1b1b1b", "#5c5c5c", "#e6e6e6", "#b9bdc4", "#c62f35"
CO = {**{c: GREY for c in C8}, "SITRA": BLUE, "Actuated": AQ, "ICTMTetris": ORA}
BR = ["#4a3aa7", "#d98a00", "#d6558f"]; BN = ["B1", "B2", "B3"]; UP, DOWN = "#d03b3b", "#2a78d6"; SHADE = "#f4f0e6"; W, S = 6.7, 3.25
WIN = {6: (200, 400), 7: (200, 400), 9: (200, 400), 10: (200, 350), 11: (200, 500), 12: (200, 500), 14: (300, 360)}
TN = ["Low demand", "Moderate demand", "High demand", "Oversaturated", "Step demand", "B1 surge, fixed", "B1 surge, random", "Congested start", "B1 incident",
      "B4 exit blocked", "B2 platoons", "B1 camera frozen", "Camera noise", "B3 lamp off"]
UN8, TU8 = U[:, [N.index(c) for c in C8]], T[:, [N.index(c) for c in C8]]
plt.rcParams.update({"font.family": "Inter", "font.size": 8, "axes.labelsize": 8, "xtick.labelsize": 7.5, "ytick.labelsize": 7.5, "legend.fontsize": 7.5, "text.color": INK,
    "axes.labelcolor": SUB, "xtick.color": SUB, "ytick.color": SUB, "axes.edgecolor": "#c4c4c4", "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False, "axes.grid": True, "axes.grid.axis": "y",
    "grid.color": GRID, "grid.linewidth": .6, "axes.axisbelow": True, "legend.frameon": False, "legend.handlelength": 1.3, "legend.columnspacing": 1.1, "legend.handletextpad": .5,
    "xtick.major.size": 0, "ytick.major.size": 0, "lines.linewidth": 1.6, "lines.solid_capstyle": "round", "savefig.dpi": 300, "axes.unicode_minus": True})
SEQ = LinearSegmentedColormap.from_list("s", ["#f3f7fc", "#cfe0f5", "#94bbe9", "#4d8edb", "#1f5fb0", "#123c74"])

DIV = LinearSegmentedColormap.from_list("d", ["#0f6b48", "#1baf7a", "#a9dfc7", "#f4f4f2", "#f0b9b9", "#d9595c", "#8f1f26"])


def fig(w=S, h=2.0):
    return plt.subplots(figsize=(w, h), layout="constrained")


def top(a, ncol=4, **k):
    a.legend(loc="lower left", bbox_to_anchor=(-.01, .985), ncol=ncol, borderaxespad=.1, **k)


def save(f, n):
    f.savefig(f"{OUT}/{n}.png"); plt.close(f)


def smooth(x, n=15):
    return np.convolve(np.pad(np.asarray(x, float), (n // 2, n - 1 - n // 2), mode="edge"), np.ones(n) / n, "valid")


def flow(x, n):
    return np.convolve(np.pad(np.asarray(x, float), (n // 2, n - 1 - n // 2), mode="reflect"), np.ones(n) / n, "valid")


def tax(a, n):
    a.set_xlim(0, n - 1); a.set_xticks(range(0, n, 300 if n > 700 else 200)); a.set_xlabel("Time (s)")


def shade(a, i, lab="Event"):
    return a.axvspan(*WIN[i], color=SHADE, lw=0, zorder=0, label=lab)


def model():
    """Evidence that the circuit behaves like the traffic: recorded Simscape voltages, charge balance, single vehicles in SUMO."""
    import csv
    from PIL import Image
    from scipy.io import loadmat
    S5 = f"{ROOT}/Results/S5_physical"
    for n, o in (("schematic_traffic_circuit", "real_traffic"), ("schematic_power_path", "real_power")):
        im = Image.open(f"{S5}/{n}.png").convert("RGB"); im.resize((im.width * 2, im.height * 2), Image.LANCZOS).save(f"{OUT}/{o}.png")      # the MATLAB export itself, only enlarged
    f = plt.figure(figsize=(W, 5.4)); a = f.add_axes((0, 0, 1, 1)); a.set_xlim(0, 67); a.set_ylim(0, 54); a.axis("off")
    def box(x, y, w, h, fc, ec, t="", s="", ty=None): a.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=.7", fc=fc, ec=ec, lw=1.1)); a.text(x + w / 2, ty or y + h / 2 + (.75 if s else 0), t, ha="center", va="center", fontsize=8, fontweight="semibold"); s and a.text(x + w / 2, y + h / 2 - 1.05, s, ha="center", va="center", fontsize=7, color=SUB)
    def arr(x0, y, x1): a.annotate("", (x1, y), (x0, y), arrowprops=dict(arrowstyle="-|>,head_width=.13,head_length=.28", lw=1, color=INK, shrinkA=0, shrinkB=0))
    for y, t, u in ((44, "S5.arrivals", "vehicles per second"), (36.6, "S5.gates", "one green at most"), (29.2, "S5.capB", "capacity of each road")): box(1, y, 15, 4.2, "#eaf2fc", BLUE, t, u); arr(16, y + 2.1, 21)
    box(1, 8, 15, 4.2, "#fdeee7", ORA, "S5.hwGates", "gates for the lamps"); arr(16, 10.1, 21)
    for y, h, t, u, n, c in ((23, 30.4, "Layer A: traffic equivalent circuit", "", "real_traffic", BLUE), (.6, 20.6, "Layer B: power path", "", "real_power", ORA)):
        box(21, y, 45.4, h, "white", c, t, "", y + h - 1.3); im = plt.imread(f"{OUT}/{n}.png"); hh = h - 3.2; ww = min(44, hh * im.shape[1] / im.shape[0]); hh = ww * im.shape[0] / im.shape[1]; a.imshow(im, extent=(43.7 - ww / 2, 43.7 + ww / 2, y + .5, y + .5 + hh), aspect="auto", zorder=3, interpolation="lanczos")
    a.set_xlim(0, 67); a.set_ylim(0, 54); save(f, "model_top")
    R = loadmat(f"{S5}/S5_physical_results.mat", squeeze_me=True, struct_as_record=False)["PhysCtrl"].SITRA; t = R.t.astype(int); v, q = R.vC, R.qRef; e = abs(v - q).max(1) * 1e6; print("largest circuit error uV", e.max())
    C4 = BR + ["#7d838c"]; f, a = fig(W, 2.5); a.axvspan(200, 400, color=SHADE, lw=0, zorder=0)
    for b in range(4): a.plot(t, v[:, b], color=C4[b], lw=1.7); a.plot(t[::12], q[::12, b], "o", ms=3.6, mfc="white", mec=C4[b], mew=1, zorder=4)
    a.set_xlim(0, 600); a.set_ylim(0, 14); a.set_xlabel("Time (s)"); a.set_ylabel("Volt = vehicles"); a.legend(handles=[Line2D([], [], color=c, lw=2, label=f"Voltage {n}") for c, n in zip(C4, BN + ["B4 exit"])] + [Line2D([], [], ls="", marker="o", ms=4, mfc="white", mec=INK, label="Queue, traffic model"), Patch(color=SHADE, label="Surge")], loc="lower left", bbox_to_anchor=(-.01, .985), ncol=6, columnspacing=.9); save(f, "proof_voltage")
    f, a = fig(S, 2.05); a.fill_between(t, e, color=BLUE, alpha=.18, lw=0); a.plot(t, e, color=BLUE, lw=1.1); a.set_xlim(0, 600); a.set_ylim(0, 1.6); a.set_xticks(range(0, 601, 200)); a.set_xlabel("Time (s)"); a.set_ylabel("Largest error (µV)"); save(f, "proof_error")
    r = {}; [r.setdefault(x["Controller"], []).append(float(x["MaxErr_V"]) * 1e6) for x in csv.DictReader(open(f"{ROOT}/Results/Journal_Final/data/controller_clearance_physical_8ctrl.csv"))]; TT = ["T5", "T6", "T7", "T8", "T9", "T10", "T11", "T14"]
    X = np.array([r[c] for c in C8]); f, a = fig(S, 2.05); a.imshow(X, cmap=SEQ, vmin=0, vmax=10, aspect="auto"); [a.text(j, i, f"{X[i, j]:.1f}", ha="center", va="center", fontsize=6.8, color="white" if X[i, j] > 5.5 else INK) for i in range(8) for j in range(8)]; a.set_xticks(range(8), TT); a.set_yticks(range(8), [LB[c] for c in C8]); a.tick_params(axis="y", labelcolor=INK, labelsize=7); gaps(a, 8, 8); save(f, "proof_runs"); print("64 runs", X.size, X.min(), X.max())
    k = slice(222, 283); f, a = fig(S, 2.15); x = t[k]; y = v[k, 0]; g = R.gates[k, 0] > 0; seg = np.stack([np.c_[x[:-1], y[:-1]], np.c_[x[1:], y[1:]]], 1); a.add_collection(LineCollection(seg, colors=[UP if d > 0 else DOWN for d in np.diff(y)], lw=2.4)); a.set_xlim(222, 282); a.set_ylim(0, 13); a.set_xlabel("Time (s)"); a.set_ylabel("Voltage on B1 (V)")
    a.legend(handles=[Line2D([], [], color=UP, lw=2.4, label="Signal red: fills"), Line2D([], [], color=DOWN, lw=2.4, label="Signal green: empties")], loc="lower left", bbox_to_anchor=(-.01, .985), ncol=2); a.text(223.5, 8.2, "+0.30 V/s =\n1080 veh/h in", fontsize=7.5, color=INK, ha="left"); a.text(264, 9.3, "−0.35 V/s =\n1260 veh/h out", fontsize=7.5, color=INK, ha="left"); save(f, "proof_slope"); print("slopes", np.unique(np.diff(y).round(3), return_counts=True))
    A = np.r_[0, np.cumsum(R.arr[:-1].sum(1))]; O = R.exitQ; st = v.sum(1); print("charge balance", abs(A - O - st).max()); f, a = fig(S, 2.15); a.fill_between(t, O, O + st, color=ORA, alpha=.45, lw=0, label="Stored (queue)"); a.plot(t, A, color=INK, lw=1.6, label="In"); a.plot(t, O, color=DOWN, lw=1.6, label="Out"); a.set_xlim(0, 600); a.set_ylim(0, 180); a.set_xticks(range(0, 601, 200)); a.set_xlabel("Time (s)"); a.set_ylabel("Charge (C) = vehicles"); top(a, 3); save(f, "proof_charge")
    M = np.load(f"{H}/data/sumo_replay_sitra_junction.npz"); f, a = fig(S, 2.25); a.axvspan(200, 400, color=SHADE, lw=0, zorder=0); a.plot(M["SITRA_6_0_sumo"].sum(1), color=GREY, lw=1.6, label="SUMO, single vehicles"); a.plot(M["SITRA_6_0_circuit"].sum(1), color=BLUE, lw=1.4, label="Circuit"); a.set_xlim(0, 600); a.set_xticks(range(0, 601, 200)); a.set_ylim(0, None); a.set_xlabel("Time (s)"); a.set_ylabel("Queue, B1 to B3 (veh)"); top(a, 2); save(f, "proof_sumo_time")
    f, a = fig(S, 2.25); K = [x[:-8] for x in M.files if x.endswith("_circuit")]; a.plot([.8, 100], [.8, 100], color=SUB, lw=1, ls=(0, (5, 3)))
    for c, l, co in (("SITRA", "SITRA MPC", BLUE), ("ICTM", "ICTM-Tetris", ORA)): a.plot([M[x + "_circuit"].sum(1).mean() for x in K if x.startswith(c)], [M[x + "_sumo"].sum(1).mean() for x in K if x.startswith(c)], "o", ms=5.5, color=co, mec="white", mew=.8, label=l)
    a.set_xscale("log"); a.set_yscale("log"); tk = [1, 3, 10, 30, 100]
    for ax in (a.xaxis, a.yaxis): ax.set_major_locator(FixedLocator(tk)); ax.set_minor_locator(NullLocator()); ax.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.0f}"))
    a.set_xlim(.8, 110); a.set_ylim(.8, 110); a.grid(axis="x"); a.set_xlabel("Mean queue, circuit (veh)"); a.set_ylabel("Mean queue, SUMO (veh)"); top(a, 2); save(f, "proof_sumo_scatter")
    p = np.genfromtxt(f"{ROOT}/Results/Journal_Final/data/fig_s4_power_path_transient.csv", delimiter=",", names=True); f, a = fig(S, 2.0); a.axhline(24, color=SUB, lw=1.1, ls=(0, (5, 3)), label="24 V"); a.plot(1e3 * p["Time_s"], p["Vbus_V"], color=ORA, lw=1.3, label="Bus voltage"); a.set_xlim(0, 700); a.set_ylim(0, 36); a.set_xlabel("Time (ms)"); a.set_ylabel("Voltage (V)"); top(a, 2); save(f, "power_bus")
    f, a = fig(S, 2.0); [a.plot(1e3 * p["Time_s"], p[f"iCh{b + 1}_A"], color=BR[b], lw=1.4, label=f"Lamp {BN[b]}") for b in range(3)]; a.set_xlim(0, 700); a.set_ylim(0, None); a.set_xlabel("Time (ms)"); a.set_ylabel("Current (A)"); top(a, 3); save(f, "power_lamps")


def spice():
    """SPICE netlists (run in ngspice by make_spice.py) against the stored Simscape results."""
    A = np.load(f"{H}/data/spice_layer_a.npz"); P = np.load(f"{H}/data/spice_layer_b.npz"); C4 = BR + ["#7d838c"]; f, a = fig(S, 2.3); v, q = A["A_ICTMTetris"], A["A_ICTMTetris_simscape"]; t = np.arange(len(v))
    for b in range(4): a.plot(t, v[:, b], color=C4[b], lw=1.2, label=(BN + ["B4"])[b]); a.plot(t[b * 3::14], q[b * 3::14, b], "o", ms=2.8, mfc="white", mec=C4[b], mew=.8, zorder=4)
    tax(a, len(v)); a.set_ylim(0, 8); a.set_ylabel("Voltage (V)"); a.legend(loc="lower left", bbox_to_anchor=(-.02, .985), ncol=4, borderaxespad=.1, columnspacing=.9); save(f, "spice_layer_a")
    f, a = fig(S, 2.3); t = 1e3 * P["t"]
    for k, c, n in (("dc", BLUE, "DC link"), ("bus", ORA, "24 V bus")): a.plot(t, P[k + "_simscape"], color=c, alpha=.35, lw=3, label=f"{n}, Simscape"); a.plot(t, P[k], color=c, lw=1, label=f"{n}, SPICE")
    a.set_xlim(0, 700); a.set_ylim(0, 60); a.set_xlabel("Time (ms)"); a.set_ylabel("Voltage (V)"); a.legend(loc="lower left", bbox_to_anchor=(-.02, .985), ncol=2, borderaxespad=.1, columnspacing=.9); save(f, "spice_layer_b")


def tests():
    for i in range(1, 15):
        f, a = fig(S, 1.95); n = len(Z[f"CNT_{i}"]); t = np.arange(n); cnt = Z[f"CNT_{i}"]; rate = 3600 * Z[f"RATE_{i}"]; one = Z[f"ONE_{i}_ICTMTetris"]; tax(a, n)
        if i <= 7:
            if i > 5: shade(a, i, None)
            if i == 6: a.stackplot(t, rate.T, colors=BR, alpha=.85, labels=BN, lw=0)
            else:
                k = np.arange(0, n - 1, 30); y0 = np.zeros(len(k))
                for b in range(3): y = np.array([cnt[q:q + 30, b].sum() * 120 for q in k]); a.bar(k + 15, y, 26, bottom=y0, color=BR[b], alpha=.85, label=BN[b]); y0 += y
                a.plot(t, rate.sum(1), color=INK, lw=1.6, label="Mean demand")
            a.axhline(1620, color=INK, lw=1.1, ls=(0, (4, 3)), label="Exit limit"); a.set_ylim(0, 3000 if i != 6 else 2000); a.yaxis.set_major_locator(plt.MultipleLocator(1000 if i != 6 else 500)); a.set_ylabel("Arrivals (veh/h)"); h, l = a.get_legend_handles_labels(); o = sorted(range(len(l)), key=lambda q: l[q][0] != "B")
            a.legend([h[q] for q in o], [l[q] for q in o], loc="lower left", bbox_to_anchor=(-.02, .985), ncol=5, borderaxespad=.1, columnspacing=.7, handlelength=.9, fontsize=7.2)
        elif i == 8:
            a.set_xlim(-.6, 2.6); a.bar(range(3), [25, 15, 10], .5, color=BR); a.set_xticks(range(3), ["B1 Hope College", "B2 Kalapatti", "B3 Airport Road"])
            [a.text(x, v + .8, v, ha="center", fontsize=8, fontweight="semibold") for x, v in enumerate((25, 15, 10))]; a.set_ylim(0, 30); a.set_xlabel("Approach"); a.set_ylabel("Queue at 0 s (veh)")
        elif i in (9, 10):
            full, br, who, co = (2340, .5, "B1", BR[0]) if i == 9 else (1620, .2, "B4 exit", "#7d838c"); shade(a, i); lo, hi = WIN[i]; y = np.where((t >= lo) & (t < hi), full * br, full); a.fill_between(t, y, step="post", color=co, alpha=.18, lw=0)
            a.step(t, y, color=co, lw=2, where="post", label=f"{who} capacity"); a.set_ylim(0, 3000); a.set_yticks([0, 1000, 2000, 3000]); a.set_ylabel("Capacity (veh/h)"); a.text((lo + hi) / 2, full * br + 120, f"{full * br:.0f}", ha="center", fontweight="semibold"); a.text(600, full + 120, f"{full}", ha="center"); top(a, 3)
        elif i == 11:
            shade(a, i); b = cnt[:, 1]; a.vlines(np.flatnonzero(b), 0, b[b > 0], color=BR[1], lw=1.3); ev = np.flatnonzero(b >= 8); a.plot(ev, b[ev], "o", ms=5, color=BR[1], mec="white", mew=.8, label="Platoon on B2"); a.set_ylabel("Vehicles arriving"); a.set_ylim(0, 11); top(a, 3)
        elif i in (12, 13):
            if i == 12: shade(a, i, "Camera frozen")
            a.plot(t, one[:, 7], color="#8a9099", lw=1.4 if i == 12 else .8, label="Camera", zorder=4 if i == 12 else 2); a.plot(t, one[:, 0], color=BR[0], lw=1.3, label="True queue"); a.set_ylabel("B1 queue (veh)"); a.set_ylim(0, 13 if i == 13 else None); top(a, 3)
        else:
            shade(a, i, "Lamp off"); a.plot(t, one[:, 2], color=BR[2], label="B3 queue"); g = one[:, 6] > .5; a.fill_between(t, -1.1, -.3, where=g, color=BR[2], alpha=.55, lw=0, label="B3 green", step="post"); a.set_ylim(-1.3, 9); a.set_yticks([0, 3, 6, 9]); a.set_ylabel("Vehicles"); top(a, 3)
        save(f, f"test_T{i:02d}")


def sitra():
    f, a = fig(W, 2.9); x = np.arange(14); s, c = UN8[:, 0], UN8[:, 2]
    for i in x: a.plot([i, i], [s[i], c[i]], color="#d5d8dc" if s[i] > c[i] else RED, lw=5, solid_capstyle="round", zorder=1)
    a.plot(x, s, "o", ms=9, color=BLUE, mec="white", mew=1.4, label="SITRA MPC"); a.plot(x, c, "o", ms=9, color=AQ, mec="white", mew=1.4, label="Actuated")
    [a.text(i, max(s[i], c[i]) * 1.09, f"{100 * (s[i] / c[i] - 1):+.0f}%".replace("-", "−"), ha="center", fontsize=8, fontweight="semibold") for i in x]
    a.set_yscale("log"); a.yaxis.set_major_locator(FixedLocator([10, 20, 50, 100, 150])); a.yaxis.set_minor_locator(NullLocator()); a.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.0f}")); a.set_ylim(9, 190)
    a.set_xticks(x, [f"T{i + 1}" for i in x]); a.set_xlabel("Test"); a.set_ylabel("Mean delay (s/veh), log scale"); top(a, 2); save(f, "sitra_vs_actuated")
    f, a = fig(W, 3.0); Q = np.full((14, 901), np.nan)
    for i in range(14): q = smooth(Z[f"TR_{i + 1}_SITRA"], 11); Q[i, :len(q)] = q
    im = a.imshow(np.maximum(Q, 1), cmap=SEQ, norm=LogNorm(1, 130), aspect="auto", extent=(0, 900, 13.5, -.5), interpolation="nearest"); [a.axhline(y + .5, color="white", lw=2.5) for y in range(13)]
    for i in WIN: a.plot(WIN[i], [i - 1 + .36] * 2, color=ORA, lw=2.4, solid_capstyle="butt")
    for i in range(14): a.text(908, i, f"{np.nanmax(Q[i]):.0f}", va="center", fontsize=8)
    a.text(908, -.72, "Peak", va="bottom", fontsize=8, color=SUB); a.set_yticks(range(14), [f"T{i + 1}  {TN[i]}" for i in range(14)]); a.tick_params(axis="y", labelcolor=INK); a.grid(False); a.spines["bottom"].set_visible(False); a.set_xticks(range(0, 901, 150)); a.set_xlabel("Time (s)")
    cb = f.colorbar(im, ax=a, fraction=.03, pad=.055, ticks=[1, 3, 10, 30, 100]); cb.ax.minorticks_off(); cb.ax.set_yticklabels(["1", "3", "10", "30", "100"]); cb.outline.set_visible(False); cb.set_label("Queue on B1 to B3 (veh)")
    a.legend(handles=[Line2D([], [], color=ORA, lw=2.4, label="Event")], loc="lower left", bbox_to_anchor=(-.01, .985)); save(f, "sitra_carpet"); cells(UN8[:, :7], [LB[c].replace(" ", "\n").replace("x-P", "x-\nP") for c in C8[:7]], UN8[:, :7] / UN8[:, :1], "heat_rivals", "Delay ÷ SITRA MPC", sep=[.5], bold=UN8[:, :7] == UN8[:, :7].min(1, keepdims=True), div=True, h=3.7)


VG = [("v1", "v1"), ("v2", "v2"), ("v3", "v3"), ("v4", "v4, v5, v6"), ("v7", "v7"), ("v8", "v8"), ("v9", "v9"), ("v10", "v10"), ("v11", "v11"), ("v12", "v12"), ("v13", "v13"), ("v14", "v14"), ("final", "Final")]


def versions():
    s = UN8[:, 0]; x = np.arange(14)
    for k, l in VG:
        f, a = fig(S, 1.7); v = VU[:, VN.index(k)]; r = 100 * (v / s - 1); c = [ORA if q < 0 else RED for q in r]; h = np.minimum(r, 32); a.vlines(x, 0, h, color=c, lw=5, alpha=.4); a.scatter(x, h, s=34, color=c, ec="white", lw=.8, zorder=3); a.axhline(0, color=BLUE, lw=1.8)
        for q in x:
            if r[q] > 32: a.text(q + .45, 27, f"+{r[q]:.0f}%", fontsize=7.5, va="center", color=INK, fontweight="semibold")
        a.set_ylim(-58, 38); a.set_yticks([-50, -25, 0, 25], ["−50%", "−25%", "0", "+25%"]); a.set_xticks(x, [str(q + 1) for q in x]); a.set_xlabel("Test T1 to T14"); a.set_ylabel("Delay against SITRA")
        a.text(0, 1.03, l, transform=a.transAxes, va="bottom", fontsize=9, fontweight="bold"); a.text(1, 1.03, f"mean {v.mean():.1f} s   SITRA MPC {s.mean():.1f} s", transform=a.transAxes, ha="right", va="bottom", fontsize=7.5, color=SUB); save(f, f"version_{k}")
    M = np.column_stack([s, VU]); cells(M, ["SITRA\nMPC"] + VN, M / VU.min(1, keepdims=True), "heat_versions", "Delay ÷ best version", sep=[.5], bold=np.column_stack([np.zeros(14, bool), VU == VU.min(1, keepdims=True)]))
    f, a = fig(W, 2.6); k = ["SITRA\nMPC"] + VN; u = np.r_[s.mean(), VU.mean(0)]; tt = np.r_[TU8[:, 0].mean(), VT.mean(0)]; x = np.arange(len(k))
    a.bar(x, u, .8, color=[BLUE] + ["#f2b394"] * (len(VN) - 1) + [ORA]); a.plot(x, tt, "o", ms=6, mfc="white", mec=INK, mew=1.2, label="Tuning seeds"); h, l = a.get_legend_handles_labels()
    act = UN8[:, 2].mean(); a.axhline(act, color=SUB, lw=1.3, ls=(0, (5, 3)), zorder=3); a.text(len(k) - .45, act + .7, f"Actuated {act:.1f}", ha="right", fontsize=8)
    [a.text(i, .8, f"{q:.1f}", ha="center", color="white" if i in (0, len(k) - 1) else INK, fontsize=8, fontweight="semibold") for i, q in enumerate(u)]; a.set_xticks(x, k); a.set_ylim(0, 48); a.set_ylabel("Mean delay of 14 tests (s/veh)"); a.set_xlabel("Controller version")
    a.legend(handles=[Patch(color=BLUE, label="SITRA MPC"), Patch(color="#f2b394", label="Tetris versions"), Patch(color=ORA, label="Final"), h[0]], loc="lower left", bbox_to_anchor=(-.01, .985), ncol=4); save(f, "bar_versions")


def gaps(a, nx, ny):
    a.grid(False); a.set_xticks(np.arange(-.5, nx), minor=True); a.set_yticks(np.arange(-.5, ny), minor=True); a.grid(which="minor", color="white", lw=2); a.tick_params(which="both", length=0); [q.set_visible(False) for q in a.spines.values()]


def cells(M, cols, R, name, cl, sep=(), bold=None, div=False, h=4.0, rows=None, hi=3):
    rows = rows or [f"T{i + 1}  {TN[i]}" for i in range(14)]; f, a = fig(W, h); im = a.imshow(R, cmap=DIV if div else SEQ, norm=LogNorm(1 / 2.2, 2.2) if div else LogNorm(1, hi), aspect="auto")
    for i in range(M.shape[0]):
        for j in range(M.shape[1]): a.text(j, i, f"{M[i, j]:.1f}" if M[i, j] < 99.95 else f"{M[i, j]:.0f}", ha="center", va="center", fontsize=7.4, color="white" if (R[i, j] > 2.05 * hi / 3 if not div else abs(np.log(R[i, j])) > .6) else INK, fontweight="bold" if bold is not None and bold[i, j] else "normal")
    a.set_xticks(range(len(cols)), cols); a.set_yticks(range(len(rows)), rows); a.xaxis.tick_top(); a.tick_params(axis="x", labelcolor=INK); a.tick_params(axis="y", labelcolor=INK); gaps(a, len(cols), len(rows)); [a.axvline(q, color="white", lw=7) for q in sep]
    tk = [.5, .7, 1, 1.4, 2] if div else [1, 1.5, 2, 3][:4 if hi == 3 else 3]; cb = f.colorbar(im, ax=a, fraction=.03, pad=.012, extend="neither" if div else "max", ticks=tk); cb.ax.minorticks_off(); cb.ax.set_yticklabels([f"{q:g}" for q in tk]); cb.outline.set_visible(False); cb.set_label(cl); save(f, name)


def results():
    for i in range(1, 15):
        ym = max(Z[f"ONE_{i}_{c}"][:, :3].max() for c in ("SITRA", "ICTMTetris")) * 1.06
        for c in ("SITRA", "ICTMTetris"):
            f, a = fig(S, 1.6); o = Z[f"ONE_{i}_{c}"]; n = len(o); t = np.arange(n); lo = -ym * .17
            if i in WIN: shade(a, i)
            for b in range(3): a.plot(t, o[:, b], color=BR[b], lw=1.25); a.fill_between(t, lo, lo * .35, where=o[:, 4 + b] > .5, color=BR[b], lw=0, step="post")
            tax(a, n); a.set_ylim(lo * 1.08, ym); a.yaxis.set_major_locator(plt.MaxNLocator(4, integer=True)); a.set_yticks([y for y in a.get_yticks() if 0 <= y <= ym]); a.set_ylim(lo * 1.08, ym); a.set_ylabel("Queue (veh)"); a.legend(handles=[Line2D([], [], color=BR[b], lw=2.5, label=BN[b]) for b in range(3)], loc="lower right", bbox_to_anchor=(1.01, .985), ncol=3, borderaxespad=.1); a.text(0, 1.03, LB[c], transform=a.transAxes, va="bottom", fontsize=8.5, fontweight="bold"); save(f, f"switch_T{i:02d}_{c}")
        f, a = fig(S, 1.98); Q = {c: Z[f"ONE_{i}_{c}"][:, :3].sum(1) for c in C8}; od = np.argsort(UN8[i - 1])
        if i in WIN: shade(a, i)
        for y, j in enumerate(od):
            q = Q[C8[j]]; x = np.arange(len(q)); b0 = 7 - y; yy = b0 + .86 * q / q.max(); up = np.diff(smooth(q, 9), prepend=0) > 1e-6; [a.fill_between(x, b0, yy, where=w | np.r_[False, w[:-1]], color=c, lw=0, zorder=3) for w, c in ((~up, DOWN), (up, UP))]; a.text(1.01 * len(q), b0 + .4, f"{q.max():.0f}", fontsize=7, color=SUB, va="center")
        tax(a, len(q)); a.set_ylim(-.12, 8.05); a.set_yticks([7.3 - y for y in range(8)], [LB[C8[j]] for j in od]); a.tick_params(axis="y", labelcolor=INK, labelsize=7.2); a.grid(False); a.text(1.01 * len(q), 8.12, "Peak", fontsize=7, color=SUB, va="bottom")
        a.legend(handles=[Line2D([], [], color=UP, lw=2, label="Filling"), Line2D([], [], color=DOWN, lw=2, label="Emptying")], loc="lower left", bbox_to_anchor=(-.02, .985), ncol=2, borderaxespad=.1); save(f, f"slope_T{i:02d}")
        f, a = fig(S, 1.98); u = UN8[i - 1]; o = np.argsort(u); m = u.max()
        a.barh(range(8), u[o], .68, color=[CO[C8[j]] for j in o]); a.set_yticks(range(8), [LB[C8[j]] for j in o]); a.tick_params(axis="y", labelcolor=INK, labelsize=7.2); a.invert_yaxis(); a.grid(axis="y", visible=False); a.grid(axis="x", visible=False)
        [a.text(u[j] + m * .02, y, f"{u[j]:.1f}", va="center", fontsize=8, fontweight="bold" if C8[j] == "ICTMTetris" else "normal") for y, j in enumerate(o)]; a.set_xlim(0, m * 1.13); a.set_xlabel("Mean delay (s/veh)"); save(f, f"bar_T{i:02d}")


def bars_h(name, rows, h=2.3, xl="Mean time loss (s/veh)"):
    f, a = fig(S, h); rows = sorted(rows, key=lambda r: r[1]); m = max(r[1] for r in rows); a.barh(range(len(rows)), [r[1] for r in rows], .68, color=[r[2] for r in rows]); a.set_yticks(range(len(rows)), [r[0] for r in rows]); a.tick_params(axis="y", labelcolor=INK, labelsize=7.2); a.invert_yaxis(); a.grid(False)
    [a.text(r[1] + m * .02, y, f"{r[1]:.0f}", va="center", fontsize=8, fontweight="bold" if r[2] == ORA else "normal") for y, r in enumerate(rows)]; a.set_xlim(0, m * 1.13); a.set_xlabel(xl); save(f, name)


def city_map():
    """Coimbatore network of the SUMO runs, drawn from the stored OpenStreetMap extract"""
    pc, pp = (f"{ROOT}/data/osm/coimbatore_{n}.json" for n in ("city", "peelamedu")); D = json.load(open(pc))["elements"]; N = {e["id"]: (e["lon"], e["lat"]) for e in D if e["type"] == "node"}; cor = {e["id"] for e in json.load(open(pp))["elements"] if e["type"] == "way"}
    x0, y0 = min(v[0] for v in N.values()), min(v[1] for v in N.values()); kx = 111.32 * np.cos(np.radians(11.02)); km = lambda q: ((q[0] - x0) * kx, (q[1] - y0) * 110.6)
    f, a = plt.subplots(figsize=(W, 3.9), layout="constrained"); a.set_aspect("equal"); big = ("motorway", "trunk", "primary")
    for e in D:
        if e["type"] != "way": continue
        c = np.array([km(N[i]) for i in e["nodes"] if i in N]); on = e["id"] in cor; m = e.get("tags", {}).get("highway", "").startswith(big); a.plot(*c.T, color=ORA if on else "#a9b0b8" if m else "#d5d9dd", lw=(2.1 if m else 1.4) if on else (1.5 if m else .8), zorder=2 if on else 1, solid_capstyle="round")
    G = np.load(f"{H}/data/sumo_city_signals.npz"); P = np.array([km(q) for q in G["lonlat"]]); tg = G["near_osm_signal"]; sg = np.ones(len(P), bool); assert len(P) == 333
    a.scatter(*P[sg & ~tg].T, s=9, color="#5b86b8", ec="white", lw=.4, zorder=3); a.scatter(*P[sg & tg].T, s=20, color="#12305c", ec="white", lw=.5, zorder=4); j = km((77.0374, 11.0381)); a.plot(*j, "*", ms=15, color=RED, mec="white", mew=1, zorder=6); a.annotate("SITRA Junction", j, (j[0] + 4.3, j[1] - 1.9), fontsize=8.5, fontweight="semibold", bbox=dict(fc="white", ec="none", pad=1.5), arrowprops=dict(arrowstyle="-", color=INK, lw=.8), zorder=7)
    a.set_xlabel("East (km)"); a.set_ylabel("North (km)"); a.grid(False); a.legend(handles=[Line2D([], [], color=ORA, lw=2.5, label="Avinashi Road corridor"), Line2D([], [], color="#a9b0b8", lw=2, label="Other roads"), Line2D([], [], ls="", marker="o", ms=5.5, color="#12305c", label=f"Signal in OpenStreetMap ({int((sg & tg).sum())})"), Line2D([], [], ls="", marker="o", ms=4, color="#5b86b8", label=f"Signal assumed ({int((sg & ~tg).sum())})")], loc="lower left", bbox_to_anchor=(-.01, 1.0), ncol=4, fontsize=7.5, columnspacing=1); save(f, "map_sumo")


def networks():
    import csv
    D = f"{ROOT}/Results/Journal_Final/data"; L = np.load(f"{H}/data/sumo_live_sitra_junction.npz"); ts = L["tests"]; X = L["delay"][ts - 1].mean(2); print("live SUMO means", dict(zip(C8, X.mean(0).round(1)))); assert list(L["names"]) == C8
    cells(X, [LB[c].replace(" ", "\n").replace("-T", "-\nT").replace("x-P", "x-\nP") for c in C8], X / X.min(1, keepdims=True), "heat_live", "Delay ÷ best controller", sep=[6.5], bold=X == X.min(1, keepdims=True), rows=[f"T{i}  {TN[i - 1]}" for i in ts], h=3.45)
    f, a = fig(W, 2.35); x = np.arange(8); o = np.argsort(X.mean(0)); cm = UN8[ts - 1].mean(0); a.bar(x - .2, cm[o], .36, color=[CO[C8[j]] for j in o], alpha=.38); a.bar(x + .2, X.mean(0)[o], .36, color=[CO[C8[j]] for j in o]); [(a.text(k - .2, cm[j] + .8, f"{cm[j]:.1f}", ha="center", fontsize=7.5, color=SUB), a.text(k + .2, X.mean(0)[j] + .8, f"{X.mean(0)[j]:.1f}", ha="center", fontsize=7.5, fontweight="semibold")) for k, j in enumerate(o)]
    a.set_xticks(x, [LB[C8[j]] for j in o]); a.tick_params(axis="x", labelcolor=INK); a.set_ylim(0, 58); a.set_ylabel("Mean delay (s/veh)"); a.legend(handles=[Patch(color="#7d838c", alpha=.38, label="Circuit model"), Patch(color="#7d838c", label="SUMO, single vehicles")], loc="lower left", bbox_to_anchor=(-.01, .985), ncol=2); save(f, "bar_live")
    for fn, nm in (("fig_s7_sumo_corridor", "net_corridor"), ("fig_s7_sumo_city", "net_city")):
        r = {x["Event"]: x for x in csv.DictReader(open(f"{D}/{fn}.csv"))}["Mean"]; lab = {"Fixed-40": ("Fixed time", GREY), "SITRA-MPC": ("SITRA MPC", BLUE), "SCOOT-like": ("SCOOT-like", GREY), "SCATS-like": ("SCATS-like", GREY), "Actuated": ("Actuated", AQ), "MaxPressure": ("Max-Pressure", GREY), "Block-TetrisV13-final-noPolice-": ("ICTM, no police", "#f2b394"), "Block-TetrisV13-final": ("ICTM-Tetris", ORA)}
        bars_h(nm, [(l, float(r[k]), c) for k, (l, c) in lab.items() if k in r])
    RS = json.load(open(f"{ROOT}/Results/BlockTetris/resco/results.json"))["table"]; cs = ["SUMO-static", "Actuated", "MaxPressure", "ICTM-Tetris"]; Y = np.array([[RS[m][c]["mean"] for c in cs] for m in RS]); cells(Y, ["Fixed time", "Actuated", "Max-Pressure", "ICTM-Tetris"], Y / Y.min(1, keepdims=True), "heat_resco", "Delay ÷ best", sep=[2.5], bold=Y == Y.min(1, keepdims=True), rows=list(RS), h=2.7)


def overall():
    cells(UN8, [LB[c].replace(" ", "\n").replace("-T", "-\nT").replace("x-P", "x-\nP") for c in C8], UN8 / UN8.min(1, keepdims=True), "heat_controllers", "Delay ÷ best controller", sep=[6.5], bold=UN8 == UN8.min(1, keepdims=True))
    f, a = fig(W, 2.7); R = UN8.argsort(1).argsort(1) + 1; x = np.arange(14)
    for j, c in enumerate(C8):
        hi = CO[c] != GREY; a.plot(x, R[:, j], "-", color=CO[c], lw=3 if hi else 1.4, zorder=4 if hi else 2, alpha=1 if hi else .7); a.plot(x, R[:, j], "o", ms=10 if hi else 5, color=CO[c], mec="white", mew=1.2, zorder=5 if hi else 3); a.text(13.3, R[-1, j], LB[c], va="center", fontsize=8, fontweight="semibold" if hi else "normal")
        if hi: [a.text(i, R[i, j] + .02, R[i, j], ha="center", va="center", color="white", fontsize=6.8, fontweight="bold", zorder=6) for i in x]
    a.set_ylim(8.5, .5); a.set_yticks(range(1, 9)); a.set_xlim(-.4, 15.3); a.set_xticks(x, [f"T{i + 1}" for i in x]); a.grid(False); a.set_ylabel("Rank by mean delay"); a.set_xlabel("Test"); a.xaxis.set_label_coords(.43, -.13); save(f, "rank_bump")
    f = plt.figure(figsize=(S, 3.25), layout="constrained"); a = f.add_subplot(projection="polar"); th = np.linspace(0, 2 * np.pi, 15)
    for c in ("SITRA", "Actuated", "ICTMTetris"):
        r = 100 * UN8[:, C8.index(c)] / UN8[:, 0]; r = np.r_[r, r[0]]; a.plot(th, r, color=CO[c], lw=2.2 if c != "SITRA" else 1.6, label=LB[c], marker="o", ms=5, mec="white", mew=.8); a.fill(th, r, color=CO[c], alpha=.13 if c == "ICTMTetris" else 0)
    a.set_theta_zero_location("N"); a.set_theta_direction(-1); a.set_xticks(th[:-1], [f"T{i + 1}" for i in range(14)]); a.tick_params(axis="x", labelcolor=INK, pad=1); a.set_ylim(0, 140); a.set_yticks([50, 100], ["50%", "100%"]); a.set_rlabel_position(193); a.grid(True, axis="both"); a.spines["polar"].set_visible(False); a.legend(loc="upper center", bbox_to_anchor=(.5, -.04), ncol=3, fontsize=7, columnspacing=.8); save(f, "polar_fingerprint")
    f, a = fig(S, 3.25); u, t = UN8.mean(0), TU8.mean(0); o = np.argsort(u)
    for y, j in enumerate(o): a.plot([u[j], t[j]], [y, y], color=CO[C8[j]], alpha=.35, lw=6); a.plot(u[j], y, "o", ms=10, color=CO[C8[j]], mec="white", mew=1.3); a.plot(t[j], y, "o", ms=7.5, mfc="white", mec=CO[C8[j]] if CO[C8[j]] != GREY else "#7d838c", mew=1.8); a.text(max(u[j], t[j]) + 1.6, y, f"{u[j]:.1f} / {t[j]:.1f}", va="center", fontsize=8)
    a.set_yticks(range(8), [LB[C8[j]] for j in o]); a.tick_params(axis="y", labelcolor=INK); a.invert_yaxis(); a.grid(axis="y", visible=False); a.grid(axis="x", visible=True); a.set_xlim(24, 63); a.set_xlabel("Mean delay (s/veh), axis starts at 24")
    a.legend(handles=[Line2D([], [], ls="", marker="o", ms=8, color="#7d838c", label="Unseen seeds"), Line2D([], [], ls="", marker="o", ms=6.5, mfc="white", mec="#7d838c", mew=1.6, label="Tuning seeds")], loc="lower left", bbox_to_anchor=(-.01, .985), ncol=2); save(f, "overall_dumbbell")
    f, a = fig(W, 2.75); x = np.arange(14); o = np.argsort(UN8.mean(0)); wd = .105
    pal = {**CO, "SOTL": "#8d939c", "MaxPressure": "#a5abb3", "Webster": "#bcc1c8", "CycleMP": "#d0d4d9", "CapBP": "#e2e5e8"}
    for k, j in enumerate(o): a.bar(x + (k - 3.5) * wd, UN8[:, j], wd * .92, color=pal[C8[j]], label=LB[C8[j]])
    a.set_xticks(x, [f"T{i + 1}" for i in x]); a.set_xlim(-.55, 13.55); a.set_ylabel("Mean delay (s/veh)"); a.set_xlabel("Test"); a.legend(loc="lower left", bbox_to_anchor=(-.01, .985), ncol=8, columnspacing=.8, handlelength=.8, fontsize=7); save(f, "bar_all")


if __name__ == "__main__":
    import sys
    for g in (model, spice, tests, sitra, versions, results, overall, networks, city_map):       # name one or more groups to redraw only those
        if len(sys.argv) < 2 or g.__name__ in sys.argv: g()
    print(len(os.listdir(OUT)), "figures")
