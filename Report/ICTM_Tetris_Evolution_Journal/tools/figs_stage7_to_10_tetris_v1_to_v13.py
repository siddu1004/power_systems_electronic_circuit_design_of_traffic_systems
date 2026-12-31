"""Stages 7-9: Tetris v1-v7 in our own simulators, the Coimbatore twin, SUMO v8-v13, RESCO."""
from evo_common import *
import shutil
sys.path.insert(0, ROOT)
S = "stage_07_tetris_v1_to_v3_block_simulator_and_grid"
R = pickle.load(open(f"{DATA}/early_v1_v2_seed1.pkl", "rb")); T = js(f"{B}/results.json")["table"]
SC = [f"S{i}" for i in range(8)]; SN = ["normal\nday", "north\nsurge", "east exit\nblocked", "break-\ndown", "stadium\nrelease", "heavy\nvehicles", "sensor\nfaults", "surge +\nblockage"]
CT = ["Fixed-40", "MaxPressure", "BT-v1 (spec)", "BT-v2 (fixed)"]; CC = {"Fixed-40": "#a8a8a8", "MaxPressure": COL["MaxPressure"], "BT-v1 (spec)": "#c23b5a", "BT-v2 (fixed)": COL["ICTMTetris"]}
CL = {"Fixed-40": "Fixed 40 s", "MaxPressure": "Max-Pressure", "BT-v1 (spec)": "Tetris v1", "BT-v2 (fixed)": "Tetris v2"}
fig, a = plt.subplots(figsize=(W, 3.2))
for c in ("BT-v1 (spec)", "Fixed-40", "BT-v2 (fixed)"): r = R[c, "S0"]; a.plot(np.asarray(r["series_t"]) / 60, smooth(r["series_total"]), color=CC[c], label=CL[c], lw=2)
a.set_xlabel("Time (min)"); a.set_ylabel("Vehicles stored (blocks)"); a.set_ylim(0, None); a.legend(loc="upper left"); save(fig, S, "tetris_v1_gridlocks_on_a_normal_day_while_v2_flows_total_stored_queue")
fig, axs = plt.subplots(3, 1, figsize=(W, 7.6), sharex=True, gridspec_kw=dict(hspace=.22)); x = np.arange(8)
for a, (k, yl, sc) in zip(axs, [("avg_delay_s", "Mean delay (s, log)", 1), ("max_queue_blocks", "Largest queue\n(blocks, log)", 1), ("spillbacks", "Spill-backs per run", 0)]):
    for i, c in enumerate(CT): a.bar(x + (i - 1.5) * .2, [T[f"{s}|{c}"][k][0] for s in SC], .19, yerr=[T[f"{s}|{c}"][k][1] for s in SC], color=CC[c], label=CL[c], error_kw=dict(lw=.8, ecolor="#444"))
    a.set_ylabel(yl); a.grid(axis="x", visible=False)
    if sc: a.set_yscale("log")
axs[-1].set_xticks(x, [f"{s}\n{n}" for s, n in zip(SC, SN)], fontsize=8.5); legend_top(fig, *axs[0].get_legend_handles_labels(), y=.89); save(fig, S, "tetris_v1_and_v2_against_fixed_time_and_max_pressure_in_eight_congestion_scenarios")
inc = ["S1", "S2", "S3", "S4", "S6", "S7"]; x = np.arange(6)
fig, a = plt.subplots(figsize=(W, 3.5))
for i, c in enumerate(["Fixed-40", "MaxPressure", "BT-v2 (fixed)"]):
    v = [T[f"{s}|{c}"]["clear_s"][0] / 60 for s in inc]; a.bar(x + (i - 1) * .27, v, .26, color=CC[c], label=CL[c])
    for xx, u, s in zip(x, v, inc): a.text(xx + (i - 1) * .27, u, f"{T[f'{s}|{c}']['cleared_frac']*8:.0f}/8", ha="center", va="bottom", fontsize=8.2)
