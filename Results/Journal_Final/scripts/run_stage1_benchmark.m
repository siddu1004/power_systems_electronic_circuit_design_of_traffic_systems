function run_stage1_benchmark()
%RUN_STAGE1_BENCHMARK  Stage 1: 8-controller benchmark, ablation, and figures.
%   Outputs in Results/Journal_Final/{data,figures}/

clearvars; close all;
try set(groot, 'defaultFigureTheme', 'light'); catch; end

thisDir = fileparts(mfilename('fullpath'));
jfDir   = fileparts(thisDir);
rootDir = fileparts(fileparts(jfDir));
addpath(rootDir);
addpath(fullfile(rootDir, 'baselines'));
addpath(thisDir);

dataDir = fullfile(jfDir, 'data');
figDir  = fullfile(jfDir, 'figures');
if ~exist(dataDir, 'dir'), mkdir(dataDir); end
if ~exist(figDir,  'dir'), mkdir(figDir);  end

ctrls = {'SITRA','Webster','Actuated','MaxPressure','SOTL','CycleMP','CapBP','ICTMTetris'};
dispNames = {'SITRA','Webster','Actuated','Max-Pressure','SOTL','CycleMP','CapBP','ICTM-Tetris'};
% Official 8-controller palette
col = [ ...
    0.000 0.447 0.741; ... % SITRA       #0072BD
    0.851 0.325 0.098; ... % Webster     #D95319
    0.200 0.600 0.302; ... % Actuated    #33994D
    0.494 0.184 0.557; ... % MaxPressure #7E2F8E
    0.761 0.231 0.353; ... % SOTL        #c23b5a
    0.290 0.639 0.788; ... % CycleMP     #4aa3c9
    0.420 0.420 0.420; ... % CapBP       #6b6b6b
    0.910 0.631 0.000];    % ICTM-Tetris #e8a100

seedsTune   = 101:105;
seedsUnseen = 201:210;

fprintf('\n=== [Stage 1.1] run_literature_baselines (tuning 101:105 & unseen 201:210) ===\n');
[D_tune, ctrlsOut, ids] = run_literature_baselines(seedsTune, ctrls, [], 'literature_baselines_tuning.csv');
[D_unseen, ~, ~]        = run_literature_baselines(seedsUnseen, ctrls, [], 'literature_baselines_unseen.csv');
copyfile(fullfile(rootDir, 'Results', 'baselines', 'literature_baselines_tuning.csv'), fullfile(dataDir, 'literature_baselines_tuning.csv'));
copyfile(fullfile(rootDir, 'Results', 'baselines', 'literature_baselines_unseen.csv'), fullfile(dataDir, 'literature_baselines_unseen.csv'));

expectedTune = [43.11, 46.75, 32.27, 43.96, 31.99, 50.27, 51.57, 26.82];
meanTune = mean(D_tune, 1);
meanUnseen = mean(D_unseen, 1);
fprintf('Tuning means vs expected:\n');
for c = 1:numel(ctrls)
    fprintf('  %-12s: %.4f (expected %.2f, diff %+.4f)\n', ctrls{c}, meanTune(c), expectedTune(c), meanTune(c)-expectedTune(c));
end
fprintf('Unseen ICTM-Tetris mean: %.4f (expected 26.21, diff %+.4f)\n', meanUnseen(end), meanUnseen(end)-26.21);

%% 1.2 Full 8-controller metrics (tuning + unseen, per-seed delays + clearance)
fprintf('\n=== [Stage 1.2] Full 8-controller metrics collection ===\n');
p = bl_config();
net = createNetwork();
scn = bl_scenarios(p);
nS = numel(scn); nC = numel(ctrls);

% Tuning detailed metrics
resTune = eval_suite(ctrls, scn, p, net, seedsTune);
resUnseen = eval_suite(ctrls, scn, p, net, seedsUnseen);

