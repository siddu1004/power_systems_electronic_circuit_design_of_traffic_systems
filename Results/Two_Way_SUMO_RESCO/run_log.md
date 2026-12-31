# Run Log — Unified `sumo_bridge.py` + `sumo_run.m` + `ictm_general.m` Verification

Repository: `siddu1004/power_systems_electronic_circuit_design_of_traffic_systems`  
Branch: `ccr-27f50ecb-k5rs69`  
Environment:
- **MATLAB:** R2026a Update 3, Simscape, Simscape Electrical, Parallel Computing Toolbox
- **Python (SUMO venv):** 3.14.6 (`C:\Users\saisi\.antigravity-ide\external\sumo_venv`)
- **SUMO:** 1.29.0 (`eclipse-sumo==1.29.0`, `libsumo==1.29.0`, `traci==1.29.0`, `sumolib==1.29.0`)
- **Transport:** `sumo_matlab/sumo_tcp_link.m` + `sumo_matlab/sumo_tcp_server.py` (windowless `pythonw.exe`, Base64 float64 frames, zero console popups)
- **Unified SUMO pipeline:** `sumo_matlab/sumo_bridge.py` + `sumo_matlab/sumo_run.m` + `sumo_matlab/ictm_general.m` (`frozenQ = Inf`) + `sumo_matlab/simple_controllers.m` (`Webster`, `Actuated`, `MaxPressure`, `SOTL`)
- **Archived superseded outputs:** `Results/Two_Way_SUMO_RESCO/invalid/` (`sumo_bridge_ml.py` / `ictm_general_ml.m`)
- **Date:** 2026-12-31

---

## Stage-by-stage pass / fail log