a.set_xticks(x, [f"{s}\n{SN[int(s[1])]}" for s in inc]); a.set_ylabel("Minutes to clear"); a.set_ylim(0, 72); a.grid(axis="x", visible=False); legend_top(fig, *a.get_legend_handles_labels(), y=.9); save(fig, S, "minutes_to_clear_after_each_incident_tetris_v2_with_number_of_runs_cleared")
from blocktetris.sim import SCENARIOS
fig, axs = plt.subplots(3, 2, figsize=(W, 7.4), sharex=True, gridspec_kw=dict(hspace=.36, wspace=.22))
for a, s in zip(axs.flat, inc):
    for c in ("Fixed-40", "MaxPressure", "BT-v2 (fixed)"): r = R[c, s]; a.plot(np.asarray(r["series_t"]) / 60, smooth(r["series_total"]), color=CC[c], label=CL[c])
    t0, t1 = SCENARIOS[s].incident; a.axvspan(t0 / 60, t1 / 60, color="#f3d9d4", alpha=.55, lw=0); a.set_title(f"{s} " + SN[int(s[1])].replace("-\n", "").replace("\n", " ")); a.set_xlim(0, 90)
for a in axs[:, 0]: a.set_ylabel("Stored (blocks)")
for a in axs[-1]: a.set_xlabel("Time (min)")
legend_top(fig, *axs[0, 0].get_legend_handles_labels(), y=.92); save(fig, S, "stored_queue_over_time_in_six_incidents_fixed_time_max_pressure_and_tetris_v2")
for s in ("S2", "S7"):
    r = R["BT-v2 (fixed)", s]; Pm = np.asarray(r["series_p"]).T; nm = r["link_names"]; kp = [i for i, n in enumerate(nm) if "IN->" not in n]
    fig, a = plt.subplots(figsize=(W, 4.6)); im = a.imshow(Pm[kp], aspect="auto", cmap="Oranges", vmin=0, vmax=1, extent=[0, 90, len(kp) - .5, -.5], interpolation="nearest")
    a.set_yticks(range(len(kp)), [nm[i].replace("->", " → ").replace("OUT", "exit") for i in kp], fontsize=8.5); a.grid(False); a.set_xlabel("Time (min)")
    for v in SCENARIOS[s].incident: a.axvline(v / 60, color="k", lw=1, ls="--")
    cb = fig.colorbar(im, ax=a, fraction=.04, pad=.02); cb.set_label("Alarm pressure on the road"); save(fig, S, f"pressure_wave_travelling_upstream_from_the_blocked_exit_in_scenario_{s}")
fig, axs = plt.subplots(1, 2, figsize=(W, 3.0), sharey=True, gridspec_kw=dict(wspace=.08)); nms = ["centre", "north", "east", "south", "west"]; jc = ["#1f4fbf", "#d9662b", "#2e9a50", "#e8a100", "#c23b5a"]
for a, c in zip(axs, ("Fixed-40", "BT-v2 (fixed)")):
    r = R[c, "S2"]; Q = np.asarray(r["series_q"]); tt = np.asarray(r["series_t"]) / 60
    for k in range(5): a.plot(tt, smooth(Q[:, k]), color=jc[k], label=nms[k])
    a.axvspan(*[v / 60 for v in SCENARIOS["S2"].incident], color="#f3d9d4", alpha=.55, lw=0); a.set_title(CL[c]); a.set_xlabel("Time (min)"); a.set_xlim(0, 90)
