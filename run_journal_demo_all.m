%% run_journal_demo_all.m
% =========================================================================
% PROJECT SITRA & ICTM-TETRIS v14: COMPLETE IDE DEMO & JOURNAL RUNNER
% Team 22 | Amrita School of Engineering, Coimbatore
%
% Runs the ENTIRE MATLAB / Simulink / Simscape engineering pipeline in order,
% displaying every figure in crisp light theme with full titles, axis labels,
% units, and legends, and printing a structured narrative for each stage:
%   - WHAT IT TESTS
%   - ENGINEERING SIGNIFICANCE
%   - HOW IT TIES TO THE FINAL RESULTS
%
% Designed for one-click execution in MATLAB / Antigravity IDE.
% Set `showFigures = false` before calling if running headless batch checks.
% =========================================================================

if ~exist('showFigures', 'var')
    showFigures = true;
end
setappdata(0, 'SITRA_DEMO_SHOW_FIGS', logical(showFigures));
setappdata(0, 'SITRA_DEMO_START_TIC', tic);

clc;
close all;
bdclose all;
try set(groot, 'defaultFigureTheme', 'light'); catch; end

rootDir = fileparts(mfilename('fullpath'));
if isempty(rootDir), rootDir = pwd; end
cd(rootDir);
addpath(rootDir);
addpath(fullfile(rootDir, 'baselines'));
addpath(fullfile(rootDir, 'S6_S7_parasitics'));
setappdata(0, 'SITRA_DEMO_ROOT', rootDir);

fprintf('==========================================================================\n');
fprintf('  PROJECT SITRA & ICTM-TETRIS v14: COMPLETE STEP-BY-STEP IDE DEMO RUNNER  \n');
fprintf('==========================================================================\n\n');

%% STAGE 1: FROZEN PART 8 MPC & PART 9 DISCRETE SWITCHING EQUIVALENCE
printStageBanner(1, 'Frozen Part 8 MPC & Part 9 Discrete Switching Equivalence', ...
    'Runs the frozen 63 s cyclic MPC baseline on T6 surge and converts phases to binary MOSFET gates.', ...
    'Establishes the exact mathematical baseline (15.21 veh peak, 121 s recovery) and proves 0.00 veh switching error.', ...
    'All subsequent controllers and Simscape circuits are benchmarked against this frozen Part 8 reference.', ...
    'Results/figures/01..14_*.png');
run(fullfile(getappdata(0,'SITRA_DEMO_ROOT'), 'run_SITRA_Master_Simulation.m'));
restoreDemoEnv();

%% STAGE 2: ELECTRICAL CONSERVATION (PART B) & 5 us DEAD-TIME INTERLOCK (PART C)
printStageBanner(2, 'Part B Electrical Conservation & Part C 5 us Dead-Time Interlock', ...
    'Verifies KCL current balance (1 V = 1 veh, 1 A = 1 veh/s) and 5.0 us break-before-make blanking.', ...
    'Guarantees zero simultaneous green conduction (0 shoot-through overlaps) at microsecond hardware resolution.', ...
    'Provides the hardware safety interlock required before driving physical MOSFET signal-head channels.', ...
    'Results/PartC_Deadtime_Validation/PartC_Results.mat');
run(fullfile(getappdata(0,'SITRA_DEMO_ROOT'), 'run_part_b.m'));
restoreDemoEnv();
run(fullfile(getappdata(0,'SITRA_DEMO_ROOT'), 'run_part_c.m'));
restoreDemoEnv();

%% STAGE 3: ICTM-TETRIS v14 CORE PARITY & 14-SCENARIO BENCHMARK (T1-T14)
printStageBanner(3, 'ICTM-Tetris v14 Core Parity & 14-Scenario Benchmark (T1-T14)', ...
    'Checks MATLAB ICTMCore vs. Python parity and benchmarks 5 controllers across 14 scenarios x 5 seeds.', ...
    'Proves 0.0000% cross-language parity and shows ICTMTetris v14 winning 14/14 scenarios (27.66 s mean delay).', ...
    'Resolves the Actuated noise collapse (T13: 19.10 s vs 27.01 s) while beating SITRA MPC (43.11 s) and MaxPressure (43.96 s).', ...
    'Results/baselines/fig1..fig8.png & baseline_comparison.csv');
test_ictm_tetris;
run_baseline_comparison(getappdata(0, 'SITRA_DEMO_SHOW_FIGS'));
restoreDemoEnv();

%% STAGE 4: SYNCHRONIZED DUAL-DOMAIN WAVEFORM ATLAS (T6 SURGE & T9 INCIDENT)
printStageBanner(4, 'Synchronized Dual-Domain Waveform Atlas (T6 & T9)', ...
    'Plots 4-panel MOSFET gates, capacitor voltages, branch currents, and KCL observer tracking for all 5 controllers.', ...
    'Visually connects traffic phase switching to capacitor charge/discharge transients under surge and incident faults.', ...
    'Demonstrates how ICTMTetris v14 caps T6 voltage at 9.93 V and adapts online to T9 capacity drops.', ...
    'Results/dual_domain/{SITRA,Webster,Actuated,MaxPressure,ICTMTetris}_{T6,T9}.png');
plot_dual_domain();
restoreDemoEnv();

