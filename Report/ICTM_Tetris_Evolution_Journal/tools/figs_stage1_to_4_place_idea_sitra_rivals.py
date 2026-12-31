"""Stages 1-4: the place, the idea, SITRA MPC, the first rival controllers."""
from evo_common import *
import xml.etree.ElementTree as ET
from PIL import Image

# ------------------------------------------------------------------ Stage 1 maps
S = "stage_01_the_place_sitra_junction"
r = ET.parse(f"{DATA}/sitra_junction_openstreetmap.osm").getroot()
N = {n.get("id"): (float(n.get("lon")), float(n.get("lat"))) for n in r.iter("node")}
ways = []
for w in r.iter("way"):
    t = {x.get("k"): x.get("v") for x in w.iter("tag")}
    ways.append((t, np.array([N[x.get("ref")] for x in w.iter("nd") if x.get("ref") in N])))
JX = (77.0374156, 11.0380554)
STY = {"primary": (4.2, "#e8a33d"), "secondary": (3, "#f2cf7a"), "tertiary": (2.2, "#c9c9c9"), "residential": (0.9, "#dcdcdc"),
       "service": (0.5, "#e6e6e6"), "unclassified": (1.2, "#d5d5d5"), "primary_link": (2, "#e8a33d")}


def osm(ax, x0, x1, y0, y1, k=1.0):
    for t, p in ways:
        if len(p) < 2: continue
        if t.get("aeroway") == "aerodrome": ax.fill(p[:, 0], p[:, 1], color="#e7ecf5", zorder=0)
        if t.get("amenity") in ("college", "hospital", "school"): ax.fill(p[:, 0], p[:, 1], color="#eef3e6", zorder=0)
        if t.get("aeroway") == "runway": ax.plot(p[:, 0], p[:, 1], color="#aab6cc", lw=6 * k, zorder=1)
        if t.get("highway") in STY:
            lw, c = STY[t["highway"]]
            ax.plot(p[:, 0], p[:, 1], color=c, lw=lw * k, zorder=2 + lw / 10, solid_capstyle="round")
    ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.set_aspect(1 / np.cos(np.radians(11.04))); ax.grid(False)
    ax.ticklabel_format(useOffset=False, style="plain"); ax.xaxis.set_major_locator(plt.MaxNLocator(5)); ax.yaxis.set_major_locator(plt.MaxNLocator(6))
    ax.set_xlabel("Longitude (°E)"); ax.set_ylabel("Latitude (°N)")
    for s in ax.spines.values(): s.set_visible(True); s.set_color("#999")


def scale(ax, x, y, m, lab):
    d = m / (111320 * np.cos(np.radians(11.04)))
    ax.plot([x, x + d], [y, y], color="k", lw=2.5, zorder=9); ax.text(x + d / 2, y, lab + "\n", ha="center", va="center", fontsize=9, zorder=9)


bx = dict(boxstyle="round,pad=0.25", fc="white", ec="#666", lw=0.7)
fig, ax = plt.subplots(figsize=(W, 6.0))
osm(ax, 77.0222, 77.0518, 11.0222, 11.0458)
ax.plot(*JX, "o", ms=13, mfc="#d23a2c", mec="white", mew=1.5, zorder=8)
ax.annotate("SITRA JUNCTION\n11.0381° N, 77.0374° E", JX, (77.0405, 11.0340), fontsize=9.5, fontweight="bold", bbox=bx, zorder=9,
            arrowprops=dict(arrowstyle="-", color="#d23a2c"))
for txt, xy, xt, c in [("B1  from Hope College\n(Avinashi Road, south-west)", (77.0312, 11.0326), (77.0226, 11.0368), BC[0]),
                       ("B2  from Kalapatti\n(Sitra–Kurumbapalayam Road)", (77.0379, 11.0414), (77.0275, 11.0436), BC[1]),
                       ("B3  from the airport\n(Airport Road)", (77.0379, 11.0365), (77.0395, 11.0300), BC[2]),
                       ("B4  exit towards Goldwins\n(Avinashi Road, north-east)", (77.0444, 11.0430), (77.0425, 11.0385), BC[3])]:
    ax.annotate(txt, xy, xt, fontsize=9, bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=c, lw=1.4), zorder=9,
                arrowprops=dict(arrowstyle="-|>", color=c, lw=1.6))
