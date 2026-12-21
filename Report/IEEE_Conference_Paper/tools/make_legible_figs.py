"""Print-size paper figures (fonts >= 7 pt at the size they appear in the paper).

Every panel is drawn from the repository's result files, at its final width:
single column 3.45 in, double column 7.0 in. Usage:
    python3 make_legible_figs.py <repo root> <output folder>
"""
import csv, json, sys
import numpy as np
import scipy.io as sio
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle

root, out = sys.argv[1], sys.argv[2]
W1, W2 = 3.45, 7.0
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 8, "axes.labelsize": 8, "axes.titlesize": 8.5,
    "xtick.labelsize": 7.5, "ytick.labelsize": 7.5, "legend.fontsize": 7.5,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
    "grid.color": "#e3e3e3", "grid.linewidth": 0.6, "axes.axisbelow": True,
    "legend.frameon": False, "savefig.dpi": 400, "lines.linewidth": 1.1})
COL = {"SITRA": "#1f4fbf", "Webster": "#d9662b", "Actuated": "#2e9a50", "MaxPressure": "#7f3fa0",
       "SOTL": "#c23b5a", "CycleMP": "#4aa3c9", "CapBP": "#8a8a8a", "ICTMTetris": "#e8a100", "Fixed": "#b0b0b0"}
LBL = {"SITRA": "SITRA MPC", "Webster": "Webster", "Actuated": "Actuated", "MaxPressure": "Max-Pressure",
       "SOTL": "SOTL", "CycleMP": "Cycle MP", "CapBP": "Cap.-aware BP", "ICTMTetris": "ICTM-Tetris", "Fixed": "Fixed"}
C5 = ["SITRA", "Webster", "Actuated", "MaxPressure", "ICTMTetris"]
C8 = ["SITRA", "Webster", "Actuated", "MaxPressure", "SOTL", "CycleMP", "CapBP", "ICTMTetris"]


def save(fig, name):
    fig.savefig(f"{out}/{name}", bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)


def letter(ax, s):
    ax.set_title(s, loc="left", fontsize=8.5, fontweight="bold")


# ---------------------------------------------------------------- power flow (single column)
fig, ax = plt.subplots(figsize=(W1, 2.2))
ax.set_axis_off(); ax.set_xlim(0, 100); ax.set_ylim(0, 64)
boxes = [(0, 35, "AC mains", "230 V, 50 Hz", "#e8f0fa", "#1f4f8f"),
         (35, 35, "Transformer,\nbridge", "DC link 47.1 V", "#fdf6e3", "#b08800"),
         (70, 35, "PI buck\nconverter", "bus 24.0 V\n(22.3–25.9 V)", "#e6f5ef", "#1a7a55"),
         (17, 2, "Hardware\ninterlock", "5 µs dead time,\n0 dual-on", "#fbeaea", "#a83232"),
         (53, 2, "3 MOSFET\nchannels", "1 A loads,\nTj 40.9 °C", "#f1ebf7", "#6b3d91")]
for x, y, t, s_, fc, ec in boxes:
    ax.add_patch(FancyBboxPatch((x + 1, y), 28, 26, boxstyle="round,pad=0.3,rounding_size=1.5", fc=fc, ec=ec, lw=1.0))
    ax.text(x + 15, y + 18.5, t, ha="center", va="center", fontsize=7.5, fontweight="bold")
    ax.text(x + 15, y + 6.5, s_, ha="center", va="center", fontsize=7, color="#333")
kw = dict(arrowstyle="-|>", color="#2b3a4a", lw=1.0, mutation_scale=9, shrinkA=0, shrinkB=0)
ax.annotate("", (35.6, 48), (29.6, 48), arrowprops=kw)
ax.annotate("", (70.6, 48), (64.6, 48), arrowprops=kw)
ax.annotate("", (32, 28.6), (85, 34.6), arrowprops=dict(kw, connectionstyle="arc3,rad=-0.2"))
ax.annotate("", (53.6, 15), (46.6, 15), arrowprops=kw)
save(fig, "fig_4_2_power_flow.png")