axs[0].set_ylabel("Junction queue (blocks)"); legend_top(fig, *axs[0].get_legend_handles_labels(), 5, .98); save(fig, S, "queue_at_each_of_the_five_junctions_during_the_east_exit_blockage_fixed_time_against_tetris_v2")
fig, a = plt.subplots(figsize=(W, 3.3)); st = R["BT-v1 (spec)", "S0"]["series_tau"]; a.plot([v[0] / 60 for v in st], [v[1][0] for v in st], color=CC["BT-v1 (spec)"], label="v1, one value for all")
st = R["BT-v2 (fixed)", "S0"]["series_tau"]
for k, (n, c) in enumerate(zip(("light", "mixed", "heavy"), ("#e8a100", "#1f4fbf", "#2e9a50"))): a.plot([v[0] / 60 for v in st], [v[1][k] for v in st], color=c, label=f"v2, {n} blocks")
a.axhspan(4.2, 5, color="#bbb", alpha=.5, lw=0, label="true range"); a.axhline(2, color="k", ls="--", lw=1, label="first guess, 2 s"); a.set_xlabel("Time (min)"); a.set_ylabel("Discharge time τ\n(s per weight unit)"); a.set_ylim(1.5, None); legend_top(fig, *a.get_legend_handles_labels(), 3, .9); save(fig, S, "how_v1_and_v2_learn_the_discharge_time_on_the_street")
A = js(f"{B}/ablation.json"); an = dict(rolling="rolling re-placement", hol_aware="head-of-line tracing", partial_exit="partial exit release", max_wait_guard="150 s waiting guard", clean_samples="clean learning samples", tau_per_class="τ per vehicle class", arrivals_in_green="arrivals in green", smart_early_end="smart early end", switch_cost="switching cost", hysteresis="alarm hysteresis", sanity_persist="ghost filter")
M = np.array([[np.mean(A[k][s]) for s in ("S0", "S7", "S6")] for k in ["BT-v2 (fixed)"] + ["BT-abl:" + k for k in an] + ["BT-v1 (spec)"]])
fig, a = plt.subplots(figsize=(W, 4.6)); im = heat(a, M, ["S0 normal day", "S7 surge + blockage", "S6 sensor faults"], ["v2, all fixes"] + ["without " + v for v in an.values()] + ["v1, none of them"], vmax=400, bold="", fs=9); a.set_xticklabels(["S0 normal day", "S7 surge + blockage", "S6 sensor faults"], rotation=0, ha="center"); cb = fig.colorbar(im, ax=a, fraction=.04, pad=.02); cb.set_label("Mean delay (s)"); save(fig, S, "which_of_the_eleven_fixes_mattered_delay_when_each_fix_is_removed_from_v2")
G = js(f"{B}/circuit/summary.json"); gc = [("fixed", "Fixed 40 s", "#a8a8a8"), ("maxp", "Max-Pressure", COL["MaxPressure"]), ("bt", "Tetris v2", "#e9c46a"), ("bt3", "Tetris v3", "#c46f00")]
fig, axs = plt.subplots(1, 2, figsize=(W, 3.1), gridspec_kw=dict(wspace=.3))
for k, l, c in gc:
    if k in G["capacity"]: d = G["capacity"][k]; xx = [float(v) / .069 for v in d]; axs[0].plot(xx, [v[1] * 100 for v in d.values()], "o-", color=c, label=l, ms=4); axs[1].plot(xx, [v[0] for v in d.values()], "o-", color=c, ms=4)
axs[0].set_title("(a) Traffic that gets out"); axs[0].set_ylabel("Share served (%)"); axs[1].set_title("(b) Delay"); axs[1].set_ylabel("Delay (s)")
for a in axs: a.set_xlabel("Demand (× normal)"); a.set_ylim(0, None)
legend_top(fig, *axs[0].get_legend_handles_labels(), y=.99); save(fig, S, "capacity_curve_of_the_sixteen_junction_grid_up_to_four_times_normal_demand")
K = G["contingency_by_kind"]; fig, axs = plt.subplots(3, 1, figsize=(W, 6.8), gridspec_kw=dict(hspace=.5)); x = np.arange(4)
for a, (d, ti) in zip(axs, [("0.069", "(a) Normal demand"), ("0.13", "(b) Heavy demand, 1.9×"), ("0.16", "(c) Overload, 2.3×")]):
    for i, (k, l, c) in enumerate(gc): xx = x + (i - 1.5) * .2; a.bar(xx, K[d][k], .19, color=c, label=l); barlab(a, xx, K[d][k], fs=8.2)
    a.set_xticks(x, ["road closed", "exit blocked", "gate surge ×2.2", "slow approach"]); a.set_title(ti); a.set_ylabel("Delay (s)"); a.margins(y=.13); a.grid(axis="x", visible=False)
legend_top(fig, *axs[0].get_legend_handles_labels(), y=.92); save(fig, S, "eighty_eight_single_faults_on_the_grid_by_fault_type_and_demand_v2_against_v3")

