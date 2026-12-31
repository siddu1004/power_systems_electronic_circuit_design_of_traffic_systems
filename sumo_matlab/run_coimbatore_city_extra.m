function run_coimbatore_city_extra()
%RUN_COIMBATORE_CITY_EXTRA  Runs Coimbatore city (scale 0.03) for seeds 12 and 13
%   through sumo_bridge.py + sumo_run.m + ictm_general.m (no 300 s limit),
%   appends to sumo_corridor_city_matlab.csv, rebuilds the summary CSV across
%   all 3 city seeds (11..13) + 3 Peelamedu seeds (11..13), and updates Fig. 6.

root = fileparts(fileparts(mfilename('fullpath')));
addpath(root); addpath(fullfile(root, 'sumo_matlab'));
outData = fullfile(root, 'Results', 'Two_Way_SUMO_RESCO', 'data');
outFigs = fullfile(root, 'Results', 'Two_Way_SUMO_RESCO', 'figures');
csvPath = fullfile(outData, 'sumo_corridor_city_matlab.csv');
ctrls = {'Fixed','SumoActuated','MaxPressure','ICTM','ICTMcity'};
dNet = fullfile(root, 'sumo', 'city');
here = fileparts(mfilename('fullpath'));

if isempty(gcp('nocreate'))
    parpool('Processes', min(5, feature('numcores')));
end

for sd = [12, 13]
    % Skip if seed already present in CSV
    Tcur = readtable(csvPath);
    if any(strcmp(Tcur.network, 'city') & Tcur.seed == sd)
        fprintf('City seed %d already in CSV; skipping.\n', sd);
        continue;
    end
    nJ = numel(ctrls);
    res = cell(nJ, 1); walls = zeros(nJ, 1);
    fprintf('=== Launching city seed %d (5 jobs, no 300s limit)... ===\n', sd);
    tBatch = tic;
    parfor j = 1:nJ
        addpath(here);
        t0 = tic;
        cfg = struct('map', 'city', 'seed', sd, 'horizon', 5400, 'scale', 0.03, 'dir', dNet);
        res{j} = sumo_run(cfg, ctrls{j});
        walls(j) = toc(t0);
    end
    fprintf('=== Finished city seed %d in %.1f s ===\n', sd, toc(tBatch));
    fid = fopen(csvPath, 'a');
    for j = 1:nJ
        M = res{j};
        srv = M.finished / max(M.vehicles, 1);
        fprintf(fid, 'city,%s,%d,%.3f,%.0f,%d,%d,%.4f,%d,%g,%d,%.1f\n', ...
            ctrls{j}, sd, M.delay, M.longest_wait, M.vehicles, M.finished, ...
            srv, M.teleports, M.balance, M.conflicts, walls(j));
        fprintf('  city       | %-12s | s%d | delay=%6.1f s | served=%.3f | tel=%3d | bal=%g | conf=%d | wall=%.1f s\n', ...
            ctrls{j}, sd, M.delay, srv, M.teleports, M.balance, M.conflicts, walls(j));
    end
    fclose(fid);
end

% Rebuild summary CSV and Fig. 6 from complete CSV
Tall = readtable(csvPath);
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
        m = strcmp(Tall.network, nt) & strcmp(Tall.controller, ck);
        ds = Tall.delay_s(m); ss = Tall.served(m); ts = Tall.teleports(m); ws = Tall.wall_s(m);
        Mplot(ni, ki) = mean(ds, 'omitnan');
        ref = v13([nt '|' ck]);
        fprintf(fidS, '%s,%s,%d,%.3f,%.3f,%.4f,%.1f,%.1f,%.1f\n', ...
            nt, ck, numel(ds), mean(ds,'omitnan'), std(ds,'omitnan'), ...
            mean(ss,'omitnan'), mean(ts,'omitnan'), mean(ws,'omitnan'), ref);
    end
end
fclose(fidS);

f = figure('Visible', 'off', 'Color', 'w', 'Position', [100 100 920 440]);
try theme(f, 'light'); catch, end
bar(1:2, Mplot);
xticks(1:2); xticklabels({'Peelamedu corridor (x0.07, seeds 11-13)', 'Coimbatore city (x0.03, seeds 11-13)'});
ylabel('Mean delay: timeLoss + departDelay (s/veh)');
legend(ctrls, 'Location', 'northwest', 'NumColumns', 5);
grid on;
exportgraphics(f, fullfile(outFigs, 'sumo_corridor_city.png'), 'Resolution', 300, 'BackgroundColor', 'white');
savefig(f, fullfile(outFigs, 'sumo_corridor_city.fig'));
close(f);
fprintf('Updated sumo_corridor_city_summary.csv and Fig. 6.\n');
end
