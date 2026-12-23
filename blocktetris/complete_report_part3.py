"""Part 3 of the Complete SITRA + ICTM-Tetris Technical Report (Chapter 10: R1-R22)."""
from .complete_report_part1 import md_table, md_fig

MAT_DISP = {
    "SITRA": "SITRA MPC",
    "Webster": "Webster",
    "Actuated": "Actuated",
    "MaxPressure": "Max-Pressure",
    "ICTMTetris": "ICTM-Tetris",
}


def evblock(figname, caption, axes, legend, shows, source, layer, why):
    return f"""### Evaluation Block: {figname}

- **Figure and Caption:** {caption}
- **Axes:** {axes}
- **Legend:** {legend}
- **What the Graph Shows:** {shows}
- **Where It Comes From:** {source}
- **Where It Sits in Power Flow:** {layer}
- **Why It Has This Shape:** {why}
"""


def _fmt(v, fmt="{:.1f}", nan_str="NC"):
    if v in ("", "NaN", "nan", None):
        return nan_str
    f = float(v)
    if f != f:
        return nan_str
    return fmt.format(f)


def build_complete_part3(D):
    mat_bl = D["mat_bl"]
    mat_s5 = D["mat_s5"]
    mat_el = D["mat_el"]
    mat_pe = D["mat_pe"]
    mat_pd = D["mat_pd"]
    rt = D["rt"]
    stats = D["mat_stats"]

    mat_ctrls = ["SITRA", "Webster", "Actuated", "MaxPressure", "ICTMTetris"]
    mat_by = {(r["Scenario"], r["Controller"]): r for r in mat_bl}

    def make_mat_delay_table(scn_ids):
        rows = []
        for sid in scn_ids:
            sname = mat_by[(sid, "SITRA")]["Name"]
            delays = {c: float(mat_by[(sid, c)]["AvgDelay_s"]) for c in mat_ctrls}
            best_c = min(delays, key=delays.get)
            cells = []
            for c in mat_ctrls:
                los = mat_by[(sid, c)]["LOS"]
                val = f"{delays[c]:.2f} ({los})"
                cells.append(f"**{val}**" if c == best_c else val)
            rows.append([sid, sname] + cells + [mat_by[(sid, "ICTMTetris")]["MaxResidual"]])
        return rows

    t1_t7_rows = make_mat_delay_table([f"T{i}" for i in range(1, 8)])
    t9_t14_rows = make_mat_delay_table([f"T{i}" for i in range(9, 15)])

    t5_t8_clr = []
    for sid in ["T5", "T6", "T7", "T8"]:
        sname = mat_by[(sid, "SITRA")]["Name"]
        for c in mat_ctrls:
            r = mat_by[(sid, c)]
            cname = f"**{MAT_DISP[c]}**" if c == "ICTMTetris" else MAT_DISP[c]
            t5_t8_clr.append([
                f"{sid} ({sname})", cname,
                _fmt(r["ClearTime_s"], "{:.1f}"), r["ClearedSeeds"],
                _fmt(r["ExcessVehS"], "{:.1f}"), _fmt(r["PeakExcess_veh"], "{:.2f}"),
            ])

    s5_rows = []
    for r in mat_s5:
        cname = f"**{MAT_DISP[r['Controller']]}**" if r["Controller"] == "ICTMTetris" else MAT_DISP[r["Controller"]]
        s5_rows.append([
            r["Scenario"], cname,
            _fmt(r["tClear_Model_s"], "{:.0f}"), _fmt(r["tClear_Circuit_s"], "{:.0f}"),
            f"{float(r['MaxErr_V'])*1e6:.2f} µV", f"{float(r['ExcessVehS']):.1f}", f"{float(r['Qpeak_veh']):.2f}",
        ])

    # the stored Simulink run of SITRA MPC is invalid (B1 gate always on): use the T6 queue model instead
    pd_rows = [['SITRA MPC', '8.0298', '15.21', '12.30', '1.0718', '–', '–', '–', '–', 'Rerun needed']]
    for r in mat_pd:
        if r["Controller"] == "SITRA":
            continue
        cname = f"**{MAT_DISP.get(r['Controller'], r['Controller'])}**" if r["Controller"] == "ICTMTetris" else MAT_DISP.get(r["Controller"], r["Controller"])
        pd_rows.append([
            cname,
            f"{float(r['AverageQueue']):.4f}",
            f"{float(r['PeakQueue']):.2f}",
            f"{float(r['PeakBranchQueue']):.2f}",
            f"{float(r['AverageB4']):.4f}",
            f"{float(r['VoltageError']):.3e}",
            f"{float(r['CurrentError']):.3e}",
            str(int(float(r["GateViolations"]))),
            f"{int(float(r['ValidSamples']))}/601",
            "PASS" if int(float(r["IntegratedPASS"])) == 1 else "FAIL",
        ])

    pe_rows = []
    for r in mat_pe:
        cname = f"**{r['Controller']}**" if r["Controller"] == "ICTM-Tetris" else r["Controller"]
        pe_rows.append([
            cname,
            f"{float(r['PeakSumVc_V']):.2f} V", f"{float(r['MeanSumVc_V']):.2f} V",
            f"{float(r['PeakStoredEnergy_J']):.2f} J", f"{float(r['MeanStoredEnergy_J']):.2f} J",
            f"{float(r['CumConductionLoss_J']):.4f} J", f"{float(r['MaxBusCurrent_A']):.2f} A",
            r["MaxKCLResidual_A"], str(int(float(r["GateSwitchEvents"]))),
        ])

    el_rows = []
    for r in mat_el:
        cname = f"**{MAT_DISP[r['Controller']]}**" if r["Controller"] == "ICTMTetris" else MAT_DISP[r["Controller"]]
        el_rows.append([
            cname,
            f"{float(r['AvgQueue_veh']):.2f}", f"{float(r['PeakQueue_veh']):.2f}",
            f"{float(r['PeakB1_veh']):.2f}", f"{float(r['MaxKCL_A']):.2e}",
            str(int(float(r["GateViolations"]))), str(int(float(r["SwitchEvents"]))),
            f"{float(r['SimscapeErr_V'])*1e6:.2f} µV",
            f"{float(r['MaxESR_mV']):.2f} / {float(r['DegESR_mV']):.2f}",
            f"{float(r['CompErr_mV']):.2e}", f"{float(r['PeakTj_C']):.2f} °C",
        ])

    stat_rows = []
    for b in ["SITRA", "Webster", "Actuated", "MaxPressure"]:
        s = stats[b]
        stat_rows.append([
            f"ICTM-Tetris v14 vs. {MAT_DISP[b]}",
            f"{s['wins']} / {s['n']}",
            f"{s['mean_diff']:+.2f} s [{s['ci_lo']:+.2f}, {s['ci_hi']:+.2f}]",
            f"{s['pct']:+.1f}%", f"{s['p_t']:.2e}", f"{s['p_w']:.2e}",
        ])

    rt_rows = []
    for c in mat_ctrls:
        ms = float(rt[c]["T6_Runtime_ms"])
        cname = f"**{MAT_DISP[c]}**" if c == "ICTMTetris" else MAT_DISP[c]
        rt_rows.append([cname, f"{ms:.2f} ms", f"{ms/600.0:.4f} ms", f"{1000.0/(ms/600.0):,.0f}$\\times$"])

    # SITRA Python Port T1-T14
    sitra_py = D["sitra_py"]
    py_rows = []
    for i in range(1, 15):
        sid = f"T{i}"
        vals = {c: sitra_py[f"{sid}|{c}"]["avgDelay"] for c in ["SITRA", "Webster", "Actuated", "MaxPressure", "BlockTetris"]}
        best_c = min(vals, key=vals.get)
        cells = [f"**{vals[c]:.2f}**" if c == best_c else f"{vals[c]:.2f}" for c in ["SITRA", "Webster", "Actuated", "MaxPressure", "BlockTetris"]]
        py_rows.append([sid] + cells)

    # SUMO Corridor & City per-event tables
    def make_sumo_table(tbl, ctrls):
        evs = ["normal peak", "accident", "monsoon rain", "festival surge", "VIP closure", "signal power failure", "CCTV failure"]
        rows = []
        for ev in evs:
            vals = {c: tbl[f"{ev}|{c}"]["delay"] for c in ctrls}
            best_c = min(vals, key=vals.get)
            cells = [f"**{vals[c]:.1f}**" if c == best_c else f"{vals[c]:.1f}" for c in ctrls]
            rows.append([ev.title()] + cells)
        # Mean row
        means = {c: sum(tbl[f"{ev}|{c}"]["delay"] for ev in evs) / len(evs) for c in ctrls}
        best_m = min(means, key=means.get)
        rows.append(["**Overall Mean**"] + [f"**{means[c]:.1f}**" if c == best_m else f"{means[c]:.1f}" for c in ctrls])
        return rows

    cor_ctrls = ["Fixed-40", "SITRA-MPC", "Actuated", "MaxPressure", "Block-Tetris v13-final (no police)", "Block-Tetris v13-final"]
    cor07_rows = make_sumo_table(D["sumo07"]["table"], cor_ctrls)
    cor10_rows = make_sumo_table(D["sumo10"]["table"], cor_ctrls)

    city_ctrls = ["Fixed-40", "SITRA-MPC", "MaxPressure", "Actuated", "Block-Tetris v13-final"]
    city_rows = make_sumo_table(D["city"]["table"], city_ctrls)

    # RESCO 8-map table
    resco = D["resco"]
    resco_ctrls = ["SUMO-static", "Actuated", "MaxPressure", "ICTM-Tetris"]
    resco_rows = []
    for m in resco["maps"]:
        vals = {c: resco["table"][m][c]["mean"] for c in resco_ctrls}
        sds = {c: resco["table"][m][c]["sd"] for c in resco_ctrls}
        best_c = min(vals, key=vals.get)
        cells = []
        for c in resco_ctrls:
            s_val = f"{vals[c]:.1f} $\\pm$ {sds[c]:.1f}"
            cells.append(f"**{s_val}**" if c == best_c else s_val)
        rank = sorted(vals.values()).index(vals["ICTM-Tetris"]) + 1
        resco_rows.append([m] + cells + [str(rank)])

    return f"""# 10. Comprehensive Empirical Results (MATLAB, Simscape, Simulink, SUMO & RESCO)

## Results Roadmap

This chapter reports **Results R1–R22** across every simulation and hardware-verification layer in the repository:
- **Part A (R1–R12): Native MATLAB R2026a, Simulink & Simscape Electrical Verification** — Frozen Part 8 equivalence (`Results/figures/`), ICTM-Tetris v14 T6 dynamics & 5 µs dead-time (`Results/ICTM_MATLAB/`), T1–T14 5-controller sweep (`Results/baselines/`), 40-run physical Simscape tracking & clearance (`Results/S5_physical/`), 5-controller Simulink Part D (`PartD_Summary.csv`), Power-Electronics PE1–PE7 (`Results/power_electronics/`), 24 V Power Path, Stage S6/S7 parasitics (`Results/S6_S7/`), paired statistics (`n=65`), and execution latency.
- **Part B (R13–R22): Python Circuit, SUMO Corridor (31 Signals), Full City (333 Signals) & RESCO (8 Maps)** — SITRA Python port verification, multi-junction circuit & N-1 contingency, Peelamedu corridor at `x0.07` & `x0.10`, full 333-signal Coimbatore city (`x0.03`), real-time city twin (with split-phasing caveat), out-of-sample RESCO 8-map benchmark, and ablations/lineage.

---

## 10.1 Result R1: Frozen Part 8 Baseline & ICTM-Tetris v14 Approach Queues (T6)

Figures 10.1 and 10.2 establish the frozen Part 8 MPC reference (`run_SITRA_Master_Simulation.m`) and compare it against native MATLAB `ICTMTetris` v14 on Scenario T6. While frozen Part 8 MPC peaks at **15.21 veh** total (12.30 veh on B1) and recovers 121 s after the surge, `ICTMTetris` v14 holds B1 to **6.55 veh** and total approach queue to **9.93 veh** (Fig. 10.2).

{md_fig("Results/figures/01_network_queue_dynamics.png", "Fig. 10.1. Frozen Part 8 MPC baseline: approach queues q1..q4 under the 200-400 s Scenario T6 demand surge.", "6.0in")}

{md_fig("Results/figures/02_total_queue_response.png", "Fig. 10.1b. Frozen Part 8 MPC baseline: cumulative queue response and surge recovery threshold.", "5.8in")}

{md_fig("Results/figures/03_external_demand_profile.png", "Fig. 10.1c. Scenario T6 deterministic arrival demand profile (normal vs. 200-400 s B1 surge).", "5.8in")}

{md_fig("Results/figures/04_mpc_green_time_allocation.png", "Fig. 10.1d. Frozen Part 8 MPC cycle-by-cycle green allocation within [12, 30] s bounds (sum = 54 s).", "5.8in")}

{md_fig("Results/figures/14_fixed_adaptive_mpc_peak_comparison.png", "Fig. 10.1e. Historical Part 6/7/8 baseline peak queue comparison (Fixed-time vs. Adaptive vs. MPC).", "5.8in")}

{md_fig("Results/ICTM_MATLAB/fig_10_1_approach_queues.png", "Fig. 10.2. ICTM-Tetris v14 approach queues q1..q4 under identical Scenario T6 arrivals (B1 peak cut from 12.30 to 6.55 veh).", "6.0in")}

{evblock("Figs. 10.1 and 10.2",
         "Figs. 10.1 & 10.2. Frozen Part 8 MPC vs. ICTM-Tetris v14 per-branch queue trajectories on T6.",
         "x: time (0–600 s); y: queue length (veh = capacitor voltage V).",
         "Branch curves B1 (Hope College), B2 (Kalapatti), B3 (Airport), and B4 (Goldwins exit); shaded 200–400 s surge.",
         "ICTM-Tetris v14 halves Branch 1 peak surge queue relative to the frozen 63 s cyclic MPC reference without starving B2 or B3.",
         "`run_SITRA_Master_Simulation.m` and `run_ictm_tetris_full_matlab_suite.m`.",
         "Layer L4 controller switching on Layer L1 MATLAB plant.",
         "Dynamic $c\\mu$ scoring services B1 immediately as arrivals triple, whereas cyclic MPC waits up to a full 63 s cycle.")}

---

## 10.2 Result R2: Cumulative Queue Envelope and KCL Mass Conservation

Across all five MATLAB controllers on T6 (Fig. 10.3), `ICTMTetris` v14 maintains the lowest cumulative queue (**peak 9.93 veh**, **mean 4.11 veh**) ahead of Max-Pressure (11.24 / 5.75 veh), Actuated (13.74 / 4.94 veh), SITRA MPC (14.79 / 6.96 veh), and Webster (24.12 / 9.97 veh). KCL conservation residuals remain at IEEE-754 machine precision ($\\le 3.89\\times 10^{{-16}}$ A, Fig. 10.4).

{md_fig("Results/ICTM_MATLAB/fig_10_2_total_queue.png", "Fig. 10.3. Total approach queue Q_B1..B3(t) across all five MATLAB controllers on Scenario T6.", "6.0in")}

{md_fig("Results/ICTM_MATLAB/fig_10_3_kcl_residual.png", "Fig. 10.4. Kirchhoff mass conservation residual across 600 s under ICTM-Tetris v14 (Max = 3.89e-16 A).", "6.0in")}

{evblock("Figs. 10.3 and 10.4",
         "Figs. 10.3 & 10.4. Cumulative approach queue comparison and KCL residual verification on T6.",
         "x: time (0–600 s); y: cumulative queue (veh) in Fig. 10.3, KCL residual (A) in Fig. 10.4.",
         "SITRA MPC, Webster, Actuated, Max-Pressure, and ICTM-Tetris v14.",
         "Time-domain surge containment and machine-precision charge/vehicle conservation.",
         "`run_ictm_tetris_full_matlab_suite.m`.",
         "Layer L1 conservation audit under Layer L4 switching.",
         "Zero numerical drift ($3.89\\times 10^{{-16}}$ A) confirms exact mass conservation across every 1 s discrete step.")}

---

## 10.3 Result R3: Discrete MOSFET Switching Equivalence and 5 µs Hardware Dead-Time

Converting `ICTMTetris` v14 active phases into binary MOSFET gate signals $g_1, g_2, g_3$ (102 transitions, 0 shoot-through overlaps, Fig. 10.5) reproduces the fluid queue trajectory with **0.00e+00 veh** error (Fig. 10.6). In `SITRA_Deadtime_Testbench.slx` (Fig. 10.7), the 5.0 µs break-before-make interlock enforces strictly non-overlapping gate transitions (`Overlap Violations = 0`).

{md_fig("Results/ICTM_MATLAB/fig_10_4_switching_states.png", "Fig. 10.5. Discrete MOSFET gate switching states g1, g2, g3 under ICTM-Tetris v14 on Scenario T6 (102 transitions, 0 shoot-through).", "6.0in")}

{md_fig("Results/ICTM_MATLAB/fig_10_5_model_vs_switching.png", "Fig. 10.6. Fluid model vs. discrete MOSFET switched queue equivalence under ICTM-Tetris v14 (Max Error = 0.00e+00 veh).", "6.0in")}

{md_fig("Results/figures/05_discrete_switching_state.png", "Fig. 10.6b. Frozen Part 9 discrete active-phase switching trajectory u(k) in {0,1,2,3}.", "5.8in")}

{md_fig("Results/figures/06_switching_commands.png", "Fig. 10.6c. Frozen Part 9 binary MOSFET gate commands g1, g2, g3.", "5.8in")}

{md_fig("Results/figures/07_part8_vs_switching_total_queue.png", "Fig. 10.6d. Frozen Part 8 fluid vs. Part 9 switched total queue overlay (0.00 veh error).", "5.8in")}

{md_fig("Results/figures/08_b1_queue_equivalence.png", "Fig. 10.6e. Branch 1 (Hope College) Part 8 vs. Part 9 switched queue equivalence.", "5.8in")}

{md_fig("Results/figures/09_queue_trajectory_error.png", "Fig. 10.6f. Part 8 vs. Part 9 switched trajectory error (IEEE-754 zero).", "5.8in")}

{md_fig("Results/figures/10_conservation_residual.png", "Fig. 10.6g. Part 8 vs. Part 9 KCL conservation residual verification.", "5.8in")}

{md_fig("Results/figures/11_network_schematic.png", "Fig. 10.6h. MATLAB-generated SITRA 4-branch network schematic.", "5.6in")}

{md_fig("Results/figures/12_switching_architecture.png", "Fig. 10.6i. Controller-to-MOSFET switching architecture diagram.", "5.6in")}

{md_fig("Results/figures/13_conceptual_power_electronics_layer.png", "Fig. 10.6j. Conceptual DC-bus power-electronics switching layer.", "5.6in")}

{md_fig("Results/ICTM_MATLAB/fig_10_5b_deadtime_5us.png", "Fig. 10.7. Part C 5.0-microsecond break-before-make semiconductor dead-time interlock verification (0 overlap violations).", "6.0in")}

{evblock("Figs. 10.5–10.7",
         "Figs. 10.5–10.7. Discrete gate commands, switching equivalence, and 5 us dead-time verification.",
         "x: time (0–600 s; 80–240 us in Fig. 10.7); y: gate state (0/1) and queue error (veh).",
         "g1, g2, g3 channels; fluid reference vs. discrete switched trace.",
         "Exact mathematical equivalence between traffic phases and hardware-interlocked MOSFET gate drives.",
         "`run_ictm_tetris_full_matlab_suite.m` and `SITRA_Deadtime_Testbench.slx`.",
         "Layer L4 switching commands into Layer L1 hardware blanking interlock.",
         "Mandatory 3 s all-yellow intervals and 5 us blanking prevent simultaneous phase conduction.")}

---

## 10.4 Result R4: MATLAB 5-Controller Demand Sweep (Scenarios T1–T7 & T1–T14 Scaling)

Table 10.1 and Figs. 10.8–10.11 report the full native MATLAB benchmark across T1–T7 (`baselines/run_baseline_comparison.m`). **`ICTMTetris` v14 achieves the lowest average control delay in 14 of 14 scenarios (T1–T14)**, lowering oversaturated T4 delay to **96.34 s/veh** (vs 107.52 s Actuated, 128.38 s Webster, 130.92 s Max-Pressure, 136.97 s SITRA MPC) and T7 Poisson surge delay to **15.90 s/veh (LOS B)**.

Table 10.1: Native MATLAB R2026a multi-controller benchmark across scenarios T1–T7 (AvgDelay [s/veh] and HCM LOS; best in bold). Source: `Results/baselines/baseline_comparison.csv`.

{md_table(["ID", "Scenario", "SITRA MPC", "Webster", "Actuated", "Max-Pressure", "ICTM-Tetris v14", "ICTM KCL (A)"], t1_t7_rows)}

{md_fig("Results/baselines/fig1_queue_vs_time.png", "Fig. 10.8. Queue trajectories (B1+B2+B3) vs. time across Scenarios T1-T4 for all five MATLAB controllers.", "6.0in")}

{md_fig("Results/baselines/fig2_delay_vs_demand.png", "Fig. 10.9. Average control delay vs. demand intensity across T1-T4 (log scale with HCM LOS A-F bands).", "6.0in")}

{md_fig("Results/baselines/fig3_throughput.png", "Fig. 10.10. Exit throughput to Goldwins (B4) across all 14 MATLAB scenarios (T1-T14).", "6.0in")}

{md_fig("Results/baselines/fig4_max_queue.png", "Fig. 10.11. Maximum single-approach queue length across all 14 MATLAB scenarios (T1-T14).", "6.0in")}

{evblock("Figs. 10.8–10.11",
         "Figs. 10.8–10.11. Multi-controller queue traces, delay vs. demand, throughput, and peak queue across T1–T14.",
         "x: time (0–900 s), demand (0.15–0.50 veh/s), or scenario ID (T1–T14); y: queue (veh), log delay (s/veh), throughput (veh/h).",
         "SITRA MPC (blue), Webster (orange), Actuated (green), Max-Pressure (purple), ICTM-Tetris (gold).",
         "ICTM-Tetris v14 stays below every baseline across all demand regimes while maximizing bottleneck throughput.",
         "`baselines/run_baseline_comparison.m` and `Results/baselines/baseline_comparison.csv`.",
         "Layer L4 controller scaling on Layer L1 MATLAB plant; Layer L5 HCM LOS.",
         "Clearance-aware max-green and learned arrival trends widen ICTM-Tetris's advantage in high and oversaturated demand.")}

---

## 10.5 Result R5: Step, Surge & Overload Congestion Clearance (Scenarios T5–T8)

Table 10.2 and Figs. 10.12–10.14 compare transient recovery across T5–T8. ICTM-Tetris v14 clears deterministic T6 in **72.0 s** (vs 106.0 s SITRA MPC; Webster & Max-Pressure fail to clear), clears T7 in **52.0 s** (lowest ExcessVehS **242.5 veh·s**), and clears Congested Start T8 in **450.0 s** (vs 484.4 s Actuated, 643.8 s SITRA MPC).

Table 10.2: Native MATLAB twin-run clearance times and excess vehicle-seconds across T5–T8. Source: `Results/baselines/baseline_comparison.csv`.

{md_table(["Scenario", "Controller", "Clear Time (s)", "Cleared Seeds", "ExcessVehS", "Peak Excess (veh)"], t5_t8_clr)}

{md_fig("Results/baselines/fig5_step_response.png", "Fig. 10.12. Step-demand transient response (Scenario T5: 0.15 -> 0.35 -> 0.25 veh/s) across all five controllers.", "6.0in")}

{md_fig("Results/baselines/fig6_part8_surge.png", "Fig. 10.13. Part 8 deterministic surge response (Scenario T6) across all five controllers.", "6.0in")}

{md_fig("Results/baselines/fig7_clearance_time.png", "Fig. 10.14. Twin-run congestion clearance time comparison across overload scenarios T5-T8 (red X = not cleared).", "6.0in")}

{evblock("Figs. 10.12–10.14",
         "Figs. 10.12–10.14. Step response, Part 8 surge envelope, and twin-run clearance times across T5–T8.",
         "x: time (s) or scenario ID (T5–T8); y: queue (veh) or mean clearance time (s).",
         "SITRA MPC, Webster, Actuated, Max-Pressure, ICTM-Tetris (gold); red X = not cleared.",
         "Dynamic surge containment and recovery speed across overload disturbances.",
         "`baselines/run_baseline_comparison.m`.",
         "Layer L4 recovery dynamics; Layer L5 twin-run clearance.",
         "Immediate stack-exhaustion switching clears T6–T8 rapidly without cyclic phase-waste.")}

---

## 10.6 Result R6: Physical Simscape Circuit Tracking, MOSFET Channels & Charge (`SITRA_S5_Physical.slx`)

Replaying `ICTMTetris` v14 T6 commands through `SITRA_S5_Physical.slx` produces physical capacitor voltages matching discrete queue references within **1.40 µV** (Figs. 10.15–10.16), strictly mutually exclusive MOSFET channel gating (`0` overlaps, Fig. 10.17), and exact cumulative charge conservation (Fig. 10.18).

{md_fig("Results/ICTM_MATLAB/fig_10_8_simscape_vc_vs_qref.png", "Fig. 10.15. Physical Simscape capacitor voltages (solid) vs. ICTM-Tetris v14 discrete references (dotted) on T6 (Max Err = 1.40 uV).", "6.0in")}

{md_fig("Results/ICTM_MATLAB/fig_10_9_simscape_tracking_error.png", "Fig. 10.16. Physical Simscape voltage tracking error |v_C - q_ref| across all four branches under ICTM-Tetris v14.", "6.0in")}

{md_fig("Results/S5_physical/fig_mosfet_channels_and_interlock.png", "Fig. 10.17. Simscape S5 MOSFET gate channels (S1, S2, S3) and mutual-exclusion check under ICTM-Tetris v14 (zoom 180-320 s, 0 violations).", "6.0in")}

{md_fig("Results/S5_physical/fig_physical_currents_and_charge.png", "Fig. 10.18. Simscape S5 physical branch discharge currents and cumulative transferred charge Q(t) under ICTM-Tetris v14.", "6.0in")}

{md_fig("Results/S5_physical/fig_vC_vs_qRef.png", "Fig. 10.18b. Simscape S5 baseline SITRA MPC capacitor voltages vs. discrete queue references.", "5.8in")}

{md_fig("Results/S5_physical/fig_error.png", "Fig. 10.18c. Simscape S5 baseline SITRA MPC voltage tracking error (< 1.30 uV).", "5.8in")}

{md_fig("Results/S5_physical/fig_power_path.png", "Fig. 10.18d. Simscape S5 Power Path baseline 24 V buck regulation and interlock waveform.", "5.8in")}

{md_fig("Results/S5_physical/fig_s6_s7_parasitics_and_thermal.png", "Fig. 10.18e. Simscape S5 + Stage S6/S7 combined parasitic and thermal verification.", "5.8in")}

{md_fig("Results/S5_physical/fig_physical_4controller_comparison.png", "Fig. 10.18f. Simscape S5 4-controller physical voltage comparison on Scenario T6.", "5.8in")}

{md_fig("Results/S5_physical/fig_physical_8scenario_benchmark.png", "Fig. 10.18g. Simscape S5 8-scenario physical tracking error summary.", "5.8in")}

{evblock("Figs. 10.15–10.18",
         "Figs. 10.15–10.18. Physical Simscape voltage tracking, error, MOSFET interlock, and cumulative charge on T6.",
         "x: time (0–600 s; zoom 180–320 s in Fig. 10.17); y: voltage (V), error (uV), gate state, current (A), charge (C).",
         "Branches B1–B4 and MOSFET channels S1–S3.",
         "Zero-code-block Simscape electrical network reproduces ICTM-Tetris v14 queue physics to 1.40 uV.",
         "`run_ictm_tetris_full_matlab_suite.m` and `run_power_electronics_5ctrl_plots.m`.",
         "Layer L1 physical Simscape DAE solver driven by Layer L4 ICTM-Tetris v14.",
         "Ideal 1 F capacitor DAE integration matches discrete charge balance to microvolt precision.")}

---

## 10.7 Result R7: 40-Run Physical Simscape Clearance (`SITRA_S5_Physical.slx`)

All **40 physical Simscape simulations** (`run_controllers_on_S5_physical.m`: 5 controllers $\\times$ 8 dynamic scenarios) pass $|v_C - q_{{ref}}| < 1\\ \\mathrm{{mV}}$ (`1.30–8.20 µV`) with **0.0 s** model-vs-circuit clearance discrepancy (Table 10.3, Fig. 10.19). Notably, **`ICTMTetris` v14 is the ONLY controller to clear Step demand (220 s)** on the physical circuit, cuts Congested Start clearance to **416 s** (vs 517 s Actuated), Platoon B2 excess queue to **732.6 veh·s** (vs 1362.5 Actuated), and Signal Stuck Off B3 clearance to **77 s** (vs 159 s Actuated).

Table 10.3: All 40 physical Simscape circuit simulations (`SITRA_S5_Physical.slx`). Source: `Results/S5_physical/controller_clearance_physical.csv`.

{md_table(["Scenario", "Controller", "Model Clear (s)", "Circuit Clear (s)", "Max $|v_C - q_{ref}|$", "ExcessVehS", "Peak $Q$ (V)"], s5_rows)}

{md_fig("Results/S5_physical/fig_clearance_physical.png", "Fig. 10.19. Physical Simscape circuit clearance grid (8 dynamic scenarios x 5 controllers = 40 physical runs).", "6.0in")}

{evblock("Fig. 10.19",
         "Fig. 10.19. Physical Simscape circuit clearance trajectories across 8 dynamic scenarios (40 runs).",
         "x: time (0–600 s or 0–900 s); y: physical capacitor voltage sum (V = veh).",
         "SITRA MPC, Webster, Actuated, Max-Pressure, and ICTM-Tetris v14.",
         "Physical capacitor clearance trajectories across all 8 disturbance scenarios.",
         "`run_controllers_on_S5_physical.m` and `Results/S5_physical/controller_clearance_physical.csv`.",
         "Layer L4 controllers driving Layer L1 Simscape network; Layer L5 clearance metric.",
         "Microvolt fidelity ensures exact physical clearance, with ICTM-Tetris v14 clearing Step demand in 220 s where all 4 baselines fail to clear.")}

---

## 10.8 Result R8: Simulink Part D 5-Controller Integrated Validation (`SITRA_S2_test_ControllerCompare.slx`)

Wiring `ICTMTetris_T6.mat` as the 5th input (`active_ICTMTetris` / `gates_ICTMTetris`) into `Active_Phase_Selector` and `Gate_Selector` (`run_part_d_integrated.m`) confirms that Webster, Actuated, Max-Pressure and ICTM-Tetris pass `SITRA_S2_test_ControllerCompare.slx` (Table 10.4; the script also printed PASS for SITRA MPC, but that run is invalid, see the correction below the table), with `ICTMTetris` achieving the lowest average queue (**4.8329 veh**), lowest peak queue (**10.35 veh**), **0.000e+00 V** voltage error, and **0** gate violations.

Table 10.4: Simulink Part D 5-controller integrated electrical validation (`SITRA_S2_test_ControllerCompare.slx`, T6). Source: `Results/PartD_Integrated_Validation/PartD_Summary.csv`.

{md_table(["Controller", "Avg Q (veh)", "Peak Q (veh)", "Peak B1 (veh)", "Avg B4 (veh)", "Voltage Err", "Current Err", "Gate Viol.", "Valid Samples", "Status"], pd_rows)}

Correction (23 December 2026): the stored Simulink run of SITRA MPC is invalid. Its B1 gate stays on for all 601 samples and B2 and B3 are never served, so the value 36.3326 veh printed here earlier was wrong. The SITRA MPC row now gives the queue model for the same T6 test, computed as for the other rows (it reproduces the Webster, Actuated and Max-Pressure values exactly). Its Simulink columns stay open until the run is repeated. The T1–T14 delays are not affected.

---

## 10.9 Result R9: Power-Electronics Electrical-Domain Characterization (PE1–PE7)

Evaluating all five controllers strictly as power-electronic switching policies on Scenario T6 (`run_power_electronics_5ctrl_plots.m`, Table 10.5, Figs. 10.20–10.26) shows `ICTMTetris` v14 reduces peak electrostatic stored energy $E = \\frac{{1}}{{2}}\\sum C v_C^2$ to **24.62 J** (mean **4.57 J**)—**10.3$\\times$ lower than Webster (253.10 J)** and **3.1$\\times$ lower than SITRA MPC (77.28 J)**—while cumulative $I^2 R_{{on}}$ conduction dissipation remains invariant (**0.8099 J**) due to charge conservation.

Table 10.5: Power-electronics electrical-domain metrics across all five controllers on T6 ($C_{{eq}} = 1\\ \\mathrm{{F}}$, $R_{{on}} = 10\\ \\mathrm{{m}}\\Omega$). Source: `Results/power_electronics/pe_5ctrl_summary.csv`.

{md_table(["Controller", "Peak $\\Sigma v_C$", "Mean $\\Sigma v_C$", "Peak $E_{stored}$", "Mean $E_{stored}$", "Conduction Loss", "Max $I_{bus}$", "Max KCL", "Switches"], pe_rows)}

{md_fig("Results/power_electronics/PE1_capacitor_voltages.png", "Fig. 10.20. PE1: Branch capacitor voltages v_C1..v_C4 under ICTM-Tetris v14 switching on T6.", "5.8in")}

{md_fig("Results/power_electronics/PE2_branch_currents.png", "Fig. 10.21. PE2: Branch discharge currents i_out,1..i_out,4 under ICTM-Tetris v14 on T6.", "5.8in")}

{md_fig("Results/power_electronics/PE3_gate_timing.png", "Fig. 10.22. PE3: MOSFET gate timing g1..g3 and mutual-exclusion sum under ICTM-Tetris v14 (zoom 180-320 s).", "5.8in")}

{md_fig("Results/power_electronics/PE4_bus_and_bottleneck.png", "Fig. 10.23. PE4: Junction DC bus current vs. downstream B4 bottleneck (0.45 A) and exit capacitor voltage v_C4(t).", "5.8in")}

{md_fig("Results/power_electronics/PE5_energy_and_losses.png", "Fig. 10.24. PE5: Capacitive electrostatic energy E(t) and cumulative MOSFET I^2*R_on conduction losses.", "5.8in")}

{md_fig("Results/power_electronics/PE6_kcl_residuals.png", "Fig. 10.25. PE6: KCL conservation residuals across all five controllers on T6 (log scale).", "5.8in")}

{md_fig("Results/power_electronics/PE7_controller_electrical_comparison.png", "Fig. 10.26. PE7: Five-controller electrical-domain comparison dashboard on T6 (ICTM-Tetris v14 in gold).", "6.0in")}

{evblock("Figs. 10.20–10.26",
         "Figs. 10.20–10.26 (PE1–PE7). Power-electronics electrical characterization across all five controllers on T6.",
         "x: time (0–600 s; zoom 180–320 s); y: voltage (V), current (A), energy (J), conduction loss (J), log KCL (A).",
         "B1–B4 branch traces and 5-controller comparison (ICTM-Tetris v14 in gold).",
         "ICTM-Tetris v14 minimizes peak electrostatic energy (24.62 J) at invariant conduction loss (0.8099 J) and machine-precision KCL.",
         "`run_power_electronics_5ctrl_plots.m` and `Results/power_electronics/pe_5ctrl_summary.csv`.",
         "Layer L1 capacitive energy storage and MOSFET conduction loss.",
         "Quadratic energy scaling ($0.5 C v_C^2$) amplifies queue suppression into a 3x-10x stored energy reduction.")}

---

## 10.10 Result R10: Power Distribution Path, Stage S6 Parasitics & Stage S7 Thermal Equilibrium

Simulating `Power_Path` in `SITRA_S5_Physical.slx` (Fig. 10.27) verifies a **47.07 V** DC-link and **23.99 V** regulated buck bus (`[22.25, 25.94]` V), while blocking an injected dual-green command (`[1, 1, 0]`) to 0 A (`DualOn = 0`). Stage S6 ESR compensation eliminates 3.25 / 6.50 mV ohmic error down to **$4.44\\times 10^{{-13}}$ mV** (Fig. 10.28), and Stage S7 MOSFET junction temperature equilibrates at **40.90 °C** (Fig. 10.29, Table 10.6).

Table 10.6: Electrical conservation, Simscape S5 tracking, and Stage S6/S7 parasitic verification on T6. Source: `Results/S5_physical/ictm_tetris_electrical_suite.csv`.

{md_table(["Controller", "Avg $Q$ (V)", "Peak $Q$ (V)", "Peak B1 (V)", "Max KCL (A)", "Gate Viol.", "Switches", "S5 Err", "ESR Nom/EoL (mV)", "Comp Err (mV)", "Peak $T_j$"], el_rows)}

{md_fig("Results/ICTM_MATLAB/fig_10_11_power_path_transient.png", "Fig. 10.27. Simscape Power Path transient: 47.07 V DC-link, 23.99 V regulated buck bus, and illegal dual-green interlock blocking.", "6.0in")}

{md_fig("Results/S6_S7/S6_ICTM_Tetris_parasitics.png", "Fig. 10.28. Stage S6 (ICTM-Tetris v14, T6): Branch-1 capacitor terminal voltage under nominal (5 mOhm) and EoL (10 mOhm) ESR with active compensation.", "5.8in")}

{md_fig("Results/S6_S7/S7_ICTM_Tetris_thermal.png", "Fig. 10.29. Stage S7 (ICTM-Tetris v14, T6): MOSFET dynamic dissipation and junction thermal equilibrium (40.90 C vs 150 C rating).", "5.8in")}

{evblock("Figs. 10.27–10.29",
         "Figs. 10.27–10.29. Power Path regulation, Stage S6 ESR compensation, and Stage S7 thermal equilibrium.",
         "x: time (0–0.7 s in Fig. 10.27; 0–600 s in Figs. 10.28–10.29); y: voltage (V/mV), current (A), power (W), temp (°C).",
         "DC-link, 24 V bus, raw vs. compensated terminal voltage, P_cond, P_sw, and T_j.",
         "Cabinet power regulation, shoot-through rejection, sub-picovolt ESR compensation, and >109 °C thermal margin.",
         "`run_ictm_tetris_full_matlab_suite.m` and `run_ictm_tetris_electrical_suite.m`.",
         "Layers L1–L3 power conversion, hardware interlock, and non-ideal parasitics.",
         "Feedforward ESR subtraction cancels ohmic ripple and low switching frequency (102 switches / 600 s) keeps silicon heating <1 °C.")}

---

## 10.11 Result R11: Disturbance & Fault Injection Suite (T9–T14), Paired Stats & MATLAB Runtime

Table 10.7 and Fig. 10.30 evaluate all five controllers across faults T9–T14. **`ICTMTetris` v14 wins 6 of 6 fault scenarios** (T9: 16.96 s, T10: 20.01 s, T11: 32.45 s, T12: 18.13 s, T13: 19.10 s, T14: 17.59 s), beating both Actuated and SITRA MPC on every fault. Across all 65 stochastic pairs (Table 10.8), `ICTMTetris` v14 wins 63–65 of 65 runs ($p_w \\le 7.99\\times 10^{{-12}}$), executing in **{float(rt['ICTMTetris']['T6_Runtime_ms']):.2f} ms** per 600-step T6 run (Table 10.9).

Table 10.7: Native MATLAB disturbance and fault injection benchmark across T9–T14 (AvgDelay [s/veh] and LOS; best in bold). Source: `Results/baselines/baseline_comparison.csv`.

{md_table(["ID", "Scenario", "SITRA MPC", "Webster", "Actuated", "Max-Pressure", "ICTM-Tetris v14", "ICTM KCL (A)"], t9_t14_rows)}

{md_fig("Results/baselines/fig8_injection_clearance.png", "Fig. 10.30. Disturbance and fault injection clearance comparison across Scenarios T9-T14 (mean +/- std).", "6.0in")}

{evblock("Fig. 10.30",
         "Fig. 10.30. Fault injection clearance times across Scenarios T9–T14.",
         "x: scenario ID (T9–T14); y: mean twin-run clearance time (s) with +/- 1 SD bars.",
         "SITRA MPC, Webster, Actuated, Max-Pressure, and ICTM-Tetris v14 (gold).",
         "ICTM-Tetris v14 eliminates Actuated's T13 noise collapse (73.0 s vs 424.3 s) and leads T9 and T14 clearance.",
         "`baselines/run_baseline_comparison.m`.",
         "Layer L4 KCL observer and fault-isolation guards; Layer L5 clearance metric.",
         "8 s frozen-sensor isolation, Huber innovation damping, and 3-step no-flow detection protect against T12–T14 faults.")}

Table 10.8: Paired statistical significance across 65 stochastic MATLAB runs (T1–T5, T7–T14 $\\times$ 5 seeds). Source: `Results/baselines/baseline_runs_per_seed.csv`.

{md_table(["Comparison", "Paired Wins", "Mean Diff [95% CI]", "Relative Change", "Paired $t$-test $p$", "Wilcoxon $p$"], stat_rows)}

Table 10.9: Measured MATLAB R2026a execution time for 600-step Scenario T6 simulation. Source: `Results/ICTM_MATLAB/matlab_runtime_and_power.csv`.

{md_table(["Controller", "600-Step Runtime", "Mean Per-Step Latency", "Real-Time Margin (1.0 s Step)"], rt_rows)}

---

## 10.12 Result R12: SITRA Python Port Verification & Multi-Junction Circuit Benchmark

Table 10.10 and Fig. 10.31 confirm the Python SITRA benchmark (`blocktetris/sitra_bench.py`, max port error 0.002% against MATLAB), where Block-Tetris achieves the lowest delay in **13 of 14 scenarios**. Figures 10.32–10.35 summarize the multi-junction Python electrical circuit (`blocktetris/circuit.py`) across S0–S7, capacity scaling, and $N-1$ contingency recovery.

Table 10.10: Python SITRA benchmark port verification across T1–T14 (AvgDelay [s/veh]; best in bold). Source: `Results/BlockTetris/sitra/results.json`.

{md_table(["Scenario", "SITRA MPC", "Webster", "Actuated", "Max-Pressure", "Block-Tetris"], py_rows)}

{md_fig("Results/BlockTetris/sitra/fig9_sitra_benchmark.png", "Fig. 10.31. Python SITRA T1-T14 benchmark (lowest delay in 13 of 14 scenarios, max port error 0.002%).", "5.9in")}

{md_fig("Results/BlockTetris/fig1_comparison_bars.png", "Fig. 10.32. Multi-junction Python circuit benchmark: average delay across scenarios S0-S7.", "5.9in")}

{md_fig("Results/BlockTetris/fig2_clearance.png", "Fig. 10.33. Multi-junction Python circuit: post-incident congestion clearance times across S1-S7.", "5.9in")}

{md_fig("Results/BlockTetris/fig3_queue_levels.png", "Fig. 10.33b. Multi-junction circuit queue levels across approaches under Block-Tetris.", "5.8in")}

{md_fig("Results/BlockTetris/fig4_pressure_wave_S2.png", "Fig. 10.33c. Pressure-wave propagation across junctions during Scenario S2 downstream blockage.", "5.8in")}

{md_fig("Results/BlockTetris/fig4_pressure_wave_S7.png", "Fig. 10.33d. Pressure-wave propagation during Scenario S7 compound surge and blockage.", "5.8in")}

{md_fig("Results/BlockTetris/fig5_junction_levels_S2.png", "Fig. 10.33e. Individual junction queue level traces during Scenario S2.", "5.8in")}

{md_fig("Results/BlockTetris/fig6_tau_learning.png", "Fig. 10.33f. Online saturation-flow / headway learning trajectory across time.", "5.8in")}

{md_fig("Results/BlockTetris/circuit/fig7_capacity_curve.png", "Fig. 10.34. Multi-junction circuit capacity curve: delay scaling with demand intensity.", "5.8in")}

{md_fig("Results/BlockTetris/circuit/fig8_n1_contingency.png", "Fig. 10.35. N-1 contingency analysis: downstream blockage resilience in the multi-junction circuit.", "5.8in")}

{evblock("Figs. 10.31–10.35",
         "Figs. 10.31–10.35. Python SITRA port benchmark and multi-junction circuit capacity/contingency analysis.",
         "x: scenario ID or demand level; y: average delay (s/veh) or clearance time (s).",
         "Fixed-40, Max-Pressure, BT-v1, BT-v2 / Block-Tetris.",
         "Cross-language parity and multi-junction circuit resilience under N-1 link failures.",
         "`blocktetris/sitra_bench.py` and `blocktetris/circuit_experiments.py`.",
         "Multi-junction circuit abstraction feeding SUMO corridor architecture.",
         "Exit-road relay and $c\\mu$ packing prevent upstream spill-back during N-1 capacity drops.")}

---

## 10.13 Result R13: SUMO Peelamedu Corridor (31 Signals, Demand `x0.07` and `x0.10`)

Tables 10.11–10.12 and Figs. 10.36–10.37 report microscopic SUMO results on the 31-signal Peelamedu corridor across 7 events $\\times$ 3 test seeds (seeds 11–13, `sumo_experiments.py`). At demand `0.07`, ICTM-Tetris (`Block-Tetris v13-final`) averages **423.2 s** vs **486.9 s** Max-Pressure (**−13.1%**, 19/21 wins, $p_w=0.0002$) and **501.8 s** Actuated (**−15.7%**, 19/21 wins, $p_w=0.0001$), while without police dispatch it achieves **451.6 s** (**−7.2%** vs Max-Pressure). Its single weakest event at `0.07` is *festival surge* (**+2.7%** vs Max-Pressure: 625.8 vs 609.3 s). At demand `0.10`, ICTM-Tetris averages **784.7 s** vs **880.1 s** Max-Pressure (**−10.8%**, 21/21 wins) and **877.5 s** Actuated (**−10.6%**, 21/21 wins; without police **806.9 s**, **−8.3%** vs Max-Pressure).

Table 10.11: SUMO Peelamedu 31-signal corridor at demand `x0.07` (mean delay [s] over seeds 11–13; best in bold). Source: `Results/BlockTetris/sumo_peelamedu/results_x0.07.json`.

{md_table(["Event", "Fixed-40", "SITRA-MPC", "Actuated", "Max-Pressure", "v13 (No Police)", "ICTM-Tetris v13"], cor07_rows)}

Table 10.12: SUMO Peelamedu 31-signal corridor at demand `x0.10` (mean delay [s] over seeds 11–13; best in bold). Source: `Results/BlockTetris/sumo_peelamedu/results_x0.1.json`.

{md_table(["Event", "Fixed-40", "SITRA-MPC", "Actuated", "Max-Pressure", "v13 (No Police)", "ICTM-Tetris v13"], cor10_rows)}

{md_fig("Results/BlockTetris/sumo_peelamedu/sumo1_delay_by_event_x0.07.png", "Fig. 10.36. SUMO Peelamedu 31-signal corridor delay by event at demand x0.07 (seeds 11-13).", "6.0in")}

{md_fig("Results/BlockTetris/sumo_peelamedu/sumo1_delay_by_event_x0.1.png", "Fig. 10.37. SUMO Peelamedu 31-signal corridor delay by event at demand x0.10 (seeds 11-13, ICTM-Tetris wins 21/21 runs).", "6.0in")}

{evblock("Figs. 10.36 and 10.37",
         "Figs. 10.36 & 10.37. SUMO Peelamedu corridor delay across 7 events at demand x0.07 and x0.10.",
         "x: 7 stress events; y: mean vehicle delay (s).",
         "Fixed-40, Actuated, Max-Pressure, SITRA-MPC, SCOOT-like, SCATS-like, and ICTM-Tetris variants.",
         "ICTM-Tetris leads across almost all events at x0.07 (weakest: festival surge +2.7%) and sweeps 21/21 runs at x0.10.",
         "`Results/BlockTetris/sumo_peelamedu/results_x0.07.json` and `results_x0.1.json`.",
         "31-signal SUMO arterial network with 60 m camera estimator and police/reroute dispatch.",
         "Corridor metering and exit-road relay prevent arterial spill-back while Huber estimation absorbs CCTV failures.")}

---

## 10.14 Result R14: Full Coimbatore City (333 Signals, `x0.03`) & Real-Time Twin (With Caveat)

Across the full **333-signal** Coimbatore OpenStreetMap network (Table 10.13, Figs. 10.38–10.40), ICTM-Tetris averages **283.3 s**—winning **7 of 7 events** and **14 of 14** paired runs—cutting delay by **−32.1%** vs Actuated (**417.3 s**), **−37.0%** vs SITRA-MPC (**449.5 s**), **−50.1%** vs Max-Pressure (**567.4 s**), and **−55.3%** vs Fixed-40 (**633.6 s**). Estimator RMSE at `0.10` drops from **12.5 W** (raw camera) to **7.4 W** (`sumo_estimator.py`). Figures 10.41–10.42 show the supplementary `city_full` / `realtime` electrical-twin plots; **caveat:** the `realtime/` twin baselines used split phasing, so its 2–3$\\times$ margins are secondary context and **not** headline claims.

Table 10.13: SUMO Full Coimbatore City (333 signals, demand `x0.03`, seeds 11–12) mean delay [s]. Source: `Results/BlockTetris/sumo_city/results_x0.03.json`.

{md_table(["Event", "Fixed-40", "SITRA-MPC", "Max-Pressure", "Actuated", "ICTM-Tetris"], city_rows)}

{md_fig("Results/BlockTetris/sumo_city/sumo1_delay_by_event_x0.03.png", "Fig. 10.38. SUMO 333-signal Coimbatore city delay by event (best in 7/7 events, -32.1% vs Actuated).", "6.0in")}

{md_fig("Results/BlockTetris/city/city_map_block-tetris.png", "Fig. 10.39. Coimbatore 333-signal city spatial queue map under ICTM-Tetris.", "5.6in")}

{md_fig("Results/BlockTetris/city/city_map_fixed-40.png", "Fig. 10.40. Coimbatore 333-signal city spatial queue map under Fixed-40 (widespread gridlock).", "5.6in")}

{md_fig("Results/BlockTetris/city_full/rt1_delay_by_event.png", "Fig. 10.41. City-full real-time twin delay by event (supplementary context; split-phase baseline caveat applies).", "5.8in")}

{md_fig("Results/BlockTetris/city_full/rt2_relative_heatmap.png", "Fig. 10.41b. City-full real-time twin relative delay heatmap across 7 events.", "5.8in")}

{md_fig("Results/BlockTetris/city_full/rt3_queue_timeseries.png", "Fig. 10.41c. City-full real-time twin cumulative queue time series.", "5.8in")}

{md_fig("Results/BlockTetris/city_full/rt4_clearance.png", "Fig. 10.41d. City-full real-time twin post-event clearance comparison.", "5.8in")}

{md_fig("Results/BlockTetris/city_full/rt5_map_accident_block-tetris.png", "Fig. 10.41e. City-full accident scenario spatial queue map under Block-Tetris.", "5.6in")}

{md_fig("Results/BlockTetris/city_full/rt5_map_accident_scats-like.png", "Fig. 10.41f. City-full accident scenario spatial queue map under SCATS-like.", "5.6in")}

{md_fig("Results/BlockTetris/realtime/rt1_delay_by_event.png", "Fig. 10.42a. Real-time electrical twin delay by event (split-phase baseline caveat).", "5.8in")}

{md_fig("Results/BlockTetris/realtime/rt2_relative_heatmap.png", "Fig. 10.42b. Real-time electrical twin relative delay heatmap (split-phase baseline caveat: not a headline result).", "5.8in")}

{md_fig("Results/BlockTetris/realtime/rt3_queue_timeseries.png", "Fig. 10.42c. Real-time electrical twin queue time series (split-phase baseline caveat).", "5.8in")}

{md_fig("Results/BlockTetris/realtime/rt4_clearance.png", "Fig. 10.42d. Real-time electrical twin clearance comparison (split-phase baseline caveat).", "5.8in")}

{evblock("Figs. 10.38–10.42",
         "Figs. 10.38–10.42. 333-signal Coimbatore city SUMO evaluation and supplementary real-time twin maps.",
         "x: 7 events or city longitude; y: delay (s) or latitude.",
         "Controller bars and spatial queue heatmaps.",
         "City-wide 32% delay reduction over Actuated and 50% over Max-Pressure across all 7 events.",
         "`Results/BlockTetris/sumo_city/results_x0.03.json` and `city_full/`.",
         "333-signal urban network with perimeter metering and smart police alerts.",
         "Max-Pressure gridlocks on oversaturated city loops without downstream blockage guards, whereas ICTM-Tetris meters inflows.")}

---

## 10.15 Result R15: Out-of-Sample RESCO 8-Map Benchmark

Table 10.14 reports out-of-sample generalization on the 8 public RESCO v2.0 scenarios (`Results/BlockTetris/resco/results.json`), run with zero per-map tuning. ICTM-Tetris ranks **1st on 4 maps** (Cologne Corridor 25.9 s, Ingolstadt Single 15.2 s, 4x4 Grid 24.8 s, 4x4 Avenues 706.9 s), ties 1st on Cologne Region (25.8 s), and trails Actuated on Cologne Single (32.3 vs 30.2 s) and Ingolstadt Corridor/Region (54.2 vs 33.3 s; 111.2 vs 95.9 s).

Table 10.14: Out-of-sample RESCO 8-map benchmark (mean delay $\\pm$ SD [s] over 5 seeds, SUMO 1.28; best in bold). Source: `Results/BlockTetris/resco/results.json`.

{md_table(["Map", "SUMO-static", "Actuated", "Max-Pressure", "ICTM-Tetris", "ICTM Rank"], resco_rows)}

---

## 10.16 Result R16: Version Lineage (v1–v14) and Ablation Analysis

Table 10.15 traces the evolutionary lineage from `v1` through `v14` (including failed `v8` and `v9` experiments that were reverted or refined). In MATLAB (`test_ictm_tetris.m`), upgrading from `v3` core (`ICTMCore`, 29.12 s) to `v13` (27.89 s) and `v14` (27.66 s) yields **14/14** scenario wins on seeds 101–105 and improves unseen seeds 201–210 from **27.10 s** (`v13`) to **27.00 s** (`v14`) vs **31.08 s** Actuated.

Table 10.15: ICTM-Tetris evolutionary lineage (v1–v14) across MATLAB and SUMO testbeds. Source: `Results/BlockTetris/BUNDLE/README.md`, `sumo_tune/tune_results_v13.json`, and `baselines/bl_ctrl_ictm_tetris.m`.

{md_table(["Version", "Key Architectural Addition / Change", "Outcome / Finding"],
          [["v1–v3 (`ICTMCore`)", "Tetris block packing, $c\\mu$ scoring, KCL observer, 8 s stuck guard", "Matches Python port to `0.0000%`; MATLAB mean 29.12 s"],
           ["v7 (`v7-final`)", "Service guarantee + exit-road relay + predictive relay + metering", "SUMO 0.07 corridor mean 475.0 s (beats Max-Pressure 486.9 s)"],
           ["v8 (reverted)", "Aggressive hold/reroute variant", "Degraded to 487.9 s on `0.07` corridor; superseded"],
           ["v9–v11", "Unified estimator & phase-switching refinements", "Intermediate stabilization (487.9 s at `0.07`)"],
           ["v12", "Refined Huber/KCL observer (vs oracle camera)", "Drops `0.07` delay to 461.9 s (`0.10`: 836.5 s)"],
           ["v13 (`v13-final`)", "Smart police alerts (3 officers, 5 min) + special incident mode", "SUMO `0.07`: 423.2 s; `0.10`: 784.7 s; City: 283.3 s; MATLAB: 27.89 s"],
           ["**v14 (Current Standard)**", "Holt-trend learned arrivals $\\hat{{a}}_b$ + clearance-aware $g_{{\\max}}$", "MATLAB T1–T14: **27.66 s (14/14 wins)**; unseen seeds 201–210: **27.00 s**"]])}
"""
