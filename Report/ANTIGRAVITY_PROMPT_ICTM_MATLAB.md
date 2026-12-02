# Antigravity prompt: ICTM-Tetris v13 (full) in the MATLAB / Simulink parts

Paste everything below the line into Antigravity, with the repository open in MATLAB.

---

You are working in the SITRA MATLAB/Simulink repository. The traffic controller
**ICTM-Tetris v13 (full, final version)** is now the standard controller. It is already
implemented and tested. **Do not write your own ICTM / Tetris controller and do not
change its logic or parameters.** Any earlier ICTM code you wrote is replaced by these files:

- `baselines/bl_ctrl_ictm_tetris.m`: the FULL ICTM-Tetris v13 controller (controller name `'ICTMTetris'`)
- `baselines/bl_ctrl_ictm_core.m`: v3 junction core only (`'ICTMCore'`), kept for the MATLAB = Python check
- `baselines/bl_config.m`: parameters in `p.ictm` (full) and `p.ictmCore`; `p.controllers` now ends with `'ICTMTetris'`
- `baselines/bl_simulate.m`: dispatches `'ICTMTetris'` and `'ICTMCore'`
- `baselines/test_ictm_tetris.m`: test (prints the T1-T14 table, must print `PASS`)

Display name in every figure and table: `ICTM-Tetris`. Struct field and controller name: `ICTMTetris`.
Colour: `[0.93 0.63 0.00]` (gold). Never use the name in a struct field with a hyphen.

## Tasks, in order

1. Run `test_ictm_tetris` from the repo root. It must print `ICTMCore vs Python reference:
   worst relative error 0.0000 %` and `test_ictm_tetris: PASS`. ICTMTetris mean average delay
   must be **27.89 s** (T1 10.22, T2 15.68, ..., T14 17.62). If not, stop and report: do not
   "fix" the controller.
2. Run `run_baseline_comparison(false)` in MATLAB (not Octave) so `Results/baselines/fig1..fig8`
   are rendered by MATLAB with 5 controllers. Check `baseline_comparison.csv`: rows for SITRA,
   Webster, Actuated and MaxPressure must be identical to the committed version. Only the
   ICTMTetris rows are new.
3. Run `plot_dual_domain` in MATLAB. It now makes `Results/dual_domain/ICTMTetris_T6.png` and
   `ICTMTetris_T9.png` as well as the existing 8 figures.
4. Run `run_controllers_on_S5_physical` (Simscape S5 circuit). ICTMTetris is already in its
   controller list. It must pass the existing assertion `max |vC - qRef| < 1 mV` for ICTMTetris
   on every run, exactly as for the other controllers.
5. Simulink model used by `run_part_d_integrated.m` and `run_presentation_demo.m`: the model's
   controller selector (`SITRA_ControllerSelect`) has 4 inputs (SITRA, Webster, Actuated,
   MaxPressure). Add a 5th input fed from the exported timeseries `active_ICTMTetris` /
   `gates_ICTMTetris`, wired exactly like the Webster / Actuated / MaxPressure inputs (they are
   pre-computed traces, not controller blocks). Create the export with
   `S = bl_export_for_simulink(bl_simulate('ICTMTetris', A, p, net))` for T6 and save it as
   `Results/T6_Simulink_Exports/ICTMTetris_T6.mat`, the same way the other `*_T6.mat` files were made.
   Then in `run_part_d_integrated.m` use `controllers = {'SITRA','Webster','Actuated','MaxPressure','ICTMTetris'}`,
   `selectors = [1 2 3 4 5]`, and change every hard-coded `4` that counts controllers
   (`zeros(4,1)`, `for k = 1:4`, ...) to `numel(controllers)`. Do the same in
   `run_presentation_demo.m` (add the `Res.ICTMTetris` curve and bar, and print its line).
6. Do not edit any frozen file: `mpcSignalModel.m`, `part8_mpc_controller.m`, `createNetwork.m`,
   `bl_plant_step.m`, `bl_inject.m`, `bl_scenarios.m`.

## What to report back
- the test output (step 1),
- the list of figures produced, with paths,
- the S5 assertion result for ICTMTetris,
- any step that failed, with the exact MATLAB error. Do not invent numbers: every number in
  the report must come from a file these scripts wrote.

## Reference numbers (already verified in Octave, for checking)
Average delay [s/veh], 5 seeds, T1-T14 means: SITRA 43.11, Webster 46.75, Actuated 32.31,
MaxPressure 43.96, **ICTM-Tetris 27.89** (lowest of these five in all 14 scenarios; the v3 core
ICTMCore, 29.12 mean, is 1.3 % lower on T4 only). Held-out seeds
201-210: ICTM-Tetris 27.10 vs Actuated 31.08, best in 13 of 14.
