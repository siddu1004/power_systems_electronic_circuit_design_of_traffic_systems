"""Stages 5-6: the physical circuit, power path, parasitics; the 14-test atlas."""
from evo_common import *
import shutil
S = "stage_05_from_equations_to_a_real_circuit"
PD = mat(f"{J}/stage2_data.mat")["pd"].Results; PB = PD.ICTMTetris
fig, axs = plt.subplots(3, 1, figsize=(W, 6.6), sharex=True, gridspec_kw=dict(hspace=.38))
for k in range(4): axs[0].plot(PB.time, PB.Vcap[:, k], color=BC[k], label=BN[k]); axs[0].plot(PB.time, PB.queue[:, k], color="k", lw=.8, ls=":"); axs[1].plot(PB.time, PB.Icap[:, k], color=BC[k], lw=.8)
axs[0].plot([], [], "k:", label="fluid-model queue"); axs[0].legend(ncol=3, loc="upper left"); axs[0].set_ylim(0, PB.Vcap.max() * 1.45)
axs[0].set_title("(a) Capacitor voltage and queue"); axs[0].set_ylabel("V  (= veh)"); axs[1].set_title("(b) Net capacitor current"); axs[1].set_ylabel("A  (= veh/s)")
d = np.abs(PB.Vcap - PB.queue).max(1); axs[2].plot(PB.time, d * 1e15, color="#b22"); axs[2].set_title("(c) Largest voltage error" + (": exactly zero" if d.max() == 0 else "")); axs[2].set_ylabel("10⁻¹⁵ V"); axs[2].set_xlabel("Time (s)"); axs[2].set_xlim(0, 600)
save(fig, S, "switched_circuit_reproduces_the_traffic_model_voltage_current_and_error")
PV = f"{ROOT}/Results/PartD_Integrated_Validation/SITRA_Integrated"; bad = mat(PV + "_FAULTY_constant_phase.mat")["individualResult"]; good = mat(PV + ".mat")["individualResult"]
fig, axs = plt.subplots(1, 2, figsize=(W, 3.0), gridspec_kw=dict(wspace=.25))
for a, t_, q_, ti in zip(axs, (bad.time, good.time), (bad.queue, good.queue), ("(a) First run: stuck on B1", "(b) Repeated run, corrected")):
    for k in range(3): a.plot(t_, q_[:, k], color=BC[k], label=BN[k])
    a.set_title(ti); a.set_xlabel("Time (s)"); a.set_ylabel("Queue (veh)"); a.set_xlim(0, 600)
legend_top(fig, *axs[0].get_legend_handles_labels(), 3, .97); save(fig, S, "the_fault_we_found_in_the_simulink_copy_of_sitra_that_never_served_B2_and_B3")
S2 = mat(f"{J}/stage2_data.mat"); us = S2["tC"] * 1e6
fig, axs = plt.subplots(2, 1, figsize=(W, 4.8), gridspec_kw=dict(hspace=.5))
for a, xl, ti in zip(axs, [(0, us.max()), (190, 225)], ["(a) All three gates", "(b) Zoom on one change-over: 5 µs with every gate off"]):
    for k in range(3):
        a.step(us, S2["reqC"][:, k] * .8 + 1.25 * k, where="post", color="#b5b5b5", lw=3); a.step(us, S2["actC"][:, k] * .8 + 1.25 * k, where="post", color=BC[k], lw=1.6)
    a.set_yticks([.4, 1.65, 2.9], ["gate 1", "gate 2", "gate 3"]); a.set_xlim(*xl); a.set_xlabel("Time (µs)"); a.set_title(ti); a.grid(axis="y", visible=False)