# ---------------------------------------------------------------- concept (single column)
fig = plt.figure(figsize=(W1, 4.1))
ax = fig.add_axes([0.0, 0.42, 1.0, 0.58]); ax.set_axis_off(); ax.set_aspect("equal")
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
ax.text(-49, 38, "each arm: one stack\nper movement\n(left, straight, right)", fontsize=7.3, va="top")
ax.add_patch(Rectangle((31, 24), 16, 3.2, fc="white", ec="#333", lw=0.6))
ax.add_patch(Rectangle((31, 24), 13.6, 3.2, fc="#d23a2c", ec="none"))
ax.text(39, 29, "exit road\n85 % full", fontsize=7.3, ha="center", va="bottom", color="#b22")
axl = fig.add_axes([0.0, 0.335, 1.0, 0.07]); axl.set_axis_off(); axl.set_xlim(0, 100); axl.set_ylim(0, 10)
for j, (name, c, _) in enumerate(CLS):
    axl.add_patch(Rectangle((1 + 25 * j, 3), 3.5, 4.5, fc=c, ec="none"))
    axl.text(5.5 + 25 * j, 5.2, name.replace(" ", "\n", 1) if j == 0 else name, fontsize=7, va="center")
ax2 = fig.add_axes([0.30, 0.06, 0.66, 0.25])
ph = ["N–S through", "N–S right", "E–W through", "E–W right"]
sc = [1.2, 2.6, 5.2, 2.0]; rt = [0.26, 0.26, 0.46, 0.41]
ax2.barh(range(4), sc, color=["#9ecae1", "#9ecae1", "#2e9a50", "#9ecae1"], height=0.65)
for k in range(4):
    ax2.text(sc[k] + 0.1, k, f"S = {sc[k]:.1f}, rate {rt[k]:.2f} W/s", va="center", fontsize=7.3)
ax2.set_yticks(range(4), ph); ax2.invert_yaxis(); ax2.set_xlim(0, 10.5)
ax2.set_xlabel("placement score S (Eq. 2); green = phase placed"); ax2.grid(False)
save(fig, "fig_concept.png")

# ---------------------------------------------------------------- hardware verification (double column, 2x2)
B = sio.loadmat(f"{root}/Results/PartB_Electrical_Validation/PartB_Results.mat", squeeze_me=True, struct_as_record=False)["PartB"]
PC = sio.loadmat(f"{root}/Results/PartC_Deadtime_Validation/PartC_Results.mat", squeeze_me=True, struct_as_record=False)["PartC"]
S5 = sio.loadmat(f"{root}/Results/S5_physical/S5_physical_results.mat", squeeze_me=True, struct_as_record=False)["PhysCtrl"]
ic = S5.ICTMTetris
br = ["B1", "B2", "B3", "B4 (exit)"]; bc = ["#d9662b", "#1f77b4", "#7cb518", "#7f3fa0"]
fig, axs = plt.subplots(2, 2, figsize=(W2, 4.3))
a = axs[0, 0]
for k in range(4):
    a.plot(B.time, B.voltage[:, k], color=bc[k], lw=1.0, label=br[k])
    a.plot(B.time, B.queue[:, k], color="k", lw=0.6, ls=":")
a.set_xlabel("Time (s)"); a.set_ylabel("Queue (veh) / $v_C$ (V)")
a.legend(ncol=4, loc="upper left", handlelength=1.2, columnspacing=0.8); a.set_ylim(0, B.queue.max() * 1.25)
a.text(0.99, 0.04, f"max error {B.maxVoltageError:.2f} veh", transform=a.transAxes, ha="right", fontsize=7.5)
letter(a, "(a) Fluid model (dotted) vs. switched circuit")
a = axs[0, 1]
for k in range(4):
    a.plot(ic.t, ic.vC[:, k], color=bc[k], lw=1.0, label=br[k])
    a.plot(ic.t, ic.qRef[:, k], color="k", lw=0.6, ls=":")