% Write baseline_comparison_8ctrl.csv (tuning mean metrics)
fid = fopen(fullfile(dataDir, 'baseline_comparison_8ctrl.csv'), 'w');
fprintf(fid, 'Scenario,Controller,AvgDelay_s,StdDelay_s,NetDelay_s,AvgQueue_veh,MaxQueue_veh,MaxQueueB4_veh,Throughput_veh,FinalQueue_veh,LOS,ClearTime_s,StdClearTime_s,ClearedCount,ExcessVehS,PeakExcess_veh,MaxResidual_A\n');
for i = 1:nS
    for c = 1:nC
        fprintf(fid, '%s,%s,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%s,%.4f,%.4f,%s,%.4f,%.4f,%.3e\n', ...
            scn(i).id, ctrls{c}, resTune.meanDelay(i,c), resTune.stdDelay(i,c), ...
            resTune.meanNetDelay(i,c), resTune.meanAvgQ(i,c), resTune.meanMaxQ(i,c), ...
            resTune.meanMaxQB4(i,c), resTune.meanThru(i,c), resTune.meanFinalQ(i,c), ...
            resTune.los{i,c}, resTune.meanClear(i,c), resTune.stdClear(i,c), ...
            resTune.clearedStr{i,c}, resTune.meanExcess(i,c), resTune.meanPeakEx(i,c), ...
            resTune.maxResid(i,c));
    end
end
fclose(fid);

% Also save unseen detailed metrics CSV
fid = fopen(fullfile(dataDir, 'baseline_comparison_8ctrl_unseen.csv'), 'w');
fprintf(fid, 'Scenario,Controller,AvgDelay_s,StdDelay_s,NetDelay_s,AvgQueue_veh,MaxQueue_veh,MaxQueueB4_veh,Throughput_veh,FinalQueue_veh,LOS,ClearTime_s,StdClearTime_s,ClearedCount,ExcessVehS,PeakExcess_veh,MaxResidual_A\n');
for i = 1:nS
    for c = 1:nC
        fprintf(fid, '%s,%s,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%s,%.4f,%.4f,%s,%.4f,%.4f,%.3e\n', ...
            scn(i).id, ctrls{c}, resUnseen.meanDelay(i,c), resUnseen.stdDelay(i,c), ...
            resUnseen.meanNetDelay(i,c), resUnseen.meanAvgQ(i,c), resUnseen.meanMaxQ(i,c), ...
            resUnseen.meanMaxQB4(i,c), resUnseen.meanThru(i,c), resUnseen.meanFinalQ(i,c), ...
            resUnseen.los{i,c}, resUnseen.meanClear(i,c), resUnseen.stdClear(i,c), ...
            resUnseen.clearedStr{i,c}, resUnseen.meanExcess(i,c), resUnseen.meanPeakEx(i,c), ...
            resUnseen.maxResid(i,c));
    end
end
fclose(fid);

% Write per-seed CSVs
write_per_seed(fullfile(dataDir, 'baseline_runs_per_seed_8ctrl.csv'), resTune.perSeed, 'tuning');
write_per_seed(fullfile(dataDir, 'baseline_runs_per_seed_8ctrl_unseen.csv'), resUnseen.perSeed, 'unseen');

%% 1.3 Ablation on ICTM-Tetris (10 switches, one off at a time)
fprintf('\n=== [Stage 1.3] ICTM-Tetris 10-switch ablation ===\n');
switches = {'adaptR','learnTime','clearExt','faultDetect','platoonHold', ...
            'special','police','alert','adaptGmin','rateScore'};
nSw = numel(switches);
ablTuneMean   = zeros(nSw, 1);
ablUnseenMean = zeros(nSw, 1);
ablTunePer    = zeros(nSw, nS);
ablUnseenPer  = zeros(nSw, nS);

fullTuneMean   = mean(D_tune(:, end));
fullUnseenMean = mean(D_unseen(:, end));

