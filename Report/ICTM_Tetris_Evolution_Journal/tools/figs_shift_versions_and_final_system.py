"""Three summary chapters: the shift from SITRA MPC to ICTM-Tetris, all versions side by side, and the final system."""
from evo_common import *
Z = np.load(f"{DATA}/bench_T1_T14_rerun.npz"); T, U, NM = Z["tuning"], Z["unseen"], list(Z["names"]); ix = NM.index
TS, UNS = "tuning seeds", "unseen seeds"
St = js(f"{ROOT}/Report/ICTM_Tetris/stats.json"); F13 = "Block-Tetris v13-final"
GREY, GOLD, RED, LGOLD = "#a8a8a8", COL["ICTMTetris"], "#c23b5a", "#f0cf8a"


def box(ax, x, y, w, h, t, s="", fc="#e8f0fa", ec="#1f4f8f", fs=9.5, sf=8.6):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=1.2", fc=fc, ec=ec, lw=1.2))
    ax.text(x + w / 2, y + h * (.76 if s else .5), t, ha="center", va="center", fontweight="bold", fontsize=fs)
    if s: ax.text(x + w / 2, y + h * .34, s, ha="center", va="center", fontsize=sf, linespacing=1.25)


def arrow(ax, a, b, c="#2b3a4a"): ax.annotate("", b, a, arrowprops=dict(arrowstyle="-|>", color=c, lw=1.6, mutation_scale=13, shrinkA=0, shrinkB=0))


