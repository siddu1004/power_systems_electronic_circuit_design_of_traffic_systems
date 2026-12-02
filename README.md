<div align="center">

# Project SITRA & ICTM-Tetris

**Power-Electronic Circuit Modeling, Native MATLAB/Simscape Verification, and Multi-Scale Congestion Control of Urban Traffic Networks**

[![Branch: ccr-27f50ecb-k5rs69](https://img.shields.io/badge/Branch-ccr--27f50ecb--k5rs69-2d6a4f?style=flat-square)](https://github.com/siddu1004/power_systems_electronic_circuit_design_of_traffic_systems/tree/ccr-27f50ecb-k5rs69)
[![MATLAB R2026a & Simscape](https://img.shields.io/badge/MATLAB_R2026a-Simulink_%26_Simscape_Electrical-0076a8?style=flat-square)](https://www.mathworks.com/products/simscape-electrical.html)
[![ICTM-Tetris v14](https://img.shields.io/badge/ICTM--Tetris_v14-27.66s_Mean_(14%2F14_Wins)-e09f00?style=flat-square)](baselines/bl_ctrl_ictm_tetris.m)
[![SUMO & RESCO](https://img.shields.io/badge/SUMO_1.28-333_Signals_%2B_RESCO_8_Maps-d97706?style=flat-square)](blocktetris/sumo_experiments.py)
[![Web UI](https://img.shields.io/badge/Web_UI-React_19_%2B_Vite_8_%2B_Tailwind_v4-38bdf8?style=flat-square)](src/App.tsx)
[![Complete Report](https://img.shields.io/badge/Report-207_Pages_(PDF_%26_DOCX)-1e3a8a?style=flat-square)](Report/SITRA_ICTM_Tetris_Complete_Report.pdf)

<br/>

<img src="Results/ICTM_MATLAB/fig_0_graphical_abstract.png" alt="Graphical Abstract: Dual-Domain Power-Electronic Circuit Modeling and ICTM-Tetris Control" width="880"/>

<p>
  <a href="#overview">Overview</a> •
  <a href="#key-visual-results">Visual Results</a> •
  <a href="#verified-benchmark-summary">Benchmarks</a> •
  <a href="#interactive-web-research-platform-src">Web UI</a> •
  <a href="#quick-reproduction-commands">Reproduce</a> •
  <a href="#publications--repository-structure">Reports & Map</a>
</p>

</div>

---

## Overview

**Project SITRA & ICTM-Tetris** models urban traffic intersections as charge-conserving switched-capacitor power-electronic circuits and validates **ICTM-Tetris v14** across four coupled verification layers:

1. **Pure Simscape Electrical Physical Circuit (`SITRA_S5_Physical.slx`):** 40 physical runs (5 controllers $\times$ 8 dynamic scenarios) with zero behavioral code blocks inside physical subsystems, tracking discrete queue references within **1.30–8.20 µV** (`0.0 s` clearance discrepancy) and regulating a 230 V AC $\to$ 47.07 V DC-link $\to$ **23.99 V** buck power bus with **0** shoot-through overlaps under 5 µs dead-time (`SITRA_Deadtime_Testbench.slx`).
2. **Native MATLAB R2026a & Simulink Part D (`bl_ctrl_ictm_tetris.m`):** `ICTMTetris` v14 achieves the lowest average delay in **14 of 14 scenarios** (**27.66 s** mean vs. 32.31 s Actuated, 43.11 s SITRA MPC, 43.96 s Max-Pressure, 46.75 s Webster; $p_w \le 7.99 \times 10^{-12}$ across 65 stochastic pairs), cuts T6 peak capacitive energy $E = \frac{1}{2}\sum C v_C^2$ to **24.62 J** (10.3$\times$ below Webster), and passes all 5-controller Simulink Part D checks (`SITRA_S2_test_ControllerCompare.slx`).
3. **Microscopic SUMO Coimbatore Networks (`blocktetris/`):** On OpenStreetMap geometry with 7 stress events, ICTM-Tetris reduces delay by **−13.1%** vs. Max-Pressure and **−15.7%** vs. Actuated on the 31-signal Peelamedu corridor (`x0.07`: **423.2 s**), **−10.8%** / **−10.6%** at high demand (`x0.10`: **784.7 s**, 21/21 wins), and **−32.1%** vs. Actuated (**−50.1%** vs. Max-Pressure) across the **333-signal full city** (**283.3 s**, 7/7 events).
4. **Out-of-Sample RESCO Benchmark (`resco_benchmark.py`):** Run with zero per-map tuning across 8 public RESCO v2.0 maps, ranking **1st on 4 maps** (Cologne Corridor 25.9 s, Ingolstadt Single 15.2 s, 4x4 Grid 24.8 s, 4x4 Avenues 706.9 s) and tying 1st on Cologne Region (25.8 s).

---

## Dual-Domain Isomorphism

Every branch at SITRA Junction (Avinashi Road, Coimbatore — Hope College `B1`, Kalapatti `B2`, Airport `B3` merging into Goldwins exit `B4`) maps onto an exact electrical analog:

$$q_b(k+1) = q_b(k) + \big(a_b(k) - d_b(k)\big)\Delta t \quad \Longleftrightarrow \quad v_{C,b}(t) = \frac{1}{C_{eq}}\int_0^t \big(i_{\text{in},b}(\tau) - i_{\text{out},b}(\tau)\big)\,d\tau$$

| Traffic Quantity | Electrical Analog | Scaling / Hardware Parameter | Code Reference |
| :--- | :--- | :--- | :--- |
| Queue length $q_b(t)$ | Capacitor voltage $v_{C,b}(t)$ | $1\ \text{V} = 1\ \text{veh}$ ($C_{eq} = 1.0\ \text{F}$) | `S5_physical_params.m` |
| Arrival / discharge flow | Branch current $i_{\text{in},b}, i_{\text{out},b}$ | $1\ \text{A} = 1\ \text{veh/s}$ ($s=[0.65,0.35,0.25,0.45]$) | `createNetwork.m` |
| Signal green phase $u(k)$ | MOSFET gate $g_b(k) \in \{0,1\}$ | $\sum_{b=1}^3 g_b \le 1$, $5\ \mu\text{s}$ dead-time | `SITRA_Deadtime_Testbench.slx` |
| Vehicle conservation | Kirchhoff's Current Law (KCL) | Residual $\le 2.22 \times 10^{-15}\ \text{A}$ | `bl_plant_step.m` |
| Downstream spill-back | Zener / buffer clamp | $q_{4,\max} = 15.0\ \text{V}$ ($\equiv 15\ \text{veh}$) | `bl_scenarios.m` |

---

## Key Visual Results

<p align="center">
  <img src="Results/baselines/fig2_delay_vs_demand.png" alt="Average Control Delay vs Demand T1-T4" width="48%"/>
  <img src="Results/dual_domain/ICTMTetris_T6.png" alt="Dual-Domain Waveforms: ICTM-Tetris v14 on T6" width="48%"/>
</p>
<p align="center">
  <em>Left: Average delay vs. demand across T1–T4 with HCM LOS bands (MATLAB R2026a). Right: Synchronized 4-panel dual-domain waveforms for ICTM-Tetris v14 on Scenario T6.</em>
</p>

<p align="center">
  <img src="Results/power_electronics/PE7_controller_electrical_comparison.png" alt="Power-Electronics 5-Controller Comparison PE7" width="48%"/>
  <img src="Results/S5_physical/fig_clearance_physical.png" alt="40-Run Physical Simscape Clearance Comparison" width="48%"/>
</p>
<p align="center">
  <em>Left: Power-electronics energy & conduction loss dashboard (PE7, T6). Right: 40-run pure Simscape physical circuit clearance across 8 scenarios.</em>
</p>

<p align="center">
  <img src="Results/BlockTetris/sumo_city/sumo1_delay_by_event_x0.03.png" alt="SUMO 333-Signal Full Coimbatore City Results" width="76%"/>
</p>
<p align="center">
  <em>SUMO 333-signal full Coimbatore city benchmark across 7 stress events (ICTM-Tetris wins 7/7 events, −32.1% vs. Actuated, −50.1% vs. Max-Pressure).</em>
</p>

<details>
<summary><strong>Hardware Switching, 5 µs Dead-Time, Stage S6 ESR & Stage S7 Thermal Gallery</strong></summary>

| Verification Stage | Key Finding | Figure |
| :--- | :--- | :---: |
| **5 µs Dead-Time Interlock** | 0 overlap violations in `SITRA_Deadtime_Testbench.slx` | <img src="Results/ICTM_MATLAB/fig_10_5b_deadtime_5us.png" width="340"/> |
| **Stage S6 Capacitor Parasitics** | 3.25 / 6.50 mV ESR drop compensated to $4.44\times 10^{-13}$ mV | <img src="Results/S6_S7/S6_ICTM_Tetris_parasitics.png" width="340"/> |
| **Stage S7 MOSFET Thermal** | Junction equilibrium at $40.90\ ^\circ\text{C}$ ($109.1\ ^\circ\text{C}$ below $150\ ^\circ\text{C}$) | <img src="Results/S6_S7/S7_ICTM_Tetris_thermal.png" width="340"/> |

</details>

---

## Verified Benchmark Summary

### 1. Native MATLAB R2026a (T1–T14) & Simulink Part D (`T6`)

| Controller | MATLAB T1–T14 Mean Delay | Scenario Wins | T6 Peak Energy $E_{\text{stored}}$ | Simulink Part D Avg Q | Stage S6 Comp. Error / $T_j$ |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **SITRA MPC** | 43.11 s | 0 / 14 | 77.28 J | 36.3326 veh | $8.88\times 10^{-13}$ mV / 40.90 °C |
| **Webster (Fixed)** | 46.75 s | 0 / 14 | 253.10 J | 10.9250 veh | $8.88\times 10^{-13}$ mV / 40.90 °C |
| **Actuated (NEMA)** | 32.31 s | 0 / 14 | 73.21 J | 6.0367 veh | $4.44\times 10^{-13}$ mV / 40.90 °C |
| **Max-Pressure** | 43.96 s | 0 / 14 | 31.93 J | 6.4188 veh | $8.88\times 10^{-13}$ mV / 40.90 °C |
| **`ICTMTetris` v14** | **27.66 s** | **14 / 14** | **24.62 J** | **4.8329 veh** | **$4.44\times 10^{-13}$ mV / 40.90 °C** |

- **Python Core Parity (`test_ictm_tetris.m`):** `ICTMCore` matches `blocktetris/sitra_bench.py` with **0.0000%** worst relative error (`PASS`).
- **Actuated Noise Collapse vs. ICTM-Tetris v14 (T13, $\sigma = 2\ \text{veh}$):** Actuated degrades to **27.01 s** delay (`424.3 s` clearance), whereas `ICTMTetris` v14 achieves **19.10 s** delay (`73.0 s` clearance) via innovation-variance Kalman gain adaptation and 8 s frozen-sensor isolation.

### 2. SUMO Coimbatore Networks & Out-of-Sample RESCO

| Testbed | Scale | ICTM-Tetris | Actuated | Max-Pressure | Fixed-40 / Static |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Peelamedu Corridor (`x0.07`)** | 31 signals | **423.2 s** | 501.8 s (**−15.7%**) | 486.9 s (**−13.1%**) | 866.1 s (**−51.1%**) |
| **Peelamedu Corridor (`x0.10`)** | 31 signals | **784.7 s** | 877.5 s (**−10.6%**) | 880.1 s (**−10.8%**) | 1,164.6 s (**−32.6%**) |
| **Full Coimbatore City (`x0.03`)** | 333 signals | **283.3 s** | 417.3 s (**−32.1%**) | 567.4 s (**−50.1%**) | 633.6 s (**−55.3%**) |
| **RESCO Out-of-Sample** | 8 maps | **1st on 4/8, tied 1/8** | 1st on 2/8 | 1st on 1/8, tied 1/8 | 0/8 |

> **Honest Limitations:** All results are simulations (MATLAB/Simscape fluid models and OpenStreetMap SUMO with synthetic demand, 50% rerouting compliance, and 3 police officers / 5 min latency). On the `0.07` corridor, ICTM-Tetris's weakest event is *festival surge* (**+2.7%** vs. Max-Pressure). The supplementary `Results/BlockTetris/realtime/` twin used split-phase baselines and is excluded from headline claims.

---

## Interactive Web Research Platform (`src/`)

Explore the dual-domain architecture, bench tests, and hardware BOM in the **React 19 + TypeScript 5.7 + Vite 8 + Tailwind CSS v4** companion web app (`src/App.tsx`, `src/data.ts`, `src/index.css`).

| View | What You Can Inspect | Source |
| :--- | :--- | :--- |
| **Research Brief** | Mathematical models, 5-layer ontology, Avinashi Road testbed specs, and roadmap | `src/App.tsx`, `src/data.ts` |
| **Implementation Blueprint** | 21-day schedule, execution steps, and repository verification checklist | `src/App.tsx`, `src/data.ts` |
| **Circuit & Hardware Lab** | Live oscilloscope view, 6 bench test scenarios, hardware BOM, and budget | `src/App.tsx`, `src/data.ts` |
| **Literature & Patents** | Candidate decision matrix and 70-year prior-art dossier | `src/App.tsx`, `src/data.ts` |

```bash
pnpm install   # Install React 19, Vite 8, Tailwind v4, and oxfmt
pnpm dev       # Start local Vite dev server (--host 0.0.0.0)
pnpm build     # Build production bundle
pnpm preview   # Preview production build
pnpm format    # Format TypeScript/TSX with oxfmt
```

---

## Quick Reproduction Commands

### MATLAB R2026a / Simulink / Simscape

```matlab
addpath(pwd); addpath('baselines'); addpath('S6_S7_parasitics');

test_ictm_tetris;                   % Core Python=MATLAB parity (0.0000%) + v14 T1-T14 (27.66 s)
run_baseline_comparison(false);     % 14 scenarios x 5 controllers -> Results/baselines/
plot_dual_domain();                 % 10 synchronized T6 & T9 dual-domain waveforms
run_controllers_on_S5_physical;     % 40 physical Simscape runs (< 1 mV error)
test_SITRA_S5_Physical;             % Simscape block audit + Power Path + 6 physical graphs
run_part_c;                         % 5 us dead-time shoot-through interlock testbench
run_part_d_integrated;              % 5-controller Simulink integrated validation
run_power_electronics_5ctrl_plots;  % PE1-PE7 electrical-domain characterization
run_presentation_demo;              % Automated 4-Act live defense demo
```

### Python / SUMO / RESCO & Report Build

```bash
python -m blocktetris.sitra_bench
python -m blocktetris.sumo_experiments --scale 0.07
python -m blocktetris.sumo_experiments --scale 0.1
python -m blocktetris.resco_benchmark --seeds 5
python -m blocktetris.build_complete_report
```

---

## Publications & Repository Structure

- **Master 207-Page Complete Report:** [`Report/SITRA_ICTM_Tetris_Complete_Report.pdf`](Report/SITRA_ICTM_Tetris_Complete_Report.pdf) | [`DOCX`](Report/SITRA_ICTM_Tetris_Complete_Report.docx) | [`Markdown`](Report/SITRA_ICTM_Tetris_Complete_Report.md) (93 figures, 30 tables, 256 OMML equations, complete 95-file codebase reference in Appendix A)
- **Merged Final Report (224 Pages):** [`Report/ICTM_Tetris/SITRA_ICTM_Tetris_Final_Report.pdf`](Report/ICTM_Tetris/SITRA_ICTM_Tetris_Final_Report.pdf) | [`DOCX`](Report/ICTM_Tetris/SITRA_ICTM_Tetris_Final_Report.docx)
- **Original Baseline Report (174 Pages):** [`Report/SITRA_Research_Report.pdf`](Report/SITRA_Research_Report.pdf) | [`DOCX`](Report/SITRA_Research_Report.docx)
- **IEEE Journal Paper & Defense Deck:** [`Report/SITRA_IEEE_Journal_Paper.pdf`](Report/SITRA_IEEE_Journal_Paper.pdf) | [`Report/SITRA_Team22_Presentation.pdf`](Report/SITRA_Team22_Presentation.pdf)

<details>
<summary><strong>Repository Directory Map (46 MATLAB .m, 4 .slx, 45 Python modules, React UI)</strong></summary>

```text
├── baselines/                       # 5-controller MATLAB harness (bl_ctrl_ictm_tetris.m v14, core, sitra, webster, actuated, mp)
├── blocktetris/                     # Python circuit, SUMO Coimbatore, RESCO 8-map, video & report builders
├── S6_S7_parasitics/                # Capacitor ESR/leakage compensation & MOSFET thermal dissipation suite
├── src/                             # React 19 + TypeScript + Tailwind v4 interactive web visualizer
├── Results/                         # Verified CSVs, MAT files, JSONs & freshly rendered figures
│   ├── baselines/                   # T1-T14 benchmark CSVs & fig1..fig8.png
│   ├── dual_domain/                 # 10 synchronized T6 & T9 dual-domain waveforms
│   ├── power_electronics/           # PE1-PE7 electrical characterization & pe_5ctrl_summary.csv
│   ├── S5_physical/                 # 40-run physical Simscape clearance & schematics
│   ├── S6_S7/                       # Stage S6 ESR & Stage S7 thermal plots
│   ├── PartC_Deadtime_Validation/   # 5 us dead-time testbench outputs
│   ├── PartD_Integrated_Validation/ # 5-controller Simulink Part D outputs
│   ├── ICTM_MATLAB/                 # Architecture diagrams & ICTM-Tetris MATLAB suite figures
│   └── BlockTetris/                 # Python circuit, SUMO corridor/city, & RESCO benchmark outputs
├── SITRA_S5_Physical.slx            # Pure Simscape Electrical physical circuit (0 code blocks)
├── SITRA_S2_test_ControllerCompare.slx # 5-controller Simulink integrated comparison model
├── SITRA_Deadtime_Testbench.slx     # 5 us semiconductor dead-time interlock testbench
└── SITRA_Simscape_Hardware.slx      # Hardware emulation Simscape model
```

</details>

---

## Team 22 — Amrita School of Engineering, Coimbatore

- **Course:** Power Systems & Power Electronics Representation of Urban Traffic Systems (Department of EEE)
- **Faculty Evaluator:** Dr. S. Sampath Kumar
- **Team Members:**
  - **Sreedev C.** (`CB.EN.U4EEE24142`) — Dual-domain architecture, Simulink 9-stage comparison (`SITRA_S2_test_ControllerCompare.slx`), automated model wiring (`fix_all_model_connections.m`), Parts A–D validation
  - **Vanguri Satya Sai Siddardh** (`CB.EN.U4EEE24152`) — Simscape physical circuit (`SITRA_S5_Physical.slx`), 230 V AC / 24 V DC buck stage, Twin-Run Clearance Metric, ICTM-Tetris v1–v14 & SUMO/RESCO integration
  - **Vishal S.** (`CB.EN.U4EEE24155`) — Semiconductor switching dynamics, 5 µs dead-time interlocks, Stage S6/S7 parasitics & thermal analysis

## Citation

```bibtex
@article{sitra2026ictmtetris,
  title={Power-Electronic Circuit Modeling, Native MATLAB/Simscape Verification, and ICTM-Tetris Multi-Scale Congestion Control of Urban Traffic Networks},
  author={Sreedev, C. and Siddardh, Vanguri Satya Sai and Vishal, S.},
  institution={Amrita School of Engineering, Coimbatore},
  year={2026},
  url={https://github.com/siddu1004/power_systems_electronic_circuit_design_of_traffic_systems}
}
```
