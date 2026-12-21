function run_ictm_tetris_all(runMode, showFigures)
%RUN_ICTM_TETRIS_ALL  Unified master runner for ICTM-Tetris & SITRA.
%
%   run_ictm_tetris_all()             % Mode 1 (All tracks), headless (showFigures=false)
%   run_ictm_tetris_all(1, true)      % Mode 1 (All tracks), show figures on screen
%   run_ictm_tetris_all(2)            % Mode 2: Track 1 (Parts B, C, D)
%   run_ictm_tetris_all(3)            % Mode 3: Track 2 (Simscape S5, S6/S7)
%   run_ictm_tetris_all(4)            % Mode 4: Track 3 (SITRA ref, 8-ctrl PE plots, baselines)
%
%   Uses setappdata(0, ...) for state so `clear` inside legacy sub-scripts
%   cannot break control flow (fixes the cleared `mode` bug in run_master_all.m).

if nargin < 1 || isempty(runMode),     runMode = 1; end
if nargin < 2 || isempty(showFigures), showFigures = false; end

rootDir = fileparts(mfilename('fullpath'));
if isempty(rootDir), rootDir = pwd; end
cd(rootDir);

setappdata(0, 'ICTM_ALL_MODE', runMode);
setappdata(0, 'ICTM_ALL_SHOW_FIGS', logical(showFigures));
setappdata(0, 'ICTM_ALL_ROOT', rootDir);
setappdata(0, 'ICTM_ALL_TIC', tic);

if ~showFigures
    set(groot, 'defaultFigureVisible', 'off');
else
    set(groot, 'defaultFigureVisible', 'on');
end
try set(groot, 'defaultFigureTheme', 'light'); catch; end

addpath(rootDir);
addpath(fullfile(rootDir, 'S6_S7_parasitics'));
addpath(fullfile(rootDir, 'baselines'));

fprintf('======================================================================\n');
fprintf('        ICTM-TETRIS & SITRA UNIFIED MASTER SIMULATION RUNNER          \n');
fprintf('  Mode = %d | showFigures = %d\n', runMode, logical(showFigures));
fprintf('======================================================================\n\n');

%% TRACK 1: MATHEMATICAL EQUIVALENT & CONTROLLER VALIDATION
if ismember(getappdata(0, 'ICTM_ALL_MODE'), [1, 2])
    fprintf('\n>>> TRACK 1: MATHEMATICAL EQUIVALENT & CONTROLLER VALIDATION\n');
    run(fullfile(getappdata(0, 'ICTM_ALL_ROOT'), 'run_part_b.m'));
    restoreEnv();
    run(fullfile(getappdata(0, 'ICTM_ALL_ROOT'), 'run_part_c.m'));
    restoreEnv();
    run(fullfile(getappdata(0, 'ICTM_ALL_ROOT'), 'run_part_d_integrated.m'));
    restoreEnv();
end

%% TRACK 2: PURE PHYSICAL SIMSCAPE CIRCUIT & PARASITICS/THERMAL
if ismember(getappdata(0, 'ICTM_ALL_MODE'), [1, 3])
    fprintf('\n>>> TRACK 2: PHYSICAL SIMSCAPE CIRCUIT & PARASITICS/THERMAL\n');
    run(fullfile(getappdata(0, 'ICTM_ALL_ROOT'), 'test_SITRA_S5_Physical.m'));
    restoreEnv();
    cd(fullfile(getappdata(0, 'ICTM_ALL_ROOT'), 'S6_S7_parasitics'));
    run(fullfile(getappdata(0, 'ICTM_ALL_ROOT'), 'S6_S7_parasitics', 'run_all_S6_S7.m'));
    restoreEnv();
end

%% TRACK 3: REFERENCE SIMULATION, 8-CTRL PE PLOTS & BASELINES
if ismember(getappdata(0, 'ICTM_ALL_MODE'), [1, 4])
    fprintf('\n>>> TRACK 3: REFERENCE SIMULATION, 8-CTRL PE PLOTS & BASELINES\n');
    run(fullfile(getappdata(0, 'ICTM_ALL_ROOT'), 'run_SITRA_Master_Simulation.m'));
    restoreEnv();
    run(fullfile(getappdata(0, 'ICTM_ALL_ROOT'), 'run_power_electronics_8ctrl_plots.m'));
    restoreEnv();

    rDir = getappdata(0, 'ICTM_ALL_ROOT');
    mVal = getappdata(0, 'ICTM_ALL_MODE');
    sf   = getappdata(0, 'ICTM_ALL_SHOW_FIGS');
    blCsv = fullfile(rDir, 'Results', 'baselines', 'baseline_comparison.csv');
    if mVal == 4 || ~isfile(blCsv)
        cd(fullfile(rDir, 'baselines'));
        run_baseline_comparison(sf);
        restoreEnv();
    else
        fprintf('\n[Verified] Existing 8-controller baseline CSV present: %s\n', blCsv);
    end
end

if ~getappdata(0, 'ICTM_ALL_SHOW_FIGS')
    close all;
end

elapsed = toc(getappdata(0, 'ICTM_ALL_TIC'));
fprintf('\n======================================================================\n');
fprintf('  ICTM-TETRIS UNIFIED MASTER SUITE PASSED IN %.2f SECONDS\n', elapsed);
fprintf('======================================================================\n');
end

function restoreEnv()
r = getappdata(0, 'ICTM_ALL_ROOT');
cd(r);
addpath(r);
addpath(fullfile(r, 'S6_S7_parasitics'));
addpath(fullfile(r, 'baselines'));
try set(groot, 'defaultFigureTheme', 'light'); catch; end
if ~getappdata(0, 'ICTM_ALL_SHOW_FIGS')
    set(groot, 'defaultFigureVisible', 'off');
    close all;
end
end
