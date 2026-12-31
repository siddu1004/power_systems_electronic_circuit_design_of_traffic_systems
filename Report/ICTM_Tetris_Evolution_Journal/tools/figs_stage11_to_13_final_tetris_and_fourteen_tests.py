"""Stages 11-13: back on the SITRA bench, the 14 tests one by one, final hardware run; plus the timeline."""
from evo_common import *
Z = np.load(f"{DATA}/bench_T1_T14_rerun.npz"); T, U = Z["tuning"], Z["unseen"]; NM = list(Z["names"])
VER = ["v3core", "v13", "v14a", "v14", "final"]; VL = ["v3 core", "v13", "v13 + learned\narrivals", "v14", "final"]; iv = [NM.index(v) for v in VER]
VCOL = ["#f3dfb5", "#f0cf8a", "#eec267", "#ebb233", COL["ICTMTetris"]]
only = sys.argv[1:] or ["0", "11", "12", "13"]
SH = ["SITRA", "Webster", "Actuated", "Max-P.", "SOTL", "Cycle MP", "Cap. BP", "ICTM-T."]
if "0" in only:
    S = "stage_00_the_whole_journey"
    fig = plt.figure(figsize=(W, 8.3)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_axis_off(); ax.set_xlim(0, 100); ax.set_ylim(0, 124)
    IT = [("1–6 Sep", "The idea", "traffic ↔ circuit dictionary, project website", "#dbe7f7"), ("9 Nov", "SITRA MPC and three rivals", "first controller; Actuated beats it on delay", "#dbe7f7"),
          ("9 Nov", "Simscape circuit, S5 to S7", "queues become capacitor voltages, µV error", "#dcefe3"), ("9 Nov", "14 tests, T1–T14", "recovery metric rewritten; fault injector", "#dcefe3"),
          ("by 13 Nov", "Tetris v1", "gridlock: 640 s against 205 s for fixed time", "#f7d9d6"), ("by 13 Nov", "Tetris v2", "11 holes fixed: 110 s", "#fdf0cf"),
          ("by 13 Nov", "Tetris v3", "survives overload; first win over Actuated", "#fdf0cf"), ("by 13 Nov", "v4, v5, v6", "prediction, blind junctions, real 60 m CCTV", "#fdf0cf"),
          ("by 13 Nov", "v7 and v7-final", "Coimbatore twin; 120 s guarantee, police", "#fdf0cf"), ("13 Nov", "SUMO reality check", "our 2–3× lead shrinks to 5–8 %", "#f7d9d6"),
          ("13 Nov", "v8 and v9", "back-pressure lost; dynamic green hurt", "#f7d9d6"), ("13 Nov", "v10 to v13 = ICTM-Tetris", "−13 % corridor, −32 % full city", "#fdf0cf"),
          ("2 Dec", "v14 on the SITRA bench", "learns arrivals and camera noise: 27.66 s", "#fdf0cf"), ("21 Dec", "Final, eight controllers", "three new rivals, retune: 26.82 s, 14 of 14", "#fbdc8f")]
    ax.plot([19, 19], [4, 121], color="#444", lw=2.5)
    for i, (d, t, s, c) in enumerate(IT):
        y = 117 - i * 8.6; ax.plot(19, y, "o", ms=11, mfc=c, mec="#444", mew=1.4); ax.text(16.5, y, d, ha="right", va="center", fontsize=9.5)
        ax.add_patch(FancyBboxPatch((23, y - 3.2), 75, 6.4, boxstyle="round,pad=0.02,rounding_size=1", fc=c, ec="#888", lw=.8)); ax.text(24.5, y + 1.15, t, va="center", fontsize=10, fontweight="bold"); ax.text(24.5, y - 1.55, s, va="center", fontsize=9)
    save(fig, S, "timeline_of_the_project_from_the_first_idea_to_the_final_ictm_tetris")
if "11" in only:
    S = "stage_11_back_to_the_sitra_bench_v3_core_v13_v14_final"
    fig, axs = plt.subplots(1, 2, figsize=(W, 3.3), sharey=True, gridspec_kw=dict(wspace=.08))
    for a, M, ti in zip(axs, (T, U), ("(a) Tuning seeds 101–105", "(b) Unseen seeds 201–210")):
        v = M.mean(0)[iv]; a.bar(range(5), v, color=VCOL, width=.7); barlab(a, range(5), v, "{:.2f}", 9)
        b = min(M.mean(0)[[NM.index(c) for c in C8[:7]]]); a.axhline(b, color="#444", ls="--", lw=1); a.text(4.45, b + .08, f"best rival {b:.2f}", ha="right", va="bottom", fontsize=9); a.set_xticks(range(5), VL, fontsize=8.3, rotation=30, ha="right"); a.set_ylim(24, 33); a.set_title(ti); a.grid(axis="x", visible=False)
    axs[0].set_ylabel("Mean delay over T1–T14 (s/veh)\naxis starts at 24"); save(fig, S, "mean_delay_from_v3_core_to_v13_to_v14_to_final_on_tuning_and_unseen_seeds")
    fig, axs = plt.subplots(1, 2, figsize=(W, 5.0), sharey=True, gridspec_kw=dict(wspace=.06))
    for a, M, ti in zip(axs, (T, U), ("(a) Tuning seeds", "(b) Unseen seeds")): heat(a, M[:, iv], [v.replace("\n", " ") for v in VL], [f"T{i+1} {TN[i]}" for i in range(14)], "{:.1f}", cmap="YlOrBr", vmax=110, fs=8.6); a.set_title(ti)
    axs[1].tick_params(labelleft=False); save(fig, S, "delay_of_every_tetris_version_in_every_test_T1_to_T14")
    AB = rows(f"{J}/ablation_matlab.csv"); nm = {"adaptGmin": "adaptive minimum green", "rateScore": "discharge rate in the score", "adaptR": "learned camera noise", "learnTime": "learned arrivals", "clearExt": "clearance extension", "faultDetect": "lamp-fault detection", "platoonHold": "platoon hold", "special": "special mode", "police": "police officers", "alert": "alerts"}
    AB.sort(key=lambda r: -float(r["DeltaTuning_s"])); y = np.arange(len(AB)); fig, a = plt.subplots(figsize=(W, 4.0))
    for k, o, c, l in (("DeltaTuning_s", -.19, "#9ecae1", "tuning seeds"), ("DeltaUnseen_s", .19, COL["ICTMTetris"], "unseen seeds")):
        v = [float(r[k]) for r in AB]; a.barh(y + o, v, .37, color=c, label=l)
        for i, u in enumerate(v): a.text(max(u, 0) + .015, i + o, f"{u:+.2f}", va="center", fontsize=8)
    a.set_yticks(y, [nm[r["Switch"]] for r in AB]); a.invert_yaxis(); a.axvline(0, color="k", lw=.7); a.set_xlabel("Extra delay when the part is switched off (s/veh)"); a.legend(loc="lower right"); a.grid(axis="y", visible=False); save(fig, S, "what_each_part_of_the_final_controller_is_worth_on_the_sitra_bench")
if "12" in only:
    S = "stage_12_the_fourteen_tests_one_by_one"; BCs = {(r["Scenario"], norm(r["Controller"])): r for r in rows(f"{J}/baseline_comparison_8ctrl.csv")}
    import re
    for i in range(14):
        n = 600 if i in (5, 6) else 900; slug = re.sub(r"[^a-z0-9]+", "_", TN[i].lower().replace("b1", "B1".lower())).strip("_")
        fig, axs = plt.subplots(3, 1, figsize=(W, 7.4), sharex=True, gridspec_kw=dict(hspace=.3, height_ratios=[1.5, 1.05, .75]))
        for c in C8: axs[0].plot(Z[f"TR_{i+1}_{c}"], color=COL[c], label=LBL[c], lw=2.4 if c == "ICTMTetris" else 1.1, zorder=5 if c == "ICTMTetris" else 2)
        axs[0].set_title("(a) Queue on B1–B3, " + ("single deterministic run" if i == 5 else "mean of five seeds")); axs[0].set_ylabel("Vehicles")
        o = Z[f"ONE_{i+1}_ICTMTetris"]
        for k in range(4): axs[1].plot(o[:, k], color=BC[k], label=BN[k], lw=1.1)
        axs[1].set_title("(b) ICTM-Tetris, queue of each branch, one run"); axs[1].set_ylabel("Vehicles"); axs[1].set_ylim(0, max(1, o[:, :4].max()) * 1.38); axs[1].legend(ncol=4, loc="upper center", fontsize=8, columnspacing=.9, handlelength=1.1)
        for k in range(3): axs[2].fill_between(range(len(o)), k * 1.2, k * 1.2 + o[:, 4 + k], step="post", color=BC[k], lw=0)
        axs[2].set_yticks([.5, 1.7, 2.9], ["B1", "B2", "B3"]); axs[2].set_title("(c) ICTM-Tetris, greens in the same run"); axs[2].set_xlabel("Time (s)"); axs[2].set_xlim(0, n); axs[2].grid(axis="y", visible=False)
        w = WIN.get(i + 1, (0, 900) if i == 12 else None)
        if w: [a.axvspan(*w, color="#f3d9d4", alpha=.5, lw=0, zorder=0) for a in axs]
        legend_top(fig, *axs[0].get_legend_handles_labels(), y=.915); save(fig, S, f"T{i+1:02d}_{slug}_queues_of_eight_controllers_and_greens_of_ictm_tetris")
        rec = i >= 4; fig, axs = plt.subplots(1, 2, figsize=(W, 3.5), gridspec_kw=dict(wspace=.28, width_ratios=[1.75, 1])); a = axs[0]; x = np.arange(8)
        a.bar(x - .2, T[i, :8], .39, color=[COL[c] for c in C8]); a.bar(x + .2, U[i, :8], .39, color=[COL[c] for c in C8], alpha=.45)
        for xx, v in zip(x, T[i, :8]): a.text(xx - .2, v, f"{v:.1f}", ha="center", va="bottom", fontsize=8, rotation=90)
        for xx, v in zip(x, U[i, :8]): a.text(xx + .2, v, f"{v:.1f}", ha="center", va="bottom", fontsize=8, rotation=90)
        a.set_xticks(x, SH, rotation=40, ha="right"); a.set_ylabel("Mean delay (s/veh)"); a.margins(y=.2); a.grid(axis="x", visible=False); a.set_title("(a) Eight controllers\nsolid: tuning, pale: unseen seeds" if i != 5 else "(a) Eight controllers\ndeterministic: both bars equal", fontsize=9.5)
        a = axs[1]; a.plot(range(5), T[i, iv], "o-", color="#b87800", label="tuning"); a.plot(range(5), U[i, iv], "s--", color="#555", label="unseen", ms=5); a.set_xticks(range(5), ["v3 core", "v13", "+ arrivals", "v14", "final"], rotation=40, ha="right"); a.margins(y=.25); a.legend(fontsize=8.5); a.set_title("(b) Tetris version\nby version (s/veh)", fontsize=9.5)
        save(fig, S, f"T{i+1:02d}_{slug}_mean_delay_of_eight_controllers_and_of_every_tetris_version")
if "13" in only:
    S = "stage_13_final_run_eight_controllers_and_hardware"; TL = [f"T{i+1} {TN[i]}" for i in range(14)]
    for M, n in ((T, "tuning"), (U, "unseen")):
        M8 = np.vstack([M[:, :8], M[:, :8].mean(0)]); fig, a = plt.subplots(figsize=(W, 5.4)); im = heat(a, M8, [LBL[c] for c in C8], TL + ["MEAN"], "{:.1f}", vmax=100, fs=8.8); a.axhline(13.5, color="white", lw=4); cb = fig.colorbar(im, ax=a, fraction=.04, pad=.02); cb.set_label("Mean delay (s/veh), bold = best"); save(fig, S, f"final_result_mean_delay_of_eight_controllers_in_all_fourteen_tests_on_{n}_seeds")
    PS = rows(f"{J}/baseline_runs_per_seed_8ctrl_unseen.csv"); fig, axs = plt.subplots(5, 3, figsize=(W, 9.6), gridspec_kw=dict(hspace=.35, wspace=.3)); L_ = [i for i in range(14) if i != 5]
    for a, i in zip(axs.flat, L_):
        d = [[float(r["AvgDelay_s"]) for r in PS if r["Scenario"] == f"T{i+1}" and norm(r["Controller"]) == c] for c in C8]
        b = a.boxplot(d, widths=.65, patch_artist=True, medianprops=dict(color="k"), flierprops=dict(ms=2.5)); [p.set_facecolor(COL[c]) for p, c in zip(b["boxes"], C8)]; a.set_xticks([]); a.grid(axis="x", visible=False); a.set_title(f"T{i+1} {TN[i]}", fontsize=8.8)
    for a in axs.flat[13:]: a.set_axis_off()
    for a in axs[:, 0]: a.set_ylabel("s/veh")
    axs.flat[13].legend(patches([COL[c] for c in C8]), [LBL[c] for c in C8], ncol=2, loc="center left", bbox_to_anchor=(-.05, .5)); save(fig, S, "spread_of_delay_over_ten_unseen_seeds_for_every_controller_and_test")
    R = {(r["Scenario"], norm(r["Controller"])): r for r in rows(f"{J}/baseline_comparison_8ctrl.csv")}
    for k, n, l, vm in (("ClearTime_s", "recovery_time_after_congestion_of_eight_controllers_T5_to_T14", "Recovery time (s), – = never recovered", 500), ("ExcessVehS", "excess_queue_after_congestion_of_eight_controllers_T5_to_T14", "Excess queue (veh·s)", 6000)):
        M = np.array([[float(R[f"T{i}", c][k]) for c in C8] for i in range(5, 15)]); fig, a = plt.subplots(figsize=(W, 4.3)); im = heat(a, M, [LBL[c] for c in C8], TL[4:], vmax=vm, fs=8.8)
        cb = fig.colorbar(im, ax=a, fraction=.04, pad=.02); cb.set_label(l); save(fig, S, n)
    PH = rows(f"{J}/controller_clearance_physical_8ctrl.csv"); od = list(dict.fromkeys(r["Scenario"] for r in PH)); M = np.array([[1e6 * float(next(r for r in PH if r["Scenario"] == s and norm(r["Controller"]) == c)["MaxErr_V"]) for c in C8] for s in od])
    fig, a = plt.subplots(figsize=(W, 3.8)); im = heat(a, M, [LBL[c] for c in C8], [TL[i - 1] for i in (5, 6, 7, 8, 9, 10, 11, 14)], "{:.1f}", cmap="Blues", vmin=0, vmax=10, bold=""); cb = fig.colorbar(im, ax=a, fraction=.04, pad=.02); cb.set_label("Largest voltage error (µV)"); save(fig, S, "sixty_four_simscape_runs_largest_voltage_error_in_microvolts")
    for t_ in ("T6", "T9"):
        fig, axs = plt.subplots(4, 2, figsize=(W, 7.8), sharex=True, sharey=True, gridspec_kw=dict(hspace=.35, wspace=.08))
        for a, c in zip(axs.flat, C8):
            q = mat(f"{J}/simulink_exports/{c}_{t_}.mat")["qRef"]
            for k in range(4): a.plot(q[:, 0], q[:, k + 1], color=BC[k], lw=1.1, label=BN[k])
            a.axvspan(200, 400, color="#f3d9d4", alpha=.5, lw=0); a.set_title(LBL[c]); a.set_xlim(0, q[-1, 0])
        for a in axs[:, 0]: a.set_ylabel("V  (= veh)")
        for a in axs[-1]: a.set_xlabel("Time (s)")
        legend_top(fig, *axs[0, 0].get_legend_handles_labels(), y=.915); save(fig, S, f"capacitor_voltages_of_all_four_branches_for_eight_controllers_in_{t_}_" + ("B1_surge" if t_ == "T6" else "incident_on_B1"))
    q = mat(f"{J}/simulink_exports/ICTMTetris_T6.mat"); Q = q["qRef"]; g = q["gates"]; t = Q[:, 0]; cap = [.65, .35, .25, .45]
    fig, axs = plt.subplots(3, 1, figsize=(W, 6.0), sharex=True, gridspec_kw=dict(hspace=.36)); I = np.zeros((len(t), 3))
    for k in range(3): I[:, k] = np.minimum(cap[k], Q[:, k + 1]) * g[:, k + 1]; axs[1].plot(t, I[:, k], color=BC[k], lw=1); axs[0].plot(t, Q[:, k + 1], color=BC[k], label=BN[k])
    axs[0].plot(t, Q[:, 4], color=BC[3], ls="--", label=BN[3]); axs[0].legend(ncol=4, loc="upper left", fontsize=8.2, columnspacing=.9); axs[0].set_ylim(0, 8.6); axs[0].set_title("(a) Capacitor voltages"); axs[0].set_ylabel("V"); axs[1].set_title("(b) Discharge current of the three approaches"); axs[1].set_ylabel("A")
    axs[2].plot(t, .5 * (Q[:, 1:4] ** 2).sum(1), color="#1f4fbf"); axs[2].set_title("(c) Energy stored on B1–B3, ½ΣCv²"); axs[2].set_ylabel("J"); axs[2].set_xlabel("Time (s)"); axs[2].set_xlim(0, 600); [a.axvspan(200, 400, color="#f3d9d4", alpha=.5, lw=0) for a in axs]
    save(fig, S, "ictm_tetris_in_the_circuit_voltages_currents_and_stored_energy_in_the_surge_test_T6")
    pe = {norm(r["Controller"]): r for r in rows(f"{J}/pe_8ctrl_summary.csv")}; fig, axs = plt.subplots(2, 2, figsize=(W, 5.6), gridspec_kw=dict(hspace=.62, wspace=.28)); x = np.arange(8)
    for a, k, ti, f in zip(axs.flat, ("PeakSumVc_V", "PeakStoredEnergy_J", "GateSwitchEvents", "CumConductionLoss_J"), ("(a) Peak ΣvC, B1–B3 (V)", "(b) Peak stored energy (J)", "(c) Gate switching events", "(d) Conduction loss (J)"), ("{:.1f}", "{:.0f}", "{:.0f}", "{:.2f}")):
        v = [float(pe[c][k]) for c in C8]; a.bar(x, v, color=[COL[c] for c in C8]); barlab(a, x, v, f); a.set_xticks(x, SH, rotation=40, ha="right"); a.set_title(ti); a.margins(y=.13); a.grid(axis="x", visible=False)
    save(fig, S, "electrical_effort_of_eight_controllers_peak_voltage_energy_switching_and_loss")
    s = [r for r in rows(f"{J}/fig_s5_s6s7_sensitivity.csv") if r["Controller"] == "ICTMTetris"]; fig, axs = plt.subplots(1, 2, figsize=(W, 2.9), gridspec_kw=dict(wspace=.3))
    for a, k, v, xl, yl, ti in ((axs[0], "ESR_mOhm", "MaxESR_Drop_mV", "Capacitor ESR (mΩ)", "Largest drop (mV)", "(a) Ageing capacitor"), (axs[1], "Ambient_C", "Tj_Peak_C", "Cabinet temperature (°C)", "Peak junction (°C)", "(b) Hot cabinet")):
        d = sorted({(float(r[k]), float(r[v])) for r in s}); a.plot(*zip(*d), "o-", color=COL["ICTMTetris"], ms=7); [a.annotate(f"{q[1]:.1f}", q, (0, 7), textcoords="offset points", ha="center") for q in d]; a.set_xlabel(xl); a.set_ylabel(yl); a.set_title(ti); a.margins(.2)
    save(fig, S, "sensitivity_to_capacitor_ageing_and_cabinet_temperature_with_ictm_tetris")