axs[0].plot([], [], color="#b5b5b5", lw=3, label="requested"); axs[0].plot([], [], "k", label="after the interlock"); axs[0].legend(ncol=2, loc="lower right", bbox_to_anchor=(1, 1))
save(fig, S, "five_microsecond_dead_time_between_conflicting_gates")
P = mat(f"{ROOT}/Results/S5_physical/S5_physical_results.mat")["PhysCtrl"]; p = P.SITRA
fig, axs = plt.subplots(5, 1, figsize=(W, 8.2), sharex=True, gridspec_kw=dict(hspace=.4))
for k in range(4): a = axs[k]; a.plot(p.t, p.vC[:, k], color=BC[k], lw=3, alpha=.45, label="Simscape capacitor voltage"); a.plot(p.t, p.qRef[:, k], "k--", lw=.9, label="queue in the traffic model"); a.set_title(BN[k]); a.set_ylabel("V  (= veh)"); a.set_ylim(0, None)
a = axs[4]
for k in range(4): a.plot(p.t, (p.vC[:, k] - p.qRef[:, k]) * 1e6, color=BC[k], lw=.8)
a.set_title("Tracking error"); a.set_ylabel("µV"); a.set_xlabel("Time (s)"); a.set_xlim(0, 600); legend_top(fig, *axs[0].get_legend_handles_labels(), 2, .905)
save(fig, S, "simscape_physical_capacitor_voltages_against_model_queues_and_microvolt_error")
fig, axs = plt.subplots(3, 1, figsize=(W, 6.2), sharex=True, gridspec_kw=dict(hspace=.38))
a = axs[0]
for k in range(3): a.fill_between(p.t, k * 1.2, k * 1.2 + p.gates[:, k], step="post", color=BC[k], lw=0)
a.set_yticks([.5, 1.7, 2.9], ["Q1", "Q2", "Q3"]); a.set_title(f"(a) MOSFET gates (most gates on at one time: {int(p.gates.sum(1).max())})")
a = axs[1]
for k in range(3): a.plot(p.t, p.arr[:, k], color=BC[k], label=BN[k])
a.set_title("(b) Arrival current sources"); a.set_ylabel("A"); a.legend(ncol=3, loc="upper left"); a.set_ylim(0, .42)
a = axs[2]; a.plot(p.t, p.exitQ, color=BC[3], label="charge delivered to Goldwins"); a.plot(p.t, p.energy, color="#333", label="stored energy (J)"); a.legend(loc="upper left"); a.set_title("(c) Delivered charge and stored energy"); a.set_ylabel("C, J"); a.set_xlabel("Time (s)"); a.set_xlim(0, 600)
save(fig, S, "mosfet_gates_arrival_currents_delivered_charge_and_stored_energy")
fig, a = plt.subplots(figsize=(W, 3.2))
for c in P._fieldnames:
    if c in COL and c != "ICTMTetris": x = getattr(P, c); a.plot(x.t, x.vC[:, :3].sum(1), color=COL[c], label=LBL[c])
a.axvspan(200, 400, color="#f3d9d4", alpha=.5, lw=0); a.set_xlim(0, 600); a.set_ylim(0, None); a.set_xlabel("Time (s)"); a.set_ylabel("Σ$v_C$, B1–B3 (V)"); legend_top(fig, *a.get_legend_handles_labels(), y=.9)
save(fig, S, "first_four_controllers_driving_the_same_physical_circuit_in_the_surge_test")
S4 = mat(f"{J}/stage4_data.mat"); tp = S4["tp"] * 1e3
fig, axs = plt.subplots(2, 1, figsize=(W, 5.0), sharex=True, gridspec_kw=dict(hspace=.3))
a = axs[0]; a.plot(tp, S4["vDC"], color="#b08800", label="DC link"); a.plot(tp, S4["vBus"], color="#1a7a55", label="24 V bus"); a.axhspan(21.6, 26.4, color="#1a7a55", alpha=.1, lw=0, label="±10 % band"); a.legend(ncol=3, loc="lower right"); a.set_ylabel("Voltage (V)"); a.set_title("(a) DC link and signal bus")
a = axs[1]
for k in range(3): a.plot(tp, S4["iCh"][:, k], color=BC[k], label=f"channel {k+1}")
a.set_ylim(-.05, 1.45); a.legend(ncol=3, loc="upper left"); a.set_ylabel("Current (A)"); a.set_xlabel("Time (ms)"); a.set_title("(b) Signal-head current of the three MOSFET channels")
save(fig, S, "power_path_from_mains_to_24_V_bus_start_up_and_channel_currents")
Z = np.load(f"{DATA}/bench_T1_T14_rerun.npz"); t = np.arange(601); z = lambda k, m, f: Z[f"S67_{k}_{m}_{f}"]
fig, axs = plt.subplots(2, 1, figsize=(W, 5.0), sharex=True, gridspec_kw=dict(hspace=.35))
a = axs[0]; a.plot(t, z("SITRA", "nom", "v_term_raw")[:, 0], color="#c23b5a", lw=2.6, alpha=.5, label="raw terminal voltage"); a.plot(t, z("SITRA", "nom", "v_term_comp")[:, 0], color="#1f4fbf", lw=1.4, label="after compensation"); a.plot(t, Z["S67_SITRA_q"][:, 0], "k:", lw=1.1, label="true queue"); a.legend(ncol=3, loc="upper left"); a.set_ylim(0, 16); a.set_ylabel("B1 (V)"); a.set_title("(a) Sensor voltage of B1")
a = axs[1]; a.plot(t, z("SITRA", "deg", "v_esr_drop")[:, 0] * 1e3, color="#7f3fa0", lw=1, label="worn capacitor, 10 mΩ"); a.plot(t, z("SITRA", "nom", "v_esr_drop")[:, 0] * 1e3, color="#d9662b", lw=1, label="new capacitor, 5 mΩ"); a.legend(ncol=2, loc="upper left"); a.set_ylim(-7.5, 7.5); a.set_ylabel("ESR drop (mV)"); a.set_xlabel("Time (s)"); a.set_xlim(0, 600); a.set_title("(b) Voltage lost in the series resistance")
save(fig, S, "S6_capacitor_ageing_series_resistance_drop_and_its_compensation")
fig, axs = plt.subplots(2, 1, figsize=(W, 4.8), sharex=True, gridspec_kw=dict(hspace=.35))
a = axs[0]; a.plot(t, z("SITRA", "nom", "p_cond")[:, 0] * 1e3, color="#1f4fbf", label="conduction"); a.plot(t, z("SITRA", "nom", "p_sw")[:, 0] * 1e3, color="#c23b5a", lw=1, label="switching"); a.legend(ncol=2, loc="upper left"); a.margins(y=.3); a.set_ylabel("Loss (mW)"); a.set_title("(a) MOSFET losses, B1 channel")
a = axs[1]; tj = z("SITRA", "nom", "t_junc")[:, 0]; a.plot(t, tj, color="#d23a2c", lw=1); a.set_ylabel("Temperature (°C)"); a.set_ylim(39.95, None); a.margins(y=.15); a.set_xlabel("Time (s)"); a.set_xlim(0, 600); a.set_title(f"(b) Junction temperature: peak {tj.max():.2f} °C at 40 °C cabinet, limit 150 °C")
save(fig, S, "S7_mosfet_losses_and_junction_temperature")
d = os.path.join(OUT, S)
for f, n in [("schematic_top.png", "simscape_model_top_level_traffic_circuit_and_power_path"), ("schematic_traffic_circuit.png", "simscape_schematic_of_the_traffic_equivalent_circuit"), ("schematic_power_path.png", "simscape_schematic_of_the_power_path_from_230_V_mains_to_signal_heads")]:
    shutil.copy(f"{ROOT}/Results/S5_physical/{f}", f"{d}/{n}.png")