S = "stage_08_tetris_v4_to_v7_prediction_blind_junctions_cctv_police"
E_ = js(f"{B}/estimator/results.json"); V = ["v3 perfect sensors", "v3 raw faulty sensors", "v3 + Kalman estimator", "v4 (Kalman + 3-level look-ahead)"]; vc = ["#c46f00", "#c9a27a", "#8fb8de", "#1f4fbf"]
fig, axs = plt.subplots(1, 3, figsize=(W, 3.2), gridspec_kw=dict(wspace=.38)); x = np.arange(3)
for a, k, ti in zip(axs, ("delay_all", "delay_block", "rmse_W"), ("(a) All faults: delay (s)", "(b) Road closed: delay (s)", "(c) Queue error (W)")):
    for i, v in enumerate(V): a.bar(x + (i - 1.5) * .2, [E_[f"{v}|{d}"][k] for d in ("0.13", "0.16", "0.2")], .19, color=vc[i], label=["v3, perfect sensors", "v3, faulty sensors", "v3 + Kalman filter", "v4, Kalman + look-ahead"][i])
    a.set_xticks(x, ["1.9×", "2.3×", "2.9×"]); a.set_title(ti, fontsize=9); a.set_xlabel("Demand"); a.grid(axis="x", visible=False)
legend_top(fig, *axs[0].get_legend_handles_labels(), 2, .98); save(fig, S, "v4_kalman_filter_and_three_road_look_ahead_delay_and_queue_error")
O = js(f"{B}/validation/overload.json"); ks = [k for k in O if k.startswith("v4 vs v3") or k.startswith("v6 vs")]
fig, a = plt.subplots(figsize=(W, 3.3)); y = np.arange(len(ks))
for i, k in enumerate(ks): o = O[k]; g = o["ci95"][1] < 0; a.plot([v / o["base"] * 100 for v in o["ci95"]], [i, i], color="#2e9a50" if g else "#888", lw=3); a.plot(o["rel"] * 100, i, "o", color="#2e9a50" if g else "#888", ms=8); a.text(13, i, f"p = {o['p']:.3f}", va="center", fontsize=9)
a.axvline(0, color="k", lw=.8); a.set_yticks(y, [k.replace(" | ", ", ").replace("none", "no fault") for k in ks]); a.invert_yaxis(); a.set_xlim(-48, 24); a.set_xlabel("Change in delay (%), line = 95 % interval, green = whole interval below zero"); save(fig, S, "honest_recheck_on_unseen_seeds_where_v4_and_v6_really_help")
Bl = js(f"{B}/blind/results.json"); md = [("fixed", "fixed-time fallback", "#a8a8a8"), ("frozen", "hold last camera picture", "#c23b5a"), ("neighbour", "rebuild from neighbours", "#8fb8de"), ("hybrid", "v5 hybrid", "#1f4fbf")]
fig, axs = plt.subplots(2, 1, figsize=(W, 5.0), gridspec_kw=dict(hspace=.45)); cs_ = ["1 junction", "2 adjacent", "4 central"]; x = np.arange(3)
for a, d, ti in zip(axs, ("0.13", "0.16"), ("(a) 1.9× demand", "(b) 2.3× demand")):
    for i, (k, l, c) in enumerate(md): v = [Bl[f"{d}|{n}"][k]["delay"] for n in cs_]; a.bar(x + (i - 1.5) * .2, v, .19, color=c, label=l); barlab(a, x + (i - 1.5) * .2, v)
    a.set_xticks(x, ["1 blind junction", "2 neighbours blind", "4 central junctions blind"]); a.set_ylabel("Delay (s)"); a.set_title(ti); a.margins(y=.13); a.grid(axis="x", visible=False)