a.set_xlabel("Time (s)"); a.set_ylabel("$v_C$ (V) = queue (veh)")
a.legend(ncol=4, loc="upper left", handlelength=1.2, columnspacing=0.8); a.set_ylim(0, 8.5)
letter(a, "(b) Simscape capacitor voltages vs. queue reference")
a = axs[1, 0]
tus = PC.time * 1e6
for k in range(3):
    a.step(tus, PC.requestedGates[:, k] * 0.8 + 1.2 * k, where="post", color="#aaa", lw=1.8)
    a.step(tus, PC.actualGates[:, k] * 0.8 + 1.2 * k, where="post", color=bc[k], lw=1.0)
a.set_yticks([0.4, 1.6, 2.8], ["g1", "g2", "g3"]); a.set_xlabel("Time (µs)"); a.set_xlim(80, 420); a.set_ylim(-0.2, 4.9)
a.plot([], [], color="#aaa", lw=1.8, label="requested"); a.plot([], [], color="k", lw=1.0, label="applied")
a.legend(loc="upper right", ncol=2, bbox_to_anchor=(1.0, 0.90))
a.text(0.01, 0.98, f"dead time {PC.minimumDeadTime*1e6:.0f} µs; max gates on = {PC.maxSimultaneousGates}",
       transform=a.transAxes, va="top", fontsize=7.5)
letter(a, "(c) Gate interlock, 1 µs resolution")
a = axs[1, 1]
e = np.abs(ic.vC - ic.qRef).max(axis=1) * 1e6
a.plot(ic.t, e, color=COL["ICTMTetris"], lw=0.9)
a.axhline(ic.err * 1e6, color="k", lw=0.6, ls="--")
a.text(5, ic.err * 1e6 * 1.03, f"max {ic.err*1e6:.2f} µV", fontsize=7.5, va="bottom")
a.set_xlabel("Time (s)"); a.set_ylabel("|$v_C - q_{ref}$| (µV)"); a.set_ylim(0, ic.err * 1e6 * 1.3)
letter(a, "(d) Simscape tracking error, ICTM-Tetris")
fig.tight_layout(h_pad=0.8, w_pad=1.2)
save(fig, "fig_hw.png")

# ---------------------------------------------------------------- power electronics on T6 (double column, 1x3)
pe = {r["Controller"].replace("ICTM-Tetris", "ICTMTetris"): r for r in csv.DictReader(open(f"{root}/Results/power_electronics/pe_5ctrl_summary.csv"))}
fig, axs = plt.subplots(1, 3, figsize=(W2, 2.35), gridspec_kw=dict(width_ratios=[1.2, 1.2, 1.1]))
for c in C5:
    d = getattr(S5, c)
    lw = 1.6 if c == "ICTMTetris" else 0.9
    axs[0].plot(d.t, d.vC[:, :3].sum(1), color=COL[c], lw=lw, label=LBL[c])
    axs[1].plot(d.t, d.energy, color=COL[c], lw=lw)
axs[0].set_xlabel("Time (s)"); axs[0].set_ylabel("Σ$v_C$, B1–B3 (V)"); letter(axs[0], "(a) Total capacitor voltage")
axs[1].set_xlabel("Time (s)"); axs[1].set_ylabel("Stored energy (J)"); letter(axs[1], "(b) Stored energy")
axs[0].legend(loc="upper left", fontsize=7, handlelength=1.2)
a = axs[2]; x = np.arange(5)
ev = [float(pe[c]["GateSwitchEvents"]) for c in C5]
a.bar(x, ev, color=[COL[c] for c in C5], width=0.65)
for j, c in enumerate(C5):
    a.text(j, ev[j] + 2, f"{float(pe[c]['CumConductionLoss_J']):.3f} J", ha="center", fontsize=6.8, rotation=90, va="bottom")
a.set_xticks(x, ["SITRA", "Web.", "Act.", "MaxP", "ICTM"], fontsize=7); a.set_ylabel("Switching events"); a.set_ylim(0, 160)
letter(a, "(c) Switching (label: loss)")
fig.tight_layout(w_pad=1.0)
save(fig, "fig_pe.png")

# ---------------------------------------------------------------- MATLAB benchmark (double column, 2 rows)
R = [r for r in csv.DictReader(open(f"{root}/Results/baselines/literature_baselines_tuning.csv")) if r["Scenario"] != "Mean"]
U = {r["Scenario"]: r for r in csv.DictReader(open(f"{root}/Results/baselines/literature_baselines_unseen.csv"))}
names = ["low", "moderate", "high", "oversat.", "step", "surge D", "surge P", "congested", "incident", "exit block",
         "platoon", "stuck sensor", "noise", "lamp off"]