ax.text(77.0452, 11.0272, "Coimbatore\nInternational Airport", fontsize=9, color="#5a6b8c", ha="center", style="italic")
ax.text(77.0333, 11.0347, "PSG CAS", fontsize=8.5, color="#5d7a3a", ha="left", style="italic")
scale(ax, 77.0232, 11.0230, 500, "500 m")
ax.text(0.995, 0.005, "Map data © OpenStreetMap contributors (ODbL)", transform=ax.transAxes, ha="right", va="bottom", fontsize=7.5)
save(fig, S, "map_of_sitra_junction_on_avinashi_road_with_the_four_modelled_branches_B1_to_B4")

fig, ax = plt.subplots(figsize=(W, 5.4))
osm(ax, JX[0] - .0034, JX[0] + .0034, JX[1] - .0026, JX[1] + .0026, 2.0)
ax.plot(*JX, "o", ms=14, mfc="#d23a2c", mec="white", mew=1.5, zorder=8)
for t, p in ways:
    if t.get("bridge") == "yes" and t.get("highway"): ax.plot(p[:, 0], p[:, 1], color="#8a4b00", lw=2.5, ls=(0, (3, 1.5)), zorder=5)
ax.plot([], [], color="#8a4b00", lw=2.5, ls=(0, (3, 1.5)), label="bridge deck (flyover)")
ax.plot([], [], "o", ms=9, mfc="#d23a2c", mec="white", label="signal at SITRA Junction")
ax.legend(loc="lower right", frameon=True)
for txt, (dx, dy), c in [("to Hope College (B1)", (-.0021, -.0021), BC[0]), ("Kalapatti (B2)", (.0003, .0022), BC[1]),
                         ("Airport Road (B3)", (.0004, -.0014), BC[2]), ("to Goldwins (B4)", (.0021, .0021), BC[3])]:
    ax.text(JX[0] + dx, JX[1] + dy, txt, fontsize=9.5, ha="center", fontweight="bold", color=c, bbox=dict(fc="white", ec=c, pad=2.5), zorder=9)
scale(ax, JX[0] - .0031, JX[1] + .0021, 100, "100 m")
save(fig, S, "close_up_street_map_of_sitra_junction_showing_flyover_and_surface_signal")

sig = pickle.load(open(f"{DATA}/coimbatore_twin_seed11.pkl", "rb"))
sys.path.insert(0, ROOT)
from blocktetris.city import CityNet


def osmjson(ax, f, k=1.0, big=("trunk", "primary", "secondary")):
    d = js(f"{ROOT}/data/osm/{f}.json")["elements"]
    nd = {e["id"]: (e["lon"], e["lat"]) for e in d if e["type"] == "node"}
    for e in d:
        if e["type"] == "way":
            p = np.array([nd[i] for i in e["nodes"] if i in nd]); h = e["tags"].get("highway", "")
            m = any(h.startswith(b) for b in big)
            if len(p) > 1: ax.plot(p[:, 0], p[:, 1], color="#e8a33d" if h.startswith(("trunk", "primary")) else "#c4b48a" if m else "#d8d8d8", lw=(2.4 if h.startswith(("trunk", "primary")) else 1.4 if m else .9) * k, zorder=1)
    ax.set_aspect(1 / np.cos(np.radians(11.03))); ax.grid(False); ax.set_xlabel("Longitude (°E)"); ax.set_ylabel("Latitude (°N)")
    ax.ticklabel_format(useOffset=False, style="plain")


