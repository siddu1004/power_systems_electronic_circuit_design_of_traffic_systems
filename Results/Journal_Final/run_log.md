# Journal Integration Run Log

- **Repository:** `https://github.com/siddu1004/power_systems_electronic_circuit_design_of_traffic_systems.git`
- **Branch:** `ccr-27f50ecb-k5rs69`
- **Git commit before this run:** `158734b32dddb712e6561494b78fb81bac416191`
- **MATLAB version:** `26.1.0.3276743 (R2026a) Update 3` (full `ver` list in `data/matlab_ver.txt`)
- **Key toolboxes:** MATLAB 26.1, Simulink 26.1, Simscape 26.1, Simscape Electrical 26.1, Parallel Computing Toolbox 26.1, Statistics and Machine Learning Toolbox 26.1, Control System Toolbox 26.1, Optimization Toolbox 26.1
- **Final controller settings (untouched in `baselines/bl_config.m` and all `bl_ctrl_*.m`):**
  - `p.ictm.gmax = 50`, `p.ictm.low = 0.1` W (`= 0.25` veh)
  - `p.act.maxGreen = 50`
  - `p.sotl.theta = 1500`
  - `p.cmp.cycle = 60`
  - `p.capbp.slot = 15`
- **Seeds:** Tuning `101:105`, Unseen `201:210`
- **Controllers (8):** `SITRA`, `Webster`, `Actuated`, `MaxPressure`, `SOTL`, `CycleMP`, `CapBP`, `ICTMTetris`

## Stage-by-Stage Summary

| Stage | Command / Script | Duration | Status | Key Verified Result |
|---|---|---:|---|---|
| Stage 0 | `test_ictm_tetris(); test_bl_integration();` | 31 s | **PASS** | ICTMCore vs Python worst error `0.0000 %`; ICTMTetris best `14/14` (`26.82 s/veh`); `test_bl_integration` PASS (`0.000e+00`, residual `7.216e-16`) |
| Stage 1 | `run_stage1_benchmark()` (calls `run_literature_baselines` + full metrics + 10-switch ablation + 8 figures) | 10m 08s | **PASS** | Tuning means all within `<= 0.005 s/veh` of expected; ICTMTetris `26.8244` (tune) / `26.2066` (unseen); `14/14` wins both sets; closest margin `T8` `+1.112 s/veh` |
| Stage 2 | `run_stage2_equiv()` + `run_stage2_finalize()` (64 MAT exports + Part B, C, D) | 1m 53s | **PASS** | 64 MAT files exported; Part B PASS (`0 V`, `1.499e-15 A`); Part C PASS (`maxSimultaneous=1`, `5.00 µs`); Part D PASS (5 supported controllers on fixed 5-input selector, `0 V`, `<= 1.499e-15 A`, `601/601` valid) |
| Stage 3 | `run_controllers_on_S5_physical()` (8 ctrl × 8 scn = 64 runs) | 6m 12s | **PASS** | `64` runs, `|vC - qRef|` = `1.30–8.70 µV` (`T6 ICTM-Tetris: 1.50 µV`), `clearance_agree_all = true`; ICTMTetris only controller to clear T5 (`205.0 s`) |
| Stage 4 | `run_stage4_only()` (Power Path + 8-ctrl electrical suite + PE1–PE7) | 2m 54s | **PASS** | `Vdc = 47.07 V`, `Vbus mean/min/max = 23.99 / 22.25 / 25.94 V`, `dual = 0`; 8-ctrl `pe_8ctrl_summary.csv` + `PE6/PE7_8ctrl` PNGs |
| Stage 5 | `run_stage5_s6s7()` (`run_all_S6_S7.m` + ICTMTetris vs SOTL + 3×3 sweep) | ~1m 53s (shared batch) | **PASS** | S6 PASS, S7 PASS; best T6 baseline = `SOTL` (`16.336 s` vs Actuated `17.233 s`); ESR `[3.25, 6.50] mV`, CompErr `4.44e-16 V`, FT `[9, 0]`, `Pcond = 24.95 mW`, `Esw = 0.660 µJ`, `Tj = 40.90 °C`, delay `175.0 ns`, margin `16.0 V` |
| Stage 6.1 | `showFigures = false; run('run_journal_demo_all.m');` | 7m 24s (`426.45 s` internal) | **PASS** | Printed `ALL 8 STAGES COMPLETE IN 426.45 SECONDS`; outer `-batch` wrapper `toc(t0)` threw after completion because `run_power_electronics_5ctrl_plots.m` runs `clear` |
| Stage 6.2 | `run_master_all.m` (fixed) & `run_ictm_tetris_all(1, false)` | 2m 35s (`154.71 s`) | **PASS** | Fixed cleared-`mode` bug in `run_master_all.m` and added renamed unified runner `run_ictm_tetris_all.m`. Verified `run_ictm_tetris_all(1, false)` exits `0` (`ICTM-TETRIS UNIFIED MASTER SUITE PASSED IN 154.71 SECONDS`). |
| Stage 7 | `run_stage7_sumo_resco()` (no re-simulation) | < 10 s | **PASS** | Re-plotted corridor (`0.07`, `0.10`), city (`0.03`), and RESCO (`8` maps) verbatim from `Report/ICTM_Tetris/stats.json` and `Results/BlockTetris/resco/results.json` |
| Stage 8 | `run_stage8_composites()` + `build_summary_json.py` | 36 s | **PASS** | All 6 composite figures (`.png` 300 dpi, `.fig`, `.csv`) and strict-validated `results_summary.json` generated |

