---
title: "ICTM-Tetris: Power-Electronic Circuit Modeling, Native MATLAB/Simscape Physical Verification, and SUMO Network Signal Control on the Coimbatore Road Network"
author:
  - "Sai [Author Name Placeholder]"
  - "Co-Author [Name Placeholder]"
date: "December 2026"
---

# Front Matter

## Highlights

- **Native MATLAB/Simscape Physical Circuit Verification:** Implemented natively in MATLAB R2026a (`baselines/bl_ctrl_ictm_tetris.m`) and executed across 40 physical Simscape circuit simulations (`SITRA_S5_Physical.slx`, 5 controllers $\times$ 8 scenarios), ICTM-Tetris tracks discrete queue references within **1.50–8.00 $\mu$V** ($<1$ mV), maintains Kirchhoff conservation residuals $\le 2.22\times 10^{-15}$ A with zero shoot-through gate violations, and achieves the lowest average delay in **13 of 14** MATLAB benchmark scenarios (T1–T14)—clearing physical Platoon B2 in **135 s** (vs 181 s Actuated, 232 s Max-Pressure) and Signal Stuck Off B3 in **59 s** (vs 159 s Actuated).
- **SUMO Peelamedu–Avinashi Corridor (31 Signals, Unseen Test Seeds 11–13):** ICTM-Tetris reduces mean vehicle time loss by **13.1%** vs Max-Pressure (423 s vs 487 s, 19/21, p < 0.001) and **15.7%** vs SUMO Actuated (502 s, 19/21, p < 0.001) at peak demand (0.07), and by **10.8%** / **10.6%** (21/21 wins, p < 0.001) under oversaturation (0.10).
- **Core Gain Without Police Intervention:** With officer dispatch disabled, ICTM-Tetris retains a **7.2%** (0.07, p = 0.002) and **8.3%** (0.10, p < 0.001) reduction relative to Max-Pressure.
- **Full Coimbatore City Network (333 Signals, Unseen Seeds 11–12):** ICTM-Tetris records the lowest delay in all **7 of 7** real-time disruption events (283 s vs 417 s for Actuated, **-32%**, 14/14, p < 0.001) while avoiding Max-Pressure's city-wide gridlock.
- **Fault-Tolerant 60 m CCTV Estimation & Stage S6/S7 Hardware Realism:** The robust per-lane Kalman–Huber estimator cuts oversaturated 60 m camera RMSE from **12.5 W** to **7.4 W** (rejecting 9008 outliers/run), while MATLAB Stage S6/S7 parasitic testing confirms active ESR compensation and safe MOSFET junction temperatures ($T_j \ll 150\ ^\circ\mathrm{C}$) under ICTM-Tetris switching.

## Graphical Abstract

![Fig. 0. Graphical Abstract: ICTM-Tetris circuit-inspired network traffic signal control — weighted vehicle blocks, capacitor-like movement stacks, hysteretic spill-back relay propagation, and perimeter metering.](Results/BlockTetris/BUNDLE/video/frame_network.png){width=6.0in}

## Nomenclature

Table 0.1: Nomenclature of symbols, variables, and parameters used throughout this report. Source: `blocktetris/sumo_experiments.py`, `blocktetris/sumo_estimator.py`, and `Results/BlockTetris/BUNDLE/THEORY.md`.

| Symbol | Physical / Algorithmic Definition | Units |
|---|---|---|
| $V_m(t)$ | Weighted stack (queued block charge) on movement $m$ at time $t$ | W (block-weight units) |
| $w_i$ | Discharge weight of vehicle $i$ (bike 0.2, auto 0.3, car 0.4, bus/truck 0.9) | W |
| $i_{in,m}, i_{out,m}$ | Queue inflow and discharge current on movement $m$ | W/s |
| $s_m$ | Placement score of movement $m$ in candidate phase $P$ | W |
| $r_m$ | Achievable discharge current of movement $m$ | W/s |
| $\ell_m$ | Number of lanes serving movement $m$ | lanes |
| $\tau_j$ | Online-learned discharge time per weight unit at junction $j$ (clipped to $[2.5, 9.0]$ s) | s/W |
| $V_k$ | Discharge knee threshold ($0.4$ W) below which discharge is linear | W |
| $a$ | Waiting-age reward coefficient ($0.01\ \mathrm{s}^{-1}$) | $\mathrm{s}^{-1}$ |
| $\mathrm{age}_m$ | Elapsed time since movement $m$ was last served while queued | s |
| $f_e(t)$ | Normalized fill (occupancy) of road/edge $e$, $f_e \in [0, 1]$ | dimensionless |
| $p_e(t), p_e^{loc}$ | Propagated and local relay back-pressure on road $e$ | dimensionless |
| $\lambda_e$ | Adaptive per-road block area (fill limit at which exit $e$ counts as full) | dimensionless |
| $A(t)$ | Mean interior network fill across all internal roads | dimensionless |
| $\mu(t)$ | Boundary perimeter metering factor ($\in [0.05, 1.0]$) | dimensionless |
| $c_e(t)$ | Dynamic rerouting cost of road $e$ updated every 60 s | s |
| $L_e, v_e$ | Length and free-flow speed of road $e$ | m, m/s |
| $Q_e, \hat\rho_e$ | Estimated queue weight and measured stop-line discharge rate on road $e$ | W, W/s |
| $T_e^{nav}$ | Navigation-app style measured travel time on road $e$ | s |
| $Q_t^-, Q_t$ | Prior and posterior Kalman lane-queue estimate at step $t$ | W |
| $P^-, P$ | Prior and posterior estimation error variance | $\mathrm{W}^2$ |
| $z_t, n_h$ | Raw 60 m CCTV queue observation and count of visible heavy vehicles | W, vehicles |
| $R, S, \nu$ | Measurement variance, innovation variance ($P^- + R$), and innovation ($z_t - Q_t^-$) | $\mathrm{W}^2, \mathrm{W}^2, \mathrm{W}$ |
| $D$ | Free-flow travel delay along a lane ($L/v$) | s |
| $C$ | Storage capacity of a lane or road in block-weight units | W |
| $\lambda(t), \lambda_0$ | Time-varying Poisson arrival intensity and base demand scale | veh/(s·lane) |
| $g_{\min}, g_{sat}, g_{\max}$ | Minimum green (15 s, adaptive floor 7 s), saturation green (35 s), maximum green (70 s) | s |
| $v_{C,b}(t), C_{eq}$ | Simscape physical capacitor voltage on branch $b$ ($1\ \mathrm{V} \equiv 1\ \mathrm{veh}$) and equivalent capacitance ($1\ \mathrm{F}$) | V, F |
| $R_{\text{ESR}}, \Delta V_{\text{ESR}}$ | Capacitor equivalent series resistance (5 m$\Omega$ nominal, 10 m$\Omega$ EoL) and ESR voltage drop | $\Omega$, mV |
| $P_{\text{cond}}, P_{\text{sw}}, T_j$ | MOSFET conduction power loss, switching power loss, and junction temperature ($T_{j,\max}=150\ ^\circ\mathrm{C}$) | W, W, $^\circ\mathrm{C}$ |
| $t_{\text{clear}}, \text{ExcessVehS}$ | Non-circular twin-run congestion clearance time and integrated excess vehicle-seconds | s, veh·s |

# 1. Abstract

Urban traffic congestion in rapidly growing Indian cities is characterized by heterogeneous vehicle mixes (dominated by two-wheelers and auto-rickshaws), closely spaced intersections prone to spill-back gridlock, frequent non-recurrent disruptions, and imperfect roadside sensing. Single-junction controllers—whether fixed-time, vehicle-actuated, or local model predictive control (MPC)—cannot prevent upstream spill-back when downstream links saturate, whereas classical Max-Pressure scheduling assumes infinite link storage and can lock up under finite-capacity city grids. This technical report presents the complete mathematical specification, electrical-circuit interpretation, iterative engineering lineage, and microscopic validation of **ICTM-Tetris** (*Intra-City Traffic Management with a Tetris core*), a fully interpretable, rule-based network traffic signal controller.

In ICTM-Tetris, every vehicle is represented as a weighted block according to its discharge footprint (motorcycle 0.2 W, auto-rickshaw 0.3 W, passenger car 0.4 W, bus or truck 0.9 W), and each movement's queue is treated as a capacitor-like stack governed by Kirchhoff's current law (KCL). At every 1-second control step, each junction selects the conflict-free phase ("piece") maximizing a back-pressure- and age-weighted stack score, holds green until discharge current collapses or another phase can pass more than twice the active discharge current (rolling re-placement), and enforces a 120 s service guarantee alongside non-skippable 3 s amber and 2 s all-red hardware dead-times. At the network level, a predictive Schmitt-trigger relay propagates spill-back pressure upstream at half strength per hop, a Zener-style admission clamp blocks discharge into saturated exits, perimeter metering throttles boundary inflow when interior accumulation exceeds 0.30, and pressure-priced rerouting diverts 50% of compliant vehicles away from congested links. Rather than assuming oracle queue observations, ICTM-Tetris operates exclusively on realistic 60 m stop-line CCTV cameras corrupted by 8% multiplicative noise, heavy-vehicle occlusion, 2% outliers, and frozen/dead-camera faults, reconstructed via a per-lane scalar Kalman filter with KCL prediction, $\chi^2$ gating, Huber innovation weighting, and lower-bound overflow updates.

Thirteen design iterations (v1–v13) were systematically developed, ablated, and selected on tuning seeds 1–6 (42 runs per variant), with negative results—including default weight-unit back-pressure (v8) and statistics-timed dynamic green (v9)—explicitly documented and rejected. The frozen final controller was evaluated in the microscopic simulator SUMO (v1.28, via `libsumo`) on OpenStreetMap networks of Coimbatore, India, across seven real-time events (normal peak, accident, monsoon rain, festival surge, VIP closure, signal power failure, and CCTV failure) using untouched test seeds and identical `netconvert` phase sets for all baselines. On the 31-signal Peelamedu–Avinashi corridor (test seeds 11–13, 21 paired runs), ICTM-Tetris achieved a mean vehicle time loss of 423 s at peak demand (0.07), outperforming Max-Pressure (487 s, -13.1%, 19/21, p < 0.001), SUMO built-in Actuated (502 s, -15.7%, 19/21, p < 0.001), SITRA MPC (668 s), and Fixed-40 (866 s). Under oversaturated demand (0.10), ICTM-Tetris achieved 785 s against 880 s for Max-Pressure (-10.8%, 21/21, p < 0.001) and 878 s for Actuated (-10.6%, 21/21, p < 0.001). Even with the police failsafe disabled, ICTM-Tetris reduced delay by 7.2% (0.07) and 8.3% (0.10) relative to Max-Pressure. On the full 333-signal Coimbatore network (seeds 11–12, 14 paired runs), ICTM-Tetris achieved the lowest delay in all 7 events (283 s vs 417 s for Actuated, -32%, 14/14, p < 0.001). Its single weakest case is the peak-demand festival surge (+2.7% vs Max-Pressure). Decision latency is approximately 0.12 ms per junction on a single CPU core. All experiments rely on synthetic Poisson demand and a single lane-based simulator; public benchmark testing (RESCO), real CCTV count calibration, and single-junction pilot validation constitute the defined next steps.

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

1. **A mixed-traffic block-stack signal controller (ICTM-Tetris):** Vehicles are quantized into class-weighted blocks (0.2–0.9 W) forming per-movement stacks with head-of-line (HOL) attribution in shared lanes. Phase selection maximizes a pressure- and age-weighted stack score, while green duration is governed by discharge-current collapse and a $2\times$ rolling re-placement rule bounded by a 120 s service guarantee (Section 6.1–6.2).
2. **An electrically grounded network coordination layer:** A predictive Schmitt-trigger relay propagates spill-back pressure upstream at 0.5 attenuation per hop with soft-start recovery; a Zener-style admission clamp enforces adaptive per-road block areas; perimeter metering throttles boundary inflow above 0.30 interior fill; emergency rotation guards against gridlock above 0.45 fill; and pressure-priced rerouting diverts 50% of compliant traffic around hot links (Section 6.3–6.4).
3. **A robust per-lane queue estimator for imperfect 60 m CCTV:** Combining KCL arrival–departure prediction with a $\chi^2$ bad-data gate ($\nu^2/S > 9$), Huber innovation weighting, lower-bound updates for queues extending past 60 m, frozen-camera detection, and neighbour-based dead-camera fallback, the estimator halves queue RMSE under oversaturation (Section 6.5).
4. **Transparent iterative design lineage including negative results:** Thirteen iterations (v1–v13) are evaluated on dedicated tuning seeds 1–6 (42 runs per variant), explicitly documenting ideas that degraded performance—default weight-unit back-pressure (v8) and statistics-timed dynamic green (v9)—and isolating each component's contribution via ablation (Sections 6.8, 10.7–10.8).
5. **Independent microscopic validation on real Coimbatore OSM networks:** Moving beyond the repository's earlier electrical twin (whose split-phasing baselines overstated margins at 2.3–3.7$\times$), all controllers are evaluated in SUMO v1.28 with identical `netconvert` phase sets across 31-signal corridor and 333-signal city networks under seven real-time disruption events on untouched test seeds (Sections 8–10).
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

A **weighted block** is the quantized traffic-load unit assigned to each vehicle class according to its effective stop-line discharge footprint and lane occupancy. One nominal block corresponds to 7.5 m of lane length. In Indian mixed traffic, motorcycles ($w_{bike}=0.2$), auto-rickshaws ($w_{auto}=0.3$), passenger cars ($w_{car}=0.4$), and buses or trucks ($w_{bus/truck}=0.9$) occupy distinct fractions of a lane's discharge capacity. Summing block weights rather than raw vehicle counts prevents a queue of small two-wheelers from being equated with an equal count of heavy buses.

### Movement Stack ($V_m$)

A **movement stack** $V_m(t) = \sum_{i \in \mathcal{Q}_m(t)} w_i$ is the total weight of vehicles that have *landed* (stopped or slowed below $1.0\ \mathrm{m/s}$) in the queue for movement $m$ (left, straight, right, or U-turn on a given approach). Vehicles still moving along the link are counted in the link's total stored charge (fill) but not in the stop-line stack, mirroring how charge in transit along a delay line has not yet reached the output capacitor.

### Head-of-Line (HOL) Attribution

In a shared lane serving multiple turning movements (e.g., straight and right-turn), the lead queued vehicle physically determines whether the lane can discharge during a given phase. Under **head-of-line attribution**, the entire landed stack of a shared lane is attributed to the movement required by its lead vehicle, preventing the controller from awarding green to a movement blocked behind an unserved lead vehicle.

### Signal Phase ($P$) and Dead-Time ($\tau_{amber}, \tau_{allred}$)

A **signal phase** $P$ is a conflict-free set of movements allowed to discharge simultaneously without crossing or merging conflicts. Every transition from phase $P_{cur}$ to $P_{next} \neq P_{cur}$ must pass through an unskippable **clearance interval** (electrical dead-time) consisting of 3 s amber (`y`) followed by 2 s all-red (`r`) on all terminating movements, while movements shared by both phases remain green.

### Fill ($f_e$) and Block Area ($\lambda_e$)

The **fill** $f_e(t) \in [0, 1]$ of a road or lane $e$ is its normalized spatial occupancy (in SUMO, scaled as $\min(1.0,\ 1.35 \times \mathrm{occupancy}/100)$ to account for inter-vehicle jam gaps). The **block area** $\lambda_e \in [0.55, 0.90]$ is the adaptive fill ceiling at which exit lane $e$ is declared full by the admission clamp. Wider multi-lane roads tolerate higher base block areas (0.75 for 1 lane, 0.85 for 2 lanes, 0.90 for 3+ lanes), while repeated spill-back incidents tighten $\lambda_e$ dynamically.

### Relay Pressure ($p_e$) and Back-Pressure

**Back-pressure** penalizes serving a movement whose downstream exit road is congested. In classical Max-Pressure [7], pressure is the unweighted difference between upstream and downstream queue counts. In ICTM-Tetris, local congestion is additionally latched by a hysteretic **relay pressure** $p_e \in [0, 1]$ that turns on at $f_e \ge 0.80$, releases below $f_e < 0.60$, and propagates upstream at attenuation $0.5$ per junction hop so upstream intersections throttle inflow before spill-back reaches their stop lines.

### Time Loss and Departure Delay

In SUMO [34], a vehicle's **time loss** is the cumulative time lost due to driving below its desired free-flow speed (including waiting at red lights and moving slowly in queues). **Departure delay** is the time a scheduled vehicle waits outside the network because its entry lane is full. Following strict anti-gating evaluation hygiene, our primary metric—**mean time loss per vehicle**—includes both time loss and departure delay for every scheduled vehicle, counting unfinished and never-inserted vehicles up to the 5,400 s (90-minute) simulation horizon.

### Saturation Flow ($s$), Degree of Saturation ($X$), and Spill-Back

**Saturation flow** $s$ is the maximum steady discharge rate across a stop line during effective green (expressed in veh/h or W/s; in ICTM-Tetris, $i_{sat} = 1/\tau_j$ per lane). The **degree of saturation** $X$ is the ratio of arrival volume to phase capacity. **Oversaturation** ($X > 1$) causes residual queues to grow cycle-over-cycle until they exceed the physical storage length of the link and block the upstream intersection (**spill-back**), which degrades network discharge capacity into gridlock.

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

Subsequent extensions incorporated pedestrian queues [13], phase-smoothing for arterial progression [14], and finite-capacity adjustments. However, classical Max-Pressure exhibits three practical failure modes in dense urban grids: (i) because it assumes infinite link storage, it can still select movements discharging into near-full short links; (ii) without a maximum-wait guard, low-volume side movements can suffer severe starvation (exceeding 2,400 s in our full-city electrical-twin tests); and (iii) in large uncoordinated grids under heavy demand, cyclic spill-back loops can lock up intersections unless paired with admission clamping or perimeter control. ICTM-Tetris retains the decentralized intuition of back-pressure—specifically through $(1 - f_{e(m)}^2)$ local exit-fill damping, a Zener admission clamp, and special-mode weight-unit back-pressure—while adding hysteretic upstream relay propagation and a 120 s service guarantee.

## 3.3 Perimeter Control and the Macroscopic Fundamental Diagram (MFD)

Geroliminis and Daganzo [32] demonstrated empirically that congested urban road networks exhibit a well-defined **Macroscopic Fundamental Diagram (MFD)** relating network-wide vehicle accumulation to trip-completion outflow: once accumulation crosses a critical threshold, interior throughput collapses into gridlock. Keyvan-Ekbatani et al. [33] exploited this property via feedback-based **perimeter gating**, throttling inflow at the boundary of a protected urban zone whenever interior occupancy rises above its critical setpoint.

ICTM-Tetris embeds MFD-inspired perimeter protection directly inside its network layer: when mean interior fill $A$ exceeds 0.30, boundary-entering movements are linearly metered down to $\mu = 0.05$, and if $A$ reaches 0.45, an emergency gridlock-guard rotation cycles all junctions until interior accumulation recovers below 0.35.

## 3.4 Deployed Adaptive Systems: SCATS, SCOOT, and SURTRAC

Three adaptive architectures dominate real-world deployments and academic baselines:

- **SCATS** (Sydney Coordinated Adaptive Traffic System) [2] measures the degree of saturation (DS) from stop-line loop occupancy at the end of each cycle, incrementally adjusting cycle length (e.g., $\pm 10$ s) and reallocating splits proportionally to DS.
- **SCOOT** (Split, Cycle and Offset Optimization Technique) [3] uses upstream loop detectors to construct cyclic flow profiles and performs frequent small adjustments to splits, offsets, and cycle times—approximated in simplified simulation benchmarks by periodic Webster re-optimization from measured flows.
- **SURTRAC** (Scalable Urban Traffic Control) [38] treats each intersection as a decentralized single-machine scheduling problem over incoming vehicle platoons, communicating predicted outflows to immediate neighbours to achieve emergent coordination without a central optimizer.

While SCATS and SCOOT are field-proven, their reliance on cyclic phase plans limits agility during sudden lane closures or dark-signal outages. In our SUMO evaluation, simplified SCATS-like and SCOOT-like controllers are included for completeness alongside SUMO's native Actuated controller, Varaiya Max-Pressure, and SITRA MPC.

## 3.5 Reinforcement Learning Controllers and the RESCO Benchmark

Deep RL has attracted intense interest for traffic signal control, with architectures such as **PressLight** [19] (combining Max-Pressure reward shaping with deep Q-networks), **CoLight** [22] (graph attention networks for neighbour cooperation), **FRAP / Thousand Lights** [23], **AttentionLight / Expression** [20], and **GPLight** [21] (grouped multi-agent RL for large-scale cities). To counter inconsistent simulator setups across RL papers, Ault and Sharon [39] introduced the **RESCO** (*Reinforcement Learning Benchmarks for Traffic Signal Control*) suite on standardized SUMO networks (including Cologne and Ingolstadt), showing that well-tuned analytical baselines such as Max-Pressure remain surprisingly competitive against complex RL agents.

Despite high reported gains in clean simulations, RL controllers face three deployment barriers in Indian municipalities: (i) training requires millions of simulation steps tied to a specific network and demand profile; (ii) policy behavior under unseen sensor failures (dead or frozen CCTV cameras, dark intersections) is unpredictable; and (iii) municipal engineers require transparent, auditable rules and explicit conflict-monitor bounds. ICTM-Tetris targets this gap by delivering strong network-level gains with zero offline training, full physical interpretability, and explicit fault-handling rules.

## 3.6 Queue Estimation: Kalman Filtering and Huber Robustness

Real-world traffic controllers rarely observe exact lane queues. Induction loops measure point occupancy and counts, while roadside CCTV cameras suffer from limited viewing distance (typically 50–70 m from the stop line), perspective occlusion behind buses and trucks, illumination noise, occasional outlier frames, and hardware freezes [17]. Classical **Kalman filtering** [36] fuses conservation-of-vehicles (KCL) state predictions with noisy detector observations, but standard Gaussian Kalman updates are severely corrupted by single-frame outliers or frozen sensors. **Huber M-estimation** [37] bounds the influence of large residuals, and $\chi^2$ innovation gating rejects gross bad data. ICTM-Tetris integrates these classical statistical tools into a lightweight per-lane estimator (12 $\mu$s/lane/step) tailored specifically to 60 m CCTV views, incorporating inequality lower-bound updates when queues overflow the camera's field of view and neighbour-count reconstruction when a camera fails completely.

## 3.7 Indian Mixed-Traffic Urban Context and Circuit Analogies

Indian urban arterials—such as Avinashi Road and the Peelamedu–SITRA corridor in Coimbatore—exhibit weak lane discipline, high two-wheeler shares (40–50%), frequent kerbside friction, monsoon visibility/headway degradation, and occasional signal power outages [9], [27], [28]. Field initiatives such as the Bengaluru Adaptive Traffic Control System (BATCS) [28] demonstrate growing municipal appetite for camera-assisted adaptive control, yet published algorithmic evaluations rarely test simultaneous weather, incident, power-outage, and camera-failure scenarios on real Indian city topologies.

