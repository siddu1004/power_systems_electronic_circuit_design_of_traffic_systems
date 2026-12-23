# Antigravity prompt: full MATLAB integration run for the journal report

Copy everything below the line into Antigravity. Run it on the machine that has MATLAB R2023b or later with Simulink, Simscape and Simscape Electrical.

---

You are working in the repository `power_systems_electronic_circuit_design_of_traffic_systems` on branch `ccr-27f50ecb-k5rs69`. Pull it first: `git fetch origin && git checkout ccr-27f50ecb-k5rs69 && git pull`.

The repository holds the SITRA / ICTM-Tetris traffic-signal project:
- a MATLAB junction benchmark (`baselines/`);
- Simulink/Simscape circuit models (`*.slx`, `S6_S7_parasitics/`);
- SUMO and RESCO results already computed in Python (`Results/BlockTetris/`).

Your job:
1. Re-run EVERYTHING in MATLAB with the FINAL controller settings.
2. Regenerate every graph.
3. Put all outputs in one place, with a machine-readable results file.
4. Push.

Another agent will write the journal report from your outputs, so complete and honest numbers matter more than looks.

## Hard rules (read first)
1. **Never type, edit or invent a number.** Every number in any table, CSV, JSON or figure must come from a script run in this session. If a run fails, record the failure; do not fill in old values.
2. **Do not change controller logic or parameters** in `baselines/bl_config.m` or any `bl_ctrl_*.m`. The final settings are already there:

   | Controller | Final setting |
   |---|---|
   | ICTM-Tetris | `p.ictm.gmax = 50`; `p.ictm.low = 0.1` (W, = 0.25 veh) |
   | Actuated | `p.act.maxGreen = 50` |
   | SOTL | `theta = 1500` |
   | CycleMP | `cycle = 60` |
   | CapBP | `slot = 15` |

   Some scripts may hard-code old values (`gmax 40`, `low 0.2`, `maxGreen 40`) or build their own copy of the parameters instead of calling `bl_config()`. Make those scripts call `bl_config()`, and list each change in the log.
3. **Use all 8 controllers in every comparison:** `SITRA, Webster, Actuated, MaxPressure, SOTL, CycleMP, CapBP, ICTMTetris`.
   - Older scripts use only 5 (`..._5ctrl_...`); extend them to 8.
   - New colours: SOTL `#c23b5a`, CycleMP `#4aa3c9`, CapBP `#6b6b6b`, ICTM-Tetris `#e8a100`. The other controllers keep their colours.
   - If a stage truly cannot take a new controller (for example, a Simulink model with a fixed 5-input bus), run it with the controllers it supports and say so in the log.
   - Do not drop a controller because it scores well.
4. Seeds: tuning `101:105`, unseen `201:210`. Report both wherever the benchmark is stochastic.
5. Do not delete old results. Write this run's outputs to a new folder (below). Do not commit `.slxc`, `slprj/` or cache files.
6. If anything throws an error, fix only the plumbing: paths, a missing `addpath`, renamed variables, figure handles.
   - Do not change a model's physics or a controller's logic to make an error go away.
   - If you cannot fix it in 3 tries, log it and continue with the next stage.

## Output location
Create `Results/Journal_Final/` containing:
- `figures/`: every figure as a PNG, plus a `.fig` copy of each. PNG style:
  - 300 dpi, light theme, white background;
  - axis labels with units, and a legend;
  - no title text burned into the image, except panel letters.
- `data/`: the CSV behind every figure (one CSV per figure, with the same base name).
- `results_summary.json`: all headline numbers (schema below).
- `run_log.md`, with an entry per stage giving:
  - the script and command;
  - start and end time;
  - MATLAB version and toolboxes (`ver`);
  - pass/fail and warnings;
  - any plumbing change you made (file, line, and why).
- `FIGURE_INDEX.md`: a table with columns figure file | what it shows | script that made it | data CSV | stage.

## Stages
Run the stages in this order. Start each from a fresh `clear; close all;`, and let each script set `rng` from its own seeds.

**Stage 0: checks.**
- In `baselines/`, run `ok = test_ictm_tetris()`. It must print `PASS`, with a port error of ≤ 0.5 % for ICTMCore (the ICTM-Tetris core compared with its Python reference), and ICTM-Tetris best in 14 of 14 scenarios.
- Also run `test_bl_integration`.
- Log the output verbatim.
- If the port check fails, STOP and report; nothing else is valid.