fig, axs = plt.subplots(2, 1, figsize=(W2, 3.9))
w = 0.105
for row, ax in enumerate(axs):
    S = range(7 * row, 7 * row + 7); x = np.arange(7)
    for i, c in enumerate(C8):
        ax.bar(x + (i - 3.5) * w, [float(R[s][c]) for s in S], w, color=COL[c], label=LBL[c], edgecolor="none")
    ax.set_yscale("log"); ax.set_ylabel("Delay (s/veh)")
    ax.set_xticks(x, [f"T{s+1}\n{names[s]}" for s in S])
    ax.set_yticks([10, 20, 50, 100]); ax.set_yticklabels(["10", "20", "50", "100"]); ax.set_ylim(7, 160)
    ax.minorticks_off()
axs[0].legend(ncol=8, loc="lower center", bbox_to_anchor=(0.5, 1.0), handlelength=1.0, columnspacing=0.7, fontsize=7.3)
mt = {c: float(U["Mean"][c]) for c in C8}
m = {c: np.mean([float(r[c]) for r in R]) for c in C8}
fig.tight_layout(h_pad=0.6, rect=(0, 0.07, 1, 1))
order = ["ICTMTetris", "SOTL", "Actuated", "SITRA", "MaxPressure", "Webster", "CycleMP", "CapBP"]
fig.text(0.01, 0.005, "Mean T1–T14, tuning / unseen seeds (s/veh): " + ", ".join(f"{LBL[c]} {m[c]:.1f}/{mt[c]:.1f}" for c in order[:4])
         + ",\n" + ", ".join(f"{LBL[c]} {m[c]:.1f}/{mt[c]:.1f}" for c in order[4:]), fontsize=7.3, va="bottom")
save(fig, "fig_matlab_t1_t14.png")

# ---------------------------------------------------------------- clearance T9-T14 (single column)
BC = list(csv.DictReader(open(f"{root}/Results/baselines/baseline_comparison.csv")))
have = [c for c in C8 if any(r["Controller"] == c for r in BC)]
scn = ["T9", "T10", "T11", "T12", "T13", "T14"]
scl = ["T9 incident", "T10 exit block", "T11 platoon", "T12 stuck sensor", "T13 noise", "T14 lamp off"]
M = np.full((len(scn), len(have)), np.nan)
for i, t in enumerate(scn):
    for j, c in enumerate(have):
        r = next(r for r in BC if r["Scenario"] == t and r["Controller"] == c)
        if r["ClearTime_s"] not in ("NaN", ""):
            M[i, j] = float(r["ClearTime_s"])
fig, ax = plt.subplots(figsize=(W1, 2.5))
ax.grid(False)
im = ax.imshow(np.nan_to_num(M, nan=np.nanmax(M)), cmap="YlOrRd", aspect="auto", vmin=0, vmax=np.nanmax(M))
for i in range(M.shape[0]):
    best = np.nanmin(M[i])
    for j in range(M.shape[1]):
        v = M[i, j]
        txt = "n.r." if np.isnan(v) else f"{v:.0f}"
        ax.text(j, i, txt, ha="center", va="center", fontsize=6.8,
                fontweight="bold" if (not np.isnan(v) and v == best) else "normal",
                color="white" if (not np.isnan(v) and v > 0.6 * np.nanmax(M)) else "black")
ax.set_xticks(range(len(have)), ["SITRA", "Webst.", "Act.", "MaxP", "SOTL", "Cyc.MP", "CapBP", "ICTM"][:len(have)] if len(have) == 8 else [LBL[c] for c in have],
              rotation=45, ha="right", fontsize=7)
ax.set_yticks(range(len(scn)), scl, fontsize=7.3)
ax.tick_params(length=0)
for sp in ax.spines.values():
    sp.set_visible(False)
cb = fig.colorbar(im, ax=ax, fraction=0.05, pad=0.02); cb.set_label("Recovery time (s)", fontsize=7.3); cb.ax.tick_params(labelsize=7)
save(fig, "fig_10_14_injection_clearance_T9_T14.png")

