# Antigravity prompt: two-way SITRA, SUMO and RESCO from MATLAB, circuit clarity, full verification

Copy everything below the line into Antigravity. Run it on the PC that has MATLAB with Simulink, Simscape and Simscape Electrical.

---

You are working in the repository `power_systems_electronic_circuit_design_of_traffic_systems`, branch `ccr-27f50ecb-k5rs69`.
Start with `git fetch origin && git checkout ccr-27f50ecb-k5rs69 && git pull`.

## What the user wants
1. Clarity on the SITRA simulation. The present model is one-way; the real junction is two-way. Improve it.
2. SUMO and RESCO simulations driven **live from MATLAB**.
3. Clarity on the power electronics: why each component is there, where the vehicle limits come from, and a real reference for each. Also: can a plain DC source replace the AC-DC stage?
4. Verification of the block diagrams, the logic and all formulas. Quote each formula and say where it is used.
5. The algorithm as draw.io files.

## Rules
1. Never type, edit or invent a number, equation or reference. Every result comes from a script run in this session. If something fails, write that it failed.
2. Do not change the logic or settings in `baselines/bl_config.m` or any `baselines/bl_ctrl_*.m`. New work goes in new files.
3. Do not overwrite `SITRA_S5_Physical.slx` or any stored result. Save new models under new names.
4. Keep every controller in every comparison, also when it beats ICTM-Tetris.
5. Label every value as **measured**, **from a source** (with link and page), **calculated**, or **assumed**.
6. Tune only on seeds 101 to 105. Report on seeds 201 to 210. No tuning on RESCO.
7. Quote a reference only after opening it and finding the exact text. If it cannot be opened, write "not verified".
8. `.gitattributes` already stores the two output folders as normal files, not Git LFS. Keep it that way. Do not commit `slprj/`, `.slxc`, cache files or the RESCO repository. Put no personal data in requests to websites.
9. If a stage fails three times, log it and go on with the next independent stage.
10. Write short sentences in simple English. Do not write "we".

## Facts already checked (do not redo the search, but use them)
**One-way or two-way**
- `createNetwork.m` models only: B1 Hope College to SITRA, B2 Kalapatti to SITRA, B3 Airport to SITRA, B4 SITRA to Goldwins. One green at a time, one exit. The opposite direction, turns and pedestrians are left out.
- OpenStreetMap shows that every road has both directions. They are drawn as two separate one-way carriageways. File: `Report/ICTM_Tetris_Evolution_Journal/data/sitra_junction_openstreetmap.osm`.

| Arm | In | Out | OSM ways |
|---|---|---|---|
| Avinashi Road, ground level, south-west (Hope College) and north-east (Goldwins) | 3 lanes | 3 lanes | 1536797480 (towards NE), 1536797483 (towards SW) |
| Sitra-Kurumbapalayam Road, north | 2 lanes (as imported by SUMO) | check in OSM | 367982084 (in), 592694809 (out) |
| Airport Road, south | 2 lanes | 2 lanes | 592694808 (in), 100493153 (out) |
| G. D. Naidu Flyover | 2 lanes each way, passes above the signal | - | 1303123672, 1303123674 |

- The SUMO corridor, the SUMO city and the RESCO maps already have traffic in several directions. Only the SITRA model, in MATLAB and in `blocktetris/micro_live.py`, is one-way.

**Vehicle limits**
- `createNetwork.m` uses 0.65, 0.35, 0.25 and 0.45 veh/s (2340, 1260, 900 and 1620 veh/h). The file itself says ASSUMED. No paper, site or count stands behind them. Say this openly.
- Also assumed: demand, exit storage of 20 vehicles, queue storage of 60 vehicles.

**Formulas**
- `Report/Clarity_and_Verification/tools/verify_equations.m` compares Eq. (1) to (5) and (9) to (16) of the paper with the controller code, second by second, in all 14 tests with seed 201. All agree (largest difference below 1e-9). Eq. (15) covers normal choices only; late, starving and emergency choices follow separate rules.
- Eq. (6) agrees with ngspice. **Eq. (7) and (8) still need an independent check.**

