function run_stage8_composites()
%RUN_STAGE8_COMPOSITES  Stage 8: Build 6 publication-ready composite figures
%   with tiledlayout and panel letters (a), (b), ...
clearvars; close all;
try set(groot, 'defaultFigureTheme', 'light'); catch; end
set(groot, 'defaultFigureVisible', 'off');

thisDir = fileparts(mfilename('fullpath'));
jfDir   = fileparts(thisDir);
dataDir = fullfile(jfDir, 'data');
figDir  = fullfile(jfDir, 'figures');

s1 = load(fullfile(dataDir, 'stage1_data.mat'));
s2 = load(fullfile(dataDir, 'stage2_data.mat'));
s3 = load(fullfile(dataDir, 'stage3_data.mat'));
s4 = load(fullfile(dataDir, 'stage4_data.mat'));
s7 = load(fullfile(dataDir, 'stage7_data.mat'));

ctrls = s1.ctrls;
dispNames = s1.dispNames;
col = s1.col;
nC = numel(ctrls);

%% Composite 1: Graphical abstract (concept -> controller -> circuit -> results)
h = figure('Visible','off','Position',[60 60 1200 420]);
ax = axes(h, 'Position', [0.02 0.05 0.96 0.90]); axis(ax, 'off'); xlim([0 10]); ylim([0 3.2]);
hold on;
boxes = {
    [0.2 0.7 2.0 1.8], [0.89 0.94 0.99], [0.00 0.45 0.74], '(a) Traffic Concept', {'3-arm junction + exit','Queue = charge q = C v_C','Arrival = current i = dq/dt'};
    [2.7 0.7 2.0 1.8], [1.00 0.95 0.85], [0.91 0.63 0.00], '(b) ICTM-Tetris', {'Block placement + c-\mu','Adapt R, Holt + rhythm','Police & fault detection'};
    [5.2 0.7 2.0 1.8], [0.90 0.97 0.91], [0.20 0.60 0.30], '(c) Circuit Realization', {'230V AC \rightarrow 24V Buck','MOSFET + 5 \mus interlock','S6 ESR + S7 thermal'};
    [7.7 0.7 2.1 1.8], [0.97 0.91 0.93], [0.76 0.23 0.35], '(d) Key Findings', {sprintf('%.2f s/veh (14/14 wins)', mean(s1.D_tune(:,end))), sprintf('S5 err: %.1f-%.1f \\muV', s3.s3.min_err_uV, s3.s3.max_err_uV), sprintf('KCL: %.1e A', s2.s2.max_kcl_residual_A)}
};
for b = 1:4
    pos = boxes{b,1}; fc = boxes{b,2}; ec = boxes{b,3}; hdr = boxes{b,4}; lines = boxes{b,5};
    rectangle('Position',pos,'Curvature',0.12,'FaceColor',fc,'EdgeColor',ec,'LineWidth',2.0);
    text(pos(1)+pos(3)/2, pos(2)+pos(4)-0.35, hdr, 'HorizontalAlignment','center','FontWeight','bold','FontSize',10,'Color',ec*0.8);
    text(pos(1)+pos(3)/2, pos(2)+0.78, strjoin(lines, newline), 'HorizontalAlignment','center','FontSize',8.5,'Color',[0.15 0.15 0.15]);
end
for x0 = [2.22, 4.72, 7.22]
    annotation('arrow', [0.02 + x0*0.096, 0.02 + (x0+0.46)*0.096], [0.50 0.50], 'LineWidth',2.0,'Color',[0.25 0.25 0.25]);
end
hold off;
save_pub_fig(h, fullfile(figDir, 'fig_c1_graphical_abstract'));
copyfile(fullfile(dataDir, 'literature_baselines_tuning.csv'), fullfile(dataDir, 'fig_c1_graphical_abstract.csv'));

%% Composite 2: Benchmark overview (Stage 1a bars + 1f heatmap)
h = figure('Visible','off','Position',[60 60 1280 540]);
tiledlayout(1, 2, 'TileSpacing', 'compact', 'Padding', 'compact');
nexttile;
bh = bar(s1.D_tune, 'grouped');
for c = 1:nC, bh(c).FaceColor = col(c,:); bh(c).EdgeColor = 'none'; end
set(gca, 'YScale','log', 'XTick',1:14, 'XTickLabel',s1.ids, 'FontSize',7);
grid on; box on; xlabel('Scenario'); ylabel('Mean Delay [s/veh] (log)');
legend(dispNames, 'Location','northoutside','NumColumns',4,'FontSize',7);
text(0.01,0.94,'(a)','Units','normalized','FontWeight','bold');

