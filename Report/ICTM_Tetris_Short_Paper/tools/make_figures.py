"""All data figures of the short paper: one graph per file, drawn at print size. Run: python3 tools/make_figures.py"""
import json, os
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, LogNorm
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
SHADE = "#f4f0e6"; W, S = 6.7, 3.25
WIN = {6: (200, 400), 7: (200, 400), 9: (200, 400), 10: (200, 350), 11: (200, 500), 12: (200, 500), 14: (300, 360)}
TN = ["Low demand", "Moderate demand", "High demand", "Oversaturated", "Step demand", "B1 surge, fixed", "B1 surge, random", "Congested start", "B1 incident",
      "B4 exit blocked", "B2 platoons", "B1 camera frozen", "Camera noise", "B3 lamp off"]
UN8, TU8 = U[:, [N.index(c) for c in C8]], T[:, [N.index(c) for c in C8]]
plt.rcParams.update({"font.family": "Inter", "font.size": 8, "axes.labelsize": 8, "xtick.labelsize": 7.5, "ytick.labelsize": 7.5, "legend.fontsize": 7.5, "text.color": INK,
    "axes.labelcolor": SUB, "xtick.color": SUB, "ytick.color": SUB, "axes.edgecolor": "#c4c4c4", "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False, "axes.grid": True, "axes.grid.axis": "y",
    "grid.color": GRID, "grid.linewidth": .6, "axes.axisbelow": True, "legend.frameon": False, "legend.handlelength": 1.3, "legend.columnspacing": 1.1, "legend.handletextpad": .5,
    "xtick.major.size": 0, "ytick.major.size": 0, "lines.linewidth": 1.6, "lines.solid_capstyle": "round", "savefig.dpi": 300, "axes.unicode_minus": True})
SEQ = LinearSegmentedColormap.from_list("s", ["#f3f7fc", "#cfe0f5", "#94bbe9", "#4d8edb", "#1f5fb0", "#123c74"])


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


def tests():
    for i in range(1, 15):
        f, a = fig(S, 1.95); n = len(Z[f"CNT_{i}"]); t = np.arange(n); cnt = Z[f"CNT_{i}"]; rate = Z[f"RATE_{i}"]; one = Z[f"ONE_{i}_ICTMTetris"]; tax(a, n)
        if i <= 5:
            tot = rate.sum(1); a.fill_between(t, flow(cnt.sum(1), 60), color=BLUE, alpha=.16, lw=0, label="One run"); a.plot(t, tot, color=BLUE, label="Mean demand")
            a.axhline(.45, color=SUB, lw=1.2, ls=(0, (5, 3)), label="Exit capacity"); a.set_ylim(0, .8); a.set_ylabel("Vehicles per second"); top(a, 3)
        elif i in (6, 7):
            shade(a, i); y = rate if i == 6 else np.stack([flow(cnt[:, b], 45) for b in range(3)], 1)
            for b, c in ((1, GREY), (2, "#7d838c"), (0, BLUE)): a.plot(t, y[:, b], color=c, label=f"B{b + 1}", lw=2 if b == 0 else 1.4)
            a.set_ylim(0, .5); a.set_ylabel("Vehicles per second"); top(a, 4)
        elif i == 8:
            a.set_xlim(-.6, 2.6); a.bar(range(3), [25, 15, 10], .34, color=BLUE, label="T8"); a.plot(range(3), [0, 0, 0], "o", color=SUB, ms=6, clip_on=False, zorder=5, label="All other tests"); a.set_xticks(range(3), ["B1", "B2", "B3"])
            [a.text(x, v + 1, v, ha="center", fontsize=8) for x, v in enumerate((25, 15, 10))]; a.set_ylim(0, 30); a.set_xlabel("Approach"); a.set_ylabel("Queue at 0 s (veh)"); top(a, 2)
        elif i in (9, 10):
            full, br, who = (.65, .5, "B1") if i == 9 else (.45, .2, "B4 exit"); shade(a, i); lo, hi = WIN[i]; y = np.where((t >= lo) & (t < hi), full * br, full)
            a.axhline(full, color=SUB, lw=1.2, ls=(0, (5, 3)), label="Normal"); a.step(t, y, color=BLUE, where="post", label=f"{who} capacity"); a.set_ylim(0, .8); a.set_ylabel("Vehicles per second"); a.text((lo + hi) / 2, full * br + .04, f"{full * br:.3f}".rstrip("0"), ha="center"); top(a, 3)
        elif i == 11:
            shade(a, i); b = cnt[:, 1]; a.plot(t, np.cumsum(b), color=BLUE, label="B2 arrivals"); ev = np.flatnonzero(b >= 8); a.plot(ev, np.cumsum(b)[ev], "o", ms=5.5, color=BLUE, mec="white", mew=1, label="Platoon of 8")
            a.set_ylabel("Vehicles arrived"); a.set_ylim(0, 120); top(a, 3)
        elif i in (12, 13):
            if i == 12: shade(a, i, "Frozen")
            a.plot(t, one[:, 7], color=GREY, lw=1.1, label="Camera"); a.plot(t, one[:, 0], color=BLUE, lw=1.3, label="True queue"); a.set_ylabel("B1 queue (veh)"); a.set_ylim(0, 12 if i == 13 else None); top(a, 3)
        else:
            shade(a, i, "Lamp off"); a.plot(t, one[:, 2], color=BLUE, label="B3 queue"); g = one[:, 6] > .5; a.fill_between(t, -1.0, -.25, where=g, color=AQ, lw=0, label="B3 green", step="post"); a.set_ylim(-1.2, 9); a.set_yticks([0, 3, 6, 9]); a.set_ylabel("Vehicles"); top(a, 3)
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
    a.legend(handles=[Line2D([], [], color=ORA, lw=2.4, label="Event")], loc="lower left", bbox_to_anchor=(-.01, .985)); save(f, "sitra_carpet")