def canvas(h, yl): fig = plt.figure(figsize=(W, h)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_axis_off(); ax.set_xlim(0, 100); ax.set_ylim(0, yl); return fig, ax


# ---------------------------------------------------------------- the shift
S = "stage_06b_the_shift_from_sitra_mpc_to_ictm_tetris"
fig, ax = canvas(5.6, 84)
ax.text(25, 81, "SITRA MPC", ha="center", fontweight="bold", fontsize=12, color=COL["SITRA"]); ax.text(75, 81, "ICTM-Tetris", ha="center", fontweight="bold", fontsize=12, color="#b87800")
CH = [("How it thinks", "divides 54 s of green\nin a 63 s cycle", "places the best piece next,\nno cycle"), ("What it counts", "vehicles", "weighted blocks: a bus is\nheavier than a two-wheeler"),
      ("Empty road", "still planned 12 s", "left as soon as it is empty"), ("Camera", "believed as it is", "checked against the count of\nvehicles; a frozen one is ignored"), ("Neighbours", "one junction only", "alarm and prediction\nbetween junctions")]
for i, (k, a, b) in enumerate(CH):
    y = 65 - i * 13; box(ax, 2, y, 39, 10.6, "", fc="#e3ebfa", ec=COL["SITRA"]); ax.text(21.5, y + 5.3, a, ha="center", va="center", fontsize=9.3); box(ax, 59, y, 39, 10.6, "", fc="#fdf0cf", ec="#b87800"); ax.text(78.5, y + 5.3, b, ha="center", va="center", fontsize=9.3)
    ax.text(50, y + 7.6, k, ha="center", va="center", fontsize=9.3, fontweight="bold"); arrow(ax, (43, y + 3.6), (57, y + 3.6))
box(ax, 2, 1, 96, 9, "Kept: queue = capacitor voltage, green = switch, Kirchhoff's law, 14 tests", fc="#dcefe3", ec="#2e9a50", fs=9.6)
save(fig, S, "what_changed_and_what_stayed_when_we_moved_from_sitra_mpc_to_ictm_tetris")

fig, axs = plt.subplots(3, 1, figsize=(W, 6.0), sharex=True, gridspec_kw=dict(hspace=.36, height_ratios=[2, .85, .85]))
for c in ("SITRA", "ICTMTetris"): o = Z[f"ONE_6_{c}"]; axs[0].plot(o[:, :3].sum(1), color=COL[c], lw=2, label=f"{LBL[c]}, mean {o[:, :3].sum(1).mean():.1f} vehicles")
axs[0].set_title("(a) Queue on B1–B3 in the same surge"); axs[0].set_ylabel("Vehicles"); axs[0].set_ylim(0, 18); axs[0].legend(loc="upper left")
for a, c, l in zip(axs[1:], ("SITRA", "ICTMTetris"), "bc"):
    o = Z[f"ONE_6_{c}"]; g = o[:, 4:7]; print(c, "greens", int((np.diff(g, axis=0) > 0).sum()))
    for k in range(3): a.fill_between(range(len(o)), k * 1.2, k * 1.2 + g[:, k], step="post", color=BC[k], lw=0)
    a.set_yticks([.5, 1.7, 2.9], ["B1", "B2", "B3"]); a.set_title(f"({l}) Greens of {LBL[c]}"); a.grid(axis="y", visible=False)
axs[2].set_xlabel("Time (s)"); axs[2].set_xlim(0, 600); [a.axvspan(200, 400, color="#f3d9d4", alpha=.5, lw=0, zorder=0) for a in axs]
save(fig, S, "the_same_surge_controlled_by_sitra_mpc_and_by_the_final_ictm_tetris_T6")

fig, a = plt.subplots(figsize=(W, 5.0)); y = np.arange(14); s_, f_ = U[:, ix("SITRA")], U[:, ix("final")]
for i in y: a.plot([f_[i], s_[i]], [i, i], color="#c9c9c9", lw=3, zorder=1); a.text(s_[i] + 2.2, i, f"−{100 * (1 - f_[i] / s_[i]):.0f} %", va="center", fontsize=9)
a.plot(s_, y, "o", ms=8, color=COL["SITRA"], label="SITRA MPC"); a.plot(f_, y, "o", ms=8, color=GOLD, label="final ICTM-Tetris"); a.set_yticks(y, [f"T{i + 1} {TN[i]}" for i in y]); a.invert_yaxis(); a.set_xlim(0, 160)
a.set_xlabel("Mean delay on unseen seeds (s/veh)"); a.legend(loc="center right"); a.grid(axis="y", visible=False); save(fig, S, "delay_of_sitra_mpc_and_of_the_final_ictm_tetris_in_all_fourteen_tests")
C7, C1, CT_ = St["corridor"]["0.07"]["table"], St["corridor"]["0.1"]["table"], St["city"]["table"]
P = [("14 tests\n(delay, final)", U.mean(0)[ix("SITRA")], U.mean(0)[ix("final")])] + [(l, t["SITRA-MPC"]["mean"], t[F13]["mean"]) for l, t in (("Corridor, peak\n(time loss, v13)", C7), ("Corridor, heavy\n(time loss, v13)", C1), ("Full city\n(time loss, v13)", CT_))]
fig, a = plt.subplots(figsize=(W, 3.4)); x = np.arange(4)
for o, j, c, l in ((-.2, 1, COL["SITRA"], "SITRA MPC"), (.2, 2, GOLD, "ICTM-Tetris")): v = [100 * p[j] / p[1] for p in P]; a.bar(x + o, v, .38, color=c, label=l); [a.text(xx + o, vv + 1.5, f"{p[j]:.1f} s", ha="center", fontsize=9) for xx, vv, p in zip(x, v, P)]
print([(p[0], round(p[1], 1), round(p[2], 1), round(100 * (1 - p[2] / p[1]), 1)) for p in P])
a.set_xticks(x, [p[0] for p in P], fontsize=8.6); a.set_ylabel("Relative to SITRA MPC (%)"); a.set_ylim(0, 128); a.legend(ncol=2, loc="upper right"); a.grid(axis="x", visible=False); save(fig, S, "sitra_mpc_against_ictm_tetris_from_one_junction_to_the_whole_city")

# ---------------------------------------------------------------- all versions
S = "stage_11b_all_versions_side_by_side"
TB = js(f"{B}/results.json")["table"]; G = js(f"{B}/circuit/summary.json"); r3 = js(f"{B}/realtime/results_3.json")["table"]; t13 = js(f"{B}/sumo_tune/tune_results_v13.json")["table"]
tw = {}; [tw.setdefault(k.split("|")[1], []).append(v["delay"]) for k, v in r3.items()]; tw = {k: np.mean(v) for k, v in tw.items()}; su = {k: np.mean(list(v.values())) for k, v in t13.items()}
E_ = js(f"{B}/estimator/results.json")
PN = [("(a) Five junctions, normal day: delay (s)", [("Fixed 40 s", TB["S0|Fixed-40"]["avg_delay_s"][0], GREY), ("Tetris v1", TB["S0|BT-v1 (spec)"]["avg_delay_s"][0], RED), ("Tetris v2", TB["S0|BT-v2 (fixed)"]["avg_delay_s"][0], LGOLD)]),
      ("(b) Sixteen junctions, 88 faults, overload: delay (s)", [("Fixed 40 s", float(np.dot(G["contingency_by_kind"]["0.16"]["fixed"], [48, 12, 12, 16]) / 88), GREY), ("Tetris v2", None, RED), ("Tetris v3", None, LGOLD)]),
      ("(c) Closed road, 2.9× demand: delay (s)", [("v3 + filter", E_["v3 + Kalman estimator|0.2"]["delay_block"], GREY), ("Tetris v4", E_["v4 (Kalman + 3-level look-ahead)|0.2"]["delay_block"], LGOLD)]),
      ("(d) Coimbatore twin, seven events: delay (s)", [("Actuated", tw["Actuated"], GREY), ("Tetris v3", tw["Block-Tetris v3"], LGOLD), ("Tetris v6", tw["Block-Tetris v6"], LGOLD), ("Tetris v7", tw["Block-Tetris v7"], LGOLD), ("v7-final", tw["Block-Tetris v7-final"], LGOLD)]),
      ("(e) SUMO corridor, tuning seeds: time loss (s)", [("Max-Pressure", su["MaxPressure"], GREY)] + [(l, su[k], c) for l, k, c in (("v7, real camera", "Block-Tetris v7-final (real camera, no estimator)", RED), ("v9", "Block-Tetris v9", RED), ("v10", "Block-Tetris v10", RED), ("v11", "Block-Tetris v11 (unified)", RED), ("v12", "Block-Tetris v12", LGOLD), ("v13", "Block-Tetris v13", LGOLD), ("v13 + tracing", "Block-Tetris v13 (+ v3 HOL)", GOLD))]),
      ("(f) SITRA bench, 14 tests, unseen seeds: delay (s)", [("SITRA MPC", U.mean(0)[ix("SITRA")], COL["SITRA"]), ("best rival", U.mean(0)[:7].min(), GREY), ("v3 core", U.mean(0)[ix("v3core")], LGOLD), ("v13", U.mean(0)[ix("v13")], LGOLD), ("v14", U.mean(0)[ix("v14")], LGOLD), ("final", U.mean(0)[ix("final")], GOLD)])]
for i, k in ((1, "bt"), (2, "bt3")): l, _, c = PN[1][1][i]; PN[1][1][i] = (l, float(np.dot(G["contingency_by_kind"]["0.16"][k], [48, 12, 12, 16]) / 88), c)
fig, axs = plt.subplots(6, 1, figsize=(W, 9.4), gridspec_kw=dict(hspace=.55, height_ratios=[len(p[1]) + .8 for p in PN]))
for a, (ti, d) in zip(axs, PN):
    v = [q[1] for q in d]; a.barh(range(len(d)), v, color=[q[2] for q in d], height=.74); a.set_yticks(range(len(d)), [q[0] for q in d], fontsize=8.8); a.invert_yaxis(); a.set_xlim(0, max(v) * 1.12); a.set_title(ti, fontsize=9.6); a.grid(axis="y", visible=False); a.tick_params(axis="x", labelsize=8)
    [a.text(u + max(v) * .01, i, f"{u:.1f}" if max(v) < 60 else f"{u:.0f}", va="center", fontsize=8.8) for i, u in enumerate(v)]; print(ti, [(q[0], round(float(q[1]), 1)) for q in d])
fig.legend(patches([GREY, RED, LGOLD, GOLD]), ["yardstick", "version that failed or lost here", "version kept", "final"], ncol=4, loc="lower center", bbox_to_anchor=(.5, .895), columnspacing=1.2, handlelength=1.2)
save(fig, S, "every_version_from_v1_to_final_on_the_test_bed_where_it_was_judged")

fig, axs = plt.subplots(4, 1, figsize=(W, 8.6), gridspec_kw=dict(hspace=.5)); VS = [("SITRA", "SITRA MPC", COL["SITRA"], 1.3), ("v3core", "v3 core", "#2e9a50", 1.3), ("v13", "v13", "#7f3fa0", 1.3), ("v14", "v14", "#d9662b", 1.3), ("ICTMTetris", "final", GOLD, 2.4)]
for a, i in zip(axs, (3, 5, 11, 13)):
    for k, l, c, lw in VS: a.plot(smooth(Z[f"TR_{i}_{k}"], 15), color=c, label=l, lw=lw)
    a.set_title(f"T{i} {TN[i - 1]}: " + ", ".join(f"{l} {T[i - 1, ix(k)]:.1f}" for k, l, _, _ in VS) + " s", fontsize=8.2); a.set_ylabel("Vehicles"); a.set_xlim(0, 900); a.set_ylim(0, None)
    if i in WIN: a.axvspan(*WIN[i], color="#f3d9d4", alpha=.5, lw=0, zorder=0)
axs[-1].set_xlabel("Time (s)"); legend_top(fig, *axs[0].get_legend_handles_labels(), 5, .905); save(fig, S, "queue_of_sitra_mpc_v3_v13_v14_and_final_in_four_tests")

# ---------------------------------------------------------------- final system
S = "stage_14_the_final_ictm_tetris_and_its_outputs"
fig, ax = canvas(6.6, 99)
box(ax, 2, 83, 28, 14, "Camera", "sees about 60 m,\nnoisy, may freeze", "#e3ebfa"); box(ax, 36, 83, 28, 14, "Detectors", "count the vehicles\nthat arrive", "#e3ebfa"); box(ax, 70, 83, 28, 14, "Exit road", "how full is it?", "#e3ebfa")
box(ax, 2, 62, 62, 14, "1. Estimate the queue", "count in, count out, then correct with the camera;\ntrust it less when noisy, ignore it when frozen", "#dcefe3", "#2e9a50"); box(ax, 70, 62, 28, 14, "Relay", "alarm at 80 % full,\nreset at 60 %", "#f7d9d6", RED)
box(ax, 2, 41, 62, 14, "2. Learn", "arrival level and trend, discharge current\nof each approach, camera noise", "#dcefe3", "#2e9a50"); box(ax, 70, 41, 28, 14, "Promises", "nobody waits over 120 s\nbefore being next", "#f7d9d6", RED)
box(ax, 2, 20, 62, 14, "3. Score and place the piece", "block weight × waiting age × discharge current,\nreduced when the exit fills", "#fdf0cf", "#b87800"); box(ax, 70, 20, 28, 14, "Fault checks", "no flow for 3 s: leave;\nstuck: call police", "#f7d9d6", RED)
box(ax, 2, 1, 44, 12, "4. Green, 3 s yellow", "7–50 s, up to 75 s if it will clear", "#fbdc8f", "#b87800"); box(ax, 54, 1, 44, 12, "5. MOSFET gates", "5 µs dead time, 24 V signal heads", "#e6dcef", "#7f3fa0")
for a, b in (((16, 83), (16, 76.4)), ((50, 83), (50, 76.4)), ((84, 83), (84, 76.4)), ((33, 62), (33, 55.4)), ((33, 41), (33, 34.4)), ((24, 20), (24, 13.4)), ((46.5, 7), (53.6, 7)), ((70, 27), (64.4, 27)), ((84, 62), (84, 55.4)), ((84, 41), (84, 34.4))): arrow(ax, a, b)
save(fig, S, "how_the_final_ictm_tetris_works_from_camera_to_mosfet_gate_every_second")

RS = js(f"{B}/resco/results.json")["table"]; mp = list(RS); best = [min(RS[m][c]["mean"] for c in ("SUMO-static", "Actuated", "MaxPressure")) for m in mp]; ic = [RS[m]["ICTM-Tetris"]["mean"] for m in mp]
fig, axs = plt.subplots(2, 2, figsize=(W, 6.6), gridspec_kw=dict(hspace=.62, wspace=.42)); a = axs[0, 0]; x = np.arange(8)
SH = ["SITRA", "Webster", "Actuated", "Max-P.", "SOTL", "Cycle MP", "Cap. BP", "ICTM-T."]; v = U.mean(0)[:8]; a.bar(x, v, color=[COL[c] for c in C8]); barlab(a, x, v, "{:.1f}", 8); a.set_xticks(x, SH, rotation=45, ha="right", fontsize=8.3); a.set_title("(a) SITRA bench, 14 tests:\ndelay (s), final version", fontsize=9.5)
for a, t, ti, ks in ((axs[0, 1], C7, "(b) SUMO corridor, 31 signals:\ntime loss (s), v13-final", ["Fixed-40", "SITRA-MPC", "Actuated", "MaxPressure", "Block-Tetris v13-final (no police)", F13]), (axs[1, 0], CT_, "(c) SUMO full city, 333 signals:\ntime loss (s), v13-final", ["Fixed-40", "SITRA-MPC", "Actuated", "MaxPressure", F13])):
    v = [t[k]["mean"] for k in ks]; cc = [{"Fixed-40": GREY, "SITRA-MPC": COL["SITRA"], "Actuated": COL["Actuated"], "MaxPressure": COL["MaxPressure"], F13: GOLD}.get(k, LGOLD) for k in ks]; a.bar(range(len(ks)), v, color=cc); barlab(a, range(len(ks)), v, fs=8.3)
    a.set_xticks(range(len(ks)), [{"Fixed-40": "Fixed 40 s", "SITRA-MPC": "SITRA", "MaxPressure": "Max-P.", F13: "ICTM-T."}.get(k, "no police" if "police" in k else k) for k in ks], rotation=45, ha="right", fontsize=8.3); a.set_title(ti, fontsize=9.5)
a = axs[1, 1]; d = [100 * (i / b - 1) for i, b in zip(ic, best)]; a.barh(range(8), d, color=[GOLD if u < 0 else RED for u in d]); a.set_yticks(range(8), mp, fontsize=8.3); a.invert_yaxis(); a.axvline(0, color="k", lw=.8); a.set_xlim(-82, 88); a.set_title("(d) RESCO: delay against the\nbest rival (%), v13-final", fontsize=9.5)
[a.text(u + (1.2 if u >= 0 else -1.2), i, f"{u:+.0f}", va="center", ha="left" if u >= 0 else "right", fontsize=8.3) for i, u in enumerate(d)]; print("resco", dict(zip(mp, np.round(d, 1))))
for a in axs.flat[:3]: a.grid(axis="x", visible=False); a.margins(y=.13)
save(fig, S, "final_outputs_of_ictm_tetris_on_the_bench_the_corridor_the_city_and_the_public_benchmark")
