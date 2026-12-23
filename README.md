<div align="center">

# Project SITRA & ICTM-Tetris

### *Power-Electronic Circuit Modeling, Pure Simscape Verification, and Multi-Scale Urban Traffic Signal Control*

[![Branch](https://img.shields.io/badge/Branch-ccr--27f50ecb--k5rs69-10b981?style=for-the-badge&logo=git&logoColor=white)](https://github.com/siddu1004/power_systems_electronic_circuit_design_of_traffic_systems/tree/ccr-27f50ecb-k5rs69)
[![MATLAB R2026a](https://img.shields.io/badge/MATLAB_R2026a-Simulink_%26_Simscape-0076a8?style=for-the-badge&logo=mathworks&logoColor=white)](https://www.mathworks.com/products/simscape-electrical.html)
[![ICTM-Tetris v14](https://img.shields.io/badge/ICTM--Tetris_v14-27.66s_(14%2F14_Wins)-f59e0b?style=for-the-badge)](baselines/bl_ctrl_ictm_tetris.m)
[![SUMO City](https://img.shields.io/badge/SUMO_333_Signals--32.1%25_vs_Actuated-ef4444?style=for-the-badge)](blocktetris/sumo_experiments.py)
[![RESCO](https://img.shields.io/badge/RESCO_8_Maps-4_Wins_%2B_1_Tie-8b5cf6?style=for-the-badge)](blocktetris/resco_benchmark.py)
[![Web UI](https://img.shields.io/badge/React_19-Vite_8_%2B_Tailwind_v4-0ea5e9?style=for-the-badge&logo=react&logoColor=white)](src/App.tsx)
[![207p Report](https://img.shields.io/badge/Master_Report-207_Pages_PDF-1e3a8a?style=for-the-badge&logo=adobeacrobatreader&logoColor=white)](Report/SITRA_ICTM_Tetris_Complete_Report.pdf)

<br/>

<a href="#algorithm-explainer-video--storyboard">
  <img src="Results/BlockTetris/BUNDLE/video/ICTM_Tetris_preview.gif" alt="ICTM-Tetris Animated Explainer Preview" width="880"/>
</a>

<br/>

**[Watch Narrated Explainer Video (MP4, 2m 38s)](Results/BlockTetris/BUNDLE/video/ICTM_Tetris_explainer.mp4)** •
**[Read 207-Page Complete Report (PDF)](Report/SITRA_ICTM_Tetris_Complete_Report.pdf)** •
**[Explore Visual Gallery](#visual-results-gallery)** •
**[Benchmarks](#verified-benchmark-summary)** •
**[Web UI (`src/`)](#interactive-web-research-platform-src)** •
**[Reproduce](#quick-reproduction-commands)**

</div>

---

## Headline Impact at a Glance

| ⚡ Pure Simscape Fidelity | 🏆 Native MATLAB v14 | 🌆 333-Signal Coimbatore City | 🔋 Electrostatic Energy |
| :---: | :---: | :---: | :---: |
| **1.30–8.20 µV** | **27.66 s Mean Delay** | **283.3 s (7/7 Events)** | **24.62 J Peak Stored** |
| 40 physical circuit runs, **0** code blocks, **0.0 s** clearance discrepancy, **0** 5 µs dead-time overlaps | **14 / 14** scenario wins ($p_w \le 7.99 \times 10^{-12}$ vs. all 4 baselines); **0.0000%** Python parity | **−32.1%** vs. Actuated (`417.3 s`), **−50.1%** vs. Max-Pressure (`567.4 s`), **−55.3%** vs. Fixed-40 | **10.3×** lower peak energy than Webster (`253.10 J`), **3.1×** lower than SITRA MPC (`77.28 J`) |

---

## Overview

**Project SITRA & ICTM-Tetris** bridges power-electronics engineering and urban traffic control across four verified layers:

1. **Pure Simscape Electrical Physical Circuit (`SITRA_S5_Physical.slx`):** Models SITRA Junction (Avinashi Road, Coimbatore) using only physical capacitors, MOSFETs, diodes, inductors, and an ideal transformer (**0** behavioral code blocks). All 40 runs track discrete references within **1.30–8.20 µV**, regulate a 230 V AC $\to$ 47.07 V DC-link $\to$ **23.99 V** buck bus, and pass **5 µs** break-before-make dead-time checks (`SITRA_Deadtime_Testbench.slx`).
2. **Native MATLAB R2026a & Simulink Part D (`bl_ctrl_ictm_tetris.m`):** `ICTMTetris` v14 combines a KCL queue observer, 8 s frozen-sensor isolation, online arrival/saturation learning, $c\mu$ discharge scoring, and 3-step no-flow fault switching—winning **14 of 14** scenarios (**27.66 s** mean) and passing 5-controller Simulink Part D (`SITRA_S2_test_ControllerCompare.slx`).
3. **Microscopic SUMO Coimbatore Networks (`blocktetris/`):** Across 7 stress events on OpenStreetMap Coimbatore geometry, ICTM-Tetris cuts delay by **−13.1%** vs. Max-Pressure and **−15.7%** vs. Actuated on the 31-signal Peelamedu corridor (`x0.07`: **423.2 s**), **−10.8%** / **−10.6%** at high demand (`x0.10`: **784.7 s**, 21/21 wins), and **−32.1%** vs. Actuated across the **333-signal full city** (`x0.03`: **283.3 s**).
4. **Out-of-Sample RESCO Benchmark (`resco_benchmark.py`):** Evaluated as-is with zero per-map tuning across 8 public RESCO v2.0 scenarios, ranking **1st on 4 maps** and **tying 1st on Cologne Region**.

---

## Algorithm Explainer Video & Storyboard

> 🎬 **Full Narrated Video (2 min 38 s):** [`Results/BlockTetris/BUNDLE/video/ICTM_Tetris_explainer.mp4`](Results/BlockTetris/BUNDLE/video/ICTM_Tetris_explainer.mp4) (generated via `blocktetris/explainer_video.py` with Piper neural TTS).

| 1. Tetris Block Packing | 2. Single-Junction $c\mu$ Core | 3. Network Exit-Road Relay | 4. Robust CCTV/KCL Sensing |
| :---: | :---: | :---: | :---: |
| <img src="Results/BlockTetris/BUNDLE/video/frame_blocks.png" width="210"/> | <img src="Results/BlockTetris/BUNDLE/video/frame_junction.png" width="210"/> | <img src="Results/BlockTetris/BUNDLE/video/frame_network.png" width="210"/> | <img src="Results/BlockTetris/BUNDLE/video/frame_sensing.png" width="210"/> |

| 5. Smart Police & Rerouting | 6. Fault & Fail-Safe Guards | 7. Multi-Scale Results | 8. Architecture Credits |
| :---: | :---: | :---: | :---: |
| <img src="Results/BlockTetris/BUNDLE/video/frame_reroute.png" width="210"/> | <img src="Results/BlockTetris/BUNDLE/video/frame_failsafe.png" width="210"/> | <img src="Results/BlockTetris/BUNDLE/video/frame_results.png" width="210"/> | <img src="Results/BlockTetris/BUNDLE/video/frame_credits.png" width="210"/> |

---

## Architecture & System Schematics

<p align="center">
  <img src="Results/ICTM_MATLAB/fig_0_graphical_abstract.png" alt="Graphical Abstract" width="49%"/>
  <img src="Results/ICTM_MATLAB/fig_4_1_project_workflow.png" alt="Overall A-to-Z Project Workflow" width="49%"/>
</p>
<p align="center">
  <img src="Results/ICTM_MATLAB/fig_4_2_power_flow.png" alt="Cabinet Power Flow" width="49%"/>
  <img src="Results/S5_physical/schematic_top.png" alt="Simscape Top-Level Physical Schematic" width="49%"/>
</p>
<p align="center">
  <em>Top: Graphical Abstract & A-to-Z engineering workflow. Bottom: 230 V AC → 24 V DC cabinet power flow & pure Simscape Electrical top-level schematic (<code>SITRA_S5_Physical.slx</code>).</em>
</p>

---

## Visual Results Gallery

### Native MATLAB R2026a, Dual-Domain & Simscape Physical Circuit

<p align="center">
  <img src="Results/baselines/fig2_delay_vs_demand.png" alt="Average Control Delay vs Demand T1-T4" width="49%"/>
  <img src="Results/dual_domain/ICTMTetris_T6.png" alt="Dual-Domain Waveforms: ICTM-Tetris v14 on T6" width="49%"/>
</p>
<p align="center">
  <em>Left: Log-scale control delay vs. demand across T1–T4 with HCM LOS bands. Right: Synchronized 4-panel dual-domain waveforms for ICTM-Tetris v14 on Scenario T6.</em>
</p>

<p align="center">
  <img src="Results/power_electronics/PE7_controller_electrical_comparison.png" alt="Power-Electronics 5-Controller Comparison PE7" width="49%"/>
  <img src="Results/S5_physical/fig_clearance_physical.png" alt="40-Run Physical Simscape Clearance Comparison" width="49%"/>
</p>
<p align="center">
  <em>Left: Power-electronics stored electrostatic energy & conduction loss dashboard (PE7). Right: 40-run pure Simscape physical circuit clearance across 8 dynamic scenarios.</em>
</p>

<p align="center">
  <img src="Results/ICTM_MATLAB/fig_10_5b_deadtime_5us.png" alt="5 us Hardware Dead-Time Interlock" width="49%"/>
  <img src="Results/ICTM_MATLAB/fig_10_11_power_path_transient.png" alt="24 V Buck Power Path Transient" width="49%"/>
</p>
<p align="center">
  <img src="Results/S6_S7/S6_ICTM_Tetris_parasitics.png" alt="Stage S6 Capacitor ESR Compensation" width="49%"/>
  <img src="Results/S6_S7/S7_ICTM_Tetris_thermal.png" alt="Stage S7 MOSFET Thermal Equilibrium" width="49%"/>
</p>
<p align="center">
  <em>Hardware verification: 5 µs dead-time interlock (0 overlaps), 23.99 V buck bus + dual-green blocking, Stage S6 ESR compensation (4.44×10⁻¹³ mV), and Stage S7 MOSFET thermal equilibrium (40.90 °C).</em>
</p>

### SUMO Coimbatore Corridor (31 Signals) & Full City (333 Signals)

<p align="center">
  <img src="Results/BlockTetris/sumo_peelamedu/sumo1_delay_by_event_x0.07.png" alt="SUMO Corridor x0.07" width="49%"/>
  <img src="Results/BlockTetris/sumo_peelamedu/sumo1_delay_by_event_x0.1.png" alt="SUMO Corridor x0.10" width="49%"/>
</p>
<p align="center">
  <img src="Results/BlockTetris/sumo_city/sumo1_delay_by_event_x0.03.png" alt="SUMO 333-Signal Full Coimbatore City Results" width="76%"/>
</p>
<p align="center">
  <img src="Results/BlockTetris/city/city_map_block-tetris.png" alt="Coimbatore City Map under ICTM-Tetris" width="49%"/>
  <img src="Results/BlockTetris/city/city_map_fixed-40.png" alt="Coimbatore City Map under Fixed-40" width="49%"/>
</p>
<p align="center">
  <em>Bottom: 333-signal Coimbatore spatial queue maps — ICTM-Tetris (left, 283.3 s mean) vs. Fixed-40 (right, 633.6 s widespread gridlock).</em>
</p>

---

## Dual-Domain Isomorphism

Every branch at SITRA Junction (Hope College `B1`, Kalapatti `B2`, Airport `B3` $\to$ Goldwins exit `B4`) maps onto an exact electrical analog:

$$q_b(k+1) = q_b(k) + \big(a_b(k) - d_b(k)\big)\Delta t \quad \Longleftrightarrow \quad v_{C,b}(t) = \frac{1}{C_{eq}}\int_0^t \big(i_{\text{in},b}(\tau) - i_{\text{out},b}(\tau)\big)\,d\tau$$

| Traffic Quantity | Electrical Analog | Scaling / Hardware Parameter | Code Reference |
| :--- | :--- | :--- | :--- |
| Queue length $q_b(t)$ | Capacitor voltage $v_{C,b}(t)$ | $1\ \text{V} = 1\ \text{veh}$ ($C_{eq} = 1.0\ \text{F}$) | `S5_physical_params.m` |
| Arrival / discharge flow | Branch current $i_{\text{in},b}, i_{\text{out},b}$ | $1\ \text{A} = 1\ \text{veh/s}$ ($s=[0.65,0.35,0.25,0.45]$) | `createNetwork.m` |
| Signal green phase $u(k)$ | MOSFET gate $g_b(k) \in \{0,1\}$ | $\sum_{b=1}^3 g_b \le 1$, $5\ \mu\text{s}$ dead-time | `SITRA_Deadtime_Testbench.slx` |
| Vehicle conservation | Kirchhoff's Current Law (KCL) | Residual $\le 2.22 \times 10^{-15}\ \text{A}$ | `bl_plant_step.m` |
| Downstream spill-back | Zener / buffer clamp | $q_{4,\max} = 15.0\ \text{V}$ ($\equiv 15\ \text{veh}$) | `bl_scenarios.m` |

---

## Verified Benchmark Summary

### 1. Native MATLAB R2026a (T1–T14) & Simulink Part D (`T6`)

| Controller | MATLAB T1–T14 Mean Delay | Scenario Wins | T6 Peak Energy $E_{\text{stored}}$ | Simulink Part D Avg Q | Stage S6 Comp. Error / $T_j$ |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **SITRA MPC** | 43.11 s | 0 / 14 | 77.28 J | 8.0298 veh ¹ | $8.88\times 10^{-13}$ mV / 40.90 °C |
| **Webster (Fixed)** | 46.75 s | 0 / 14 | 253.10 J | 10.9250 veh | $8.88\times 10^{-13}$ mV / 40.90 °C |
| **Actuated (NEMA)** | 32.31 s | 0 / 14 | 73.21 J | 6.0367 veh | $4.44\times 10^{-13}$ mV / 40.90 °C |
| **Max-Pressure** | 43.96 s | 0 / 14 | 31.93 J | 6.4188 veh | $8.88\times 10^{-13}$ mV / 40.90 °C |
| **`ICTMTetris` v14** | **27.66 s** | **14 / 14** | **24.62 J** | **4.8329 veh** | **$4.44\times 10^{-13}$ mV / 40.90 °C** |

¹ Correction (23 December 2026): the SITRA MPC run given here earlier (average queue 36.3326 veh) was wrong. The controller block in the Simulink model was a placeholder that kept B1 green for all 601 samples. The model now replays the recorded SITRA MPC signals, as it does for the other four controllers. The repeated run gives 8.0298 veh, serves all three approaches and passes every check, including two new ones on the gate sequence and on service of every approach. The other controllers and the T1–T14 delays did not change.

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
% One-click 8-stage IDE demo & journal verification runner (displays all 5-controller plots):
run_journal_demo_all;

% Or run individual stages:
addpath(pwd); addpath('baselines'); addpath('S6_S7_parasitics');
test_ictm_tetris;                   % Core Python=MATLAB parity (0.0000%) + v14 T1-T14 (27.66 s)
run_baseline_comparison(false);     % 14 scenarios x 5 controllers -> Results/baselines/
plot_dual_domain();                 % 10 synchronized T6 & T9 dual-domain waveforms
run_controllers_on_S5_physical;     % 40 physical Simscape runs (< 1 mV error)
test_SITRA_S5_Physical;             % Simscape block audit + 5-ctrl T6 (1.40 uV ICTMTetris) + Power Path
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
<summary><strong>Repository Directory Map (47 MATLAB .m, 4 .slx, 45 Python modules, React UI)</strong></summary>

```text
├── run_journal_demo_all.m           # One-click 8-stage IDE demo & journal verification runner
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
│   └── BlockTetris/                 # Python circuit, SUMO corridor/city, & RESCO benchmark outputs (incl. explainer MP4/GIF)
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
