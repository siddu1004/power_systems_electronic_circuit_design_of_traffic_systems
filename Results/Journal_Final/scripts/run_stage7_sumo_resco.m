function run_stage7_sumo_resco()
%RUN_STAGE7_SUMO_RESCO  Stage 7: Re-plot existing SUMO & RESCO JSON results in MATLAB.
%   No re-simulation. Reads verbatim numbers from repo JSON files.
clearvars; close all;
try set(groot, 'defaultFigureTheme', 'light'); catch; end
set(groot, 'defaultFigureVisible', 'off');

thisDir = fileparts(mfilename('fullpath'));
jfDir   = fileparts(thisDir);
rootDir = fileparts(fileparts(jfDir));
dataDir = fullfile(jfDir, 'data');
figDir  = fullfile(jfDir, 'figures');

statsFile = fullfile(rootDir, 'Report', 'ICTM_Tetris', 'stats.json');
rescoFile = fullfile(rootDir, 'Results', 'BlockTetris', 'resco', 'results.json');
stats = jsondecode(fileread(statsFile));
resco = jsondecode(fileread(rescoFile));

%% 7.1 SUMO Corridor (0.07 and 0.10) & City (0.03)
cor07 = parse_sumo_table(stats.corridor.x0_07.table);
cor10 = parse_sumo_table(stats.corridor.x0_1.table);
cit   = parse_sumo_table(stats.city.table);

plot_sumo_table(cor07, fullfile(figDir, 'fig_s7_sumo_corridor'), fullfile(dataDir, 'fig_s7_sumo_corridor.csv'), ...
    {'Fixed_40','SITRA_MPC','Actuated','MaxPressure','Block_TetrisV13_final'});
plot_sumo_table(cor10, fullfile(figDir, 'fig_s7_sumo_corridor_0p1'), fullfile(dataDir, 'fig_s7_sumo_corridor_0p1.csv'), ...
    {'Fixed_40','SITRA_MPC','Actuated','MaxPressure','Block_TetrisV13_final'});
plot_sumo_table(cit, fullfile(figDir, 'fig_s7_sumo_city'), fullfile(dataDir, 'fig_s7_sumo_city.csv'), {});

%% 7.2 RESCO 8-network comparison
maps = resco.maps;
ctrlsR = resco.controllers;
nM = numel(maps); nC = numel(ctrlsR);
meanR = nan(nM, nC); sdR = nan(nM, nC);
for i = 1:nM
    mk = matlab.lang.makeValidName(maps{i});
    if ~isfield(resco.table, mk), continue; end
    row = resco.table.(mk);
    for c = 1:nC
        ck = matlab.lang.makeValidName(ctrlsR{c});
        if isfield(row, ck) && isfield(row.(ck), 'mean')
            meanR(i,c) = row.(ck).mean;
            if isfield(row.(ck), 'sd'), sdR(i,c) = row.(ck).sd; end
        end
    end
end

mainIdx = [];
wantDisp = {'SUMO-static','Actuated','MaxPressure','ICTM-Tetris','ICTM-Tetris+police'};
for w = 1:numel(wantDisp)
    idx = find(strcmp(ctrlsR, wantDisp{w}), 1);
    if ~isempty(idx), mainIdx(end+1) = idx; end %#ok<AGROW>
end
if isempty(mainIdx), mainIdx = 1:min(5, nC); end

rCols = [0.420 0.420 0.420; 0.200 0.600 0.302; 0.494 0.184 0.557; 0.910 0.631 0.000; 0.761 0.231 0.353];
h = figure('Visible','off','Position',[60 60 1180 520]);
bh = bar(meanR(:, mainIdx), 'grouped');
hold on;
for k = 1:numel(mainIdx)
    bh(k).FaceColor = rCols(mod(k-1,size(rCols,1))+1, :);
    bh(k).EdgeColor = 'none';
    xc = bh(k).XEndPoints;
    sdv = sdR(:, mainIdx(k));
    mv  = meanR(:, mainIdx(k));
    ok  = ~isnan(sdv) & sdv > 0;
    if any(ok)
        errorbar(xc(ok), mv(ok), sdv(ok), 'k', 'LineStyle','none', 'CapSize',2, 'LineWidth',0.7, 'HandleVisibility','off');
    end
end
hold off; grid on; box on;
set(gca, 'XTick', 1:nM, 'XTickLabel', maps, 'FontSize', 9);
xtickangle(20);
xlabel('RESCO Benchmark Network');
ylabel('Mean Delay [s/veh]');
legend(ctrlsR(mainIdx), 'Location', 'northoutside', 'Orientation', 'horizontal', 'NumColumns', 5, 'FontSize', 8);
save_pub_fig(h, fullfile(figDir, 'fig_s7_resco_networks'));

fid = fopen(fullfile(dataDir, 'fig_s7_resco_networks.csv'), 'w');
fprintf(fid, 'Network');
for c = 1:nC, fprintf(fid, ',%s_mean_s,%s_sd_s', strrep(ctrlsR{c},',',';'), strrep(ctrlsR{c},',',';')); end
fprintf(fid, '\n');
for i = 1:nM
    fprintf(fid, '%s', maps{i});
    for c = 1:nC, fprintf(fid, ',%.4f,%.4f', meanR(i,c), sdR(i,c)); end
    fprintf(fid, '\n');