S = "stage_06_building_the_fourteen_tests"
fig, axs = plt.subplots(7, 2, figsize=(W, 10.6), gridspec_kw=dict(hspace=.62, wspace=.2))
note = {8: "starts with 50 vehicles waiting", 9: "B1 capacity halved", 10: "exit capacity cut by 80 %", 12: "B1 camera frozen", 13: "σ = 2 veh on every reading, whole run", 14: "B3 cannot get green"}
for i, a in enumerate(axs.flat):
    r = Z[f"RATE_{i+1}"]; c = Z[f"CNT_{i+1}"]; tt = np.arange(len(r))
    for k in range(3): a.step(tt, np.convolve(c[:, k], np.ones(60) / 60, "same") if i == 10 else r[:, k], where="post", color=BC[k], lw=1.6, label=BN[k])
    if i + 1 in WIN: a.axvspan(*WIN[i + 1], color="#f3d9d4", alpha=.6, lw=0)
    if i == 12: a.axvspan(0, 900, color="#f3d9d4", alpha=.6, lw=0)
    if i + 1 in note: a.text(.98, .9, note[i + 1], transform=a.transAxes, ha="right", va="top", fontsize=8.5, color="#a22")
    if i == 10: a.text(.02, .97, "60 s average of arrivals", transform=a.transAxes, va="top", fontsize=8.5, color="#a22")
    a.set_ylim(0, .38 if i in (5, 6) else .3); a.set_xlim(0, len(r) - 1); a.set_title(f"T{i+1} {TN[i]}", fontsize=9.5)
    if i % 2 == 0: a.set_ylabel("veh/s")
    if i > 11: a.set_xlabel("Time (s)")
legend_top(fig, *axs[0, 0].get_legend_handles_labels(), 3, .895); save(fig, S, "atlas_of_the_fourteen_tests_T1_to_T14_demand_and_injected_fault")
o = Z["ONE_12_SITRA"]; n = Z["ONE_13_SITRA"]
fig, axs = plt.subplots(2, 1, figsize=(W, 4.8), gridspec_kw=dict(hspace=.5))
for a, x, ti in zip(axs, (o, n), ("(a) T12: the B1 camera freezes from 200 to 500 s", "(b) T13: every reading carries noise of 2 vehicles")):
    a.plot(x[:, 7], color="#c23b5a", lw=.9, label="what the camera reports"); a.plot(x[:, 0], color="k", lw=1.2, label="true B1 queue"); a.set_title(ti); a.set_ylabel("Queue (veh)"); a.set_xlabel("Time (s)"); a.set_xlim(0, 900)
axs[0].axvspan(200, 500, color="#f3d9d4", alpha=.5, lw=0); legend_top(fig, *axs[0].get_legend_handles_labels(), 2, .93); save(fig, S, "what_the_controller_sees_when_the_camera_freezes_T12_or_is_noisy_T13")