for f, name, h in [("coimbatore_peelamedu", "map_of_peelamedu_avinashi_road_corridor_used_for_the_network_tests", 5.0),
                   ("coimbatore_city", "map_of_the_full_coimbatore_city_network_used_for_the_network_tests", 5.8)]:
    net = CityNet.from_osm(f"{ROOT}/data/osm/{f}.json")
    P, sg = np.array(net.pos), np.array(net.signalised)
    fig, ax = plt.subplots(figsize=(W, h)); osmjson(ax, f, 1 if "peel" in f else .7)
    s = 45 if "peel" in f else 13
    ax.scatter(P[~sg, 1], P[~sg, 0], s=s * .5, c="#555", zorder=4, label=f"give-way junction ({(~sg).sum()})")
    ax.scatter(P[sg, 1], P[sg, 0], s=s, c="#1f77b4", ec="white", lw=.4, zorder=5, label=f"signalised junction ({sg.sum()})")
    ax.plot(*JX, "*", ms=17, mfc="#d23a2c", mec="white", zorder=8, label="SITRA Junction")
    if "city" in f: ax.add_patch(Rectangle((76.99, 11.008), .076, .049, fc="none", ec="#d23a2c", lw=1.6, zorder=7)); ax.plot([], [], color="#d23a2c", lw=1.6, label="Peelamedu–Avinashi corridor")
    ax.legend(ncol=3 if "peel" in f else 2, loc="lower center", bbox_to_anchor=(.5, 1.01))
    ax.text(0.995, 0.005, "© OpenStreetMap contributors", transform=ax.transAxes, ha="right", va="bottom", fontsize=7.5)
    save(fig, S, name)


def box(ax, x, y, w, h, t, s="", fc="#e8f0fa", ec="#1f4f8f", fs=9.5):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=1.2", fc=fc, ec=ec, lw=1.2))
    ax.text(x + w / 2, y + h * (.68 if s else .5), t, ha="center", va="center", fontweight="bold", fontsize=fs)
    if s: ax.text(x + w / 2, y + h * .3, s, ha="center", va="center", fontsize=fs - .9)


def arrow(ax, a, b, c="#2b3a4a", lw=1.6):
    ax.annotate("", b, a, arrowprops=dict(arrowstyle="-|>", color=c, lw=lw, mutation_scale=13, shrinkA=0, shrinkB=0))