nexttile;
relT = s1.D_tune - min(s1.D_tune, [], 2);
imagesc(relT); colormap(flipud(hot(256)));
cb = colorbar; cb.Label.String = 'Delay Above Best [s/veh]';
clim([0 min(40, max(relT(:)))]);
set(gca, 'XTick',1:nC, 'XTickLabel',dispNames, 'YTick',1:14, 'YTickLabel',s1.ids, 'FontSize',7);
xtickangle(25); xlabel('Controller'); ylabel('Scenario');
text(0.01,0.96,'(b)','Units','normalized','FontWeight','bold','Color','k');
save_pub_fig(h, fullfile(figDir, 'fig_c2_benchmark_overview'));
copyfile(fullfile(dataDir, 'fig_s1a_delay_t1_t14_tuning.csv'), fullfile(dataDir, 'fig_c2_benchmark_overview.csv'));

%% Composite 3: Hardware verification (equiv, Simscape tracking, deadtime, power-path)
h = figure('Visible','off','Position',[60 60 1160 720]);
tiledlayout(2, 2, 'TileSpacing', 'compact', 'Padding', 'compact');

nexttile;
rIK = s2.pd.Results.ICTMTetris;
plot(rIK.time, sum(rIK.queue(:,1:3),2), 'Color',[0.00 0.45 0.74], 'LineWidth',1.6, 'DisplayName','Discrete \Sigma q'); hold on;
plot(rIK.time, sum(rIK.Vcap(:,1:3),2), '--', 'Color',[0.91 0.63 0.00], 'LineWidth',1.5, 'DisplayName','Simulink \Sigma v_C');
hold off; grid on; box on; xlabel('Time [s]'); ylabel('Queue / Voltage [veh = V]');
legend('Location','northwest','FontSize',7);
text(0.02,0.92,'(a)','Units','normalized','FontWeight','bold');

nexttile;
t5_err = s3.T_s5.MaxErr_V * 1e6;
bS = bar(t5_err(1:min(16,end)), 'FaceColor',[0.200 0.600 0.302], 'EdgeColor','none');
grid on; box on; xlabel('Simscape S5 Run Index (T5–T6)'); ylabel('max |v_C - q_{ref}| [\muV]');
text(0.02,0.92,'(b)','Units','normalized','FontWeight','bold');

nexttile;
tUs = s2.tC * 1e6;
stairs(tUs, sum(s2.actC, 2), 'k', 'LineWidth',1.5, 'DisplayName','\Sigma g_{out}(t)'); hold on;
yline(1, '--r', 'LineWidth',1.0, 'DisplayName','Max = 1');
hold off; grid on; box on; ylim([-0.1 1.3]); xlabel('Time [\mus]'); ylabel('Simultaneous Gates');
legend('Location','east','FontSize',7);
text(0.02,0.92,'(c)','Units','normalized','FontWeight','bold');

nexttile;
plot(s4.tp, s4.vDC, 'Color',[0.494 0.184 0.557], 'LineWidth',1.2, 'DisplayName','V_{dc}'); hold on;
plot(s4.tp, s4.vBus, 'Color',[0.000 0.447 0.741], 'LineWidth',1.3, 'DisplayName','24 V Bus');
yline(24, '--k', 'LineWidth',0.8, 'DisplayName','Ref');
hold off; grid on; box on; xlabel('Time [s]'); ylabel('Voltage [V]');
legend('Location','east','FontSize',7);
text(0.02,0.92,'(d)','Units','normalized','FontWeight','bold');
save_pub_fig(h, fullfile(figDir, 'fig_c3_hardware_verification'));
copyfile(fullfile(dataDir, 'fig_s2_partd_equivalence_ictm.csv'), fullfile(dataDir, 'fig_c3_hardware_verification.csv'));

%% Composite 4: Power electronics on T6, 8 controllers (SumVc, Energy, Switch, Loss)
pe = s4.peTbl;
h = figure('Visible','off','Position',[60 60 1160 680]);
tiledlayout(2, 2, 'TileSpacing', 'compact', 'Padding', 'compact');
metrics = {pe.PeakSumVc_V, pe.PeakStoredEnergy_J, pe.GateSwitchEvents, pe.CumConductionLoss_J};
ylabels = {'Peak \Sigma v_{C,1..3} [V]', 'Peak Stored Energy [J]', 'Switching Events [count]', 'Conduction Loss [J]'};
panL = {'(a)','(b)','(c)','(d)'};
for k = 1:4
    nexttile;
    bk = bar(metrics{k}, 'FaceColor','flat', 'EdgeColor','none');
    for c = 1:min(nC, numel(metrics{k})), bk.CData(c,:) = col(c,:); end
    grid on; box on;
    set(gca, 'XTick',1:height(pe), 'XTickLabel',pe.Controller, 'FontSize',8);
    xtickangle(28); ylabel(ylabels{k});
    text(0.02,0.92,panL{k},'Units','normalized','FontWeight','bold');
end
save_pub_fig(h, fullfile(figDir, 'fig_c4_power_electronics_T6_8ctrl'));
copyfile(fullfile(dataDir, 'pe_8ctrl_summary.csv'), fullfile(dataDir, 'fig_c4_power_electronics_T6_8ctrl.csv'));

