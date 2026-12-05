"""Part 2 of the Complete SITRA + ICTM-Tetris Technical Report (Ch. 7-9)."""
from .complete_report_part1 import md_table, md_fig


def build_complete_part2(D):
    mat_by = {(r["Scenario"], r["Controller"]): r for r in D["mat_bl"]}
    el_by = {r["Controller"]: r for r in D["mat_el"]}

    t6_ic = mat_by[("T6", "ICTMTetris")]
    t9_ic = mat_by[("T9", "ICTMTetris")]
    el_ic = el_by["ICTMTetris"]

    return f"""# 7. Dual-Domain Operation: Synchronized MATLAB & Simscape Waveform Atlas

Every signal switching decision in the SITRA architecture creates an immediate electrical transient across branch capacitors and MOSFET channels. This chapter presents the synchronized four-panel dual-domain waveform atlas generated natively in MATLAB R2026a (`baselines/plot_dual_domain.m`) for all five controllers across **Scenario T6** (deterministic Part 8 surge) and **Scenario T9** (50% Branch-1 capacity incident, seed 101).

## 7.1 Side-by-Side Dual-Domain Operational Summary

Table 7.1 summarizes gate switching frequency, peak capacitive potential on T6, and fault-handling behavior across all five MATLAB controllers.

Table 7.1: Dual-domain operational comparison across all five MATLAB controllers (ICTM-Tetris v14). Source: `Results/baselines/baseline_comparison.csv` and `Results/S5_physical/ictm_tetris_electrical_suite.csv`.

{md_table(["Controller", "Gate Switching Rule", "T6 Peak $\\Sigma v_C$ (V)", "T6 Switches", "Behavior Under Faults (T12–T14)"],
          [["SITRA MPC", "Fixed 63 s cycle; 3-cycle greedy splits", "14.79 V", "91", "Smooths T13 noise (21.55 s); slow T6 surge clearance (106 s)"],
           ["Webster", "Static cycle & splits from mean demand", "24.12 V", "66", "Immune to sensor noise; fails to clear T6 surge (NC)"],
           ["Actuated", "Gap-out extension (10–40 s) + phase skip", "13.74 V", "76", "Fast T6 surge clearance (63 s); degrades on T13 noise (27.01 s)"],
           ["Max-Pressure", "10 s slot $\\arg\\max s_b(q_b - q_4)$", "11.24 V", "88", "Vulnerable to T12 stuck sensor (43.08 s) & T13 noise (29.91 s)"],
           ["**ICTM-Tetris (v14)**", "KCL observer + learned $\\hat{{a}}_b, \\hat{{s}}_b$ + $c\\mu$ + no-flow cut", f"**{float(el_ic['PeakQueue_veh']):.2f} V**", f"{int(float(el_ic['SwitchEvents']))}", f"Lowest delay in T12 ({float(mat_by[('T12','ICTMTetris')]['AvgDelay_s']):.2f} s), T13 ({float(mat_by[('T13','ICTMTetris')]['AvgDelay_s']):.2f} s), T14 ({float(mat_by[('T14','ICTMTetris')]['AvgDelay_s']):.2f} s)"]])}

## 7.2 Synchronized Dual-Domain Waveforms on Scenario T6 (Part 8 Surge)

Figures 7.1 through 7.5 compare all five controllers on Scenario T6 (B1 arrival triples from 0.10 to 0.30 veh/s during 200–400 s). Each four-panel figure plots: (a) mutually exclusive MOSFET gate drives $g_1..g_3$, (b) capacitor voltages $v_{{C1}}..v_{{C4}}$, (c) branch discharge currents $i_{{dep,1}}..i_{{exit,4}}$, and (d) true plant queue vs. controller-observed queue. Under `ICTMTetris` v14 (Fig. 7.5, gold curve), rapid B1 conduction windows cap $v_{{C1}}$ at **{float(el_ic['PeakB1_veh']):.2f} V** and total network voltage at **{float(el_ic['PeakQueue_veh']):.2f} V**.

{md_fig("Results/dual_domain/SITRA_T6.png", "Fig. 7.1. Dual-Domain Waveforms: SITRA MPC on Scenario T6 (Part 8 deterministic surge).", "5.9in")}

{md_fig("Results/dual_domain/Webster_T6.png", "Fig. 7.2. Dual-Domain Waveforms: Webster Fixed-Time on Scenario T6 (Part 8 deterministic surge).", "5.9in")}

{md_fig("Results/dual_domain/Actuated_T6.png", "Fig. 7.3. Dual-Domain Waveforms: Vehicle-Actuated Control on Scenario T6 (Part 8 deterministic surge).", "5.9in")}

{md_fig("Results/dual_domain/MaxPressure_T6.png", "Fig. 7.4. Dual-Domain Waveforms: Varaiya Max-Pressure Control on Scenario T6 (Part 8 deterministic surge).", "5.9in")}

{md_fig("Results/dual_domain/ICTMTetris_T6.png", "Fig. 7.5. Dual-Domain Waveforms: ICTM-Tetris v14 on Scenario T6 (lowest peak voltage 9.93 V, lowest average delay 14.36 s/veh).", "5.9in")}

## 7.3 Synchronized Dual-Domain Waveforms on Scenario T9 (Branch 1 Incident)

Figures 7.6 through 7.10 compare all five controllers on Scenario T9 (seed 101), where a 50% capacity drop strikes Branch 1 during 200–400 s. ICTM-Tetris v14 (Fig. 7.10) tracks the degraded discharge rate online via $\\hat{{s}}_1$, holding average delay at **{float(t9_ic['AvgDelay_s']):.2f} s/veh (LOS {t9_ic['LOS']})**—below Actuated (19.61 s), Max-Pressure (28.87 s), SITRA MPC (30.80 s), and Webster (37.20 s).

{md_fig("Results/dual_domain/SITRA_T9.png", "Fig. 7.6. Dual-Domain Waveforms: SITRA MPC on Scenario T9 (Branch 1 50% capacity incident).", "5.9in")}

{md_fig("Results/dual_domain/Webster_T9.png", "Fig. 7.7. Dual-Domain Waveforms: Webster Fixed-Time on Scenario T9 (Branch 1 incident).", "5.9in")}

{md_fig("Results/dual_domain/Actuated_T9.png", "Fig. 7.8. Dual-Domain Waveforms: Vehicle-Actuated Control on Scenario T9 (Branch 1 incident).", "5.9in")}

{md_fig("Results/dual_domain/MaxPressure_T9.png", "Fig. 7.9. Dual-Domain Waveforms: Varaiya Max-Pressure Control on Scenario T9 (Branch 1 incident).", "5.9in")}

{md_fig("Results/dual_domain/ICTMTetris_T9.png", "Fig. 7.10. Dual-Domain Waveforms: ICTM-Tetris v14 on Scenario T9 (lowest average delay 16.96 s/veh, LOS B).", "5.9in")}

---

# 8. Physical Testbeds and Multi-Scale Simulation Environments

## 8.1 Empirical Study Site: SITRA Junction, Coimbatore

The single-node MATLAB, Simulink, and Simscape models represent SITRA Junction on Avinashi Road (NH-544) in Coimbatore, Tamil Nadu (Fig. 8.1), where Hope College (B1, $s_1=0.65$ veh/s), Kalapatti Road (B2, $s_2=0.35$ veh/s), and Airport Road (B3, $s_3=0.25$ veh/s) merge into the eastbound Goldwins exit (B4, $s_4=0.45$ veh/s).

{md_fig("Results/ICTM_MATLAB/fig_8_1_sitra_site_map.jpeg", "Fig. 8.1. Empirical study site: SITRA Junction on the Avinashi Road arterial corridor, Coimbatore, Tamil Nadu, India (base map © OpenStreetMap contributors).", "5.6in")}

## 8.2 Pure Simscape Electrical Model (`SITRA_S5_Physical.slx`)

`SITRA_S5_Physical.slx` (built programmatically by `build_SITRA_S5_Physical.m`) implements the 4-branch traffic circuit and 230 V AC $\\to$ 24 V DC buck power path using **pure Simscape Electrical foundation components** with zero behavioral code blocks (`test_SITRA_S5_Physical.m` audit: 0 code blocks, 0 unconnected physical ports). Figures 8.2–8.4 show the exported Simscape schematics.

{md_fig("Results/S5_physical/schematic_top.png", "Fig. 8.2. Simscape physical top-level schematic (SITRA_S5_Physical.slx) coupling Traffic_Equivalent_Circuit and Power_Path.", "6.0in")}

{md_fig("Results/S5_physical/schematic_power_path.png", "Fig. 8.3. Simscape Power_Path subsystem: 230 V AC source, ideal transformer, diode bridge rectifier, closed-loop 24 V buck converter, and hardware-interlocked MOSFET channels.", "6.0in")}

{md_fig("Results/S5_physical/schematic_traffic_circuit.png", "Fig. 8.4. Simscape Traffic_Equivalent_Circuit subsystem: 4-capacitor charge storage network (1 F each) and controlled discharge current sinks.", "6.0in")}

## 8.3 Simulink 5-Controller & Dead-Time Testbenches

- **`SITRA_S2_test_ControllerCompare.slx` (`run_part_d_integrated.m`):** Integrates `01_Traffic_Demand`, `02_Traffic_Queue_Plant`, `03_MPC_Controller`, `04_Switching_Logic`, `05_Power_Electronics`, `06_Measurement`, `07_Protection_Interlock`, `08_Hardware_Interface`, and `09_Output_Validation`, with a 5-input `Active_Phase_Selector` and `Gate_Selector` (`SITRA`, `Webster`, `Actuated`, `MaxPressure`, `ICTMTetris`).
- **`SITRA_Deadtime_Testbench.slx` (`run_part_c.m`):** Verifies 5.0 µs break-before-make semiconductor blanking at 1.0 µs step resolution (`Overlap Violations = 0`).

## 8.4 MATLAB Benchmark Scenarios (T1–T14)

Table 8.1 defines all 14 MATLAB benchmark scenarios (`baselines/bl_scenarios.m`) across seeds `101:105` (and deterministic T6 seed `0`). Eight dynamic scenarios run on both the discrete plant and `SITRA_S5_Physical.slx` (**40 physical Simscape runs**).

Table 8.1: MATLAB benchmark scenario suite (T1–T14). Source: `baselines/bl_scenarios.m`.

{md_table(["ID", "Scenario", "Dur. (s)", "Seeds", "Demand / Fault Specification", "Simscape S5?"],
          [["T1", "Low", "900", "101–105", "Steady Poisson total demand 0.15 veh/s", "No"],
           ["T2", "Moderate", "900", "101–105", "Steady Poisson total demand 0.25 veh/s", "No"],
           ["T3", "High", "900", "101–105", "Steady Poisson total demand 0.35 veh/s", "No"],
           ["T4", "Oversaturated", "900", "101–105", "Steady Poisson total demand 0.50 veh/s (> B4 cap 0.45)", "No"],
           ["T5", "Step demand", "900", "101–105", "0.15 (0–300 s) $\\to$ 0.35 (300–600 s) $\\to$ 0.25 (600–900 s)", "Yes (seed 0)"],
           ["T6", "Part 8 surge (det.)", "600", "0", "Deterministic B1 surge 0.10 $\\to$ 0.30 veh/s during 200–400 s", "Yes (seed 0)"],
           ["T7", "Part 8 surge (Pois.)", "600", "101–105", "Poisson B1 surge 0.10 $\\to$ 0.30 veh/s during 200–400 s", "Yes (seed 101)"],
           ["T8", "Congested start", "900", "101–105", "Initial queues $q_0=[25,15,10,0]$ veh under 0.25 veh/s", "Yes (seed 101)"],
           ["T9", "Incident B1", "900", "101–105", "50% capacity drop on Branch 1 during 200–400 s", "Yes (seed 101)"],
           ["T10", "Blockage B4 (spill-back)", "900", "101–105", "80% capacity drop on B4 during 200–350 s; $q_{{4,\\max}}=15$", "Yes (seed 101)"],
           ["T11", "Platoon B2", "900", "101–105", "Periodic 8-veh platoon bursts on B2 every 60 s (200–500 s)", "Yes (seed 101)"],
           ["T12", "Sensor stuck B1", "900", "101–105", "Branch 1 queue sensor frozen during 200–500 s", "No"],
           ["T13", "Sensor noise B1–B3", "900", "101–105", "Additive Gaussian noise ($\\sigma=2$ veh) on B1–B3", "No"],
           ["T14", "Signal stuck off B3", "900", "101–105", "Branch 3 signal head forced off ($u=0$) during 300–360 s", "Yes (seed 101)"]])}

## 8.5 Microscopic SUMO Networks & RESCO 8-Map Testbed

To test network-wide scaling beyond a single intersection, `blocktetris/sumo_experiments.py` and `blocktetris/resco_benchmark.py` evaluate ICTM-Tetris on three microscopic SUMO testbeds:

1. **Peelamedu Arterial Corridor (31 Signals, `x0.07` & `x0.10`):** Extracted from OpenStreetMap Coimbatore (`sumo_net.py`) with 31 signalized intersections, mixed Indian vehicle classes (cars, motorcycles, auto-rickshaws, buses, trucks), 60 m stop-line camera sightlines (`sumo_estimator.py`), tuning seeds 1–6 (`sumo_tune.py`), and held-out test seeds 11–13 across 7 events (*normal peak*, *accident*, *monsoon rain*, *festival surge*, *VIP closure*, *signal power failure*, *CCTV failure*).
2. **Full Coimbatore City Network (333 Signals, `x0.03`):** City-wide 333-signal OpenStreetMap network across test seeds 11–12 and all 7 stress events (14 paired runs per controller).
3. **RESCO v2.0 Benchmark (8 Public Maps, `resco_benchmark.py`):** Cologne Single, Cologne Corridor, Cologne Region, Ingolstadt Single, Ingolstadt Corridor, Ingolstadt Region, 4x4 Grid, and 4x4 Avenues (5 seeds per map, SUMO 1.28, 3 s amber + 2 s all-red, ICTM-Tetris un-tuned).

---

# 9. Evaluation Methodology and Acceptance Criteria

All controllers are compared under Common Random Numbers (identical arrivals and fault schedules per `(scenario, seed)` pair). Statistical significance uses two-sided paired Student's $t$-tests and non-parametric Wilcoxon signed-rank tests at $\\alpha = 0.05$. Table 9.1 defines the nine quantitative acceptance gates (**G1–G9**) spanning MATLAB, Simulink, Simscape, SUMO, and RESCO.

Table 9.1: Unified verification and acceptance criteria across MATLAB, Simscape, Simulink, and SUMO/RESCO. Source: `test_ictm_tetris.m`, `run_controllers_on_S5_physical.m`, `run_part_d_integrated.m`, and `sumo_experiments.py`.

{md_table(["Gate", "Domain", "Acceptance Threshold", "Verification Script"],
          [["G1", "Python = MATLAB Core Parity", "Worst relative error $< 0.01\\%$", "`baselines/test_ictm_tetris.m`"],
           ["G2", "Part 8 Integration & KCL", "Queue/phase diff $\\le 10^{{-9}}$; KCL $\\le 10^{{-9}}$ A", "`baselines/test_bl_integration.m`"],
           ["G3", "5 µs Dead-Time Interlock", "0 simultaneous gate conduction overlaps", "`run_part_c.m` / `SITRA_Deadtime_Testbench.slx`"],
           ["G4", "Simulink Part D (5 Controllers)", "Voltage err $< 10^{{-8}}$ V; Current err $< 10^{{-8}}$ A; 0 gate viol.", "`run_part_d_integrated.m`"],
           ["G5", "Simscape S5 Tracking (40 Runs)", "Max $|v_C - q_{{ref}}| < 1$ mV; $|\\Delta t_{{clear}}| \\le 1$ s", "`run_controllers_on_S5_physical.m`"],
           ["G6", "24 V Power Path & Interlock", "Bus $24\\ \\mathrm{{V}} \\pm 10\\%$; illegal dual-green $= 0$ A", "`test_SITRA_S5_Physical.m`"],
           ["G7", "Stage S6/S7 Parasitic & Thermal", "Comp ESR err $< 1$ mV; MOSFET $T_j < 150\\ ^\\circ\\mathrm{{C}}$", "`run_ictm_tetris_electrical_suite.m`"],
           ["G8", "MATLAB Statistical Dominance", "ICTMTetris v14 beats all 4 baselines ($p < 0.05$, $n=65$)", "`Results/baselines/baseline_runs_per_seed.csv`"],
           ["G9", "SUMO Corridor & City Scaling", "Significant delay reduction vs Actuated & MP ($p < 0.01$)", "`sumo_experiments.py`"]])}
"""