**DC source**
- `Report/Clarity_and_Verification/tools/dc_source_test.py` ran the same power path in ngspice with both supplies:

| Supply | Mean bus | Lowest | Highest |
|---|---|---|---|
| 230 V AC, transformer, bridge | 24.00 V | 22.53 V | 25.25 V |
| 48 V DC (0.1 ohm, 20 ms soft start, assumed) | 23.99 V | 22.16 V | 25.55 V |

- So the AC stage is not needed for the traffic result or for lamp switching. It is only needed to study mains ripple, hold-up time and mains dips.

**Known mistakes in the present files (report them; do not hide them)**
- `mpcSignalModel.m` says it is a finite-horizon MPC. It has no optimisation. `predictionCycles`, `wTotal`, `wB1` and `wDelta` are never used. It is a greedy green split.
- `S5_physical_params.m` says C_damp is 2 to 4 times C_out. It is 4.7 mF / 3.3 mF = 1.42 times.
- `Results/Journal_Final/scripts/run_stage7_sumo_resco.m` only re-plots stored JSON. It simulates nothing.
- `Report/ICTM_Tetris_Short_Paper/drawio/ictm_tetris_algorithm.drawio` lacks the 150 s starving rule, the platoon hold, the exit relay, the metering, the special mode and the police rule.

**Code that already exists in `sumo_matlab/` (use it; do not write it again)**
It was tested in Octave with SUMO 1.29. The direct MATLAB branch of `sumo_link.m` (`py.importlib`) has **not** been run yet; test it first.

| File | Purpose |
|---|---|
| `sumo_bridge.py`, `sumo_link.m` | Connection between SUMO and MATLAB (Python module) or Octave (pipes) |
| `sumo_run.m` | One run, signals decided every second |
| `ictm_general.m` | ICTM-Tetris for any junction (police not included) |
| `simple_controllers.m`, `webster_greens.m` | Webster, Actuated, MaxPressure |
| `test_general_controller.m` | Acceptance test C. Passed with zero differences for seeds 201 to 203 |
| `run_two_way_sitra.m`, `sitra_two_way_demand.csv`, `sitra_demand.m` | Two-way SITRA Junction, assumed demand |
| `run_resco.m` | RESCO maps |
| `summarise.py` | Tables and figures from the run files |

Results of 800 runs are in `Results/Two_Way_SUMO_RESCO/octave/` (read its README first). Repeat them in MATLAB and compare. The random arrivals and SUMO are the same, so the delays must agree within 0.1 s.
The draw.io files of Stage 8 exist in `Report/Clarity_and_Verification/drawio/`. Check them against the code and correct them if needed.
Two points to settle:
1. "Planned greens" (`ICTMcity`) beat the normal setting in most cases. Choose between them on seeds 101 to 105 only, then test the choice on new seeds 211 to 220.
2. For RESCO report medians and every run, because single runs gridlock.

Still to be built by Antigravity: the one-way test B, SOTL and sensor or lamp faults for the two-way model, the MATLAB queue model and Simscape model of the two-way junction, the corridor and city runs, Stage 6 and Stage 7.

## Output folder
Put everything in `Results/Two_Way_SUMO_RESCO/` with `figures/` (300 dpi PNG and `.fig`), `data/` (one CSV per figure), `models/`, `results_summary.json` and `run_log.md`. The log gives script, start, end, versions and pass or fail for each stage.
New MATLAB code also goes in `sumo_matlab/`. Documents and draw.io files go in `Report/Clarity_and_Verification/`.

## Stage 0: check the present state
1. Run `baselines/test_ictm_tetris` and `baselines/test_bl_integration`. Both must pass.
2. Run `verify_equations(201, 'equation_check_matlab.csv')`. All rows must show 0 in `larger_than_1e-9`. Run it for seeds 202 and 203 too, in parallel.
3. If a check fails, stop and report.