legend_top(fig, *axs[0].get_legend_handles_labels(), 4 if 0 else 2, .92); save(fig, S, "v5_blind_junctions_delay_when_cameras_die_and_neighbours_rebuild_the_queue")
Cc = js(f"{B}/cctv/results.json"); vv = [("v5 ideal cameras (whole queue seen)", "v5, ideal cameras", "#c9c9c9"), ("v5 with real 60 m CCTV", "v5, real 60 m CCTV", "#c23b5a"), ("v6 CCTV + estimator + Google flag", "v6, CCTV + estimator + flag", "#1f4fbf"), ("v6 with Google as quantity (rejected)", "Google time as queue (rejected)", "#e8a100")]
fig, a = plt.subplots(figsize=(W, 3.5)); x = np.arange(4)
for i, (k, l, c) in enumerate(vv): v = [Cc[k + "|0.16"][q] for q in ("none", "block", "exit", "camera")]; a.bar(x + (i - 1.5) * .2, v, .19, color=c, label=l); barlab(a, x + (i - 1.5) * .2, v)
a.set_xticks(x, ["no fault", "road closed", "exit blocked", "camera dead"]); a.set_ylabel("Delay at 2.3× demand (s)"); a.grid(axis="x", visible=False); a.margins(y=.12); legend_top(fig, *a.get_legend_handles_labels(), 2, .9); save(fig, S, "v6_real_sixty_metre_cctv_and_why_google_travel_time_was_rejected_as_a_queue")
VS = js(f"{B}/validation/results.json"); k1 = [f"T{i}" for i in range(1, 15) if f"sitra|T{i}" in VS]
fig, a = plt.subplots(figsize=(W, 3.9))
for i, t in enumerate(k1): o = VS[f"sitra|{t}"]; g = o["p"] < .05; r = [v / o["actuated"] * 100 for v in o["ci95"]]; a.plot(r, [i, i], color="#2e9a50" if g else "#888", lw=3); a.plot(o["diff"] / o["actuated"] * 100, i, "o", ms=7, color="#2e9a50" if g else "#888")
a.axvline(0, color="k", lw=.8); a.set_yticks(range(len(k1)), [f"{t} {TN[int(t[1:])-1]}" for t in k1]); a.invert_yaxis(); a.set_xlabel("Tetris v3 delay relative to Actuated (%), 30 seeds, 95 % interval"); save(fig, S, "tetris_v3_core_against_actuated_on_the_sitra_tests_with_thirty_seeds")

S = "stage_09_coimbatore_electrical_twin"
EV = ["normal peak", "accident", "monsoon rain", "festival surge", "VIP closure", "signal power failure", "CCTV failure"]; EL = ["normal\npeak", "accident", "monsoon\nrain", "festival\nsurge", "VIP road\nclosure", "signal power\nfailure", "CCTV\nfailure"]
short = lambda n: n.replace("Block-Tetris", "Tetris").replace("MaxPressure", "Max-Pressure").replace(" (no police)", ", no police").replace("Fixed-40", "Fixed 40 s")


def table(f, name, key="delay", scale_=1, vmax=None, fmt="{:.0f}", lab="Delay (s), bold = best in row", evs=EV):
    T = js(f)["table"]; n = []
    for k in T:
        c = k.split("|")[1]
        if c not in n: n.append(c)
    M = np.array([[T[f"{e}|{c}"][key] * scale_ for c in n] for e in evs]); fig, a = plt.subplots(figsize=(W, 3.7))
    im = heat(a, M, [short(c) for c in n], [EL[EV.index(e)].replace("\n", " ") for e in evs], fmt, vmax=vmax, fs=8.5); cb = fig.colorbar(im, ax=a, fraction=.04, pad=.02); cb.set_label(lab); save(fig, S, name)


table(f"{B}/realtime/results.json", "round_1_corridor_twin_delay_in_seven_events_v3_v6_v7")
table(f"{B}/realtime/results_2.json", "round_2_corridor_twin_delay_in_seven_events_with_police_officers_added")
table(f"{B}/realtime/results_3.json", "round_3_corridor_twin_delay_in_seven_events_v7_final_with_service_guarantee")
table(f"{B}/realtime/results_3.json", "corridor_twin_longest_wait_of_any_movement_before_and_after_the_120_s_guarantee", "max_wait_s", lab="Longest wait (s)", vmax=500)
table(f"{B}/realtime/results_3.json", "corridor_twin_minutes_to_clear_after_each_event", "clear_s", 1 / 60, lab="Minutes to clear", evs=EV[1:])
table(f"{B}/city_full/results.json", "full_city_twin_348_signals_delay_in_seven_events_twelve_controllers")
TW = pickle.load(open(f"{DATA}/coimbatore_twin_seed11.pkl", "rb")); tn = [("Fixed-40", "#a8a8a8"), ("SCATS-like", "#4aa3c9"), ("Actuated", COL["Actuated"]), ("MaxPressure", COL["MaxPressure"]), ("Block-Tetris v3", "#c46f00"), ("Block-Tetris v7-final", COL["ICTMTetris"])]
fig, axs = plt.subplots(3, 2, figsize=(W, 7.4), sharex=True, gridspec_kw=dict(hspace=.36, wspace=.24))
for a, e in zip(axs.flat, EV[:6]):
    for n, c in tn: r = next(q for q in TW if q["name"] == n and q["ev"] == e); a.plot(np.arange(len(r["series"])) * 5 / 60, np.array(r["series"]) / 1000, color=c, label=short(n), lw=2 if "final" in n else 1.3)
    if e != "normal peak": a.axvspan(25, 45, color="#f3d9d4", alpha=.5, lw=0)
    a.set_title(e[0].upper() + e[1:]); a.set_xlim(0, 90)