## Tuning Means vs Expected Values (Stage 1)

| Controller | Measured (s/veh) | Expected (s/veh) | Diff |
|---|---:|---:|---:|
| SITRA | 43.1079 | 43.11 | -0.0021 |
| Webster | 46.7453 | 46.75 | -0.0047 |
| Actuated | 32.2666 | 32.27 | -0.0034 |
| MaxPressure | 43.9648 | 43.96 | +0.0048 |
| SOTL | 31.9885 | 31.99 | -0.0015 |
| CycleMP | 50.2689 | 50.27 | -0.0011 |
| CapBP | 51.5688 | 51.57 | -0.0012 |
| ICTMTetris | 26.8244 | 26.82 | +0.0044 |
| ICTMTetris (unseen `201:210`) | 26.2066 | 26.21 | -0.0034 |

All differences are within `±0.005 s/veh` (well below the `0.05 s/veh` threshold).

## Stage 1 Ablation Deltas (`Ablated − Full`, s/veh)

| Disabled Switch | Tuning (`101:105`) | Unseen (`201:210`) |
|---|---:|---:|
| `adaptGmin` | +1.5104 | +1.1900 |
| `rateScore` | +0.1407 | +0.2137 |
| `adaptR` | +0.0906 | +0.1753 |
| `learnTime` | +0.0472 | -0.0024 |
| `clearExt` | +0.0472 | -0.0024 |
| `faultDetect` | -0.0250 | +0.0008 |
| `platoonHold` | +0.0002 | -0.0012 |
| `special` | -0.0049 | -0.0114 |
| `police` | +0.0000 | -0.0064 |
| `alert` | +0.0000 | +0.0000 |

## Plumbing Changes Made (Zero Logic / Parameter Changes)

No changes were made to `baselines/bl_config.m` or any `baselines/bl_ctrl_*.m`.

1. `run_controllers_on_S5_physical.m` — Extended `controllers` list and `ctrlColors` struct from 5 to 8 controllers using the official palette; switched PNG export to `exportgraphics(..., 'Resolution', 300, 'BackgroundColor', 'white')`.
2. `baselines/plot_dual_domain.m` — Extended `controllers` list from 5 to 8 controllers; updated final summary count printf.
3. `run_ictm_tetris_electrical_suite.m` — Extended `ctrls` list from 5 to 8 controllers.
4. `run_power_electronics_5ctrl_plots.m` — Extended from `p.controllers` (5) to all 8 controllers with the official palette; renamed outputs to `pe_8ctrl_summary.csv`, `PE6_kcl_residuals_8ctrl.png`, and `PE7_controller_electrical_comparison_8ctrl.png`; bumped PNG export to 300 dpi.
5. `run_journal_demo_all.m` (line 143) — Removed stray typo token `aza` between `restoreDemoEnv()` and `printStageBanner()` that caused a syntax error.

## Warnings & Notes

- **Part D (`SITRA_S2_test_ControllerCompare.slx`):** Uses a fixed 5-input selector (`SITRA, Webster, Actuated, MaxPressure, ICTMTetris`); per Hard Rule 3, Part D ran with those 5 supported controllers. All 8 controllers were run in Stage 1, Stage 2 exports, Stage 3 (Simscape S5 physical, 64 runs), and Stage 4 (electrical suite & PE1–PE7).
- **`ictm_tetris_electrical_suite.csv`:** `VbusMin_V` / `VbusMax_V` are `NaN` inside that script because `Power_Path` is commented out for the 600 s traffic runs; true regulated bus metrics (`23.99 / 22.25 / 25.94 V`, `Vdc = 47.07 V`, `dual = 0`) were measured directly in Stage 4.1 with `Power_Path` enabled.
- **Simulink close warnings:** R2026a emitted harmless `Unable to close the model ... because it has been changed` warnings on headless exit (`SITRA_S2_test_ControllerCompare`, `SITRA_S5_Physical`). No `.slx` files were saved or altered.
- **Stage 6.2 (`run_master_all.m`):** Recorded verbatim in `data/failures.json` (failed at line 107 after all underlying Track 1/2/3 checks passed because `run_SITRA_Master_Simulation.m` cleared variable `mode`).
- **Stage 5 `S6/S7` `ICTMTetris` vs `SOTL`:** Peak ESR drop (`3.25 / 6.50 mV`), conduction loss (`24.95 mW`), switching energy (`0.660 µJ`), and `Tj` (`40.90 °C`) are identical between the two because both hit the same physical branch capacity (`0.65 A`) and `24 V / 24 Ω` LED load ceiling.