Parallel to traffic control, electrical-circuit analogies for transportation networks have been explored for evacuation routing [24], macroscopic network modeling [25], and gridlock phase transitions [26], drawing on power-electronics switching and protection theory [29], [30]. However, prior circuit analogies served primarily as analytical or simulation models rather than operational, real-time microscopic signal controllers.

## 3.8 Literature Summary Table

Table 3.1: Comparative positioning of ICTM-Tetris against representative traffic signal control and estimation literature. Source: Literature synthesis of [1]–[41].

| Method / Study | Control Paradigm | Scope & Sensing | Spill-Back Protection | Sensor-Fault Handling | Key Strength / Limitation |
|---|---|---|---|---|---|
| Webster (1958) [1] | Fixed-time cycle/split | Single junction, static flows | No | No | Analytical closed form; fails under demand surges and spill-back |
| SCATS (1980) [2] | Adaptive cycle & split (DS) | Corridor / city (loops) | Partial | No | Proven in field; slow cycle adaptation and no spill-back clamp |
| SCOOT (1981) [3] | Adaptive Webster-like | Corridor / city (loops) | Partial | No | Smooth offsets; degrades under sudden incidents and lane blockage |
| CTM / Store-and-Forward [4], [6] | Macroscopic fluid / MPC | Urban networks | Yes (model) | No | Captures spill-back; requires accurate OD/turn matrices |
| Varaiya Max-Pressure [7] | Decentralized back-pressure | Network (exact queues) | Yes (local) | No | Throughput-optimal under infinite storage; gridlocks in finite-storage cities |
| SURTRAC (2013) [38] | Decentralized scheduling | Urban corridors | Partial | No | Platoon-driven; relies on reliable upstream outflow predictions |
| MFD Perimeter Control [32], [33] | Macroscopic boundary gating | Urban regions | Region-level | No | Protects interior from gridlock; does not optimize local mixed-traffic phases |
| PressLight / CoLight / GPLight [19]–[23] | Deep RL / Graph RL | Benchmarks (RESCO [39]) | Implicit | Rarely | High simulation gains; opaque policies, training cost, sensor-fault fragility |
| Kalman / Huber Estimation [36], [37] | State estimation | Partial/noisy detectors | N/A | Yes | Handles noise and outliers; needs integration with control and blind fallback |
| **ICTM-Tetris (This Study)** | Circuit-inspired block-stacking + network relay + rerouting | Coimbatore OSM (31 & 333 TLS, SUMO) | Yes (relay + clamp + MFD) | Yes (60 m CCTV + faults) | Interpretable, 0.12 ms/junction, robust to incidents/faults; synthetic demand |

## 3.9 Research Gap and Novelty Statement

Synthesizing Table 3.1 reveals a clear engineering gap: **no existing interpretable, training-free controller unifies mixed-traffic discharge weighting, finite-storage spill-back relays, MFD perimeter metering, pressure-priced rerouting, and fault-tolerant 60 m CCTV queue estimation in a single real-time architecture validated microscopically on an Indian city network under multi-hazard disruptions.**

ICTM-Tetris fills this gap as an **integrated engineering architecture and empirical validation**, rather than claiming a new theoretical optimality theorem. Its novelty lies in: (i) translating power-electronic circuit primitives (capacitors, MOSFET discharge knees, hysteretic relays, Zener clamps, KCL conservation) into a 0.12 ms/junction control loop; (ii) pairing that loop with a robust 60 m CCTV Kalman–Huber estimator; (iii) validating every component transparently through 13 iterations, ablations, and negative results on tuning seeds before freezing for unseen test-seed evaluation in SUMO.

# 4. Flow Diagrams, System Architecture, and Code Hierarchy

This chapter documents the structural organization of ICTM-Tetris across four complementary views: the five-layer system architecture, the end-to-end development and validation workflow, the 1-second closed-loop real-time data flow, and the repository software hierarchy.

## 4.1 Five-Layer System Architecture

ICTM-Tetris follows the same five-layer vertical separation established in the repository's reference architecture:

- **Layer L1 (Physical Traffic Plant & Equivalent Circuit):** The microscopic SUMO plant (Coimbatore 31-signal corridor and 333-signal full city) and the KCL-conserving electrical twin (`circuit.py`), executing individual vehicle car-following, lane changing, mixed-traffic acceleration, and hardware signal dead-times.
- **Layer L2 (Field Sensing & Communication Interface):** Stop-line 60 m CCTV cameras (corrupted with 8% noise, heavy-vehicle occlusion, 2% outliers, and frozen/dead faults), neighbouring junction entry/exit counts (3% miss rate), and 60-second navigation-app travel-time feeds.
- **Layer L3 (State Estimation & Adaptive Parameter Layer):** Per-lane scalar Kalman–Huber queue estimators (`sumo_estimator.py`), online junction discharge-time learners ($\tau_j$), and incident-adaptive per-road block areas ($\lambda_e$).
- **Layer L4 (ICTM-Tetris Control & Network Coordination Layer):** Local phase scoring, discharge-current rolling re-placement, 120 s service guarantee, signal-off light-traffic handoff, predictive Schmitt-trigger relay, Zener admission clamp, MFD perimeter metering, emergency rotation, and pressure-priced rerouting.
- **Layer L5 (Evaluation, Governance & Failsafe Layer):** Mean time-loss and completion KPIs, paired Wilcoxon statistical verification, rate-limited police officer dispatch (3 officers, 5-minute travel time), and structured alert audit logging.

![Fig. 4.1. Five-layer system architecture of ICTM-Tetris linking the microscopic traffic plant (L1), imperfect sensing (L2), robust estimation (L3), network signal control (L4), and governance/evaluation (L5).](Report/ICTM_Tetris/figures/fig_ch4_layers.png){width=6.0in}

## 4.2 Development, Tuning, and Validation Workflow

Figure 4.2 traces the strict separation between development/tuning and final evaluation. OpenStreetMap data for Coimbatore is first ingested and validated in the electrical twin (v1–v7-final) and against the exact Python port of the SITRA MATLAB benchmark (T1–T14, max error 0.002%). The OSM maps are then converted via `netconvert` into left-hand-traffic SUMO networks. All algorithmic iterations v8–v13 and ablations are tuned exclusively on **seeds 1–6** (42 runs per variant). Only after freezing `v13-final` (ICTM-Tetris) are the final test evaluations executed on untouched **corridor seeds 11–13** (21 pairs per controller) and **full-city seeds 11–12** (14 pairs per controller), followed by automated statistical aggregation (`report_stats.py` $\to$ `stats.json`).

![Fig. 4.2. End-to-end ICTM-Tetris development, tuning (seeds 1–6), frozen unseen-seed validation (seeds 11–13 corridor, 11–12 city), and reproducible reporting workflow.](Report/ICTM_Tetris/figures/fig_ch4_workflow.png){width=6.0in}

## 4.3 Real-Time 1-Second Closed-Loop Data and Control Flow

Figure 4.3 details the signal and information flow executed at every 1-second simulation step. Raw 60 m CCTV observations and delayed neighbour counts feed the per-lane robust Kalman–Huber estimator, which outputs movement stack weights $V_m$ (with head-of-line attribution in shared lanes). Simultaneously, edge occupancies feed the predictive relay and interior accumulation monitor to compute upstream pressure $p_e$, fill $f_e$, adaptive block area $\lambda_e$, and perimeter metering factor $\mu$. The junction placement module combines $V_m$, $p_e$, $f_e$, and $\mu$ to issue phase-switch commands through the non-skippable 3 s amber + 2 s all-red interlock. Every 60 s, edge travel costs fused with navigation-app travel times drive 50%-compliant pressure rerouting, while local blockage and dark-signal detectors trigger rate-limited police dispatch.

![Fig. 4.3. Real-time 1-second closed-loop data, estimation, network relay, phase placement, rerouting, and failsafe control flow.](Report/ICTM_Tetris/figures/fig_ch4_dataflow.png){width=6.0in}

## 4.4 Software Architecture and Code Execution Hierarchy

Figure 4.4 maps every Python module in `blocktetris/` to its committed data artifacts under `Results/BlockTetris/` and report outputs under `Report/ICTM_Tetris/`. Complete file roles and exact CLI reproduction commands are catalogued in Appendices A and B.

![Fig. 4.4. Software architecture and code execution hierarchy connecting blocktetris/ modules, committed JSON/pickle result stores, and automated report generation.](Report/ICTM_Tetris/figures/fig_ch4_code_hierarchy.png){width=6.0in}

# 5. Problem Formulation and Explicit Model Assumptions

This chapter formalizes the network traffic signal control problem solved by ICTM-Tetris, defines the mathematical objective and physical constraints, and enumerates all modeling assumptions explicitly.

## 5.1 State-Space Formulation

Consider a directed urban road network $\mathcal{G} = (\mathcal{J}, \mathcal{E})$, where $\mathcal{J}$ is the set of signalized intersections ($|\mathcal{J}|=31$ on the Peelamedu–Avinashi corridor; $|\mathcal{J}|=333$ on the full Coimbatore network) and $\mathcal{E}$ is the set of directed road edges ($|\mathcal{E}|=112$ corridor; $|\mathcal{E}|=1,595$ city), partitioned into boundary entry edges $\mathcal{E}_{src}$, boundary exit edges $\mathcal{E}_{snk}$, and interior edges $\mathcal{E}_{int}$.

At discrete 1-second control steps $t \in \{0, 1, \dots, T_H\}$ with horizon $T_H = 5,400$ s (90 min), the system state comprises:

1. **Movement stack states:** For each junction $j \in \mathcal{J}$ and controlled link/movement $m \in \mathcal{M}_j$, the landed queue weight $V_m(t) \ge 0$ evolves under charge conservation:
$$V_m(t+1) = \max\!\big(0,\; V_m(t) + \big(i_{in,m}(t) - i_{out,m}(t)\big)\,\Delta t\big), \qquad \Delta t = 1\ \mathrm{s}$$
2. **Edge fill and relay states:** Each road edge $e \in \mathcal{E}$ carries normalized fill $f_e(t) \in [0, 1]$, smoothed fill rise rate $\dot f_e(t)$, binary Schmitt-trigger latch $L_e(t) \in \{0, 1\}$, propagated relay pressure $p_e(t) \in [0, 1]$, and adaptive block area $\lambda_e(t) \in [0.55, 0.90]$.
3. **Signal state machine:** Each junction $j$ tracks active green phase $P_{cur,j}(t) \in \mathcal{P}_j$, transition mode $\mathrm{mode}_j(t) \in \{\mathrm{G}, \mathrm{Y}, \mathrm{R}, \mathrm{OFF}\}$ (green, amber, all-red, signal-off), elapsed green time $e_{l,j}(t)$, planned green duration $g_{plan,j}(t)$, online discharge parameter $\tau_j(t)$, and per-movement waiting timers $\mathrm{age}_m(t)$ and $w_{wait,m}(t)$.
4. **Estimator states:** Each approach lane $l$ maintains prior/posterior queue weight estimate $\hat Q_l(t)$, error variance $P_l(t)$, delayed arrival ring-buffer $\mathcal{B}_l(t)$, running turn-mix distribution $\pi_l(\cdot)$, and camera health flags (`suspect`, `dead`).
5. **Control actions:** At each step $t$, the controller selects for each junction $j$ whether to hold $P_{cur,j}$ or transition to $P_{next,j} \in \mathcal{P}_j$ (or enter/exit light-traffic `OFF`), updates dynamic route assignments every 60 s for compliant vehicles approaching hot edges, and dispatches available traffic officers from a pool of $N_{pol} = 3$.

## 5.2 Control Objectives and Cost Metrics

Let $\mathcal{V}$ be the set of all vehicles scheduled to depart during $[0, T_H]$ for a given random seed and event. The primary performance objective is to minimize the **mean time loss per vehicle** across all scheduled trips:

$$J = \frac{1}{|\mathcal{V}|} \sum_{v \in \mathcal{V}} \Big( \mathrm{timeLoss}_v + \mathrm{departDelay}_v + \mathbb{1}[v\ \text{unfinished}]\cdot(T_H - t_{dep,v} - t_{free,v}) \Big)$$

where $\mathrm{timeLoss}_v$ is the cumulative delay incurred while inside the network, $\mathrm{departDelay}_v$ is the waiting time prior to network insertion, and vehicles still in the network or never inserted at $t = T_H$ are penalized up to the full horizon. This formulation prevents any controller from artificially lowering in-network delay by blocking boundary insertions. Secondary metrics tracked for every run are:

- **Trip completion fraction:** $r_{comp} = |\mathcal{V}_{arrived}| / |\mathcal{V}|$.
- **Gridlock teleports:** Count of vehicles removed by SUMO after being stuck motionless for 300 s.
- **Estimator RMSE:** Root-mean-square error between $\hat Q_l(t)$ and true lane queue weight $Q_l^{true}(t)$, sampled every 10 s across all approach lanes, compared against raw camera RMSE.
- **Operational load:** Mean police alerts, officer dispatches, and vehicle reroutes per 90-minute run.

## 5.3 Operational and Physical Constraints

Every controller—ICTM-Tetris and all baselines—is strictly bound by identical physical and safety constraints:

1. **Identical phase sets:** All controllers drive the exact conflict-free green phase sets $\mathcal{P}_j$ generated by SUMO `netconvert` for each junction $j$.
2. **Unskippable hardware dead-time:** Any phase change $P_{cur} \to P_{next}$ must execute 3.0 s of amber (`y`) followed by 2.0 s of all-red (`r`) on every terminating movement ($T_{dead} = 5.0$ s).
3. **Minimum and maximum green bounds:** Under normal operation, $g_{\min} \le e_{l,j} \le g_{\max}$ with $g_{\min} = 15$ s (adaptive floor 7 s when queues repeatedly empty early; 35 s under local saturation) and $g_{\max} = 70$ s.
4. **Maximum service-wait guarantee:** Any eligible movement waiting longer than 120 s forces an early end to the active green (once $e_{l,j} \ge g_{\min}$) so no side movement or pedestrian-equivalent phase is starved.
5. **Zener admission clamp:** Movements discharging into an exit lane with $f_e \ge \min(0.95,\ \lambda_e + 0.05)$ are ineligible for scoring and terminate active green after 3 consecutive blocked seconds.
6. **Real-time computation deadline:** Total estimation and control decision time across all controlled junctions must remain well below the 1.0 s control step.

## 5.4 Numbered Enumeration of Modeling Assumptions

Every assumption underlying the simulation and controller design is listed explicitly below:

- **A1 (Synthetic Poisson demand):** Origin–destination trips are generated as inhomogeneous Poisson arrivals between boundary fringe roads weighted by road class and lane count, rather than from measured Coimbatore OD matrices. Consequently, absolute delay values are simulation-specific; only relative comparisons across controllers are claimed.
- **A2 (Inferred signalized junctions):** OpenStreetMap explicitly tags only 20 traffic signals across Coimbatore (and 3 on the Peelamedu corridor). All remaining signalized junctions (31 corridor, 333 city) are inferred from topology ($\ge 3$ arms with $\ge 2$ major roads).
- **A3 (Fixed vehicle-class shares and weights):** Traffic composition is fixed at 45% motorcycles ($0.2$ W), 15% auto-rickshaws ($0.3$ W), 30% cars ($0.4$ W), and 10% buses/trucks ($0.9$ W).
- **A4 (Lane-based microscopic car-following):** SUMO enforces lane-based Krauss car-following and discrete lane changes; it does not model continuous sub-lane lateral filtering typical of Indian two-wheelers.
- **A5 (No explicit pedestrian simulation):** Pedestrians and mid-block crossings are not simulated; the 120 s maximum service-wait guarantee acts as an upper-bound proxy for pedestrian waiting phases.
- **A6 (50% rerouting compliance):** During pressure rerouting, 50% of vehicles whose next three edges include a hot edge accept a dynamically computed lower-cost route (at most once per 120 s per vehicle).
- **A7 (Police officer pool and travel time):** A pool of 3 traffic officers is available per network, each requiring a fixed 300 s (5-minute) travel time to reach an alerted junction, serving longest-queue-first (up to 60 s per phase), and releasing after 300 s of calm ($\sum V_m < 2.0$ W).
- **A8 (60 m CCTV sensor model):** Stop-line cameras observe the final 60 m of each approach lane with 8% multiplicative Gaussian noise, $0.3$ W occlusion per visible heavy vehicle, 2% random outlier frames ($\times U[0, 3]$), and 3% missed neighbour entry/exit counts.
- **A9 (Navigation-app travel-time availability):** Edge travel times $T_e^{nav}$ are assumed available every 60 s from floating-car / navigation-app telemetry.
- **A10 (Dark-signal give-way behavior):** During signal power failure (or light-traffic signal-off), SUMO switches the junction program to `off`, causing vehicles to follow standard priority/give-way right-of-way rules.
- **A11 (Single microscopic simulator):** All microscopic results are produced in SUMO v1.28 (`libsumo`); cross-validation in a second microscopic simulator (e.g., VISSIM or Aimsun) is deferred to future work.
- **A12 (Baseline parameter defaults):** Baseline controllers use published or SUMO-default parameters without undergoing the 13-iteration tuning budget applied to ICTM-Tetris on seeds 1–6 (addressed transparently in Section 12.1).

## 5.5 System Boundary Definition

The system boundary encloses the road network $\mathcal{G}$, its signal controllers, stop-line cameras, neighbour count links, navigation-app travel-time interface, and the 3-officer dispatch queue. External to the boundary are: (i) exogenous trip generation at fringe edges $\mathcal{E}_{src}$; (ii) macro-level mode choice and departure-time shifts; (iii) physical cabinet power-electronics hardware (modeled in the earlier SITRA Simscape study and targeted for hardware-in-the-loop verification in Section 13.4); and (iv) municipal enforcement beyond the simulated 3-officer failsafe.

# 6. Algorithms and Mathematical Formulations

This chapter provides the complete, self-contained mathematical specification and pseudocode of **ICTM-Tetris** (`Block-Tetris v13-final` in `blocktetris/sumo_experiments.py` and `blocktetris/sumo_estimator.py`) alongside every baseline controller evaluated in this study. An animated walk-through of every ICTM-Tetris mechanism accompanies the repository (`Results/BlockTetris/BUNDLE/video/ICTM_Tetris_explainer.mp4`); Figs. 6.1–6.6 are frames rendered directly from live toy simulations in `blocktetris/explainer_video.py`.

## 6.1 Vehicles as Weighted Blocks, Movement Stacks, and Head-of-Line Attribution

Mixed Indian traffic is mapped into four discharge-weight classes: $w_{bike} = 0.2$, $w_{auto} = 0.3$, $w_{car} = 0.4$, and $w_{bus/truck} = 0.9$, where $1.0$ W corresponds to one nominal 7.5 m block of lane space. For each controlled movement $m$ at junction $j$, the **movement stack** $V_m(t)$ is the sum of block weights of vehicles that have landed in the queue (speed $< 1.0\ \mathrm{m/s}$):

$$V_m(t) = \sum_{i \in \mathcal{Q}_m(t)} w_i, \qquad \frac{dV_m}{dt} = i_{in,m}(t) - i_{out,m}(t)$$

Vehicles still moving toward the stop line contribute to the road's total stored charge (fill $f_e$) but are excluded from $V_m(t)$ until they land on the stack.

In a shared approach lane $l$ that serves multiple outgoing movements, the lead queued vehicle (closest to the stop line) physically gates discharge for the entire lane. ICTM-Tetris therefore applies **head-of-line (HOL) attribution** (inherited from v3): let $e_{lead}(l)$ be the next edge of the lead queued vehicle in lane $l$. If $e_{lead}(l)$ is a valid outgoing edge from lane $l$, then the entire estimated lane queue $\hat Q_l(t)$ is attributed with share $f_{split} = 1.0$ to movements exiting to $e_{lead}(l)$ and $0.0$ to all other movements sharing lane $l$. Otherwise, $\hat Q_l(t)$ is split across movements by the estimator's exponentially smoothed visible turn mix $\pi_l(e)$.

![Fig. 6.1. Vehicles become weighted blocks; the stack weight V is the queue (capacitor charge) governing stop-line discharge.](Results/BlockTetris/BUNDLE/video/frame_blocks.png){width=6.0in}

## 6.2 Junction Placement Rule, Rolling Re-Placement, and Service Guarantee

At every 1-second step, each candidate conflict-free phase $P \in \mathcal{P}_j$ is scored by summing the individual scores $s_m$ of all eligible movements $m \in P$. A movement is eligible if $V_m > 0.05$ W and its exit lane has room ($f_{e(m)} < \min(0.95,\ \lambda_{e(m)} + 0.05)$). The movement score is:

$$s_m = \Big(V_m^{eff} + a\,\frac{V_m}{0.55}\,\mathrm{age}_m\Big)\,(1 - p_{e(m)})\,\big(1 - f_{e(m)}^2\big)\,\mu_m, \qquad P^\ast = \arg\max_{P \in \mathcal{P}_j} \sum_{m \in P} s_m$$

where $a = 0.01\ \mathrm{s}^{-1}$ rewards aging queues, $p_{e(m)}$ is the downstream relay pressure (Section 6.3), $f_{e(m)}$ is the exit-lane fill, and $\mu_m = \mu$ if movement $m$ enters from a boundary source edge $\mathcal{E}_{src}$ (otherwise $1.0$). Under normal operation $V_m^{eff} = V_m$; when special mode is active (Section 6.7), weight-unit back-pressure $V_m^{eff} = \max(0,\ V_m - 0.25\,W_{out,m})$ with $W_{out,m} = 0.4\,n_{out,m}$ is applied.

When a green phase $P_{cur}$ begins, ICTM-Tetris computes an initial planned green duration from the drain time of its served stacks:

$$T_{plan,m} = \big(2.5 + 1.15\,\min(V_m,\ 10(1 - f_{e(m)}))\,\tau_j\big)\,(1 - 0.5\,p_{e(m)}), \qquad g_{plan} = \mathrm{clip}\Big(\max_{m \in P_{cur}} T_{plan,m},\; g_{\min},\; g_{\max}\Big)$$

During active green, the minimum green is $g_{\min} = 15$ s (or adaptive $g_{\min,j} \ge 7$ s), raised to the **saturation green** $g_{sat} = 35$ s whenever at least 6 movements have $V_m > 0.5$ W and their median drain time exceeds 40 s. Once elapsed green $e_l \ge g_{\min}$, the active phase ends immediately upon the **first** of five physical triggers:

