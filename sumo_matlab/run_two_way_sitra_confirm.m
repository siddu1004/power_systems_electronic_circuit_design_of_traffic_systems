function run_two_way_sitra_confirm()
%RUN_TWO_WAY_SITRA_CONFIRM  Two-way SITRA Junction in SUMO via sumo_bridge.py +
%   sumo_run.m + ictm_general.m + simple_controllers.m (including SOTL).
%   All 6 cases, both plans (A & B), seeds 211..220, 6 controllers = 720 runs.
%   No controller setting is tuned.

root = fileparts(fileparts(mfilename('fullpath')));
addpath(root); addpath(fullfile(root, 'sumo_matlab'));
outData = fullfile(root, 'Results', 'Two_Way_SUMO_RESCO', 'data');
outFigs = fullfile(root, 'Results', 'Two_Way_SUMO_RESCO', 'figures');
if ~exist(outData, 'dir'), mkdir(outData); end
if ~exist(outFigs, 'dir'), mkdir(outFigs); end

C = {
    'low',         0.6,  0.00, 0
    'medium',      0.8,  0.00, 0
    'high',        1.0,  0.00, 0
    'more_turns',  0.8,  0.25, 0
    'fewer_turns', 0.8, -0.25, 0
    'surge_SW',    0.8,  0.00, 1
};
plans = {'A', 'B'};
seeds = 211:220;
ctrls = {'Webster','Actuated','MaxPressure','SOTL','ICTM','ICTMcity'};

jobs = {};
for ci = 1:size(C, 1)
    for pi = 1:numel(plans)
        for sd = seeds
            for ki = 1:numel(ctrls)
                jobs(end+1, :) = {ci, plans{pi}, sd, ctrls{ki}}; %#ok<AGROW>
            end
        end
    end
end
nJ = size(jobs, 1);
delays = NaN(nJ, 1); waits = NaN(nJ, 1); vehs = NaN(nJ, 1);
fins = NaN(nJ, 1); bals = NaN(nJ, 1); confs = NaN(nJ, 1); walls = NaN(nJ, 1);

if isempty(gcp('nocreate'))
    parpool('Processes', min(6, feature('numcores')));
end
here = fileparts(mfilename('fullpath'));
fprintf('Running %d two-way SITRA jobs (6 cases x 2 plans x 10 seeds x 6 ctrls)...\n', nJ);
tAll = tic;
parfor j = 1:nJ
    addpath(here);
    ci = jobs{j, 1}; pl = jobs{j, 2}; sd = jobs{j, 3}; ck = jobs{j, 4};
    dem = sitra_demand(C{ci,2}, C{ci,3});
    cfg = struct('map', 'sitra2', 'plan', pl, 'seed', sd, 'horizon', 1800, ...
        'demand', dem, 'green', webster_greens(dem, pl));
    if C{ci, 4}, cfg.surge = {'SW', 300, 700, 2}; end
    t0 = tic;
    M = sumo_run(cfg, ck);
    walls(j) = toc(t0);
    delays(j) = M.delay; waits(j) = M.longest_wait;
    vehs(j) = M.vehicles; fins(j) = M.finished;
    bals(j) = M.balance; confs(j) = M.conflicts;
end
fprintf('Finished %d jobs in %.1f s. Max balance err = %.3e, max conflicts = %d\n', ...
    nJ, toc(tAll), max(bals), max(confs));

% Save every single run
fidR = fopen(fullfile(outData, 'sitra_twoway_sumo_runs.csv'), 'w');
fprintf(fidR, 'case,plan,controller,seed,delay_s,longest_wait_s,vehicles,finished,queue_balance_error,conflicts,wall_s\n');
for j = 1:nJ
    fprintf(fidR, '%s,%s,%s,%d,%.3f,%.0f,%d,%d,%g,%d,%.2f\n', ...
        C{jobs{j,1},1}, jobs{j,2}, jobs{j,4}, jobs{j,3}, ...
        delays(j), waits(j), vehs(j), fins(j), bals(j), confs(j), walls(j));
end
fclose(fidR);

% Save summary per case x plan x controller
fidS = fopen(fullfile(outData, 'sitra_twoway_sumo.csv'), 'w');
fprintf(fidS, 'case,plan,controller,n,delay_mean_s,delay_sd_s,delay_median_s,longest_wait_mean_s,max_balance_err,conflicts,best_ctrl,ictm_wins,ictmcity_wins\n');
tabPlot = NaN(2, size(C,1), numel(ctrls));
for pi = 1:2
    pl = plans{pi};
    fprintf('=== Plan %s (seeds 211-220) ===\n', pl);
    for ci = 1:size(C, 1)
        cName = C{ci, 1};
        means = zeros(1, numel(ctrls));
        for ki = 1:numel(ctrls)
            ck = ctrls{ki};
            m = cellfun(@(x) x==ci, jobs(:,1)) & strcmp(jobs(:,2), pl) & strcmp(jobs(:,4), ck);
            means(ki) = mean(delays(m), 'omitnan');
            tabPlot(pi, ci, ki) = means(ki);
        end
        [~, bestI] = min(means);
        bestC = ctrls{bestI};
        line = sprintf('  %-12s:', cName);
        for ki = 1:numel(ctrls)
            ck = ctrls{ki};
            m = cellfun(@(x) x==ci, jobs(:,1)) & strcmp(jobs(:,2), pl) & strcmp(jobs(:,4), ck);
            v = delays(m); w = waits(m);
            fprintf(fidS, '%s,%s,%s,%d,%.3f,%.3f,%.3f,%.1f,%g,%d,%s,%d,%d\n', ...
                cName, pl, ck, sum(~isnan(v)), mean(v,'omitnan'), std(v,'omitnan'), ...
                median(v,'omitnan'), mean(w,'omitnan'), max(bals(m)), max(confs(m)), ...
                bestC, double(bestI == 5), double(bestI == 6));
            line = [line, sprintf('  %s=%.1f', ck, means(ki))]; %#ok<AGROW>
        end
        fprintf('%s  | best=%s\n', line, bestC);
    end
end
fclose(fidS);

% Light-theme 2-panel figure
f = figure('Visible', 'off', 'Color', 'w', 'Position', [100 100 1180 460]);
try theme(f, 'light'); catch, end
tiledlayout(1, 2, 'TileSpacing', 'compact', 'Padding', 'compact');
titles = {'(a) Plan A: one arm at a time (seeds 211-220)', '(b) Plan B: opposite arms together (seeds 211-220)'};
cLabels = strrep(C(:,1), '_', ' ');
for pi = 1:2
    nexttile;
    bar(1:size(C,1), squeeze(tabPlot(pi, :, :)));
    xticks(1:size(C,1)); xticklabels(cLabels); xtickangle(18);
    ylabel('Mean delay (s/veh)');
    title(titles{pi});
    grid on;
    if pi == 2, legend(ctrls, 'Location', 'northwest', 'NumColumns', 3); end
end
exportgraphics(f, fullfile(outFigs, 'sitra_twoway_sumo_delay.png'), 'Resolution', 300, 'BackgroundColor', 'white');
savefig(f, fullfile(outFigs, 'sitra_twoway_sumo_delay.fig'));
close(f);
end
