function run_sitra_twoway_planned_check()
%RUN_SITRA_TWO_WAY_PLANNED_CHECK
%   1) Verification check: MATLAB (py.importlib via sumo_link.m) vs Octave
%      stored runs on medium, Plan B, seed 201 (all 5 controllers).
%   2) Selection check: ICTM (junction setting) vs ICTMcity (planned greens)
%      on tuning seeds 101:105, then confirmation on unseen seeds 211:220,
%      for medium and high demand, Plan A and Plan B (plus MaxPressure).
%   Outputs:
%     Results/Two_Way_SUMO_RESCO/data/sitra_twoway_matlab_vs_octave.csv
%     Results/Two_Way_SUMO_RESCO/data/sitra_twoway_planned_check.csv
%     Results/Two_Way_SUMO_RESCO/figures/sitra_twoway_planned_check.{png,fig}

root = fileparts(fileparts(mfilename('fullpath')));
addpath(root); addpath(fullfile(root, 'sumo_matlab'));
venvPy = 'C:\Users\saisi\.antigravity-ide\external\sumo_venv\Scripts\python.exe';
outData = fullfile(root, 'Results', 'Two_Way_SUMO_RESCO', 'data');
outFigs = fullfile(root, 'Results', 'Two_Way_SUMO_RESCO', 'figures');
if ~exist(outData, 'dir'), mkdir(outData); end
if ~exist(outFigs, 'dir'), mkdir(outFigs); end

% Ensure OutOfProcess Python with SUMO 1.29 venv
pe = pyenv;
if strcmp(string(pe.Status), 'NotLoaded')
    pyenv('Version', venvPy, 'ExecutionMode', 'InProcess');
end

% --- Part 1: Verify MATLAB sumo_link matches Octave within 0.1 s ---
octPath = fullfile(root, 'Results', 'Two_Way_SUMO_RESCO', 'octave', 'two_way_sitra_runs.csv');
octT = readtable(octPath);
vCtrls = {'Webster', 'Actuated', 'MaxPressure', 'ICTM', 'ICTMcity'};
fid = fopen(fullfile(outData, 'sitra_twoway_matlab_vs_octave.csv'), 'w');
fprintf(fid, 'case,plan,controller,seed,matlab_delay_s,octave_delay_s,diff_s,queue_balance_err,conflicts,match_0p1s\n');
fprintf('=== MATLAB vs Octave check (medium, Plan B, seed 201) ===\n');
demMed = sitra_demand(0.8, 0);
grnMedB = webster_greens(demMed, 'B');
for ci = 1:numel(vCtrls)
    ck = vCtrls{ci};
    cfg = struct('map', 'sitra2', 'plan', 'B', 'seed', 201, 'horizon', 1800, ...
        'demand', demMed, 'green', grnMedB);
    M = sumo_run(cfg, ck);
    row = octT(strcmp(octT.x_case, 'medium') & strcmp(octT.plan, 'B') & ...
        strcmp(octT.controller, ck) & octT.seed == 201, :);
    if isempty(row)
        % Try column name 'case' (MATLAB normalizes reserved keyword)
        vn = octT.Properties.VariableNames{1};
        row = octT(strcmp(octT.(vn), 'medium') & strcmp(octT.plan, 'B') & ...
            strcmp(octT.controller, ck) & octT.seed == 201, :);
    end
    ov = row.delay_s(1);
    dv = M.delay - ov;
    ok = abs(dv) <= 0.1;
    fprintf('  %-12s: MATLAB=%7.3f s | Octave=%7.3f s | diff=%+6.3f s | match<=0.1=%d\n', ...
        ck, M.delay, ov, dv, ok);
    fprintf(fid, 'medium,B,%s,201,%.3f,%.3f,%.3f,%g,%d,%d\n', ...
        ck, M.delay, ov, dv, M.balance, M.conflicts, ok);
end
fclose(fid);

% --- Part 2: Tune selection (101:105) and confirm (211:220) ---
% Run in parallel (4 workers) using Claude's sumo_run (MATLAB py.importlib)
cases = {'medium', 0.8; 'high', 1.0};
plans = {'A', 'B'};
ctrls = {'MaxPressure', 'ICTM', 'ICTMcity'};
sets = {'tune', 101:105; 'confirm', 211:220};

jobs = {};
for si = 1:size(sets, 1)
    setName = sets{si, 1};
    sds = sets{si, 2};
    for ci = 1:size(cases, 1)
        cName = cases{ci, 1}; cScale = cases{ci, 2};
        for pi = 1:numel(plans)
            pl = plans{pi};
            for ki = 1:numel(ctrls)
                ck = ctrls{ki};
                for sd = sds
                    jobs(end+1, :) = {setName, cName, cScale, pl, ck, sd}; %#ok<AGROW>
                end
            end
        end
    end
