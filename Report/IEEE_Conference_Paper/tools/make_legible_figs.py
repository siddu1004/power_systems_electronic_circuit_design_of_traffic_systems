"""Paper figures, drawn at the size they are printed (fonts 8-9.5 pt at print size).

Data: the final MATLAB integration run in Results/Journal_Final/data (8 controllers, final settings),
plus the SUMO / RESCO result files. Single-column figures are 3.45 in wide, double-column 7.0 in.
Usage:  python3 make_legible_figs.py <repo root> <output folder>
"""
import csv, json, sys
import numpy as np
import scipy.io as sio
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle

root, out = sys.argv[1], sys.argv[2]
J = f"{root}/Results/Journal_Final/data"
W1, W2 = 3.45, 7.0
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9, "axes.labelsize": 9, "axes.titlesize": 9.5,
    "xtick.labelsize": 8.5, "ytick.labelsize": 8.5, "legend.fontsize": 8.5,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
    "grid.color": "#e3e3e3", "grid.linewidth": 0.6, "axes.axisbelow": True,
    "legend.frameon": False, "savefig.dpi": 400, "lines.linewidth": 1.3})
COL = {"SITRA": "#1f4fbf", "Webster": "#d9662b", "Actuated": "#2e9a50", "MaxPressure": "#7f3fa0",
       "SOTL": "#c23b5a", "CycleMP": "#4aa3c9", "CapBP": "#8a8a8a", "ICTMTetris": "#e8a100", "Fixed": "#b0b0b0"}
LBL = {"SITRA": "SITRA MPC", "Webster": "Webster", "Actuated": "Actuated", "MaxPressure": "Max-Pressure",
       "SOTL": "SOTL", "CycleMP": "Cycle MP", "CapBP": "Cap.-aware BP", "ICTMTetris": "ICTM-Tetris", "Fixed": "Fixed"}
SHORT = {"SITRA": "SITRA", "Webster": "Webster", "Actuated": "Actuated", "MaxPressure": "Max-P.",
         "SOTL": "SOTL", "CycleMP": "Cycle MP", "CapBP": "Cap. BP", "ICTMTetris": "ICTM-T."}
C8 = ["SITRA", "Webster", "Actuated", "MaxPressure", "SOTL", "CycleMP", "CapBP", "ICTMTetris"]
NAMES = ["low", "moderate", "high", "oversat.", "step", "surge D", "surge P", "congested", "incident", "exit block",
         "platoon", "stuck sensor", "noise", "lamp off"]


def norm(c):
    return {"Max-Pressure": "MaxPressure", "ICTM-Tetris": "ICTMTetris"}.get(c, c)


def save(fig, name):
    fig.savefig(f"{out}/{name}", bbox_inches="tight", pad_inches=0.03)
    plt.close(fig)


def letter(ax, s):
    ax.set_title(s, loc="left", fontsize=9.5, fontweight="bold")


def ctrl_legend(fig, top_ax, ncol=4, pad=0.045):
    h = [plt.Rectangle((0, 0), 1, 1, color=COL[c]) for c in C8]
    y = top_ax.get_position().y1 + pad
    fig.legend(h, [LBL[c] for c in C8], ncol=ncol, loc="lower center", bbox_to_anchor=(0.5, y),
               handlelength=1.1, columnspacing=1.2, fontsize=8.5)


def mat(path):
    return sio.loadmat(path, squeeze_me=True, struct_as_record=False)


# ================================================================ 1. cabinet power path (double column, one row)
fig = plt.figure(figsize=(W2, 1.55)); ax = fig.add_axes([0, 0, 1, 1])
ax.set_axis_off(); ax.set_xlim(-0.5, 101); ax.set_ylim(0, 22)
boxes = [("AC mains", "230 V, 50 Hz", "#e8f0fa", "#1f4f8f"),
         ("Transformer,\nbridge", "DC link 47.1 V", "#fdf6e3", "#b08800"),
         ("PI buck\nconverter", "24.0 V bus\n(22.3–25.9 V)", "#e6f5ef", "#1a7a55"),
         ("Hardware\ninterlock", "5 µs dead time,\none gate at a time", "#fbeaea", "#a83232"),
         ("3 MOSFET\nchannels", "signal heads,\nTj 40.9 °C", "#f1ebf7", "#6b3d91")]
