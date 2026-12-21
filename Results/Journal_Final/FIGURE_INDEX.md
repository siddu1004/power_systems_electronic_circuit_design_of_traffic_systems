# Figure Index — `Results/Journal_Final/`

Every PNG is 300 dpi, light theme, white background, with axis labels (including units), legend, and no burned-in title text except panel letters `(a)`, `(b)`, ... (note: copied legacy Stage 3/4 runner PNGs retain their runner styling where indicated).

| Figure File | What It Shows | Script | Data CSV | Stage |
|---|---|---|---|---|
| `figures/fig_s1a_delay_t1_t14_tuning.png` (`.fig`) | Mean delay for T1–T14 across 8 controllers (log scale, tuning seeds `101:105`) | `scripts/run_stage1_benchmark.m` | `data/fig_s1a_delay_t1_t14_tuning.csv` | Stage 1 |
| `figures/fig_s1b_delay_t1_t14_unseen.png` (`.fig`) | Mean delay for T1–T14 across 8 controllers (log scale, unseen seeds `201:210`) | `scripts/run_stage1_benchmark.m` | `data/fig_s1b_delay_t1_t14_unseen.csv` | Stage 1 |
| `figures/fig_s1c_delay_vs_demand_los.png` (`.fig`) | Delay vs mean arrival rate for T1–T4 with HCM LOS A–F bands | `scripts/run_stage1_benchmark.m` | `data/fig_s1c_delay_vs_demand_los.csv` | Stage 1 |
| `figures/fig_s1d_clearance_t5_t8.png` (`.fig`) | Clearance time with error bars for T5–T8 across 8 controllers | `scripts/run_stage1_benchmark.m` | `data/fig_s1d_clearance_t5_t8.csv` | Stage 1 |
| `figures/fig_s1e_injection_clearance_t9_t14.png` (`.fig`) | Clearance time with error bars for T9–T14 fault/injection scenarios | `scripts/run_stage1_benchmark.m` | `data/fig_s1e_injection_clearance_t9_t14.csv` | Stage 1 |
| `figures/fig_s1f_winloss_heatmap.png` (`.fig`) | Per-scenario win/loss heatmap (T1–T14 × 8 controllers, delay above best) | `scripts/run_stage1_benchmark.m` | `data/fig_s1f_winloss_heatmap.csv` | Stage 1 |
| `figures/fig_s1g_per_seed_boxplot.png` (`.fig`) | Per-seed delay boxplots on unseen seeds (`201:210`) for T3, T8, T11, T13 | `scripts/run_stage1_benchmark.m` | `data/fig_s1g_per_seed_boxplot.csv` | Stage 1 |
| `figures/fig_s1h_ablation_matlab.png` (`.fig`) | 10-switch ICTM-Tetris ablation: Δ mean delay vs full (tuning & unseen) | `scripts/run_stage1_benchmark.m` | `data/fig_s1h_ablation_matlab.csv` | Stage 1 |
| `figures/fig_s2_deadtime_5us.png` (`.fig`) | Requested vs interlocked gate waveforms confirming 5 µs break-before-make dead-time | `scripts/run_stage2_finalize.m` | `data/fig_s2_deadtime_5us.csv` | Stage 2 |
| `figures/fig_s2_partd_equivalence_ictm.png` (`.fig`) | Integrated Simulink queue vs capacitor voltage equivalence and error (ICTM-Tetris, T6) | `scripts/run_stage2_finalize.m` | `data/fig_s2_partd_equivalence_ictm.csv` | Stage 2 |
| `figures/fig_s3_clearance_4x2.png` | 4×2 Simscape S5 physical-circuit clearance curves (8 controllers × 8 scenarios) | `run_controllers_on_S5_physical.m` | `data/fig_s3_clearance_4x2.csv` | Stage 3 |
| `figures/fig_s3_dual_domain_T6_ictm.png` | Synchronized 4-panel dual-domain waveforms (ICTM-Tetris, T6) | `baselines/plot_dual_domain.m` | `data/controller_clearance_physical_8ctrl.csv` | Stage 3 |
| `figures/fig_s4_power_path_transient.png` (`.fig`) | 230 V AC → 47.07 V DC link → 24 V regulated bus & 3 MOSFET channel currents | `scripts/run_stage4_only.m` | `data/fig_s4_power_path_transient.csv` | Stage 4 |
| `figures/fig_s4_pe6_kcl_8ctrl.png` | KCL conservation residuals (log) across all 8 controllers on T6 | `run_power_electronics_5ctrl_plots.m` | `data/pe_8ctrl_summary.csv` | Stage 4 |
| `figures/fig_s4_pe7_8ctrl.png` | 8-controller electrical-domain comparison dashboard on T6 | `run_power_electronics_5ctrl_plots.m` | `data/fig_s4_pe7_8ctrl.csv` | Stage 4 |
| `figures/fig_s5_s6s7_sensitivity.png` (`.fig`) | S6/S7 ambient (30/40/50 °C) and ESR (5/10/20 mΩ) sensitivity sweep (ICTM-Tetris vs SOTL) | `scripts/run_stage5_s6s7.m` | `data/fig_s5_s6s7_sensitivity.csv` | Stage 5 |
| `figures/fig_s7_sumo_corridor.png` (`.fig`) | SUMO corridor (scale 0.07) time loss by event & mean teleports (from existing JSON) | `scripts/run_stage7_sumo_resco.m` | `data/fig_s7_sumo_corridor.csv` | Stage 7 |
| `figures/fig_s7_sumo_corridor_0p1.png` (`.fig`) | SUMO corridor (scale 0.10) time loss by event & mean teleports (from existing JSON) | `scripts/run_stage7_sumo_resco.m` | `data/fig_s7_sumo_corridor_0p1.csv` | Stage 7 |
| `figures/fig_s7_sumo_city.png` (`.fig`) | SUMO city (scale 0.03) time loss by event & mean teleports (from existing JSON) | `scripts/run_stage7_sumo_resco.m` | `data/fig_s7_sumo_city.csv` | Stage 7 |
| `figures/fig_s7_resco_networks.png` (`.fig`) | RESCO 8-network mean delay comparison with SD bars (from existing JSON) | `scripts/run_stage7_sumo_resco.m` | `data/fig_s7_resco_networks.csv` | Stage 7 |
| `figures/fig_c1_graphical_abstract.png` (`.fig`) | Composite 1: concept → controller → circuit → headline findings | `scripts/run_stage8_composites.m` | `data/fig_c1_graphical_abstract.csv` | Stage 8 |
| `figures/fig_c2_benchmark_overview.png` (`.fig`) | Composite 2: Stage 1(a) delay bars + Stage 1(f) win/loss heatmap | `scripts/run_stage8_composites.m` | `data/fig_c2_benchmark_overview.csv` | Stage 8 |
| `figures/fig_c3_hardware_verification.png` (`.fig`) | Composite 3: equivalence, Simscape µV tracking, 5 µs dead-time, power-path transient | `scripts/run_stage8_composites.m` | `data/fig_c3_hardware_verification.csv` | Stage 8 |
| `figures/fig_c4_power_electronics_T6_8ctrl.png` (`.fig`) | Composite 4: T6 8-controller ΣvC, peak energy, switching events, conduction loss | `scripts/run_stage8_composites.m` | `data/fig_c4_power_electronics_T6_8ctrl.csv` | Stage 8 |
| `figures/fig_c5_robustness_t12_t13_t14.png` (`.fig`) | Composite 5: T12 stuck sensor, T13 noise, T14 lamp failure (full vs ablated vs Actuated) | `scripts/run_stage8_composites.m` | `data/fig_c5_robustness_t12_t13_t14.csv` | Stage 8 |
| `figures/fig_c6_network_sumo_resco.png` (`.fig`) | Composite 6: SUMO corridor, SUMO city, and RESCO 8-network overview | `scripts/run_stage8_composites.m` | `data/fig_c6_network_sumo_resco.csv` | Stage 8 |