VG = [("v1", "v1"), ("v2", "v2"), ("v3", "v3"), ("v4", "v4, v5, v6"), ("v7", "v7"), ("v8", "v8"), ("v9", "v9"), ("v10", "v10"), ("v11", "v11"), ("v12", "v12"), ("v13", "v13"), ("v14", "v14"), ("final", "Final")]


def versions():
    s = UN8[:, 0]; x = np.arange(14)
    for k, l in VG:
        f, a = fig(S, 1.95); v = VU[:, VN.index(k)]
        for i in x: a.plot([i, i], [s[i], v[i]], color="#d5d8dc" if v[i] <= s[i] else "#efb3b5", lw=3.4, zorder=1)
        a.plot(x, s, "o", ms=5.6, color=BLUE, mec="white", mew=.9, label="SITRA MPC"); a.plot(x, v, "o", ms=5.6, color=ORA, mec="white", mew=.9, label=l)
        a.set_yscale("log"); a.yaxis.set_major_locator(FixedLocator([10, 20, 50, 100])); a.yaxis.set_minor_locator(NullLocator()); a.yaxis.set_major_formatter(FuncFormatter(lambda q, _: f"{q:.0f}")); a.set_ylim(7.5, 210)
        a.set_xticks(x, [str(i + 1) for i in x]); a.set_xlabel("Test T1 to T14"); a.set_ylabel("Delay (s/veh)"); top(a, 2)
        a.text(1, 1.03, f"mean {v.mean():.1f} s", transform=a.transAxes, ha="right", va="bottom", fontsize=8, fontweight="semibold"); save(f, f"version_{k}")
    M = np.column_stack([s, VU]); cells(M, ["SITRA\nMPC"] + VN, M / VU.min(1, keepdims=True), "heat_versions", "Delay ÷ best version", sep=[.5], bold=np.column_stack([np.zeros(14, bool), VU == VU.min(1, keepdims=True)]))
    cols = [k for k, _ in VG]; X = VU[:, [VN.index(k) for k in cols]]; n = len(cols); Wn = np.array([[(X[:, i] < X[:, j] - 1e-3).sum() for j in range(n)] for i in range(n)])
    f, a = fig(W, 3.9); im = a.imshow(np.ma.masked_array(Wn, np.eye(n, dtype=bool)), cmap=SEQ, vmin=0, vmax=14, aspect="auto")
    for i in range(n):
        for j in range(n): a.text(j, i, "·" if i == j else Wn[i, j], ha="center", va="center", fontsize=8, color="white" if Wn[i, j] > 8 and i != j else INK)
    lab = ["v4–6" if k == "v4" else k for k in cols]; a.set_xticks(range(n), lab); a.set_yticks(range(n), lab); a.set_xlabel("Tests won against this version"); a.set_ylabel("Version"); gaps(a, n, n); cb = f.colorbar(im, ax=a, fraction=.035, pad=.015); cb.outline.set_visible(False); cb.set_label("Tests won (of 14)"); save(f, "version_matrix")
    f, a = fig(W, 2.6); k = ["SITRA\nMPC"] + VN; u = np.r_[s.mean(), VU.mean(0)]; tt = np.r_[TU8[:, 0].mean(), VT.mean(0)]; x = np.arange(len(k))
    a.bar(x, u, .8, color=[BLUE] + ["#f2b394"] * (len(VN) - 1) + [ORA]); a.plot(x, tt, "o", ms=6, mfc="white", mec=INK, mew=1.2, label="Tuning seeds"); h, l = a.get_legend_handles_labels()
    act = UN8[:, 2].mean(); a.axhline(act, color=SUB, lw=1.3, ls=(0, (5, 3)), zorder=3); a.text(len(k) - .45, act + .7, f"Actuated {act:.1f}", ha="right", fontsize=8)
    [a.text(i, .8, f"{q:.1f}", ha="center", color="white" if i in (0, len(k) - 1) else INK, fontsize=8, fontweight="semibold") for i, q in enumerate(u)]; a.set_xticks(x, k); a.set_ylim(0, 48); a.set_ylabel("Mean delay of 14 tests (s/veh)"); a.set_xlabel("Controller version")
    a.legend(handles=[Patch(color=BLUE, label="SITRA MPC"), Patch(color="#f2b394", label="Tetris versions"), Patch(color=ORA, label="Final"), h[0]], loc="lower left", bbox_to_anchor=(-.01, .985), ncol=4); save(f, "bar_versions")


