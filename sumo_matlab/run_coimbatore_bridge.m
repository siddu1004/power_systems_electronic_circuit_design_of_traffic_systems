function run_coimbatore_bridge()
%RUN_COIMBATORE_BRIDGE  Runs Peelamedu corridor (scale 0.07, seeds 11..13) and
%   Coimbatore 333-signal city (scale 0.03, seed 11) through the unified
%   sumo_bridge.py + sumo_run.m + ictm_general.m pipeline.
%   No 300 s timeout cap.

root = fileparts(fileparts(mfilename('fullpath')));
addpath(root); addpath(fullfile(root, 'sumo_matlab'));
outData = fullfile(root, 'Results', 'Two_Way_SUMO_RESCO', 'data');
outFigs = fullfile(root, 'Results', 'Two_Way_SUMO_RESCO', 'figures');
if ~exist(outData, 'dir'), mkdir(outData); end
if ~exist(outFigs, 'dir'), mkdir(outFigs); end

ctrls = {'Fixed','SumoActuated','MaxPressure','ICTM','ICTMcity'};
csvPath = fullfile(outData, 'sumo_corridor_city_matlab.csv');
fid = fopen(csvPath, 'w');
fprintf(fid, 'network,controller,seed,delay_s,longest_wait_s,vehicles,finished,served,teleports,queue_balance_error,conflicts,wall_s\n');
fclose(fid);

if isempty(gcp('nocreate'))
    parpool('Processes', min(5, feature('numcores')));
end
here = fileparts(mfilename('fullpath'));

% Run peelamedu (15 jobs) first, then city (5 jobs) — flushing after each batch
batches = {
    'peelamedu', 0.07, 11:13
    'city',      0.03, 11:13
};
allRows = {};
for bi = 1:size(batches, 1)
    nt = batches{bi, 1}; sc = batches{bi, 2}; sds = batches{bi, 3};
    jobs = {};
    for sd = sds
        for ki = 1:numel(ctrls)
            jobs(end+1, :) = {nt, sc, sd, ctrls{ki}}; %#ok<AGROW>
        end
    end
    nJ = size(jobs, 1);
    res = cell(nJ, 1); walls = zeros(nJ, 1);
    fprintf('=== Launching %s (%d jobs, no 300s limit)... ===\n', nt, nJ);
    tBatch = tic;
    dNet = fullfile(root, 'sumo', nt);
    parfor j = 1:nJ
        addpath(here);
        t0 = tic;
        cfg = struct('map', jobs{j,1}, 'seed', jobs{j,3}, 'horizon', 5400, ...
            'scale', jobs{j,2}, 'dir', dNet);
        res{j} = sumo_run(cfg, jobs{j,4});
        walls(j) = toc(t0);
    end
    fprintf('=== Finished %s (%d jobs) in %.1f s ===\n', nt, nJ, toc(tBatch));
    fid = fopen(csvPath, 'a');
    for j = 1:nJ
        M = res{j};
        srv = M.finished / max(M.vehicles, 1);
        fprintf(fid, '%s,%s,%d,%.3f,%.0f,%d,%d,%.4f,%d,%g,%d,%.1f\n', ...
            jobs{j,1}, jobs{j,4}, jobs{j,3}, M.delay, M.longest_wait, ...
            M.vehicles, M.finished, srv, M.teleports, M.balance, M.conflicts, walls(j));
        fprintf('  %-10s | %-12s | s%d | delay=%6.1f s | served=%.3f | tel=%3d | bal=%g | conf=%d | wall=%.1f s\n', ...
            jobs{j,1}, jobs{j,4}, jobs{j,3}, M.delay, srv, M.teleports, M.balance, M.conflicts, walls(j));
        allRows(end+1, :) = {jobs{j,1}, jobs{j,4}, jobs{j,3}, M.delay, M.longest_wait, ...
            M.vehicles, M.finished, srv, M.teleports, M.balance, M.conflicts, walls(j)}; %#ok<AGROW>
    end
    fclose(fid);
end

% Save summary CSV alongside stored Python v13 means (Results/BlockTetris/)
v13 = containers.Map( ...
    {'peelamedu|Fixed','peelamedu|SumoActuated','peelamedu|MaxPressure','peelamedu|ICTM','peelamedu|ICTMcity', ...
     'city|Fixed','city|SumoActuated','city|MaxPressure','city|ICTM','city|ICTMcity'}, ...
    {804.4, 385.8, 389.0, 360.3, 360.3, 614.6, 403.8, 553.4, 264.2, 264.2});
fidS = fopen(fullfile(outData, 'sumo_corridor_city_summary.csv'), 'w');
fprintf(fidS, 'network,controller,n_seeds,delay_mean_s,delay_sd_s,served_mean,tel_mean,wall_mean_s,stored_v13_s\n');
Mplot = NaN(2, numel(ctrls));
nets = {'peelamedu', 'city'};
for ni = 1:2
    nt = nets{ni};
    for ki = 1:numel(ctrls)
        ck = ctrls{ki};
        m = strcmp(allRows(:,1), nt) & strcmp(allRows(:,2), ck);
        ds = cell2mat(allRows(m, 4));
        ss = cell2mat(allRows(m, 8));
        ts = cell2mat(allRows(m, 9));
        ws = cell2mat(allRows(m, 12));
        Mplot(ni, ki) = mean(ds, 'omitnan');
        ref = v13([nt '|' ck]);
        fprintf(fidS, '%s,%s,%d,%.3f,%.3f,%.4f,%.1f,%.1f,%.1f\n', ...
            nt, ck, numel(ds), mean(ds,'omitnan'), std(ds,'omitnan'), ...
            mean(ss,'omitnan'), mean(ts,'omitnan'), mean(ws,'omitnan'), ref);
    end
end
fclose(fidS);

% Light-theme 300-dpi figure
f = figure('Visible', 'off', 'Color', 'w', 'Position', [100 100 920 440]);
try theme(f, 'light'); catch, end
bar(1:2, Mplot);
xticks(1:2); xticklabels({'Peelamedu corridor (x0.07, seeds 11-13)', 'Coimbatore city (x0.03, seed 11)'});
ylabel('Mean delay: timeLoss + departDelay (s/veh)');
legend(ctrls, 'Location', 'northwest', 'NumColumns', 5);
grid on;
exportgraphics(f, fullfile(outFigs, 'sumo_corridor_city.png'), 'Resolution', 300, 'BackgroundColor', 'white');
savefig(f, fullfile(outFigs, 'sumo_corridor_city.fig'));
close(f);
end
