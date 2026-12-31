# Figures Directory (Categorized)

All generated project figures are organized into numbered subfolders below. Legacy output locations under `Results/` are retained so existing MATLAB runners continue to work unchanged.

| Subfolder | Files | Contents |
|---|---:|---|
| `00_sitra_mpc_reference/` | 14 | Frozen Part 8 SITRA MPC reference & Part 9 discrete switching plots (`01..14_*.png`) |
| `01_benchmark_8ctrl/` | 8 | 8-controller MATLAB benchmark (`T1–T14` tuning/unseen, LOS demand curve, clearance, heatmap, boxplots, 10-switch ablation) |
| `02_circuit_equivalence/` | 2 | 5 µs dead-time interlock & Part D integrated Simulink queue-vs-capacitor equivalence |
| `03_simscape_physical/` | 14 | Physical `SITRA_S5_Physical.slx` circuit schematics, MOSFET channels, currents, and 8-controller 4×2 clearance curves |
| `04_dual_domain/` | 16 | Synchronized 4-panel dual-domain waveforms (8 controllers × T6 & T9) |
| `05_power_electronics_8ctrl/` | 12 | Power path transient, PE1–PE7 waveforms, KCL residuals (`_8ctrl`), and 8-controller comparison dashboard |
| `06_parasitics_thermal_s6_s7/` | 5 | Stage S6 capacitor ESR compensation, Stage S7 MOSFET thermal plots, and 3×3 ambient/ESR sensitivity sweep |
| `07_network_sumo_resco/` | 4 | Existing SUMO corridor (`0.07`, `0.10`), SUMO city (`0.03`), and RESCO 8-network re-plots |
| `08_journal_composites/` | 6 | Multi-panel journal composite figures (`fig_c1`..`fig_c6`) |
| `09_report_ictm_matlab/` | 18 | Report figures from `run_ictm_tetris_full_matlab_suite.m` |

See `Results/Journal_Final/FIGURE_INDEX.md` for full script-to-CSV lineage of the final journal integration run.