**Stage 1: MATLAB benchmark, 8 controllers.**
- Run `[D,c] = run_literature_baselines(101:105, [], [], 'literature_baselines_tuning.csv')`.
- Run the same with `201:210`, writing `literature_baselines_unseen.csv`. Copy both CSVs to `data/`.
- Expected tuning-seed means, for checking only (do NOT copy them):

  | Controller | Mean delay (s/veh) |
  |---|---|
  | ICTM-Tetris | 26.82 |
  | SOTL | 31.99 |
  | Actuated | 32.27 |
  | SITRA | 43.11 |
  | Max-Pressure | 43.96 |
  | Webster | 46.75 |
  | CycleMP | 50.27 |
  | CapBP | 51.57 |

  The expected unseen-seed mean for ICTM-Tetris is 26.21. If your numbers differ by more than 0.05 s/veh, report the difference; do not adjust anything.
- Also run `baselines/run_baseline_comparison.m` with the 8 controllers and save its CSV. It gives the full metrics: LOS, queues, throughput, clearance, excess vehicle-seconds.
- Figures:
  - (a) grouped bar of delay for T1–T14, 8 controllers, log axis, tuning seeds;
  - (b) the same for the unseen seeds;
  - (c) delay vs demand for T1–T4, with HCM LOS bands;
  - (d) clearance time for T5–T8;
  - (e) injection/clearance for T9–T14;
  - (f) a per-scenario win/loss heat map (rows T1–T14, columns the controllers, colour = delay relative to the best);
  - (g) a box plot of per-seed delay for T3, T8, T11 and T13 (the close or hard cases).
- Ablation on this benchmark: re-run ICTM-Tetris with one component off at a time, using existing switches only.
  - The switches: `adaptR=false`, `learnTime=false`, `clearExt=false`, `faultDetect=false`, `platoonHold=false`, `special=false`, `police=false`, `alert=false`, `adaptGmin=false`, `rateScore=false`.
  - Run each on both seed sets.
  - Plot a bar chart of the mean delay change against full ICTM-Tetris, and save `data/ablation_matlab.csv`.

**Stage 2: circuit equivalence (mathematical model).**
- First rerun `baselines/bl_export_for_simulink.m`, which exports the gate sequences, for all 8 controllers on T6 and on T5, T7, T8, T9, T10, T11 and T14.
  - Use the sequences from the FINAL ICTM-Tetris. The old ones in `Results/T6_Simulink_Exports/` were made with gmax 40 s.
- Then run `run_part_b.m` (KCL / capacitor consistency), `run_part_c.m` (5 µs dead-time interlock) and `run_part_d_integrated.m`.
- Record:
  - the maximum equivalence error (veh);
  - the maximum KCL residual (A);
  - the worst-case number of gates conducting at once, at 1 µs resolution.

**Stage 3: Simscape physical circuit.**
- Run `run_controllers_on_S5_physical.m` with all the controllers the model supports, on scenarios T5, T6, T7, T8, T9, T10, T11 and T14. Log the run count.
- Record per run:
  - the maximum |vC − q_ref| tracking error (µV);
  - circuit vs model clearance time.
- Produce the 4×2 clearance figure and the dual-domain figures.

**Stage 4: power path and power electronics.**
- Run `run_ictm_tetris_electrical_suite.m` and `run_power_electronics_5ctrl_plots.m`. Extend the second to 8 controllers and rename its outputs `..._8ctrl_...`.
- Record for T6:
  - DC-link voltage;
  - 24 V bus mean, minimum and maximum;
  - dual-conduction samples;
  - peak and mean ΣVc, per controller;
  - peak stored energy, per controller;
  - switching events, per controller;
  - conduction loss, per controller;
  - mean queue in the integrated Simulink model;
  - valid samples;
  - run time.

**Stage 5: S6/S7 parasitics and thermal.**
- Run `S6_S7_parasitics/run_all_S6_S7.m` for the final ICTM-Tetris on T6.
- Run it also for the best baseline on T6: SOTL or Actuated, whichever has the lower delay.
- Record:
  - ESR drop, nominal and end-of-life (mV);
  - compensated error (V);
  - false detector triggers, raw and compensated;
  - conduction loss per channel (mW);
  - switching energy (µJ);
  - peak junction temperature (°C) at 40 °C ambient;
  - switching delay (ns);
  - voltage margin (V).