def canvas(h, xl=100, yl=60):
    fig = plt.figure(figsize=(W, h)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_axis_off(); ax.set_xlim(0, xl); ax.set_ylim(0, yl); return fig, ax


fig, ax = canvas(3.5)
for y, t, s_, c, l in [(43, "B1  Hope College", "0.65 veh/s", BC[0], "q₁"), (24, "B2  Kalapatti", "0.35 veh/s", BC[1], "q₂"), (5, "B3  Airport Road", "0.25 veh/s", BC[2], "q₃")]:
    box(ax, 9, y, 25, 13, t, s_, "white", c); arrow(ax, (1, y + 6.5), (8.6, y + 6.5), c); arrow(ax, (34.5, y + 6.5), (46.5, 30.5 + (y - 24) * .25), c); ax.text(4.5, y + 8.5, "a" + "₁₂₃"[[43, 24, 5].index(y)], ha="center")
box(ax, 47, 19, 19, 23, "SITRA signal", "one green at a time\n3 s yellow", "#fdf6e3", "#b08800")
box(ax, 75, 23, 18, 15, "B4  Goldwins", "exit 0.45 veh/s", "white", BC[3]); arrow(ax, (66.5, 30.5), (74.5, 30.5)); arrow(ax, (93.5, 30.5), (99.5, 30.5), BC[3])
save(fig, S, "traffic_model_of_sitra_junction_three_approaches_one_signal_one_exit")

# ------------------------------------------------------------------ Stage 2 idea
S = "stage_02_the_idea_traffic_as_a_circuit"
fig, ax = canvas(5.0, 100, 84)
ax.text(24, 80, "On the road", ha="center", fontweight="bold", fontsize=11); ax.text(76, 80, "In the circuit", ha="center", fontweight="bold", fontsize=11)
D = [("Vehicle", "Unit charge, 1 C"), ("Queue length q (veh)", "Capacitor voltage $v_C$ (V), C = 1 F"), ("Arrivals a (veh/s)", "Current source (A)"), ("Green signal", "MOSFET switched on"),
     ("Yellow and all-red", "Dead time"), ("Conflicting greens", "Shoot-through, blocked by interlock"), ("Lane capacity s (veh/s)", "Saturation current (A)"), ("Vehicles are conserved", "Kirchhoff's current law"), ("Spill-back from a full road", "Voltage clamp on the exit capacitor")]
for i, (a, b) in enumerate(D):
    y = 69 - i * 8.4
    box(ax, 3, y, 42, 6.8, a, fc="#fdf6e3", ec="#b08800"); box(ax, 55, y, 42, 6.8, b)
    ax.annotate("", (54.5, y + 3.4), (45.5, y + 3.4), arrowprops=dict(arrowstyle="<|-|>", color="#555", lw=1.2))
save(fig, S, "dictionary_that_translates_every_traffic_quantity_into_a_circuit_quantity")

# ------------------------------------------------------------------ Stage 3 SITRA MPC
S = "stage_03_sitra_mpc_first_controller"
m = mat(f"{ROOT}/Results/data/SITRA_master_results.mat")["results"]
t = m.time; ev = lambda a: a.axvspan(200, 400, color="#f3d9d4", alpha=.55, lw=0, zorder=0)
q, qs = m.qHistPart8, m.qHistSwitching
fig, a = plt.subplots(figsize=(W, 2.7))
for k in range(3): a.step(t, m.demandHistory[:, k], where="post", color=BC[k], label=BN[k], lw=1.8)
ev(a); a.set_xlabel("Time (s)"); a.set_ylabel("Arrival rate (veh/s)"); a.set_xlim(0, 600); a.set_ylim(0, .39); a.legend(ncol=3, loc="upper center"); save(fig, S, "demand_profile_of_the_first_test_with_the_B1_surge_from_200_to_400_s")
fig, axs = plt.subplots(4, 1, figsize=(W, 6.6), sharex=True, gridspec_kw=dict(hspace=.32))
for k, a in enumerate(axs): a.plot(t, q[:, k], color=BC[k]); ev(a); a.set_title(BN[k]); a.set_ylabel("Queue (veh)"); a.set_ylim(0, None)
axs[-1].set_xlabel("Time (s)"); axs[-1].set_xlim(0, 600); save(fig, S, "queue_of_every_branch_under_sitra_mpc_during_the_surge_test")
tot = q.sum(1)
fig, a = plt.subplots(figsize=(W, 3.1)); a.plot(t, tot, color=COL["SITRA"]); ev(a)
for x0, x1, v in [(0, 200, m.metrics.meanBefore), (200, 400, m.metrics.meanDuring), (400, 600, m.metrics.meanAfter)]:
    a.plot([x0, x1], [v, v], color="k", lw=1.2, ls="--"); a.text((x0 + x1) / 2, 16.3, f"mean {v:.2f}", ha="center", fontsize=9.5)
a.set_ylim(0, 18); a.set_xlim(0, 600); a.set_xlabel("Time (s)"); a.set_ylabel("Total queue (veh)"); save(fig, S, "total_queue_before_during_and_after_the_surge_under_sitra_mpc")
fig, a = plt.subplots(figsize=(W, 2.9))
for k in range(3): a.step(t, m.greenHistPart8[:, k], where="post", color=BC[k], label=BN[k], lw=1.8)
ev(a); a.axhline(12, color="#666", ls=":", lw=1); a.axhline(30, color="#666", ls=":", lw=1); a.text(603, 12, "min 12", fontsize=8.5, va="center"); a.text(603, 30, "max 30", fontsize=8.5, va="center")
a.set_xlim(0, 600); a.set_ylim(9, 36); a.set_xlabel("Time (s)"); a.set_ylabel("Green time (s)"); a.legend(ncol=3, loc="upper center"); save(fig, S, "green_time_planned_for_each_approach_by_sitra_mpc_re_planned_every_second")
fig, axs = plt.subplots(2, 1, figsize=(W, 4.3), sharex=True, gridspec_kw=dict(hspace=.35))
a = axs[0]; a.step(t, m.activeHistPart8, where="post", color="#333"); a.set_yticks(range(4), ["yellow", "B1", "B2", "B3"]); a.set_title("(a) Branch that has green"); ev(a)
a = axs[1]
for k in range(3): a.fill_between(t, k * 1.2, k * 1.2 + m.switchingCommands[:, k], step="post", color=BC[k], lw=0)
a.set_yticks([.5, 1.7, 2.9], ["switch 1", "switch 2", "switch 3"]); a.set_title("(b) Gate command of the three switches"); a.set_xlabel("Time (s)"); a.set_xlim(0, 600); save(fig, S, "which_branch_has_green_and_the_three_switch_commands_over_time")
fig, axs = plt.subplots(3, 1, figsize=(W, 6.4), sharex=True, gridspec_kw=dict(hspace=.4))
axs[0].plot(t, tot, color=COL["SITRA"], lw=3, alpha=.4, label="fluid model"); axs[0].plot(t, qs.sum(1), color="k", lw=1, ls="--", label="switched model"); axs[0].set_title("(a) Total queue"); axs[0].set_ylabel("veh"); axs[0].legend(ncol=2)
axs[1].plot(t, q[:, 0], color=BC[0], lw=3, alpha=.45, label="fluid model"); axs[1].plot(t, qs[:, 0], color="k", lw=1, ls="--", label="switched model"); axs[1].set_title("(b) B1 Hope College queue"); axs[1].set_ylabel("veh"); axs[1].legend(ncol=2)
E_ = np.abs(q - qs).max(1); axs[2].plot(t, E_, color="#b22"); axs[2].set_title(f"(c) Largest difference between the two models ({"exactly zero" if E_.max()==0 else f"max {E_.max():.1e} veh"})"); axs[2].set_ylabel("veh"); axs[2].set_xlabel("Time (s)"); axs[2].set_ylim(-.05 if E_.max() == 0 else 0, 1 if E_.max() == 0 else None); axs[2].set_xlim(0, 600)
save(fig, S, "fluid_model_against_switched_model_total_queue_B1_queue_and_error")
fig, a = plt.subplots(figsize=(W, 2.7)); sc = 1e15
for k in range(4): a.plot(t, m.residualPart8[:, k] * sc, color=BC[k], label=BN[k], lw=1)
a.set_xlabel("Time (s)"); a.set_ylabel("KCL residual (10⁻¹⁵ veh)"); a.set_xlim(0, 600); a.set_ylim(None, np.abs(m.residualPart8).max() * sc * 1.7); a.legend(ncol=2, loc="upper center"); save(fig, S, "vehicle_conservation_kirchhoff_residual_of_every_branch")
Z = np.load(f"{DATA}/bench_T1_T14_rerun.npz")
fs = sorted(os.listdir(f"{ROOT}/figures/00_sitra_mpc_reference")); fs = [f for f in fs if f.endswith(".png")]
th = [Image.open(f"{ROOT}/figures/00_sitra_mpc_reference/{f}").convert("RGB") for f in fs]
fig, axs = plt.subplots(5, 3, figsize=(W, 7.9), gridspec_kw=dict(hspace=.25, wspace=.05))
for a, i, f in zip(axs.flat, th, fs): a.imshow(i); a.set_title(f[:2], fontsize=9)
for a in axs.flat: a.set_axis_off()
save(fig, S, "the_original_fourteen_dark_matlab_plots_exactly_as_they_were_first_produced")

# ------------------------------------------------------------------ Stage 4 rivals
S = "stage_04_first_rivals_webster_actuated_max_pressure"
C4 = C8[:4]; R = {(r["Scenario"], norm(r["Controller"])): r for r in rows(f"{ROOT}/Results/baselines/baseline_comparison.csv")}
f_ = lambda s, c, k: float(R[s, c][k])
fig, axs = plt.subplots(2, 2, figsize=(W, 5.0), gridspec_kw=dict(hspace=.42, wspace=.25))
for i, a in enumerate(axs.flat):
    for c in C4: a.plot(Z[f"TR_{i+1}_{c}"], color=COL[c], label=LBL[c], lw=1.2)
    a.set_title(f"T{i+1} {TN[i]}"); a.set_xlabel("Time (s)"); a.set_ylabel("Queue B1–B3 (veh)"); a.set_xlim(0, 900)
legend_top(fig, *axs[0, 0].get_legend_handles_labels(), y=.93); save(fig, S, "queue_over_time_in_steady_tests_T1_to_T4_for_the_first_four_controllers")
fig, axs = plt.subplots(1, 3, figsize=(W, 3.1), gridspec_kw=dict(wspace=.42)); dm = [.15, .25, .35, .5]
for a, k, yl, ti in zip(axs, ["AvgDelay_s", "Throughput_veh", "MaxQueue_veh"], ["Mean delay (s/veh)", "Vehicles served", "Largest queue (veh)"], ["(a) Delay", "(b) Throughput", "(c) Largest queue"]):
    for c in C4: a.plot(dm, [f_(f"T{i}", c, k) for i in range(1, 5)], "o-", color=COL[c], label=LBL[c], ms=4)
    a.set_xlabel("Demand (veh/s)"); a.set_ylabel(yl); a.set_title(ti)
legend_top(fig, *axs[0].get_legend_handles_labels(), y=.99); save(fig, S, "delay_throughput_and_largest_queue_against_demand_for_the_first_four_controllers")
fig, axs = plt.subplots(2, 1, figsize=(W, 5.0), gridspec_kw=dict(hspace=.45))
for a, i in zip(axs, (5, 6)):
    for c in C4: a.plot(Z[f"TR_{i}_{c}"], color=COL[c], label=LBL[c])
    a.axvspan(*WIN[i], color="#f3d9d4", alpha=.5, lw=0); a.set_title(f"T{i} {TN[i-1]}"); a.set_ylabel("Queue B1–B3 (veh)"); a.set_xlabel("Time (s)"); a.set_xlim(0, 900 if i == 5 else 600)
legend_top(fig, *axs[0].get_legend_handles_labels(), y=.93); save(fig, S, "queue_response_to_a_demand_step_T5_and_to_the_B1_surge_T6_for_the_first_four_controllers")


def clear(tests, name):
    fig, axs = plt.subplots(2, 1, figsize=(W, 5.0), sharex=True, gridspec_kw=dict(hspace=.25)); x = np.arange(len(tests))
    for a, k, yl in zip(axs, ["ClearTime_s", "ExcessVehS"], ["Recovery time (s)", "Excess queue (veh·s)"]):
        for j, c in enumerate(C4):
            v = [f_(s, c, k) for s in tests]
            a.bar(x + (j - 1.5) * .2, np.nan_to_num(v), .19, color=COL[c], label=LBL[c])
            for xx, u, s in zip(x, v, tests):
                a.text(xx + (j - 1.5) * .2, 0 if np.isnan(u) else u, " never" if np.isnan(u) else f"{u:.0f}", rotation=90 if np.isnan(u) or len(tests) > 4 else 0, ha="center", va="bottom", fontsize=8, color="#b22" if np.isnan(u) else "k")
        a.set_ylabel(yl); a.grid(axis="x", visible=False); a.margins(y=.16)
    axs[1].set_xticks(x, [f"{s}\n{TN[int(s[1:])-1]}".replace(" on ", "\non ").replace(", ", ",\n").replace("congested ", "congested\n").replace("step ", "step\n").replace("camera noise", "camera\nnoise") for s in tests])
    legend_top(fig, *axs[0].get_legend_handles_labels(), y=.9); save(fig, S, name)


clear(["T5", "T6", "T7", "T8"], "recovery_time_and_excess_queue_after_congestion_in_T5_to_T8_for_the_first_four_controllers")
clear([f"T{i}" for i in range(9, 15)], "recovery_time_and_excess_queue_after_injected_faults_T9_to_T14_for_the_first_four_controllers")
M = np.array([[f_(f"T{i}", c, "AvgDelay_s") for c in C4] for i in range(1, 15)])
fig, a = plt.subplots(figsize=(W, 5.2)); im = heat(a, M, [LBL[c] for c in C4], [f"T{i+1} {TN[i]}" for i in range(14)], "{:.1f}", vmax=90); cb = fig.colorbar(im, ax=a, fraction=.04, pad=.02); cb.set_label("Mean delay (s/veh), bold = best"); save(fig, S, "mean_delay_of_the_first_four_controllers_in_all_fourteen_tests")
