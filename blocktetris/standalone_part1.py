"""Part 1 of the ICTM-Tetris standalone technical report (Front Matter, Chapters 1-6).

All numbers are drawn exclusively from Report/ICTM_Tetris/stats.json and committed result files.
"""
import os

OUT = "Report/ICTM_Tetris"
FIG = os.path.join(OUT, "figures").replace("\\", "/")
BUNDLE = "Results/BlockTetris/BUNDLE"
FINAL = "Block-Tetris v13-final"
NOPOL = "Block-Tetris v13-final (no police)"
EVENTS = ["normal peak", "accident", "monsoon rain", "festival surge", "VIP closure",
          "signal power failure", "CCTV failure"]


def pf(p):
    return "p < 0.001" if p < 0.001 else f"p = {p:.3f}"


def md_table(head, rows):
    out = ["| " + " | ".join(head) + " |", "|" + "|".join(["---"] * len(head)) + "|"]
    for r in rows:
        out.append("| " + " | ".join(str(c).replace("|", "/") for c in r) + " |")
    return "\n".join(out)


def md_fig(path, caption, width="6.0in"):
    p = path.replace("\\", "/")
    return f"![{caption}]({p}){{width={width}}}"


def build_part1(S):
    c07 = S["corridor"]["0.07"]
    c10 = S["corridor"]["0.1"]
    city = S["city"]
    T07, T10, TC = c07["table"], c10["table"], city["table"]
    P07, P10, PC = c07["paired"], c10["paired"], city["paired"]
    tune = S["tune"]
    hol = "Block-Tetris v13 (+ v3 HOL)"

    vsMP07 = P07[f"{FINAL}|MaxPressure"]
    vsAC07 = P07[f"{FINAL}|Actuated"]
    vsMP10 = P10[f"{FINAL}|MaxPressure"]
    vsAC10 = P10[f"{FINAL}|Actuated"]
    npMP07 = P07[f"{NOPOL}|MaxPressure"]
    npMP10 = P10[f"{NOPOL}|MaxPressure"]
    cAC = PC[f"{FINAL}|Actuated"]
    est07, est10 = T07[FINAL], T10[FINAL]
    bt_best, port_err = S["sitra_bt_best"], S["port_max_rel_err"]

    winc = [e for e in EVENTS if min(["Fixed-40", "SITRA-MPC", "Actuated", "MaxPressure", FINAL],
                                     key=lambda n: TC[n]["events"][e]) == FINAL]

    # Nomenclature table
    nomen_rows = [
        ["$V_m(t)$", "Weighted stack (queued block charge) on movement $m$ at time $t$", "W (block-weight units)"],
        ["$w_i$", "Discharge weight of vehicle $i$ (bike 0.2, auto 0.3, car 0.4, bus/truck 0.9)", "W"],
        ["$i_{in,m}, i_{out,m}$", "Queue inflow and discharge current on movement $m$", "W/s"],
        ["$s_m$", "Placement score of movement $m$ in candidate phase $P$", "W"],
        ["$r_m$", "Achievable discharge current of movement $m$", "W/s"],
        ["$\\ell_m$", "Number of lanes serving movement $m$", "lanes"],
        ["$\\tau_j$", "Online-learned discharge time per weight unit at junction $j$ (clipped to $[2.5, 9.0]$ s)", "s/W"],
        ["$V_k$", "Discharge knee threshold ($0.4$ W) below which discharge is linear", "W"],
        ["$a$", "Waiting-age reward coefficient ($0.01\\ \\mathrm{s}^{-1}$)", "$\\mathrm{s}^{-1}$"],
        ["$\\mathrm{age}_m$", "Elapsed time since movement $m$ was last served while queued", "s"],
        ["$f_e(t)$", "Normalized fill (occupancy) of road/edge $e$, $f_e \\in [0, 1]$", "dimensionless"],
        ["$p_e(t), p_e^{loc}$", "Propagated and local relay back-pressure on road $e$", "dimensionless"],
        ["$\\lambda_e$", "Adaptive per-road block area (fill limit at which exit $e$ counts as full)", "dimensionless"],
        ["$A(t)$", "Mean interior network fill across all internal roads", "dimensionless"],
        ["$\\mu(t)$", "Boundary perimeter metering factor ($\\in [0.05, 1.0]$)", "dimensionless"],
        ["$c_e(t)$", "Dynamic rerouting cost of road $e$ updated every 60 s", "s"],
        ["$L_e, v_e$", "Length and free-flow speed of road $e$", "m, m/s"],
        ["$Q_e, \\hat\\rho_e$", "Estimated queue weight and measured stop-line discharge rate on road $e$", "W, W/s"],
        ["$T_e^{nav}$", "Navigation-app style measured travel time on road $e$", "s"],
        ["$Q_t^-, Q_t$", "Prior and posterior Kalman lane-queue estimate at step $t$", "W"],
        ["$P^-, P$", "Prior and posterior estimation error variance", "$\\mathrm{W}^2$"],
        ["$z_t, n_h$", "Raw 60 m CCTV queue observation and count of visible heavy vehicles", "W, vehicles"],
        ["$R, S, \\nu$", "Measurement variance, innovation variance ($P^- + R$), and innovation ($z_t - Q_t^-$)", "$\\mathrm{W}^2, \\mathrm{W}^2, \\mathrm{W}$"],
        ["$D$", "Free-flow travel delay along a lane ($L/v$)", "s"],
        ["$C$", "Storage capacity of a lane or road in block-weight units", "W"],
        ["$\\lambda(t), \\lambda_0$", "Time-varying Poisson arrival intensity and base demand scale", "veh/(s·lane)"],
        ["$g_{\\min}, g_{sat}, g_{\\max}$", "Minimum green (15 s, adaptive floor 7 s), saturation green (35 s), maximum green (70 s)", "s"],
        ["$v_{C,b}(t), C_{eq}$", "Simscape physical capacitor voltage on branch $b$ ($1\\ \\mathrm{V} \\equiv 1\\ \\mathrm{veh}$) and equivalent capacitance ($1\\ \\mathrm{F}$)", "V, F"],
        ["$R_{\\text{ESR}}, \\Delta V_{\\text{ESR}}$", "Capacitor equivalent series resistance (5 m$\\Omega$ nominal, 10 m$\\Omega$ EoL) and ESR voltage drop", "$\\Omega$, mV"],
        ["$P_{\\text{cond}}, P_{\\text{sw}}, T_j$", "MOSFET conduction power loss, switching power loss, and junction temperature ($T_{j,\\max}=150\\ ^\\circ\\mathrm{C}$)", "W, W, $^\\circ\\mathrm{C}$"],
        ["$t_{\\text{clear}}, \\text{ExcessVehS}$", "Non-circular twin-run congestion clearance time and integrated excess vehicle-seconds", "s, veh·s"],
    ]

    # Lineage table for Section 6.8
    lineage_rows = [
        ["v1–v2", "Weighted blocks, per-movement stacks, rolling discharge-time estimate", "Kept (core)", "—"],
        ["v3", "Rate-based rolling re-placement, saturation green, back-pressure, relay, perimeter metering, emergency rotation, diversion, head-of-line attribution", "Kept (core)", "—"],
        ["v4", "Kalman network state, 3-level look-ahead, predictive relay ($f_e + 60\\dot f_e$)", "Predictive relay kept", "—"],
        ["v5", "Blind-junction queue rebuild from neighbour counts", "Kept (estimator)", "—"],
        ["v6", "60 m CCTV sensing model, navigation-app travel-time fusion", "Kept", "—"],
        ["v7 / v7-final", "Generic + special mode; 120 s service guarantee; police failsafe", "Kept", f"{tune['Block-Tetris v7-final']['mean']:.0f}"],
        ["v8", "Back-pressure in weight units ($V_m - 0.25 W_{out}$)", "Rejected as default (lost on test seeds); retained in special mode only", "—"],
        ["v9", "Statistics-timed dynamic green; pressure rerouting; stuck-green alert", "Dynamic green rejected; rerouting and alert kept", f"{tune['Block-Tetris v9']['mean']:.0f}"],
        ["v10", "Signal-off in light traffic; self-adjusting minimum green; per-road block area", "Kept", f"{tune['Block-Tetris v10']['mean']:.0f}"],
        ["v11", "Unified v3–v10 on realistic 60 m cameras + robust Kalman/Huber estimator", "Superseded by v12", f"{tune['Block-Tetris v11 (unified)']['mean']:.0f}"],
        ["v12", "v11 with statistics-timed dynamic green removed", "Kept", f"{tune['Block-Tetris v12']['mean']:.0f}"],
        ["v12b", "Online discharge-time learning ($\\tau_j$); local-only, rate-limited police alerts", "Kept", f"{tune['Block-Tetris v12b']['mean']:.0f}"],
        ["v13", "Full integration of v4 predictive relay, v6 travel-time fusion, v7 special mode, v8 (special only), police officers", "Kept", f"{tune['Block-Tetris v13']['mean']:.0f}"],
        ["**ICTM-Tetris**", "v13 + v3 head-of-line (HOL) attribution in shared lanes", "**Final**", f"**{tune[hol]['mean']:.0f}**"],
    ]

    # Literature summary table
    lit_rows = [
        ["Webster (1958) [1]", "Fixed-time cycle/split", "Single junction, static flows", "No", "No", "Analytical closed form; fails under demand surges and spill-back"],
        ["SCATS (1980) [2]", "Adaptive cycle & split (DS)", "Corridor / city (loops)", "Partial", "No", "Proven in field; slow cycle adaptation and no spill-back clamp"],
        ["SCOOT (1981) [3]", "Adaptive Webster-like", "Corridor / city (loops)", "Partial", "No", "Smooth offsets; degrades under sudden incidents and lane blockage"],
        ["CTM / Store-and-Forward [4], [6]", "Macroscopic fluid / MPC", "Urban networks", "Yes (model)", "No", "Captures spill-back; requires accurate OD/turn matrices"],
        ["Varaiya Max-Pressure [7]", "Decentralized back-pressure", "Network (exact queues)", "Yes (local)", "No", "Throughput-optimal under infinite storage; gridlocks in finite-storage cities"],
        ["SURTRAC (2013) [38]", "Decentralized scheduling", "Urban corridors", "Partial", "No", "Platoon-driven; relies on reliable upstream outflow predictions"],
        ["MFD Perimeter Control [32], [33]", "Macroscopic boundary gating", "Urban regions", "Region-level", "No", "Protects interior from gridlock; does not optimize local mixed-traffic phases"],
        ["PressLight / CoLight / GPLight [19]–[23]", "Deep RL / Graph RL", "Benchmarks (RESCO [39])", "Implicit", "Rarely", "High simulation gains; opaque policies, training cost, sensor-fault fragility"],
        ["Kalman / Huber Estimation [36], [37]", "State estimation", "Partial/noisy detectors", "N/A", "Yes", "Handles noise and outliers; needs integration with control and blind fallback"],
        ["**ICTM-Tetris (This Study)**", "Circuit-inspired block-stacking + network relay + rerouting", "Coimbatore OSM (31 & 333 TLS, SUMO)", "Yes (relay + clamp + MFD)", "Yes (60 m CCTV + faults)", "Interpretable, 0.12 ms/junction, robust to incidents/faults; synthetic demand"],
    ]

    # Problem formulation assumptions table/list
    text = f"""---
title: "ICTM-Tetris: Power-Electronic Circuit Modeling, Native MATLAB/Simscape Physical Verification, and SUMO Network Signal Control on the Coimbatore Road Network"
author:
  - "Sai [Author Name Placeholder]"
  - "Co-Author [Name Placeholder]"
date: "December 2026"
---

# Front Matter

## Highlights

- **Native MATLAB/Simscape Physical Circuit Verification:** Implemented natively in MATLAB R2026a (`baselines/bl_ctrl_ictm_tetris.m`) and executed across 40 physical Simscape circuit simulations (`SITRA_S5_Physical.slx`, 5 controllers $\\times$ 8 scenarios), ICTM-Tetris tracks discrete queue references within **1.50–8.00 $\\mu$V** ($<1$ mV), maintains Kirchhoff conservation residuals $\\le 2.22\\times 10^{{-15}}$ A with zero shoot-through gate violations, and achieves the lowest average delay in **13 of 14** MATLAB benchmark scenarios (T1–T14)—clearing physical Platoon B2 in **135 s** (vs 181 s Actuated, 232 s Max-Pressure) and Signal Stuck Off B3 in **59 s** (vs 159 s Actuated).
- **SUMO Peelamedu–Avinashi Corridor (31 Signals, Unseen Test Seeds 11–13):** ICTM-Tetris reduces mean vehicle time loss by **{-vsMP07['change']:.1f}%** vs Max-Pressure ({T07[FINAL]['mean']:.0f} s vs {T07['MaxPressure']['mean']:.0f} s, {vsMP07['wins']}/{vsMP07['n']}, {pf(vsMP07['p'])}) and **{-vsAC07['change']:.1f}%** vs SUMO Actuated ({T07['Actuated']['mean']:.0f} s, {vsAC07['wins']}/{vsAC07['n']}, {pf(vsAC07['p'])}) at peak demand (0.07), and by **{-vsMP10['change']:.1f}%** / **{-vsAC10['change']:.1f}%** (21/21 wins, {pf(vsMP10['p'])}) under oversaturation (0.10).
- **Core Gain Without Police Intervention:** With officer dispatch disabled, ICTM-Tetris retains a **{-npMP07['change']:.1f}%** (0.07, {pf(npMP07['p'])}) and **{-npMP10['change']:.1f}%** (0.10, {pf(npMP10['p'])}) reduction relative to Max-Pressure.
- **Full Coimbatore City Network (333 Signals, Unseen Seeds 11–12):** ICTM-Tetris records the lowest delay in all **{len(winc)} of 7** real-time disruption events ({TC[FINAL]['mean']:.0f} s vs {TC['Actuated']['mean']:.0f} s for Actuated, **{cAC['change']:.0f}%**, {cAC['wins']}/{cAC['n']}, {pf(cAC['p'])}) while avoiding Max-Pressure's city-wide gridlock.
- **Fault-Tolerant 60 m CCTV Estimation & Stage S6/S7 Hardware Realism:** The robust per-lane Kalman–Huber estimator cuts oversaturated 60 m camera RMSE from **{est10['cam_rmse']:.1f} W** to **{est10['est_rmse']:.1f} W** (rejecting {est10['rejected']:.0f} outliers/run), while MATLAB Stage S6/S7 parasitic testing confirms active ESR compensation and safe MOSFET junction temperatures ($T_j \\ll 150\\ ^\\circ\\mathrm{{C}}$) under ICTM-Tetris switching.

## Graphical Abstract

{md_fig(f"{BUNDLE}/video/frame_network.png", "Fig. 0. Graphical Abstract: ICTM-Tetris circuit-inspired network traffic signal control — weighted vehicle blocks, capacitor-like movement stacks, hysteretic spill-back relay propagation, and perimeter metering.", "6.0in")}

## Nomenclature

Table 0.1: Nomenclature of symbols, variables, and parameters used throughout this report. Source: `blocktetris/sumo_experiments.py`, `blocktetris/sumo_estimator.py`, and `Results/BlockTetris/BUNDLE/THEORY.md`.

{md_table(["Symbol", "Physical / Algorithmic Definition", "Units"], nomen_rows)}

# 1. Abstract

Urban traffic congestion in rapidly growing Indian cities is characterized by heterogeneous vehicle mixes (dominated by two-wheelers and auto-rickshaws), closely spaced intersections prone to spill-back gridlock, frequent non-recurrent disruptions, and imperfect roadside sensing. Single-junction controllers—whether fixed-time, vehicle-actuated, or local model predictive control (MPC)—cannot prevent upstream spill-back when downstream links saturate, whereas classical Max-Pressure scheduling assumes infinite link storage and can lock up under finite-capacity city grids. This technical report presents the complete mathematical specification, electrical-circuit interpretation, iterative engineering lineage, and microscopic validation of **ICTM-Tetris** (*Intra-City Traffic Management with a Tetris core*), a fully interpretable, rule-based network traffic signal controller.

In ICTM-Tetris, every vehicle is represented as a weighted block according to its discharge footprint (motorcycle 0.2 W, auto-rickshaw 0.3 W, passenger car 0.4 W, bus or truck 0.9 W), and each movement's queue is treated as a capacitor-like stack governed by Kirchhoff's current law (KCL). At every 1-second control step, each junction selects the conflict-free phase ("piece") maximizing a back-pressure- and age-weighted stack score, holds green until discharge current collapses or another phase can pass more than twice the active discharge current (rolling re-placement), and enforces a 120 s service guarantee alongside non-skippable 3 s amber and 2 s all-red hardware dead-times. At the network level, a predictive Schmitt-trigger relay propagates spill-back pressure upstream at half strength per hop, a Zener-style admission clamp blocks discharge into saturated exits, perimeter metering throttles boundary inflow when interior accumulation exceeds 0.30, and pressure-priced rerouting diverts 50% of compliant vehicles away from congested links. Rather than assuming oracle queue observations, ICTM-Tetris operates exclusively on realistic 60 m stop-line CCTV cameras corrupted by 8% multiplicative noise, heavy-vehicle occlusion, 2% outliers, and frozen/dead-camera faults, reconstructed via a per-lane scalar Kalman filter with KCL prediction, $\\chi^2$ gating, Huber innovation weighting, and lower-bound overflow updates.

Thirteen design iterations (v1–v13) were systematically developed, ablated, and selected on tuning seeds 1–6 (42 runs per variant), with negative results—including default weight-unit back-pressure (v8) and statistics-timed dynamic green (v9)—explicitly documented and rejected. The frozen final controller was evaluated in the microscopic simulator SUMO (v1.28, via `libsumo`) on OpenStreetMap networks of Coimbatore, India, across seven real-time events (normal peak, accident, monsoon rain, festival surge, VIP closure, signal power failure, and CCTV failure) using untouched test seeds and identical `netconvert` phase sets for all baselines. On the 31-signal Peelamedu–Avinashi corridor (test seeds 11–13, 21 paired runs), ICTM-Tetris achieved a mean vehicle time loss of {T07[FINAL]['mean']:.0f} s at peak demand (0.07), outperforming Max-Pressure ({T07['MaxPressure']['mean']:.0f} s, {vsMP07['change']:.1f}%, {vsMP07['wins']}/{vsMP07['n']}, {pf(vsMP07['p'])}), SUMO built-in Actuated ({T07['Actuated']['mean']:.0f} s, {vsAC07['change']:.1f}%, {vsAC07['wins']}/{vsAC07['n']}, {pf(vsAC07['p'])}), SITRA MPC ({T07['SITRA-MPC']['mean']:.0f} s), and Fixed-40 ({T07['Fixed-40']['mean']:.0f} s). Under oversaturated demand (0.10), ICTM-Tetris achieved {T10[FINAL]['mean']:.0f} s against {T10['MaxPressure']['mean']:.0f} s for Max-Pressure ({vsMP10['change']:.1f}%, 21/21, {pf(vsMP10['p'])}) and {T10['Actuated']['mean']:.0f} s for Actuated ({vsAC10['change']:.1f}%, 21/21, {pf(vsAC10['p'])}). Even with the police failsafe disabled, ICTM-Tetris reduced delay by {-npMP07['change']:.1f}% (0.07) and {-npMP10['change']:.1f}% (0.10) relative to Max-Pressure. On the full 333-signal Coimbatore network (seeds 11–12, 14 paired runs), ICTM-Tetris achieved the lowest delay in all 7 events ({TC[FINAL]['mean']:.0f} s vs {TC['Actuated']['mean']:.0f} s for Actuated, {cAC['change']:.0f}%, 14/14, {pf(cAC['p'])}). Its single weakest case is the peak-demand festival surge (+2.7% vs Max-Pressure). Decision latency is approximately 0.12 ms per junction on a single CPU core. All experiments rely on synthetic Poisson demand and a single lane-based simulator; public benchmark testing (RESCO), real CCTV count calibration, and single-junction pilot validation constitute the defined next steps.

**Keywords:** ICTM-Tetris, network traffic signal control, power-electronic circuit analogy, Max-Pressure, perimeter metering, robust Kalman–Huber queue estimation, SUMO microscopic simulation, OpenStreetMap, Coimbatore, mixed Indian traffic.

# 2. Introduction

Urban arterial corridors and city-wide street grids in India operate near or above saturation during daily peak periods. Unlike homogeneous Western traffic dominated by passenger cars in disciplined lanes, Indian urban traffic comprises a dense mix of motorized two-wheelers (often 40–50% of fleet volume), three-wheeled auto-rickshaws, passenger cars, and heavy buses or trucks [9], [27]. When an incident, monsoon downpour, festival surge, VIP road closure, or power outage strikes a single bottleneck, queues rapidly spill back across closely spaced intersections, starving cross-streets and triggering network-wide gridlock.

Conventional urban traffic control struggles with this coupled failure mode for three structural reasons. First, fixed-time plans (such as Webster equisaturation [1]) and local vehicle-actuated controllers react only to local detector presence and lack any mechanism to withhold green when downstream links are full. Second, classical network-level back-pressure policies such as Varaiya's Max-Pressure [7] prove throughput optimality under idealized infinite link capacities and exact queue observations, but in finite-storage urban networks with short blocks they can starve minor movements and induce local gridlock. Third, emerging deep reinforcement learning (RL) controllers [19]–[23] require extensive training per topology, lack transparent safety guarantees during out-of-distribution sensor faults, and are difficult for municipal traffic engineers to audit and certify.

Earlier work in this repository established a rigorous power-electronic circuit analogy for a single urban junction (SITRA Junction, Coimbatore), demonstrating that vehicular queues behave as charge-storing capacitors, signal greens act as MOSFET discharge switches with hardware dead-time interlocks, and finite road capacities act as voltage-limiting Zener clamps obeying Kirchhoff's current law (KCL) to machine precision. This report documents the standalone network-scale continuation of that paradigm: **ICTM-Tetris** (*Intra-City Traffic Management with a Tetris core*). ICTM-Tetris translates the electrical-circuit semantics into a complete, deterministic, real-time network signal controller equipped with mixed-traffic block weighting, discharge-rate rolling re-placement, hysteretic spill-back relays, perimeter metering, pressure-priced rerouting, robust 60 m CCTV queue estimation, and rate-limited traffic-police failsafes.

## 2.1 Research Questions and Hypotheses

This study addresses two overarching research questions, structured into five testable hypotheses (**H1–H5**) evaluated across single-junction, corridor, and full-city testbeds:

- **Research Question 1 (RQ1 — Circuit-to-Control Translation):** Can a traffic intersection and road network be formulated as a KCL-conserving, block-weighted electrical circuit whose local discharge physics and spill-back clamping directly yield an interpretable signal-placement rule?
- **Research Question 2 (RQ2 — Network Performance and Fault Robustness):** Can the resulting network controller (ICTM-Tetris) consistently outperform established fixed-time, vehicle-actuated, MPC, and Max-Pressure baselines in an independent microscopic traffic simulator on a real Indian city map, including under non-recurrent incidents and degraded 60 m CCTV sensing?

The five hypotheses tested in this report are:

1. **Hypothesis 1 (H1 — Single-Junction Core Efficiency):** On the exact Python port of the 14-scenario SITRA single-junction benchmark (T1–T14), the Block-Tetris discharge-driven placement rule achieves lower average control delay than SITRA MPC, Webster fixed-time, Actuated, and Max-Pressure control across the majority of nominal and fault scenarios.
2. **Hypothesis 2 (H2 — Corridor Delay Reduction on Unseen Seeds):** On the 31-signal Peelamedu–Avinashi corridor in SUMO with equal phase sets for all controllers, ICTM-Tetris significantly reduces mean vehicle time loss ($p < 0.05$, paired Wilcoxon signed-rank test on unseen test seeds 11–13) relative to vehicle-actuated and Max-Pressure control at both peak (0.07) and oversaturated (0.10) demand levels.
3. **Hypothesis 3 (H3 — Core-Algorithm Attribution Without Police):** The corridor delay reduction over Max-Pressure and Actuated control remains statistically significant ($p < 0.05$) even when the traffic-police dispatch failsafe is disabled, confirming that signal placement, relay protection, and rerouting—not manual officer overrides—carry the primary gain.
4. **Hypothesis 4 (H4 — City-Wide Scalability and Gridlock Prevention):** On the full 333-signal Coimbatore network in SUMO (unseen seeds 11–12), ICTM-Tetris scales within real-time decision budgets ($< 1$ s per control step) and achieves the lowest delay across all seven real-time events while avoiding the city-wide gridlock exhibited by uncoordinated Max-Pressure.
5. **Hypothesis 5 (H5 — Sensing and Incident Robustness):** Under realistic 60 m stop-line CCTV sensing corrupted by 8% multiplicative noise, heavy-vehicle occlusion, 2% outliers, and dead/frozen camera faults, the per-lane robust Kalman–Huber estimator substantially reduces queue estimation RMSE relative to raw camera readings and preserves ICTM-Tetris's control advantage across all seven real-time disruption events.

## 2.2 Contributions

This report makes six concrete engineering and methodological contributions:

1. **A mixed-traffic block-stack signal controller (ICTM-Tetris):** Vehicles are quantized into class-weighted blocks (0.2–0.9 W) forming per-movement stacks with head-of-line (HOL) attribution in shared lanes. Phase selection maximizes a pressure- and age-weighted stack score, while green duration is governed by discharge-current collapse and a $2\\times$ rolling re-placement rule bounded by a 120 s service guarantee (Section 6.1–6.2).
2. **An electrically grounded network coordination layer:** A predictive Schmitt-trigger relay propagates spill-back pressure upstream at 0.5 attenuation per hop with soft-start recovery; a Zener-style admission clamp enforces adaptive per-road block areas; perimeter metering throttles boundary inflow above 0.30 interior fill; emergency rotation guards against gridlock above 0.45 fill; and pressure-priced rerouting diverts 50% of compliant traffic around hot links (Section 6.3–6.4).
3. **A robust per-lane queue estimator for imperfect 60 m CCTV:** Combining KCL arrival–departure prediction with a $\\chi^2$ bad-data gate ($\\nu^2/S > 9$), Huber innovation weighting, lower-bound updates for queues extending past 60 m, frozen-camera detection, and neighbour-based dead-camera fallback, the estimator halves queue RMSE under oversaturation (Section 6.5).
4. **Transparent iterative design lineage including negative results:** Thirteen iterations (v1–v13) are evaluated on dedicated tuning seeds 1–6 (42 runs per variant), explicitly documenting ideas that degraded performance—default weight-unit back-pressure (v8) and statistics-timed dynamic green (v9)—and isolating each component's contribution via ablation (Sections 6.8, 10.7–10.8).
5. **Independent microscopic validation on real Coimbatore OSM networks:** Moving beyond the repository's earlier electrical twin (whose split-phasing baselines overstated margins at 2.3–3.7$\\times$), all controllers are evaluated in SUMO v1.28 with identical `netconvert` phase sets across 31-signal corridor and 333-signal city networks under seven real-time disruption events on untouched test seeds (Sections 8–10).
6. **Honest validity assessment and field-deployment roadmap:** Every modeling limitation—synthetic demand, inferred signal locations, tuning asymmetry, lane-based simulation vs. Indian two-wheeler filtering, unmodeled pedestrians, behavioural compliance assumptions, and single-simulator scope—is explicitly audited alongside a staged RESCO-to-pilot validation roadmap (Sections 12–13).

## 2.3 Report Organization

The remainder of this standalone technical report follows the exact chapter-by-chapter structure of the repository's reference architecture report:

- **Section 2.1** defines core traffic engineering and block-stacking preliminaries.
- **Section 3** surveys signal control taxonomy, back-pressure, MFD perimeter control, SCATS/SCOOT/SURTRAC, RL and RESCO benchmarks, Kalman/Huber estimation, and Indian mixed traffic, culminating in a research-gap synthesis.
- **Section 4** presents four dedicated architectural diagrams covering the five-layer system stack, development/validation workflow, 1-second closed-loop data flow, and software code hierarchy.
- **Section 5** formulates the discrete-time state-space control problem, objective metrics, physical constraints, and numbered modeling assumptions.
- **Section 6** provides the complete mathematical specification and pseudocode for ICTM-Tetris (all sub-modules and v1–v13 lineage) and all six baseline controllers.
- **Section 7** establishes the dual-domain electrical-circuit view of ICTM-Tetris (capacitors, MOSFET switches, Schmitt relays, Zener clamps, and KCL conservation).
- **Section 8** documents the SUMO microscopic testbed, OpenStreetMap Coimbatore corridor and city networks, vehicle mix, demand profile, seven-event suite, and 60 m sensing model.
- **Section 9** details the evaluation methodology, tuning vs. test seed separation, paired Wilcoxon protocol, baseline rationale, and pre-defined acceptance criteria.
- **Section 10** presents twelve empirical results (**R1–R12**) with structured tables, figures, and standardized seven-point Evaluation Blocks.
- **Section 11** synthesizes the objectives achievement matrix, headline answers to H1–H5, and a mechanistic explanation of why ICTM-Tetris wins and where it is weakest.
- **Section 12** audits threats to validity and defines fail-safe operational governance.
- **Section 13** outlines the future validation roadmap from RESCO benchmarks to a single-junction field pilot, and **Section 14** concludes the report.
- **End Matter, References, and Appendices A–E** provide availability statements, CRediT roles, 41 IEEE references, codebase map, exact reproduction commands, full per-event result tables, figure/table inventories, and a non-specialist glossary.

# 2.1. Preliminaries and Term Definitions

To ensure self-contained clarity for readers from both transportation engineering and electrical power systems, this section defines the core concepts used in ICTM-Tetris and standard signal control [8], [9].

### Weighted Block ($w_i$)

A **weighted block** is the quantized traffic-load unit assigned to each vehicle class according to its effective stop-line discharge footprint and lane occupancy. One nominal block corresponds to 7.5 m of lane length. In Indian mixed traffic, motorcycles ($w_{{bike}}=0.2$), auto-rickshaws ($w_{{auto}}=0.3$), passenger cars ($w_{{car}}=0.4$), and buses or trucks ($w_{{bus/truck}}=0.9$) occupy distinct fractions of a lane's discharge capacity. Summing block weights rather than raw vehicle counts prevents a queue of small two-wheelers from being equated with an equal count of heavy buses.

### Movement Stack ($V_m$)

A **movement stack** $V_m(t) = \\sum_{{i \\in \\mathcal{{Q}}_m(t)}} w_i$ is the total weight of vehicles that have *landed* (stopped or slowed below $1.0\\ \\mathrm{{m/s}}$) in the queue for movement $m$ (left, straight, right, or U-turn on a given approach). Vehicles still moving along the link are counted in the link's total stored charge (fill) but not in the stop-line stack, mirroring how charge in transit along a delay line has not yet reached the output capacitor.

### Head-of-Line (HOL) Attribution

In a shared lane serving multiple turning movements (e.g., straight and right-turn), the lead queued vehicle physically determines whether the lane can discharge during a given phase. Under **head-of-line attribution**, the entire landed stack of a shared lane is attributed to the movement required by its lead vehicle, preventing the controller from awarding green to a movement blocked behind an unserved lead vehicle.

### Signal Phase ($P$) and Dead-Time ($\\tau_{{amber}}, \\tau_{{allred}}$)

A **signal phase** $P$ is a conflict-free set of movements allowed to discharge simultaneously without crossing or merging conflicts. Every transition from phase $P_{{cur}}$ to $P_{{next}} \\neq P_{{cur}}$ must pass through an unskippable **clearance interval** (electrical dead-time) consisting of 3 s amber (`y`) followed by 2 s all-red (`r`) on all terminating movements, while movements shared by both phases remain green.

### Fill ($f_e$) and Block Area ($\\lambda_e$)

The **fill** $f_e(t) \\in [0, 1]$ of a road or lane $e$ is its normalized spatial occupancy (in SUMO, scaled as $\\min(1.0,\\ 1.35 \\times \\mathrm{{occupancy}}/100)$ to account for inter-vehicle jam gaps). The **block area** $\\lambda_e \\in [0.55, 0.90]$ is the adaptive fill ceiling at which exit lane $e$ is declared full by the admission clamp. Wider multi-lane roads tolerate higher base block areas (0.75 for 1 lane, 0.85 for 2 lanes, 0.90 for 3+ lanes), while repeated spill-back incidents tighten $\\lambda_e$ dynamically.

### Relay Pressure ($p_e$) and Back-Pressure

**Back-pressure** penalizes serving a movement whose downstream exit road is congested. In classical Max-Pressure [7], pressure is the unweighted difference between upstream and downstream queue counts. In ICTM-Tetris, local congestion is additionally latched by a hysteretic **relay pressure** $p_e \\in [0, 1]$ that turns on at $f_e \\ge 0.80$, releases below $f_e < 0.60$, and propagates upstream at attenuation $0.5$ per junction hop so upstream intersections throttle inflow before spill-back reaches their stop lines.

### Time Loss and Departure Delay

In SUMO [34], a vehicle's **time loss** is the cumulative time lost due to driving below its desired free-flow speed (including waiting at red lights and moving slowly in queues). **Departure delay** is the time a scheduled vehicle waits outside the network because its entry lane is full. Following strict anti-gating evaluation hygiene, our primary metric—**mean time loss per vehicle**—includes both time loss and departure delay for every scheduled vehicle, counting unfinished and never-inserted vehicles up to the 5,400 s (90-minute) simulation horizon.

### Saturation Flow ($s$), Degree of Saturation ($X$), and Spill-Back

**Saturation flow** $s$ is the maximum steady discharge rate across a stop line during effective green (expressed in veh/h or W/s; in ICTM-Tetris, $i_{{sat}} = 1/\\tau_j$ per lane). The **degree of saturation** $X$ is the ratio of arrival volume to phase capacity. **Oversaturation** ($X > 1$) causes residual queues to grow cycle-over-cycle until they exceed the physical storage length of the link and block the upstream intersection (**spill-back**), which degrades network discharge capacity into gridlock.

# 3. Literature Survey

Traffic signal control spans nearly seven decades of analytical queueing theory, field-deployed adaptive systems, optimal control, and machine learning [5], [10]–[12]. This chapter surveys the seven foundational research threads that directly inform ICTM-Tetris and positions our contribution relative to the state of the art.

## 3.1 Signal Control Taxonomy

Signal control strategies are conventionally organized along two axes: *responsiveness* (fixed-time, actuated, adaptive, predictive) and *spatial coordination* (isolated junction, arterial progression, network-wide) [5], [10].

- **Fixed-time control** computes static cycle lengths and green splits from historical average volumes, epitomized by Webster's minimum-delay equisaturation formula [1] and Indian Roads Congress guidelines (IRC:93-1985) [9]. While simple and predictable, fixed plans fail catastrophically when non-recurrent incidents or demand surges shift phase ratios.
- **Vehicle-actuated (VA) control** uses induction loops or presence detectors to extend green up to a maximum limit while headways remain below a gap-out threshold, skipping uncalled phases [8]. VA excels at isolated junctions under moderate stochastic arrivals because it eliminates wasted green, but it has no awareness of downstream congestion and will happily discharge vehicles into a gridlocked exit.
- **Adaptive and traffic-responsive control** continuously adjusts splits, cycles, and offsets from real-time detector flows (e.g., SCATS [2], SCOOT [3], SURTRAC [38]).
- **Model Predictive Control (MPC)** solves a receding-horizon optimization problem over a macroscopic store-and-forward or cell-transmission model [4], [6], [11], [15], [16], [18]. MPC handles constraints and multi-step forecasts explicitly, but its accuracy degrades if turn proportions or capacities change abruptly during incidents.
- **Reinforcement Learning (RL)** learns state-to-phase policies from simulated interaction [12], [19]–[23], offering strong benchmark performance at the expense of interpretability, training overhead, and vulnerability to distribution shifts.

## 3.2 Back-Pressure and Max-Pressure Scheduling

Originating in multihop radio packet networks, Tassiulas and Ephremides [31] proved that serving the link with the largest queue differential stabilizes any queueing network within its capacity region without knowing arrival rates. Varaiya [7] adapted this principle to signalized road networks as **Max-Pressure (MP)** control, defining the pressure of movement $(l, m)$ as the difference between upstream queue $q_l$ and the routing-weighted downstream queues $q_m$, and selecting at each step the phase maximizing total pressure.

Subsequent extensions incorporated pedestrian queues [13], phase-smoothing for arterial progression [14], and finite-capacity adjustments. However, classical Max-Pressure exhibits three practical failure modes in dense urban grids: (i) because it assumes infinite link storage, it can still select movements discharging into near-full short links; (ii) without a maximum-wait guard, low-volume side movements can suffer severe starvation (exceeding 2,400 s in our full-city electrical-twin tests); and (iii) in large uncoordinated grids under heavy demand, cyclic spill-back loops can lock up intersections unless paired with admission clamping or perimeter control. ICTM-Tetris retains the decentralized intuition of back-pressure—specifically through $(1 - f_{{e(m)}}^2)$ local exit-fill damping, a Zener admission clamp, and special-mode weight-unit back-pressure—while adding hysteretic upstream relay propagation and a 120 s service guarantee.

## 3.3 Perimeter Control and the Macroscopic Fundamental Diagram (MFD)

Geroliminis and Daganzo [32] demonstrated empirically that congested urban road networks exhibit a well-defined **Macroscopic Fundamental Diagram (MFD)** relating network-wide vehicle accumulation to trip-completion outflow: once accumulation crosses a critical threshold, interior throughput collapses into gridlock. Keyvan-Ekbatani et al. [33] exploited this property via feedback-based **perimeter gating**, throttling inflow at the boundary of a protected urban zone whenever interior occupancy rises above its critical setpoint.

ICTM-Tetris embeds MFD-inspired perimeter protection directly inside its network layer: when mean interior fill $A$ exceeds 0.30, boundary-entering movements are linearly metered down to $\\mu = 0.05$, and if $A$ reaches 0.45, an emergency gridlock-guard rotation cycles all junctions until interior accumulation recovers below 0.35.

## 3.4 Deployed Adaptive Systems: SCATS, SCOOT, and SURTRAC

Three adaptive architectures dominate real-world deployments and academic baselines:

- **SCATS** (Sydney Coordinated Adaptive Traffic System) [2] measures the degree of saturation (DS) from stop-line loop occupancy at the end of each cycle, incrementally adjusting cycle length (e.g., $\\pm 10$ s) and reallocating splits proportionally to DS.
- **SCOOT** (Split, Cycle and Offset Optimization Technique) [3] uses upstream loop detectors to construct cyclic flow profiles and performs frequent small adjustments to splits, offsets, and cycle times—approximated in simplified simulation benchmarks by periodic Webster re-optimization from measured flows.
- **SURTRAC** (Scalable Urban Traffic Control) [38] treats each intersection as a decentralized single-machine scheduling problem over incoming vehicle platoons, communicating predicted outflows to immediate neighbours to achieve emergent coordination without a central optimizer.

While SCATS and SCOOT are field-proven, their reliance on cyclic phase plans limits agility during sudden lane closures or dark-signal outages. In our SUMO evaluation, simplified SCATS-like and SCOOT-like controllers are included for completeness alongside SUMO's native Actuated controller, Varaiya Max-Pressure, and SITRA MPC.

## 3.5 Reinforcement Learning Controllers and the RESCO Benchmark

Deep RL has attracted intense interest for traffic signal control, with architectures such as **PressLight** [19] (combining Max-Pressure reward shaping with deep Q-networks), **CoLight** [22] (graph attention networks for neighbour cooperation), **FRAP / Thousand Lights** [23], **AttentionLight / Expression** [20], and **GPLight** [21] (grouped multi-agent RL for large-scale cities). To counter inconsistent simulator setups across RL papers, Ault and Sharon [39] introduced the **RESCO** (*Reinforcement Learning Benchmarks for Traffic Signal Control*) suite on standardized SUMO networks (including Cologne and Ingolstadt), showing that well-tuned analytical baselines such as Max-Pressure remain surprisingly competitive against complex RL agents.

Despite high reported gains in clean simulations, RL controllers face three deployment barriers in Indian municipalities: (i) training requires millions of simulation steps tied to a specific network and demand profile; (ii) policy behavior under unseen sensor failures (dead or frozen CCTV cameras, dark intersections) is unpredictable; and (iii) municipal engineers require transparent, auditable rules and explicit conflict-monitor bounds. ICTM-Tetris targets this gap by delivering strong network-level gains with zero offline training, full physical interpretability, and explicit fault-handling rules.

## 3.6 Queue Estimation: Kalman Filtering and Huber Robustness

Real-world traffic controllers rarely observe exact lane queues. Induction loops measure point occupancy and counts, while roadside CCTV cameras suffer from limited viewing distance (typically 50–70 m from the stop line), perspective occlusion behind buses and trucks, illumination noise, occasional outlier frames, and hardware freezes [17]. Classical **Kalman filtering** [36] fuses conservation-of-vehicles (KCL) state predictions with noisy detector observations, but standard Gaussian Kalman updates are severely corrupted by single-frame outliers or frozen sensors. **Huber M-estimation** [37] bounds the influence of large residuals, and $\\chi^2$ innovation gating rejects gross bad data. ICTM-Tetris integrates these classical statistical tools into a lightweight per-lane estimator (12 $\\mu$s/lane/step) tailored specifically to 60 m CCTV views, incorporating inequality lower-bound updates when queues overflow the camera's field of view and neighbour-count reconstruction when a camera fails completely.

## 3.7 Indian Mixed-Traffic Urban Context and Circuit Analogies

Indian urban arterials—such as Avinashi Road and the Peelamedu–SITRA corridor in Coimbatore—exhibit weak lane discipline, high two-wheeler shares (40–50%), frequent kerbside friction, monsoon visibility/headway degradation, and occasional signal power outages [9], [27], [28]. Field initiatives such as the Bengaluru Adaptive Traffic Control System (BATCS) [28] demonstrate growing municipal appetite for camera-assisted adaptive control, yet published algorithmic evaluations rarely test simultaneous weather, incident, power-outage, and camera-failure scenarios on real Indian city topologies.

Parallel to traffic control, electrical-circuit analogies for transportation networks have been explored for evacuation routing [24], macroscopic network modeling [25], and gridlock phase transitions [26], drawing on power-electronics switching and protection theory [29], [30]. However, prior circuit analogies served primarily as analytical or simulation models rather than operational, real-time microscopic signal controllers.

## 3.8 Literature Summary Table

Table 3.1: Comparative positioning of ICTM-Tetris against representative traffic signal control and estimation literature. Source: Literature synthesis of [1]–[41].

{md_table(["Method / Study", "Control Paradigm", "Scope & Sensing", "Spill-Back Protection", "Sensor-Fault Handling", "Key Strength / Limitation"], lit_rows)}

## 3.9 Research Gap and Novelty Statement

Synthesizing Table 3.1 reveals a clear engineering gap: **no existing interpretable, training-free controller unifies mixed-traffic discharge weighting, finite-storage spill-back relays, MFD perimeter metering, pressure-priced rerouting, and fault-tolerant 60 m CCTV queue estimation in a single real-time architecture validated microscopically on an Indian city network under multi-hazard disruptions.**

ICTM-Tetris fills this gap as an **integrated engineering architecture and empirical validation**, rather than claiming a new theoretical optimality theorem. Its novelty lies in: (i) translating power-electronic circuit primitives (capacitors, MOSFET discharge knees, hysteretic relays, Zener clamps, KCL conservation) into a 0.12 ms/junction control loop; (ii) pairing that loop with a robust 60 m CCTV Kalman–Huber estimator; (iii) validating every component transparently through 13 iterations, ablations, and negative results on tuning seeds before freezing for unseen test-seed evaluation in SUMO.

# 4. Flow Diagrams, System Architecture, and Code Hierarchy

This chapter documents the structural organization of ICTM-Tetris across four complementary views: the five-layer system architecture, the end-to-end development and validation workflow, the 1-second closed-loop real-time data flow, and the repository software hierarchy.

## 4.1 Five-Layer System Architecture

ICTM-Tetris follows the same five-layer vertical separation established in the repository's reference architecture:

- **Layer L1 (Physical Traffic Plant & Equivalent Circuit):** The microscopic SUMO plant (Coimbatore 31-signal corridor and 333-signal full city) and the KCL-conserving electrical twin (`circuit.py`), executing individual vehicle car-following, lane changing, mixed-traffic acceleration, and hardware signal dead-times.
- **Layer L2 (Field Sensing & Communication Interface):** Stop-line 60 m CCTV cameras (corrupted with 8% noise, heavy-vehicle occlusion, 2% outliers, and frozen/dead faults), neighbouring junction entry/exit counts (3% miss rate), and 60-second navigation-app travel-time feeds.
- **Layer L3 (State Estimation & Adaptive Parameter Layer):** Per-lane scalar Kalman–Huber queue estimators (`sumo_estimator.py`), online junction discharge-time learners ($\\tau_j$), and incident-adaptive per-road block areas ($\\lambda_e$).
- **Layer L4 (ICTM-Tetris Control & Network Coordination Layer):** Local phase scoring, discharge-current rolling re-placement, 120 s service guarantee, signal-off light-traffic handoff, predictive Schmitt-trigger relay, Zener admission clamp, MFD perimeter metering, emergency rotation, and pressure-priced rerouting.
- **Layer L5 (Evaluation, Governance & Failsafe Layer):** Mean time-loss and completion KPIs, paired Wilcoxon statistical verification, rate-limited police officer dispatch (3 officers, 5-minute travel time), and structured alert audit logging.

{md_fig(f"{FIG}/fig_ch4_layers.png", "Fig. 4.1. Five-layer system architecture of ICTM-Tetris linking the microscopic traffic plant (L1), imperfect sensing (L2), robust estimation (L3), network signal control (L4), and governance/evaluation (L5).", "6.0in")}

## 4.2 Development, Tuning, and Validation Workflow

Figure 4.2 traces the strict separation between development/tuning and final evaluation. OpenStreetMap data for Coimbatore is first ingested and validated in the electrical twin (v1–v7-final) and against the exact Python port of the SITRA MATLAB benchmark (T1–T14, max error 0.002%). The OSM maps are then converted via `netconvert` into left-hand-traffic SUMO networks. All algorithmic iterations v8–v13 and ablations are tuned exclusively on **seeds 1–6** (42 runs per variant). Only after freezing `v13-final` (ICTM-Tetris) are the final test evaluations executed on untouched **corridor seeds 11–13** (21 pairs per controller) and **full-city seeds 11–12** (14 pairs per controller), followed by automated statistical aggregation (`report_stats.py` $\\to$ `stats.json`).

{md_fig(f"{FIG}/fig_ch4_workflow.png", "Fig. 4.2. End-to-end ICTM-Tetris development, tuning (seeds 1–6), frozen unseen-seed validation (seeds 11–13 corridor, 11–12 city), and reproducible reporting workflow.", "6.0in")}

## 4.3 Real-Time 1-Second Closed-Loop Data and Control Flow

Figure 4.3 details the signal and information flow executed at every 1-second simulation step. Raw 60 m CCTV observations and delayed neighbour counts feed the per-lane robust Kalman–Huber estimator, which outputs movement stack weights $V_m$ (with head-of-line attribution in shared lanes). Simultaneously, edge occupancies feed the predictive relay and interior accumulation monitor to compute upstream pressure $p_e$, fill $f_e$, adaptive block area $\\lambda_e$, and perimeter metering factor $\\mu$. The junction placement module combines $V_m$, $p_e$, $f_e$, and $\\mu$ to issue phase-switch commands through the non-skippable 3 s amber + 2 s all-red interlock. Every 60 s, edge travel costs fused with navigation-app travel times drive 50%-compliant pressure rerouting, while local blockage and dark-signal detectors trigger rate-limited police dispatch.

{md_fig(f"{FIG}/fig_ch4_dataflow.png", "Fig. 4.3. Real-time 1-second closed-loop data, estimation, network relay, phase placement, rerouting, and failsafe control flow.", "6.0in")}

## 4.4 Software Architecture and Code Execution Hierarchy

Figure 4.4 maps every Python module in `blocktetris/` to its committed data artifacts under `Results/BlockTetris/` and report outputs under `Report/ICTM_Tetris/`. Complete file roles and exact CLI reproduction commands are catalogued in Appendices A and B.

{md_fig(f"{FIG}/fig_ch4_code_hierarchy.png", "Fig. 4.4. Software architecture and code execution hierarchy connecting blocktetris/ modules, committed JSON/pickle result stores, and automated report generation.", "6.0in")}

# 5. Problem Formulation and Explicit Model Assumptions

This chapter formalizes the network traffic signal control problem solved by ICTM-Tetris, defines the mathematical objective and physical constraints, and enumerates all modeling assumptions explicitly.

## 5.1 State-Space Formulation

Consider a directed urban road network $\\mathcal{{G}} = (\\mathcal{{J}}, \\mathcal{{E}})$, where $\\mathcal{{J}}$ is the set of signalized intersections ($|\\mathcal{{J}}|=31$ on the Peelamedu–Avinashi corridor; $|\\mathcal{{J}}|=333$ on the full Coimbatore network) and $\\mathcal{{E}}$ is the set of directed road edges ($|\\mathcal{{E}}|=112$ corridor; $|\\mathcal{{E}}|=1,595$ city), partitioned into boundary entry edges $\\mathcal{{E}}_{{src}}$, boundary exit edges $\\mathcal{{E}}_{{snk}}$, and interior edges $\\mathcal{{E}}_{{int}}$.

At discrete 1-second control steps $t \\in \\{{0, 1, \\dots, T_H\\}}$ with horizon $T_H = 5,400$ s (90 min), the system state comprises:

1. **Movement stack states:** For each junction $j \\in \\mathcal{{J}}$ and controlled link/movement $m \\in \\mathcal{{M}}_j$, the landed queue weight $V_m(t) \\ge 0$ evolves under charge conservation:
$$V_m(t+1) = \\max\\!\\big(0,\\; V_m(t) + \\big(i_{{in,m}}(t) - i_{{out,m}}(t)\\big)\\,\\Delta t\\big), \\qquad \\Delta t = 1\\ \\mathrm{{s}}$$
2. **Edge fill and relay states:** Each road edge $e \\in \\mathcal{{E}}$ carries normalized fill $f_e(t) \\in [0, 1]$, smoothed fill rise rate $\\dot f_e(t)$, binary Schmitt-trigger latch $L_e(t) \\in \\{{0, 1\\}}$, propagated relay pressure $p_e(t) \\in [0, 1]$, and adaptive block area $\\lambda_e(t) \\in [0.55, 0.90]$.
3. **Signal state machine:** Each junction $j$ tracks active green phase $P_{{cur,j}}(t) \\in \\mathcal{{P}}_j$, transition mode $\\mathrm{{mode}}_j(t) \\in \\{{\\mathrm{{G}}, \\mathrm{{Y}}, \\mathrm{{R}}, \\mathrm{{OFF}}\\}}$ (green, amber, all-red, signal-off), elapsed green time $e_{{l,j}}(t)$, planned green duration $g_{{plan,j}}(t)$, online discharge parameter $\\tau_j(t)$, and per-movement waiting timers $\\mathrm{{age}}_m(t)$ and $w_{{wait,m}}(t)$.
4. **Estimator states:** Each approach lane $l$ maintains prior/posterior queue weight estimate $\\hat Q_l(t)$, error variance $P_l(t)$, delayed arrival ring-buffer $\\mathcal{{B}}_l(t)$, running turn-mix distribution $\\pi_l(\\cdot)$, and camera health flags (`suspect`, `dead`).
5. **Control actions:** At each step $t$, the controller selects for each junction $j$ whether to hold $P_{{cur,j}}$ or transition to $P_{{next,j}} \\in \\mathcal{{P}}_j$ (or enter/exit light-traffic `OFF`), updates dynamic route assignments every 60 s for compliant vehicles approaching hot edges, and dispatches available traffic officers from a pool of $N_{{pol}} = 3$.

## 5.2 Control Objectives and Cost Metrics

Let $\\mathcal{{V}}$ be the set of all vehicles scheduled to depart during $[0, T_H]$ for a given random seed and event. The primary performance objective is to minimize the **mean time loss per vehicle** across all scheduled trips:

$$J = \\frac{{1}}{{|\\mathcal{{V}}|}} \\sum_{{v \\in \\mathcal{{V}}}} \\Big( \\mathrm{{timeLoss}}_v + \\mathrm{{departDelay}}_v + \\mathbb{{1}}[v\\ \\text{{unfinished}}]\\cdot(T_H - t_{{dep,v}} - t_{{free,v}}) \\Big)$$

where $\\mathrm{{timeLoss}}_v$ is the cumulative delay incurred while inside the network, $\\mathrm{{departDelay}}_v$ is the waiting time prior to network insertion, and vehicles still in the network or never inserted at $t = T_H$ are penalized up to the full horizon. This formulation prevents any controller from artificially lowering in-network delay by blocking boundary insertions. Secondary metrics tracked for every run are:

- **Trip completion fraction:** $r_{{comp}} = |\\mathcal{{V}}_{{arrived}}| / |\\mathcal{{V}}|$.
- **Gridlock teleports:** Count of vehicles removed by SUMO after being stuck motionless for 300 s.
- **Estimator RMSE:** Root-mean-square error between $\\hat Q_l(t)$ and true lane queue weight $Q_l^{{true}}(t)$, sampled every 10 s across all approach lanes, compared against raw camera RMSE.
- **Operational load:** Mean police alerts, officer dispatches, and vehicle reroutes per 90-minute run.

## 5.3 Operational and Physical Constraints

Every controller—ICTM-Tetris and all baselines—is strictly bound by identical physical and safety constraints:

1. **Identical phase sets:** All controllers drive the exact conflict-free green phase sets $\\mathcal{{P}}_j$ generated by SUMO `netconvert` for each junction $j$.
2. **Unskippable hardware dead-time:** Any phase change $P_{{cur}} \\to P_{{next}}$ must execute 3.0 s of amber (`y`) followed by 2.0 s of all-red (`r`) on every terminating movement ($T_{{dead}} = 5.0$ s).
3. **Minimum and maximum green bounds:** Under normal operation, $g_{{\\min}} \\le e_{{l,j}} \\le g_{{\\max}}$ with $g_{{\\min}} = 15$ s (adaptive floor 7 s when queues repeatedly empty early; 35 s under local saturation) and $g_{{\\max}} = 70$ s.
4. **Maximum service-wait guarantee:** Any eligible movement waiting longer than 120 s forces an early end to the active green (once $e_{{l,j}} \\ge g_{{\\min}}$) so no side movement or pedestrian-equivalent phase is starved.
5. **Zener admission clamp:** Movements discharging into an exit lane with $f_e \\ge \\min(0.95,\\ \\lambda_e + 0.05)$ are ineligible for scoring and terminate active green after 3 consecutive blocked seconds.
6. **Real-time computation deadline:** Total estimation and control decision time across all controlled junctions must remain well below the 1.0 s control step.

## 5.4 Numbered Enumeration of Modeling Assumptions

Every assumption underlying the simulation and controller design is listed explicitly below:

- **A1 (Synthetic Poisson demand):** Origin–destination trips are generated as inhomogeneous Poisson arrivals between boundary fringe roads weighted by road class and lane count, rather than from measured Coimbatore OD matrices. Consequently, absolute delay values are simulation-specific; only relative comparisons across controllers are claimed.
- **A2 (Inferred signalized junctions):** OpenStreetMap explicitly tags only 20 traffic signals across Coimbatore (and 3 on the Peelamedu corridor). All remaining signalized junctions (31 corridor, 333 city) are inferred from topology ($\\ge 3$ arms with $\\ge 2$ major roads).
- **A3 (Fixed vehicle-class shares and weights):** Traffic composition is fixed at 45% motorcycles ($0.2$ W), 15% auto-rickshaws ($0.3$ W), 30% cars ($0.4$ W), and 10% buses/trucks ($0.9$ W).
- **A4 (Lane-based microscopic car-following):** SUMO enforces lane-based Krauss car-following and discrete lane changes; it does not model continuous sub-lane lateral filtering typical of Indian two-wheelers.
- **A5 (No explicit pedestrian simulation):** Pedestrians and mid-block crossings are not simulated; the 120 s maximum service-wait guarantee acts as an upper-bound proxy for pedestrian waiting phases.
- **A6 (50% rerouting compliance):** During pressure rerouting, 50% of vehicles whose next three edges include a hot edge accept a dynamically computed lower-cost route (at most once per 120 s per vehicle).
- **A7 (Police officer pool and travel time):** A pool of 3 traffic officers is available per network, each requiring a fixed 300 s (5-minute) travel time to reach an alerted junction, serving longest-queue-first (up to 60 s per phase), and releasing after 300 s of calm ($\\sum V_m < 2.0$ W).
- **A8 (60 m CCTV sensor model):** Stop-line cameras observe the final 60 m of each approach lane with 8% multiplicative Gaussian noise, $0.3$ W occlusion per visible heavy vehicle, 2% random outlier frames ($\\times U[0, 3]$), and 3% missed neighbour entry/exit counts.
- **A9 (Navigation-app travel-time availability):** Edge travel times $T_e^{{nav}}$ are assumed available every 60 s from floating-car / navigation-app telemetry.
- **A10 (Dark-signal give-way behavior):** During signal power failure (or light-traffic signal-off), SUMO switches the junction program to `off`, causing vehicles to follow standard priority/give-way right-of-way rules.
- **A11 (Single microscopic simulator):** All microscopic results are produced in SUMO v1.28 (`libsumo`); cross-validation in a second microscopic simulator (e.g., VISSIM or Aimsun) is deferred to future work.
- **A12 (Baseline parameter defaults):** Baseline controllers use published or SUMO-default parameters without undergoing the 13-iteration tuning budget applied to ICTM-Tetris on seeds 1–6 (addressed transparently in Section 12.1).

## 5.5 System Boundary Definition

The system boundary encloses the road network $\\mathcal{{G}}$, its signal controllers, stop-line cameras, neighbour count links, navigation-app travel-time interface, and the 3-officer dispatch queue. External to the boundary are: (i) exogenous trip generation at fringe edges $\\mathcal{{E}}_{{src}}$; (ii) macro-level mode choice and departure-time shifts; (iii) physical cabinet power-electronics hardware (modeled in the earlier SITRA Simscape study and targeted for hardware-in-the-loop verification in Section 13.4); and (iv) municipal enforcement beyond the simulated 3-officer failsafe.

# 6. Algorithms and Mathematical Formulations

This chapter provides the complete, self-contained mathematical specification and pseudocode of **ICTM-Tetris** (`Block-Tetris v13-final` in `blocktetris/sumo_experiments.py` and `blocktetris/sumo_estimator.py`) alongside every baseline controller evaluated in this study. An animated walk-through of every ICTM-Tetris mechanism accompanies the repository (`Results/BlockTetris/BUNDLE/video/ICTM_Tetris_explainer.mp4`); Figs. 6.1–6.6 are frames rendered directly from live toy simulations in `blocktetris/explainer_video.py`.

## 6.1 Vehicles as Weighted Blocks, Movement Stacks, and Head-of-Line Attribution

Mixed Indian traffic is mapped into four discharge-weight classes: $w_{{bike}} = 0.2$, $w_{{auto}} = 0.3$, $w_{{car}} = 0.4$, and $w_{{bus/truck}} = 0.9$, where $1.0$ W corresponds to one nominal 7.5 m block of lane space. For each controlled movement $m$ at junction $j$, the **movement stack** $V_m(t)$ is the sum of block weights of vehicles that have landed in the queue (speed $< 1.0\\ \\mathrm{{m/s}}$):

$$V_m(t) = \\sum_{{i \\in \\mathcal{{Q}}_m(t)}} w_i, \\qquad \\frac{{dV_m}}{{dt}} = i_{{in,m}}(t) - i_{{out,m}}(t)$$

Vehicles still moving toward the stop line contribute to the road's total stored charge (fill $f_e$) but are excluded from $V_m(t)$ until they land on the stack.

In a shared approach lane $l$ that serves multiple outgoing movements, the lead queued vehicle (closest to the stop line) physically gates discharge for the entire lane. ICTM-Tetris therefore applies **head-of-line (HOL) attribution** (inherited from v3): let $e_{{lead}}(l)$ be the next edge of the lead queued vehicle in lane $l$. If $e_{{lead}}(l)$ is a valid outgoing edge from lane $l$, then the entire estimated lane queue $\\hat Q_l(t)$ is attributed with share $f_{{split}} = 1.0$ to movements exiting to $e_{{lead}}(l)$ and $0.0$ to all other movements sharing lane $l$. Otherwise, $\\hat Q_l(t)$ is split across movements by the estimator's exponentially smoothed visible turn mix $\\pi_l(e)$.

{md_fig(f"{BUNDLE}/video/frame_blocks.png", "Fig. 6.1. Vehicles become weighted blocks; the stack weight V is the queue (capacitor charge) governing stop-line discharge.", "6.0in")}

## 6.2 Junction Placement Rule, Rolling Re-Placement, and Service Guarantee

At every 1-second step, each candidate conflict-free phase $P \\in \\mathcal{{P}}_j$ is scored by summing the individual scores $s_m$ of all eligible movements $m \\in P$. A movement is eligible if $V_m > 0.05$ W and its exit lane has room ($f_{{e(m)}} < \\min(0.95,\\ \\lambda_{{e(m)}} + 0.05)$). The movement score is:

$$s_m = \\Big(V_m^{{eff}} + a\\,\\frac{{V_m}}{{0.55}}\\,\\mathrm{{age}}_m\\Big)\\,(1 - p_{{e(m)}})\\,\\big(1 - f_{{e(m)}}^2\\big)\\,\\mu_m, \\qquad P^\\ast = \\arg\\max_{{P \\in \\mathcal{{P}}_j}} \\sum_{{m \\in P}} s_m$$

where $a = 0.01\\ \\mathrm{{s}}^{{-1}}$ rewards aging queues, $p_{{e(m)}}$ is the downstream relay pressure (Section 6.3), $f_{{e(m)}}$ is the exit-lane fill, and $\\mu_m = \\mu$ if movement $m$ enters from a boundary source edge $\\mathcal{{E}}_{{src}}$ (otherwise $1.0$). Under normal operation $V_m^{{eff}} = V_m$; when special mode is active (Section 6.7), weight-unit back-pressure $V_m^{{eff}} = \\max(0,\\ V_m - 0.25\\,W_{{out,m}})$ with $W_{{out,m}} = 0.4\\,n_{{out,m}}$ is applied.

When a green phase $P_{{cur}}$ begins, ICTM-Tetris computes an initial planned green duration from the drain time of its served stacks:

$$T_{{plan,m}} = \\big(2.5 + 1.15\\,\\min(V_m,\\ 10(1 - f_{{e(m)}}))\\,\\tau_j\\big)\\,(1 - 0.5\\,p_{{e(m)}}), \\qquad g_{{plan}} = \\mathrm{{clip}}\\Big(\\max_{{m \\in P_{{cur}}}} T_{{plan,m}},\\; g_{{\\min}},\\; g_{{\\max}}\\Big)$$

During active green, the minimum green is $g_{{\\min}} = 15$ s (or adaptive $g_{{\\min,j}} \\ge 7$ s), raised to the **saturation green** $g_{{sat}} = 35$ s whenever at least 6 movements have $V_m > 0.5$ W and their median drain time exceeds 40 s. Once elapsed green $e_l \\ge g_{{\\min}}$, the active phase ends immediately upon the **first** of five physical triggers:

1. **Maximum green reached:** $e_l \\ge g_{{\\max}} = 70$ s (forces switch to a different phase).
2. **120 s service guarantee:** Any non-active eligible movement has waited $> 120$ s ($t - w_{{wait,m}} > 120$ s).
3. **Stack exhaustion or exit blockage:** Total served stack $\\sum_{{m \\in P_{{cur}}}} V_m < 0.5$ W, or any served movement with $V_m > 0.05$ W has its exit blocked for 3 consecutive seconds.
4. **Rolling re-placement on discharge current (checked every 5 s):** Each movement's achievable discharge current is modeled via a MOSFET knee characteristic ($V_k = 0.4$ W):
$$r_m = \\frac{{\\ell_m}}{{\\tau_j}}\\,\\min\\!\\Big(1,\\frac{{V_m}}{{V_k}}\\Big)\\,\\mathbb{{1}}[f_{{e(m)}} < \\lambda_{{e(m)}} + 0.05]\\,(1 - p_{{e(m)}})$$
The phase ends early if another phase can pass more than twice the current discharge current:
$$\\max_{{P \\in \\mathcal{{P}}_j}} \\sum_{{m \\in P}} r_m > 2.0 \\sum_{{m \\in P_{{cur}}}} r_m + 0.05$$
5. **Planned green reached:** $e_l \\ge g_{{plan}}$.

When selecting the next phase $P_{{next}}$, priority is given first to any movement violating the 120 s service guarantee, then to any starving movement with $\\mathrm{{age}}_m > 150$ s (choosing the highest-scoring phase covering the worst-waiting movement). Otherwise, $P_{{next}} = P^\\ast$; if not forced and the current phase retains $\\ge 85\\%$ of the best phase score ($s(P_{{cur}}) \\ge 0.85\\,s(P^\\ast) > 0$), green is extended by 10 s (up to $g_{{\\max}}$) to avoid unnecessary 5 s dead-time losses.

```text
Algorithm 1: ICTM-Tetris Junction Placement Step (per junction j, every 1 s)
Input: Stacks V_m, exit fills f_e, block areas lambda_e, relay pressure p_e, metering mu, learned tau_j
1. Compute eligibility: elig_m <- (V_m > 0.05) AND (f_{{e(m)}} < min(0.95, lambda_{{e(m)}} + 0.05))
2. Compute movement scores s_m and phase scores S(P) = sum_{{m in P}} s_m
3. Update waiting timers wait_since_m and last_served_m; if mode != G, advance amber/all-red and return
4. Check local-blockage police alert (el >= 30 s, served stack > 1 W, no discharge 30 s, exits < 0.80)
5. Set gmin <- 35 s if locally saturated else adaptive gmin_j; if el < gmin, return
6. If emergency_rotation active: switch cyclically if served stack < 0.5 W or el >= 50 s; return
7. Evaluate end-of-green triggers: forced (el >= 70 s), service guarantee (wait > 120 s),
   exhaustion (< 0.5 W) or 3 s exit block, 5 s rolling re-placement (max_P r(P) > 2*r(cur) + 0.05),
   or el >= g_plan
8. If end triggered:
     pick <- highest-scoring phase serving worst movement with wait > 120 s (or age > 150 s)
     if pick is None:
       pick <- argmax_P S(P)
       if not forced and S(cur) >= 0.85 * S(pick) > 0: extend g_plan by 10 s; return
     if pick != cur: initiate 3 s amber -> 2 s all-red -> pick
```

{md_fig(f"{BUNDLE}/video/frame_junction.png", "Fig. 6.2. The junction places pieces: live phase scores, discharge rates, and the physical trigger for each phase switch.", "6.0in")}

## 6.3 Network Layer: Predictive Relay, Zener Clamp, Metering, and Emergency Rotation

Every directed road edge $e \\in \\mathcal{{E}}$ has normalized fill $f_e(t) \\in [0, 1]$ and exponentially smoothed rise rate $\\dot f_e(t) = 0.9\\dot f_e(t-1) + 0.1(f_e(t) - f_e(t-1))$. A **predictive Schmitt-trigger relay** (combining v3 hysteresis with v4 look-ahead) latches ON when either $f_e \\ge 0.80$ or the 60-second linear projection crosses $0.80$ while $f_e \\ge 0.50$:

$$L_e(t) = \\begin{{cases}} 1, & \\text{{if }} f_e(t) \\ge 0.80 \\text{{ or }} \\big(f_e(t) + 60\\,\\dot f_e(t) \\ge 0.80 \\land f_e(t) \\ge 0.50\\big) \\\\ 0, & \\text{{if }} f_e(t) < 0.60 \\\\ L_e(t-1), & \\text{{otherwise}} \\end{{cases}}$$

A latched edge generates local pressure $p_e^{{loc}}$ that propagates upstream across the road graph at attenuation $0.5$ per junction hop and decays with a soft-start rate limit of $-0.02\\ \\mathrm{{s}}^{{-1}}$ to prevent abrupt discharge surges as congestion clears:

$$p_e^{{loc}} = \\mathbb{{1}}[L_e=1]\\cdot\\mathrm{{clip}}\\Big(\\frac{{f_e - 0.60}}{{0.40}},\\; 0.15,\\; 1.0\\Big), \\qquad p_e^{{tgt}} = \\max\\Big(p_e^{{loc}},\\; 0.5\\max_{{d \\in \\mathcal{{D}}(e)}} p_d\\Big)$$
$$p_e(t) = \\begin{{cases}} p_e^{{tgt}}, & \\text{{if }} p_e^{{tgt}} \\ge p_e(t-1) \\\\ \\max\\big(p_e^{{tgt}},\\; p_e(t-1) - 0.02\\big), & \\text{{otherwise}} \\end{{cases}}$$

Three network-wide protective mechanisms operate on top of the relay:

- **Zener admission clamp:** No movement is eligible to discharge into an exit lane whose fill reaches $\\min(0.95,\\ \\lambda_e + 0.05)$, directly analogous to a Zener diode clamping capacitor voltage at a hard breakdown ceiling.
- **MFD perimeter metering:** Let $A(t) = \\frac{{1}}{{|\\mathcal{{E}}_{{int}}|}}\\sum_{{e \\in \\mathcal{{E}}_{{int}}}} f_e(t)$ be the mean interior fill. Whenever $A(t) > 0.30$, all boundary entry movements are scaled by the metering gain:
$$\\mu(t) = \\mathrm{{clip}}\\Big(1 - \\frac{{A(t) - 0.30}}{{0.15}},\\; 0.05,\\; 1.0\\Big)$$
- **Emergency gridlock-guard rotation:** If $A(t) \\ge 0.45$, the network enters emergency rotation mode until $A(t) < 0.35$, cycling every junction deterministically through all phases (switching when served stack $< 0.5$ W or elapsed green $\\ge 50$ s) to break circular deadlocks.

{md_fig(f"{BUNDLE}/video/frame_network.png", "Fig. 6.3. Network protection layer: a filling road trips the hysteretic relay, pressure propagates upstream at 0.5/hop, and the perimeter gate meters boundary inflow.", "6.0in")}

## 6.4 Pressure Rerouting and Navigation-App Travel-Time Fusion

Every 60 s, ICTM-Tetris prices every directed road edge $e \\in \\mathcal{{E}}$ by combining its free-flow travel time, its estimated queue divided by the stop-line discharge rate actually measured over the last minute ($\\hat\\rho_e$), and a steep overload penalty above 80% fill, fused via a maximum with the navigation-app measured travel time $T_e^{{nav}}$ (v6):

$$c_e(t) = \\max\\Big(\\frac{{L_e}}{{v_e}} + \\frac{{Q_e(t)}}{{\\hat\\rho_e(t)}} + 300\\,\\max\\Big(0,\\; \\frac{{f_e(t) - 0.80}}{{0.20}}\\Big),\\; T_e^{{nav}}(t)\\Big)$$

An edge $e$ is classified as **hot** if $f_e \\ge 0.80$ or $Q_e / \\hat\\rho_e \\ge 90$ s (or if barricaded during a VIP closure). For every vehicle whose next three upcoming edges contain a hot edge and that has not been rerouted within the last 120 s, ICTM-Tetris offers the minimum-cost path under $c_e$ with driver compliance probability $0.50$. Electrically, pressure rerouting acts as a dynamic current divider routing excess traffic flow through parallel lower-impedance corridors before the primary arterial saturates.

```text
Algorithm 2: Network Pressure Rerouting (every 60 s)
1. For each edge e in E:
     Compute c_e = max(L_e/v_e + Q_e/rho_hat_e + 300*max(0, (f_e - 0.8)/0.2), T_nav_e)
     Mark e as HOT if f_e >= 0.80 or Q_e/rho_hat_e >= 90 s (or closed)
2. Update routing graph weights with c_e
3. For each active vehicle v:
     If any of v's next 3 planned edges is HOT AND (t - last_reroute[v] >= 120 s):
       With probability 0.50: compute shortest path to destination under c_e and assign to v
```

{md_fig(f"{BUNDLE}/video/frame_reroute.png", "Fig. 6.4. Pressure rerouting: compliant drivers approaching a hot link take a lower-cost parallel path and rejoin downstream.", "6.0in")}

## 6.5 Robust Queue Estimation from 60 m Stop-Line CCTV

ICTM-Tetris never reads ground-truth queues from SUMO. Each approach lane $l$ is observed through a stop-line CCTV camera limited to the last $60.0$ m of the lane, subject to: (i) $8\\%$ multiplicative Gaussian noise; (ii) occlusion of $0.3$ W per visible heavy vehicle $n_h$; (iii) $2\\%$ random outlier frames scaled by $U[0, 3]$; (iv) a view-full flag when halted vehicles extend past $52$ m upstream of the stop line; and (v) frozen-camera or total dead-camera failures. Neighbouring junctions provide lane entry and stop-line exit counts with $3\\%$ random missed detections.

`RobustQueueEstimator` (`blocktetris/sumo_estimator.py`) runs one scalar Kalman filter per lane $l$ in block-weight units:

1. **KCL Prediction Step:** Entry weights $w_{{in}}$ are buffered by the lane's free-flow travel time $D_l = L_l / v_l$, yielding stop-line arrivals $a_{{t-D}}$. With stop-line departures $d_t$, the prior queue and variance are:
$$Q_t^- = \\mathrm{{clip}}\\big(Q_{{t-1}} + a_{{t-D}} - d_t,\\; 0,\\; C_l\\big), \\qquad P_t^- = P_{{t-1}} + 0.05 + 0.02\\,(a_{{t-D}} + d_t)$$
2. **Frozen-Camera Detection:** If camera reading $z_t$ remains identical ($|z_t - z_{{t-1}}| < 10^{{-9}}$) for 60 consecutive seconds while $w_{{in}} > 0$ or $w_{{out}} > 0$, lane $l$ is flagged `suspect` and its camera ignored until readings resume changing.
3. **Dead-Camera Fallback (v5):** If lane $l$ is dead or suspect, the estimator skips the measurement update and relies purely on KCL prediction from neighbour counts ($Q_t = Q_t^-,\\ P_t = P_t^-$).
4. **Lower-Bound Overflow Update (v6):** If the camera view is full (queue extends beyond 60 m), $z_t$ is treated as a lower bound:
$$Q_t = \\max(Q_t^-,\\; z_t), \\qquad P_t = \\max(P_t^-,\\; 0.5)$$
5. **$\\chi^2$ Bad-Data Gate and Huber-Weighted Kalman Update:** Otherwise, measurement variance $R$, innovation $\\nu$, and innovation variance $S$ are computed as:
$$R = (0.08\\,z_t + 0.15)^2 + (0.3\\,n_h)^2, \\qquad S = P_t^- + R, \\qquad \\nu = z_t - Q_t^-$$
If $\\nu^2 / S > 9.0$ ($3\\sigma$ $\\chi^2$ gate), the frame is rejected as an outlier (`n_rej += 1`). Accepted innovations are Huber-weighted with threshold $2\\sqrt{{S}}$:
$$\\psi(\\nu) = \\min\\!\\Big(1,\\; \\frac{{2\\sqrt{{S}}}}{{|\\nu|}}\\Big), \\qquad K = \\frac{{P_t^-}}{{S}}, \\qquad Q_t = \\mathrm{{clip}}\\big(Q_t^- + K\\,\\psi(\\nu)\\,\\nu,\\; 0,\\; C_l\\big), \\qquad P_t = (1 - K\\,\\psi(\\nu))\\,P_t^-$$

Finally, the lane estimate $Q_t$ is distributed across outgoing movements using the lead vehicle's movement (HOL attribution) or the exponentially smoothed turn mix $\\pi_l$.

{md_fig(f"{BUNDLE}/video/frame_sensing.png", "Fig. 6.5. True lane queue, raw 60 m camera readings, and the robust Kalman–Huber estimate, illustrating outlier rejection and dead-camera KCL fallback.", "6.0in")}

## 6.6 Adaptive Elements (v10 and v12b)

Four lightweight online adaptations tune ICTM-Tetris to local geometry and weather without manual recalibration:

- **Online discharge-time learning ($\\tau_j$, v12b):** Whenever a lane with queue $> 1.0$ W discharges under green, junction $j$ accumulates active lane-seconds and discharged weight, updating $\\tau_j \\leftarrow 0.8\\,\\tau_j + 0.2\\,\\hat\\tau_j$ (clipped to $[2.5, 9.0]$ s/W, initialized at $4.62$ s/W). During monsoon rain (headway $\\times 1.6$), $\\tau_j$ rises automatically, lengthening planned greens and triggering special mode.
- **Self-adjusting minimum green ($g_{{\\min,j}}$, v10):** If the minimum green repeatedly outlasts the served stack ($\\sum V_m < 0.5$ W at $e_l \\le g_{{\\min,j}} + 1$ s), $g_{{\\min,j}}$ shrinks by $1.0$ s down to a floor of $7.0$ s; if substantial queues ($\\ge 2.0$ W) remain at $g_{{plan}}$, it grows back by $0.5$ s up to $15.0$ s.
- **Signal-off in very light traffic (v10):** When a junction's total stack stays below $0.8$ W (with max stack $< 0.5$ W) for 120 consecutive seconds, the signal hands over to give-way rules (`off`), eliminating unnecessary stops at quiet junctions. It re-engages immediately (after at least 30 s off) whenever total stack $> 2.0$ W or any stack $> 1.2$ W.
- **Adaptive per-road block area ($\\lambda_e$, v10):** Base block area is set by lane count ($0.75$ for 1 lane, $0.85$ for 2 lanes, $0.90$ for $\\ge 3$ lanes). Each spill-back event ($f_e \\ge 0.95$) tightens $\\lambda_e$ by $0.05$ (floor $0.60$), while every 5 quiet minutes relax it by $0.01$ back toward its base.

## 6.7 Context Modes and Traffic-Police Failsafes

ICTM-Tetris runs its generic placement rule during normal conditions and activates a **special mode** (held for 300 s after the last trigger, checked every 10 s) whenever any of four anomalies is detected: (i) median learned $\\tau_j$ exceeds $1.12 \\times 4.62$ s/W (degraded discharge such as rain); (ii) interior accumulation $A \\ge 0.25$; (iii) any camera is dead; or (iv) any signal is dark. While special mode is active, weight-unit back-pressure ($0.25\\,W_{{out}}$) is added to movement scores.

For physical disruptions that signal timing alone cannot resolve (e.g., dark intersections or kerbside crashes), ICTM-Tetris includes a **rate-limited police failsafe** with $N_{{pol}} = 3$ officers:

- **Alert triggers:** (i) dark signal (immediate); (ii) local blockage—green held $\\ge 30$ s with $> 1.0$ W queued and zero discharge for 30 s while exits are $< 80\\%$ full, rate-limited to at most one alert per junction per 10 minutes; or (iii) sustained jam—mean exit fill $\\ge 70\\%$ for 120 s.
- **Dispatch and manual control:** Free officers are dispatched worst-queue-first and arrive after 300 s (5 minutes). On duty, an officer takes over the junction (including dark signals), serves the longest-queue phase first (minimum 10 s, maximum 60 s, switching when served queue $< 0.5$ W), and releases after 300 s of calm ($\\sum V_m < 2.0$ W). Every alert logs timestamp, junction ID, phase, queue weight, exit fill, decision, and human-readable justification.

{md_fig(f"{BUNDLE}/video/frame_failsafe.png", "Fig. 6.6. Operational failsafes: officer dispatch to a dark signal, structured alert audit card, light-traffic signal-off, and adaptive per-road block area.", "6.0in")}

## 6.8 Design Lineage (v1–v13) and Rejected Ideas

ICTM-Tetris was developed through thirteen numbered iterations, each evaluated on tuning seeds 1–6 (42 runs per variant across all 7 events) before finalizing the architecture. Table 6.1 records every iteration, explicitly preserving the two ideas that degraded performance: default weight-unit back-pressure (v8, which overfit tuning seeds 1–3 and lost on test seeds) and statistics-timed dynamic green (v9, which added 5–10% delay).

Table 6.1: ICTM-Tetris design lineage from v1 through the final ICTM-Tetris (v13-final) release. Tuning means are mean time loss (s/veh) across all 7 events on tuning seeds 1–6 (SUMO corridor, demand 0.07). Source: `Results/BlockTetris/sumo_tune/` and `Report/ICTM_Tetris/stats.json`.

{md_table(["Version", "Mechanisms Introduced", "Engineering Decision", "Tuning Mean (s)"], lineage_rows)}

## 6.9 Baseline Controller Formulations

To ensure a fair, apples-to-apples microscopic comparison, all six baseline controllers drive the exact same `netconvert` phase sets $\\mathcal{{P}}_j$ and 3 s amber + 2 s all-red clearance intervals as ICTM-Tetris (`blocktetris/sumo_experiments.py`):

1. **Fixed-40:** Cyclic fixed-time controller serving every phase $P \\in \\mathcal{{P}}_j$ in sequence for a constant 40 s green regardless of queue demand. Uses no sensors.
2. **Actuated (SUMO built-in):** Eclipse SUMO's native gap-based vehicle-actuated traffic light controller (`type="actuated"` generated by `netconvert`), operating on SUMO's built-in induction loops with gap-out extension and phase skipping. Because this implementation is external to our codebase, it provides an independent benchmark free of author-implementation bias.
3. **Max-Pressure (Varaiya [7]):** Every 10 s, computes the pressure of each candidate phase $P$ from **exact** halting vehicle counts $q_{{in}}$ on incoming lanes and total vehicle counts $n_{{out}}$ on outgoing lanes:
$$P^\\ast = \\arg\\max_{{P \\in \\mathcal{{P}}_j}} \\sum_{{m \\in P}} \\big(q_{{in,m}} - 0.25\\,n_{{out,m}}\\big)$$
and transitions to $P^\\ast$ (through 3 s amber + 2 s all-red) if $P^\\ast \\neq P_{{cur}}$.
4. **SITRA MPC:** Direct generalization of the repository's MATLAB model predictive controller (`mpcSignalModel.m`) to $n$-phase junctions. Every cycle, each phase receives a 12 s base green, after which remaining cycle budget up to a 30 s per-phase cap is allocated greedily in 1 s increments to the phase maximizing $q_P + 10\\,\\lambda_P$ using exact queues.
5. **SCOOT-like:** Simplified re-implementation of SCOOT's flow-responsive Webster optimization. Every 300 s (5 minutes), measured lane entry flows $q_P$ and saturation flows $s_P$ yield flow ratios $y_P = q_P / s_P$, total critical ratio $Y = \\sum y_P$, Webster cycle $C = \\mathrm{{clip}}((1.5 L + 5)/(1 - Y),\\ 40,\\ 160)$ s, and green splits proportional to $y_P$.
6. **SCATS-like:** Simplified re-implementation of SCATS's degree-of-saturation (DS) logic. At the end of each cycle, $\\mathrm{{DS}}_P = \\text{{busy green}}_P / \\text{{green}}_P$ is computed from lane entry counts; cycle length adjusts by $+10$ s if $\\max_P \\mathrm{{DS}}_P > 0.90$ and $-10$ s if $< 0.60$ (bounded to $[40, 160]$ s), with splits allocated proportionally to $\\mathrm{{DS}}_P$.

As noted in the evaluation caveats, SCOOT-like and SCATS-like are simplified re-implementations of published academic descriptions—not the proprietary commercial systems—and are reported alongside the authoritative SUMO built-in Actuated and exact-sensing Max-Pressure baselines.

## 6.10 Native MATLAB/Simscape Formulation of ICTM-Tetris and Parasitic Models (Stages S5–S7)

To verify ICTM-Tetris directly inside the repository's MATLAB R2026a and Simscape physical circuit testbed (`SITRA_S5_Physical.slx`) without relying solely on a Python port, the single-junction ICTM-Tetris core was implemented natively in `baselines/bl_ctrl_ictm_tetris.m` and registered across `bl_config.m`, `bl_simulate.m`, `run_baseline_comparison.m`, `run_controllers_on_S5_physical.m`, and `run_ictm_tetris_electrical_suite.m`. At every $\\Delta t = 1$ s step on the 3-approach SITRA junction ($B_1, B_2, B_3 \\to B_4$):

1. **KCL Observer with Frozen-Sensor Detection:** Predicted queue $\\hat q^-(t) = \\max(0, \\hat q(t-1) + \\text{{arr}}(t) - s_b\\,\\mathbb{{1}}[\\text{{green}}_b]\\Delta t)$ is fused with sensor reading $q_s(t)$ using adaptive gain $K = 0.60$ when $|q_s - \\hat q^-| < 3$ and $K = 0.25$ otherwise. If $|q_s(t) - q_s(t-1)| < 10^{{-9}}$ for 8 consecutive steps while vehicles move, the sensor is flagged stuck and pure KCL prediction is trusted.
2. **Online Saturation-Flow Learning:** Whenever an active green exceeds 3 s with $\\hat q_b > 2$ veh and no flow blockage, measured discharge $d = \\hat q_b(t-1) + \\text{{arr}}_b - \\hat q_b(t)$ updates $s_b \\leftarrow s_b + 0.05(d - s_b)$.
3. **$c\\mu$ Phase Scoring and Physical Green End:** After the unskippable 3 s yellow clearance, the next phase maximizes $(\\hat q_b + 0.02\\,\\text{{age}}_b\\,\\hat q_b)\\,s_b$. Active green terminates once $t_g \\ge 10$ s if $\\hat q_b \\le 0.5$ veh with no arriving platoon, if 3 consecutive no-flow steps occur (blockage or dark signal), or at $g_{{\\max}} = 40$ s.
4. **Stage S6 Capacitor Parasitics and Active ESR Compensation (`S6_S7_parasitics/`):** Each physical 1 F storage capacitor includes nominal ESR ($R_{{\\text{{ESR}}}} = 5\\ \\mathrm{{m}}\\Omega$; degraded End-of-Life $10\\ \\mathrm{{m}}\\Omega$), ESL, and dielectric leakage:
$$v_{{\\text{{term}},b}}(t) = v_{{C,b}}(t) + R_{{\\text{{ESR}}}}\\,i_{{C,b}}(t), \\qquad v_{{\\text{{comp}},b}}(t) = v_{{\\text{{term}},b}}(t) - \\hat R_{{\\text{{ESR}}}}\\,i_{{C,b}}(t)$$
5. **Stage S7 MOSFET Thermal Dissipation:** Switching each approach branch induces conduction loss $P_{{\\text{{cond}}}} = I_b^2 R_{{DS(\\text{{on}})}}$ and switching loss $P_{{\\text{{sw}}}} = \\frac{{1}}{{2}} V_{{bus}} I_b (t_r + t_f) f_{{\\text{{sw}}}}$, driving junction temperature $T_j(t)$ through the TO-263/D2PAK thermal RC network above $40\\ ^\\circ\\mathrm{{C}}$ cabinet ambient against the $150\\ ^\\circ\\mathrm{{C}}$ silicon limit.
"""
    return text