end
nJobs = size(jobs, 1);
delays = NaN(nJobs, 1);
maxW   = NaN(nJobs, 1);
bals   = NaN(nJobs, 1);
confs  = NaN(nJobs, 1);
walls  = NaN(nJobs, 1);

if isempty(gcp('nocreate'))
    parpool('Processes', min(4, feature('numcores')));
end
fprintf('Running %d two-way SITRA planned-green jobs (101:105 tune, 211:220 confirm)...\n', nJobs);
tAll = tic;
parfor j = 1:nJobs
    cScale = jobs{j,3}; pl = jobs{j,4}; ck = jobs{j,5}; sd = jobs{j,6};
    [dJ, wJ, bJ, cfJ, tlJ] = run_one_sitra_claude(venvPy, root, cScale, pl, ck, sd);
    delays(j) = dJ; maxW(j) = wJ; bals(j) = bJ; confs(j) = cfJ; walls(j) = tlJ;
end
fprintf('Finished %d jobs in %.1f s.\n', nJobs, toc(tAll));

% Save every run
fid = fopen(fullfile(outData, 'sitra_twoway_planned_runs.csv'), 'w');
fprintf(fid, 'split,case,plan,controller,seed,delay_s,longest_wait_s,queue_balance_err,conflicts,wall_s\n');
for j = 1:nJobs
    fprintf(fid, '%s,%s,%s,%s,%d,%.3f,%.0f,%g,%d,%.2f\n', ...
        jobs{j,1}, jobs{j,2}, jobs{j,4}, jobs{j,5}, jobs{j,6}, ...
        delays(j), maxW(j), bals(j), confs(j), walls(j));
end
fclose(fid);

% Save summary
fid = fopen(fullfile(outData, 'sitra_twoway_planned_check.csv'), 'w');
fprintf(fid, 'split,case,plan,controller,n,mean_delay_s,sd_delay_s,median_delay_s,mean_longest_wait_s\n');
sumVals = zeros(2, 4, numel(ctrls));
labels = {'med_A','med_B','high_A','high_B'};
for si = 1:2
    sn = sets{si, 1};
    fprintf('--- %s ---\n', sn);
    idxCase = 0;
    for ci = 1:2
        cn = cases{ci, 1};
        for pi = 1:2
            pl = plans{pi};
            idxCase = idxCase + 1;
            line = sprintf('  %-7s Plan %s:', cn, pl);
            for ki = 1:numel(ctrls)
                ck = ctrls{ki};
                m = strcmp(jobs(:,1), sn) & strcmp(jobs(:,2), cn) & ...
                    strcmp(jobs(:,4), pl) & strcmp(jobs(:,5), ck);
                v = delays(m); w = maxW(m);
                mv = mean(v, 'omitnan'); sv = std(v, 'omitnan'); medv = median(v, 'omitnan');
                sumVals(si, idxCase, ki) = mv;
                fprintf(fid, '%s,%s,%s,%s,%d,%.3f,%.3f,%.3f,%.1f\n', ...
                    sn, cn, pl, ck, sum(~isnan(v)), mv, sv, medv, mean(w, 'omitnan'));
                line = [line, sprintf('  %s=%.2f(med %.2f)', ck, mv, medv)]; %#ok<AGROW>
            end
            fprintf('%s\n', line);
        end
    end
end
fclose(fid);

% Plot light-theme comparison figure
f = figure('Visible', 'off', 'Color', 'w', 'Position', [100 100 960 400]);
try theme(f, 'light'); catch, end
tiledlayout(1, 2, 'TileSpacing', 'compact', 'Padding', 'compact');
titles = {'(a) Tuning seeds (101-105)', '(b) Confirmation seeds (211-220)'};
for si = 1:2
    nexttile;
    bar(1:4, squeeze(sumVals(si, :, :)));
    xticks(1:4); xticklabels(labels);
    ylabel('Mean delay (s/veh)');
    title(titles{si});
    grid on;
    if si == 2, legend(ctrls, 'Location', 'northwest'); end
end
exportgraphics(f, fullfile(outFigs, 'sitra_twoway_planned_check.png'), 'Resolution', 300, 'BackgroundColor', 'white');
savefig(f, fullfile(outFigs, 'sitra_twoway_planned_check.fig'));
close(f);
end

function [dl, lw, bal, conf, wall] = run_one_sitra_claude(venvPy, root, cScale, pl, ck, sd)
addpath(root); addpath(fullfile(root, 'sumo_matlab'));
pe = pyenv;
if strcmp(string(pe.Status), 'NotLoaded')
    pyenv('Version', venvPy, 'ExecutionMode', 'InProcess');
end
dem = sitra_demand(cScale, 0);
grn = webster_greens(dem, pl);
cfg = struct('map', 'sitra2', 'plan', pl, 'seed', sd, 'horizon', 1800, ...
    'demand', dem, 'green', grn);
tic;
M = sumo_run(cfg, ck);
wall = toc;
dl = M.delay; lw = M.longest_wait; bal = M.balance; conf = M.conflicts;
end