bw, gap = 17.6, 2.6
for i, (t, s_, fc, ec) in enumerate(boxes):
    x = i * (bw + gap) + 0.8
    ax.add_patch(FancyBboxPatch((x, 1.2), bw, 19, boxstyle="round,pad=0.3,rounding_size=1.2", fc=fc, ec=ec, lw=1.1))
    ax.text(x + bw / 2, 14.6, t, ha="center", va="center", fontsize=9, fontweight="bold")
    ax.text(x + bw / 2, 5.6, s_, ha="center", va="center", fontsize=8, color="#222")
    if i < 4:
        ax.annotate("", (x + bw + gap - 0.2, 10.7), (x + bw + 0.5, 10.7),
                    arrowprops=dict(arrowstyle="-|>", color="#2b3a4a", lw=1.2, mutation_scale=11))
save(fig, "fig_power.png")

# ================================================================ 2. concept (single column)
fig = plt.figure(figsize=(W1, 4.5))
ax = fig.add_axes([0.0, 0.43, 1.0, 0.57]); ax.set_axis_off(); ax.set_aspect("equal")
ax.set_xlim(-50, 50); ax.set_ylim(-40, 40)
ax.add_patch(Rectangle((-50, -10), 100, 20, fc="#e4e4e4", ec="none"))
ax.add_patch(Rectangle((-10, -40), 20, 80, fc="#e4e4e4", ec="none"))
ax.add_patch(Rectangle((-10, -10), 20, 20, fc="#d6d6d6", ec="none"))
CLS = [("two-wheeler 0.2", "#4aa3d9", 0.2), ("auto 0.3", "#e8b400", 0.3), ("car 0.4", "#6b7d99", 0.4), ("heavy 0.9", "#b8332e", 0.9)]
rng = np.random.default_rng(3)


def stack(x0, y0, dx, dy, n):
    pos = 0.0
    for _ in range(n):
        name, c, wgt = CLS[rng.choice(4, p=[0.45, 0.15, 0.3, 0.1])]
        L = 2.2 + 6 * wgt
        if dx:
            ax.add_patch(Rectangle((x0 + dx * pos - (L if dx < 0 else 0), y0), L, 2.6, fc=c, ec="white", lw=0.4))
        else:
            ax.add_patch(Rectangle((x0, y0 + dy * pos - (L if dy < 0 else 0)), 2.6, L, fc=c, ec="white", lw=0.4))
        pos += L


for i, n in zip([-6.5, -1.3, 3.9], (3, 5, 2)):
    stack(-12, i, -1, 0, n)
    stack(12, -i - 2.6, 1, 0, n - 1)
    stack(-i - 2.6, 12, 0, 1, n)
    stack(i, -12, 0, -1, n - 1)