def gaps(a, nx, ny):
    a.grid(False); a.set_xticks(np.arange(-.5, nx), minor=True); a.set_yticks(np.arange(-.5, ny), minor=True); a.grid(which="minor", color="white", lw=2); a.tick_params(which="both", length=0); [q.set_visible(False) for q in a.spines.values()]


def cells(M, cols, R, name, cl, sep=(), bold=None, rows=None):
    f, a = fig(W, 4.25); im = a.imshow(R, cmap=SEQ, norm=LogNorm(1, 3), aspect="auto")
    for i in range(M.shape[0]):
        for j in range(M.shape[1]): a.text(j, i, f"{M[i, j]:.1f}" if M[i, j] < 99.95 else f"{M[i, j]:.0f}", ha="center", va="center", fontsize=7.4, color="white" if R[i, j] > 2.05 else INK, fontweight="bold" if bold is not None and bold[i, j] else "normal")
    a.set_xticks(range(len(cols)), cols); a.set_yticks(range(14), [f"T{i + 1}  {TN[i]}" for i in range(14)]); a.xaxis.tick_top(); a.tick_params(axis="x", labelcolor=INK); a.tick_params(axis="y", labelcolor=INK); gaps(a, len(cols), 14); [a.axvline(q, color="white", lw=7) for q in sep]
    cb = f.colorbar(im, ax=a, fraction=.03, pad=.012, extend="max", ticks=[1, 1.5, 2, 3]); cb.ax.minorticks_off(); cb.ax.set_yticklabels(["1", "1.5", "2", "3"]); cb.outline.set_visible(False); cb.set_label(cl); save(f, name)