%% Composite 5: Robustness (T12 stuck sensor, T13 noise, T14 lamp failure)
robIds = {'T12','T13','T14'};
panR = {'(a) T12: Stuck Sensor (faultDetect)','(b) T13: Sensor Noise (adaptR)','(c) T14: Lamp Failure (police)'};
h = figure('Visible','off','Position',[60 60 1240 420]);
tiledlayout(1, 3, 'TileSpacing', 'compact', 'Padding', 'compact');
fidR = fopen(fullfile(dataDir, 'fig_c5_robustness_t12_t13_t14.csv'), 'w');
fprintf(fidR, 'Scenario,DisabledSwitch,Delay_Full_s,Delay_Ablated_s,Delay_Actuated_s\n');
for k = 1:3
    rt = s1.robTraces.(robIds{k});
    fprintf(fidR, '%s,%s,%.4f,%.4f,%.4f\n', robIds{k}, rt.sw, rt.delay_full, rt.delay_off, rt.delay_act);
    nexttile;
    plot(rt.t, rt.Q_full, 'Color',[0.910 0.631 0.000], 'LineWidth',1.6, ...
        'DisplayName',sprintf('Full (%.1fs)', rt.delay_full)); hold on;
    plot(rt.t, rt.Q_off, '--', 'Color',[0.761 0.231 0.353], 'LineWidth',1.3, ...
        'DisplayName',sprintf('No %s (%.1fs)', rt.sw, rt.delay_off));
    plot(rt.t, rt.Q_act, ':', 'Color',[0.200 0.600 0.302], 'LineWidth',1.3, ...
        'DisplayName',sprintf('Actuated (%.1fs)', rt.delay_act));
    if ~isnan(rt.tEvent), xline(rt.tEvent, 'k--', 'HandleVisibility','off'); end
    hold off; grid on; box on; xlabel('Time [s]'); ylabel('Approach Queue [veh]');
    legend('Location','northoutside','FontSize',7);
    text(0.02,0.93,panR{k},'Units','normalized','FontWeight','bold','FontSize',7.5,'BackgroundColor','w','Margin',1);
end
fclose(fidR);
save_pub_fig(h, fullfile(figDir, 'fig_c5_robustness_t12_t13_t14'));

%% Composite 6: Network (SUMO corridor, SUMO city, RESCO)
h = figure('Visible','off','Position',[60 60 1280 430]);
tiledlayout(1, 3, 'TileSpacing', 'compact', 'Padding', 'compact');

nexttile;
bar(s7.cor07.mean, 'FaceColor',[0.000 0.447 0.741], 'EdgeColor','none');
set(gca, 'XTick',1:numel(s7.cor07.ctrls), 'XTickLabel',strrep(s7.cor07.ctrls,'_','-'), 'FontSize',6.5);
xtickangle(35); grid on; box on; ylabel('Corridor Mean Loss [s/veh]');
text(0.02,0.93,'(a)','Units','normalized','FontWeight','bold');

nexttile;
bar(s7.cit.mean, 'FaceColor',[0.200 0.600 0.302], 'EdgeColor','none');
set(gca, 'XTick',1:numel(s7.cit.ctrls), 'XTickLabel',strrep(s7.cit.ctrls,'_','-'), 'FontSize',7);
xtickangle(30); grid on; box on; ylabel('City Mean Loss [s/veh]');
text(0.02,0.93,'(b)','Units','normalized','FontWeight','bold');

nexttile;
mi = s7.mainIdx;
bh = bar(s7.meanR(:, mi), 'grouped');
palR = [0.420 0.420 0.420; 0.200 0.600 0.302; 0.494 0.184 0.557; 0.910 0.631 0.000; 0.761 0.231 0.353];
for k = 1:numel(mi), bh(k).FaceColor = palR(mod(k-1,5)+1,:); bh(k).EdgeColor = 'none'; end
set(gca, 'XTick',1:numel(s7.maps), 'XTickLabel',s7.maps, 'FontSize',7);
xtickangle(30); grid on; box on; ylabel('RESCO Mean Delay [s/veh]');
legend(s7.ctrlsR(mi), 'Location','northoutside','NumColumns',2,'FontSize',6.5);
text(0.02,0.93,'(c)','Units','normalized','FontWeight','bold');
save_pub_fig(h, fullfile(figDir, 'fig_c6_network_sumo_resco'));
copyfile(fullfile(dataDir, 'fig_s7_resco_networks.csv'), fullfile(dataDir, 'fig_c6_network_sumo_resco.csv'));

fprintf('=== Stage 8 COMPLETE: 6 composite figures generated ===\n');
end

function save_pub_fig(h, basePath)
try theme(h, 'light'); catch; end
set(h, 'Color', 'w');
savefig(h, [basePath '.fig']);
exportgraphics(h, [basePath '.png'], 'Resolution', 300, 'BackgroundColor', 'white');
close(h);
end