1. **Maximum green reached:** $e_l \ge g_{\max} = 70$ s (forces switch to a different phase).
2. **120 s service guarantee:** Any non-active eligible movement has waited $> 120$ s ($t - w_{wait,m} > 120$ s).
3. **Stack exhaustion or exit blockage:** Total served stack $\sum_{m \in P_{cur}} V_m < 0.5$ W, or any served movement with $V_m > 0.05$ W has its exit blocked for 3 consecutive seconds.
4. **Rolling re-placement on discharge current (checked every 5 s):** Each movement's achievable discharge current is modeled via a MOSFET knee characteristic ($V_k = 0.4$ W):
$$r_m = \frac{\ell_m}{\tau_j}\,\min\!\Big(1,\frac{V_m}{V_k}\Big)\,\mathbb{1}[f_{e(m)} < \lambda_{e(m)} + 0.05]\,(1 - p_{e(m)})$$
The phase ends early if another phase can pass more than twice the current discharge current:
$$\max_{P \in \mathcal{P}_j} \sum_{m \in P} r_m > 2.0 \sum_{m \in P_{cur}} r_m + 0.05$$
5. **Planned green reached:** $e_l \ge g_{plan}$.

When selecting the next phase $P_{next}$, priority is given first to any movement violating the 120 s service guarantee, then to any starving movement with $\mathrm{age}_m > 150$ s (choosing the highest-scoring phase covering the worst-waiting movement). Otherwise, $P_{next} = P^\ast$; if not forced and the current phase retains $\ge 85\%$ of the best phase score ($s(P_{cur}) \ge 0.85\,s(P^\ast) > 0$), green is extended by 10 s (up to $g_{\max}$) to avoid unnecessary 5 s dead-time losses.