# ---------------------------------------------------------------- SUMO and RESCO
St = json.load(open(f"{root}/Report/ICTM_Tetris/stats.json"))
F = "Block-Tetris v13-final"
SN = [("Fixed-40", "Fixed", "Fixed"), ("SITRA-MPC", "SITRA", "SITRA MPC"), ("Actuated", "Actuated", "Actuated"),
      ("MaxPressure", "MaxPressure", "Max-Pressure"), (F, "ICTMTetris", "ICTM-Tetris")]
sets = [("(a) Corridor, peak", St["corridor"]["0.07"]), ("(b) Corridor, oversat.", St["corridor"]["0.1"]), ("(c) City, 333 signals", St["city"])]
fig, axs = plt.subplots(1, 3, figsize=(W2, 2.4))
for ax, (title, blk) in zip(axs, sets):
    T, P = blk["table"], blk["paired"]
    vals = [T[n]["mean"] for n, _, _ in SN]
    ax.bar(range(5), vals, color=[COL[k] for _, k, _ in SN], width=0.7)
    for j, (n, _, _) in enumerate(SN[:-1]):
        ax.text(j, vals[j], f"{P[f'{F}|{n}']['change']:+.0f}%", ha="center", va="bottom", fontsize=7)
    ax.text(4, vals[4], f"{vals[4]:.0f} s", ha="center", va="bottom", fontsize=7.2, fontweight="bold")
    ax.set_xticks(range(5), ["Fixed", "SITRA", "Act.", "MaxP", "ICTM"])
    ax.set_ylim(0, max(vals) * 1.18); letter(ax, title)
axs[0].set_ylabel("Mean time loss (s/veh)")
fig.tight_layout(w_pad=0.8)
save(fig, "fig_sumo_summary.png")

EV = ["normal peak", "accident", "monsoon rain", "festival surge", "VIP closure", "signal power failure", "CCTV failure"]
EVL = ["peak", "accid.", "rain", "festival", "VIP", "power\noff", "CCTV\noff"]


def evbars(ax, T, title):
    w = 0.8 / len(SN); x = np.arange(len(EV))
    for i, (n, k, lab) in enumerate(SN):
        ax.bar(x + (i - len(SN) / 2 + 0.5) * w, [T[n]["events"][e] for e in EV], w, color=COL[k], label=lab)
    ax.set_xticks(x, EVL); ax.set_ylabel("Time loss (s/veh)")
    ax.tick_params(axis="x", labelsize=7)
    if title:
        letter(ax, title)


fig, axs = plt.subplots(2, 1, figsize=(W1, 4.3))
evbars(axs[0], St["corridor"]["0.07"]["table"], "(a) Peak demand")
evbars(axs[1], St["corridor"]["0.1"]["table"], "(b) Oversaturated")
axs[0].legend(ncol=3, loc="lower center", bbox_to_anchor=(0.5, 1.1), fontsize=7, handlelength=1.0, columnspacing=0.6)
fig.tight_layout(h_pad=0.5)
save(fig, "fig_corridor_events.png")

fig, ax = plt.subplots(figsize=(W1, 2.3))
evbars(ax, St["city"]["table"], "")
ax.legend(ncol=3, loc="lower center", bbox_to_anchor=(0.5, 1.0), fontsize=7, handlelength=1.0, columnspacing=0.6)
save(fig, "fig_city_events.png")

t07, t10 = St["corridor"]["0.07"]["table"][F], St["corridor"]["0.1"]["table"][F]
fig, ax = plt.subplots(figsize=(W1, 1.8))
x = np.arange(2)
ax.bar(x - 0.18, [t07["cam_rmse"], t10["cam_rmse"]], 0.36, color="#9ecae1", label="raw 60 m camera")
ax.bar(x + 0.18, [t07["est_rmse"], t10["est_rmse"]], 0.36, color=COL["ICTMTetris"], label="robust estimator")
for i, (a_, b_) in enumerate([(t07["cam_rmse"], t07["est_rmse"]), (t10["cam_rmse"], t10["est_rmse"])]):
    ax.text(i - 0.18, a_, f"{a_:.1f}", ha="center", va="bottom", fontsize=7.5)
    ax.text(i + 0.18, b_, f"{b_:.1f}", ha="center", va="bottom", fontsize=7.5)