for k = 1:nSw
    sw = switches{k};
    pa = bl_config();
    pa.ictm.(sw) = false;
    [dt, ~, ~] = run_literature_baselines(seedsTune,   {'ICTMTetris'}, pa);
    [du, ~, ~] = run_literature_baselines(seedsUnseen, {'ICTMTetris'}, pa);
    ablTunePer(k, :)   = dt(:, 1)';
    ablUnseenPer(k, :) = du(:, 1)';
    ablTuneMean(k)     = mean(dt(:, 1));
    ablUnseenMean(k)   = mean(du(:, 1));
    fprintf('  off=%-12s | tune=%.4f (%+.4f) | unseen=%.4f (%+.4f)\n', ...
        sw, ablTuneMean(k), ablTuneMean(k)-fullTuneMean, ablUnseenMean(k), ablUnseenMean(k)-fullUnseenMean);
end

fid = fopen(fullfile(dataDir, 'ablation_matlab.csv'), 'w');
fprintf(fid, 'Switch,FullTuning_s,AblatedTuning_s,DeltaTuning_s,FullUnseen_s,AblatedUnseen_s,DeltaUnseen_s');
for i = 1:nS, fprintf(fid, ',Tune_%s', ids{i}); end
for i = 1:nS, fprintf(fid, ',Unseen_%s', ids{i}); end
fprintf(fid, '\n');
for k = 1:nSw
    fprintf(fid, '%s,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f', ...
        switches{k}, fullTuneMean, ablTuneMean(k), ablTuneMean(k)-fullTuneMean, ...
        fullUnseenMean, ablUnseenMean(k), ablUnseenMean(k)-fullUnseenMean);
    fprintf(fid, ',%.4f', ablTunePer(k,:));
    fprintf(fid, ',%.4f', ablUnseenPer(k,:));
    fprintf(fid, '\n');
end
fclose(fid);

%% 1.4 Save robustness traces (T12, T13, T14) for Stage 8 composite fig 5
robTraces = struct();
robSpecs = { ...
    struct('id','T12','idx',12,'sw','faultDetect','label','No faultDetect'), ...
    struct('id','T13','idx',13,'sw','adaptR',     'label','No adaptR'), ...
    struct('id','T14','idx',14,'sw','police',     'label','No police')};
for r = 1:numel(robSpecs)
    rs = robSpecs{r};
    s = scn(rs.idx);
    pp = bl_config();
    if isfield(s,'q0') && ~isempty(s.q0), pp.q0 = s.q0; else, pp.q0 = zeros(1,4); end
    if isfield(s,'events'), pp.events = s.events; else, pp.events = []; end
    A = bl_make_arrivals(s, pp, 101);
    if ~isempty(pp.events), A = bl_inject('apply_demand', A, pp.events); end
    Rfull = bl_simulate('ICTMTetris', A, pp, net);
    ppOff = pp; ppOff.ictm.(rs.sw) = false;
    Roff  = bl_simulate('ICTMTetris', A, ppOff, net);
    Ract  = bl_simulate('Actuated', A, pp, net);
    robTraces.(rs.id).t = Rfull.tVec(:);
    robTraces.(rs.id).Q_full = sum(Rfull.qHist(:,1:3), 2);
    robTraces.(rs.id).Q_off  = sum(Roff.qHist(:,1:3), 2);
    robTraces.(rs.id).Q_act  = sum(Ract.qHist(:,1:3), 2);
    robTraces.(rs.id).sw = rs.sw;
    robTraces.(rs.id).tEvent = s.tEvent;
    robTraces.(rs.id).delay_full = bl_metrics(Rfull).avgDelay;
    robTraces.(rs.id).delay_off  = bl_metrics(Roff).avgDelay;
    robTraces.(rs.id).delay_act  = bl_metrics(Ract).avgDelay;
end

%% 1.5 Generate Stage 1 Figures (a)-(h)
% --- (a) Delay T1-T14, 8 controllers, log axis, tuning ---
plot_delay_bars(D_tune, ids, dispNames, col, ...
    fullfile(figDir, 'fig_s1a_delay_t1_t14_tuning'), ...
    fullfile(dataDir, 'fig_s1a_delay_t1_t14_tuning.csv'));