for a in axs[:, 0]: a.set_ylabel("Stored (10³ W)")
for a in axs[-1]: a.set_xlabel("Time (min)")
legend_top(fig, *axs[0, 0].get_legend_handles_labels(), 3, .92); save(fig, S, "network_queue_over_ninety_minutes_in_six_events_on_the_corridor_twin")
from blocktetris.city import CityNet
net = CityNet.from_osm(f"{ROOT}/data/osm/coimbatore_peelamedu.json"); P = np.array(net.pos); sg = np.array(net.signalised)
fig, axs = plt.subplots(2, 1, figsize=(W, 8.0), gridspec_kw=dict(hspace=.42))
for a, n in zip(axs, ("SCATS-like", "Block-Tetris v7-final")):
    ld = next(q for q in TW if q["name"] == n and q["ev"] == "accident")["load"]; cm = plt.get_cmap("YlOrRd")
    for l in net.inner: ja, jb = net.src[l][0], net.dst[l][0]; a.plot(P[[ja, jb], 1], P[[ja, jb], 0], color=cm(.12 + .88 * min(1, ld[l])), lw=2 + 1.6 * net.lanes_l[l], solid_capstyle="round")
    a.scatter(P[sg, 1], P[sg, 0], s=28, c="#1f4fbf", zorder=4); a.set_aspect(1 / np.cos(np.radians(11.03))); a.set_title(f"{short(n)}: mean load of the inner roads {np.mean([ld[l] for l in net.inner])*100:.0f} %"); a.set_xlabel("Longitude (°E)"); a.set_ylabel("Latitude (°N)"); a.ticklabel_format(useOffset=False); a.xaxis.set_major_locator(plt.MaxNLocator(6))
cb = fig.colorbar(plt.cm.ScalarMappable(cmap=cm, norm=plt.Normalize(0, 100)), ax=axs, fraction=.03, pad=.02); cb.set_label("Road load during the accident (%)"); save(fig, S, "map_of_road_loading_during_the_accident_scats_like_against_tetris_v7_final")
D = js(f"{B}/city_full/delay_breakdown.json"); fig, a = plt.subplots(figsize=(W, 3.3)); left = np.zeros(len(D))
for k, l, c in [("signal", "at signals", "#1f4fbf"), ("giveway", "at give-way junctions", "#a8a8a8"), ("entry", "waiting to enter a full road", "#c23b5a"), ("gate", "at the city boundary", "#e8a100")]:
    v = np.array([d[k] for d in D]); a.barh(range(len(D)), v, left=left, color=c, label=l)
    for i, u in enumerate(v): a.text(left[i] + u / 2, i, f"{u:.0f}", ha="center", va="center", fontsize=8.5, color="white" if c != "#a8a8a8" else "k")
    left += v
a.set_yticks(range(len(D)), [short(d["name"]) for d in D]); a.invert_yaxis(); a.set_xlabel("Delay per unit of traffic (s)"); a.grid(axis="y", visible=False); legend_top(fig, *a.get_legend_handles_labels(), 2, .9); save(fig, S, "where_the_delay_sits_in_the_full_city_signals_give_way_full_roads_boundary")