def results():
    for i in range(1, 15):
        f, a = fig(S, 2.12)
        if i in WIN: shade(a, i)
        for c in C8:
            hi = c in ("SITRA", "Actuated", "ICTMTetris"); q = smooth(Z[f"TR_{i}_{c}"]); a.plot(q, color=CO[c], lw=2 if c == "ICTMTetris" else 1.5 if hi else .8, zorder=4 if c == "ICTMTetris" else 3 if hi else 2, alpha=1 if hi else .75)
        tax(a, len(q)); a.set_ylim(0, None); a.set_ylabel("Queue, B1 to B3 (veh)")
        hs = [Line2D([], [], color=BLUE, label="SITRA MPC"), Line2D([], [], color=AQ, label="Actuated"), Line2D([], [], color=ORA, lw=2.2, label="ICTM-Tetris"), Line2D([], [], color=GREY, lw=1, label="Others")]
        a.legend(handles=hs, loc="lower left", bbox_to_anchor=(-.02, .985), ncol=4, borderaxespad=.1, fontsize=7, columnspacing=.8, handlelength=1); save(f, f"queue_T{i:02d}")
        f, a = fig(S, 2.12); u, t = UN8[i - 1], TU8[i - 1]; o = np.argsort(u); m = max(u.max(), t.max())
        a.barh(range(8), u[o], .6, color=[CO[C8[j]] for j in o]); a.plot(t[o], range(8), "o", ms=4.6, mfc="white", mec=INK, mew=1); a.set_yticks(range(8), [LB[C8[j]] for j in o]); a.tick_params(axis="y", labelcolor=INK); a.invert_yaxis(); a.grid(axis="y", visible=False); a.grid(axis="x", visible=True)
        [a.text(max(u[j], t[j]) + m * .03, y, f"{u[j]:.1f}", va="center", fontsize=7.5) for y, j in enumerate(o)]; a.set_xlim(0, m * 1.14); a.set_xlabel("Mean delay (s/veh)")
        a.legend(handles=[Patch(color=GREY, label="Unseen seeds" if i != 6 else "Fixed arrivals"), Line2D([], [], ls="", marker="o", mfc="white", mec=INK, ms=4.6, label="Tuning seeds" if i != 6 else "Same run")], loc="lower left", bbox_to_anchor=(-.02, .985), ncol=2, borderaxespad=.1); save(f, f"bar_T{i:02d}")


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
    f, a = fig(W, 1.75); g = [Z["ONE_6_SITRA"][:, 4:7], Z["ONE_6_ICTMTetris"][:, 4:7]]; bc = [BLUE, "#8fb9ea", "#143f75"]; a.axvspan(200, 400, color=SHADE, lw=0, zorder=0)
    for y, G in enumerate(g):
        for b in range(3):
            on = np.flatnonzero(np.diff(np.r_[0, G[:, b] > .5, 0])); a.broken_barh([(p, q - p) for p, q in on.reshape(-1, 2)], (y - .34, .68), color=bc[b], lw=0)
    a.set_yticks([0, 1], ["SITRA MPC", "ICTM-Tetris"]); a.tick_params(axis="y", labelcolor=INK); a.invert_yaxis(); a.grid(False); a.set_xlim(0, 600); a.set_xlabel("Time (s)"); a.legend(handles=[Patch(color=c, label=f"B{i + 1} green") for i, c in enumerate(bc)] + [Patch(color=SHADE, label="Surge on B1")], loc="lower left", bbox_to_anchor=(-.01, .985), ncol=4); save(f, "green_barcode")
    for n_, G in zip(("SITRA", "ICTM"), g): print(n_, "greens in T6", [int((np.diff(np.r_[0, G[:, b] > .5]) == 1).sum()) for b in range(3)], "green s", G.sum(0))
    B = f"{ROOT}/Results/BlockTetris"; RS = json.load(open(f"{B}/resco/results.json"))["table"]
    P = [("Corridor, peak (no police)", 100 * (452 / 487 - 1)), ("Corridor, heavy (no police)", 100 * (807 / 878 - 1)), ("Corridor, peak", 100 * (423 / 487 - 1)), ("Corridor, heavy", 100 * (785 / 878 - 1)), ("Full city", 100 * (283 / 417 - 1))]
    P += [("RESCO " + m, 100 * (RS[m]["ICTM-Tetris"]["mean"] / min(RS[m][c]["mean"] for c in ("SUMO-static", "Actuated", "MaxPressure")) - 1)) for m in RS]; print([(p, round(v, 1)) for p, v in P])
    f, a = fig(W, 3.1); y = np.arange(len(P)); v = np.array([p[1] for p in P]); [a.plot([0, q], [i, i], color=ORA if q < 0 else GREY, alpha=.45, lw=5) for i, q in enumerate(v)]; a.scatter(v, y, s=75, color=[ORA if q < 0 else "#7d838c" for q in v], ec="white", lw=1.2, zorder=3); a.axvline(0, color=INK, lw=1)
    [a.text(q + (2.4 if q >= 0 else -2.4), i, ("0%" if abs(q) < .5 else f"{q:+.0f}%".replace("-", "−")), va="center", ha="left" if q >= 0 else "right", fontsize=8) for i, q in enumerate(v)]; a.set_yticks(y, [p[0] for p in P]); a.tick_params(axis="y", labelcolor=INK); a.invert_yaxis(); a.grid(axis="y", visible=False); a.grid(axis="x"); a.set_xlim(min(v) - 14, max(v) + 14); a.set_xlabel("Change against the best rival (%), negative is better for ICTM-Tetris")
    a.legend(handles=[Line2D([], [], ls="", marker="o", ms=8, color=ORA, label="ICTM-Tetris better"), Line2D([], [], ls="", marker="o", ms=8, color="#7d838c", label="Rival better or equal")], loc="lower left", bbox_to_anchor=(-.01, .985), ncol=2); save(f, "networks")


if __name__ == "__main__":
    tests(); sitra(); versions(); results(); overall(); print(len(os.listdir(OUT)), "figures")