% --- (b) Delay T1-T14, 8 controllers, log axis, unseen ---
plot_delay_bars(D_unseen, ids, dispNames, col, ...
    fullfile(figDir, 'fig_s1b_delay_t1_t14_unseen'), ...
    fullfile(dataDir, 'fig_s1b_delay_t1_t14_unseen.csv'));

% --- (c) Delay vs demand for T1-T4 with HCM LOS bands ---
demRates = zeros(4, 1);
for i = 1:4
    s = scn(i);
    A = bl_make_arrivals(s, p, 101);
    demRates(i) = mean(sum(A.count, 2)) / p.dt;
end
h = figure('Visible','off','Position',[60 60 900 540]);
losEdges = [0 10 20 35 55 80 180];
losLbls  = {'LOS A','LOS B','LOS C','LOS D','LOS E','LOS F'};
losCols  = [0.88 0.96 0.88; 0.93 0.97 0.86; 0.99 0.97 0.84; 0.99 0.92 0.82; 0.99 0.86 0.84; 0.96 0.80 0.82];
hold on;
xL = [min(demRates)*0.9, max(demRates)*1.06];
for b = 1:6
    patch([xL(1) xL(2) xL(2) xL(1)], [losEdges(b) losEdges(b) losEdges(b+1) losEdges(b+1)], ...
        losCols(b,:), 'EdgeColor','none', 'HandleVisibility','off');
    text(xL(2)*0.995, (losEdges(b)+min(losEdges(b+1),160))/2, losLbls{b}, ...
        'HorizontalAlignment','right','FontSize',8,'Color',[0.35 0.35 0.35]);
end
for c = 1:nC
    lw = 1.6; if c == nC, lw = 2.4; end
    plot(demRates, D_tune(1:4, c), '-o', 'Color', col(c,:), 'LineWidth', lw, ...
        'MarkerFaceColor', col(c,:), 'MarkerSize', 5, 'DisplayName', dispNames{c});
end
set(gca, 'YScale', 'log');
xlim(xL); ylim([5 180]); grid on; box on;
xlabel('Total Mean Arrival Rate [veh/s]');
ylabel('Mean Delay [s/veh] (log scale)');
legend('Location', 'northwest', 'NumColumns', 2, 'FontSize', 8);
hold off;
save_pub_fig(h, fullfile(figDir, 'fig_s1c_delay_vs_demand_los'));
% CSV
fid = fopen(fullfile(dataDir, 'fig_s1c_delay_vs_demand_los.csv'), 'w');
fprintf(fid, 'Scenario,MeanArrivalRate_veh_s'); fprintf(fid, ',%s', ctrls{:}); fprintf(fid, '\n');
for i = 1:4
    fprintf(fid, '%s,%.4f', ids{i}, demRates(i)); fprintf(fid, ',%.4f', D_tune(i,:)); fprintf(fid, '\n');
end
fclose(fid);

% --- (d) Clearance time for T5-T8 ---
plot_clearance_bars(resTune.meanClear(5:8,:), resTune.stdClear(5:8,:), ids(5:8), dispNames, col, ...
    fullfile(figDir, 'fig_s1d_clearance_t5_t8'), ...
    fullfile(dataDir, 'fig_s1d_clearance_t5_t8.csv'), ctrls);

% --- (e) Injection/clearance for T9-T14 ---
plot_clearance_bars(resTune.meanClear(9:14,:), resTune.stdClear(9:14,:), ids(9:14), dispNames, col, ...
    fullfile(figDir, 'fig_s1e_injection_clearance_t9_t14'), ...
    fullfile(dataDir, 'fig_s1e_injection_clearance_t9_t14.csv'), ctrls);