## Stage 1: connect MATLAB to SUMO
1. Use a Python version that this MATLAB release supports. Install `eclipse-sumo==1.29.0.1`, `traci==1.29.0`, `sumolib==1.29.0`. The checked runs used SUMO 1.29.
2. Call SUMO through MATLAB's Python interface (`pyenv`, `py.traci`). Do not start with TraCI4Matlab: its GitHub page states support only up to TraCI version 15.
3. Use `sumo_matlab/sumo_bridge.py` (`start`, `step`, `finish`). Keep the rule: exchange all lanes in **one call per second**; one call per vehicle is too slow. `step` receives the signal states and returns, per movement: queue, new arrivals, departures and exit-lane fill.
4. The controllers must run in MATLAB code. Python only passes data.
5. Queue counting must be consistent: new queue = old queue + arrivals - departures, every second. Test this.

**Acceptance test A, bridge:** run RESCO `cologne1` with the map's own fixed program, seeds 1 to 5. The mean must be 69.8 s (stored in `Results/BlockTetris/resco/results.json`). If it differs by more than 0.1 s, find out why before going on.

**Acceptance test B, one-way SITRA:** rebuild the junction of `blocktetris/micro_live.py` and run all eight MATLAB controllers on tests 1 to 8 and 11 to 14, seeds 201 to 210. Expected means: ICTM-Tetris 28.4, SITRA-MPC 33.1, MaxPressure 33.5, Actuated 36.0, SOTL 36.4, Webster 39.7, CycleMP 40.5, CapBP 47.3 s. Report any difference above 0.5 s. Do not adjust anything to match.

## Stage 2: general ICTM-Tetris for any junction
The final controller works only for three roads with one exit. `sumo_matlab/ictm_general.m` has the same rules for any number of movements, phases and exits.
- Input: movements, a phase table (which movements are green in each phase), a conflict table, and the exit of each movement.
- Same rules and same numbers: queue estimate, learned arrival and discharge rates, score, 10 s minimum, 50 s maximum, extension to 75 s, 120 s late rule, 150 s starving rule, exit relay, metering, emergency rotation, platoon hold.
- Phase score = sum of the scores of its green movements. Use the exit fill of each movement's own exit.
- Replace "one green at most" by "no two conflicting movements are green together". Check this every second.
- Police off by default. Report runs with police separately.

**Acceptance test C:** with three roads, one exit and one road per phase, the general controller must give the same decision every second as `bl_ctrl_ictm_tetris.m` (police off in both), in all 14 tests, seed 201. Required: zero differences.

Webster, Actuated and MaxPressure exist in `simple_controllers.m`. Add SOTL in the same way. State in the log which other baselines cannot be generalised and why.

## Stage 3: two-way SITRA Junction
**Layout:** four arms (south-west, north-east, north, south). Each arm has traffic in and out, and left, straight and right movements: 12 movements and 4 exits. India drives on the left. Take lanes from OSM. The flyover carries traffic that does not reach the signal; leave it out and say so.

**Phases (compare both plans):**
- Plan A, one arm at a time: SW, NE, N, S.
- Plan B, opposite arms together: (1) SW and NE straight and left; (2) SW and NE right; (3) N and S straight and left; (4) N and S right.
- Use 3 s amber and 2 s all-red. Check every phase against the conflict table by program.

**Limits:** do not reuse 0.65, 0.35 and 0.25. Calculate the discharge of each approach from its lane count or width, by a method from an opened source (Stage 6). Show the present assumed values beside the calculated ones. State the PCU-to-vehicle conversion used.

**Demand:** no turning count is available, so demand and turning shares are assumed. Use low, medium, high and one-sided demand, and repeat with turning shares changed by 25% up and down. Make them easy to replace: one file, `sitra_two_way_demand.csv`, with columns arm, movement, veh_per_hour, source, label. Also write a one-page count sheet the students can use at the junction (15-minute slots, vehicle type, movement).

**Run it two ways, with the same arrivals and controllers:**
1. MATLAB queue model.
2. Live SUMO, driven from MATLAB.

Repeat the tests that make sense for two-way traffic: normal, surge, blocked exit, frozen camera, noisy camera, lamp fault, platoon. Report mean delay, longest wait, queue and throughput, with the spread over seeds 201 to 210. Show where ICTM-Tetris does not win.