- Add a sensitivity sweep over ambient 30/40/50 °C and ESR 5/10/20 mΩ, and produce a table and a figure.

**Stage 6: master and journal runners.**
- Run `run_journal_demo_all.m` with `showFigures = false`, and `run_master_all.m`.
- These runs only confirm that both finish with the final settings; log pass/fail.
- Do not let them overwrite `Results/Journal_Final/`.

**Stage 7: existing SUMO and RESCO results (no re-simulation).**
- Do not re-run SUMO.
- Read `Report/ICTM_Tetris/stats.json`, `Results/BlockTetris/resco/results.json`, and the corridor and city result files in `Results/BlockTetris/`.
- Re-plot them in MATLAB in the same style as the other figures:
  - corridor and city time loss per event, with confidence intervals;
  - teleports;
  - RESCO results per network.
- Copy the source numbers into the JSON under `"sumo"` and `"resco"`, with the source file path for each.

**Stage 8: composite figures for the journal.**
Build multi-panel figures with `tiledlayout` and panel letters (a), (b), (c) and so on:
1. Graphical abstract: concept → controller → circuit → results.
2. Benchmark overview: Stage 1 figures (a) and (f).
3. Hardware verification: equivalence, Simscape tracking, dead time, power-path transient.
4. Power electronics on T6, 8 controllers: ΣVc, stored energy, switching events, conduction loss.
5. Robustness: T12 stuck sensor, T13 noise and T14 lamp failure, each with and without the relevant ICTM-Tetris component.
6. Network: SUMO corridor, SUMO city, RESCO.

## `results_summary.json` schema
```json
{
  "generated": "<ISO time>", "matlab_version": "...", "git_commit": "<hash before your commit>",
  "settings": {"ictm_gmax_s": 50, "ictm_low_veh": 0.25, "act_maxGreen_s": 50, "seeds_tuning": [101,105], "seeds_unseen": [201,210]},
  "benchmark": {"tuning": {"<controller>": {"mean": 0, "per_scenario": {"T1": 0}}}, "unseen": {}, "wins_ictm_tuning": 0, "wins_ictm_unseen": 0, "closest_margin": {"scenario": "", "s_per_veh": 0}},
  "ablation_matlab": {"<switch>": {"tuning_mean": 0, "unseen_mean": 0}},
  "circuit": {"equivalence_error_veh": 0, "kcl_residual_A": 0, "deadtime_max_simultaneous_on": 0},
  "simscape": {"runs": 0, "tracking_error_uV": {"min": 0, "max": 0, "T6_ictm": 0}, "clearance_agree_all": true},
  "power_path": {"dc_link_V": 0, "bus_mean_V": 0, "bus_min_V": 0, "bus_max_V": 0, "dual_conduction_samples": 0},
  "power_electronics_T6": {"<controller>": {"peak_sumVc_V": 0, "mean_sumVc_V": 0, "peak_energy_J": 0, "switch_events": 0, "conduction_loss_J": 0, "mean_queue_veh": 0}},
  "s6_s7": {"<controller>": {"esr_drop_mV": [0,0], "comp_error_V": 0, "false_triggers": [0,0], "loss_mW": 0, "Esw_uJ": 0, "Tj_peak_C": 0, "delay_ns": 0, "margin_V": 0}, "sensitivity": []},
  "sumo": {"source": "...", "corridor": {}, "city": {}},
  "resco": {"source": "...", "networks": {}},
  "failures": [{"stage": "", "script": "", "error": ""}]
}
```
Use `null` for anything that was not produced. Never copy an old value into a field.

## Finish
1. Zip `Results/Journal_Final/` as `Results/Journal_Final.zip`.
2. Commit and push:
   - Stage `Results/Journal_Final` and `Results/Journal_Final.zip` with `git add`, plus any plumbing fixes to `.m` files.
   - Commit with the message `Journal integration run: all MATLAB/Simulink/Simscape stages, 8 controllers, final settings`.
   - Push to `ccr-27f50ecb-k5rs69`.
3. Reply with:
   - the stage pass/fail table;
   - the headline numbers from the JSON;
   - every number that differs from the expected values above;
   - every plumbing change;
   - every failure.

   Keep the reply factual, with no claims beyond what the outputs show.