ax.text(-49, 39, "each arm: one stack\nper movement\n(left, straight, right)", fontsize=8.5, va="top")
ax.add_patch(Rectangle((30, 22), 17, 3.4, fc="white", ec="#333", lw=0.6))
ax.add_patch(Rectangle((30, 22), 14.4, 3.4, fc="#d23a2c", ec="none"))
ax.text(38.5, 27.5, "exit road\n85 % full", fontsize=8.5, ha="center", va="bottom", color="#b22")
axl = fig.add_axes([0.0, 0.33, 1.0, 0.09]); axl.set_axis_off(); axl.set_xlim(0, 100); axl.set_ylim(0, 10)
for j, (name, c, _) in enumerate(CLS):
    xx, yy = 2 + 50 * (j % 2), 6.5 - 5.5 * (j // 2)
    axl.add_patch(Rectangle((xx, yy - 1.6), 3.5, 3.2, fc=c, ec="none"))
    axl.text(xx + 5.5, yy, name.replace(" ", ", weight "), fontsize=8.5, va="center")
ax2 = fig.add_axes([0.33, 0.07, 0.63, 0.24])
ph = ["N–S through", "N–S right", "E–W through", "E–W right"]
sc = [1.2, 2.6, 5.2, 2.0]
ax2.barh(range(4), sc, color=["#9ecae1", "#9ecae1", "#2e9a50", "#9ecae1"], height=0.65)
for k in range(4):
    ax2.text(sc[k] + 0.12, k, f"S = {sc[k]:.1f}", va="center", fontsize=8.5)
ax2.set_yticks(range(4), ph); ax2.invert_yaxis(); ax2.set_xlim(0, 7.2)
ax2.set_xlabel("Placement score S (Eq. 2)\ngreen = phase placed next"); ax2.grid(False)
save(fig, "fig_concept.png")

# ================================================================ 3. hardware verification (double column, 2x2)
B = mat(f"{root}/Results/PartB_Electrical_Validation/PartB_Results.mat")["PartB"]
S2 = mat(f"{J}/stage2_data.mat")
PD = S2["pd"].Results.ICTMTetris
PHYS = list(csv.DictReader(open(f"{J}/controller_clearance_physical_8ctrl.csv")))
br = ["B1", "B2", "B3", "B4 (exit)"]; bc = ["#d9662b", "#1f77b4", "#2e9a50", "#7f3fa0"]
fig, axs = plt.subplots(2, 2, figsize=(W2, 5.4), gridspec_kw=dict(hspace=0.55, wspace=0.5))
a = axs[0, 0]
for k in range(4):
    a.plot(B.time, B.voltage[:, k], color=bc[k], lw=1.3, label=br[k])
    a.plot(B.time, B.queue[:, k], color="k", lw=0.8, ls=":")
a.set_xlabel("Time (s)"); a.set_ylabel("Queue (veh), $v_C$ (V)")
a.plot([], [], color="k", lw=0.8, ls=":", label="fluid model")
a.legend(ncol=3, loc="upper left", handlelength=1.4, columnspacing=0.8, fontsize=8)
a.set_ylim(0, B.queue.max() * 1.45)
letter(a, "(a) Fluid model vs. switched circuit")
a = axs[0, 1]
for k in range(4):
    a.plot(PD.time, PD.Vcap[:, k], color=bc[k], lw=1.3, label=br[k])
    a.plot(PD.time, PD.queue[:, k], color="k", lw=0.8, ls=":")
a.set_xlabel("Time (s)"); a.set_ylabel("$v_C$ (V) and queue (veh)")
a.legend(ncol=4, loc="upper left", handlelength=1.2, columnspacing=0.8, fontsize=8)
a.set_ylim(0, max(PD.Vcap.max(), PD.queue.max()) * 1.3)
letter(a, "(b) Integrated Simulink model, ICTM-Tetris, T6")
a = axs[1, 0]
tus = S2["tC"] * 1e6; req, act = S2["reqC"], S2["actC"]
for k in range(3):
    a.step(tus, req[:, k] * 0.8 + 1.25 * k, where="post", color="#b5b5b5", lw=2.4)
    a.step(tus, act[:, k] * 0.8 + 1.25 * k, where="post", color=bc[k], lw=1.3)
a.set_yticks([0.4, 1.65, 2.9], ["gate 1", "gate 2", "gate 3"]); a.set_xlabel("Time (µs)")
a.set_xlim(60, 360); a.set_ylim(-0.25, 4.6); a.grid(axis="y", visible=False)
a.plot([], [], color="#b5b5b5", lw=2.4, label="requested"); a.plot([], [], color="k", lw=1.3, label="applied")
a.legend(loc="upper right", ncol=2, bbox_to_anchor=(1.0, 1.02), fontsize=8)
for x0 in (100, 200, 300):
    a.annotate("5 µs", (x0 + 2.5, 3.85), ha="center", fontsize=8, color="#a83232")
letter(a, "(c) Dead-time interlock, 1 µs steps")
a = axs[1, 1]
scn = ["Step demand", "Part 8 surge (D", "Part 8 surge (P", "Congested", "Incident", "Blockage", "Platoon", "Signal stuck"]
order = []
for r in PHYS:
    if r["Scenario"] not in order:
        order.append(r["Scenario"])
E = np.array([[float(next(r for r in PHYS if r["Scenario"] == s and norm(r["Controller"]) == c)["MaxErr_V"]) * 1e6
               for c in C8] for s in order])
im = a.imshow(E, cmap="Blues", aspect="auto", vmin=0, vmax=10)
for i in range(E.shape[0]):
    for j in range(E.shape[1]):
        a.text(j, i, f"{E[i, j]:.1f}", ha="center", va="center", fontsize=7.6, color="white" if E[i, j] > 6 else "black")
a.set_xticks(range(8), [SHORT[c] for c in C8], rotation=40, ha="right", fontsize=8)
a.set_yticks(range(len(order)), ["T5 step", "T6 surge D", "T7 surge P", "T8 congested", "T9 incident", "T10 exit block",
                                 "T11 platoon", "T14 lamp off"][:len(order)], fontsize=8)
a.tick_params(length=0); a.grid(False)
for sp in a.spines.values():
    sp.set_visible(False)
cb = fig.colorbar(im, ax=a, fraction=0.045, pad=0.02); cb.set_label("max |$v_C-q_{ref}$| (µV)", fontsize=8.5)
letter(a, "(d) Simscape tracking error, 64 runs")
save(fig, "fig_hw.png")

# ================================================================ 4. cabinet power path transient (double column)
S4 = mat(f"{J}/stage4_data.mat")
tp = S4["tp"] * 1e3
fig, axs = plt.subplots(1, 2, figsize=(W2, 2.55), gridspec_kw=dict(wspace=0.28))
a = axs[0]
a.plot(tp, S4["vDC"], color="#b08800", label="DC link")
a.plot(tp, S4["vBus"], color="#1a7a55", label="24 V bus")
a.axhspan(21.6, 26.4, color="#1a7a55", alpha=0.08, lw=0)
a.text(tp[-1] * 0.98, 19.6, "±10 % band", ha="right", va="top", fontsize=8, color="#1a7a55")
a.set_xlabel("Time (ms)"); a.set_ylabel("Voltage (V)"); a.set_ylim(0, 55); a.legend(loc="lower right", bbox_to_anchor=(1, 0.0))
letter(a, "(a) DC link and bus voltage")
a = axs[1]
for k in range(3):
    a.plot(tp, S4["iCh"][:, k], color=bc[k], lw=1.1, label=f"channel {k+1}")
a.set_xlabel("Time (ms)"); a.set_ylabel("Channel current (A)"); a.set_ylim(-0.05, 1.35)
a.legend(ncol=3, loc="upper left", fontsize=8)
letter(a, "(b) MOSFET channel currents")
save(fig, "fig_powerpath.png")

# ================================================================ 5. power electronics, T6, 8 controllers (double column, 2x2)
pe = {norm(r["Controller"]): r for r in csv.DictReader(open(f"{J}/pe_8ctrl_summary.csv"))}
fig, axs = plt.subplots(2, 2, figsize=(W2, 5.0), gridspec_kw=dict(hspace=0.5, wspace=0.28))
for c in C8:
    d = mat(f"{J}/simulink_exports/{c}_T6.mat")
    q = d["qRef"]; t = q[:, 0]; v = q[:, 1:4]
    lw = 2.0 if c == "ICTMTetris" else 1.0
    z = 5 if c == "ICTMTetris" else 2
    axs[0, 0].plot(t, v.sum(1), color=COL[c], lw=lw, zorder=z)
    axs[0, 1].plot(t, 0.5 * (v ** 2).sum(1), color=COL[c], lw=lw, zorder=z)
axs[0, 0].set_xlabel("Time (s)"); axs[0, 0].set_ylabel("Σ$v_C$, B1–B3 (V)"); letter(axs[0, 0], "(a) Total capacitor voltage")
axs[0, 1].set_xlabel("Time (s)"); axs[0, 1].set_ylabel("Stored energy (J)"); letter(axs[0, 1], "(b) Stored energy, ½Σ$Cv_C^2$")
x = np.arange(8)
a = axs[1, 0]
pk = [float(pe[c]["PeakStoredEnergy_J"]) for c in C8]
a.bar(x, pk, color=[COL[c] for c in C8], width=0.7)
for j in range(8):
    a.text(j, pk[j] + 4, f"{pk[j]:.0f}", ha="center", va="bottom", fontsize=8,
           fontweight="bold" if C8[j] == "ICTMTetris" else "normal")
a.set_xticks(x, [SHORT[c] for c in C8], rotation=40, ha="right"); a.set_ylabel("Peak stored energy (J)")
a.set_ylim(0, max(pk) * 1.15); letter(a, "(c) Peak stored energy")
a = axs[1, 1]
ev = [float(pe[c]["GateSwitchEvents"]) for c in C8]
a.bar(x, ev, color=[COL[c] for c in C8], width=0.7)
for j, c in enumerate(C8):
    a.text(j, ev[j] + 1.5, f"{float(pe[c]['CumConductionLoss_J']):.3f} J", ha="center", va="bottom", fontsize=7.8, rotation=90)
a.set_xticks(x, [SHORT[c] for c in C8], rotation=40, ha="right"); a.set_ylabel("Gate switching events")
a.set_ylim(0, 140); letter(a, "(d) Switching events (label: conduction loss)")
fig.subplots_adjust(top=0.86)
ctrl_legend(fig, axs[0, 0])
save(fig, "fig_pe.png")

# ================================================================ 6. MATLAB benchmark bars (double column, 2 rows)
R = [r for r in csv.DictReader(open(f"{J}/literature_baselines_tuning.csv")) if r["Scenario"] != "Mean"]
U = [r for r in csv.DictReader(open(f"{J}/literature_baselines_unseen.csv")) if r["Scenario"] != "Mean"]
fig, axs = plt.subplots(2, 1, figsize=(W2, 5.0), gridspec_kw=dict(hspace=0.45))
w = 0.105
for row, ax in enumerate(axs):
    S = range(7 * row, 7 * row + 7); x = np.arange(7)
    for i, c in enumerate(C8):
        ax.bar(x + (i - 3.5) * w, [float(R[s][c]) for s in S], w, color=COL[c], edgecolor="none")
    ax.set_yscale("log"); ax.set_ylabel("Mean delay (s/veh)")
    ax.set_xticks(x, [f"T{s+1}\n{NAMES[s]}" for s in S])
    ax.set_yticks([10, 20, 50, 100]); ax.set_yticklabels(["10", "20", "50", "100"]); ax.set_ylim(7, 170)
    ax.minorticks_off(); ax.grid(axis="x", visible=False)
fig.subplots_adjust(top=0.86)
ctrl_legend(fig, axs[0], pad=0.015)
save(fig, "fig_matlab_t1_t14.png")

# ================================================================ 7. delay above best, both seed sets (double column heat maps)
fig, axs = plt.subplots(1, 2, figsize=(W2, 4.6), gridspec_kw=dict(wspace=0.08))
for a, (title, D) in zip(axs, [("(a) Tuning seeds 101–105", R), ("(b) Unseen seeds 201–210", U)]):
    M = np.array([[float(D[s][c]) for c in C8] for s in range(14)])
    best = M.min(1, keepdims=True)
    Dlt = M - best
    mean_row = M.mean(0)
    im = a.imshow(np.minimum(Dlt, 40), cmap="OrRd", aspect="auto", vmin=0, vmax=40)
    for i in range(14):
        for j in range(8):
            v = Dlt[i, j]
            a.text(j, i, "best" if v == 0 else f"+{v:.0f}" if v >= 9.5 else f"+{v:.1f}", ha="center", va="center",
                   fontsize=7.4, fontweight="bold" if v == 0 else "normal", color="white" if v > 26 else "black")
    a.set_xticks(range(8), [SHORT[c] for c in C8], rotation=40, ha="right", fontsize=8.3)
    a.tick_params(length=0); a.grid(False)
    for sp in a.spines.values():
        sp.set_visible(False)
    letter(a, title)
    a.set_ylim(15.0, -0.5)
    a.axhline(13.5, color="white", lw=3)
    for j in range(8):
        a.text(j, 14.25, f"{mean_row[j]:.1f}", ha="center", va="center", fontsize=7.8,
               fontweight="bold" if C8[j] == "ICTMTetris" else "normal")
    a.set_yticks(list(range(14)) + [14.25], ([f"T{i+1} {NAMES[i]}" for i in range(14)] + ["mean (s/veh)"]) if a is axs[0] else [""] * 15, fontsize=8.3)
cb = fig.colorbar(im, ax=axs, fraction=0.03, pad=0.015); cb.set_label("Delay above best controller (s/veh)")
save(fig, "fig_matlab_heatmap.png")

# ================================================================ 8. per-seed spread on unseen seeds (double column, 1x4)
PS = list(csv.DictReader(open(f"{J}/fig_s1g_per_seed_boxplot.csv")))
sel = ["T3", "T8", "T11", "T13"]
fig, axs = plt.subplots(1, 4, figsize=(W2, 2.7), gridspec_kw=dict(wspace=0.38))
for a, s in zip(axs, sel):
    data = [[float(r["AvgDelay_s"]) for r in PS if r["Scenario"] == s and norm(r["Controller"]) == c] for c in C8]
    bp = a.boxplot(data, widths=0.6, patch_artist=True, showfliers=True,
                   medianprops=dict(color="k", lw=1.0), flierprops=dict(markersize=2.5))
    for p, c in zip(bp["boxes"], C8):
        p.set_facecolor(COL[c]); p.set_edgecolor("#333"); p.set_linewidth(0.6)
    a.set_xticks(range(1, 9), [SHORT[c] for c in C8], rotation=90, fontsize=8)
    a.grid(axis="x", visible=False)
    letter(a, f"{s} {NAMES[int(s[1:]) - 1]}")
axs[0].set_ylabel("Mean delay per seed (s/veh)")
save(fig, "fig_seeds.png")

# ================================================================ 9. recovery after events (double column, 2 heat maps)
BC = list(csv.DictReader(open(f"{J}/baseline_comparison_8ctrl.csv")))
ev = [f"T{i}" for i in range(5, 15)]
evl = [f"T{i} {NAMES[i-1]}" for i in range(5, 15)]


def grid(key):
    M = np.full((len(ev), 8), np.nan)
    for i, t in enumerate(ev):
        for j, c in enumerate(C8):
            r = next(r for r in BC if r["Scenario"] == t and norm(r["Controller"]) == c)
            if r[key] not in ("NaN", ""):
                M[i, j] = float(r[key])
    return M


fig, axs = plt.subplots(1, 2, figsize=(W2, 4.0), gridspec_kw=dict(wspace=0.32))
for a, (M, title, cl, fmt, vmax) in zip(axs, [(grid("ClearTime_s"), "(a) Recovery time (s)", "Recovery time (s)", "{:.0f}", 500),
                                               (grid("ExcessVehS") / 1000, "(b) Excess queue (10³ veh·s)", "10³ veh·s", "{:.2f}", 4)]):
    im = a.imshow(np.nan_to_num(np.minimum(M, vmax), nan=vmax), cmap="YlOrRd", aspect="auto", vmin=0, vmax=vmax)
    for i in range(len(ev)):
        b = np.nanmin(M[i])
        for j in range(8):
            v = M[i, j]
            txt = "n.r." if np.isnan(v) else (fmt.format(v) if v < 10 or fmt == "{:.0f}" else f"{v:.1f}")
            a.text(j, i, txt, ha="center", va="center", fontsize=7.4,
                   fontweight="bold" if (not np.isnan(v) and v == b) else "normal",
                   color="white" if (np.isnan(v) or v > 0.62 * vmax) else "black")
    a.set_xticks(range(8), [SHORT[c] for c in C8], rotation=40, ha="right", fontsize=8.3)
    a.set_yticks(range(len(ev)), evl if a is axs[0] else [""] * len(ev), fontsize=8.3)
    a.tick_params(length=0); a.grid(False)
    for sp in a.spines.values():
        sp.set_visible(False)
    cb = fig.colorbar(im, ax=a, fraction=0.05, pad=0.02); cb.set_label(cl, fontsize=8.5)
    letter(a, title)
save(fig, "fig_recovery.png")

# ================================================================ 10. MATLAB ablation (single column)
AB = list(csv.DictReader(open(f"{J}/ablation_matlab.csv")))
nm = {"adaptGmin": "adaptive min. green", "rateScore": "rate in score", "adaptR": "learned camera noise",
      "learnTime": "learned discharge time", "clearExt": "clearance extension", "faultDetect": "fault detection",
      "platoonHold": "platoon hold", "special": "special vehicles", "police": "officer request", "alert": "alerts"}
AB.sort(key=lambda r: -float(r["DeltaTuning_s"]))
figA, axA = plt.subplots(1, 2, figsize=(W2, 3.2), gridspec_kw=dict(wspace=0.95, width_ratios=[1, 1.05]))
ax = axA[1]
y = np.arange(len(AB))
ax.barh(y - 0.19, [float(r["DeltaTuning_s"]) for r in AB], 0.38, color="#9ecae1", label="tuning seeds")
ax.barh(y + 0.19, [float(r["DeltaUnseen_s"]) for r in AB], 0.38, color=COL["ICTMTetris"], label="unseen seeds")
for i, r in enumerate(AB):
    v = max(float(r["DeltaTuning_s"]), float(r["DeltaUnseen_s"]))
    fm = lambda z: "0.00" if abs(z) < 0.005 else f"{z:+.2f}"
    ax.text(max(v, 0) + 0.03, i, f"{fm(float(r['DeltaTuning_s']))} / {fm(float(r['DeltaUnseen_s']))}", va="center", fontsize=7.8)
ax.set_yticks(y, [nm.get(r["Switch"], r["Switch"]) for r in AB]); ax.invert_yaxis()
ax.axvline(0, color="k", lw=0.6); ax.set_xlim(-0.1, 2.7)
ax.set_xlabel("Delay increase when removed (s/veh)"); ax.legend(loc="upper center", bbox_to_anchor=(0.4, -0.2), ncol=2); ax.grid(axis="y", visible=False)
letter(ax, "(b) MATLAB benchmark, T1–T14")

# ================================================================ SUMO and RESCO
St = json.load(open(f"{root}/Report/ICTM_Tetris/stats.json"))
F = "Block-Tetris v13-final"
SN = [("Fixed-40", "Fixed", "Fixed 40 s"), ("SITRA-MPC", "SITRA", "SITRA MPC"), ("Actuated", "Actuated", "Actuated"),
      ("MaxPressure", "MaxPressure", "Max-Pressure"), (F, "ICTMTetris", "ICTM-Tetris")]
sets = [("(a) Corridor, peak", St["corridor"]["0.07"]), ("(b) Corridor, oversat.", St["corridor"]["0.1"]),
        ("(c) City, 333 signals", St["city"])]
fig, axs = plt.subplots(1, 3, figsize=(W2, 2.9), gridspec_kw=dict(wspace=0.38))
for ax, (title, blk) in zip(axs, sets):
    T, P = blk["table"], blk["paired"]
    vals = [T[n]["mean"] for n, _, _ in SN]
    ax.bar(range(5), vals, color=[COL[k] for _, k, _ in SN], width=0.66)
    for j, (n, _, _) in enumerate(SN[:-1]):
        ax.text(j, vals[j] * 0.97, f"{P[f'{F}|{n}']['change']:+.0f}%", ha="center", va="top", fontsize=8,
                color="white", fontweight="bold", rotation=90)
    ax.text(4, vals[4], f"{vals[4]:.0f} s", ha="center", va="bottom", fontsize=8.3, fontweight="bold")
    ax.set_xticks(range(5), ["Fixed", "SITRA", "Actuated", "Max-P.", "ICTM-T."], rotation=40, ha="right")
    ax.set_ylim(0, max(vals) * 1.2); letter(ax, title); ax.grid(axis="x", visible=False)
axs[0].set_ylabel("Mean time loss (s/veh)")
save(fig, "fig_sumo_summary.png")

EV = ["normal peak", "accident", "monsoon rain", "festival surge", "VIP closure", "signal power failure", "CCTV failure"]
EVL = ["normal\npeak", "accident", "monsoon\nrain", "festival\nsurge", "VIP road\nclosure", "signal power\nfailure", "CCTV\nfailure"]
fig, axs = plt.subplots(3, 1, figsize=(W2, 7.0), gridspec_kw=dict(hspace=0.5))
for ax, (title, blk) in zip(axs, sets):
    T = blk["table"]; w = 0.16; x = np.arange(len(EV))
    for i, (n, k, lab) in enumerate(SN):
        ax.bar(x + (i - 2) * w, [T[n]["events"][e] for e in EV], w, color=COL[k], label=lab)
    ax.set_xticks(x, EVL); ax.set_ylabel("Time loss (s/veh)"); ax.grid(axis="x", visible=False)
    letter(ax, title)
axs[0].legend(ncol=5, loc="lower center", bbox_to_anchor=(0.5, 1.13), columnspacing=1.2)
save(fig, "fig_events.png")

t07, t10 = St["corridor"]["0.07"]["table"][F], St["corridor"]["0.1"]["table"][F]
fig, ax = plt.subplots(figsize=(W1, 2.3))
x = np.arange(2)
ax.bar(x - 0.19, [t07["cam_rmse"], t10["cam_rmse"]], 0.38, color="#9ecae1", label="raw 60 m camera")
ax.bar(x + 0.19, [t07["est_rmse"], t10["est_rmse"]], 0.38, color=COL["ICTMTetris"], label="robust estimator")
for i, (a_, b_) in enumerate([(t07["cam_rmse"], t07["est_rmse"]), (t10["cam_rmse"], t10["est_rmse"])]):
    ax.text(i - 0.19, a_, f"{a_:.1f}", ha="center", va="bottom", fontsize=8.5)
    ax.text(i + 0.19, b_, f"{b_:.1f}", ha="center", va="bottom", fontsize=8.5)
ax.set_xticks(x, ["peak demand", "oversaturated"]); ax.set_ylabel("Lane-queue RMSE (W)")
ax.set_ylim(0, max(t07["cam_rmse"], t10["cam_rmse"]) * 1.35); ax.legend(loc="upper left"); ax.grid(axis="x", visible=False)
save(fig, "fig_estimator.png")

tune = St["tune"]
abl = [("Block-Tetris v13 (+ v3 HOL)", "ICTM-Tetris (all parts)"), ("Block-Tetris v13", "– head-of-line"),
       ("Block-Tetris v13 (no v4/v6 prediction)", "– prediction"), ("Block-Tetris v13 (no police)", "– police officers"),
       ("Block-Tetris v12", "– learning, police,\n  prediction"), ("Block-Tetris v10 (real camera, no estimator)", "– estimator*"),
       ("Block-Tetris v10 (no reroute)", "– rerouting*"), ("MaxPressure", "Max-Pressure")]
abl = [(k, l) for k, l in abl if k in tune]
fig, ax = figA, axA[0]
v = [tune[k]["mean"] for k, _ in abl]
cols = [COL["ICTMTetris"] if i == 0 else COL["MaxPressure"] if k == "MaxPressure" else "#9ecae1" for i, (k, _) in enumerate(abl)]
ax.barh(range(len(abl)), v, color=cols, height=0.65)
for i, val in enumerate(v):
    ax.text(val + 1, i, f"{val:.0f}", va="center", fontsize=8.5)
ax.axvline(tune["MaxPressure"]["mean"], color="k", ls="--", lw=0.8)
ax.set_yticks(range(len(abl)), [l for _, l in abl]); ax.invert_yaxis()
ax.set_xlabel("Mean time loss (s/veh)"); ax.set_xlim(0, max(v) * 1.2); ax.grid(axis="y", visible=False)
letter(ax, "(a) SUMO corridor, tuning seeds")
save(fig, "fig_ablation.png")

Rs = json.load(open(f"{root}/Results/BlockTetris/resco/results.json"))
P = {"cologne1": "Cologne\n1 signal", "cologne3": "Cologne\n3 signals", "cologne8": "Cologne\n8 signals",
     "ingolstadt1": "Ingolstadt\n1 signal", "ingolstadt7": "Ingolstadt\n7 signals", "ingolstadt21": "Ingolstadt\n21 signals",
     "grid4x4": "Grid\n4×4,\n16 signals", "arterial4x4": "Avenues\n4×4,\n16 signals"}
RC = [("SUMO-static", "Fixed", "Fixed (map plan)"), ("Actuated", "Actuated", "Actuated"), ("MaxPressure", "MaxPressure", "Max-Pressure"),
      ("ICTM-Tetris", "ICTMTetris", "ICTM-Tetris")]
fig, ax = plt.subplots(figsize=(W2, 3.0))
x = np.arange(len(Rs["maps"])); w = 0.2
for i, (k, ck, lab) in enumerate(RC):
    rel = [min(3.6, Rs["table"][m][k]["mean"] / min(Rs["table"][m][kk]["mean"] for kk, _, _ in RC)) for m in Rs["maps"]]
    ax.bar(x + (i - 1.5) * w, rel, w, color=COL[ck], label=lab)
for j, m in enumerate(Rs["maps"]):
    best = min(Rs["table"][m][kk]["mean"] for kk, _, _ in RC)
    ax.text(j + 1.5 * w, min(3.6, Rs["table"][m]["ICTM-Tetris"]["mean"] / best) + 0.06,
            f"{Rs['table'][m]['ICTM-Tetris']['mean']:.1f} s", ha="center", va="bottom", fontsize=8, rotation=90)
ax.axhline(1, color="k", lw=0.7)
ax.set_xticks(x, [P[m] for m in Rs["maps"]], fontsize=8.3)
ax.set_ylabel("Delay ÷ best delay\n(bars cut at 3.6)"); ax.set_ylim(0.0, 4.5); ax.grid(axis="x", visible=False)
ax.legend(ncol=4, loc="upper left")
save(fig, "fig_resco.png")
print("figures written to", out)