| Stage | Script(s) | Output | Status | Key measured result |
|---|---|---|---|---|
| 0 — Existing checks & Eq. (1)–(5), (9)–(16) | `baselines/test_ictm_tetris`, `baselines/test_bl_integration`, `verify_equations(201..203)` | `data/equation_check_matlab{,_202,_203}.csv` | **PASS** | 14/14 wins, 0.0000% port err, mean 26.82 s; conservation `7.216e-16`; 0 rows > `1e-9` on seeds 201–203 |
| 1A — Bridge conservation & Acceptance A | `test_bridge_conservation.m`, `run_accept_a_cologne1.m`, `sumo_run` | `data/bridge_conservation_check.csv`, `data/accept_a_cologne1.csv` | **PASS** | 181 steps, error `0.000e+00`; `cologne1` Fixed seed 1 via `sumo_run` = `71.540 s` (`bal=0`, `conf=0`) |
| 1B — Acceptance B (1-way SITRA SUMO, 960 jobs) | `sumo_matlab/run_accept_b_oneway_sitra.m` | `data/accept_b_oneway_sumo{,_by_test}.csv`, `figures/accept_b_oneway_sumo.{png,fig}` | **PASS (7/8 <= 0.5 s)** | `tau = [2.20, 2.00, 3.10] s`, max error `0.000e+00`. `SITRA` 33.13 (+0.03), `Webster` 39.42 (-0.28), `Actuated` 35.71 (-0.29), `MaxPressure` 33.01 (-0.49), `SOTL` 35.90 (-0.50), `CycleMP` 40.15 (-0.35), `ICTMTetris` 28.09 (-0.31), **`CapBP` 46.73 (-0.57 s)** |
| 2 — General controllers (`ictm_general.m`, `SOTL`) | `test_general_controller.m`, `test_ictm_general_equiv.m`, `simple_controllers.m` | `data/accept_c_general_equiv.csv` | **PASS** | `ictm_general.m` and `ictm_general_ml.m`: 0 diffs across T1–T14 (seed 201). `simple_controllers('SOTL', ...)`: **0 diffs** vs `baselines/bl_ctrl_sotl.m` across T1–T14 (seed 201) |
| 3A — Two-way SITRA MATLAB queue (13 cases × 6 ctrls, seeds 201–210) | `sumo_matlab/sim_sitra_twoway_matlab.m` | `data/sitra_twoway_matlab.csv`, `figures/sitra_twoway_plans_ab.{png,fig}`, `figures/sitra_twoway_matlab_delay.{png,fig}` | **PASS** | Medium demand **3,050 veh/h** (`sitra_twoway_config.m`). `ICTMcity` wins **9/13**, `ICTMTetris` wins **1/13**, **`SOTL` wins 3/13** (`high_PlanB`, `onesided_PlanB`, `surge_PlanB`) |
| 3B — Two-way SITRA live SUMO (6 cases × 2 plans × seeds 211–220 × 6 ctrls = 720 runs) | `sumo_matlab/run_two_way_sitra_confirm.m` | `data/sitra_twoway_sumo{,_runs}.csv`, `figures/sitra_twoway_sumo_delay.{png,fig}` | **PASS** | Base demand **2,640 veh/h** at level 1.0 (`2,112` medium, `1,584` low). 720/720 OK (`607.1 s`, `bal=0`, `conf=0`). `ICTMcity` wins **7/12**, `ICTM` wins **3/12**, **`SOTL` wins 2/12** (`medium_PlanA`, `fewer_turns_PlanA`) |
| 3C — MATLAB vs Octave cross-check (`medium`, Plan B, seed 201) | `sumo_matlab/run_sitra_twoway_planned_check.m` | `data/sitra_twoway_matlab_vs_octave.csv` | **PASS** | **Bit-for-bit match (`±0.000 s`)** on all 5 controllers |
| 3D — Simscape `SITRA_Two_Way_S5.slx` | `sumo_matlab/build_SITRA_Two_Way_S5.m` | `models/SITRA_Two_Way_S5.slx`, `data/sitra_twoway_simscape_check.csv`, `figures/sitra_twoway_simscape.{png,fig}` | **PASS** | Max `|vC - q_MATLAB| = 4.000 µV` (mean `0.091 µV`), 0 interlock violations |
| 4A — Peelamedu corridor (`scale=0.07`, seeds 11–13, 15 runs) | `sumo_matlab/run_coimbatore_bridge.m` | `data/sumo_corridor_city_matlab.csv`, `data/sumo_corridor_city_summary.csv`, `figures/sumo_corridor_city.{png,fig}` | **PASS** | 15/15 OK (`361.5 s`, `bal=0`, `conf=0`). Means: `Fixed` 818.2, `SumoActuated` 385.8, `MaxPressure` 384.2, `ICTM` 349.5, **`ICTMcity` 270.7 s** (v13 no-police: 360.3 s) |
| 4B — Coimbatore city (`scale=0.03`, seeds 11–13, 15 runs, no 300 s limit) | `run_coimbatore_bridge.m`, `run_coimbatore_city_extra.m` | `data/sumo_corridor_city_matlab.csv`, `data/sumo_corridor_city_summary.csv`, `data/city_conflicts_list.csv` | **PASS** | 15/15 OK (`bal=0`, `conf=10` — **all 10 come from `sumo/city/net.net.xml`'s own `netconvert`/OSM programs**). 3-seed means: `Fixed` 636.5, `SumoActuated` 410.3, `MaxPressure` 441.8, `ICTM` 324.6, **`ICTMcity` 307.9 s** (stored v13 seeds 11–12: 264.2 s) |
| 5 — RESCO 8 maps (seeds 1–5, 5 ctrls = 200 runs) | `sumo_matlab/run_resco.m`, `compare_resco_octave.py` | `data/resco_runs_matlab.csv`, `data/resco_matlab_vs_octave.csv`, `data/resco_summary_matlab.csv`, `data/cologne1_cli_repeatability.csv`, `figures/resco_matlab.{png,fig}` | **PASS** | 191/200 within `0.1 s` of `octave/resco_runs.csv` (**175/175 on `cologne3`–`arterial4x4`**). All 9 diffs strictly on `cologne1` (max `3.915 s` Fixed s2). Six bit-for-bit identical `sumo.exe` 1.29.0 CLI runs on Windows returned `68.632 s` (4×) and `72.547 s` (2×) — **cause not known** |
| 6 — Power path DC48 vs AC230 + 2 µs check + Eq. (7)/(8) | `sumo_matlab/run_power_path_comparison.m` | `models/Power_Path_DC48.slx`, `data/power_path_dc_vs_ac.csv`, `data/power_path_dc48_2us_check.csv`, `data/eq7_eq8_verification.csv`, `figures/power_path_dc_vs_ac.{png,fig}` | **PASS** | Fig. 8 `"data1"`/`"data2"` removed (`HandleVisibility='off'`), panel (b) unclipped (`ylim([0 40])`). Steady window `t >= 0.25 s`: AC `23.99 V` (`22.25–25.94`), DC `24.01 V` (`22.28–25.53`). Full startup peak: AC **`31.5758 V` at `0.00980 s`**, DC 20 ms **`33.5715 V` at `0.01534 s`**. At `Ts_local = 20 µs`: `mean_d = 0.3988` vs ideal `0.5007` (`WARN`, `9.42%` DCM). At **`Ts_local = 2 µs`**: **`mean_d = 0.4953` vs ideal `0.5006` (`abs_diff = 0.0053`, `PASS`, `0.00%` DCM)** |
| 6B — Separate DC48 slower soft-start tests (50 ms & 100 ms; original 20 ms unchanged) | `sumo_matlab/run_power_path_comparison.m` | `data/power_path_softstart_sweep.csv`, `figures/power_path_softstart_sweep.{png,fig}` | **PASS** | `DC48_20ms_original`: peak `33.5715 V` (`0.01534 s`), `I_L pk = 22.8384 A`, `t_95% = 0.0112 s`, UV trip `No`. `DC48_50ms_test`: peak **`29.7829 V`** (`0.03276 s`), `I_L pk = 9.1353 A`, `t_95% = 0.0250 s`, UV trip `No`. `DC48_100ms_test`: peak **`28.1586 V`** (`0.06006 s`), `I_L pk = 7.3758 A`, `t_95% = 0.0486 s`, UV trip `No` |
| 6 — External references (8 URLs) | `sumo_matlab/fetch_references.py` | `data/reference_verification.{json,csv}` | **PASS (7/8)** | 7 verified verbatim; `IS_7537_Draft` HTTP 404 (not verified) |
| 7 — Isolated logic tests (13 rules) | `sumo_matlab/test_logic_rules.m` | `data/logic_rule_tests.csv` | **PASS** | 13/13 PASS |
| 8 — Diagrams & verification report | `make_clarity_diagrams.py`, `build_clarity_report.py` | `drawio/*.{drawio,png}`, `SITRA_Field_Count_Sheet.docx`, `Clarity_and_Verification.{docx,pdf}` | **PASS** | Includes 10 city conflicts, `cologne1` cause-not-known note, 2 µs DC48 duty check, clean Fig. 8, `3,050` vs `2,640` demand statement |

---

## Demand mismatch between two-way models (stated explicitly)
- **MATLAB queue model (`sitra_twoway_config.m`):** `3,050 veh/h` at `medium` (`1050 + 950 + 550 + 500`); `low = 1,630`, `high = 4,330`, `one_sided = 2,750 veh/h`.
- **Live SUMO model (`sumo_matlab/sitra_two_way_demand.csv`):** `2,640 veh/h` at level `1.0` (`high`); `medium (0.8) = 2,112`, `low (0.6) = 1,584 veh/h`.
- Absolute delays from the two models are not directly comparable.

## Coimbatore city conflicting priority-`G` pairs (10 total)
All 10 come directly from `sumo/city/net.net.xml`'s own `netconvert`-generated OSM signal programs (`data/city_conflicts_list.csv`), identical for all 5 controllers (`Fixed`, `SumoActuated`, `MaxPressure`, `ICTM`, `ICTMcity`):
- `joinedS_12917445872_247406500_5563381294_cluster_12917445804_12917445864_12917445865_13551452903_#2more`: green phases 3 & 4 links `(14,17)`, `(14,18)`, `(14,19)` (6 pairs); green phase 5 links `(16,25)`, `(16,26)` (2 pairs).
- `joinedS_1481624802_cluster_1481624776_8935643622`: green phase 3 links `(9,22)` (1 pair).
- `joinedS_4522402848_5563626110_5563729311_cluster_12917660768_12917660772_12917660776_12917660779`: green phase 2 links `(16,18)` (1 pair).