% --- (f) Win/loss heatmap (rows T1-T14, cols controllers, color = delay - best) ---
bestPerScn = min(D_tune, [], 2);
relTune = D_tune - bestPerScn;
h = figure('Visible','off','Position',[60 60 980 620]);
imagesc(relTune);
colormap(flipud(hot(256)));
cb = colorbar; cb.Label.String = 'Delay Above Best Controller [s/veh]';
clim([0 min(40, max(relTune(:)))]);
set(gca, 'XTick', 1:nC, 'XTickLabel', dispNames, 'YTick', 1:nS, 'YTickLabel', ids, 'FontSize', 9);
xtickangle(25);
xlabel('Controller'); ylabel('Scenario');
for i = 1:nS
    for c = 1:nC
        val = relTune(i, c);
        txtCol = 'k'; if val > 22, txtCol = 'w'; end
        if val < 0.005
            lbl = '0.00*';
        else
            lbl = sprintf('+%.1f', val);
        end
        text(c, i, lbl, 'HorizontalAlignment','center','FontSize',7,'Color',txtCol);
    end
end
save_pub_fig(h, fullfile(figDir, 'fig_s1f_winloss_heatmap'));
fid = fopen(fullfile(dataDir, 'fig_s1f_winloss_heatmap.csv'), 'w');
fprintf(fid, 'Scenario,BestDelay_s'); fprintf(fid, ',%s_Delta_s', ctrls{:}); fprintf(fid, '\n');
for i = 1:nS
    fprintf(fid, '%s,%.4f', ids{i}, bestPerScn(i)); fprintf(fid, ',%.4f', relTune(i,:)); fprintf(fid, '\n');
end
fclose(fid);

% --- (g) Box plot of per-seed delay for T3, T8, T11, T13 (unseen seeds 201:210) ---
boxScns = [3 8 11 13];
h = figure('Visible','off','Position',[60 60 1120 700]);
tl = tiledlayout(2, 2, 'TileSpacing', 'compact', 'Padding', 'compact');
panelL = {'(a)','(b)','(c)','(d)'};
fid = fopen(fullfile(dataDir, 'fig_s1g_per_seed_boxplot.csv'), 'w');
fprintf(fid, 'Scenario,Controller,Seed,AvgDelay_s\n');
for k = 1:4
    si = boxScns(k);
    nexttile;
    M = resUnseen.seedDelay{si}; % [nSeed x nC]
    for sidx = 1:size(M,1)
        for c = 1:nC
            fprintf(fid, '%s,%s,%d,%.4f\n', ids{si}, ctrls{c}, seedsUnseen(sidx), M(sidx,c));
        end
    end
    hold on;
    for c = 1:nC
        vals = M(:, c);
        q25 = quantile(vals, 0.25); q50 = median(vals); q75 = quantile(vals, 0.75);
        patch([c-0.3 c+0.3 c+0.3 c-0.3], [q25 q25 q75 q75], col(c,:), ...
            'FaceAlpha', 0.65, 'EdgeColor', col(c,:)*0.7, 'LineWidth', 1.0);
        plot([c-0.3 c+0.3], [q50 q50], 'k-', 'LineWidth', 1.6);
        plot([c c], [min(vals) q25], 'k-', 'LineWidth', 0.9);
        plot([c c], [q75 max(vals)], 'k-', 'LineWidth', 0.9);
        xj = c + 0.14*(rand(size(vals))-0.5);
        scatter(xj, vals, 14, col(c,:)*0.65, 'filled', 'MarkerFaceAlpha', 0.75);
    end
    hold off; grid on; box on;
    set(gca, 'XTick', 1:nC, 'XTickLabel', dispNames, 'FontSize', 8);
    xtickangle(30);
    ylabel('Per-Seed Avg Delay [s/veh]');
    text(0.02, 0.94, sprintf('%s %s', panelL{k}, ids{si}), 'Units', 'normalized', 'FontWeight', 'bold', 'FontSize', 10);
