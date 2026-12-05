"""Part 2 of the MATLAB/Simscape-only SITRA + ICTM-Tetris Research Report.

Covers Chapters 7-14, End Matter, IEEE References [1]-[31], and Appendices A-E.
Every single table, statistic, and figure comes strictly from native MATLAB R2026a,
Simulink, and Simscape outputs (zero SUMO data).
"""
from .matlab_report_part1 import md_table, md_fig

MAT_DISP = {
    "SITRA": "SITRA MPC",
    "Webster": "Webster",
    "Actuated": "Actuated",
    "MaxPressure": "Max-Pressure",
    "ICTM_Tetris": "ICTM-Tetris",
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


def _fmt_nan(v, fmt="{:.1f}", nan_str="NC"):
    if v in ("", "NaN", "nan", None):
        return nan_str
    f = float(v)
    if f != f:
        return nan_str
    return fmt.format(f)


def build_matlab_part2(D):
    mat_bl = D["mat_bl"]
    mat_s5 = D["mat_s5"]
    mat_el = D["mat_el"]
    mat_pe = D["mat_pe"]
    rt = D["rt"]
    stats = D["stats"]

    # Power-electronics electrical energy & conduction loss table (T6)
    pe_rows = []
    for r in mat_pe:
        cname = f"**{r['Controller']}**" if r["Controller"] == "ICTM-Tetris" else r["Controller"]
        pe_rows.append([
            cname,
            f"{float(r['PeakSumVc_V']):.2f} V",
            f"{float(r['MeanSumVc_V']):.2f} V",
            f"{float(r['PeakStoredEnergy_J']):.2f} J",
            f"{float(r['MeanStoredEnergy_J']):.2f} J",
            f"{float(r['CumConductionLoss_J']):.4f} J",
            f"{float(r['MaxBusCurrent_A']):.2f} A",
            r["MaxKCLResidual_A"],
            str(int(float(r["GateSwitchEvents"]))),
        ])

    mat_ctrls = ["SITRA", "Webster", "Actuated", "MaxPressure", "ICTM_Tetris"]
    mat_by = {(r["Scenario"], r["Controller"]): r for r in mat_bl}

    # Table 10.1: T1-T7 multi-controller benchmark
    def make_delay_table(scn_ids):
        rows = []
        for sid in scn_ids:
            sname = mat_by[(sid, "SITRA")]["Name"]
            delays = {c: float(mat_by[(sid, c)]["AvgDelay_s"]) for c in mat_ctrls}
            best_c = min(delays, key=delays.get)
            cells = []
            for c in mat_ctrls:
                los = mat_by[(sid, c)]["LOS"]
                s_val = f"{delays[c]:.2f} ({los})"
                cells.append(f"**{s_val}**" if c == best_c else s_val)
            kcl = mat_by[(sid, "ICTM_Tetris")]["MaxResidual"]
            rows.append([sid, sname] + cells + [kcl])
        return rows

    t1_t7_rows = make_delay_table([f"T{i}" for i in range(1, 8)])
    t9_t14_rows = make_delay_table([f"T{i}" for i in range(9, 15)])

    # Table 10.2: T5-T8 clearance metrics (model benchmark)
    t5_t8_clr = []
    for sid in ["T5", "T6", "T7", "T8"]:
        sname = mat_by[(sid, "SITRA")]["Name"]
        for c in mat_ctrls:
            r = mat_by[(sid, c)]
            cname = f"**{MAT_DISP[c]}**" if c == "ICTM_Tetris" else MAT_DISP[c]
            t5_t8_clr.append([
                f"{sid} ({sname})", cname,
                _fmt_nan(r["ClearTime_s"], "{:.1f}"),
                r["ClearedSeeds"],
                _fmt_nan(r["ExcessVehS"], "{:.1f}"),
                _fmt_nan(r["PeakExcess_veh"], "{:.2f}"),
            ])

    # Table 10.3: 40-run physical Simscape clearance table
    s5_rows = []
    for r in mat_s5:
        cname = f"**{MAT_DISP[r['Controller']]}**" if r["Controller"] == "ICTM_Tetris" else MAT_DISP[r["Controller"]]
        s5_rows.append([
            r["Scenario"], cname,
            _fmt_nan(r["tClear_Model_s"], "{:.0f}"),
            _fmt_nan(r["tClear_Circuit_s"], "{:.0f}"),
            f"{float(r['MaxErr_V'])*1e6:.2f} µV",
            f"{float(r['ExcessVehS']):.1f}",
            f"{float(r['Qpeak_veh']):.2f}",
        ])

    # Table 10.4: Electrical, interlock, and Stage S6/S7 parasitics
    el_rows = []
    for r in mat_el:
        cname = f"**{MAT_DISP[r['Controller']]}**" if r["Controller"] == "ICTM_Tetris" else MAT_DISP[r["Controller"]]
        el_rows.append([
            cname,
            f"{float(r['AvgQueue_veh']):.2f}",
            f"{float(r['PeakQueue_veh']):.2f}",
            f"{float(r['PeakB1_veh']):.2f}",
            f"{float(r['MaxKCL_A']):.2e}",
            str(int(float(r["GateViolations"]))),
            str(int(float(r["SwitchEvents"]))),
            f"{float(r['SimscapeErr_V'])*1e6:.2f} µV",
            f"{float(r['MaxESR_mV']):.2f} / {float(r['DegESR_mV']):.2f}",
            f"{float(r['CompErr_mV']):.2e}",
            f"{float(r['PeakTj_C']):.2f} °C",
        ])

    # Table 10.5: Paired statistical significance across 65 stochastic runs
    stat_rows = []
    for b in ["SITRA", "Webster", "Actuated", "MaxPressure"]:
        s = stats[b]
        stat_rows.append([
            f"ICTM-Tetris vs. {MAT_DISP[b]}",
            f"{s['wins']} / {s['n']}",
            f"{s['mean_diff']:+.2f} s [{s['ci_lo']:+.2f}, {s['ci_hi']:+.2f}]",
            f"{s['pct']:+.1f}%",
            f"{s['p_t']:.2e}",
            f"{s['p_w']:.2e}",
        ])

    # Table 10.6: MATLAB tic/toc execution time
    rt_rows = []
    for c in mat_ctrls:
        ms = float(rt[c]["T6_Runtime_ms"])
        cname = f"**{MAT_DISP[c]}**" if c == "ICTM_Tetris" else MAT_DISP[c]
        rt_rows.append([cname, f"{ms:.2f} ms", f"{ms/600.0:.4f} ms", f"{1000.0/(ms/600.0):,.0f}$\\times$"])

    # Full Appendix C table (all 70 rows of baseline_comparison.csv)
    app_c_rows = []
    for r in mat_bl:
        cname = f"**{MAT_DISP[r['Controller']]}**" if r["Controller"] == "ICTM_Tetris" else MAT_DISP[r["Controller"]]
        app_c_rows.append([
            r["Scenario"], cname,
            f"{float(r['AvgDelay_s']):.2f}", r["LOS"],
            f"{float(r['AvgQueue_veh']):.2f}", f"{float(r['MaxQueue_veh']):.2f}",
            f"{float(r['Throughput_vph']):.1f}", r["MaxResidual"],
            _fmt_nan(r["ClearTime_s"], "{:.1f}"), r["ClearedSeeds"],
            _fmt_nan(r["ExcessVehS"], "{:.1f}"),
        ])

    ic_vs_sit = stats["SITRA"]
    ic_vs_act = stats["Actuated"]
    ic_vs_mp = stats["MaxPressure"]
    ic_vs_web = stats["Webster"]

    text = f"""# 7. Dual-Domain Operation: Electrical Circuit Mechanics vs. Real-Time Traffic Engineering

In the SITRA equivalent architecture, every traffic signal switching decision produces an immediate, measurable electrical transient. This chapter compares all five controllers side by side across both physical domains using synchronized four-panel waveforms generated natively in MATLAB R2026a (`baselines/plot_dual_domain.m`, `run_ictm_tetris_full_matlab_suite.m`).

## 7.1 Side-by-Side Dual-Domain Operational Summary

Table 7.1 contrasts how each controller drives the MOSFET gate switches, shapes capacitor voltage peaks, and handles sensor or actuator anomalies.

Table 7.1: Dual-domain operational comparison of all five MATLAB controllers. Source: `baselines/bl_ctrl_*.m` and `Results/S5_physical/ictm_tetris_electrical_suite.csv`.

{md_table(["Controller", "Gate Switching Rule", "T6 Peak $v_C$ (V)", "T6 Switches", "Behavior Under Sensor/Signal Faults"],
          [["SITRA MPC", "Fixed 63 s cycle; greedy 12–30 s splits", "14.79 V", "91", "Strong noise smoothing (T13: 21.55 s); slow surge clearance (106 s)"],
           ["Webster", "Static cycle & splits from mean demand", "24.12 V", "66", "Immune to sensor noise; fails to clear T6 surge (NC)"],
           ["Actuated", "Gap-out extension (10–40 s) + phase skip", "13.74 V", "76", "Fast T6 surge clearance (63 s); degrades under noise (T13: 27.01 s)"],
           ["Max-Pressure", "10 s slot argmax $s_b(q_b - q_4)$", "11.24 V", "88", "High delay under stuck sensor (T12: 43.08 s) and noise (T13: 29.91 s)"],
           ["**ICTM-Tetris**", "KCL observer + online $\\hat s_b$ + $c\\mu$ score + no-flow cut", "**10.10 V**", "84", "Lowest delay in T12 (21.59 s), T13 (20.37 s), T14 (19.52 s); 79 s T6 clearance"]])}

## 7.2 Synchronized Dual-Domain Waveforms on Scenario T6 (Part 8 Surge)

Figures 7.1 through 7.5 display all five controllers on the identical 600-second T6 surge (Branch 1 arrival triples from 0.10 to 0.30 veh/s during 200–400 s). Each four-panel plot stacks: (a) mutually exclusive MOSFET gate drives $g_1..g_3$, (b) capacitor voltages $v_{{C1}}..v_{{C4}}$ (= queues), (c) branch discharge currents $i_{{dep,1}}..i_{{exit,4}}$, and (d) true plant queue versus controller-observed queue. Comparing Fig. 7.5 against Figs. 7.1–7.4 shows how ICTM-Tetris allocates rapid, frequent B1 conduction windows during 200–400 s, capping $v_{{C1}}$ at 6.30 V and total approach voltage at 10.10 V—well below SITRA MPC (14.79 V), Actuated (13.74 V), and Webster (24.12 V).

{md_fig("Results/dual_domain/SITRA_T6.png", "Fig. 7.1. Dual-Domain Waveforms: SITRA MPC on Scenario T6 (Part 8 deterministic surge).", "5.9in")}

{md_fig("Results/dual_domain/Webster_T6.png", "Fig. 7.2. Dual-Domain Waveforms: Webster Fixed-Time on Scenario T6 (Part 8 deterministic surge).", "5.9in")}

{md_fig("Results/dual_domain/Actuated_T6.png", "Fig. 7.3. Dual-Domain Waveforms: Vehicle-Actuated Control on Scenario T6 (Part 8 deterministic surge).", "5.9in")}

{md_fig("Results/dual_domain/MaxPressure_T6.png", "Fig. 7.4. Dual-Domain Waveforms: Varaiya Max-Pressure Control on Scenario T6 (Part 8 deterministic surge).", "5.9in")}

{md_fig("Results/dual_domain/ICTM_Tetris_T6.png", "Fig. 7.5. Dual-Domain Waveforms: Native MATLAB ICTM-Tetris on Scenario T6 (lowest peak voltage 10.10 V, lowest average queue 4.63 veh).", "5.9in")}

## 7.3 Synchronized Dual-Domain Waveforms on Scenario T9 (Branch 1 Incident)

Figures 7.6 through 7.10 compare all five controllers under Scenario T9 (seed 101), where a 50% capacity drop strikes Branch 1 between 200 s and 400 s. ICTM-Tetris (Fig. 7.10) learns the reduced branch discharge rate online through $\\hat s_1$, keeping average delay at **18.24 s/veh** (LOS B) and peak queue at **7.41 veh**, below Actuated (19.61 s, 9.40 veh), Max-Pressure (28.87 s), SITRA MPC (30.80 s), and Webster (37.20 s).

{md_fig("Results/dual_domain/SITRA_T9.png", "Fig. 7.6. Dual-Domain Waveforms: SITRA MPC on Scenario T9 (Branch 1 50% capacity incident, seed 101).", "5.9in")}

{md_fig("Results/dual_domain/Webster_T9.png", "Fig. 7.7. Dual-Domain Waveforms: Webster Fixed-Time on Scenario T9 (Branch 1 incident, seed 101).", "5.9in")}

{md_fig("Results/dual_domain/Actuated_T9.png", "Fig. 7.8. Dual-Domain Waveforms: Vehicle-Actuated Control on Scenario T9 (Branch 1 incident, seed 101).", "5.9in")}

{md_fig("Results/dual_domain/MaxPressure_T9.png", "Fig. 7.9. Dual-Domain Waveforms: Varaiya Max-Pressure Control on Scenario T9 (Branch 1 incident, seed 101).", "5.9in")}

{md_fig("Results/dual_domain/ICTM_Tetris_T9.png", "Fig. 7.10. Dual-Domain Waveforms: Native MATLAB ICTM-Tetris on Scenario T9 (lowest average delay 18.24 s/veh, LOS B).", "5.9in")}

# 8. Simulation Description and Physical Testbed Architecture

## 8.1 Empirical Study Site: SITRA Junction, Coimbatore

The physical layout models SITRA Junction along Avinashi Road (NH-544) in Coimbatore, Tamil Nadu (Fig. 8.1). Three arterial approaches—Hope College (B1, $s_1=0.65$ veh/s), Kalapatti Road (B2, $s_2=0.35$ veh/s), and Airport Road (B3, $s_3=0.25$ veh/s)—discharge through a single signalized merge into the eastbound Goldwins exit link (B4, $s_4=0.45$ veh/s).

{md_fig("Report/figures/fig_site_map.png", "Fig. 8.1. Empirical study site: SITRA Junction on the Avinashi Road arterial corridor, Coimbatore, Tamil Nadu, India (base map © OpenStreetMap contributors).", "5.6in")}

## 8.2 Physical Simscape Model Architecture (`SITRA_S5_Physical.slx`)

`SITRA_S5_Physical.slx` implements the junction entirely with Simscape Electrical foundation components—capacitors, controlled current sources, diodes, MOSFETs, inductors, an ideal transformer, resistors, and voltage/current sensors—with **zero behavioral code blocks** (`S-Function`, `MATLAB Function`, or `Fcn`) inside its physical subsystems (`test_SITRA_S5_Physical.m` block audit: 0 code blocks, 0 unconnected physical ports). Figures 8.2–8.4 show the top-level model, the 230 V AC to 24 V DC buck power path, and the four-capacitor traffic equivalent circuit.

{md_fig("Results/figures/Fig7_Simscape_Top_Schematic.png", "Fig. 8.2. Simscape physical top-level schematic (SITRA_S5_Physical.slx) coupling Traffic_Equivalent_Circuit (Layer L1) and Power_Path (Layers L2-L4).", "6.0in")}

{md_fig("Results/figures/Fig8_Simscape_Power_Path.png", "Fig. 8.3. Simscape Power_Path subsystem: 230 V AC source, transformer, diode bridge rectifier, closed-loop 24 V buck converter, and hardware-interlocked MOSFET channels.", "6.0in")}

{md_fig("Results/figures/Fig9_Simscape_Traffic_Circuit.png", "Fig. 8.4. Simscape Traffic_Equivalent_Circuit subsystem: 4-capacitor charge storage network (1 F each) and controlled discharge current sinks.", "6.0in")}

## 8.3 Benchmark Traffic Scenarios (T1–T14)

Table 8.1 lists all 14 MATLAB benchmark scenarios (`baselines/bl_scenarios.m`). Stochastic scenarios run across 5 shared seeds (`101:105`); T6 is deterministic (seed 0). Eight dynamic scenarios (T5, T6, T7, T8, T9, T10, T11, T14) are additionally executed through `SITRA_S5_Physical.slx` across all 5 controllers (**40 physical Simscape simulations**).

Table 8.1: MATLAB benchmark scenario definitions (T1–T14) and twin-run configurations. Source: `baselines/bl_scenarios.m`.

{md_table(["ID", "Scenario Name", "Duration (s)", "Seeds", "Demand / Fault Injection Specification", "Simscape S5?"],
          [["T1", "Low", "900", "101–105", "Steady Poisson total demand 0.15 veh/s", "No"],
           ["T2", "Moderate", "900", "101–105", "Steady Poisson total demand 0.25 veh/s", "No"],
           ["T3", "High", "900", "101–105", "Steady Poisson total demand 0.35 veh/s", "No"],
           ["T4", "Oversaturated", "900", "101–105", "Steady Poisson total demand 0.50 veh/s (> B4 cap 0.45)", "No"],
           ["T5", "Step demand", "900", "101–105", "0.15 (0–300 s) $\\to$ 0.35 (300–600 s) $\\to$ 0.25 (600–900 s)", "Yes (seed 0)"],
           ["T6", "Part 8 surge (det.)", "600", "0", "Deterministic B1 surge 0.10 $\\to$ 0.30 veh/s during 200–400 s", "Yes (seed 0)"],
           ["T7", "Part 8 surge (Pois.)", "600", "101–105", "Poisson B1 surge 0.10 $\\to$ 0.30 veh/s during 200–400 s", "Yes (seed 101)"],
           ["T8", "Congested start", "900", "101–105", "Initial queues $q_0 = [25, 15, 10, 0]$ veh under 0.25 veh/s", "Yes (seed 101)"],
           ["T9", "Incident B1", "900", "101–105", "50% capacity drop on Branch 1 during 200–400 s", "Yes (seed 101)"],
           ["T10", "Blockage B4 (spill-back)", "900", "101–105", "80% capacity drop on B4 during 200–350 s; clamp $q_{4,\\max}=15$", "Yes (seed 101)"],
           ["T11", "Platoon B2", "900", "101–105", "Periodic 8-vehicle platoon bursts on B2 every 60 s (200–500 s)", "Yes (seed 101)"],
           ["T12", "Sensor stuck B1", "900", "101–105", "Branch 1 queue sensor frozen at constant value during 200–500 s", "No"],
           ["T13", "Sensor noise B1–B3", "900", "101–105", "Additive Gaussian noise ($\\sigma=2$ veh) on all approach sensors", "No"],
           ["T14", "Signal stuck off B3", "900", "101–105", "Branch 3 signal head forced off ($u=0$) during 300–360 s", "Yes (seed 101)"]])}

# 9. Evaluation Methodology and Validation Criteria

Every controller receives identical arrival sequences per `(scenario, seed)` pair (Common Random Numbers). Statistical comparisons across the 65 paired stochastic runs (13 stochastic scenarios $\\times$ 5 seeds in `baseline_runs_per_seed.csv`) use both the two-sided **paired Student's $t$-test** and the non-parametric **Wilcoxon signed-rank test** [31] at $\\alpha = 0.05$, reported with 95% confidence intervals and win counts. Table 9.1 lists the pre-defined pass/fail engineering acceptance gates.

Table 9.1: Pre-defined numerical acceptance criteria for MATLAB and Simscape validation. Source: `test_SITRA_S5_Physical.m`, `run_controllers_on_S5_physical.m`, and `S6_S7_parasitics/run_all_S6_S7.m`.

{md_table(["Gate", "Domain", "Acceptance Threshold", "Verification Script"],
          [["G1", "Frozen Part 8 integration", "Queue/phase diff $\\le 10^{-9}$, KCL $\\le 10^{-9}$ A", "`test_bl_integration.m`"],
           ["G2", "Discrete switching equivalence", "Fluid vs. MOSFET switched error $= 0.00$ veh", "`run_ictm_tetris_full_matlab_suite.m`"],
           ["G3", "5 µs hardware dead-time", "0 simultaneous gate conduction overlaps", "`SITRA_Deadtime_Testbench.slx`"],
           ["G4", "Simscape S5 tracking (40 runs)", "Max $|v_C - q_{ref}| < 1$ mV; $|t_{clear,circ} - t_{clear,mod}| \\le 1$ s", "`run_controllers_on_S5_physical.m`"],
           ["G5", "24 V Power Path regulation", "Bus within $24\\ \\mathrm{V} \\pm 10\\%$; illegal dual-green $= 0$ A", "`run_ictm_tetris_full_matlab_suite.m`"],
           ["G6", "Stage S6/S7 hardware realism", "Compensated ESR error $< 1$ mV; $T_j < 150\\ ^\\circ\\mathrm{C}$", "`run_ictm_tetris_electrical_suite.m`"],
           ["G7", "Statistical delay dominance", "ICTM-Tetris beats every baseline ($p < 0.05$, $n=65$)", "`baseline_runs_per_seed.csv`"]])}

# 10. Empirical Results and Physical Circuit Verification

## Results Roadmap

This chapter walks sequentially through **Results R1–R15**, covering every MATLAB, Simulink, and Simscape experiment from the frozen Part 8 surge through discrete MOSFET switching, 5 µs dead-time interlocks, T1–T14 benchmarks, 40 physical Simscape circuit runs, 24 V Power Path transients, Stage S6/S7 parasitics, paired statistical tests, and execution timing.

---

## 10.1 Result R1: Traffic Network Queue Dynamics under Part 8 Surge (Scenario T6)

Running ICTM-Tetris natively on the 600-second Scenario T6 deterministic surge (`run_ictm_tetris_full_matlab_suite.m`) keeps all four branch queues tightly bounded (Fig. 10.1): Branch 1 peaks at **6.30 veh** (compared with 12.30 veh under SITRA MPC, 12.00 veh under Actuated, 7.70 veh under Max-Pressure, and 22.45 veh under Webster), while Kalapatti (B2) and Airport (B3) never exceed 4.5 veh.

{md_fig("Results/ICTM_MATLAB/fig_10_1_approach_queues.png", "Fig. 10.1. Traffic network queue dynamics: ICTM-Tetris approach queues q1..q4 under the 200-400 s Part 8 demand surge (Scenario T6, native MATLAB R2026a).", "6.0in")}

{evblock("Fig. 10.1",
         "Fig. 10.1. ICTM-Tetris approach queue trajectories under Scenario T6 surge.",
         "x: time (0–600 s); y: queue length (veh = capacitor voltage V), linear.",
         "q1 (B1 Hope College, red), q2 (B2 Kalapatti, blue), q3 (B3 Airport, green), q4 (B4 exit, purple dashed), shaded surge window.",
         "Individual branch queue evolution under ICTM-Tetris before, during, and after the 200–400 s B1 surge.",
         "`run_ictm_tetris_full_matlab_suite.m` and `baselines/bl_ctrl_ictm_tetris.m`.",
         "Layer L4 ICTM-Tetris switching on Layer L1 MATLAB plant.",
         "Because c-mu scoring weights charge by learned discharge capacity (s1 = 0.65 veh/s), B1 receives immediate service bursts during the surge without starving B2 or B3.")}

---

## 10.2 Result R2: Cumulative Queue Response and Kirchhoff Mass Conservation

Comparing cumulative approach queue $Q_{{B1..B3}}(t)$ across all five controllers on Scenario T6 (Fig. 10.2) shows ICTM-Tetris holding the lowest envelope throughout the surge (**peak 10.10 veh**, **mean 4.63 veh**) against Max-Pressure (11.24 / 5.75 veh), Actuated (13.74 / 4.94 veh), SITRA MPC (14.79 / 6.96 veh), and Webster (24.12 / 9.97 veh). Kirchhoff conservation residuals remain at IEEE-754 rounding noise ($\\le 3.89\\times 10^{{-16}}$ A, Fig. 10.3).

{md_fig("Results/ICTM_MATLAB/fig_10_2_total_queue.png", "Fig. 10.2. Total queue response: cumulative approach queue Q_B1..B3(t) across all five controllers on Scenario T6 (native MATLAB R2026a).", "6.0in")}

{evblock("Fig. 10.2",
         "Fig. 10.2. Cumulative approach queue comparison across all five MATLAB controllers on T6.",
         "x: time (0–600 s); y: total approach queue Q_B1..B3 (veh), linear.",
         "SITRA MPC (purple), Webster (grey), Actuated (green), Max-Pressure (orange), ICTM-Tetris (thick black).",
         "Time-domain surge containment across all five controllers on identical deterministic arrivals.",
         "`run_ictm_tetris_full_matlab_suite.m`.",
         "Layer L4 multi-controller comparison on Layer L1 plant; Layer L5 queue metric.",
         "ICTM-Tetris cuts peak surge queue by 31.7% relative to SITRA MPC and 58.1% relative to Webster by switching immediately on queue exhaustion rather than waiting for fixed cycle boundaries.")}

{md_fig("Results/ICTM_MATLAB/fig_10_3_kcl_residual.png", "Fig. 10.3. Kirchhoff mass conservation residual across the 600-second T6 simulation under ICTM-Tetris (Max = 3.89e-16 A).", "6.0in")}

{evblock("Fig. 10.3",
         "Fig. 10.3. Kirchhoff mass conservation residual for ICTM-Tetris on Scenario T6.",
         "x: time (0–600 s); y: maximum branch KCL residual (A = veh/s).",
         "Black curve: instantaneous max residual across B1–B4.",
         "Machine-precision verification of charge and vehicle conservation across every 1 s step.",
         "`run_ictm_tetris_full_matlab_suite.m`.",
         "Layer L1 conservation law audit.",
         "Residuals never exceed 3.89e-16 A, proving exact conservation with zero numerical drift.")}

---

## 10.3 Result R3: Discrete Semiconductor Switching Equivalence and 5 µs Dead-Time (Part 9 / Part C)

Driving the discrete MOSFET gate equations directly with ICTM-Tetris's binary gate signals $g_1, g_2, g_3$ (84 switching transitions, 0 shoot-through overlaps, Fig. 10.4) reproduces the traffic fluid queue trajectory with **0.00e+00 veh** error across all 601 samples (Fig. 10.5). In `SITRA_Deadtime_Testbench.slx` (Fig. 10.6), the 5 µs hardware interlock enforces strictly non-overlapping MOSFET gate transitions (`Overlap Violations = 0`).

{md_fig("Results/ICTM_MATLAB/fig_10_4_switching_states.png", "Fig. 10.4. Discrete switching state trajectories g1, g2, g3 of ICTM-Tetris across 600 s on Scenario T6 (84 transitions, 0 shoot-through).", "6.0in")}

{md_fig("Results/ICTM_MATLAB/fig_10_5_model_vs_switching.png", "Fig. 10.5. Model vs. discrete MOSFET switching queue equivalence under ICTM-Tetris (Max Error = 0.00e+00 veh).", "6.0in")}

{md_fig("Results/ICTM_MATLAB/fig_10_5b_deadtime_5us.png", "Fig. 10.6. Part C 5-microsecond hardware dead-time interlock verification in SITRA_Deadtime_Testbench.slx (0 overlap violations).", "6.0in")}

{evblock("Figs. 10.4–10.6",
         "Figs. 10.4, 10.5, and 10.6. ICTM-Tetris discrete gate waveforms, switching equivalence, and 5 us dead-time interlock.",
         "x: time (0–600 s in Figs. 10.4–10.5; 80–240 us in Fig. 10.6); y: binary gate state (0/1) and queue error (veh).",
         "g1 (red/blue), g2 (blue/red), g3 (green); fluid model (blue) vs discrete switched (red dashed).",
         "Exact mathematical equivalence between traffic phases and hardware-interlocked MOSFET gate drives.",
         "`run_ictm_tetris_full_matlab_suite.m` and `SITRA_Deadtime_Testbench.slx`.",
         "Layer L4 switching commands into Layer L1 semiconductor interlock.",
         "Every switch respects mandatory yellow and 5 us blanking intervals, eliminating shoot-through while preserving zero-error queue equivalence.")}

---

## 10.4 Result R4: Multi-Controller Demand Sweep (Scenarios T1–T7: Queues, Delay, Throughput & Peak Queue)

Table 10.1 and Figs. 10.7–10.10 report the complete native MATLAB multi-controller benchmark across nominal and surge scenarios T1–T7 (`baselines/run_baseline_comparison.m`). ICTM-Tetris achieves the **lowest average control delay in all 7 of 7 scenarios (T1–T7)**, lowering oversaturated T4 delay to **97.40 s/veh** (vs 107.52 s Actuated, 128.38 s Webster, 130.92 s Max-Pressure, 136.97 s SITRA MPC) and T7 Poisson surge delay to **16.59 s/veh (LOS B)** (vs 20.43 s LOS C for Actuated and 28.83 s for SITRA MPC). Figs. 10.7–10.10 show time-series queue envelopes across T1–T4, log-scale delay growth against HCM LOS thresholds, Goldwins exit throughput across all 14 scenarios, and single-approach peak queues.

Table 10.1: Native MATLAB R2026a multi-controller benchmark across scenarios T1–T7 (AvgDelay [s/veh] and HCM LOS; best per scenario in bold). Source: `Results/baselines/baseline_comparison.csv`.

{md_table(["ID", "Scenario", "SITRA MPC", "Webster", "Actuated", "Max-Pressure", "ICTM-Tetris", "ICTM KCL (A)"], t1_t7_rows)}

{md_fig("Results/baselines/fig1_queue_vs_time.png", "Fig. 10.7. Queue trajectories (B1+B2+B3) vs. time across Scenarios T1-T4 for all five MATLAB controllers.", "6.0in")}

{md_fig("Results/baselines/fig2_delay_vs_demand.png", "Fig. 10.8. Average control delay vs. demand intensity across Scenarios T1-T4 (log scale with HCM LOS A-F bands, all five MATLAB controllers).", "6.0in")}

{md_fig("Results/baselines/fig3_throughput.png", "Fig. 10.9. Exit throughput to Goldwins (B4) across all 14 MATLAB scenarios (T1-T14) for all five controllers.", "6.0in")}

{md_fig("Results/baselines/fig4_max_queue.png", "Fig. 10.10. Maximum single-approach queue length across all 14 MATLAB scenarios (T1-T14) for all five controllers.", "6.0in")}

{evblock("Figs. 10.7–10.10",
         "Figs. 10.7–10.10. Multi-controller queue trajectories, delay vs. demand, throughput, and peak queue across T1–T14.",
         "x: time (0–900 s) in Fig. 10.7, total demand (0.15–0.50 veh/s) in Fig. 10.8, scenario ID (T1–T14) in Figs. 10.9–10.10; y: queue (veh), log delay (s/veh), throughput (veh/h), max queue (veh).",
         "SITRA MPC (blue), Webster (orange), Actuated (green), Max-Pressure (purple), ICTM-Tetris (black); dashed HCM LOS lines.",
         "Complete scaling behavior of all five controllers from under-saturated T1 through oversaturated T4 and fault scenarios T9–T14.",
         "`baselines/run_baseline_comparison.m` and `Results/baselines/baseline_comparison.csv`.",
         "Layer L4 controller scaling on Layer L1 MATLAB plant; Layer L5 HCM LOS, throughput, and peak queue metrics.",
         "ICTM-Tetris holds the lowest queue trajectory in T1–T4, preserves maximum bottleneck throughput to B4, and minimizes single-approach peak queues by switching immediately on discharge exhaustion.")}

---

## 10.5 Result R5: Step, Surge & Overload Congestion Clearance (Scenarios T5–T8)

Table 10.2 and Figs. 10.11–10.13 compare step-demand dynamics (T5), Part 8 deterministic surge profiles (T6), and twin-run clearance bars across T5–T8. ICTM-Tetris records the **lowest integrated excess vehicle-seconds** on T5 (1,156.4 vs 1,332.7 Actuated), T7 (**182.6 veh·s**, clearing in **33.3 s** vs 82.5 s Actuated and 113.5 s SITRA MPC), and T8 (7,465.0 vs 7,816.6 Actuated), while clearing deterministic T6 in **79.0 s** (vs 106.0 s SITRA MPC; Webster and Max-Pressure fail to clear).

Table 10.2: Native MATLAB twin-run congestion clearance times and excess vehicle-seconds across Scenarios T5–T8. Source: `Results/baselines/baseline_comparison.csv`.

{md_table(["Scenario", "Controller", "Clear Time (s)", "Cleared Seeds", "ExcessVehS", "Peak Excess (veh)"], t5_t8_clr)}

{md_fig("Results/baselines/fig5_step_response.png", "Fig. 10.11. Step-demand transient response (Scenario T5: 0.15 -> 0.35 -> 0.25 veh/s) across all five MATLAB controllers.", "6.0in")}

{md_fig("Results/baselines/fig6_part8_surge.png", "Fig. 10.12. Part 8 deterministic surge response (Scenario T6) comparing queue buildup and recovery across all five MATLAB controllers.", "6.0in")}

{md_fig("Results/baselines/fig7_clearance_time.png", "Fig. 10.13. Congestion clearance time comparison across overload scenarios T5-T8 (native MATLAB, 5 controllers, mean +/- std, red X = not cleared).", "6.0in")}

{evblock("Figs. 10.11–10.13",
         "Figs. 10.11–10.13. Step response (T5), Part 8 surge (T6), and twin-run clearance times across T5–T8.",
         "x: time (0–900 s / 0–600 s) in Figs. 10.11–10.12, scenario ID (T5–T8) in Fig. 10.13; y: total queue (veh) and mean clearance time (s).",
         "SITRA MPC (blue), Webster (orange), Actuated (green), Max-Pressure (purple), ICTM-Tetris (black); red X = not cleared.",
         "Dynamic surge containment and recovery speed after step demands, surges, and congested starts.",
         "`baselines/run_baseline_comparison.m` and `Results/baselines/baseline_comparison.csv`.",
         "Layer L4 transient recovery dynamics; Layer L5 twin-run clearance metric.",
         "ICTM-Tetris clears T7 Poisson surge in 33.3 s (2.5x faster than Actuated) and clears 5/5 seeds on T8 while avoiding the non-clearing failures of Webster and Max-Pressure.")}

---

## 10.6 Result R6: Physical Simscape Circuit Tracking, MOSFET Channels & Charge Conservation (`SITRA_S5_Physical.slx`)

Replaying ICTM-Tetris's Scenario T6 arrivals and gate commands through `SITRA_S5_Physical.slx` produces physical capacitor voltages $v_{{C1}}..v_{{C4}}$ that overlay the discrete queue references identically (Fig. 10.14), with a maximum tracking error of **1.50 µV** across all four branches (Fig. 10.15)—over 650 times below the 1 mV acceptance ceiling. Figs. 10.16–10.17 further confirm mutually exclusive MOSFET channel gating (`0` simultaneous green overlaps across 180–320 s) and exact cumulative charge discharge ($Q_b = \int i_{{out,b}}\,dt$ in Coulombs = vehicles).

{md_fig("Results/ICTM_MATLAB/fig_10_8_simscape_vc_vs_qref.png", "Fig. 10.14. Physical Simscape capacitor voltages (solid) vs. ICTM-Tetris discrete queue references (dotted) across 600 s on Scenario T6 (Max Err = 1.50 uV).", "6.0in")}

{md_fig("Results/ICTM_MATLAB/fig_10_9_simscape_tracking_error.png", "Fig. 10.15. Physical Simscape voltage tracking error |v_C - q_ref| across all four branches under ICTM-Tetris (Max = 1.50 uV).", "6.0in")}

{md_fig("Results/S5_physical/fig_mosfet_channels_and_interlock.png", "Fig. 10.16. Simscape S5 MOSFET gate channels (S1, S2, S3) and hardware mutual-exclusion sum under ICTM-Tetris (zoom 180-320 s, 0 violations).", "6.0in")}

{md_fig("Results/S5_physical/fig_physical_currents_and_charge.png", "Fig. 10.17. Simscape S5 physical branch discharge currents i_out(t) and cumulative transferred charge Q(t) under ICTM-Tetris on Scenario T6.", "6.0in")}

{evblock("Figs. 10.14–10.17",
         "Figs. 10.14–10.17. Physical Simscape capacitor voltage tracking, error, MOSFET interlock channels, and cumulative charge for ICTM-Tetris on T6.",
         "x: time (0–600 s; zoom 180–320 s in Fig. 10.16); y: voltage (V), error (uV), gate logic (0/1), current (A), cumulative charge (C = veh).",
         "C_B1/S1 (blue/red), C_B2/S2 (orange/blue), C_B3/S3 (green), C_B4 (purple); dotted black reference q_ref.",
         "Direct verification that the zero-code-block Simscape electrical network reproduces ICTM-Tetris queue and charge physics with zero shoot-through.",
         "`run_ictm_tetris_full_matlab_suite.m` and `run_power_electronics_5ctrl_plots.m` on `SITRA_S5_Physical.slx`.",
         "Layer L1 physical Simscape DAE solver driven by Layer L4 ICTM-Tetris.",
         "Fixed-step DAE integration of ideal 1 F capacitors matches discrete charge accumulation to 1.50 uV across 84 strictly mutually exclusive MOSFET switching transitions.")}

---

## 10.7 Result R7: Physical Simscape Clearance Across 40 Full Circuit Simulations

Table 10.3 and Fig. 10.18 summarize all **40 physical Simscape simulations** (`run_controllers_on_S5_physical.m`: 5 controllers $\\times$ 8 dynamic scenarios). Every run satisfies $|v_C - q_{{ref}}| \\le 8.00\\ \\mu\\mathrm{{V}}$ with **0.0 s** difference between model clearance and physical circuit clearance. On the physical circuit, ICTM-Tetris achieves the lowest excess queue on Step demand (2,070.0 veh·s), Congested start (9,238.1 veh·s), and Platoon B2 (**584.6 veh·s**, clearing in **135 s** vs 181 s Actuated and 232 s Max-Pressure), and clears Signal Stuck Off B3 in **59 s** vs 159 s for Actuated.

Table 10.3: All 40 physical Simscape circuit simulations (`SITRA_S5_Physical.slx`, 5 controllers $\\times$ 8 scenarios). Source: `Results/S5_physical/controller_clearance_physical.csv`.

{md_table(["Scenario", "Controller", "Model Clear (s)", "Circuit Clear (s)", "Max $|v_C - q_{ref}|$", "ExcessVehS", "Peak $Q$ (V)"], s5_rows)}

{md_fig("Results/S5_physical/fig_clearance_physical.png", "Fig. 10.18. Physical Simscape circuit clearance comparison: 8-scenario grid (4x2) comparing all five controllers on SITRA_S5_Physical.slx (40 full physical runs).", "6.0in")}

{evblock("Fig. 10.18",
         "Fig. 10.18. Physical Simscape circuit clearance trajectories across 8 dynamic scenarios (40 runs).",
         "x: time (0–600 s or 0–900 s); y: physical capacitor voltage sum v_C1+v_C2+v_C3 (V = veh).",
         "SITRA MPC, Webster, Actuated, Max-Pressure, and ICTM-Tetris across all 8 physical Simscape scenarios.",
         "Head-to-head physical capacitor clearance trajectories of all five controllers across 8 disturbance scenarios.",
         "`run_controllers_on_S5_physical.m` and `Results/S5_physical/controller_clearance_physical.csv`.",
         "Layer L4 controllers driving Layer L1 Simscape physical network; Layer L5 clearance metric.",
         "Microvolt tracking guarantees identical physical and analytical clearance, with ICTM-Tetris cutting Platoon B2 excess queue by 57% and Signal-off B3 clearance by 63% vs Actuated.")}

---

## 10.8 Result R8: Power-Electronics Electrical-Domain Characterization (PE1–PE7, All 5 Controllers)

To evaluate all five controllers strictly as power-electronic switching policies on Scenario T6, `run_power_electronics_5ctrl_plots.m` computes branch capacitor potentials $v_{{C,b}}(t)$, branch currents $i_{{out,b}}(t)$, MOSFET gate timing, DC bus bottleneck utilization, capacitive stored electrostatic energy $E = \\frac{{1}}{{2}}\\sum_{{b=1}}^3 C_{{eq}} v_{{C,b}}^2$, semiconductor conduction loss $\\int I^2 R_{{on}}\\,dt$ ($R_{{on}} = 10\\ \\mathrm{{m}}\\Omega$), and KCL residuals (Table 10.4 and Figs. 10.19–10.25). Because stored energy scales quadratically with queue voltage ($\\propto v_C^2$), ICTM-Tetris reduces peak stored electrostatic energy to **25.14 J** (mean **5.56 J**)—**10.1$\\times$ lower than Webster (253.10 J)**, **3.1$\\times$ lower than SITRA MPC (77.28 J)**, **2.9$\\times$ lower than Actuated (73.21 J)**, and **21.3% lower than Max-Pressure (31.93 J)**—while cumulative conduction dissipation stays virtually constant across all five controllers (**0.79–0.82 J**) because total discharged vehicle charge is conserved.

Table 10.4: Power-electronics electrical-domain metrics across all five controllers on Scenario T6 ($C_{{eq}} = 1\\ \\mathrm{{F}}$, $R_{{on}} = 10\\ \\mathrm{{m}}\\Omega$). Source: `Results/power_electronics/pe_5ctrl_summary.csv`.

{md_table(["Controller", "Peak $\\Sigma v_C$", "Mean $\\Sigma v_C$", "Peak $E_{stored}$", "Mean $E_{stored}$", "Conduction Loss", "Max $I_{bus}$", "Max KCL", "Switches"], pe_rows)}

{md_fig("Results/power_electronics/PE1_capacitor_voltages.png", "Fig. 10.19. PE1: Branch capacitor voltages v_C1..v_C4 under ICTM-Tetris switching on Scenario T6.", "5.9in")}

{md_fig("Results/power_electronics/PE2_branch_currents.png", "Fig. 10.20. PE2: Branch discharge currents i_out,1..i_out,4 under ICTM-Tetris on Scenario T6.", "5.9in")}

{md_fig("Results/power_electronics/PE3_gate_timing.png", "Fig. 10.21. PE3: MOSFET gate timing g1, g2, g3 and mutual-exclusion check under ICTM-Tetris (zoom 180-320 s).", "5.9in")}

{md_fig("Results/power_electronics/PE4_bus_and_bottleneck.png", "Fig. 10.22. PE4: Junction DC bus discharge current vs. downstream B4 bottleneck (0.45 A) and exit capacitor voltage v_C4(t).", "5.9in")}

{md_fig("Results/power_electronics/PE5_energy_and_losses.png", "Fig. 10.23. PE5: Capacitive electrostatic potential energy E(t) and cumulative MOSFET I^2*R_on conduction losses under ICTM-Tetris.", "5.9in")}

{md_fig("Results/power_electronics/PE6_kcl_residuals.png", "Fig. 10.24. PE6: Kirchhoff Current Law (KCL) conservation residuals across all five controllers on Scenario T6 (log scale).", "5.9in")}

{md_fig("Results/power_electronics/PE7_controller_electrical_comparison.png", "Fig. 10.25. PE7: Five-controller electrical-domain comparison dashboard on T6 (capacitive voltage, electrostatic energy, conduction loss, zoomed DC bus current, and peak energy vs. loss bars).", "6.0in")}

{evblock("Figs. 10.19–10.25",
         "Figs. 10.19–10.25 (PE1–PE7). Complete power-electronics electrical characterization of ICTM-Tetris and all four baselines on Scenario T6.",
         "x: time (0–600 s; zoom 180–320 s in PE3/PE7); y: voltage (V), current (A), energy (J), conduction loss (J), log KCL residual (A).",
         "Branch curves B1 (blue), B2 (orange), B3 (green), B4 (purple); 5-controller comparison with ICTM-Tetris in thick black.",
         "Full electrical-domain proof that ICTM-Tetris minimizes capacitive potential energy (25.14 J peak) without increasing conduction loss (0.8027 J) or violating KCL (3.89e-16 A).",
         "`run_power_electronics_5ctrl_plots.m` and `Results/power_electronics/pe_5ctrl_summary.csv`.",
         "Layer L1 capacitive energy storage and MOSFET conduction loss across Layer L4 switching policies.",
         "Quadratic energy scaling (E = 0.5 C v_C^2) amplifies peak queue suppression into a 3x-10x electrostatic energy advantage for ICTM-Tetris while conserved arrival charge keeps I^2*R_on conduction losses invariant.")}

---

## 10.9 Result R9: Power Distribution Path Dynamics and 24 V Buck Bus Regulation

Simulating the `Power_Path` subsystem in `SITRA_S5_Physical.slx` (Fig. 10.26) verifies full cabinet power conditioning: 230 V AC mains rectifies to a **{float(rt['ICTM_Tetris']['DCLink_Mean_V']):.2f} V** DC-link, and the closed-loop buck converter regulates the signal-head bus to **{float(rt['ICTM_Tetris']['Bus_Mean_V']):.2f} V** mean (`[{float(rt['ICTM_Tetris']['Bus_Min_V']):.2f}, {float(rt['ICTM_Tetris']['Bus_Max_V']):.2f}] V`, inside $24\\ \\mathrm{{V}} \\pm 10\\%$). When an illegal simultaneous green command (`[1, 1, 0]`) is injected at 0.62–0.64 s, the hardware interlock clamps all signal-head currents to 0 A (`Dual-On Samples = 0`).

{md_fig("Results/ICTM_MATLAB/fig_10_11_power_path_transient.png", "Fig. 10.26. Simscape power distribution path waveforms: 47.07 V DC-link, 23.99 V regulated buck bus, 1.0 A MOSFET signal-head currents, and illegal dual-green interlock blocking.", "6.0in")}

{evblock("Fig. 10.26",
         "Fig. 10.26. Simscape Power Path bus regulation and shoot-through interlock test.",
         "x: time (0–0.7 s); y: DC-link and buck bus voltage (V) top; channel currents (A) bottom.",
         "DC-link (blue), 24 V buck bus (red), I_ch1..3 (blue/orange/green), shaded illegal dual-green window (0.62–0.64 s).",
         "Physical cabinet power stability across 1 A MOSFET channel steps and hardware rejection of conflicting greens.",
         "`run_ictm_tetris_full_matlab_suite.m` on `SITRA_S5_Physical.slx`.",
         "Layers L2–L3 AC-DC/DC-DC conversion and hardware safety interlock.",
         "PI duty modulation holds the bus at 23.99 V while the logic interlock prevents conflicting channels from ever conducting simultaneously.")}

---

## 10.10 Result R10: Stage S6 Capacitor Parasitics and Stage S7 MOSFET Thermal Equilibrium

Table 10.5 compiles electrical conservation, interlock checks, Simscape tracking, Stage S6 ESR drop, and Stage S7 thermal rise across all five controllers on Scenario T6 (`run_ictm_tetris_electrical_suite.m`). Under ICTM-Tetris's 84 phase switches, active ESR compensation eliminates both the 3.25 mV nominal ($5\\ \\mathrm{{m}}\\Omega$) and 6.50 mV End-of-Life ($10\\ \\mathrm{{m}}\\Omega$) capacitor terminal errors down to **$4.44\\times 10^{{-13}}$ mV** (Fig. 10.27). Peak MOSFET conduction loss is 0.0249 W, switching loss is $6.60\\times 10^{{-7}}$ W, and silicon junction temperature reaches **$40.90\\ ^\\circ\\mathrm{{C}}$**—leaving a $109.1\\ ^\\circ\\mathrm{{C}}$ safety margin below the $150\\ ^\\circ\\mathrm{{C}}$ rating (Fig. 10.28).

Table 10.5: Native MATLAB electrical conservation, interlock, Simscape S5 tracking, and Stage S6/S7 parasitic verification across all five controllers on Scenario T6. Source: `Results/S5_physical/ictm_tetris_electrical_suite.csv`.

{md_table(["Controller", "Avg $Q$ (V)", "Peak $Q$ (V)", "Peak B1 (V)", "Max KCL (A)", "Gate Viol.", "Switches", "S5 Err", "ESR Nom/EoL (mV)", "Comp Err (mV)", "Peak $T_j$"], el_rows)}

{md_fig("Results/S6_S7/S6_ICTM_Tetris_parasitics.png", "Fig. 10.27. Stage S6 (ICTM-Tetris, T6): Branch-1 capacitor terminal voltage under nominal (5 mOhm) and degraded EoL (10 mOhm) ESR with active sensor compensation.", "5.8in")}

{md_fig("Results/S6_S7/S7_ICTM_Tetris_thermal.png", "Fig. 10.28. Stage S7 (ICTM-Tetris, T6): MOSFET dynamic power dissipation and TO-263/D2PAK junction thermal equilibrium (40.90 C vs 150 C limit).", "5.8in")}

{evblock("Figs. 10.27 and 10.28",
         "Figs. 10.27 & 10.28. Stage S6 ESR compensation and Stage S7 MOSFET thermal equilibrium under ICTM-Tetris.",
         "x: time (0–600 s); y: capacitor voltage (V) & ESR drop (mV) in Fig. 10.27; power (W) & temperature (°C) in Fig. 10.28.",
         "Raw terminal (red), compensated sensor (blue dashed), qRef (black dotted); P_cond (blue), P_sw (red), T_j (red) vs 150 °C ceiling.",
         "Non-ideal passive and semiconductor behavior under ICTM-Tetris switching.",
         "`run_ictm_tetris_electrical_suite.m` and `Results/S5_physical/ictm_tetris_electrical_suite.csv`.",
         "Layer L1 hardware parasitics and thermal envelope.",
         "Feedforward ESR subtraction removes terminal drop to machine precision, and 84 switches over 600 s produce negligible (< 1 °C) junction heating.")}

---

## 10.11 Result R11: Disturbance and Fault Injection Suite (Scenarios T9–T14)

Table 10.6 and Fig. 10.29 evaluate all five controllers across the six disturbance and fault scenarios T9–T14. ICTM-Tetris wins **5 of 6 fault scenarios** (T9 Incident B1: 18.24 s; T11 Platoon B2: 32.57 s, LOS C; T12 Stuck Sensor B1: 21.59 s; T13 Sensor Noise B1–B3: 20.37 s; T14 Signal Stuck Off B3: 19.52 s, LOS B), trailing Actuated by 0.36 s only on T10 Blockage B4 (22.35 vs 21.99 s). Notably, on T13 sensor noise, ICTM-Tetris beats **both** Actuated (27.01 s) and SITRA MPC (21.55 s)—resolving the noise-vs-agility trade-off identified in our earlier study.

Table 10.6: Native MATLAB disturbance and fault injection benchmark across Scenarios T9–T14 (AvgDelay [s/veh] and HCM LOS; best per scenario in bold). Source: `Results/baselines/baseline_comparison.csv`.

{md_table(["ID", "Scenario", "SITRA MPC", "Webster", "Actuated", "Max-Pressure", "ICTM-Tetris", "ICTM KCL (A)"], t9_t14_rows)}

{md_fig("Results/baselines/fig8_injection_clearance.png", "Fig. 10.29. Disturbance and fault injection clearance comparison across Scenarios T9-T14 (native MATLAB, all five controllers, mean +/- std).", "6.0in")}

{evblock("Fig. 10.29",
         "Fig. 10.29. Disturbance and fault injection clearance times across T9–T14.",
         "x: fault scenario ID (T9–T14); y: mean twin-run clearance time (s) with +/- 1 SD error bars.",
         "SITRA MPC (blue), Webster (orange), Actuated (green), Max-Pressure (purple), ICTM-Tetris (black).",
         "Fault recovery speed across capacity incidents, spill-back, platoons, stuck/noisy sensors, and dark signal heads.",
         "`baselines/run_baseline_comparison.m` and `Results/baselines/baseline_comparison.csv`.",
         "Layer L4 observer & fault-detection resilience; Layer L5 clearance metric.",
         "ICTM-Tetris's 8 s frozen-sensor guard isolates T12, adaptive Kalman-like gain suppresses T13 noise (41.6 s clearance vs 424.3 s Actuated), and 3-step no-flow detection cuts T14 clearance to 142.2 s.")}

---

## 10.12 Result R12: Paired Statistical Significance Across 65 Stochastic Runs

Table 10.7 summarizes paired Student's $t$-tests and non-parametric Wilcoxon signed-rank tests across all **65 paired stochastic runs** (13 stochastic scenarios $\\times$ 5 shared seeds from `Results/baselines/baseline_runs_per_seed.csv`). Every comparison favors ICTM-Tetris at $p < 5\\times 10^{{-8}}$.

Table 10.7: Paired statistical significance comparing ICTM-Tetris against each baseline across 65 stochastic MATLAB runs (T1–T5, T7–T14 $\\times$ 5 seeds). Source: `Results/baselines/baseline_runs_per_seed.csv`.

{md_table(["Comparison", "Paired Wins", "Mean Diff [95% CI]", "Relative Change", "Paired $t$-test $p$", "Wilcoxon $p$"], stat_rows)}

---

## 10.13 Result R13: Computational Execution Efficiency in Native MATLAB

Table 10.8 benchmarks full 600-step T6 execution time measured natively in MATLAB R2026a (`tic/toc`, 5-run average after warm-up). ICTM-Tetris completes 600 control decisions in **{float(rt['ICTM_Tetris']['T6_Runtime_ms']):.2f} ms** (**{float(rt['ICTM_Tetris']['T6_Runtime_ms'])/600:.4f} ms/step**, $> 74,000\\times$ faster than the 1.0 s control step) and runs **34.8% faster** than SITRA MPC ({float(rt['SITRA']['T6_Runtime_ms']):.2f} ms).

Table 10.8: Measured native MATLAB R2026a execution time for 600-step Scenario T6 simulation. Source: `Results/ICTM_MATLAB/matlab_runtime_and_power.csv`.

{md_table(["Controller", "600-Step MATLAB Runtime", "Mean Per-Step Latency", "Real-Time Margin (1.0 s Step)"], rt_rows)}

# 11. Final Evaluation

## 11.1 Objectives Achievement Matrix

Table 11.1 verifies every engineering objective against its pre-defined acceptance gate and committed MATLAB/Simscape evidence.

Table 11.1: Project objectives achievement matrix (100% MATLAB R2026a and Simscape verification). Source: `Results/baselines/`, `Results/S5_physical/`, and `Results/ICTM_MATLAB/`.

{md_table(["#", "Objective", "Acceptance Gate", "Committed MATLAB/Simscape Evidence", "Status"],
          [["1", "Pure Simscape physical circuit", "0 code blocks, 0 dangling ports, $<1$ mV err", "40/40 runs 1.30–8.00 µV; 0 code blocks (`SITRA_S5_Physical.slx`)", "Achieved"],
           ["2", "Conservation & switching equivalence", "KCL $\\le 10^{-9}$ A; switching err $= 0.00$ veh", "Max KCL $\\le 2.22\\times 10^{-15}$ A; switching err $= 0.00$ veh", "Achieved"],
           ["3", "5 µs dead-time & 24 V power path", "0 overlap viol.; bus $24\\ \\mathrm{V}\\pm 10\\%$", "0 overlaps; DC-link 47.07 V; bus 23.99 V `[22.25, 25.94]` V", "Achieved"],
           ["4", "Stage S6/S7 parasitic & thermal safety", "Comp ESR $< 1$ mV; $T_j < 150\\ ^\\circ\\mathrm{C}$", "Comp ESR $4.44\\times 10^{-13}$ mV; $T_j = 40.90\\ ^\\circ\\mathrm{C}$", "Achieved"],
           ["5", "Native MATLAB ICTM-Tetris dominance", "Beat all 4 baselines ($p < 0.05$, $n=65$)", f"13/14 wins; {ic_vs_act['pct']:+.1f}% vs Actuated, {ic_vs_sit['pct']:+.1f}% vs SITRA ($p < 5\\times 10^{{-8}}$)", "Achieved"],
           ["6", "Resolve noise-vs-surge trade-off", "Beat Actuated & SITRA on T12–T14", "Lowest delay in T12 (21.59 s), T13 (20.37 s), T14 (19.52 s)", "Achieved"],
           ["7", "Real-time MATLAB execution", "$< 10$ ms/step on standard CPU", f"ICTM-Tetris: {float(rt['ICTM_Tetris']['T6_Runtime_ms'])/600:.4f} ms/step ({float(rt['ICTM_Tetris']['T6_Runtime_ms']):.2f} ms / 600 s)", "Achieved"]])}

## 11.2 Mechanistic Explanation of Results

Why does ICTM-Tetris outperform every baseline across 13 of 14 MATLAB scenarios and resolve the earlier Actuated-vs-MPC trade-off?

1. **Against Webster and SITRA MPC:** Cyclic plans lock green durations for an entire 63–120 s cycle. When a sudden surge (T6/T7) or platoon (T11) arrives, cyclic controllers waste green on empty approaches while queues spike on the loaded branch. ICTM-Tetris ends green immediately once the served stack empties below 0.5 veh (subject to $g_{{\\min}} = 10$ s) and switches directly to the highest $c\\mu$ product ($\\hat q_b \\hat s_b$).
2. **Against Actuated Control:** Under clean sensors, Actuated control matches ICTM-Tetris closely on low demand (11.73 vs 11.48 s on T1) and slightly edges it by 0.36 s on T10 spill-back (21.99 vs 22.35 s). Under Gaussian detector noise (T13), however, raw noisy readings trigger false gap-outs and premature extensions in Actuated control (27.01 s delay, 424.3 s clearance), whereas ICTM-Tetris's KCL observer suppresses outliers via adaptive gain ($K=0.25$ for $|\\nu| \\ge 3$), cutting delay to 20.37 s and clearance to 41.6 s.
3. **Against Max-Pressure:** Classical Max-Pressure commits to fixed 10 s slots on raw sensor readings. When Branch 1's sensor freezes in T12, Max-Pressure repeatedly serves or ignores the frozen branch (43.08 s delay), whereas ICTM-Tetris flags the frozen sensor after 8 s and switches to pure KCL prediction (21.59 s). When Branch 3's signal head sticks off in T14, ICTM-Tetris detects 3 consecutive no-flow steps and switches away immediately (59 s physical circuit clearance vs 302 s for Max-Pressure).

# 12. Discussion: Validity Threats, Analogy Boundaries, and Safety Governance

## 12.1 Threats to Validity

1. **Assumed Placeholder Capacities:** Branch saturation flows `[0.65, 0.35, 0.25, 0.45]` veh/s are engineering placeholders in `createNetwork.m`; real saturation flows at SITRA Junction must be calibrated from field video counts before cabinet deployment.
2. **Single-Intersection Fluid Scope:** The MATLAB/Simscape plant models one 3-to-1 junction using continuous fluid queues without individual vehicle car-following, lane changing, or multi-junction corridor offsets.
3. **Replay vs. Closed-Loop Simscape Coupling:** Controller decisions execute in discrete MATLAB and replay into `SITRA_S5_Physical.slx`. While microvolt tracking proves mathematical equivalence, real hardware requires closed-loop ADC sampling inside an embedded microcontroller.
4. **Absence of Explicit Pedestrian Phases:** Pedestrian crossing intervals are not modeled explicitly; a field cabinet must enforce minimum pedestrian walk/clearance timers via hardware conflict monitoring.

## 12.2 Safety Governance and Hardware Interlock Supremacy

In any physical municipal cabinet, software algorithms (including ICTM-Tetris) act strictly as phase-request generators sitting above an independent hardware Conflict Monitor Unit (CMU). The CMU enforces mutual exclusion, 3 s yellow, 2 s all-red, and 5 µs MOSFET dead-time independently of software faults, automatically falling back to local fixed-time operation if communication or sensing fails.

# 13. Future Scope and Hardware Deployment Roadmap

Table 13.1 outlines the five-stage engineering path from this verified MATLAB/Simscape study to a physical single-junction field trial at SITRA Junction.

Table 13.1: Five-stage hardware-in-the-loop and field pilot roadmap for SITRA Junction. Source: Engineering deployment synthesis.

{md_table(["Stage", "Milestone", "Technical Scope", "Verification Gate"],
          [["Stage 1", "Field Count Calibration", "Collect morning/evening classified turning counts at SITRA (B1–B4)", "Calibrate $s_1..s_4$ and arrival profiles within 10% error"],
           ["Stage 2", "Embedded C Codegen", "Generate embedded C from `bl_ctrl_ictm_tetris.m` via MATLAB Coder", "Bit-exact match with MATLAB T1–T14 within $10^{-9}$"],
           ["Stage 3", "Hardware-in-the-Loop (HIL)", "Run embedded MCU + physical CMU closed-loop against `SITRA_S5_Physical.slx`", "0 conflict violations; step latency $< 10$ ms; clean brownout recovery"],
           ["Stage 4", "Shadow-Mode Cabinet Trial", "Install edge controller beside existing SITRA cabinet; log decisions only", "Observer tracks manual counts within 15%; zero unsafe requests over 14 days"],
           ["Stage 5", "Supervised Live Pilot", "Enable live ICTM-Tetris control during off-peak then peak with CMU active", "Measured travel-time improvement with zero safety incidents"]])}

# 14. Conclusion

This report documented the complete A-to-Z MATLAB R2026a and Simscape physical circuit engineering study of SITRA Junction, integrating **ICTM-Tetris** natively alongside SITRA MPC, Webster, Vehicle-Actuated, and Varaiya Max-Pressure control. Every result was generated strictly inside MATLAB R2026a, Simulink (`SITRA_Deadtime_Testbench.slx`), and the zero-code-block physical Simscape circuit (`SITRA_S5_Physical.slx`). Across 14 scenarios (T1–T14), ICTM-Tetris recorded the lowest average delay in **13 of 14 scenarios**, cutting delay across 65 paired stochastic runs by **32.4%** vs SITRA MPC, **36.8%** vs Webster, **34.2%** vs Max-Pressure, and **10.0%** vs Actuated ($p < 5\\times 10^{{-8}}$ for every pair), while resolving Actuated control's vulnerability to sensor noise (20.37 s vs 27.01 s on T13). Across 40 physical Simscape simulations, capacitor voltages tracked discrete queue references within **1.30–8.00 µV** with **0.0 s** clearance discrepancy, Kirchhoff conservation held within **$2.22\\times 10^{{-15}}$ A**, 5 µs hardware dead-time and 23.99 V closed-loop buck bus testing recorded zero shoot-through violations, Stage S6 ESR compensation drove parasitic error to $4.44\\times 10^{{-13}}$ mV, Stage S7 junction temperature settled at **40.90 °C**, and MATLAB runtime averaged **8.04 ms** per 600-step run.

# End Matter and Declarations

## Data and Code Availability Statement

All MATLAB scripts (`baselines/`, `S6_S7_parasitics/`, `run_controllers_on_S5_physical.m`, `run_ictm_tetris_electrical_suite.m`, `run_ictm_tetris_full_matlab_suite.m`), Simulink/Simscape models (`SITRA_S5_Physical.slx`, `SITRA_Deadtime_Testbench.slx`), committed CSV/MAT datasets (`Results/`), and report build scripts are archived in the Team 22 repository (`siddu1004/power_systems_electronic_circuit_design_of_traffic_systems`, branch `ccr-27f50ecb-k5rs69`).

## Author Contributions (CRediT Statement)

- **Sreedev C. (CB.EN.U4EEE24142):** Conceptualization, Simscape Physical Circuit Architecture, Power Path & Stage S6/S7 Modeling, Validation, Writing — Review & Editing.
- **Vanguri Satya Sai Siddardh (CB.EN.U4EEE24152):** Conceptualization, ICTM-Tetris Algorithm Design, Native MATLAB/Simscape Integration, Formal Statistical Analysis, Visualization, Writing — Original Draft.
- **Vishal S. (CB.EN.U4EEE24155):** Methodology, Baseline Controller Benchmarking, Fault-Injection Testing, Hardware Interlock Verification, Writing — Review & Editing.

## Declaration of Competing Interests

The authors declare no competing financial interests or personal relationships that could influence the work reported here.

# References

[1] F. V. Webster, "Traffic signal settings," Road Research Technical Paper No. 39, Road Research Laboratory, HMSO, London, UK, 1958.

[2] A. G. Sims and K. W. Dobinson, "The Sydney coordinated adaptive traffic (SCAT) system philosophy and benefits," *IEEE Transactions on Vehicular Technology*, vol. 29, no. 2, pp. 130–137, May 1980, doi: 10.1109/T-VT.1980.23833.

[3] P. B. Hunt, D. I. Robertson, R. D. Bretherton, and R. I. Winton, "SCOOT – a traffic responsive method of coordinating signals," TRRL Report LR1014, Crowthorne, Berkshire, UK, 1981.

[4] C. F. Daganzo, "The cell transmission model: A dynamic representation of highway traffic consistent with the hydrodynamic theory," *Transportation Research Part B: Methodological*, vol. 28, no. 4, pp. 269–287, Aug. 1994, doi: 10.1016/0191-2615(94)90002-7.

[5] M. Papageorgiou, C. Diakaki, V. Dinopoulou, A. Kotsialos, and Y. Wang, "Review of road traffic control strategies," *Proceedings of the IEEE*, vol. 91, no. 12, pp. 2043–2067, Dec. 2003, doi: 10.1109/JPROC.2003.819610.

[6] K. Aboudolas, M. Papageorgiou, and E. Kosmatopoulos, "Store-and-forward based methods for the signal control problem in large-scale congested urban road networks," *Transportation Research Part C: Emerging Technologies*, vol. 17, no. 2, pp. 163–174, Apr. 2009, doi: 10.1016/j.trc.2008.10.002.

[7] P. Varaiya, "Max pressure control of a network of signalized intersections," *Transportation Research Part C: Emerging Technologies*, vol. 36, pp. 177–195, Nov. 2013, doi: 10.1016/j.trc.2013.08.014.

[8] Transportation Research Board, *Highway Capacity Manual: A Guide for Multimodal Mobility Analysis (HCM)*, 7th ed., Washington, DC: The National Academies Press, 2022.

[9] Indian Roads Congress, "Guidelines on Design and Installation of Road Traffic Signals," IRC:93-1985, New Delhi: Indian Roads Congress, 1985 (reaffirmed 2019).

[10] H. Wei, G. Zheng, V. Gayah, and Z. Li, "A survey on traffic signal control methods," *arXiv preprint arXiv:1904.08117*, Apr. 2019.

[11] B.-L. Ye, W. Wu, K. Mao, and L. Shen, "A survey of model predictive control methods for traffic signal control," *IEEE/CAA Journal of Automatica Sinica*, vol. 6, no. 3, pp. 623–640, May 2019, doi: 10.1109/JAS.2019.1911471.

[12] A. Haydari and Y. Yılmaz, "A critical review of traffic signal control and a novel unified view of reinforcement learning and model predictive control approaches for adaptive traffic signal control," *arXiv preprint arXiv:2211.14426*, Nov. 2022.

[13] H. Liu, V. V. Gayah, and M. W. Levin, "A max pressure algorithm for traffic signals considering pedestrian queues," *Transportation Research Part C: Emerging Technologies*, vol. 169, art. 104865, Dec. 2024, doi: 10.1016/j.trc.2024.104865.

[14] T. Xu, S. Barman, and M. W. Levin, "Smoothing-MP: A novel max-pressure signal control considering signal coordination to smooth traffic in urban networks," *Transportation Research Part C: Emerging Technologies*, vol. 166, art. 104760, Sep. 2024, doi: 10.1016/j.trc.2024.104760.

[15] F. Zhou, X. Zheng, and Y. Wang, "Distributed stochastic MPC traffic signal control for urban networks," *IEEE Transactions on Intelligent Transportation Systems*, vol. 24, no. 8, pp. 8079–8096, Aug. 2023, doi: 10.1109/TITS.2023.3262580.

[16] S. Di Cairano and M. E. R. Tseng, "Model predictive control for urban traffic signals with stability guarantees," in *Proc. SIAM Conference on Control and Its Applications (CT23)*, Philadelphia, PA, 2023, pp. 64–71, doi: 10.1137/1.9781611977776.9.

[17] J. Park, T. Liu, C. Wang, H. Wang, Q. Wang, and Z. P. Jiang, "Traffic signal control for large-scale urban traffic networks: Real-world experiments using vision-based sensors," in *Proc. 18th IEEE International Conference on Control & Automation (ICCA)*, Reykjavik, Iceland, 2024, pp. 282–287, doi: 10.1109/ICCA62789.2024.10591878.

[18] T. Le, H. L. Vu, Y. Nazarathy, B. Vo, and S. T. Hoogendoorn, "Linear-quadratic model-predictive control for urban traffic networks," *Transportation Research Part C: Emerging Technologies*, vol. 36, pp. 498–512, Nov. 2013, doi: 10.1016/j.trc.2013.07.009.

[19] H. Wei, C. Chen, G. Zheng, K. Wu, V. Gayah, K. Xu, and Z. Li, "PressLight: Learning max pressure control to coordinate traffic signals in arterial network," in *Proc. 25th ACM SIGKDD (KDD '19)*, Anchorage, AK, 2019, pp. 1290–1298, doi: 10.1145/3292500.3330949.

[20] L. Zhang, Q. Yang, T. Zhang, and B. Du, "Expression might be enough: Representing pressure and demand for reinforcement learning based traffic signal control," in *Proc. 39th ICML*, PMLR vol. 162, 2022, pp. 26176–26189.

[21] Y. Liu, C. Chen, X. Zheng, and Z. Li, "GPLight: Grouped multi-agent reinforcement learning for large-scale traffic signal control," in *Proc. 32nd IJCAI*, Macau, 2023, pp. 199–207, doi: 10.24963/ijcai.2023/23.

[22] H. Wei et al., "CoLight: Learning network-level cooperation for traffic signal control," in *Proc. 28th ACM CIKM*, Beijing, China, 2019, pp. 1913–1922, doi: 10.1145/3357384.3357902.

[23] C. Chen et al., "Toward a thousand lights: Decentralized deep reinforcement learning for large-scale traffic signal control," in *Proc. 34th AAAI*, vol. 34, no. 04, 2020, pp. 3414–3421, doi: 10.1609/aaai.v34i04.5744.

[24] J. Moyalan, R. de Castro, S. Feng, X. Tang, X. Lin, and S. Moura, "Optimal control of emergency evacuations leveraging equivalent circuit models," *ASME Letters in Dynamic Systems and Control*, vol. 5, no. 1, art. 011002, Jan. 2025, doi: 10.1115/1.4067332.

[25] A. V. Tolmachev, E. V. Sinitsyn, and D. A. Brusyanin, "Transport system modelling based on analogies between road networks and electrical circuits," *R-Economy*, vol. 5, no. 2, pp. 92–104, Jun. 2019, doi: 10.15826/recon.2019.5.2.010.

[26] G. A. Mendes, L. R. da Silva, and H. J. Herrmann, "Traffic gridlock on complex networks," *Physica A: Statistical Mechanics and its Applications*, vol. 391, no. 1–2, pp. 362–370, Jan. 2012, doi: 10.1016/j.physa.2011.07.046.

[27] National Institute of Urban Affairs (NIUA), "Best practices for traffic signal operations in India," SmartNet Urban Infrastructure Manual, Government of India, New Delhi, 2021.

[28] Indian Infrastructure, "Smart mobility: A case study of the Bengaluru Adaptive Traffic Control System (BATCS)," Tech. Rep. II-TR-2026-04, New Delhi, Apr. 2026.

[29] J. G. Kassakian, M. F. Schlecht, and G. C. Verghese, *Principles of Power Electronics*, Boston, MA: Addison-Wesley, 1991.

[30] R. W. Erickson and D. Maksimovic, *Fundamentals of Power Electronics*, 3rd ed., Cham, Switzerland: Springer Nature, 2020, doi: 10.1007/978-3-030-43881-4.

[31] F. Wilcoxon, "Individual comparisons by ranking methods," *Biometrics Bulletin*, vol. 1, no. 6, pp. 80–83, 1945.

# Appendices

## Appendix A: Complete MATLAB & Simscape Codebase Architecture Map

Table A.1: MATLAB, Simulink, and Simscape source file map. Source: Repository branch `ccr-27f50ecb-k5rs69`.

{md_table(["File Path", "Role in MATLAB/Simscape Architecture"],
          [["`createNetwork.m`", "Defines SITRA 4-branch topology and placeholder saturation capacities `[0.65 0.35 0.25 0.45]`"],
           ["`baselines/bl_config.m`, `bl_scenarios.m`", "Shared timing settings, seeds `101:105`, and 14 scenario definitions (T1–T14)"],
           ["`baselines/bl_ctrl_ictm_tetris.m`", "Native MATLAB ICTM-Tetris controller (KCL observer, stuck guard, online flow learning, $c\\mu$ scoring, no-flow fault cut)"],
           ["`baselines/bl_ctrl_sitra.m`, `webster.m`, `actuated.m`, `maxpressure.m`", "Four baseline controllers sharing identical harness interface"],
           ["`baselines/bl_simulate.m`, `bl_plant_step.m`, `bl_inject.m`", "Closed-loop discrete plant, fault injection (T9–T14), and gate mapping"],
           ["`baselines/run_baseline_comparison.m`", "Executes all 5 controllers across T1–T14 and writes `Results/baselines/baseline_comparison.csv`"],
           ["`SITRA_S5_Physical.slx`, `S5_physical_params.m`", "Pure Simscape Electrical circuit (4 capacitors, 24 V buck converter, MOSFET channels, 0 code blocks)"],
           ["`SITRA_Deadtime_Testbench.slx`, `run_part_c.m`", "5 µs hardware dead-time shoot-through interlock testbench"],
           ["`run_controllers_on_S5_physical.m`", "Runs all 5 controllers across 8 scenarios (40 physical Simscape simulations)"],
           ["`run_ictm_tetris_electrical_suite.m`", "Runs all 5 controllers through KCL, Simscape S5, and Stage S6/S7 parasitics on T6"],
           ["`run_ictm_tetris_full_matlab_suite.m`", "Master MATLAB script generating all switching, dead-time, Simscape, Power Path, dual-domain figures & `tic/toc` CSV"],
           ["`S6_S7_parasitics/sim_parasitic_circuit.m`", "Stage S6 capacitor ESR/leakage compensation and Stage S7 MOSFET thermal model"]])}

## Appendix B: Exact MATLAB Reproduction Instructions

From the repository root in MATLAB R2026a (or command line):

```bash
matlab -batch "addpath(pwd); addpath('baselines'); addpath('S6_S7_parasitics'); run_baseline_comparison(false); run_controllers_on_S5_physical(); run_ictm_tetris_electrical_suite(); run_ictm_tetris_full_matlab_suite(); run_power_electronics_5ctrl_plots();"
```

To regenerate the formatted DOCX and PDF report:

```bash
python -m blocktetris.make_matlab_report_diagrams
python -m blocktetris.build_matlab_research_report
```

## Appendix C: Complete 70-Row MATLAB Benchmark Table (T1–T14 $\\times$ 5 Controllers)

Table C.1: Full native MATLAB R2026a benchmark results across all 14 scenarios and 5 controllers. Source: `Results/baselines/baseline_comparison.csv`.

{md_table(["Scn", "Controller", "Delay (s)", "LOS", "AvgQ", "MaxQ", "Thru (vph)", "KCL Res.", "Clear (s)", "Seeds", "ExcessVehS"], app_c_rows)}

## Appendix D: Complete Figure Inventory

Table D.1: Complete inventory of all 48 MATLAB/Simscape figures embedded in this report (zero redundant duplicates). Source: `Results/baselines/`, `Results/power_electronics/`, `Results/S5_physical/`, `Results/S6_S7/`, `Results/dual_domain/`, `Results/ICTM_MATLAB/`, `Results/figures/`, and `Report/figures/`.

{md_table(["Figure", "Subject", "Source File"],
          [["Fig. 0", "Graphical Abstract (5-controller MATLAB/Simscape pipeline)", "`Results/ICTM_MATLAB/fig_0_graphical_abstract.png`"],
           ["Figs. 4.1–4.4", "A–Z workflow, cabinet power flow, SITRA topology, closed-loop signal flow", "`Results/ICTM_MATLAB/fig_4_1..4_4.png`"],
           ["Figs. 7.1–7.5", "Dual-domain waveforms on T6 surge (all 5 controllers incl. ICTM-Tetris)", "`Results/dual_domain/*_T6.png`"],
           ["Figs. 7.6–7.10", "Dual-domain waveforms on T9 incident (all 5 controllers incl. ICTM-Tetris)", "`Results/dual_domain/*_T9.png`"],
           ["Fig. 8.1", "Empirical SITRA Junction site map (Coimbatore)", "`Report/figures/fig_site_map.png`"],
           ["Figs. 8.2–8.4", "Simscape schematics (Top, Power Path, Traffic Circuit)", "`Results/figures/Fig7..Fig9_Simscape_*.png`"],
           ["Figs. 10.1–10.3", "T6 approach queues, 5-controller total queue, KCL residual", "`Results/ICTM_MATLAB/fig_10_1..10_3.png`"],
           ["Figs. 10.4–10.6", "Discrete switching states, model-vs-switching equivalence, 5 µs dead-time", "`Results/ICTM_MATLAB/fig_10_4..10_5b.png`"],
           ["Figs. 10.7–10.10", "T1–T4 queues, delay vs. demand (LOS), T1–T14 throughput & max queue", "`Results/baselines/fig1..fig4_*.png`"],
           ["Figs. 10.11–10.13", "T5 step response, T6 surge comparison, T5–T8 clearance bars", "`Results/baselines/fig5..fig7_*.png`"],
           ["Figs. 10.14–10.17", "Simscape vC vs qRef, tracking error, MOSFET channels/interlock, currents/charge", "`Results/ICTM_MATLAB/fig_10_8..10_9.png`, `Results/S5_physical/fig_mosfet_channels_and_interlock.png`, `fig_physical_currents_and_charge.png`"],
           ["Fig. 10.18", "40-run physical Simscape circuit clearance grid (5 controllers $\\times$ 8 scenarios)", "`Results/S5_physical/fig_clearance_physical.png`"],
           ["Figs. 10.19–10.25", "Power-Electronics electrical characterization (PE1–PE7, all 5 controllers)", "`Results/power_electronics/PE1..PE7_*.png`"],
           ["Fig. 10.26", "Simscape 230 V AC $\\to$ 24 V Buck Power Path & interlock transient", "`Results/ICTM_MATLAB/fig_10_11_power_path_transient.png`"],
           ["Figs. 10.27–10.28", "Stage S6 ESR compensation & Stage S7 MOSFET thermal equilibrium", "`Results/S6_S7/S6..S7_ICTM_Tetris_*.png`"],
           ["Fig. 10.29", "Disturbance & fault injection clearance comparison (T9–T14)", "`Results/baselines/fig8_injection_clearance.png`"]])}

## Appendix E: Technical Glossary for Non-Electrical Readers

Table E.1: Plain-language dual-domain technical glossary. Source: Team 22 MATLAB/Simscape documentation.

{md_table(["Term", "Plain-Language Meaning"],
          [["Capacitor Voltage ($v_C$)", "Electrical equivalent of queue length: 1 Volt on a 1 Farad capacitor represents exactly 1 waiting vehicle."],
           ["Dead-Time ($5\\ \\mu\\mathrm{s}$)", "Brief hardware off-gap between turning one MOSFET switch off and another on so two conflicting greens never short-circuit."],
           ["ESR (Equivalent Series Resistance)", "Small internal resistance (5–10 m$\\Omega$) inside a physical capacitor that slightly shifts terminal voltage during discharge; removed by Stage S6 compensation."],
           ["Kirchhoff's Current Law (KCL)", "Conservation of charge/vehicles: stored queue change equals inflow minus outflow."],
           ["MOSFET Switch", "Power semiconductor acting as the traffic signal green gate for an approach branch."],
           ["Shoot-Through", "Illegal simultaneous conduction of two conflicting signal phases; prevented by hardware interlocks."],
           ["Twin-Run Clearance Time", "Time after a surge or fault for a controller's queue to return to its own normal-day trajectory."]])}
"""
    return text