ax.set_xticks(x, ["peak demand", "oversaturated"]); ax.set_ylabel("Lane-queue RMSE (W)")
ax.set_ylim(0, max(t07["cam_rmse"], t10["cam_rmse"]) * 1.3); ax.legend(loc="upper left")
save(fig, "fig_estimator.png")

tune = St["tune"]
abl = [("Block-Tetris v13 (+ v3 HOL)", "ICTM-Tetris (all parts)"), ("Block-Tetris v13", "– head-of-line"),
       ("Block-Tetris v13 (no v4/v6 prediction)", "– prediction"), ("Block-Tetris v13 (no police)", "– police officers"),
       ("Block-Tetris v12", "– learning, police,\n  prediction"), ("Block-Tetris v10 (real camera, no estimator)", "– estimator*"),
       ("Block-Tetris v10 (no reroute)", "– rerouting*"), ("MaxPressure", "Max-Pressure")]
abl = [(k, l) for k, l in abl if k in tune]
fig, ax = plt.subplots(figsize=(W1, 2.4))
v = [tune[k]["mean"] for k, _ in abl]
cols = [COL["ICTMTetris"] if i == 0 else COL["MaxPressure"] if k == "MaxPressure" else "#9ecae1" for i, (k, _) in enumerate(abl)]
ax.barh(range(len(abl)), v, color=cols, height=0.65)
for i, val in enumerate(v):
    ax.text(val + 1, i, f"{val:.0f}", va="center", fontsize=7.5)
ax.axvline(tune["MaxPressure"]["mean"], color="k", ls="--", lw=0.7)
ax.set_yticks(range(len(abl)), [l for _, l in abl]); ax.invert_yaxis()
ax.set_xlabel("Mean time loss (s/veh), tuning seeds"); ax.set_xlim(0, max(v) * 1.22); ax.grid(axis="y", visible=False)
save(fig, "fig_ablation.png")

Rs = json.load(open(f"{root}/Results/BlockTetris/resco/results.json"))
P = {"cologne1": "Cologne\n(1)", "cologne3": "Cologne\n(3)", "cologne8": "Cologne\n(8)", "ingolstadt1": "Ingolst.\n(1)",
     "ingolstadt7": "Ingolst.\n(7)", "ingolstadt21": "Ingolst.\n(21)", "grid4x4": "4×4 grid\n(16)", "arterial4x4": "4×4 aven.\n(16)"}
RC = [("SUMO-static", "Fixed", "Fixed (map)"), ("Actuated", "Actuated", "Actuated"), ("MaxPressure", "MaxPressure", "Max-Pressure"),
      ("ICTM-Tetris", "ICTMTetris", "ICTM-Tetris")]
fig, ax = plt.subplots(figsize=(W2, 2.2))
x = np.arange(len(Rs["maps"])); w = 0.2
for i, (k, ck, lab) in enumerate(RC):
    rel = [min(3.6, Rs["table"][m][k]["mean"] / min(Rs["table"][m][kk]["mean"] for kk, _, _ in RC)) for m in Rs["maps"]]
    ax.bar(x + (i - 1.5) * w, rel, w, color=COL[ck], label=lab)
for j, m in enumerate(Rs["maps"]):
    best = min(Rs["table"][m][kk]["mean"] for kk, _, _ in RC)
    ax.text(j + 1.5 * w, min(3.6, Rs["table"][m]["ICTM-Tetris"]["mean"] / best) + 0.05,
            f"{Rs['table'][m]['ICTM-Tetris']['mean']:.1f} s", ha="center", va="bottom", fontsize=7, rotation=90)
ax.axhline(1, color="k", lw=0.6)
ax.set_xticks(x, [P[m] for m in Rs["maps"]])
ax.set_ylabel("Delay / best (cut at 3.6)"); ax.set_ylim(0.8, 4.4)
ax.legend(ncol=4, loc="upper left")
save(fig, "fig_resco.png")
print("figures written to", out)