end
fclose(fid);

save(fullfile(dataDir, 'stage7_data.mat'), 'cor07', 'cor10', 'cit', 'maps', 'ctrlsR', 'meanR', 'sdR', 'mainIdx');
fprintf('=== Stage 7 COMPLETE (cor07=%d ctrls, cit=%d ctrls, RESCO=%d maps) ===\n', ...
    numel(cor07.ctrls), numel(cit.ctrls), nM);
end

function out = parse_sumo_table(tbl)
ctrls = fieldnames(tbl);
first = tbl.(ctrls{1});
evs   = fieldnames(first.events);
nC = numel(ctrls); nE = numel(evs);
out.ctrls  = ctrls;
out.events = evs;
out.loss   = nan(nE, nC);
out.mean   = nan(1, nC);
out.tele   = nan(1, nC);
out.served = nan(1, nC);
out.n      = nan(1, nC);
for c = 1:nC
    s = tbl.(ctrls{c});
    if isfield(s, 'mean'), out.mean(c) = double(s.mean); end
    if isfield(s, 'teleports'), out.tele(c) = double(s.teleports); end
    if isfield(s, 'served'), out.served(c) = double(s.served); end
    if isfield(s, 'n'), out.n(c) = double(s.n); end
    for e = 1:nE
        if isfield(s.events, evs{e})
            out.loss(e, c) = double(s.events.(evs{e}));
        end
    end
end
end

function plot_sumo_table(d, basePng, baseCsv, keepHint)
% Save ALL controllers to CSV
nC = numel(d.ctrls); nE = numel(d.events);
fid = fopen(baseCsv, 'w');
fprintf(fid, 'Event');
for c = 1:nC, fprintf(fid, ',%s', strrep(d.ctrls{c},'_','-')); end
fprintf(fid, '\n');
for e = 1:nE
    fprintf(fid, '%s', strrep(d.events{e},'_',' '));
    fprintf(fid, ',%.4f', d.loss(e,:));
    fprintf(fid, '\n');
end
fprintf(fid, 'Mean'); fprintf(fid, ',%.4f', d.mean); fprintf(fid, '\n');
fprintf(fid, 'Teleports'); fprintf(fid, ',%.4f', d.tele); fprintf(fid, '\n');
fprintf(fid, 'ServedFrac'); fprintf(fid, ',%.4f', d.served); fprintf(fid, '\n');
fclose(fid);

% Choose up to 6 key controllers for clean plotting
idxPlot = 1:nC;
if ~isempty(keepHint) && nC > 6
    hit = [];
    for k = 1:numel(keepHint)
        m = find(contains(lower(d.ctrls), lower(strrep(keepHint{k},'V13','v13'))), 1);
        if isempty(m), m = find(contains(lower(d.ctrls), lower(keepHint{k}(1:min(5,end)))), 1); end
        if ~isempty(m) && ~ismember(m, hit), hit(end+1) = m; end %#ok<AGROW>
    end
    if numel(hit) >= 3, idxPlot = hit; end
end
ctrlsP = d.ctrls(idxPlot);
nP = numel(ctrlsP);
pal = [0.420 0.420 0.420; 0.000 0.447 0.741; 0.200 0.600 0.302; 0.494 0.184 0.557; 0.910 0.631 0.000; 0.761 0.231 0.353];
if nP > size(pal,1), pal = lines(nP); end

h = figure('Visible','off','Position',[60 60 1160 600]);
tiledlayout(2, 1, 'TileSpacing', 'compact', 'Padding', 'compact');

nexttile;
bh = bar(d.loss(:, idxPlot), 'grouped');
for c = 1:nP
    bh(c).FaceColor = pal(c,:);
    bh(c).EdgeColor = 'none';
end
grid on; box on;
set(gca, 'XTick', 1:nE, 'XTickLabel', strrep(d.events,'_',' '), 'FontSize', 8);
ylabel('Mean Time Loss [s/veh]');
legend(strrep(ctrlsP,'_','-'), 'Location', 'northoutside', 'Orientation', 'horizontal', 'NumColumns', min(nP,5), 'FontSize', 8);
text(0.01, 0.90, '(a)', 'Units','normalized','FontWeight','bold');

nexttile;
bt = bar(d.tele(idxPlot), 'FaceColor', 'flat');
for c = 1:nP, bt.CData(c,:) = pal(c,:); end
grid on; box on;
set(gca, 'XTick', 1:nP, 'XTickLabel', strrep(ctrlsP,'_','-'), 'FontSize', 8);
ylabel('Mean Teleports [count]');
text(0.01, 0.90, '(b)', 'Units','normalized','FontWeight','bold');
save_pub_fig(h, basePng);
end

function save_pub_fig(h, basePath)
try theme(h, 'light'); catch; end
set(h, 'Color', 'w');
savefig(h, [basePath '.fig']);
exportgraphics(h, [basePath '.png'], 'Resolution', 300, 'BackgroundColor', 'white');
close(h);
end