end
fclose(fid);
save_pub_fig(h, fullfile(figDir, 'fig_s1g_per_seed_boxplot'));

% --- (h) Ablation bar chart (delta mean delay vs full ICTM-Tetris) ---
dTune = ablTuneMean - fullTuneMean;
dUnseen = ablUnseenMean - fullUnseenMean;
[~, ord] = sort(dUnseen, 'descend');
h = figure('Visible','off','Position',[60 60 980 540]);
bh = bar([dTune(ord), dUnseen(ord)]);
bh(1).FaceColor = [0.910 0.631 0.000];
bh(2).FaceColor = [0.290 0.639 0.788];
yline(0, 'k-', 'LineWidth', 0.9);
set(gca, 'XTick', 1:nSw, 'XTickLabel', switches(ord), 'FontSize', 9);
xtickangle(30); grid on; box on;
xlabel('Disabled ICTM-Tetris Component');
ylabel('\Delta Mean Delay vs Full ICTM-Tetris [s/veh]');
legend({'Tuning seeds (101--105)', 'Unseen seeds (201--210)'}, 'Location', 'northeast');
save_pub_fig(h, fullfile(figDir, 'fig_s1h_ablation_matlab'));
copyfile(fullfile(dataDir, 'ablation_matlab.csv'), fullfile(dataDir, 'fig_s1h_ablation_matlab.csv'));

% Save consolidated .mat for Stage 8 composites & JSON summary
save(fullfile(dataDir, 'stage1_data.mat'), ...
    'ctrls','dispNames','col','ids','seedsTune','seedsUnseen', ...
    'D_tune','D_unseen','resTune','resUnseen','demRates', ...
    'switches','fullTuneMean','fullUnseenMean','ablTuneMean','ablUnseenMean', ...
    'robTraces');

fprintf('\n=== Stage 1 COMPLETE ===\n');
end

%% Local helpers
function out = eval_suite(ctrls, scn, p, net, seeds)
nS = numel(scn); nC = numel(ctrls);
out.meanDelay = zeros(nS,nC); out.stdDelay = zeros(nS,nC);
out.meanNetDelay = zeros(nS,nC); out.meanAvgQ = zeros(nS,nC);
out.meanMaxQ = zeros(nS,nC); out.meanMaxQB4 = zeros(nS,nC);
out.meanThru = zeros(nS,nC); out.meanFinalQ = zeros(nS,nC);
out.maxResid = zeros(nS,nC); out.meanClear = nan(nS,nC);
out.stdClear = nan(nS,nC); out.clearedStr = cell(nS,nC);
out.meanExcess = nan(nS,nC); out.meanPeakEx = nan(nS,nC);
out.los = cell(nS,nC); out.seedDelay = cell(nS,1);
out.perSeed = {};