%% STAGE 5: SIMULINK 5-CONTROLLER INTEGRATED VALIDATION (PART D)
printStageBanner(5, 'Simulink 5-Controller Integrated Validation (SITRA_S2_test_ControllerCompare.slx)', ...
    'Executes all 5 controllers (including ICTMTetris_T6.mat on selector port 5) inside the 9-stage Simulink loop.', ...
    'Confirms 0.000e+00 V voltage error, <= 1.50e-15 A current error, and 0 gate violations across 601 samples.', ...
    'ICTMTetris achieves the lowest Simulink integrated average queue (4.8329 veh) and peak queue (10.35 veh).', ...
    'Results/PartD_Integrated_Validation/PartD_Summary.csv');
run(fullfile(getappdata(0,'SITRA_DEMO_ROOT'), 'run_part_d_integrated.m'));
restoreDemoEnv();

%% STAGE 6: PURE SIMSCAPE PHYSICAL CIRCUIT (S5) & 40-RUN CLEARANCE BENCHMARK
printStageBanner(6, 'Pure Simscape Physical Circuit (SITRA_S5_Physical.slx) & 40-Run Clearance', ...
    'Audits 0 code blocks in Simscape, verifies 230V AC -> 24V Buck Power Path, and runs 5 controllers x 8 scenarios.', ...
    'Proves pure electrical foundation components track discrete queues within 1.30-8.20 uV (< 1 mV gate).', ...
    'ICTMTetris v14 is the only controller to clear Step demand on the physical circuit (220 s) with 0.0 s discrepancy.', ...
    'Results/S5_physical/fig_clearance_physical.png & controller_clearance_physical.csv');
run(fullfile(getappdata(0,'SITRA_DEMO_ROOT'), 'test_SITRA_S5_Physical.m'));
restoreDemoEnv();
run(fullfile(getappdata(0,'SITRA_DEMO_ROOT'), 'run_controllers_on_S5_physical.m'));
restoreDemoEnv();

%% STAGE 7: POWER-ELECTRONICS ENERGY (PE1-PE7) & STAGE S6/S7 PARASITICS/THERMAL
printStageBanner(7, 'Power-Electronics Energy (PE1-PE7) & Stage S6/S7 Parasitics/Thermal', ...
    'Evaluates capacitive stored energy (0.5*C*V^2), I^2*Ron losses, S6 ESR compensation, and S7 MOSFET Tj.', ...
    'Proves ICTMTetris cuts peak electrostatic energy to 24.62 J (10.3x below Webster) with 4.44e-13 mV ESR error.', ...
    'Confirms MOSFET junction temperature stays at 40.90 C (109.1 C margin below the 150 C hardware limit).', ...
    'Results/power_electronics/PE1..PE7.png & Results/S6_S7/*.png');
run(fullfile(getappdata(0,'SITRA_DEMO_ROOT'), 'run_power_electronics_5ctrl_plots.m'));
restoreDemoEnv();
run(fullfile(getappdata(0,'SITRA_DEMO_ROOT'), 'run_ictm_tetris_electrical_suite.m'));
restoreDemoEnv();
cd(fullfile(getappdata(0,'SITRA_DEMO_ROOT'), 'S6_S7_parasitics'));
run(fullfile(getappdata(0,'SITRA_DEMO_ROOT'), 'S6_S7_parasitics', 'run_all_S6_S7.m'));
restoreDemoEnv();

%% STAGE 8: FULL ICTM-TETRIS MATLAB/SIMSCAPE SUITE & FINAL SUMMARY
printStageBanner(8, 'Full ICTM-Tetris MATLAB/Simscape Master Summary', ...
    'Measures 600-step tic/toc execution runtime and compiles final Power Path + Simscape tracking tables.', ...
    'Verifies real-time CPU margin (> 40,000x faster than 1 s step) and 23.99 V bus regulation.', ...
    'Ties every subsystem together into the verified results reported in the 207-page Complete Report.', ...
    'Results/ICTM_MATLAB/matlab_runtime_and_power.csv & fig_10_*.png');
run(fullfile(getappdata(0,'SITRA_DEMO_ROOT'), 'run_ictm_tetris_full_matlab_suite.m'));
restoreDemoEnv();

if ~getappdata(0, 'SITRA_DEMO_SHOW_FIGS')
    close all;
end

elapsed = toc(getappdata(0, 'SITRA_DEMO_START_TIC'));
fprintf('\n==========================================================================\n');
fprintf('  ALL 8 STAGES COMPLETE IN %.2f SECONDS — WORKSPACE IS JOURNAL & DEMO READY\n', elapsed);
fprintf('==========================================================================\n');

function restoreDemoEnv()
r = getappdata(0, 'SITRA_DEMO_ROOT');
cd(r);
addpath(r);
addpath(fullfile(r, 'baselines'));
addpath(fullfile(r, 'S6_S7_parasitics'));
try set(groot, 'defaultFigureTheme', 'light'); catch; end
if ~getappdata(0, 'SITRA_DEMO_SHOW_FIGS')
    close all;
end
drawnow;
end
aza
function printStageBanner(num, titleStr, testsStr, sigStr, tiesStr, outStr)
fprintf('\n==========================================================================\n');
fprintf('  [STAGE %d/8] %s\n', num, upper(titleStr));
fprintf('--------------------------------------------------------------------------\n');
fprintf('  WHAT IT TESTS : %s\n', testsStr);
fprintf('  SIGNIFICANCE  : %s\n', sigStr);
fprintf('  FINAL TIE-IN  : %s\n', tiesStr);
fprintf('  OUTPUTS/FIGS  : %s\n', outStr);
fprintf('==========================================================================\n');
end