**Simscape:** build `models/SITRA_Two_Way_S5.slx` with a new build script based on `build_SITRA_S5_Physical.m`.
- One 1 F capacitor per movement queue and one per exit. Arrivals and departures are current sources (1 V = 1 vehicle, 1 A = 1 vehicle per second).
- The interlock uses the conflict table.
- Replay the same signals as the MATLAB model. Report the largest voltage difference.

## Stage 4: SUMO corridor and city from MATLAB
1. Build the networks with `python -m blocktetris.sumo_net`, from `data/osm/coimbatore_peelamedu.json` and `coimbatore_city.json`. Take demand and events from `blocktetris/sumo_experiments.py`.
2. Drive all signals from MATLAB with the Stage 2 controllers. Start with one normal run of the corridor and measure its run time before planning the rest.
3. Compare with the stored corridor and city results. Those used version 13 written in Python, so differences are expected. List both side by side; do not replace the old values.
4. If the city is too slow, run the seeds that finish and state how many.

## Stage 5: RESCO from MATLAB
1. Clone `https://github.com/Pi-Star-Lab/RESCO` outside the repository.
2. Use the same maps, time windows, SUMO flags and delay measure as `blocktetris/resco_benchmark.py` (time loss plus departure delay, unfinished vehicles included, no teleporting). Seeds 1 to 5.
3. Run the fixed program, SUMO actuated, MaxPressure and general ICTM-Tetris. No tuning.
4. Stored Python results in seconds, for comparison only:

| Map | Fixed | Actuated | MaxPressure | ICTM-Tetris v13 |
|---|---|---|---|---|
| cologne1 | 69.8 | 30.2 | 29.2 | 32.3 |
| cologne3 | 36.8 | 35.3 | 33.8 | 25.9 |
| cologne8 | 48.8 | 42.5 | 25.8 | 25.8 |
| ingolstadt1 | 29.5 | 18.7 | 16.7 | 15.2 |
| ingolstadt7 | 82.9 | 33.3 | 53.3 | 54.2 |
| ingolstadt21 | 152.8 | 95.9 | 238.7 | 111.2 |
| grid4x4 | 91.4 | 69.0 | 57.1 | 24.8 |
| arterial4x4 | 1470.6 | 780.4 | 882.1 | 706.9 |

5. The fixed and actuated columns must match closely, because SUMO runs them itself. Report wins, ties and losses honestly.

## Stage 6: power electronics and references
1. Build two Simscape variants of the power path: `models/Power_Path_DC48.slx` (48 V DC supply, buck to 24 V, three lamp switches) and the present AC version. Same lamp sequence. Compare bus voltage, lamp current, coil ripple and start-up. Expected bus mean: about 24.0 V in both. Make the DC version the main circuit and keep the AC version as an option.
2. Verify Eq. (7) (duty) and Eq. (8) (gate logic) from logged Simscape signals. Test all 8 gate combinations, over-current and under-voltage.
3. Write a table with one row per element: name, value, what it does, why it is needed, what happens without it, sizing formula, calculated result, value used, source. Cover: transformer, its R and L, D1 to D4, C_dc, ESR, bleed resistor, buck switch, freewheel diode, L_buck, C_out, R_damp, C_damp, minimum load, PI controller, PWM, lamp switches, gate resistors, current sensors, over-current trip, under-voltage trip, interlock, lamp load.
4. Check these by calculation and by simulation: DC link = 36 x sqrt(2) minus two diode drops; duty = 24 / V_dc; coil ripple = (V_dc - V_bus) x D / (L x f) (ngspice gave about 0.6 A); sqrt(L / C_out) against R_damp; DC-link ripple against load current.
5. All Layer B values are placeholders, not chosen parts. Say so. The 1 F capacitors in Layer A are a traffic analogy, not parts to buy.
6. Open and check these sources. The notes come from search results only and are **not yet verified**:

| Topic | Link | What to find |
|---|---|---|
| Saturation flow, IRC SP 41 | https://law.resource.org/pub/in/bis/irc/irc.gov.in.sp.041.1994.pdf | S = 525 x width, and its width range |
| Same, lecture notes | https://archive.nptel.ac.in/content/storage2/courses/105104098/TransportationII/lecture8/text/node8.html | table for narrow roads |
| Saturation flow, Indo-HCM 2017 | https://www.wctrs-society.com/wp-content/uploads/abstracts/mumbai/WCTR2019_Mumbai_263.pdf | 630; 1140 - 60w; 500 PCU/h per metre |
| Criticism of 525 x width | https://www.ijert.org/saturation-flow-rate-measurement-on-a-four-arm-signalized-intersection-of-ahmedabad-city | measured values |
| Coimbatore Mobility Plan | https://www.scribd.com/document/772087865/Coimbatore-CMP-Final-Report-R1 | row "Avinashi Road (SITRA)", 43,423 counted; find the unit and period |
| Count at Peelamedu | https://environmentclearance.nic.in/writereaddata/Form-2FB/Infra/22102019Z54T8C8STRAFFICCONGESTIONSTUDY.pdf | 3419 PCU/h peak; find direction and date |
| Traffic signal standard, IS 7537 draft | https://services.bis.gov.in/tmp/PDDETD37726044_16122024_0.pdf | supply voltage, LED and conflict clauses |
| RESCO | https://github.com/Pi-Star-Lab/RESCO | Ault and Sharon, NeurIPS 2021 |

Use the converter textbook already in the paper's reference list for the buck and filter formulas, with page numbers.

## Stage 7: verification document
Write `Report/Clarity_and_Verification/Clarity_and_Verification.docx` (10 to 15 pages, large readable figures, no filler) with:
1. **SITRA:** one-way model against the real junction, with a map. What changed and what the result now shows.
2. **SUMO and RESCO:** how MATLAB drives them, acceptance tests A, B and C, and results.
3. **Power electronics:** the element table, the DC-source answer, the vehicle limits and their sources.
4. **Formulas:** one row for each of Eq. (1) to (16): the formula as written, the meaning of each symbol, the file and line where it is used, the check, the largest difference, pass or fail. Add the new two-way formulas.
5. **Block diagrams:** check every block and arrow of `Report/ICTM_Tetris_Short_Paper/drawio/framework.drawio`, the algorithm flowchart and the circuit figures against the code. Known points: the framework PNG (drawn by `tools/make_flowcharts.py`, lines 194 and 211) says "Two-way single-vehicle traffic" for the whole SUMO test bed. That is right for the corridor and the city, but not for the old SITRA model. `framework.drawio` has no such label, so the PNG and the editable file differ. The PNG also says "same controller & baselines", but the corridor, city and RESCO runs used version 13 and other baselines.
6. **Logic:** test each controller rule with a small case that triggers only that rule: minimum green, maximum green, extension, late, starving, relay, metering, emergency, frozen camera, no flow, lamp fault, police, conflict interlock.
7. **Limits:** what is assumed, what failed, what needs a site count.

## Stage 8: draw.io algorithm files
Make editable `.drawio` files plus PNG exports in `Report/Clarity_and_Verification/drawio/`:
1. `ictm_tetris_full.drawio`: the complete final algorithm, in the order of `bl_ctrl_ictm_tetris.m`, with every rule and its number.
2. `two_way_phase_logic.drawio`: movements, conflict table, phase choice, amber, all-red.
3. `matlab_sumo_loop.drawio`: MATLAB, bridge, SUMO or RESCO, one second of the loop.
4. `power_path_dc.drawio`: DC source, buck, bus, lamp switches, sensing, protection, interlock.

Use standard shapes: rounded for start and end, diamond for a decision, parallelogram for input and output. Label both exits of every diamond. No crossing arrows and no overlapping text. Open each PNG and look at it before saving.

## Finish
1. Write `results_summary.json` and complete `run_log.md`.
2. Commit in small steps on `ccr-27f50ecb-k5rs69` and push. Pull first. Never force-push.
3. Do not edit the journal paper yet. List in the log which sentences, figures and numbers of the paper would change.
4. End with a short report: each stage with pass, fail or not done; the main numbers; where ICTM-Tetris lost; what is still assumed; which references were verified.