S = "stage_10_sumo_reality_check_v8_to_v13_and_city"
shutil.os.makedirs(os.path.join(OUT, S), exist_ok=True); shutil.copy(f"{ROOT}/Report/ICTM_Tetris/figures/fig_sumo_map.png", os.path.join(OUT, S, "sumo_network_of_coimbatore_with_the_test_corridor_highlighted.png"))
St = js(f"{ROOT}/Report/ICTM_Tetris/stats.json"); T13 = js(f"{B}/sumo_tune/tune_results_v13.json")["table"]
L = [("MaxPressure", "Max-Pressure", COL["MaxPressure"]), ("Actuated", "Actuated", COL["Actuated"]), ("Block-Tetris v7-final (real camera, no estimator)", "v7-final, real camera", "#c23b5a"), ("Block-Tetris v7-final", "v7-final, perfect camera", "#f0cf8a"), ("Block-Tetris v9", "v9 (dynamic green)", "#c23b5a"), ("Block-Tetris v10", "v10", "#c23b5a"), ("Block-Tetris v11 (unified)", "v11 (all together)", "#c23b5a"), ("Block-Tetris v12", "v12 (no dynamic green)", "#f0cf8a"), ("Block-Tetris v12b", "v12b (learns τ)", "#f0cf8a"), ("Block-Tetris v13", "v13", "#eebb3c"), ("Block-Tetris v13 (+ v3 HOL)", "v13 + v3 head-of-line\n= ICTM-Tetris", COL["ICTMTetris"])]
fig, a = plt.subplots(figsize=(W, 4.6)); v = [np.mean(list(T13[k].values())) for k, _, _ in L]; a.barh(range(len(L)), v, color=[c for *_, c in L])
for i, u in enumerate(v): a.text(u + 2, i, f"{u:.0f}", va="center", fontsize=9)
a.axvline(v[0], color=COL["MaxPressure"], ls="--", lw=1); a.set_yticks(range(len(L)), [l for _, l, _ in L]); a.invert_yaxis(); a.set_xlim(380, 565); a.set_xlabel("Mean time loss on tuning seeds 1–6 (s per vehicle; axis starts at 380)"); a.grid(axis="y", visible=False); save(fig, S, "the_climb_from_v7_to_v13_in_sumo_including_the_versions_that_got_worse")
M = np.array([[T13[k][e] for k, _, _ in L] for e in EV]); fig, a = plt.subplots(figsize=(W, 3.9)); im = heat(a, M, [l.split("\n")[0] for _, l, _ in L], [e.replace("\n", " ") for e in EL], fs=8.3); cb = fig.colorbar(im, ax=a, fraction=.04, pad=.02); cb.set_label("Time loss (s), bold = best"); save(fig, S, "every_sumo_version_in_every_event_on_the_tuning_seeds")
t8 = js(f"{B}/sumo_tune/tune_results_v8.json")["table"]; fig, a = plt.subplots(figsize=(W, 2.9)); n8 = list(t8); v = [np.mean(list(t8[k].values())) for k in n8]; a.barh(range(len(n8)), v, color=["#7f3fa0", "#2e9a50"] + ["#f0cf8a"] * 5)
for i, u in enumerate(v): a.text(u + 1, i, f"{u:.0f}", va="center")
a.set_yticks(range(len(n8)), [short(k).replace("Tetris tune ", "") for k in n8]); a.invert_yaxis(); a.set_xlim(450, 548); a.set_xlabel("Mean time loss on tuning seeds 1–3 (s; axis starts at 450)"); a.grid(axis="y", visible=False); save(fig, S, "v8_back_pressure_trial_that_won_on_three_seeds_and_lost_on_the_test_seeds")


def sumo(blk, name, ti):
    T = blk["table"]; n = list(T); M = np.array([[T[c]["events"][e] for c in n] + [] for e in EV] + [[T[c]["mean"] for c in n]]); fig, a = plt.subplots(figsize=(W, 4.0))
    im = heat(a, M, [short(c) for c in n], [e.replace("\n", " ") for e in EL] + ["MEAN"], fs=8.5); a.axhline(6.5, color="white", lw=4); cb = fig.colorbar(im, ax=a, fraction=.04, pad=.02); cb.set_label("Time loss (s per vehicle)"); save(fig, S, name)