for i = 1:nS
    s = scn(i);
    pp = p;
    if isfield(s,'q0') && ~isempty(s.q0), pp.q0 = s.q0; else, pp.q0 = zeros(1,4); end
    if isfield(s,'events'), pp.events = s.events; else, pp.events = []; end
    if s.stochastic, sd = seeds; else, sd = 0; end
    nSeed = numel(sd);

    hasTwin = isfield(s,'tEvent') && ~isnan(s.tEvent);
    sTwin = s;
    pTwin = pp; pTwin.events = [];
    if isfield(s,'twin') && isfield(s.twin,'demandFcn') && ~isempty(s.twin.demandFcn)
        sTwin.demandFcn = s.twin.demandFcn;
    end
    if isfield(s,'twin') && isfield(s.twin,'q0') && ~isempty(s.twin.q0)
        pTwin.q0 = s.twin.q0;
    else
        pTwin.q0 = zeros(1,4);
    end
    netRun = net;
    if ~isempty(pp.events), netRun = bl_inject('apply_network', netRun, pp.events); end

    dMat = zeros(nSeed, nC); ndMat = zeros(nSeed, nC); aqMat = zeros(nSeed, nC);
    mqMat = zeros(nSeed, nC); b4Mat = zeros(nSeed, nC); thMat = zeros(nSeed, nC);
    fqMat = zeros(nSeed, nC); rsMat = zeros(nSeed, nC);
    clMat = nan(nSeed, nC); exMat = nan(nSeed, nC); pxMat = nan(nSeed, nC);
    clOk  = false(nSeed, nC);

    for j = 1:nSeed
        A = bl_make_arrivals(s, pp, sd(j));
        if ~isempty(pp.events), A = bl_inject('apply_demand', A, pp.events); end
        if hasTwin, A_tw = bl_make_arrivals(sTwin, pTwin, sd(j)); end
        for c = 1:nC
            R = bl_simulate(ctrls{c}, A, pp, netRun);
            M = bl_metrics(R);
            dMat(j,c)  = M.avgDelay;
            ndMat(j,c) = M.netDelay;
            aqMat(j,c) = M.avgQueue;
            mqMat(j,c) = M.maxQueue;
            b4Mat(j,c) = M.maxQueueB4;
            thMat(j,c) = M.throughput;
            fqMat(j,c) = M.finalQueue;
            rsMat(j,c) = M.maxResidual;
            if hasTwin
                Rtw = bl_simulate(ctrls{c}, A_tw, pTwin, net);
                Cl = bl_clearance(R.tVec, sum(R.qHist(:,1:3),2), sum(Rtw.qHist(:,1:3),2), s.tEvent);
                clMat(j,c) = Cl.tClear;
                exMat(j,c) = Cl.excessVehS;
                pxMat(j,c) = Cl.peakExcess;
                clOk(j,c)  = Cl.cleared;
            end
            out.perSeed{end+1} = struct('scn',s.id,'ctrl',ctrls{c},'seed',sd(j), ...
                'avgDelay',M.avgDelay,'netDelay',M.netDelay,'avgQ',M.avgQueue, ...
                'maxQ',M.maxQueue,'maxQB4',M.maxQueueB4,'thru',M.throughput, ...
                'finalQ',M.finalQueue,'los',bl_hcm_los(M.avgDelay), ...
                'tClear',clMat(j,c),'excess',exMat(j,c),'peakEx',pxMat(j,c),'cleared',clOk(j,c));
        end
    end
    out.seedDelay{i}    = dMat;
    out.meanDelay(i,:)  = mean(dMat, 1);
    out.stdDelay(i,:)   = std(dMat, 0, 1);
    out.meanNetDelay(i,:)= mean(ndMat, 1);
    out.meanAvgQ(i,:)   = mean(aqMat, 1);
    out.meanMaxQ(i,:)   = mean(mqMat, 1);
    out.meanMaxQB4(i,:) = mean(b4Mat, 1);
    out.meanThru(i,:)   = mean(thMat, 1);
    out.meanFinalQ(i,:) = mean(fqMat, 1);
    out.maxResid(i,:)   = max(rsMat, [], 1);
    for c = 1:nC
        out.los{i,c} = bl_hcm_los(out.meanDelay(i,c));
        if hasTwin
            ok = clOk(:,c);
            out.clearedStr{i,c} = sprintf('%d/%d', sum(ok), nSeed);
            if any(ok)
                out.meanClear(i,c) = mean(clMat(ok,c));
                out.stdClear(i,c)  = std(clMat(ok,c));
            end
            out.meanExcess(i,c) = mean(exMat(:,c));
            out.meanPeakEx(i,c) = mean(pxMat(:,c));
        else
            out.clearedStr{i,c} = 'n/a';
        end
    end
end
end