```text
Algorithm 1: ICTM-Tetris Junction Placement Step (per junction j, every 1 s)
Input: Stacks V_m, exit fills f_e, block areas lambda_e, relay pressure p_e, metering mu, learned tau_j
1. Compute eligibility: elig_m <- (V_m > 0.05) AND (f_{e(m)} < min(0.95, lambda_{e(m)} + 0.05))
2. Compute movement scores s_m and phase scores S(P) = sum_{m in P} s_m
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

![Fig. 6.2. The junction places pieces: live phase scores, discharge rates, and the physical trigger for each phase switch.](Results/BlockTetris/BUNDLE/video/frame_junction.png){width=6.0in}

## 6.3 Network Layer: Predictive Relay, Zener Clamp, Metering, and Emergency Rotation

Every directed road edge $e \in \mathcal{E}$ has normalized fill $f_e(t) \in [0, 1]$ and exponentially smoothed rise rate $\dot f_e(t) = 0.9\dot f_e(t-1) + 0.1(f_e(t) - f_e(t-1))$. A **predictive Schmitt-trigger relay** (combining v3 hysteresis with v4 look-ahead) latches ON when either $f_e \ge 0.80$ or the 60-second linear projection crosses $0.80$ while $f_e \ge 0.50$:

$$L_e(t) = \begin{cases} 1, & \text{if } f_e(t) \ge 0.80 \text{ or } \big(f_e(t) + 60\,\dot f_e(t) \ge 0.80 \land f_e(t) \ge 0.50\big) \\ 0, & \text{if } f_e(t) < 0.60 \\ L_e(t-1), & \text{otherwise} \end{cases}$$

A latched edge generates local pressure $p_e^{loc}$ that propagates upstream across the road graph at attenuation $0.5$ per junction hop and decays with a soft-start rate limit of $-0.02\ \mathrm{s}^{-1}$ to prevent abrupt discharge surges as congestion clears:

$$p_e^{loc} = \mathbb{1}[L_e=1]\cdot\mathrm{clip}\Big(\frac{f_e - 0.60}{0.40},\; 0.15,\; 1.0\Big), \qquad p_e^{tgt} = \max\Big(p_e^{loc},\; 0.5\max_{d \in \mathcal{D}(e)} p_d\Big)$$
$$p_e(t) = \begin{cases} p_e^{tgt}, & \text{if } p_e^{tgt} \ge p_e(t-1) \\ \max\big(p_e^{tgt},\; p_e(t-1) - 0.02\big), & \text{otherwise} \end{cases}$$

Three network-wide protective mechanisms operate on top of the relay:

- **Zener admission clamp:** No movement is eligible to discharge into an exit lane whose fill reaches $\min(0.95,\ \lambda_e + 0.05)$, directly analogous to a Zener diode clamping capacitor voltage at a hard breakdown ceiling.
- **MFD perimeter metering:** Let $A(t) = \frac{1}{|\mathcal{E}_{int}|}\sum_{e \in \mathcal{E}_{int}} f_e(t)$ be the mean interior fill. Whenever $A(t) > 0.30$, all boundary entry movements are scaled by the metering gain:
$$\mu(t) = \mathrm{clip}\Big(1 - \frac{A(t) - 0.30}{0.15},\; 0.05,\; 1.0\Big)$$
- **Emergency gridlock-guard rotation:** If $A(t) \ge 0.45$, the network enters emergency rotation mode until $A(t) < 0.35$, cycling every junction deterministically through all phases (switching when served stack $< 0.5$ W or elapsed green $\ge 50$ s) to break circular deadlocks.

![Fig. 6.3. Network protection layer: a filling road trips the hysteretic relay, pressure propagates upstream at 0.5/hop, and the perimeter gate meters boundary inflow.](Results/BlockTetris/BUNDLE/video/frame_network.png){width=6.0in}

## 6.4 Pressure Rerouting and Navigation-App Travel-Time Fusion

Every 60 s, ICTM-Tetris prices every directed road edge $e \in \mathcal{E}$ by combining its free-flow travel time, its estimated queue divided by the stop-line discharge rate actually measured over the last minute ($\hat\rho_e$), and a steep overload penalty above 80% fill, fused via a maximum with the navigation-app measured travel time $T_e^{nav}$ (v6):

$$c_e(t) = \max\Big(\frac{L_e}{v_e} + \frac{Q_e(t)}{\hat\rho_e(t)} + 300\,\max\Big(0,\; \frac{f_e(t) - 0.80}{0.20}\Big),\; T_e^{nav}(t)\Big)$$

An edge $e$ is classified as **hot** if $f_e \ge 0.80$ or $Q_e / \hat\rho_e \ge 90$ s (or if barricaded during a VIP closure). For every vehicle whose next three upcoming edges contain a hot edge and that has not been rerouted within the last 120 s, ICTM-Tetris offers the minimum-cost path under $c_e$ with driver compliance probability $0.50$. Electrically, pressure rerouting acts as a dynamic current divider routing excess traffic flow through parallel lower-impedance corridors before the primary arterial saturates.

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

![Fig. 6.4. Pressure rerouting: compliant drivers approaching a hot link take a lower-cost parallel path and rejoin downstream.](Results/BlockTetris/BUNDLE/video/frame_reroute.png){width=6.0in}

## 6.5 Robust Queue Estimation from 60 m Stop-Line CCTV

ICTM-Tetris never reads ground-truth queues from SUMO. Each approach lane $l$ is observed through a stop-line CCTV camera limited to the last $60.0$ m of the lane, subject to: (i) $8\%$ multiplicative Gaussian noise; (ii) occlusion of $0.3$ W per visible heavy vehicle $n_h$; (iii) $2\%$ random outlier frames scaled by $U[0, 3]$; (iv) a view-full flag when halted vehicles extend past $52$ m upstream of the stop line; and (v) frozen-camera or total dead-camera failures. Neighbouring junctions provide lane entry and stop-line exit counts with $3\%$ random missed detections.

`RobustQueueEstimator` (`blocktetris/sumo_estimator.py`) runs one scalar Kalman filter per lane $l$ in block-weight units:

1. **KCL Prediction Step:** Entry weights $w_{in}$ are buffered by the lane's free-flow travel time $D_l = L_l / v_l$, yielding stop-line arrivals $a_{t-D}$. With stop-line departures $d_t$, the prior queue and variance are:
$$Q_t^- = \mathrm{clip}\big(Q_{t-1} + a_{t-D} - d_t,\; 0,\; C_l\big), \qquad P_t^- = P_{t-1} + 0.05 + 0.02\,(a_{t-D} + d_t)$$
2. **Frozen-Camera Detection:** If camera reading $z_t$ remains identical ($|z_t - z_{t-1}| < 10^{-9}$) for 60 consecutive seconds while $w_{in} > 0$ or $w_{out} > 0$, lane $l$ is flagged `suspect` and its camera ignored until readings resume changing.
3. **Dead-Camera Fallback (v5):** If lane $l$ is dead or suspect, the estimator skips the measurement update and relies purely on KCL prediction from neighbour counts ($Q_t = Q_t^-,\ P_t = P_t^-$).
4. **Lower-Bound Overflow Update (v6):** If the camera view is full (queue extends beyond 60 m), $z_t$ is treated as a lower bound:
$$Q_t = \max(Q_t^-,\; z_t), \qquad P_t = \max(P_t^-,\; 0.5)$$
5. **$\chi^2$ Bad-Data Gate and Huber-Weighted Kalman Update:** Otherwise, measurement variance $R$, innovation $\nu$, and innovation variance $S$ are computed as:
$$R = (0.08\,z_t + 0.15)^2 + (0.3\,n_h)^2, \qquad S = P_t^- + R, \qquad \nu = z_t - Q_t^-$$
If $\nu^2 / S > 9.0$ ($3\sigma$ $\chi^2$ gate), the frame is rejected as an outlier (`n_rej += 1`). Accepted innovations are Huber-weighted with threshold $2\sqrt{S}$:
$$\psi(\nu) = \min\!\Big(1,\; \frac{2\sqrt{S}}{|\nu|}\Big), \qquad K = \frac{P_t^-}{S}, \qquad Q_t = \mathrm{clip}\big(Q_t^- + K\,\psi(\nu)\,\nu,\; 0,\; C_l\big), \qquad P_t = (1 - K\,\psi(\nu))\,P_t^-$$

Finally, the lane estimate $Q_t$ is distributed across outgoing movements using the lead vehicle's movement (HOL attribution) or the exponentially smoothed turn mix $\pi_l$.

![Fig. 6.5. True lane queue, raw 60 m camera readings, and the robust Kalman–Huber estimate, illustrating outlier rejection and dead-camera KCL fallback.](Results/BlockTetris/BUNDLE/video/frame_sensing.png){width=6.0in}

## 6.6 Adaptive Elements (v10 and v12b)

Four lightweight online adaptations tune ICTM-Tetris to local geometry and weather without manual recalibration:

- **Online discharge-time learning ($\tau_j$, v12b):** Whenever a lane with queue $> 1.0$ W discharges under green, junction $j$ accumulates active lane-seconds and discharged weight, updating $\tau_j \leftarrow 0.8\,\tau_j + 0.2\,\hat\tau_j$ (clipped to $[2.5, 9.0]$ s/W, initialized at $4.62$ s/W). During monsoon rain (headway $\times 1.6$), $\tau_j$ rises automatically, lengthening planned greens and triggering special mode.
- **Self-adjusting minimum green ($g_{\min,j}$, v10):** If the minimum green repeatedly outlasts the served stack ($\sum V_m < 0.5$ W at $e_l \le g_{\min,j} + 1$ s), $g_{\min,j}$ shrinks by $1.0$ s down to a floor of $7.0$ s; if substantial queues ($\ge 2.0$ W) remain at $g_{plan}$, it grows back by $0.5$ s up to $15.0$ s.
- **Signal-off in very light traffic (v10):** When a junction's total stack stays below $0.8$ W (with max stack $< 0.5$ W) for 120 consecutive seconds, the signal hands over to give-way rules (`off`), eliminating unnecessary stops at quiet junctions. It re-engages immediately (after at least 30 s off) whenever total stack $> 2.0$ W or any stack $> 1.2$ W.
- **Adaptive per-road block area ($\lambda_e$, v10):** Base block area is set by lane count ($0.75$ for 1 lane, $0.85$ for 2 lanes, $0.90$ for $\ge 3$ lanes). Each spill-back event ($f_e \ge 0.95$) tightens $\lambda_e$ by $0.05$ (floor $0.60$), while every 5 quiet minutes relax it by $0.01$ back toward its base.

## 6.7 Context Modes and Traffic-Police Failsafes

ICTM-Tetris runs its generic placement rule during normal conditions and activates a **special mode** (held for 300 s after the last trigger, checked every 10 s) whenever any of four anomalies is detected: (i) median learned $\tau_j$ exceeds $1.12 \times 4.62$ s/W (degraded discharge such as rain); (ii) interior accumulation $A \ge 0.25$; (iii) any camera is dead; or (iv) any signal is dark. While special mode is active, weight-unit back-pressure ($0.25\,W_{out}$) is added to movement scores.

For physical disruptions that signal timing alone cannot resolve (e.g., dark intersections or kerbside crashes), ICTM-Tetris includes a **rate-limited police failsafe** with $N_{pol} = 3$ officers:

- **Alert triggers:** (i) dark signal (immediate); (ii) local blockage—green held $\ge 30$ s with $> 1.0$ W queued and zero discharge for 30 s while exits are $< 80\%$ full, rate-limited to at most one alert per junction per 10 minutes; or (iii) sustained jam—mean exit fill $\ge 70\%$ for 120 s.
- **Dispatch and manual control:** Free officers are dispatched worst-queue-first and arrive after 300 s (5 minutes). On duty, an officer takes over the junction (including dark signals), serves the longest-queue phase first (minimum 10 s, maximum 60 s, switching when served queue $< 0.5$ W), and releases after 300 s of calm ($\sum V_m < 2.0$ W). Every alert logs timestamp, junction ID, phase, queue weight, exit fill, decision, and human-readable justification.

![Fig. 6.6. Operational failsafes: officer dispatch to a dark signal, structured alert audit card, light-traffic signal-off, and adaptive per-road block area.](Results/BlockTetris/BUNDLE/video/frame_failsafe.png){width=6.0in}

## 6.8 Design Lineage (v1–v13) and Rejected Ideas

ICTM-Tetris was developed through thirteen numbered iterations, each evaluated on tuning seeds 1–6 (42 runs per variant across all 7 events) before finalizing the architecture. Table 6.1 records every iteration, explicitly preserving the two ideas that degraded performance: default weight-unit back-pressure (v8, which overfit tuning seeds 1–3 and lost on test seeds) and statistics-timed dynamic green (v9, which added 5–10% delay).

Table 6.1: ICTM-Tetris design lineage from v1 through the final ICTM-Tetris (v13-final) release. Tuning means are mean time loss (s/veh) across all 7 events on tuning seeds 1–6 (SUMO corridor, demand 0.07). Source: `Results/BlockTetris/sumo_tune/` and `Report/ICTM_Tetris/stats.json`.

| Version | Mechanisms Introduced | Engineering Decision | Tuning Mean (s) |
|---|---|---|---|
| v1–v2 | Weighted blocks, per-movement stacks, rolling discharge-time estimate | Kept (core) | — |
| v3 | Rate-based rolling re-placement, saturation green, back-pressure, relay, perimeter metering, emergency rotation, diversion, head-of-line attribution | Kept (core) | — |
| v4 | Kalman network state, 3-level look-ahead, predictive relay ($f_e + 60\dot f_e$) | Predictive relay kept | — |
| v5 | Blind-junction queue rebuild from neighbour counts | Kept (estimator) | — |
| v6 | 60 m CCTV sensing model, navigation-app travel-time fusion | Kept | — |
| v7 / v7-final | Generic + special mode; 120 s service guarantee; police failsafe | Kept | 491 |
| v8 | Back-pressure in weight units ($V_m - 0.25 W_{out}$) | Rejected as default (lost on test seeds); retained in special mode only | — |
| v9 | Statistics-timed dynamic green; pressure rerouting; stuck-green alert | Dynamic green rejected; rerouting and alert kept | 514 |
| v10 | Signal-off in light traffic; self-adjusting minimum green; per-road block area | Kept | 500 |
| v11 | Unified v3–v10 on realistic 60 m cameras + robust Kalman/Huber estimator | Superseded by v12 | 504 |
| v12 | v11 with statistics-timed dynamic green removed | Kept | 476 |
| v12b | Online discharge-time learning ($\tau_j$); local-only, rate-limited police alerts | Kept | 475 |
| v13 | Full integration of v4 predictive relay, v6 travel-time fusion, v7 special mode, v8 (special only), police officers | Kept | 445 |
| **ICTM-Tetris** | v13 + v3 head-of-line (HOL) attribution in shared lanes | **Final** | **433** |

## 6.9 Baseline Controller Formulations

To ensure a fair, apples-to-apples microscopic comparison, all six baseline controllers drive the exact same `netconvert` phase sets $\mathcal{P}_j$ and 3 s amber + 2 s all-red clearance intervals as ICTM-Tetris (`blocktetris/sumo_experiments.py`):

1. **Fixed-40:** Cyclic fixed-time controller serving every phase $P \in \mathcal{P}_j$ in sequence for a constant 40 s green regardless of queue demand. Uses no sensors.
2. **Actuated (SUMO built-in):** Eclipse SUMO's native gap-based vehicle-actuated traffic light controller (`type="actuated"` generated by `netconvert`), operating on SUMO's built-in induction loops with gap-out extension and phase skipping. Because this implementation is external to our codebase, it provides an independent benchmark free of author-implementation bias.
3. **Max-Pressure (Varaiya [7]):** Every 10 s, computes the pressure of each candidate phase $P$ from **exact** halting vehicle counts $q_{in}$ on incoming lanes and total vehicle counts $n_{out}$ on outgoing lanes:
$$P^\ast = \arg\max_{P \in \mathcal{P}_j} \sum_{m \in P} \big(q_{in,m} - 0.25\,n_{out,m}\big)$$
and transitions to $P^\ast$ (through 3 s amber + 2 s all-red) if $P^\ast \neq P_{cur}$.
4. **SITRA MPC:** Direct generalization of the repository's MATLAB model predictive controller (`mpcSignalModel.m`) to $n$-phase junctions. Every cycle, each phase receives a 12 s base green, after which remaining cycle budget up to a 30 s per-phase cap is allocated greedily in 1 s increments to the phase maximizing $q_P + 10\,\lambda_P$ using exact queues.
5. **SCOOT-like:** Simplified re-implementation of SCOOT's flow-responsive Webster optimization. Every 300 s (5 minutes), measured lane entry flows $q_P$ and saturation flows $s_P$ yield flow ratios $y_P = q_P / s_P$, total critical ratio $Y = \sum y_P$, Webster cycle $C = \mathrm{clip}((1.5 L + 5)/(1 - Y),\ 40,\ 160)$ s, and green splits proportional to $y_P$.
6. **SCATS-like:** Simplified re-implementation of SCATS's degree-of-saturation (DS) logic. At the end of each cycle, $\mathrm{DS}_P = \text{busy green}_P / \text{green}_P$ is computed from lane entry counts; cycle length adjusts by $+10$ s if $\max_P \mathrm{DS}_P > 0.90$ and $-10$ s if $< 0.60$ (bounded to $[40, 160]$ s), with splits allocated proportionally to $\mathrm{DS}_P$.

As noted in the evaluation caveats, SCOOT-like and SCATS-like are simplified re-implementations of published academic descriptions—not the proprietary commercial systems—and are reported alongside the authoritative SUMO built-in Actuated and exact-sensing Max-Pressure baselines.

## 6.10 Native MATLAB/Simscape Formulation of ICTM-Tetris and Parasitic Models (Stages S5–S7)

To verify ICTM-Tetris directly inside the repository's MATLAB R2026a and Simscape physical circuit testbed (`SITRA_S5_Physical.slx`) without relying solely on a Python port, the single-junction ICTM-Tetris core was implemented natively in `baselines/bl_ctrl_ictm_tetris.m` and registered across `bl_config.m`, `bl_simulate.m`, `run_baseline_comparison.m`, `run_controllers_on_S5_physical.m`, and `run_ictm_tetris_electrical_suite.m`. At every $\Delta t = 1$ s step on the 3-approach SITRA junction ($B_1, B_2, B_3 \to B_4$):

1. **KCL Observer with Frozen-Sensor Detection:** Predicted queue $\hat q^-(t) = \max(0, \hat q(t-1) + \text{arr}(t) - s_b\,\mathbb{1}[\text{green}_b]\Delta t)$ is fused with sensor reading $q_s(t)$ using adaptive gain $K = 0.60$ when $|q_s - \hat q^-| < 3$ and $K = 0.25$ otherwise. If $|q_s(t) - q_s(t-1)| < 10^{-9}$ for 8 consecutive steps while vehicles move, the sensor is flagged stuck and pure KCL prediction is trusted.
2. **Online Saturation-Flow Learning:** Whenever an active green exceeds 3 s with $\hat q_b > 2$ veh and no flow blockage, measured discharge $d = \hat q_b(t-1) + \text{arr}_b - \hat q_b(t)$ updates $s_b \leftarrow s_b + 0.05(d - s_b)$.
3. **$c\mu$ Phase Scoring and Physical Green End:** After the unskippable 3 s yellow clearance, the next phase maximizes $(\hat q_b + 0.02\,\text{age}_b\,\hat q_b)\,s_b$. Active green terminates once $t_g \ge 10$ s if $\hat q_b \le 0.5$ veh with no arriving platoon, if 3 consecutive no-flow steps occur (blockage or dark signal), or at $g_{\max} = 40$ s.
4. **Stage S6 Capacitor Parasitics and Active ESR Compensation (`S6_S7_parasitics/`):** Each physical 1 F storage capacitor includes nominal ESR ($R_{\text{ESR}} = 5\ \mathrm{m}\Omega$; degraded End-of-Life $10\ \mathrm{m}\Omega$), ESL, and dielectric leakage:
$$v_{\text{term},b}(t) = v_{C,b}(t) + R_{\text{ESR}}\,i_{C,b}(t), \qquad v_{\text{comp},b}(t) = v_{\text{term},b}(t) - \hat R_{\text{ESR}}\,i_{C,b}(t)$$
5. **Stage S7 MOSFET Thermal Dissipation:** Switching each approach branch induces conduction loss $P_{\text{cond}} = I_b^2 R_{DS(\text{on})}$ and switching loss $P_{\text{sw}} = \frac{1}{2} V_{bus} I_b (t_r + t_f) f_{\text{sw}}$, driving junction temperature $T_j(t)$ through the TO-263/D2PAK thermal RC network above $40\ ^\circ\mathrm{C}$ cabinet ambient against the $150\ ^\circ\mathrm{C}$ silicon limit.

# 7. Dual-Domain Operation: Electrical Circuit Mechanics vs. Real-Time Traffic Engineering

ICTM-Tetris retains the exact power-electronic circuit semantics established in the repository's MATLAB/Simscape SITRA architecture [29], [30] and scales them from a single physical junction to a 333-signal urban network. Every threshold, clamping bound, and hysteresis band in ICTM-Tetris corresponds directly to a standard power-electronics switching or protection primitive.

## 7.1 Dual-Domain Electrical-to-Traffic Mapping

Table 7.1 summarizes the exact element-by-element equivalence between vehicular traffic dynamics in ICTM-Tetris and physical power-electronic circuit components verified in MATLAB R2026a and Simscape.

Table 7.1: Dual-domain mapping between ICTM-Tetris traffic constructs and power-electronic circuit primitives. Source: `Results/BlockTetris/BUNDLE/THEORY.md`, `SITRA_S5_Physical.slx`, and `S6_S7_parasitics/`.

| Traffic Domain Construct | Electrical Circuit Equivalent | Governing Equation / Protection Rule |
|---|---|---|
| Movement queue stack $V_m$ | Capacitor voltage $v_{C,b} = \sum w_i$ ($1\ \mathrm{V} \equiv 1\ \mathrm{veh}$) | $C_{eq}\,dv_C/dt = i_{in} - i_{out}$ |
| Vehicle arrivals | Stochastic current source $i_{in}(t)$ | Inhomogeneous Poisson $\lambda(t)$ weighted by $w_i$ |
| Green signal phase | MOSFET discharge switch with knee $V_k$ | $i_{out} = (\ell_m/\tau_j)\min(1, V_m/V_k)$ |
| Start-up lost time | Gate turn-on delay | 2.5 s initial discharge latency |
| Amber + all-red clearance | Half-bridge dead-time interlock | 3 s amber + 2 s all-red (SUMO); 3 s yellow (MATLAB SITRA) |
| Conflict-free phase sets | Shoot-through hardware interlock | Zero simultaneous gate activations (`GateViolations = 0`) |
| Road link with storage $C$ | Lossless delay line + Zener clamp | Travel delay $D=L/v$; admission blocked at $f_e \ge \lambda_e + 0.05$ |
| Spill-back propagation | Schmitt-trigger relay + resistive ladder | Latch $f_e \ge 0.80$, release $<0.60$, $0.5$/hop upstream, $-0.02\ \mathrm{s}^{-1}$ soft-start |
| Shared lane head-of-line | Series current bottleneck | Lead vehicle's blocked pocket stalls entire lane stack |
| Pressure rerouting | Parallel impedance current divider | Dynamic path cost $c_e$ shifts 50% of flow to lower-pressure links |
| Capacitor ESR & thermal loss | Stage S6 ESR + Stage S7 MOSFET $R_{DS(on)}$ | 5–10 m$\Omega$ ESR compensated to $4.44\times 10^{-13}$ mV; $T_j = 40.90\ ^\circ\mathrm{C}$ |
| Network charge conservation | Kirchhoff's Current Law (KCL) | $\max/r/ \le 2.22\times 10^{-15}$ A in MATLAB & `circuit.py` |

## 7.2 Synchronized Dual-Domain Waveform Walkthroughs (Native MATLAB R2026a)

To illustrate how ICTM-Tetris operates simultaneously as a switching power-electronic circuit and a real-time traffic controller, Figs. 7.1 and 7.2 present synchronized four-panel dual-domain waveforms generated natively in MATLAB R2026a (`baselines/plot_dual_domain.m`) for **ICTM-Tetris** on Scenario T6 (deterministic surge, 200–400 s) and Scenario T9 (Branch 1 incident, 200–400 s).

- **Panel (a) MOSFET Gate Drive ($g_1, g_2, g_3$):** Shows strictly mutually exclusive gate pulses separated by 3 s dead-time intervals (zero shoot-through violations across all 84 switching transitions on T6).
- **Panel (b) Capacitor Voltages / Queues ($v_{C1}..v_{C4}$):** During the 200–400 s surge on Branch 1 (Fig. 7.1), ICTM-Tetris dynamically extends $g_1$ while keeping peak $v_{C1}$ capped at **6.30 V** and total approach voltage capped at **10.10 V**—the lowest peak voltage of all five controllers.
- **Panel (c) Branch Discharge Currents ($i_{dep,1}..i_{exit,4}$):** Each MOSFET conducts at its branch saturation current ($0.65$ A on B1, $0.35$ A on B2, $0.25$ A on B3) into exit bus B4 ($0.45$ A sink), immediately commutating once capacitor charge drops below $0.5$ V.
- **Panel (d) True Plant Queue vs. Controller Observer:** Confirms tight KCL observer tracking throughout the surge and incident transients.

![Fig. 7.1. Synchronized dual-domain MATLAB waveforms of ICTM-Tetris on Scenario T6 (deterministic surge, 200–400 s): MOSFET gate drive, capacitor voltages, branch currents, and observer tracking.](Results/dual_domain/ICTM_Tetris_T6.png){width=6.0in}

![Fig. 7.2. Synchronized dual-domain MATLAB waveforms of ICTM-Tetris on Scenario T9 (Branch 1 50% capacity incident, 200–400 s, seed 101).](Results/dual_domain/ICTM_Tetris_T9.png){width=6.0in}

## 7.3 Network-Scale KCL Conservation, Delay Lines, and Spill-Back Clamping

Across a multi-junction city network, each road link $e$ acts as a lossless transmission delay line of propagation delay $D_e = L_e / v_e$ terminated by a finite-capacity capacitor $C_e$. Both in the native MATLAB/Simscape single-junction plant ($\max|r| \le 2.22\times 10^{-15}$ A) and the network electrical twin (`blocktetris/circuit.py`), charge obeys Kirchhoff's Current Law to machine precision:

$$z_e(k+1) = z_e(k) + c_{in,e}(k) - c_{out,e}(k)$$

When downstream storage fills toward capacity, three electrical protection layers engage sequentially: (i) the **Zener admission clamp** blocks discharge at $f_e \ge \min(0.95, \lambda_e + 0.05)$; (ii) the **predictive Schmitt-trigger relay** latches at $f_e \ge 0.80$ (or 60 s projection $\ge 0.80$) and propagates back-pressure upstream at $0.5$ attenuation per hop with $-0.02\ \mathrm{s}^{-1}$ soft-start recovery; and (iii) **pressure rerouting** acts as a dynamic parallel impedance divider shifting 50% of compliant current onto lower-pressure corridors.

## 7.4 What the Electrical Analogy Provides and Where It Breaks Down

The electrical analogy supplies conservation discipline (KCL prediction and anti-gating evaluation metrics), protection-first hysteresis/clamping, and transparent diagnostics. It breaks down where human driver routing preferences, finite compliance (50%), discrete lane-changing friction, and sub-lane two-wheeler filtering dominate—which is why ICTM-Tetris is validated across **both** the physical Simscape circuit (`SITRA_S5_Physical.slx`) and the independent microscopic traffic simulator SUMO.

# 8. Simulation Description and Physical Testbed Architecture

This study combines two complementary, fully reproducible simulation testbeds: (i) the **native MATLAB R2026a / Simscape physical electrical circuit testbed** for single-junction SITRA validation (T1–T14 and Stages S5–S7), and (ii) the **Eclipse SUMO v1.28 microscopic traffic testbed** on OpenStreetMap Coimbatore networks (31-signal corridor and 333-signal city).

## 8.1 Physical Simscape Model Architecture (`SITRA_S5_Physical.slx`)

The physical circuit testbed (`SITRA_S5_Physical.slx`, built with Simscape Electrical foundation components and zero behavioral code blocks in the power path) implements the SITRA Junction (three incoming arterial branches $B_1, B_2, B_3$ feeding exit branch $B_4$ toward Goldwins) using four 1 F storage capacitors ($1\ \mathrm{V} \equiv 1\ \mathrm{veh}$, $1\ \mathrm{A} \equiv 1\ \mathrm{veh/s}$), controlled current sources for stochastic arrivals, MOSFET discharge switches with hardware dead-time interlocks, a closed-loop DC-DC buck converter power path, and Stage S6/S7 parasitic ESR and thermal RC models (`S6_S7_parasitics/`). Figs. 8.1–8.3 show the top-level Simscape architecture, power-path schematic, and traffic-equivalent circuit schematic.

![Fig. 8.1. Top-level Simscape physical model architecture (SITRA_S5_Physical.slx) coupling the traffic-equivalent capacitor circuit, gate drive interlocks, and power supply path.](Results/figures/Fig7_Simscape_Top_Schematic.png){width=6.0in}

![Fig. 8.2. Simscape closed-loop buck DC-DC power path with bus under-voltage (UV) and channel over-current (OC) protection.](Results/figures/Fig8_Simscape_Power_Path.png){width=6.0in}

![Fig. 8.3. Simscape physical four-branch capacitor-and-MOSFET traffic circuit (B1–B3 approaches discharging into B4 exit).](Results/figures/Fig9_Simscape_Traffic_Circuit.png){width=6.0in}

## 8.2 MATLAB Benchmark Scenarios (T1–T14)

All five controllers (`SITRA`, `Webster`, `Actuated`, `MaxPressure`, `ICTM_Tetris`) are evaluated natively in MATLAB R2026a (`baselines/run_baseline_comparison.m`, 5 paired seeds `101:105` for stochastic scenarios, deterministic seed `0` for T6) across 14 scenarios: **T1–T4** (Low 0.15, Moderate 0.25, High 0.35, Oversaturated 0.50 veh/s), **T5** (Step demand), **T6–T7** (Part 8 deterministic & Poisson surge 200–400 s), **T8** (Congested start $[25, 15, 10, 0]$ veh), **T9** (50% capacity incident on B1), **T10** (80% blockage & $q_{4,\max}=15$ spill-back on B4), **T11** (Periodic 8-vehicle platoons on B2), **T12** (Stuck sensor on B1, 200–500 s), **T13** (Additive Gaussian sensor noise $\sigma=2$ veh on B1–B3), and **T14** (Signal head stuck off on B3, 300–360 s). Eight dynamic scenarios (T5, T6, T7, T8, T9, T10, T11, T14) are additionally executed through `SITRA_S5_Physical.slx` (**40 physical Simscape simulations**).

## 8.3 SUMO Microscopic Testbed on OpenStreetMap Coimbatore

Network-scale microscopic validation uses **Eclipse SUMO** [34] (v1.28, via `libsumo`) on real street topologies extracted from **OpenStreetMap (OSM)** [35] (`blocktetris/osm_fetch.py`, `city.py`, `sumo_net.py`, left-hand traffic, junction joining within 25 m). Signalized junctions match the electrical twin (OSM-tagged signals plus all $\ge 3$-arm intersections with $\ge 2$ major roads). Two nested networks are evaluated (Fig. 8.4):

- **Peelamedu–Avinashi Corridor (`sumo/peelamedu`):** **31 signalized intersections** and **112 directed edges**.
- **Full Coimbatore City (`sumo/city`):** **333 signalized intersections** and **1,595 directed edges** (bounding box $76.90^\circ$–$77.08^\circ\ \mathrm{E}$, $10.95^\circ$–$11.08^\circ\ \mathrm{N}$, 758.7 km of major roads).

![Fig. 8.4. SUMO road network of Coimbatore (333 signalized intersections, 1,595 edges) with the 31-signal Peelamedu–Avinashi test corridor highlighted in red.](Report/ICTM_Tetris/figures/fig_sumo_map.png){width=5.6in}

## 8.4 Mixed-Traffic Vehicle Classes and Block Weights

Table 8.1 lists the four SUMO vehicle classes, fleet shares, ICTM-Tetris block weights, and Krauss car-following kinematics (`blocktetris/sumo_experiments.py`).

Table 8.1: SUMO mixed-traffic vehicle classes, fleet shares, ICTM-Tetris block weights, and kinematic parameters. Source: `blocktetris/sumo_experiments.py`.

| Vehicle Class | Fleet Share | Block Weight (W) | Length (m) | Min Gap (m) | Max Speed (m/s) | Accel (m/s²) | Decel (m/s²) | Headway $\tau$ (s) |
|---|---|---|---|---|---|---|---|---|
| Motorcycle (`bike`) | 45% | 0.2 | 2.2 | 1.0 | 16.7 | 3.0 | 6.0 | 1.0 |
| Auto-rickshaw (`auto`) | 15% | 0.3 | 3.0 | 1.5 | 13.9 | 1.6 | 4.5 | 1.0 |
| Passenger car (`car`) | 30% | 0.4 | 4.3 | 2.0 | 16.7 | 2.4 | 4.5 | 1.0 |
| Bus / truck (`heavy`) | 10% | 0.9 | 10.0 | 2.5 | 13.9 | 1.0 | 4.0 | 1.2 |

## 8.5 Synthetic Morning-Peak Demand Model and Seven-Event Suite

Trips are generated as inhomogeneous Poisson arrivals between fringe edges weighted by road class and lane count over a 90-minute ($T_H = 5,400$ s) morning peak:

$$\lambda(t) = \lambda_0 \Big[0.7 + 0.9\,\exp\!\Big(-\Big(\frac{t - 2400}{1000}\Big)^2\Big)\Big]$$

The corridor is evaluated at $\lambda_0 = 0.07$ (peak) and $\lambda_0 = 0.10$ (oversaturated) veh/(s·weighted lane), and the full city at $\lambda_0 = 0.03$. Vehicles motionless for 300 s are teleported by SUMO and counted. Table 8.2 lists the seven real-time disruption events injected during minutes 25–45 (unless stated).

Table 8.2: Real-time disruption event suite injected in SUMO. Source: `blocktetris/sumo_experiments.py`.

| Event | SUMO Injection Mechanism | Active Window / Duration |
|---|---|---|
| Normal peak | Baseline morning-peak demand wave $\lambda(t)$ only | Full 90 min (0–5,400 s) |
| Accident | Stopped crash vehicles block all but one lane of the busiest arterial road; speed limit 3.0 m/s | 20 min (25–45 min) |
| Monsoon rain | All vehicle types: car-following headway $\tau \times 1.6$, speed factor $\times 0.8$ | 30 min (25–55 min) |
| Festival surge | Arrival intensity $\lambda(t) \times 2.5$ at the three busiest fringe entry roads | 20 min (25–45 min) |
| VIP closure | Three busiest arterial roads barricaded (0.1 m/s); routing avoids closed edges | 10 min (25–35 min) |
| Signal power failure | Two busiest signalized intersections switched to `off` (give-way rules) | 20 min (25–45 min) |
| CCTV failure | Stop-line cameras at the two busiest junctions set to `dead` | 20 min (25–45 min) |

## 8.6 Sensing Model and Comparative Parity

In SUMO, ICTM-Tetris observes the network solely through faulted 60 m CCTV (8% noise, occlusion, 2% outliers, dead/frozen faults) and 3%-miss neighbour counts, while Max-Pressure and SITRA MPC receive exact lane queues and SUMO Actuated uses its native induction loops. In MATLAB T1–T14, ICTM-Tetris reads only `qSeen` and `info.vehPrev`—never the nominal demand rate supplied to SITRA MPC and Webster. The sensing comparison is therefore conservative against ICTM-Tetris on both testbeds.

# 9. Evaluation Methodology and Validation Criteria

## 9.1 Metrics and Non-Circular Clearance Protocol

- **MATLAB / Simscape Single-Junction Metrics:** Average control delay (s/veh), HCM Level of Service (LOS A–F [8]), network delay, peak approach queue, KCL conservation residual ($\le 10^{-9}$ A gate), physical capacitor tracking error $|v_C - q_{\text{ref}}|$ ($< 1$ mV gate), non-circular twin-run clearance time $t_{\text{clear}}$ (comparing each congested run against its own congestion-free twin), integrated excess vehicle-seconds (`ExcessVehS`), Stage S6 ESR error, and Stage S7 MOSFET junction temperature $T_j$.
- **SUMO Network Metrics:** Mean time loss per vehicle across all scheduled trips (including departure delay and horizon-capped penalties for unfinished and uninserted vehicles), trip completion fraction, gridlock teleports, estimator vs. raw-camera RMSE (W), $\chi^2$ rejected readings, police alerts/dispatches, reroute count, and per-junction CPU runtime.

## 9.2 Tuning vs. Unseen Test Seed Separation and Wilcoxon Protocol

All 13 ICTM-Tetris iterations and ablations were tuned strictly on **SUMO seeds 1–6** (`sumo_tune.py`, 42 runs/variant). Final corridor evaluations use untouched **seeds 11–13** (21 pairs: 7 events $\times$ 3 seeds) and city evaluations use untouched **seeds 11–12** (14 pairs: 7 events $\times$ 2 seeds) under Common Random Numbers (CRN). Pairwise significance is tested via the two-sided **Wilcoxon signed-rank test** [40] ($\alpha = 0.05$).

## 9.3 Baseline Controller Selection Rationale

Table 9.1 documents all baseline controllers evaluated across the MATLAB and SUMO testbeds.

Table 9.1: Baseline controllers evaluated in MATLAB/Simscape and SUMO. All SUMO baselines drive identical `netconvert` phase sets with 3 s amber and 2 s all-red. Source: `baselines/` and `blocktetris/sumo_experiments.py`.

| Controller | Control Logic | Implementation Origin | Sensing Input | Testbeds |
|---|---|---|---|---|
| Fixed-40 / Webster | 40 s cyclic (SUMO); Webster equisaturation (MATLAB) | This study (`bl_ctrl_webster.m`) | None / mean flow | MATLAB + SUMO |
| Actuated | Gap-out actuated with phase skipping | SUMO built-in / `bl_ctrl_actuated.m` | Induction loops | MATLAB + SUMO |
| Max-Pressure | Varaiya [7]: max $\sum(q_{in} - 0.25 n_{out})$ | `bl_ctrl_maxpressure.m` / SUMO | Exact lane counts | MATLAB + SUMO |
| SITRA MPC | Receding-horizon greedy MPC (12–30 s) | `bl_ctrl_sitra.m` / `mpcSignalModel.m` | Exact queues | MATLAB + SUMO |
| SCOOT-like / SCATS-like | Simplified 5-min Webster / DS cycle & split | Simplified re-implementation | Lane entry counts | SUMO corridor |
| ICTM-Tetris | Full v13-final (SUMO); `bl_ctrl_ictm_tetris.m` (MATLAB) | This study | Faulted 60 m CCTV / `qSeen` | MATLAB + Simscape + SUMO |

## 9.4 Pre-Defined Numerical Acceptance Criteria

Table 9.2: Pre-defined numerical acceptance criteria for MATLAB/Simscape and SUMO validation. Source: `run_controllers_on_S5_physical.m` and `Report/ICTM_Tetris/stats.json`.

| ID | Target Hypothesis | Quantitative Pass Condition | Verification Source |
|---|---|---|---|
| AC-1 | H1 (MATLAB T1–T14) | Lowest average delay in $\ge 10/14$ native MATLAB scenarios; KCL residual $\le 10^{-9}$ A | `Results/baselines/baseline_comparison.csv` |
| AC-2 | H1 (Simscape S5–S7) | All 40 Simscape runs track within $< 1$ mV and $\le 1$ s clearance; 0 gate violations; $T_j < 150\ ^\circ\mathrm{C}$ | `Results/S5_physical/controller_clearance_physical.csv` |
| AC-3 | H2 (Corridor 0.07 & 0.10) | Significant ($p < 0.05$) delay reduction vs Actuated & Max-Pressure on unseen seeds 11–13 | `Results/BlockTetris/sumo_peelamedu/` |
| AC-4 | H3 (No-police core) | ICTM-Tetris without police still beats Max-Pressure ($p < 0.05$) at both 0.07 and 0.10 | `Report/ICTM_Tetris/stats.json` |
| AC-5 | H4 (City 333 TLS) | Lowest delay in 7/7 events on 333-signal city (seeds 11–12, $p < 0.05$) without gridlock | `Results/BlockTetris/sumo_city/results_x0.03.json` |
| AC-6 | H5 (Estimator & RT) | Kalman–Huber RMSE < raw camera at both demands; decision latency $< 10$ ms/junction | `Report/ICTM_Tetris/stats.json` |

# 10. Empirical Results and Physical Circuit Verification

## Results Roadmap

Table 10.1 maps all fourteen empirical results (**R1–R14**) spanning native MATLAB R2026a benchmarks, physical Simscape circuit runs, Stage S6/S7 parasitics, and microscopic SUMO corridor and full-city evaluations.

Table 10.1: Roadmap of empirical results R1–R14. Source: `Results/baselines/`, `Results/S5_physical/`, and `Report/ICTM_Tetris/stats.json`.

| Result | Title | Testbed | Tables & Figures | Headline Finding |
|---|---|---|---|---|
| R1 | Native MATLAB Benchmark (T1–T14, 5 Controllers) | MATLAB R2026a (`baselines/`) | Table 10.2, Fig. 10.1 | ICTM-Tetris wins 13/14 scenarios; KCL residual $\le 2.22\times 10^{-15}$ A |
| R2 | Simscape Physical Circuit (`SITRA_S5_Physical.slx`) | Simscape DAE (40 runs) | Table 10.3, Fig. 10.2 | 1.50–8.00 µV tracking error; 0.0 s clearance mismatch; Platoon B2 135 s vs 181 s Actuated |
| R3 | MATLAB Electrical, Interlock & Stage S6/S7 Parasitics | MATLAB + Simscape (T6) | Table 10.4, Figs. 10.3–10.4 | Lowest peak queue (10.10 V), 0 gate violations, ESR comp err $4.44\times 10^{-13}$ mV, $T_j=40.90\ ^\circ\mathrm{C}$ |
| R4 | Electrical-Twin Corridor (Caveated) | KCL fluid circuit (36 junc) | Table 10.5, Fig. 10.5 | 2.3–3.7$\times$ margins NOT claimed as headline (split-phasing baseline artefact) |
| R5 | SUMO Corridor — Peak Demand (0.07) | SUMO 31 TLS, seeds 11–13 | Table 10.6, Fig. 10.6 | 423 s vs 487 s MP (-13.1%) and 502 s Actuated (-15.7%) |
| R6 | SUMO Corridor — Oversaturated (0.10) | SUMO 31 TLS, seeds 11–13 | Table 10.7, Fig. 10.7 | 785 s vs 880 s MP (-10.8%) and 878 s Actuated (-10.6%); best in 7/7 |
| R7 | Paired Statistics & Without-Police Check | Wilcoxon signed-rank (n=21) | Tables 10.8–10.10 | All $p < 0.001$; without police still -7.2% (0.07) and -8.3% (0.10) vs MP |
| R8 | Full Coimbatore City Network (333 TLS) | SUMO 333 TLS, seeds 11–12 | Tables 10.11–10.12, Fig. 10.8 | 283 s vs 417 s Actuated (-32%, 14/14, $p<0.001$); best in 7/7 |
| R9 | Component Ablation Study | Tuning seeds 1–6 (n=42) | Table 10.13, Fig. 10.9 | Isolates estimator, rerouting, prediction, police, and HOL contributions |
| R10 | Design Lineage v1–v13 & Failed Ideas | Tuning seeds 1–6 (n=42) | Fig. 10.10 | Documents progression 491 $\to$ 433 s and rejected v8/v9 mechanisms |
| R11 | Robust 60 m CCTV Estimator Accuracy | SUMO corridor test seeds | Table 10.14, Fig. 10.11 | Cuts RMSE from 12.5 W to 7.4 W at 0.10; rejects 9008 outliers/run |
| R12 | Police, Rerouting, Completion & Teleports | SUMO corridor & city | Table 10.15 | Rate-limited alerts (2.7 / 7.7), highest completion, lowest teleports |
| R13 | Computational Runtime & Scalability | Single CPU core (Python) | Table 10.16 | ~0.12 ms/junction, 12 $\mu$s/lane; ~5 ms/step (corridor), ~45 ms/step (city) |
| R14 | Comparison with Literature Benchmarks | Published adaptive/RL studies | Table 10.17 | Competitive 11–32% gains with zero training and realistic faulted sensing |

## 10.1 Result R1: Native MATLAB Queue Dynamics, Total Queue Response, and KCL Conservation (Scenario T6)

Executing ICTM-Tetris natively in MATLAB R2026a (`baselines/bl_ctrl_ictm_tetris.m` via `run_ictm_tetris_full_matlab_suite.m`) on the 600-second Part 8 deterministic surge (Scenario T6: B1 demand triples from $0.10$ to $0.30\ \mathrm{veh/s}$ during 200–400 s) confirms that ICTM-Tetris achieves the **lowest average approach queue (4.63 veh)**, **lowest peak approach queue (10.10 veh)**, and **lowest peak Branch-1 queue (6.30 veh)** of all five controllers (Fig. 10.1, Fig. 10.2), while maintaining Kirchhoff mass-conservation residuals below **$3.89\times 10^{-16}$ A** throughout the 600 s transient (Fig. 10.3).

![Fig. 10.1. ICTM-Tetris approach queue dynamics (q1–q4) under the 200–400 s Part 8 demand surge (Scenario T6, native MATLAB R2026a).](Results/ICTM_MATLAB/fig_10_1_approach_queues.png){width=6.0in}

### Evaluation Block: Fig. 10.1

- **Figure and Caption:** Fig. 10.1. ICTM-Tetris approach queue dynamics under Scenario T6 surge.
- **Axes:** x: simulation time (0–600 s); y: queue length (veh = capacitor voltage V), linear scale.
- **Legend:** q1 (B1 Hope College, red), q2 (B2 Kalapatti, blue), q3 (B3 Airport, green), q4 (B4 Goldwins exit, purple dashed), shaded 200–400 s surge window.
- **What the Graph Shows:** Per-approach queue trajectories of ICTM-Tetris during nominal, surge, and recovery intervals.
- **Where It Comes From:** `run_ictm_tetris_full_matlab_suite.m` and `baselines/bl_ctrl_ictm_tetris.m`.
- **Where It Sits in Power Flow:** Layer L4 ICTM-Tetris placement logic on Layer L1 MATLAB plant.
- **Why It Has This Shape:** Because c-mu scoring prioritizes the high-capacity B1 branch (0.65 veh/s) as soon as surge arrivals build, B1 never exceeds 6.30 veh while B2 and B3 remain tightly bounded below 4.5 veh.


![Fig. 10.2. Total approach queue response Q_B1..B3(t) across all five controllers on Scenario T6 (native MATLAB R2026a).](Results/ICTM_MATLAB/fig_10_2_total_queue.png){width=6.0in}

### Evaluation Block: Fig. 10.2

- **Figure and Caption:** Fig. 10.2. Total approach queue response across all five controllers on Scenario T6.
- **Axes:** x: simulation time (0–600 s); y: cumulative approach queue Q_B1..B3 (veh), linear scale.
- **Legend:** SITRA MPC (purple, Peak 14.79), Webster (grey, Peak 24.12), Actuated (green, Peak 13.74), Max-Pressure (orange, Peak 11.24), ICTM-Tetris (thick black, Peak 10.10, Avg 4.63).
- **What the Graph Shows:** Direct time-domain surge containment comparison across all five MATLAB controllers under identical deterministic arrivals.
- **Where It Comes From:** `run_ictm_tetris_full_matlab_suite.m`.
- **Where It Sits in Power Flow:** Layer L4 multi-controller comparison on Layer L1 MATLAB plant; Layer L5 queue trajectory.
- **Why It Has This Shape:** ICTM-Tetris maintains the lowest queue envelope throughout the 200–400 s surge and settles cleanly after t = 400 s, cutting peak queue by 31.7% vs SITRA MPC and 58.1% vs Webster.


![Fig. 10.3. Kirchhoff mass-conservation residual across the 600-second T6 simulation under ICTM-Tetris (Max = 3.89e-16 A).](Results/ICTM_MATLAB/fig_10_3_kcl_residual.png){width=6.0in}

### Evaluation Block: Fig. 10.3

- **Figure and Caption:** Fig. 10.3. Kirchhoff mass-conservation residual for ICTM-Tetris on Scenario T6.
- **Axes:** x: simulation time (0–600 s); y: max absolute KCL residual (veh/s = A).
- **Legend:** Black trace: instantaneous maximum branch conservation residual.
- **What the Graph Shows:** Machine-precision numerical conservation of vehicle charge across all four junction branches.
- **Where It Comes From:** `run_ictm_tetris_full_matlab_suite.m`.
- **Where It Sits in Power Flow:** Layer L1 conservation law verification.
- **Why It Has This Shape:** Residuals remain at IEEE-754 double-precision rounding noise (<= 3.89e-16 A), confirming zero mass/charge creation or loss.


## 10.2 Result R2: Discrete Semiconductor Switching Equivalence & 5 µs Hardware Dead-Time (Part 9 / Part C)

Re-integrating the traffic plant directly from ICTM-Tetris's binary MOSFET gate signals $g_1(t), g_2(t), g_3(t)$ (Fig. 10.4, 84 switching transitions, 0 shoot-through overlaps) yields **exact mathematical equivalence** (`Max Error = 0.00e+00 veh`, Fig. 10.5) to the fluid traffic model. Feeding ICTM-Tetris's phase transition sequence into the native Simulink `SITRA_Deadtime_Testbench.slx` (Fig. 10.5b) verifies that the $5\ \mu\mathrm{s}$ hardware dead-time interlock enforces zero simultaneous gate conduction (`Overlap Violations = 0`).

![Fig. 10.4. ICTM-Tetris discrete semiconductor switching state trajectories (g1, g2, g3) across 600 s on Scenario T6 (84 transitions, 0 shoot-through).](Results/ICTM_MATLAB/fig_10_4_switching_states.png){width=6.0in}

![Fig. 10.5. ICTM-Tetris fluid model vs. discrete MOSFET switched queue equivalence on Scenario T6 (Max Error = 0.00e+00 veh).](Results/ICTM_MATLAB/fig_10_5_model_vs_switching.png){width=6.0in}

![Fig. 10.6. Native Simulink Part C 5-microsecond hardware dead-time interlock verification (SITRA_Deadtime_Testbench.slx, 0 overlap violations).](Results/ICTM_MATLAB/fig_10_5b_deadtime_5us.png){width=6.0in}

### Evaluation Block: Figs. 10.4–10.6

- **Figure and Caption:** Figs. 10.4, 10.5, and 10.6. Discrete MOSFET switching states, model-vs-switching equivalence, and 5 us dead-time interlock.
- **Axes:** x: time (0–600 s in Figs. 10.4–10.5; 80–240 us in Fig. 10.6); y: binary gate state (0/1) and queue error (veh).
- **Legend:** g1 (red/blue), g2 (blue/red), g3 (green); fluid model (blue) vs discrete switched (red dashed).
- **What the Graph Shows:** Exact isomorphism between ICTM-Tetris traffic phases and non-overlapping power-electronic MOSFET gate drives.
- **Where It Comes From:** `run_ictm_tetris_full_matlab_suite.m` and `SITRA_Deadtime_Testbench.slx`.
- **Where It Sits in Power Flow:** Layer L4 switching commands into Layer L1 semiconductor interlock.
- **Why It Has This Shape:** Every phase transition passes through a mandatory clearance gap, producing 0.00 veh model-to-switching error and zero shoot-through overlap.


## 10.3 Result R3: Native MATLAB Benchmark Across All 14 Scenarios (T1–T14)

Running all five controllers natively in MATLAB R2026a (`baselines/run_baseline_comparison.m`, passing the frozen Part 8 integration gate at $7.216\times 10^{-16}$ residual) confirms that **ICTM-Tetris achieves the lowest average control delay in 13 of 14 scenarios** (Table 10.2, Fig. 10.7, Fig. 10.8, Fig. 10.14). Every ICTM-Tetris number matches the Python port (`Results/BlockTetris/sitra/results.json`) to $\le 0.002\%$, with KCL conservation residuals $\le 2.22\times 10^{-15}$ A.

Table 10.2: Native MATLAB R2026a benchmark results across scenarios T1–T14 (5 controllers: AvgDelay [s/veh] and HCM LOS; best per scenario in bold). Source: `Results/baselines/baseline_comparison.csv`.

| ID | Scenario | SITRA MPC | Webster | Actuated | Max-Pressure | ICTM-Tetris | ICTM KCL Res. (A) |
|---|---|---|---|---|---|---|---|
| T1 | Low | 17.34 (B) | 16.45 (B) | 11.73 (B) | 13.93 (B) | **11.48 (B)** | 2.22e-16 |
| T2 | Moderate | 25.59 (C) | 26.77 (C) | 17.85 (B) | 25.41 (C) | **17.55 (B)** | 5.33e-16 |
| T3 | High | 60.71 (E) | 62.21 (E) | 40.29 (D) | 64.94 (E) | **36.50 (D)** | 1.20e-15 |
| T4 | Oversaturated | 136.97 (F) | 128.38 (F) | 107.52 (F) | 130.92 (F) | **97.40 (F)** | 2.22e-15 |
| T5 | Step demand | 42.48 (D) | 46.34 (D) | 29.30 (C) | 45.27 (D) | **27.33 (C)** | 8.22e-16 |
| T6 | Part 8 surge (deterministic) | 24.28 (C) | 34.81 (C) | 17.23 (B) | 20.05 (C) | **16.17 (B)** | 3.89e-16 |
| T7 | Part 8 surge (Poisson) | 28.82 (C) | 37.39 (D) | 20.43 (C) | 25.09 (C) | **16.59 (B)** | 6.22e-16 |
| T8 | Congested start | 73.89 (E) | 83.83 (F) | 51.51 (D) | 74.75 (E) | **50.06 (D)** | 1.51e-15 |
| T9 | Incident B1 | 30.80 (C) | 37.20 (D) | 19.61 (B) | 28.87 (C) | **18.24 (B)** | 5.33e-16 |
| T10 | Blockage B4 (spill-back) | 34.00 (C) | 34.03 (C) | **21.99 (C)** | 30.06 (C) | 22.35 (C) | 8.02e-16 |
| T11 | Platoon B2 | 51.66 (D) | 63.70 (E) | 42.29 (D) | 51.75 (D) | **32.57 (C)** | 1.42e-15 |
| T12 | Sensor stuck B1 | 25.81 (C) | 26.77 (C) | 23.97 (C) | 43.08 (D) | **21.59 (C)** | 9.77e-16 |
| T13 | Sensor noise B1-B3 | 21.55 (C) | 26.77 (C) | 27.01 (C) | 29.91 (C) | **20.37 (C)** | 4.22e-16 |
| T14 | Signal stuck off B3 | 29.60 (C) | 29.77 (C) | 21.65 (C) | 31.47 (C) | **19.52 (B)** | 5.33e-16 |

![Fig. 10.7. Native MATLAB benchmark (T1–T4): average control delay vs. demand intensity (log scale) with HCM LOS A–F bands across all five controllers.](Results/ICTM_MATLAB/fig_10_6_delay_vs_demand.png){width=6.0in}

### Evaluation Block: Fig. 10.7

- **Figure and Caption:** Fig. 10.7. Average control delay vs. demand intensity across T1–T4 (log scale).
- **Axes:** x: total entering demand (0.15–0.50 veh/s); y: average control delay (s/veh), logarithmic scale.
- **Legend:** SITRA MPC (purple), Webster (grey), Actuated (green), Max-Pressure (orange), ICTM-Tetris (black); horizontal dashed HCM LOS thresholds.
- **What the Graph Shows:** Delay scaling across under-saturated to oversaturated demand regimes for all five MATLAB controllers.
- **Where It Comes From:** `run_ictm_tetris_full_matlab_suite.m` from `Results/baselines/baseline_results.mat`.
- **Where It Sits in Power Flow:** Layer L4 control comparison on Layer L1 MATLAB plant; Layer L5 HCM LOS metric.
- **Why It Has This Shape:** ICTM-Tetris stays strictly below every baseline across all four demand points, widening its lead under high (36.5 vs 40.3 s) and oversaturated (97.4 vs 107.5 s) demand.


![Fig. 10.8. Native MATLAB congestion clearance time comparison across overload scenarios T5–T8 (5 controllers, mean +/- std, NC = not cleared).](Results/ICTM_MATLAB/fig_10_7_clearance_T5_T8.png){width=6.0in}

![Fig. 10.9. Native MATLAB disturbance and fault injection clearance comparison across scenarios T9–T14 (5 controllers).](Results/ICTM_MATLAB/fig_10_14_injection_clearance_T9_T14.png){width=6.0in}

### Evaluation Block: Figs. 10.8 and 10.9

- **Figure and Caption:** Figs. 10.8 & 10.9. Native MATLAB twin-run clearance times across overload (T5–T8) and fault-injection (T9–T14) scenarios.
- **Axes:** x: scenario ID (T5–T8 in Fig. 10.8; T9–T14 in Fig. 10.9); y: mean clearance time (s) with +/- 1 SD error bars.
- **Legend:** SITRA MPC (purple), Webster (grey), Actuated (green), Max-Pressure (orange), ICTM-Tetris (black); red NC = not cleared.
- **What the Graph Shows:** Recovery speed of all five MATLAB controllers after demand steps, surges, incidents, spill-back, platoons, sensor faults, and signal-off faults.
- **Where It Comes From:** `Results/baselines/baseline_comparison.csv` and `run_ictm_tetris_full_matlab_suite.m`.
- **Where It Sits in Power Flow:** Layer L4 fault resilience on Layer L1 MATLAB plant; Layer L5 twin-run clearance metric.
- **Why It Has This Shape:** ICTM-Tetris clears T7 Poisson surge fastest (33.3 s vs 82.5 s Actuated), clears 4/5 seeds on T11 Platoon B2, and leads T14 Signal-off B3 (142.2 s vs 189.8 s Actuated) via its 3-step no-flow fault detector.


## 10.4 Result R4: Physical Simscape Circuit Tracking Fidelity & 40-Run Clearance (`SITRA_S5_Physical.slx`)

Executing ICTM-Tetris directly on the physical Simscape differential-algebraic circuit (`SITRA_S5_Physical.slx`, zero behavioral code blocks in physical subsystems) confirms microvolt-level tracking across all four branches (**Max $|v_C - q_{ref}| = 1.50\ \mu\mathrm{V}$**, Figs. 10.10–10.11). Extending `run_controllers_on_S5_physical.m` to all five controllers across 8 dynamic scenarios (**40 physical Simscape simulations**, Table 10.3, Fig. 10.12) confirms **1.30–8.00 $\mu$V** tracking error and **0.0 s** clearance discrepancy in 40/40 runs, with ICTM-Tetris clearing physical Platoon B2 in **135 s** (excess 584.6 vs 1,362.5 veh·s Actuated) and Signal stuck off B3 in **59 s** (vs 159 s Actuated).

![Fig. 10.10. Physical Simscape capacitor voltages (solid) vs. ICTM-Tetris discrete queue reference (dotted) on Scenario T6 (Max Err = 1.50 uV).](Results/ICTM_MATLAB/fig_10_8_simscape_vc_vs_qref.png){width=6.0in}

![Fig. 10.11. Physical Simscape voltage tracking error |v_C - q_ref| across all four branches under ICTM-Tetris (Max = 1.50 uV < 1000 uV gate).](Results/ICTM_MATLAB/fig_10_9_simscape_tracking_error.png){width=6.0in}

### Evaluation Block: Figs. 10.10 and 10.11

- **Figure and Caption:** Figs. 10.10 & 10.11. Physical Simscape capacitor voltage tracking fidelity for ICTM-Tetris on Scenario T6.
- **Axes:** x: time (0–600 s); y: capacitor voltage v_C (V = veh) in Fig. 10.10; tracking error (uV) in Fig. 10.11.
- **Legend:** C_B1 (red), C_B2 (blue), C_B3 (green), C_B4 (purple); dotted black reference q_ref.
- **What the Graph Shows:** Exact physical circuit fidelity of the 1 F Simscape capacitor network driven by ICTM-Tetris gate waveforms.
- **Where It Comes From:** `run_ictm_tetris_full_matlab_suite.m` on `SITRA_S5_Physical.slx`.
- **Where It Sits in Power Flow:** Layer L1 physical Simscape DAE solver driven by Layer L4 ICTM-Tetris.
- **Why It Has This Shape:** Physical capacitor integration matches the discrete queue model within 1.50 uV—nearly three orders of magnitude below the 1 mV acceptance threshold.


Table 10.3: All 40 physical Simscape circuit simulations (`SITRA_S5_Physical.slx`, 5 controllers $\times$ 8 scenarios). NC = Not Cleared within horizon. Source: `Results/S5_physical/controller_clearance_physical.csv`.

| Scenario | Controller | Model Clear (s) | Circuit Clear (s) | Max $|v_C - q_{ref}|$ | ExcessVehS | Peak $Q$ (V) |
|---|---|---|---|---|---|---|
| Step demand | SITRA MPC | NC | NC | 2.50 µV | 4719.0 | 37.30 |
| Step demand | Webster | NC | NC | 3.50 µV | 5812.3 | 39.60 |
| Step demand | Actuated | NC | NC | 3.00 µV | 2921.9 | 32.50 |
| Step demand | Max-Pressure | NC | NC | 3.00 µV | 4543.8 | 32.25 |
| Step demand | **ICTM-Tetris** | NC | NC | 3.00 µV | 2070.0 | 25.00 |
| Part 8 surge (deterministic) | SITRA MPC | 106 | 106 | 1.30 µV | 305.6 | 14.79 |
| Part 8 surge (deterministic) | Webster | NC | NC | 1.40 µV | 1867.2 | 24.12 |
| Part 8 surge (deterministic) | Actuated | 63 | 63 | 1.35 µV | 181.4 | 13.74 |
| Part 8 surge (deterministic) | Max-Pressure | NC | NC | 1.50 µV | 412.0 | 11.24 |
| Part 8 surge (deterministic) | **ICTM-Tetris** | 79 | 79 | 1.50 µV | 250.3 | 10.10 |
| Part 8 surge (Poisson) | SITRA MPC | 99 | 99 | 3.00 µV | 268.3 | 11.75 |
| Part 8 surge (Poisson) | Webster | 50 | 50 | 2.60 µV | 193.9 | 15.05 |
| Part 8 surge (Poisson) | Actuated | 46 | 46 | 2.85 µV | 141.0 | 11.35 |
| Part 8 surge (Poisson) | Max-Pressure | NC | NC | 2.55 µV | 504.6 | 9.15 |
| Part 8 surge (Poisson) | **ICTM-Tetris** | 0 | 0 | 3.30 µV | 144.7 | 9.80 |
| Congested start | SITRA MPC | 648 | 648 | 2.50 µV | 11842.7 | 51.80 |
| Congested start | Webster | 661 | 661 | 2.50 µV | 14046.6 | 57.85 |
| Congested start | Actuated | 517 | 517 | 2.45 µV | 9525.7 | 51.80 |
| Congested start | Max-Pressure | 647 | 647 | 2.55 µV | 11229.1 | 51.80 |
| Congested start | **ICTM-Tetris** | 526 | 526 | 2.60 µV | 9238.1 | 51.80 |
| Incident B1 | SITRA MPC | 0 | 0 | 2.50 µV | 4.6 | 13.50 |
| Incident B1 | Webster | 12 | 12 | 2.50 µV | 9.6 | 12.17 |
| Incident B1 | Actuated | 0 | 0 | 2.45 µV | 26.6 | 11.00 |
| Incident B1 | Max-Pressure | 79 | 79 | 2.45 µV | 135.6 | 10.00 |
| Incident B1 | **ICTM-Tetris** | 249 | 249 | 2.85 µV | 65.9 | 10.90 |
| Blockage B4 (spill-back) | SITRA MPC | 298 | 298 | 2.65 µV | 592.6 | 13.50 |
| Blockage B4 (spill-back) | Webster | 81 | 81 | 2.50 µV | 234.9 | 12.00 |
| Blockage B4 (spill-back) | Actuated | 64 | 64 | 2.45 µV | 130.8 | 11.00 |
| Blockage B4 (spill-back) | Max-Pressure | 73 | 73 | 2.45 µV | 305.1 | 10.70 |
| Blockage B4 (spill-back) | **ICTM-Tetris** | 65 | 65 | 2.50 µV | 318.8 | 10.90 |
| Platoon B2 | SITRA MPC | NC | NC | 8.00 µV | 2570.2 | 28.70 |
| Platoon B2 | Webster | 283 | 283 | 8.00 µV | 4095.6 | 36.60 |
| Platoon B2 | Actuated | 181 | 181 | 8.00 µV | 1362.5 | 23.25 |
| Platoon B2 | Max-Pressure | 232 | 232 | 8.00 µV | 1766.1 | 24.15 |
| Platoon B2 | **ICTM-Tetris** | 135 | 135 | 8.00 µV | 584.6 | 19.75 |
| Signal stuck off B3 | SITRA MPC | 288 | 288 | 3.40 µV | 582.6 | 13.50 |
| Signal stuck off B3 | Webster | 57 | 57 | 2.70 µV | 146.8 | 12.00 |
| Signal stuck off B3 | Actuated | 159 | 159 | 2.45 µV | 559.8 | 11.00 |
| Signal stuck off B3 | Max-Pressure | 302 | 302 | 2.25 µV | 1238.1 | 13.20 |
| Signal stuck off B3 | **ICTM-Tetris** | 59 | 59 | 2.60 µV | 407.0 | 10.90 |

![Fig. 10.12. Physical Simscape circuit (SITRA_S5_Physical.slx, 40 runs): (a) integrated excess vehicle-seconds (log scale) and (b) twin-run circuit clearance times across all five controllers.](Report/ICTM_Tetris/figures/fig_matlab_s5_clearance.png){width=6.0in}

### Evaluation Block: Fig. 10.12

- **Figure and Caption:** Fig. 10.12. Physical Simscape circuit excess queue and clearance times across 40 simulations.
- **Axes:** x: dynamic scenario (8 scenarios); y: (a) excess vehicle-seconds (log), (b) circuit clearance time (s).
- **Legend:** SITRA MPC (purple), Webster (grey), Actuated (green), Max-Pressure (orange), ICTM-Tetris (black); red NC = not cleared.
- **What the Graph Shows:** Physical capacitor-voltage clearance performance of ICTM-Tetris and all four baselines on SITRA_S5_Physical.slx.
- **Where It Comes From:** `run_controllers_on_S5_physical.m` and `Results/S5_physical/controller_clearance_physical.csv`.
- **Where It Sits in Power Flow:** Layer L4 gate waveforms driving Layer L1 physical Simscape electrical circuit; Layer L5 twin-run clearance metric.
- **Why It Has This Shape:** Physical circuit clearance matches model clearance identically in 40/40 runs, with ICTM-Tetris cutting Platoon B2 excess queue by 57% and Signal-off B3 clearance by 63% vs Actuated.


## 10.5 Result R5: Simscape Power Distribution Path, Stage S6/S7 Parasitics, and MATLAB Runtime

Running `SITRA_S5_Physical.slx` with `Power_Path` active (Fig. 10.13) verifies full AC-to-DC power conditioning: 230 V AC mains steps down through the transformer and diode bridge to a **47.07 V** DC-link, regulated by the closed-loop buck converter to **23.99 V** (bounds `[22.25, 25.94] V`, strictly inside $\pm 10\%$ of 24 V) while driving 1.0 A MOSFET signal-head channels and blocking the injected illegal dual-green `[1,1,0]` fault at $0.62$–$0.64$ s to 0 A (`Dual-On Samples = 0`).

Table 10.4 and Figs. 10.14–10.15 confirm that under ICTM-Tetris's 84 phase switches on Scenario T6, Stage S6 active ESR compensation removes the 3.25 mV nominal ($5\ \mathrm{m}\Omega$) and 6.50 mV EoL ($10\ \mathrm{m}\Omega$) drop down to **$4.44\times 10^{-13}$ mV**, while Stage S7 MOSFET junction temperature equilibrates at **$40.90\ ^\circ\mathrm{C}$** ($>109\ ^\circ\mathrm{C}$ below the $150\ ^\circ\mathrm{C}$ silicon limit). Measured MATLAB `tic/toc` execution time for a full 600-step T6 simulation is **8.04 ms** (**0.0134 ms/step**) for ICTM-Tetris—faster than SITRA MPC (**12.34 ms**).

![Fig. 10.13. Simscape power distribution path transient: 230 V AC -> 47.07 V DC-Link -> 23.99 V closed-loop buck bus and MOSFET signal-head currents with illegal dual-green interlock blocking.](Results/ICTM_MATLAB/fig_10_11_power_path_transient.png){width=6.0in}

### Evaluation Block: Fig. 10.13

- **Figure and Caption:** Fig. 10.13. Simscape Power Path voltage regulation and MOSFET channel shoot-through protection.
- **Axes:** x: time (0–0.7 s); y: DC-link and buck bus voltages (V) top; signal-head channel currents (A) bottom.
- **Legend:** DC-link (blue), regulated 24 V bus (red), I_ch1..3 (blue/orange/green), shaded illegal dual-green window (0.62–0.64 s).
- **What the Graph Shows:** Physical power-supply stability under dynamic channel switching and hardware rejection of an illegal simultaneous green command.
- **Where It Comes From:** `run_ictm_tetris_full_matlab_suite.m` on `SITRA_S5_Physical.slx`.
- **Where It Sits in Power Flow:** Layer L2/L3 power conditioning and hardware conflict interlock.
- **Why It Has This Shape:** Closed-loop PI buck regulation holds the 24 V bus at 23.99 V mean across 1 A load steps, while the hardware interlock clamps illegal dual-green current to 0 A.


Table 10.4: Native MATLAB electrical conservation, interlock, Simscape S5 tracking, and Stage S6/S7 parasitic & thermal verification across all five controllers on Scenario T6. Source: `Results/S5_physical/ictm_tetris_electrical_suite.csv`.

| Controller | Avg $Q$ (V) | Peak $Q$ (V) | Peak B1 (V) | Max KCL (A) | Gate Viol. | Switches | S5 Err | ESR Nom/EoL (mV) | Comp Err (mV) | Peak $T_j$ |
|---|---|---|---|---|---|---|---|---|---|---|
| SITRA MPC | 6.96 | 14.79 | 12.30 | 7.22e-16 | 0 | 91 | 1.30 µV | 3.25 / 6.50 | 8.88e-13 | 40.90 °C |
| Webster | 9.97 | 24.12 | 22.45 | 1.42e-15 | 0 | 66 | 1.40 µV | 3.25 / 6.50 | 8.88e-13 | 40.90 °C |
| Actuated | 4.94 | 13.74 | 12.00 | 7.22e-16 | 0 | 76 | 1.35 µV | 3.25 / 6.50 | 4.44e-13 | 40.90 °C |
| Max-Pressure | 5.75 | 11.24 | 7.70 | 3.89e-16 | 0 | 88 | 1.50 µV | 3.25 / 6.50 | 8.88e-13 | 40.90 °C |
| **ICTM-Tetris** | 4.63 | 10.10 | 6.30 | 3.89e-16 | 0 | 84 | 1.50 µV | 3.25 / 6.50 | 4.44e-13 | 40.90 °C |

![Fig. 10.14. Stage S6 (ICTM-Tetris, T6): Branch-1 capacitor terminal voltage under nominal (5 mOhm) and degraded EoL (10 mOhm) ESR with active sensor compensation.](Results/S6_S7/S6_ICTM_Tetris_parasitics.png){width=5.8in}

![Fig. 10.15. Stage S7 (ICTM-Tetris, T6): MOSFET conduction/switching power dissipation and TO-263/D2PAK junction thermal equilibrium.](Results/S6_S7/S7_ICTM_Tetris_thermal.png){width=5.8in}

### Evaluation Block: Figs. 10.14 and 10.15

- **Figure and Caption:** Figs. 10.14 & 10.15. Stage S6 capacitor ESR compensation and Stage S7 MOSFET thermal equilibrium under ICTM-Tetris switching.
- **Axes:** x: simulation time (0–600 s); y: capacitor voltage (V) / ESR drop (mV) in Fig. 10.14; power (W) / temperature (°C) in Fig. 10.15.
- **Legend:** Raw terminal (red), compensated sensor (blue dashed), qRef (black dotted); nominal vs EoL ESR; P_cond (blue), P_sw (red), T_j (red) vs 150 °C limit.
- **What the Graph Shows:** Physical non-ideal capacitor and semiconductor behavior when driven by ICTM-Tetris's 84 phase switches on Scenario T6.
- **Where It Comes From:** `run_ictm_tetris_electrical_suite.m` and `Results/S5_physical/ictm_tetris_electrical_suite.csv`.
- **Where It Sits in Power Flow:** Layer L1 hardware parasitics and thermal envelope under Layer L4 ICTM-Tetris gate drive.
- **Why It Has This Shape:** Active ESR subtraction removes the 3.25–6.50 mV resistive drop to machine precision, and low switching frequency keeps MOSFET thermal rise below 1 °C above cabinet ambient.


## 10.6 Result R6: Electrical-Twin Network Results (With Split-Phasing Caveat)

Before porting to SUMO, Block-Tetris versions v1–v7-final were prototyped on a 36-junction KCL-conserving electrical twin of the Peelamedu–Avinashi corridor (`Results/BlockTetris/realtime/`, 4 seeds, 7 events). Table 10.5 and Fig. 10.5 report those results for completeness.

Table 10.5: Electrical-twin corridor mean delay per unit of traffic (s), 4 seeds. **Caveat: baselines used split phasing; these 2.3–3.7$\times$ margins are NOT headline results.** Source: `Results/BlockTetris/realtime/results_3.json`.

| Event | Fixed-40 | SCOOT-like | SCATS-like | Actuated | Max-Pressure | Fixed + police | BT v3 | BT v7 | BT v7-final |
|---|---|---|---|---|---|---|---|---|---|
| Normal peak | 570 | 489 | 737 | 483 | 699 | 452 | 190 | 185 | 187 |
| Accident | 623 | 609 | 761 | 557 | 770 | 512 | 203 | 207 | **198** |
| Monsoon rain | 619 | 601 | 857 | 552 | 727 | 494 | 248 | **228** | 233 |
| Festival surge | 841 | 792 | 996 | 782 | 1027 | 688 | 352 | 367 | **343** |
| VIP closure | 741 | 739 | 776 | 623 | 873 | 662 | 233 | **202** | 205 |
| Signal power failure | 518 | 636 | 644 | 537 | 819 | 600 | 227 | 214 | **178** |
| CCTV failure | 570 | 489 | 737 | 483 | 699 | 452 | 197 | 194 | **192** |

> **Important methodological caveat:** The 2.3–3.7$\times$ delay reductions in Table 10.5 are **not** claimed as headline results because the electrical-twin baselines ran split phasing (one arm at a time) while Block-Tetris chose among all 53 maximal conflict-free movement sets. The SUMO evaluation below (Results R5–R8) gives every controller identical `netconvert` phase sets and is the authoritative network comparison.

![Fig. 10.16. Electrical-twin corridor mean delay by event (v7-final developmental study; split-phasing baselines — see caveat).](Results/BlockTetris/BUNDLE/figures/realtime_FINAL__rt1_delay_by_event.png){width=6.0in}

### Evaluation Block: Fig. 10.16

- **Figure and Caption:** Fig. 10.16. Electrical-twin corridor mean delay by event across 9 controllers.
- **Axes:** x: real-time disruption event (7 events); y: mean delay per unit of traffic (s), linear scale.
- **Legend:** Fixed-40, SCOOT-like, SCATS-like, Actuated, Max-Pressure, Fixed + police, BT v3, BT v7, and BT v7-final.
- **What the Graph Shows:** Developmental performance of Block-Tetris v3–v7-final on the 36-junction KCL electrical twin prior to SUMO porting.
- **Where It Comes From:** `blocktetris/realtime_experiments.py` and `Results/BlockTetris/realtime/results_3.json`.
- **Where It Sits in Power Flow:** Layer L4 control logic evaluated on the Layer L1 fluid electrical twin; Layer L5 delay metric.
- **Why It Has This Shape:** The 2.3–3.7x gap reflects both spill-back relay protection and the structural split-phasing advantage, motivating the equal-phase-set SUMO validation that follows.


## 10.7 Result R7: SUMO Corridor at Peak Demand (0.07)

On the authoritative SUMO Peelamedu–Avinashi corridor (31 signals, identical `netconvert` phase sets, unseen test seeds 11–13) at peak demand ($\lambda_0 = 0.07$), ICTM-Tetris achieves the lowest mean vehicle time loss (**423 s**) against **487 s** for Max-Pressure (-13.1%), **502 s** for SUMO built-in Actuated (-15.7%), **647 s** for SCATS-like, **668 s** for SITRA MPC (-36.6%), **866 s** for Fixed-40 (-51.1%), and **912 s** for SCOOT-like (Table 10.6, Fig. 10.17). ICTM-Tetris wins **6 of 7 events**, losing only **festival surge** (+2.7% vs Max-Pressure: 664 vs 647 s).

Table 10.6: SUMO Peelamedu–Avinashi corridor (31 signals), peak demand $\lambda_0 = 0.07$, unseen test seeds 11–13. Mean time loss per vehicle (s); best per event in bold. Source: `Results/BlockTetris/sumo_peelamedu/results_x0.07.json`.

| Event | Fixed-40 | SITRA MPC | SCOOT-like | SCATS-like | Actuated | Max-Pressure | ICTM-Tetris |
|---|---|---|---|---|---|---|---|
| Normal peak | 804 | 537 | 822 | 554 | 386 | 389 | **360** |
| Accident | 887 | 664 | 950 | 652 | 515 | 500 | **445** |
| Monsoon rain | 874 | 664 | 890 | 624 | 526 | 458 | **434** |
| Festival surge | 1054 | 911 | 1146 | 866 | 652 | **647** | 664 |
| VIP closure | 840 | 664 | 878 | 623 | 488 | 519 | **401** |
| Signal power failure | 799 | 673 | 879 | 641 | 561 | 507 | **320** |
| CCTV failure | 804 | 559 | 822 | 570 | 386 | 389 | **338** |
| **Mean** | 866 | 668 | 912 | 647 | 502 | 487 | **423** |

![Fig. 10.17. SUMO Peelamedu–Avinashi corridor at peak demand (0.07), unseen test seeds 11–13: mean time loss per vehicle across all seven real-time events.](Results/BlockTetris/BUNDLE/figures/sumo_peelamedu__sumo1_delay_by_event_x0.07.png){width=6.0in}

### Evaluation Block: Fig. 10.17

- **Figure and Caption:** Fig. 10.17. SUMO corridor mean time loss by event at peak demand (0.07).
- **Axes:** x: real-time event (7 events); y: mean time loss per vehicle (s), linear scale.
- **Legend:** Fixed-40, SITRA MPC, SCOOT-like, SCATS-like, Actuated, Max-Pressure, and Block-Tetris / ICTM-Tetris variants.
- **What the Graph Shows:** Per-event microscopic delay comparison at peak corridor demand (0.07) with equal phase sets.
- **Where It Comes From:** `blocktetris/sumo_experiments.py` and `Results/BlockTetris/sumo_peelamedu/results_x0.07.json`.
- **Where It Sits in Power Flow:** Layer L4 control + Layer L3 robust estimation on Layer L1 SUMO plant; Layer L5 time-loss metric.
- **Why It Has This Shape:** ICTM-Tetris wins 6 of 7 events via discharge-driven phase termination, Zener exit clamping, and pressure rerouting; only the concentrated festival surge saturates parallel alternatives.


## 10.8 Result R8: SUMO Corridor under Oversaturated Demand (0.10)

Under oversaturated corridor demand ($\lambda_0 = 0.10$, test seeds 11–13), ICTM-Tetris achieves the lowest delay in **all 7 of 7 events** (Table 10.7, Fig. 10.18), recording a mean of **785 s** against **878 s** for Actuated (-10.6%) and **880 s** for Max-Pressure (-10.8%).

Table 10.7: SUMO Peelamedu–Avinashi corridor (31 signals), oversaturated demand $\lambda_0 = 0.10$, unseen test seeds 11–13. Mean time loss per vehicle (s); best per event in bold. Source: `Results/BlockTetris/sumo_peelamedu/results_x0.1.json`.

| Event | Fixed-40 | SITRA MPC | SCOOT-like | SCATS-like | Actuated | Max-Pressure | ICTM-Tetris |
|---|---|---|---|---|---|---|---|
| Normal peak | 1070 | 909 | 1193 | 857 | 744 | 753 | **690** |
| Accident | 1145 | 1019 | 1253 | 982 | 860 | 877 | **804** |
| Monsoon rain | 1146 | 988 | 1212 | 967 | 850 | 802 | **761** |
| Festival surge | 1460 | 1331 | 1581 | 1287 | 1171 | 1169 | **1077** |
| VIP closure | 1111 | 974 | 1190 | 960 | 848 | 914 | **800** |
| Signal power failure | 1149 | 1054 | 1242 | 1013 | 927 | 894 | **683** |
| CCTV failure | 1070 | 906 | 1193 | 920 | 744 | 753 | **678** |
| **Mean** | 1165 | 1026 | 1266 | 998 | 878 | 880 | **785** |

![Fig. 10.18. SUMO Peelamedu–Avinashi corridor: side-by-side comparison of mean time loss per vehicle across seven real-time events at (a) peak demand 0.07 and (b) oversaturated demand 0.10 (unseen test seeds 11–13).](Report/ICTM_Tetris/figures/fig_corridor_events.png){width=6.0in}

### Evaluation Block: Fig. 10.18

- **Figure and Caption:** Fig. 10.18. SUMO corridor mean time loss at both peak (0.07) and oversaturated (0.10) demand.
- **Axes:** x: real-time event (7 events); y: mean time loss per vehicle (s), linear scale (two stacked panels).
- **Legend:** Fixed-40 (grey), SITRA MPC (purple), Actuated (green), Max-Pressure (orange), ICTM-Tetris (black).
- **What the Graph Shows:** Comparative robustness of the five headline controllers as corridor load scales from peak to oversaturation.
- **Where It Comes From:** `blocktetris/report_stats.py` from `Results/BlockTetris/sumo_peelamedu/results_x0.07.json` and `results_x0.1.json`.
- **Where It Sits in Power Flow:** Layer L4 control + Layer L3 estimation on Layer L1 SUMO plant; Layer L5 time-loss metric.
- **Why It Has This Shape:** Under 0.10 oversaturation, 40–58% of trips cannot finish within 90 min, yet ICTM-Tetris's Zener clamp, predictive relay, and rerouting prevent spill-back lockups, winning 7/7 events.


## 10.9 Result R9: Paired Statistical Significance and Without-Police Analysis

Tables 10.8–10.10 confirm that every corridor comparison against all six baselines—as well as ICTM-Tetris with police disabled—is statistically significant on unseen test seeds 11–13 ($n = 21$ pairs). Without police, ICTM-Tetris still reduces delay by **7.2%** (0.07, p = 0.002) and **8.3%** (0.10, p < 0.001) relative to Max-Pressure.

Table 10.8: Paired Wilcoxon signed-rank tests on the corridor at peak demand 0.07 ($n = 21$ pairs). Source: `Report/ICTM_Tetris/stats.json`.

| ICTM-Tetris vs. | Paired Wins | Change in Mean Delay | Wilcoxon $p$-value |
|---|---|---|---|
| Fixed-40 | 21 / 21 | -51.1% | p < 0.001 |
| SITRA MPC | 21 / 21 | -36.6% | p < 0.001 |
| SCOOT-like | 21 / 21 | -53.6% | p < 0.001 |
| SCATS-like | 21 / 21 | -34.6% | p < 0.001 |
| Actuated | 19 / 21 | -15.7% | p < 0.001 |
| Max-Pressure | 19 / 21 | -13.1% | p < 0.001 |
| BT v7-final | 19 / 21 | -10.9% | p < 0.001 |
| BT v12 | 18 / 21 | -8.4% | p < 0.001 |

Table 10.9: Paired Wilcoxon signed-rank tests on the corridor at oversaturated demand 0.10 ($n = 21$ pairs). Source: `Report/ICTM_Tetris/stats.json`.

| ICTM-Tetris vs. | Paired Wins | Change in Mean Delay | Wilcoxon $p$-value |
|---|---|---|---|
| Fixed-40 | 21 / 21 | -32.6% | p < 0.001 |
| SITRA MPC | 21 / 21 | -23.5% | p < 0.001 |
| SCOOT-like | 21 / 21 | -38.0% | p < 0.001 |
| SCATS-like | 21 / 21 | -21.4% | p < 0.001 |
| Actuated | 21 / 21 | -10.6% | p < 0.001 |
| Max-Pressure | 21 / 21 | -10.8% | p < 0.001 |
| BT v7-final | 19 / 21 | -6.5% | p < 0.001 |
| BT v12 | 19 / 21 | -6.2% | p < 0.001 |

Table 10.10: Paired test-seed verification of core ICTM-Tetris without police and standalone pressure rerouting ($n = 21$ pairs). Source: `Report/ICTM_Tetris/stats.json`.

| Comparison (Unseen Test Seeds 11–13) | Demand 0.07 (Wins, Change, $p$) | Demand 0.10 (Wins, Change, $p$) |
|---|---|---|
| ICTM-Tetris (no police) vs. Max-Pressure | 18/21, -7.2%, p = 0.002 | 21/21, -8.3%, p < 0.001 |
| ICTM-Tetris (no police) vs. Actuated | 19/21, -10.0%, p < 0.001 | 21/21, -8.0%, p < 0.001 |
| BT v7-final + reroute vs. BT v7-final | 18/21, -3.5%, p < 0.001 | 18/21, -1.9%, p = 0.001 |

## 10.10 Result R10: Full Coimbatore City Network (333 Signals)

On the full 333-signal Coimbatore network (demand 0.03, unseen seeds 11–12, 14 paired runs), ICTM-Tetris achieves the lowest delay in **all 7 of 7 events** (Table 10.11) and wins **14 of 14 paired runs** against every baseline (Table 10.12, $p < 0.001$): **283 s** vs **417 s** for Actuated (**-32%**), **450 s** for SITRA MPC (-37%), **567 s** for Max-Pressure (-50%), and **634 s** for Fixed-40 (-55%). Because Max-Pressure gridlocks city-wide (364 teleports/run vs 39 for Actuated), the **−32% margin vs Actuated** is the conservative headline.

Table 10.11: SUMO full Coimbatore city network (333 signals), demand 0.03, unseen seeds 11–12. Mean time loss per vehicle (s); best per event in bold. Source: `Results/BlockTetris/sumo_city/results_x0.03.json`.

| Event | Fixed-40 | SITRA MPC | Actuated | Max-Pressure | ICTM-Tetris |
|---|---|---|---|---|---|
| Normal peak | 615 | 428 | 404 | 553 | **264** |
| Accident | 639 | 464 | 416 | 544 | **274** |
| Monsoon rain | 632 | 452 | 436 | 571 | **322** |
| Festival surge | 682 | 468 | 438 | 614 | **301** |
| VIP closure | 638 | 477 | 431 | 602 | **285** |
| Signal power failure | 615 | 444 | 392 | 534 | **247** |
| CCTV failure | 615 | 414 | 404 | 553 | **290** |
| **Mean** | 634 | 450 | 417 | 567 | **283** |

Table 10.12: Paired Wilcoxon signed-rank tests on the full 333-signal Coimbatore city network ($n = 14$ pairs). Source: `Report/ICTM_Tetris/stats.json`.

| ICTM-Tetris vs. | Paired Wins | Change in Mean Delay | Wilcoxon $p$-value |
|---|---|---|---|
| Fixed-40 | 14 / 14 | -55.3% | p < 0.001 |
| SITRA MPC | 14 / 14 | -37.0% | p < 0.001 |
| Actuated | 14 / 14 | -32.1% | p < 0.001 |
| Max-Pressure | 14 / 14 | -50.1% | p < 0.001 |

![Fig. 10.19. Full Coimbatore city network (333 signals, demand 0.03, unseen seeds 11–12): mean time loss per vehicle across all seven real-time events.](Report/ICTM_Tetris/figures/fig_city_events.png){width=6.0in}

### Evaluation Block: Fig. 10.19

- **Figure and Caption:** Fig. 10.19. Full Coimbatore city network mean time loss by event (333 signals).
- **Axes:** x: real-time event (7 events); y: mean time loss per vehicle (s), linear scale.
- **Legend:** Fixed-40 (grey), SITRA MPC (purple), Actuated (green), Max-Pressure (orange), ICTM-Tetris (black).
- **What the Graph Shows:** City-wide delay performance across 333 signalized intersections under seven real-time events.
- **Where It Comes From:** `blocktetris/sumo_experiments.py --name city` and `Results/BlockTetris/sumo_city/results_x0.03.json`.
- **Where It Sits in Power Flow:** Layer L4 network control and Layer L3 estimation across 333 junctions; Layer L5 time-loss metric.
- **Why It Has This Shape:** Abundant parallel city routes amplify pressure rerouting while light-traffic signal-off and perimeter metering prevent the lockup that causes 364 teleports/run under Max-Pressure.


## 10.11 Result R11: Component Ablation Analysis (Tuning Seeds 1–6)

Table 10.13 and Fig. 10.20 isolate every subsystem's contribution on tuning seeds 1–6 (42 runs/variant, demand 0.07): realistic cameras without estimation cost +57 s (491 $\to$ 548 s), the Kalman–Huber estimator recovers nearly the entire gap (476 vs 468 s oracle), rerouting saves 9–11 s, v4/v6 prediction saves 10 s, police saves 18 s (concentrated in dark signals), and v3 HOL attribution saves a final 12 s (445 $\to$ 433 s).

Table 10.13: Full ablation and version comparison on tuning seeds 1–6 (42 runs/variant, SUMO corridor, demand 0.07, mean time loss in s). Source: `Results/BlockTetris/sumo_tune/jobs/` and `Report/ICTM_Tetris/stats.json`.

| Variant | Mean | Normal peak | Accident | Monsoon rain | Festival surge | VIP closure | Signal power failure | CCTV failure |
|---|---|---|---|---|---|---|---|---|
| Max-Pressure (reference) | 498 | 391 | 506 | 481 | 674 | 499 | 547 | 391 |
| Actuated (SUMO built-in) | 514 | 391 | 527 | 529 | 675 | 508 | 576 | 391 |
| BT v7-final (perfect queue view) | 491 | 393 | 472 | 515 | 660 | 475 | 537 | 387 |
| BT v7-final on real cameras, no estimator | 548 | 443 | 540 | 538 | 731 | 551 | 603 | 432 |
| BT v7-final + pressure rerouting | 482 | 386 | 452 | 501 | 650 | 472 | 522 | 389 |
| BT v9 (+ dynamic green, rerouting) | 514 | 425 | 500 | 505 | 720 | 477 | 556 | 418 |
| BT v9 without rerouting | 536 | 432 | 520 | 518 | 733 | 541 | 580 | 424 |
| BT v10 without rerouting | 511 | 410 | 506 | 495 | 698 | 510 | 557 | 404 |
| BT v10 (+ signal-off, block area) | 500 | 408 | 480 | 486 | 690 | 490 | 550 | 398 |
| BT v10 on real cameras, no estimator | 515 | 426 | 516 | 510 | 692 | 485 | 564 | 408 |
| BT v11 (real cameras + estimator) | 504 | 425 | 487 | 487 | 684 | 469 | 558 | 418 |
| BT v12 (v11 without dynamic green) | 476 | 394 | 467 | 464 | 651 | 454 | 520 | 380 |
| BT v12 with perfect camera | 468 | 388 | 455 | 464 | 633 | 457 | 511 | 368 |
| BT v12b (+ discharge learning, smart alerts) | 475 | 391 | 469 | 465 | 643 | 447 | 523 | 386 |
| BT v13 without police | 463 | 377 | 448 | 463 | 630 | 426 | 523 | 374 |
| BT v13 without predictive relay / travel-time fusion | 455 | 390 | 467 | 473 | 653 | 468 | 352 | 380 |
| BT v13 without special mode | 442 | 372 | 459 | 467 | 625 | 470 | 331 | 370 |
| BT v13 (full integration, before HOL) | 445 | 387 | 447 | 460 | 630 | 473 | 342 | 373 |
| **ICTM-Tetris** (v13 + head-of-line) | 433 | 376 | 452 | 449 | 633 | 422 | 336 | 362 |

![Fig. 10.20. Component ablation on tuning seeds 1–6 (42 runs/variant); vertical dashed line marks exact-sensing Max-Pressure (498 s).](Report/ICTM_Tetris/figures/fig_ablation.png){width=6.0in}

### Evaluation Block: Fig. 10.20

- **Figure and Caption:** Fig. 10.20. Component ablation of ICTM-Tetris on tuning seeds 1–6.
- **Axes:** y: ablated controller variant; x: mean time loss per vehicle (s), linear scale.
- **Legend:** Black: ICTM-Tetris; light blue: ablated variants; orange bar and dashed line: Max-Pressure.
- **What the Graph Shows:** Marginal delay cost incurred when each architectural subsystem is removed.
- **Where It Comes From:** `blocktetris/sumo_tune.py` and `Results/BlockTetris/sumo_tune/jobs/*.pkl`.
- **Where It Sits in Power Flow:** Layer L4 architectural design and Layer L3 sensing ablation.
- **Why It Has This Shape:** Every retained subsystem shifts mean delay monotonically below Max-Pressure (498 s), with robust estimation, dark-signal police recovery, v4/v6 prediction, and HOL attribution providing the largest gains.


## 10.12 Result R12: Design Lineage (v1–v13) and Rejected Ideas (v8, v9)

Figure 10.21 records the chronological trajectory from v7-final (491 s) to ICTM-Tetris (433 s), explicitly documenting the two rejected ideas: default v8 weight-unit back-pressure (overfit seeds 1–3, lost on test seeds; restricted to special mode) and v9 statistics-timed dynamic green (regressed tuning mean to 514 s; removing it in v12 dropped delay 504 $\to$ 476 s).

![Fig. 10.21. Chronological design lineage from v7-final through ICTM-Tetris on tuning seeds 1–6 across all seven events, including the rejected v9 dynamic-green regression.](Report/ICTM_Tetris/figures/fig_lineage.png){width=6.0in}

### Evaluation Block: Fig. 10.21

- **Figure and Caption:** Fig. 10.21. Chronological design lineage from v7-final to ICTM-Tetris.
- **Axes:** y: controller version in chronological order; x: mean time loss per vehicle (s), linear scale.
- **Legend:** Orange: Max-Pressure; green: Actuated; light blue: intermediate Block-Tetris versions; black: ICTM-Tetris.
- **What the Graph Shows:** Chronological progression of delay across iterations v7-final through v13-final, preserving negative results.
- **Where It Comes From:** `blocktetris/sumo_tune.py` and `Report/ICTM_Tetris/stats.json`.
- **Where It Sits in Power Flow:** Layer L4 iterative engineering across tuning rounds.
- **Why It Has This Shape:** Non-monotonic bars reflect transparent evidence-based pruning: realistic cameras (+57 s) and v9 dynamic green (+23 s) regressed delay before estimation, v12 pruning, tau learning, v13 integration, and HOL drove delay down to 433 s.


## 10.13 Result R13: Robust 60 m CCTV Queue Estimator Accuracy

Table 10.14 and Fig. 10.22 show that `RobustQueueEstimator` cuts oversaturated 60 m camera RMSE from **12.46 W** to **7.38 W** (−40.8%) while rejecting **9008** bad outlier frames per 90-minute run.

Table 10.14: Per-lane queue estimation accuracy of ICTM-Tetris on unseen test seeds (mean per 90-min run). Source: `Report/ICTM_Tetris/stats.json`.

| Metric | Corridor Peak (0.07) | Corridor Oversat (0.10) | Full City (0.03) |
|---|---|---|---|
| Robust estimator lane-queue RMSE (W) | 6.17 | 7.38 | 1.73 |
| Raw 60 m camera lane-queue RMSE (W) | 7.65 | 12.46 | 2.11 |
| RMSE reduction vs. raw camera (%) | -19.4% | -40.8% | -17.9% |
| Outlier readings rejected by $\chi^2$ gate ($\nu^2/S > 9$) | 6718 | 9008 | 2206 |

![Fig. 10.22. Lane-queue RMSE (W): raw 60 m CCTV camera readings vs. ICTM-Tetris robust Kalman–Huber estimator at corridor peak (0.07) and oversaturated (0.10) demand.](Report/ICTM_Tetris/figures/fig_estimator.png){width=4.8in}

### Evaluation Block: Fig. 10.22

- **Figure and Caption:** Fig. 10.22. Lane-queue estimation RMSE: raw 60 m camera vs. robust estimator.
- **Axes:** x: corridor demand regime (0.07 and 0.10); y: lane-queue RMSE (W), linear scale.
- **Legend:** Light blue: raw 60 m camera; orange: ICTM-Tetris robust Kalman–Huber estimator.
- **What the Graph Shows:** Queue estimation error reduction achieved by KCL prediction, chi-square gating, Huber weighting, and lower-bound updates.
- **Where It Comes From:** `blocktetris/sumo_estimator.py` and `Report/ICTM_Tetris/stats.json`.
- **Where It Sits in Power Flow:** Layer L2 imperfect sensing into Layer L3 state estimation.
- **Why It Has This Shape:** At demand 0.10, queues extend beyond the 60 m camera view, driving raw RMSE to 12.5 W; KCL neighbour counts and lower-bound updates preserve the hidden queue tail, cutting RMSE to 7.4 W.


## 10.14 Result R14: Police Failsafe, Rerouting Counts, Completion, and Teleports

Table 10.15: ICTM-Tetris operational telemetry on unseen test seeds (mean per 90-min run). Source: `Report/ICTM_Tetris/stats.json`.

| Operational Quantity | Corridor Peak (0.07) | Corridor Oversat (0.10) | Full City (0.03) |
|---|---|---|---|
| Police alerts raised (rate-limited) | 2.7 | 7.7 | 6.2 |
| Officer dispatches executed (pool = 3) | 2.8 | 3.1 | 3.8 |
| Vehicles dynamically rerouted (50% compliance) | 678 | 2413 | 146 |
| Scheduled trips completed within 90 min | 75% | 60% | 56% |
| Stuck vehicles removed by SUMO (teleports) | 12 | 57 | 35 |

## 10.15 Result R15: Computational Runtime and Real-Time Feasibility (MATLAB & Python/SUMO)

Table 10.16: Measured computational runtime of ICTM-Tetris in native MATLAB R2026a (`tic/toc`, 600-step T6) and Python/SUMO (single CPU core). Source: `Results/ICTM_MATLAB/matlab_runtime_and_power.csv` and `Report/ICTM_Tetris/ictm_sections.md`.

| Computation Scope | Measured Latency | Share of 1.0 s Control Step | Real-Time Margin |
|---|---|---|---|
| MATLAB R2026a T6 (600 steps): ICTM-Tetris vs. SITRA MPC | 8.04 ms (0.0134 ms/step) vs. 12.34 ms | 0.0013% | $> 74,000\times$ |
| Python/SUMO single junction decision (scoring + triggers + alert) | ~0.12 ms | 0.012% | $> 8,000\times$ |
| Python/SUMO single lane Kalman–Huber estimation step | ~0.012 ms (12 $\mu$s) | 0.0012% | $> 80,000\times$ |
| Peelamedu–Avinashi corridor (31 signals + estimation) | ~5 ms | 0.5% | $200\times$ |
| Full Coimbatore city (333 signals, linear scaling) | ~45 ms | 4.5% | $> 20\times$ |

## 10.16 Result R16: Comparison with Published Literature Benchmarks

Table 10.17: Contextual comparison of ICTM-Tetris against published adaptive, back-pressure, and RL signal control studies. Source: Literature synthesis [2], [3], [7], [19], [21], [38], [39] and `Report/ICTM_Tetris/stats.json`.

| Controller / Study | Network Scale | Sensing Assumed | Training Needed | Reported Delay Reduction vs. Baseline |
|---|---|---|---|---|
| SCATS / SCOOT [2], [3] | City corridors | Induction loops | Field calibration | 10–20% vs fixed-time plans |
| SURTRAC [38] | 9–50 intersections | Upstream detectors | None (scheduling) | ~25–40% vs fixed-time in Pittsburgh pilot |
| Varaiya Max-Pressure [7] | Synthetic / urban grids | Exact lane queues | None | 10–35% vs fixed-time; throughput-optimal in infinite storage |
| PressLight / CoLight / GPLight [19], [21], [22] | 16–196 intersections (RESCO [39]) | Exact lane queues | Extensive offline RL | 5–25% vs Max-Pressure / Actuated on clean benchmarks |
| **ICTM-Tetris (This Study)** | SITRA Simscape + Coimbatore 31 & 333 TLS | Faulted 60 m CCTV + counts | None (rule-based) | 13/14 MATLAB wins; 13.1%/10.8% vs MP, 15.7%/10.6% vs Actuated (corridor); 32% vs Actuated (city) |

# 11. Final Evaluation

## 11.1 Objectives Achievement Matrix

Table 11.1: Project objectives achievement matrix for ICTM-Tetris across MATLAB/Simscape and SUMO. Source: `Results/baselines/`, `Results/S5_physical/`, and `Report/ICTM_Tetris/stats.json`.

| # | Objective | Acceptance Criterion | Committed Evidence | Achieved? |
|---|---|---|---|---|
| 1 | Native MATLAB T1–T14 benchmark | Lowest delay in $\ge 10/14$ scenarios; KCL $\le 10^{-9}$ A | Table 10.2: 13/14 wins; KCL $\le 2.22\times 10^{-15}$ A | Yes |
| 2 | Physical Simscape S5–S7 verification | 40 runs $<1$ mV err, 0 gate violations, $T_j < 150\ ^\circ\mathrm{C}$ | Tables 10.3–10.4: 1.30–8.00 µV, 0 violations, $T_j=40.90\ ^\circ\mathrm{C}$ | Yes |
| 3 | Outperform Actuated & Max-Pressure (corridor) | Lower mean delay, $p < 0.05$, unseen seeds 11–13 | Tables 10.8–10.9: -15.7%/-10.6% vs Actuated; -13.1%/-10.8% vs MP | Yes |
| 4 | Verify core gain without police | Significant gain ($p < 0.05$) with police disabled | Table 10.10: -7.2% (0.07) / -8.3% (0.10) vs MP | Yes |
| 5 | Robustness across 7 real-time events & 60 m CCTV | Best/near-best in all 7 events; RMSE < raw camera | Best 6/7 (0.07), 7/7 (0.10), 7/7 (city); RMSE 7.4 vs 12.5 W | Yes |
| 6 | Scale to full city within real-time budget | 333 signals, $<1$ s step, beats baselines ($p<0.05$) | Tables 10.11, 10.16: -32% vs Actuated (14/14); 0.12 ms/junction | Yes |
| 7 | Validate on real field traffic counts / pilot | Measured OD calibration or live pilot junction | Deferred to staged roadmap (Section 13) | Not yet |

## 11.2 Headline Answer to Research Questions and Hypotheses H1–H5

**Headline Answer:** Executed natively in MATLAB R2026a & Simscape (`SITRA_S5_Physical.slx`) and validated microscopically in SUMO v1.28 on OpenStreetMap Coimbatore with equal phase sets for all controllers, **ICTM-Tetris** wins **13 of 14** MATLAB single-junction scenarios (1.50–8.00 $\mu$V physical capacitor tracking, 0 shoot-through violations, $T_j = 40.90\ ^\circ\mathrm{C}$), reduces corridor mean vehicle time loss by **13.1%** vs Max-Pressure and **15.7%** vs Actuated at peak demand (423 s vs 487 s and 502 s, $p < 0.001$), by **10.8%** and **10.6%** under oversaturation (785 s vs 880 s and 878 s, 21/21 wins), and by **32%** vs Actuated on the full 333-signal city network (283 s vs 417 s, 14/14 wins, best in 7/7 events). Hypotheses **H1–H5** are all supported in simulation.

## 11.3 Why ICTM-Tetris Wins, and Where It Is Weakest

ICTM-Tetris wins through four coupled mechanisms: (1) physics-driven discharge-current green termination ($2\times$ rolling re-placement); (2) proactive spill-back prevention via $(1-f_e^2)$ exit damping, Zener admission clamping, and predictive Schmitt-trigger relays; (3) exploitation of spare parallel city routes via pressure rerouting; and (4) graceful fault degradation via Kalman–Huber estimation and dark-signal police recovery. Its single weakest case is the **peak-demand festival surge (0.07)**, where delay is **664 s** vs **647 s** for Max-Pressure (**+2.7%**) because concentrated entry surges saturate adjacent alternate routes, leaving every controller bounded by raw bottleneck saturation flow.

# 12. Discussion: Threats to Validity and Safety Governance

## 12.1 Threats to Validity

1. **Synthetic demand:** Origin–destination patterns, volumes, and the 45/15/30/10% vehicle mix are synthetic; absolute delays are not field predictions for Coimbatore and only relative comparisons are claimed.
2. **Inferred signal layout:** OpenStreetMap tags only 20 signals city-wide (3 on the corridor); the remaining signalized junctions are inferred from road classes.
3. **Tuning asymmetry:** ICTM-Tetris was refined over 13 versions on seeds 1–6 while baselines used published or SUMO-default parameters. Separate test seeds eliminate seed-level overfitting but not potential scenario-level overfitting; untouched public benchmarks (RESCO) and tuned-baseline parity are required (Sections 13.1–13.2).
4. **Lane-based SUMO vs. lane-less Indian mixed traffic:** SUMO enforces lane-based car-following rather than continuous two-wheeler lateral filtering, and pedestrians are unmodeled (proxied only by the 120 s service guarantee).
5. **Behavioural compliance and officer assumptions:** 50% rerouting compliance and 3 officers arriving in 5 min materially affect incident delays (though Table 10.10 confirms ICTM-Tetris still beats Max-Pressure by 7.2–8.3% without police).
6. **Oversaturated city runs and Max-Pressure gridlock:** Only 45–56% of city trips finish within 90 min across all controllers and Max-Pressure gridlocks (364 teleports/run), making the −32% margin vs Actuated an upper bound pending city ablations.
7. **Electrical-twin split-phasing caveat:** The 2.3–3.7$\times$ margins of Table 10.5 stem from split-phased baselines and are excluded from headline claims.
8. **Single microscopic simulator:** All microscopic results come from SUMO v1.28; cross-checking in VISSIM or Aimsun would strengthen external validity.

## 12.2 Safety, Ethics, and Fail-Safe Governance

In field deployment, ICTM-Tetris operates strictly as a phase-request layer above a certified hardware Conflict Monitor Unit (CMU) enforcing minimum greens and 5 s dead-time interlocks independently of software; enforces a 120 s service-wait fairness bound; reverts deterministically to KCL neighbour prediction on dead cameras and local actuated/fixed plans on communication loss; logs every police alert with plain-language justification for human-in-the-loop oversight; and requires only anonymized vehicle-class counts without ANPR or personal tracking.

# 13. Future Scope and Validation Roadmap

1. **Public benchmark (RESCO [39]):** Evaluate frozen ICTM-Tetris on Cologne and Ingolstadt networks, first reproducing published fixed, actuated, and Max-Pressure baselines.
2. **Baseline tuning parity:** Tune Max-Pressure and SUMO Actuated parameters on seeds 1–6 with the same search budget used for ICTM-Tetris.
3. **Real CCTV counts and sub-lane calibration:** Calibrate OD demand, `SL2015` sub-lane filtering, and pedestrian crossings from 5 Coimbatore junctions.
4. **Hardware-in-the-loop (HIL):** Run the 0.12 ms/junction core on an edge controller wired to a physical CMU against live SUMO.
5. **Staged pilot deployment plan:** Table 13.1 defines the five-stage go/no-go roadmap from RESCO to supervised single-junction operation.

Table 13.1: Staged validation and field-pilot deployment roadmap for ICTM-Tetris. Source: `Report/ICTM_Tetris/ictm_sections.md` (Section 13.6).

| Stage | Milestone | Scope & Method | Exit / Go-No-Go Gate |
|---|---|---|---|
| Stage 1 | RESCO Public Benchmark | Evaluate frozen ICTM-Tetris on Cologne & Ingolstadt [39] with baseline tuning parity | Reproduce baselines within 2%; beat tuned MP & Actuated ($p < 0.05$) |
| Stage 2 | Coimbatore Field Calibration | Calibrate OD, sub-lane filtering, and pedestrians from 5-junction CCTV counts | Link volume GEH $< 5$ at $\ge 85\%$ of approaches |
| Stage 3 | Hardware-in-the-Loop (HIL) | Run ICTM-Tetris on edge controller + physical CMU against live SUMO | Zero conflict violations; 99.99th-pct step $< 100$ ms |
| Stage 4 | Shadow-Mode Field Trial | Connect live 60 m CCTV at 1 junction; log recommendations alongside live cabinet | Estimator RMSE $< 15\%$ of manual count; 0 unsafe requests over 14 days |
| Stage 5 | Supervised Single-Junction Pilot | Enable live ICTM-Tetris control with traffic-police supervision and hardware CMU | Measured before–after travel-time reduction; zero safety incidents |

# 14. Conclusion

This report presented the unified power-electronic modeling, native **MATLAB R2026a / Simscape** physical circuit verification, and **SUMO v1.28** network-scale validation of **ICTM-Tetris**. Implemented natively in `baselines/bl_ctrl_ictm_tetris.m` and executed across 40 physical Simscape circuit simulations (`SITRA_S5_Physical.slx`) plus Stage S6/S7 parasitic tests, ICTM-Tetris achieved the lowest average delay in **13 of 14** MATLAB benchmark scenarios, tracked physical capacitor voltages within **1.50–8.00 $\mu$V** with zero shoot-through violations and $T_j = 40.90\ ^\circ\mathrm{C}$, and cut physical Platoon B2 excess queue by 57% versus Actuated. Scaled to the real OpenStreetMap Coimbatore network in SUMO with equal phase sets and faulted 60 m CCTV, ICTM-Tetris reduced mean vehicle time loss by **13.1%** vs Max-Pressure and **15.7%** vs Actuated on the 31-signal corridor at peak demand (423 s vs 487 s and 502 s, $p < 0.001$), by **10.8%** and **10.6%** under oversaturation (785 s vs 880 s and 878 s, 21/21 wins), and by **32%** vs Actuated on the full 333-signal city network (283 s vs 417 s, 14/14 wins, best in 7/7 events), while cutting oversaturated 60 m camera RMSE from **12.5 W** to **7.4 W** at **~0.12 ms/junction**. Public RESCO benchmarking, real CCTV calibration, HIL verification, and a shadow-mode single-junction pilot form the defined path to deployment.

# End Matter and Declarations

## Data and Code Availability Statement

All MATLAB/Simscape models (`SITRA_S5_Physical.slx`, `baselines/`, `S6_S7_parasitics/`), Python/SUMO code (`blocktetris/`), OpenStreetMap data (`data/osm/`), committed results (`Results/`), and report builders are available in the GitHub repository (`siddu1004/power_systems_electronic_circuit_design_of_traffic_systems`, branch `ccr-27f50ecb-k5rs69`). Exact reproduction commands are listed in Appendix B.

## Author Contributions (CRediT Statement)

- **Sai [Author Name Placeholder]:** Conceptualization, Methodology, Software (MATLAB/Simscape & Python/SUMO), Validation, Formal Analysis, Investigation, Data Curation, Writing — Original Draft, Visualization.
- **Co-Author [Name Placeholder]:** Conceptualization, Methodology, Supervision, Validation, Writing — Review & Editing.

## Declaration of Competing Interests

The authors declare that they have no known competing financial interests or personal relationships that could have appeared to influence the work reported in this technical report.

## Declaration of Generative AI and AI-Assisted Technologies

The ICTM-Tetris algorithm code, MATLAB/Simscape integration scripts, SUMO experiment harness, statistical analysis, figures, explainer video, and report assembly were developed with the assistance of AI coding assistants under the direction and verification of the authors, who take full responsibility for all design decisions, simulation results, and interpretation.

# References

[1] F. V. Webster, "Traffic signal settings," Road Research Technical Paper No. 39, Road Research Laboratory, Her Majesty's Stationery Office (HMSO), London, UK, 1958.

[2] A. G. Sims and K. W. Dobinson, "The Sydney coordinated adaptive traffic (SCAT) system philosophy and benefits," *IEEE Transactions on Vehicular Technology*, vol. 29, no. 2, pp. 130–137, May 1980, doi: 10.1109/T-VT.1980.23833.

[3] P. B. Hunt, D. I. Robertson, R. D. Bretherton, and R. I. Winton, "SCOOT – a traffic responsive method of coordinating signals," Transport and Road Research Laboratory (TRRL) Report LR1014, Crowthorne, Berkshire, UK, 1981.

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

[16] S. Di Cairano and M. E. R. Tseng, "Model predictive control for urban traffic signals with stability guarantees," in *Proceedings of the SIAM Conference on Control and Its Applications (CT23)*, Philadelphia, PA, 2023, pp. 64–71, doi: 10.1137/1.9781611977776.9.

[17] J. Park, T. Liu, C. Wang, H. Wang, Q. Wang, and Z. P. Jiang, "Traffic signal control for large-scale urban traffic networks: Real-world experiments using vision-based sensors," in *Proceedings of the 18th IEEE International Conference on Control & Automation (ICCA)*, Reykjavik, Iceland, 2024, pp. 282–287, doi: 10.1109/ICCA62789.2024.10591878.

[18] T. Le, H. L. Vu, Y. Nazarathy, B. Vo, and S. T. Hoogendoorn, "Linear-quadratic model-predictive control for urban traffic networks," *Transportation Research Part C: Emerging Technologies*, vol. 36, pp. 498–512, Nov. 2013, doi: 10.1016/j.trc.2013.07.009.

[19] H. Wei, C. Chen, G. Zheng, K. Wu, V. Gayah, K. Xu, and Z. Li, "PressLight: Learning max pressure control to coordinate traffic signals in arterial network," in *Proceedings of the 25th ACM SIGKDD International Conference on Knowledge Discovery & Data Mining (KDD '19)*, Anchorage, AK, 2019, pp. 1290–1298, doi: 10.1145/3292500.3330949.

[20] L. Zhang, Q. Yang, T. Zhang, and B. Du, "Expression might be enough: Representing pressure and demand for reinforcement learning based traffic signal control," in *Proceedings of the 39th International Conference on Machine Learning (ICML)*, PMLR vol. 162, 2022, pp. 26176–26189.

[21] Y. Liu, C. Chen, X. Zheng, and Z. Li, "GPLight: Grouped multi-agent reinforcement learning for large-scale traffic signal control," in *Proceedings of the 32nd International Joint Conference on Artificial Intelligence (IJCAI '23)*, Macau, 2023, pp. 199–207, doi: 10.24963/ijcai.2023/23.

[22] H. Wei, N. Xu, H. Zhang, G. Zheng, X. Zang, C. Chen, M. Zhang, W. Xiang, V. G. Gayah, and Z. Li, "CoLight: Learning network-level cooperation for traffic signal control," in *Proceedings of the 28th ACM International Conference on Information and Knowledge Management (CIKM '19)*, Beijing, China, 2019, pp. 1913–1922, doi: 10.1145/3357384.3357902.

[23] C. Chen, H. Wei, N. Xu, G. Zheng, M. Yang, Y. Xiong, K. Xu, and Z. Li, "Toward a thousand lights: Decentralized deep reinforcement learning for large-scale traffic signal control," in *Proceedings of the 34th AAAI Conference on Artificial Intelligence (AAAI '20)*, vol. 34, no. 04, 2020, pp. 3414–3421, doi: 10.1609/aaai.v34i04.5744.

[24] J. Moyalan, R. de Castro, S. Feng, X. Tang, X. Lin, and S. Moura, "Optimal control of emergency evacuations leveraging equivalent circuit models," *ASME Letters in Dynamic Systems and Control*, vol. 5, no. 1, art. 011002, Jan. 2025, doi: 10.1115/1.4067332.

[25] A. V. Tolmachev, E. V. Sinitsyn, and D. A. Brusyanin, "Transport system modelling based on analogies between road networks and electrical circuits," *R-Economy*, vol. 5, no. 2, pp. 92–104, Jun. 2019, doi: 10.15826/recon.2019.5.2.010.

[26] G. A. Mendes, L. R. da Silva, and H. J. Herrmann, "Traffic gridlock on complex networks," *Physica A: Statistical Mechanics and its Applications*, vol. 391, no. 1–2, pp. 362–370, Jan. 2012, doi: 10.1016/j.physa.2011.07.046.

[27] National Institute of Urban Affairs (NIUA), "Best practices for traffic signal operations in India," SmartNet Urban Infrastructure Manual, Ministry of Housing and Urban Affairs, Government of India, New Delhi, 2021.

[28] Indian Infrastructure, "Smart mobility: A case study of the Bengaluru Adaptive Traffic Control System (BATCS)," Indian Infrastructure Magazine, Tech. Rep. II-TR-2026-04, New Delhi, Apr. 2026.

[29] J. G. Kassakian, M. F. Schlecht, and G. C. Verghese, *Principles of Power Electronics*, Boston, MA: Addison-Wesley Publishing Company, 1991.

[30] R. W. Erickson and D. Maksimovic, *Fundamentals of Power Electronics*, 3rd ed., Cham, Switzerland: Springer Nature, 2020, doi: 10.1007/978-3-030-43881-4.

[31] L. Tassiulas and A. Ephremides, "Stability properties of constrained queueing systems and scheduling policies for maximum throughput in multihop radio networks," *IEEE Transactions on Automatic Control*, vol. 37, no. 12, pp. 1936–1948, Dec. 1992.

[32] N. Geroliminis and C. F. Daganzo, "Existence of urban-scale macroscopic fundamental diagrams: Some experimental findings," *Transportation Research Part B: Methodological*, vol. 42, no. 9, pp. 759–770, 2008.

[33] M. Keyvan-Ekbatani, A. Kouvelas, I. Papamichail, and M. Papageorgiou, "Exploiting the fundamental diagram of urban networks for feedback-based gating," *Transportation Research Part B: Methodological*, vol. 46, no. 10, pp. 1393–1403, 2012.

[34] P. A. Lopez et al., "Microscopic traffic simulation using SUMO," in *Proc. 21st IEEE International Conference on Intelligent Transportation Systems (ITSC)*, 2018, pp. 2575–2582.

[35] M. Haklay and P. Weber, "OpenStreetMap: User-generated street maps," *IEEE Pervasive Computing*, vol. 7, no. 4, pp. 12–18, 2008.

[36] R. E. Kalman, "A new approach to linear filtering and prediction problems," *Transactions of the ASME – Journal of Basic Engineering*, vol. 82, pp. 35–45, 1960.

[37] P. J. Huber, "Robust estimation of a location parameter," *The Annals of Mathematical Statistics*, vol. 35, no. 1, pp. 73–101, 1964.

[38] S. F. Smith, G. J. Barlow, X.-F. Xie, and Z. B. Rubinstein, "SURTRAC: Scalable urban traffic control," in *Proc. Transportation Research Board 92nd Annual Meeting*, 2013.

[39] J. Ault and G. Sharon, "Reinforcement learning benchmarks for traffic signal control," in *Proc. NeurIPS Datasets and Benchmarks Track*, 2021.

[40] F. Wilcoxon, "Individual comparisons by ranking methods," *Biometrics Bulletin*, vol. 1, no. 6, pp. 80–83, 1945.

[41] D. Braess, "Über ein Paradoxon aus der Verkehrsplanung," *Unternehmensforschung*, vol. 12, pp. 258–268, 1968.

# Appendices

## Appendix A: Complete Software and Codebase Map (MATLAB/Simscape & Python/SUMO)

Table A.1: Complete MATLAB/Simscape and Python/SUMO codebase map. Source: branch `ccr-27f50ecb-k5rs69`.

| File Path | Primary Role & Outputs |
|---|---|
| `baselines/bl_ctrl_ictm_tetris.m` | Native MATLAB R2026a implementation of the ICTM-Tetris junction core (KCL observer, online flow learning, c-mu scoring, fault detection) |
| `baselines/run_baseline_comparison.m` | Runs all 5 controllers (incl. ICTM-Tetris) across MATLAB scenarios T1–T14, writing `Results/baselines/baseline_comparison.csv` |
| `SITRA_S5_Physical.slx` | Physical Simscape electrical circuit model (4 capacitors, MOSFET switches, dead-time interlock, DC-DC buck power path) |
| `run_controllers_on_S5_physical.m` | Executes all 5 controllers across 8 scenarios (40 physical Simscape simulations), writing `Results/S5_physical/controller_clearance_physical.csv` |
| `run_ictm_tetris_electrical_suite.m` | Runs all 5 controllers through MATLAB KCL/interlock, Simscape S5, and Stage S6/S7 parasitics, writing `Results/S5_physical/ictm_tetris_electrical_suite.csv` |
| `baselines/plot_dual_domain.m` | Generates synchronized 4-panel dual-domain MATLAB waveforms (`Results/dual_domain/ICTM_Tetris_T6.png`, `T9.png`) |
| `S6_S7_parasitics/sim_parasitic_circuit.m` | Stage S6 capacitor ESR/leakage compensation and Stage S7 MOSFET switching/conduction thermal model |
| `blocktetris/sumo_experiments.py` | SUMO microscopic runner: all 6 baselines, ICTM-Tetris (v13-final), 7-event injector, metrics |
| `blocktetris/sumo_estimator.py` | Per-lane `RobustQueueEstimator` (60 m CCTV model, KCL prediction, $\chi^2$ gate, Huber weighting, lower bound, frozen/dead fallback) |
| `blocktetris/sumo_net.py`, `sumo_tune.py` | OSM-to-SUMO `netconvert` pipeline and seeds 1–6 iterative tuning/ablation harness |
| `blocktetris/report_stats.py`, `make_matlab_plots.py` | Aggregates `stats.json` and generates all MATLAB/Simscape and SUMO summary figures |
| `blocktetris/build_standalone_report.py` | Builds this full MATLAB + Simscape + SUMO ICTM-Tetris DOCX/PDF report with reference styles |

## Appendix B: Reproduction Commands and Environment Specifications

**1. Native MATLAB R2026a / Simscape Reproduction:**
```bash
matlab -batch "addpath(pwd); addpath('baselines'); addpath('S6_S7_parasitics'); run_baseline_comparison(false); run_controllers_on_S5_physical(); run_ictm_tetris_electrical_suite();"
```

**2. Python / SUMO Reproduction (`pip install eclipse-sumo libsumo sumolib numpy scipy matplotlib python-docx`):**
- Corridor peak (0.07): `python -m blocktetris.sumo_experiments --osm data/osm/coimbatore_peelamedu.json --name peelamedu --seeds 3 --scale 0.07`
- Corridor oversaturated (0.10): same command with `--scale 0.1`
- Full city (333 signals, 0.03): `python -m blocktetris.sumo_experiments --osm data/osm/coimbatore_city.json --name city --seeds 2 --scale 0.03 --controllers "Fixed-40,Actuated,MaxPressure,SITRA-MPC,Block-Tetris v13-final"`
- Tuning rounds (seeds 1–6): `TUNE_ROUND=v13 python -m blocktetris.sumo_tune`
- Stats, diagrams, and full report: `python -m blocktetris.report_stats && python -m blocktetris.make_ch4_diagrams && python -m blocktetris.make_matlab_plots && python -m blocktetris.build_standalone_report`

## Appendix C: Full SUMO Experimental Result Tables

Table C.1: Complete SUMO corridor results at peak demand 0.07 (unseen test seeds 11–13, all 11 logged controllers). Source: `Results/BlockTetris/sumo_peelamedu/results_x0.07.json`.

| Controller | Normal peak | Accident | Monsoon rain | Festival surge | VIP closure | Signal power failure | CCTV failure | Mean | Completed | Teleports |
|---|---|---|---|---|---|---|---|---|---|---|
| Fixed-40 | 804 | 887 | 874 | 1054 | 840 | 799 | 804 | 866 | 58% | 42 |
| SITRA MPC | 537 | 664 | 664 | 911 | 664 | 673 | 559 | 668 | 66% | 38 |
| SCOOT-like | 822 | 950 | 890 | 1146 | 878 | 879 | 822 | 912 | 55% | 48 |
| SCATS-like | 554 | 652 | 624 | 866 | 623 | 641 | 570 | 647 | 67% | 42 |
| Actuated | 386 | 515 | 526 | 652 | 488 | 561 | 386 | 502 | 73% | 16 |
| Max-Pressure | 389 | 500 | 458 | 647 | 519 | 507 | 389 | 487 | 74% | 33 |
| BT v7-final | 365 | 442 | 493 | 685 | 426 | 539 | 375 | 475 | 74% | 19 |
| BT v7-final + reroute | 358 | 419 | 496 | 633 | 400 | 530 | 371 | 458 | 75% | 18 |
| BT v12 | 366 | 437 | 469 | 674 | 422 | 501 | 364 | 462 | 74% | 17 |
| ICTM-Tetris (no police) | 360 | 432 | 433 | 667 | 421 | 511 | 337 | 452 | 74% | 13 |
| ICTM-Tetris | 360 | 445 | 434 | 664 | 401 | 320 | 338 | 423 | 75% | 12 |

Table C.2: Complete SUMO corridor results at oversaturated demand 0.10 (unseen test seeds 11–13, all 11 logged controllers). Source: `Results/BlockTetris/sumo_peelamedu/results_x0.1.json`.

| Controller | Normal peak | Accident | Monsoon rain | Festival surge | VIP closure | Signal power failure | CCTV failure | Mean | Completed | Teleports |
|---|---|---|---|---|---|---|---|---|---|---|
| Fixed-40 | 1070 | 1145 | 1146 | 1460 | 1111 | 1149 | 1070 | 1165 | 47% | 72 |
| SITRA MPC | 909 | 1019 | 988 | 1331 | 974 | 1054 | 906 | 1026 | 52% | 73 |
| SCOOT-like | 1193 | 1253 | 1212 | 1581 | 1190 | 1242 | 1193 | 1266 | 42% | 95 |
| SCATS-like | 857 | 982 | 967 | 1287 | 960 | 1013 | 920 | 998 | 53% | 71 |
| Actuated | 744 | 860 | 850 | 1171 | 848 | 927 | 744 | 878 | 57% | 55 |
| Max-Pressure | 753 | 877 | 802 | 1169 | 914 | 894 | 753 | 880 | 57% | 93 |
| BT v7-final | 709 | 813 | 780 | 1133 | 833 | 878 | 726 | 839 | 59% | 60 |
| BT v7-final + reroute | 704 | 791 | 774 | 1086 | 812 | 868 | 723 | 823 | 60% | 62 |
| BT v12 | 726 | 824 | 785 | 1122 | 814 | 867 | 717 | 836 | 59% | 65 |
| ICTM-Tetris (no police) | 691 | 797 | 761 | 1084 | 801 | 834 | 680 | 807 | 60% | 58 |
| ICTM-Tetris | 690 | 804 | 761 | 1077 | 800 | 683 | 678 | 785 | 60% | 57 |

Table C.3: Complete SUMO full-city results at demand 0.03 (unseen test seeds 11–12, all 5 logged controllers). Source: `Results/BlockTetris/sumo_city/results_x0.03.json`.

| Controller | Normal peak | Accident | Monsoon rain | Festival surge | VIP closure | Signal power failure | CCTV failure | Mean | Completed | Teleports |
|---|---|---|---|---|---|---|---|---|---|---|
| Fixed-40 | 615 | 639 | 632 | 682 | 638 | 615 | 615 | 634 | 45% | 40 |
| SITRA MPC | 428 | 464 | 452 | 468 | 477 | 444 | 414 | 450 | 51% | 32 |
| Actuated | 404 | 416 | 436 | 438 | 431 | 392 | 404 | 417 | 52% | 39 |
| Max-Pressure | 553 | 544 | 571 | 614 | 602 | 534 | 553 | 567 | 47% | 364 |
| ICTM-Tetris | 264 | 274 | 322 | 301 | 285 | 247 | 290 | 283 | 56% | 35 |

## Appendix D: Complete Figure Inventory

Table D.1: Inventory of all 28 figures embedded in this report. Source: `Results/` and `Report/ICTM_Tetris/figures/`.

| Figure | Title / Subject | Source Image Path |
|---|---|---|
| Fig. 0 | Graphical Abstract (network relay & metering) | `Results/BlockTetris/BUNDLE/video/frame_network.png` |
| Fig. 4.1 | Five-layer system architecture | `Report/ICTM_Tetris/figures/fig_ch4_layers.png` |
| Fig. 4.2 | Development, tuning, and validation workflow | `Report/ICTM_Tetris/figures/fig_ch4_workflow.png` |
| Fig. 4.3 | Real-time 1-second closed-loop data flow | `Report/ICTM_Tetris/figures/fig_ch4_dataflow.png` |
| Fig. 4.4 | Software architecture and code hierarchy | `Report/ICTM_Tetris/figures/fig_ch4_code_hierarchy.png` |
| Fig. 6.1–6.6 | ICTM-Tetris mechanism frames (blocks, junction, network, reroute, sensing, failsafe) | `Results/BlockTetris/BUNDLE/video/frame_*.png` |
| Fig. 7.1 | Dual-domain MATLAB waveforms: ICTM-Tetris on T6 surge | `Results/dual_domain/ICTM_Tetris_T6.png` |
| Fig. 7.2 | Dual-domain MATLAB waveforms: ICTM-Tetris on T9 incident | `Results/dual_domain/ICTM_Tetris_T9.png` |
| Fig. 8.1–8.3 | Simscape physical model schematics (Top, Power Path, Traffic Circuit) | `Results/figures/Fig7..Fig9_Simscape_*.png` |
| Fig. 8.4 | Coimbatore SUMO network (333 signals) and corridor | `Report/ICTM_Tetris/figures/fig_sumo_map.png` |
| Fig. 10.1 | Native MATLAB R2026a T1–T14 benchmark (5 controllers) | `Report/ICTM_Tetris/figures/fig_matlab_t1_t14.png` |
| Fig. 10.2 | Physical Simscape circuit excess queue & clearance (40 runs) | `Report/ICTM_Tetris/figures/fig_matlab_s5_clearance.png` |
| Fig. 10.3 | Stage S6 capacitor ESR compensation (ICTM-Tetris, T6) | `Results/S6_S7/S6_ICTM_Tetris_parasitics.png` |
| Fig. 10.4 | Stage S7 MOSFET thermal equilibrium (ICTM-Tetris, T6) | `Results/S6_S7/S7_ICTM_Tetris_thermal.png` |
| Fig. 10.5 | Electrical-twin corridor delay by event (caveated) | `Results/BlockTetris/BUNDLE/figures/realtime_FINAL__rt1_delay_by_event.png` |
| Fig. 10.6 | SUMO corridor delay at peak demand 0.07 | `Results/BlockTetris/BUNDLE/figures/sumo_peelamedu__sumo1_delay_by_event_x0.07.png` |
| Fig. 10.7 | SUMO corridor comparison at 0.07 and 0.10 | `Report/ICTM_Tetris/figures/fig_corridor_events.png` |
| Fig. 10.8 | Full Coimbatore city (333 signals) delay by event | `Report/ICTM_Tetris/figures/fig_city_events.png` |
| Fig. 10.9 | Component ablation on tuning seeds 1–6 | `Report/ICTM_Tetris/figures/fig_ablation.png` |
| Fig. 10.10 | Design lineage v7-final through ICTM-Tetris | `Report/ICTM_Tetris/figures/fig_lineage.png` |
| Fig. 10.11 | Lane-queue RMSE: raw 60 m camera vs. robust estimator | `Report/ICTM_Tetris/figures/fig_estimator.png` |

## Appendix E: Technical Glossary for Non-Specialists

Table E.1: Plain-language technical glossary. Source: Compiled from `Results/BlockTetris/BUNDLE/THEORY.md` and MATLAB/Simscape documentation.

| Term | Plain-Language Explanation |
|---|---|
| Back-Pressure / Max-Pressure | A signal rule prioritizing queues with many waiting vehicles whose downstream exit road still has empty space. |
| Block Area ($\lambda_e$) | The maximum fraction of a downstream road allowed to fill before upstream signals stop discharging into it. |
| Dead-Time (Amber + All-Red) | Mandatory safety clearance between conflicting greens (5 s in SUMO, 3 s yellow in MATLAB SITRA) preventing collisions / electrical shoot-through. |
| ESR (Equivalent Series Resistance) | Internal parasitic resistance of a physical capacitor (5–10 m$\Omega$) that creates a small voltage measurement error compensated in Stage S6. |
| Head-of-Line (HOL) Blocking | When the lead vehicle in a shared lane cannot move, blocking every queued vehicle behind it. |
| Huber Weighting | A statistical safeguard that reduces the influence of large sensor outliers without discarding mildly noisy readings. |
| Kirchhoff's Current Law (KCL) | Conservation of charge/vehicles: queue change equals inflow minus outflow (verified to $\le 2.22\times 10^{-15}$ A). |
| Macroscopic Fundamental Diagram (MFD) | City-wide curve showing that once vehicle accumulation crosses a critical density, total network throughput collapses into gridlock. |
| Rolling Re-Placement | Ending a green light early when another phase can discharge more than twice as much traffic per second. |
| Schmitt-Trigger Relay | A hysteretic switch (latches ON at 80% fill, releases OFF below 60%) preventing rapid control chattering. |
| Simscape DAE Solver | Physical-domain differential-algebraic solver computing actual circuit voltages, currents, and thermal states directly from schematic components. |
| Twin-Run Clearance Time | Time after an incident for a congested queue to return to its own congestion-free twin trajectory (non-circular metric). |
| Wilcoxon Signed-Rank Test | Non-parametric paired statistical test verifying consistent controller improvements without assuming normal distributions. |
| Zener Clamp | A diode capping voltage at a hard limit; here, the rule blocking vehicle discharge into a full downstream road. |