sumo(St["corridor"]["0.07"], "sumo_corridor_peak_demand_time_loss_in_seven_events_on_unseen_seeds", ""); sumo(St["corridor"]["0.1"], "sumo_corridor_oversaturated_time_loss_in_seven_events_on_unseen_seeds", ""); sumo(St["city"], "sumo_full_city_333_signals_time_loss_in_seven_events_on_unseen_seeds", "")
F = "Block-Tetris v13-final"; c7, c1 = St["corridor"]["0.07"]["table"][F], St["corridor"]["0.1"]["table"][F]
fig, axs = plt.subplots(1, 2, figsize=(W, 3.0), gridspec_kw=dict(wspace=.3)); x = np.arange(2)
for i, (k, l, c) in enumerate([("cam_rmse", "raw 60 m camera", "#9ecae1"), ("est_rmse", "robust estimator", COL["ICTMTetris"])]): v = [c7[k], c1[k]]; axs[0].bar(x + (i - .5) * .38, v, .36, color=c, label=l); barlab(axs[0], x + (i - .5) * .38, v, "{:.1f}")
axs[0].set_xticks(x, ["peak", "oversaturated"]); axs[0].set_ylabel("Queue error (W)"); axs[0].legend(loc="upper left"); axs[0].set_ylim(0, 17); axs[0].set_title("(a) Camera estimator")
t1 = St["corridor"]["0.1"]["table"]; nn = [k for k in t1 if t1[k].get("police_alerts") is not None]; v = [t1[k]["police_alerts"] for k in nn]; axs[1].bar(range(len(nn)), v, color=COL["ICTMTetris"]); barlab(axs[1], range(len(nn)), v); axs[1].set_xticks(range(len(nn)), [short(k).replace("Tetris ", "").replace(", no police", "\nno police").replace("v7-final + reroute", "v7 +\nreroute") for k in nn], fontsize=8.3); axs[1].set_ylabel("Alerts per run"); axs[1].set_title("(b) Police alerts, oversaturated"); axs[1].margins(y=.12)
save(fig, S, "camera_estimator_error_and_the_fall_in_police_alerts_from_v12_to_v13")
A = [("Block-Tetris v13 (+ v3 HOL)", "ICTM-Tetris, all parts"), ("Block-Tetris v13 (+HOL, no special)", "without special mode"), ("Block-Tetris v13", "without head-of-line"), ("Block-Tetris v13 (no v4/v6 prediction)", "v13 without prediction"), ("Block-Tetris v13 (no police)", "v13 without police"), ("Block-Tetris v13 (special incl. v9 dyn)", "v13 with v9 dynamic green"), ("Block-Tetris v13 (rain trigger 5 %)", "v13, rain trigger 5 %"), ("Block-Tetris v12 (oracle camera)", "v12, perfect camera")]
fig, a = plt.subplots(figsize=(W, 3.4)); v = [np.mean(list(T13[k].values())) for k, _ in A]; a.barh(range(len(A)), v, color=[COL["ICTMTetris"]] + ["#f0cf8a"] * 7)
for i, u in enumerate(v): a.text(u + 1, i, f"{u:.0f}", va="center")
a.set_yticks(range(len(A)), [l for _, l in A]); a.invert_yaxis(); a.set_xlim(400, 482); a.set_xlabel("Mean time loss, tuning seeds 1–6 (s; axis starts at 400)"); a.grid(axis="y", visible=False); save(fig, S, "what_each_part_of_v13_is_worth_in_sumo")
Rz = js(f"{B}/resco/results.json"); T = Rz["table"]; n = ["SUMO-static", "Actuated", "MaxPressure", "ICTM-Tetris"]; mp = Rz["maps"]; M = np.array([[T[m][c]["mean"] for c in n] for m in mp])
fig, a = plt.subplots(figsize=(W, 3.8)); im = heat(a, M / M.min(1, keepdims=True), ["SUMO fixed", "Actuated", "Max-Pressure", "ICTM-Tetris"], mp, "", vmin=1, vmax=2, bold=""); 
for i in range(len(mp)):
    for j in range(4): a.text(j, i, f"{M[i, j]:.1f}", ha="center", va="center", fontweight="bold" if M[i, j] == M[i].min() else "normal", color="white" if M[i, j] / M[i].min() > 1.62 else "k")
a.set_xticklabels(["SUMO fixed", "Actuated", "Max-Pressure", "ICTM-Tetris"], rotation=0, ha="center"); cb = fig.colorbar(im, ax=a, fraction=.04, pad=.02); cb.set_label("Delay ÷ best on that map"); save(fig, S, "resco_public_benchmark_delay_in_seconds_on_eight_foreign_road_networks")