function write_per_seed(fp, rows, tag)
fid = fopen(fp, 'w');
fprintf(fid, 'SeedSet,Scenario,Controller,Seed,AvgDelay_s,NetDelay_s,AvgQueue_veh,MaxQueue_veh,MaxQueueB4_veh,Throughput_veh,FinalQueue_veh,LOS,ClearTime_s,ExcessVehS,PeakExcess_veh,Cleared\n');
for k = 1:numel(rows)
    r = rows{k};
    fprintf(fid, '%s,%s,%s,%d,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%s,%.4f,%.4f,%.4f,%d\n', ...
        tag, r.scn, r.ctrl, r.seed, r.avgDelay, r.netDelay, r.avgQ, r.maxQ, r.maxQB4, ...
        r.thru, r.finalQ, r.los, r.tClear, r.excess, r.peakEx, r.cleared);
end
fclose(fid);
end

function plot_delay_bars(D, ids, dispNames, col, basePng, baseCsv)
[nS, nC] = size(D);
h = figure('Visible','off','Position',[60 60 1240 520]);
bh = bar(D, 'grouped');
for c = 1:nC
    bh(c).FaceColor = col(c,:);
    bh(c).EdgeColor = 'none';
end
set(gca, 'YScale', 'log', 'XTick', 1:nS, 'XTickLabel', ids, 'FontSize', 9);
ylim([min(D(:))*0.7, max(D(:))*1.35]);
grid on; box on;
xlabel('Benchmark Scenario');
ylabel('Mean Average Delay [s/veh] (log scale)');
legend(dispNames, 'Location', 'northoutside', 'Orientation', 'horizontal', 'NumColumns', 4, 'FontSize', 9);
save_pub_fig(h, basePng);
fid = fopen(baseCsv, 'w');
fprintf(fid, 'Scenario'); fprintf(fid, ',%s', dispNames{:}); fprintf(fid, '\n');
for i = 1:nS
    fprintf(fid, '%s', ids{i}); fprintf(fid, ',%.4f', D(i,:)); fprintf(fid, '\n');
end
fclose(fid);
end

function plot_clearance_bars(M, S, ids, dispNames, col, basePng, baseCsv, ctrls)
[nS, nC] = size(M);
h = figure('Visible','off','Position',[60 60 1120 520]);
Mp = M; Mp(isnan(Mp)) = 0;
bh = bar(Mp, 'grouped');
hold on;
for c = 1:nC
    bh(c).FaceColor = col(c,:);
    bh(c).EdgeColor = 'none';
    xc = bh(c).XEndPoints;
    for i = 1:nS
        if isnan(M(i,c))
            text(xc(i), max(Mp(:))*0.03, 'NC', 'Rotation', 90, 'FontSize', 6, 'Color', [0.4 0.4 0.4], 'HorizontalAlignment', 'left');
        elseif ~isnan(S(i,c)) && S(i,c) > 0
            errorbar(xc(i), M(i,c), S(i,c), 'k', 'LineStyle', 'none', 'CapSize', 2, 'LineWidth', 0.7, 'HandleVisibility', 'off');
        end
    end
end
hold off; grid on; box on;
set(gca, 'XTick', 1:nS, 'XTickLabel', ids, 'FontSize', 9);
xlabel('Scenario'); ylabel('Clearance Time [s]');
legend(dispNames, 'Location', 'northoutside', 'Orientation', 'horizontal', 'NumColumns', 4, 'FontSize', 8);
save_pub_fig(h, basePng);
fid = fopen(baseCsv, 'w');
fprintf(fid, 'Scenario');
for c = 1:nC, fprintf(fid, ',%s_Mean_s,%s_Std_s', ctrls{c}, ctrls{c}); end
fprintf(fid, '\n');
for i = 1:nS
    fprintf(fid, '%s', ids{i});
    for c = 1:nC, fprintf(fid, ',%.4f,%.4f', M(i,c), S(i,c)); end
    fprintf(fid, '\n');
end
fclose(fid);
end

function save_pub_fig(h, basePath)
try theme(h, 'light'); catch; end
set(h, 'Color', 'w');
savefig(h, [basePath '.fig']);
exportgraphics(h, [basePath '.png'], 'Resolution', 300, 'BackgroundColor', 'white');
close(h);
end
