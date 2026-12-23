function run_stage3_4_wrapper()
%RUN_STAGE3_4_WRAPPER  Stage 3 (Simscape S5 physical 8 ctrl x 8 scn) &
%   Stage 4 (Power path + 8-controller power electronics on T6).
clearvars; close all;
try set(groot, 'defaultFigureTheme', 'light'); catch; end
set(groot, 'defaultFigureVisible', 'off');

thisDir = fileparts(mfilename('fullpath'));
jfDir   = fileparts(thisDir);
rootDir = fileparts(fileparts(jfDir));
cd(rootDir);
addpath(rootDir);
addpath(fullfile(rootDir, 'baselines'));
addpath(fullfile(rootDir, 'S6_S7_parasitics'));

dataDir = fullfile(jfDir, 'data');
figDir  = fullfile(jfDir, 'figures');

%% === STAGE 3: Simscape physical circuit (8 controllers x 8 scenarios = 64 runs) ===
fprintf('\n=== [Stage 3] run_controllers_on_S5_physical (8 ctrl x 8 scn) ===\n');
t3 = tic;
T_s5 = run_controllers_on_S5_physical();
t3_s = toc(t3);
writetable(T_s5, fullfile(dataDir, 'controller_clearance_physical_8ctrl.csv'));
copyfile(fullfile(rootDir, 'Results', 'S5_physical', 'fig_clearance_physical.png'), ...
    fullfile(figDir, 'fig_s3_clearance_4x2.png'));
copyfile(fullfile(dataDir, 'controller_clearance_physical_8ctrl.csv'), ...
    fullfile(dataDir, 'fig_s3_clearance_4x2.csv'));
% Also copy dual-domain T6 ICTMTetris figure
ddSrc = fullfile(rootDir, 'Results', 'dual_domain', 'ICTMTetris_T6.png');
if isfile(ddSrc)
    copyfile(ddSrc, fullfile(figDir, 'fig_s3_dual_domain_T6_ictm.png'));
end

% Save clean .fig + .png 4x2 clearance? Wait: fig_clearance_physical.png is already 300 dpi light theme!
err_uV = T_s5.MaxErr_V * 1e6;
idxT6i = strcmp(T_s5.Scenario, 'Part 8 surge (deterministic)') & strcmp(T_s5.Controller, 'ICTMTetris');
if ~any(idxT6i)
    idxT6i = contains(T_s5.Scenario, 'T6') & strcmp(T_s5.Controller, 'ICTMTetris');
end
if ~any(idxT6i)
    idxT6i = contains(T_s5.Scenario, 'surge (det') & strcmp(T_s5.Controller, 'ICTMTetris');
end
t6_ictm_uV = NaN;
if any(idxT6i), t6_ictm_uV = err_uV(find(idxT6i,1)); end
agreeAll = true;
for k = 1:height(T_s5)
    cm = T_s5.tClear_Model_s(k);
    cc = T_s5.tClear_Circuit_s(k);
    if isnan(cm)
        if ~isnan(cc), agreeAll = false; end
    elseif isnan(cc) || abs(cc - cm) > 1.0
        agreeAll = false;
    end
end
s3.runs = height(T_s5);
s3.min_err_uV = min(err_uV);
s3.max_err_uV = max(err_uV);
s3.t6_ictm_uV = t6_ictm_uV;
s3.clearance_agree_all = agreeAll;
s3.elapsed_s = t3_s;
save(fullfile(dataDir, 'stage3_data.mat'), 'T_s5', 's3');
fprintf('Stage 3 DONE in %.1f s: %d runs, err=[%.2f, %.2f] uV, T6_ictm=%.2f uV, agreeAll=%d\n', ...
    t3_s, s3.runs, s3.min_err_uV, s3.max_err_uV, s3.t6_ictm_uV, s3.clearance_agree_all);

%% === STAGE 4: Power Path + 8-Controller Power Electronics (T6) ===
fprintf('\n=== [Stage 4.1] Power Path transient on SITRA_S5_Physical.slx ===\n');
mdl = 'SITRA_S5_Physical';
if ~bdIsLoaded(mdl), load_system(mdl); end
S5 = S5_physical_params();
seq = [0    0 0 0
       0.25 1 0 0
       0.35 0 0 0
       0.37 0 1 0
       0.47 0 0 0
       0.49 0 0 1
       0.59 0 0 0
       0.62 1 1 0
       0.64 0 0 0];
S5.hwGates  = seq;
S5.stopTime = 0.7;
S5.maxStep  = 5e-4;
assignin('base', 'S5', S5);
set_param([mdl '/Traffic_Equivalent_Circuit'], 'Commented', 'on');
set_param([mdl '/Power_Path'], 'Commented', 'off');
tic;
outP = sim(mdl, 'ReturnWorkspaceOutputs', 'on');
tPower = toc;
set_param([mdl '/Traffic_Equivalent_Circuit'], 'Commented', 'off');

tp   = outP.S5_vBus.time(:);
vBus = outP.S5_vBus.signals.values(:);
vDC  = outP.S5_vDC.signals.values(:);
iCh  = outP.S5_iCh.signals.values;
st   = tp > S5.par.t_blank;
pp.dc_link_V = mean(vDC(st));
pp.bus_mean_V = mean(vBus(st));
pp.bus_min_V  = min(vBus(st));
pp.bus_max_V  = max(vBus(st));
pp.dual_conduction_samples = sum(sum(abs(iCh) > 1e-3, 2) > 1);
pp.sim_time_s = tPower;
fprintf('Power path: Vdc=%.2f V | Vbus mean/min/max = %.2f / %.2f / %.2f V | dual=%d | t=%.1f s\n', ...
    pp.dc_link_V, pp.bus_mean_V, pp.bus_min_V, pp.bus_max_V, pp.dual_conduction_samples, tPower);

% Save power-path transient CSV & figure
fidP = fopen(fullfile(dataDir, 'fig_s4_power_path_transient.csv'), 'w');
fprintf(fidP, 'Time_s,Vdc_V,Vbus_V,iCh1_A,iCh2_A,iCh3_A\n');
stepIdx = 1:max(1, floor(numel(tp)/2000)):numel(tp);
for k = stepIdx
    fprintf(fidP, '%.6f,%.4f,%.4f,%.5f,%.5f,%.5f\n', tp(k), vDC(k), vBus(k), iCh(k,1), iCh(k,2), iCh(k,3));
end
fclose(fidP);

h = figure('Visible','off','Position',[60 60 980 540]);
tiledlayout(2,1,'TileSpacing','compact','Padding','compact');
nexttile;
plot(tp, vDC, 'Color',[0.494 0.184 0.557], 'LineWidth',1.3, 'DisplayName','DC Link V_{dc}'); hold on;
plot(tp, vBus, 'Color',[0.000 0.447 0.741], 'LineWidth',1.4, 'DisplayName','24 V Regulated Bus');
yline(24.0, '--k', 'LineWidth',0.9, 'DisplayName','24 V Reference');
hold off; grid on; box on; ylabel('Voltage [V]'); legend('Location','east');
text(0.01,0.90,'(a)','Units','normalized','FontWeight','bold');
nexttile;
plot(tp, iCh(:,1), 'Color',[0.000 0.447 0.741], 'LineWidth',1.2, 'DisplayName','Ch 1 (B1)'); hold on;
plot(tp, iCh(:,2), 'Color',[0.851 0.325 0.098], 'LineWidth',1.2, 'DisplayName','Ch 2 (B2)');
plot(tp, iCh(:,3), 'Color',[0.200 0.600 0.302], 'LineWidth',1.2, 'DisplayName','Ch 3 (B3)');
hold off; grid on; box on; xlabel('Time [s]'); ylabel('Channel Current [A]'); legend('Location','northeast');
text(0.01,0.90,'(b)','Units','normalized','FontWeight','bold');
save_pub_fig(h, fullfile(figDir, 'fig_s4_power_path_transient'));

fprintf('\n=== [Stage 4.2] run_ictm_tetris_electrical_suite (8 ctrl) ===\n');
T_elec = run_ictm_tetris_electrical_suite();
writetable(T_elec, fullfile(dataDir, 'ictm_tetris_electrical_suite_8ctrl.csv'));

fprintf('\n=== [Stage 4.3] run_power_electronics_5ctrl_plots (extended to 8 ctrl) ===\n');
run(fullfile(rootDir, 'run_power_electronics_5ctrl_plots.m'));
close all;
copyfile(fullfile(rootDir, 'Results', 'power_electronics', 'pe_8ctrl_summary.csv'), ...
    fullfile(dataDir, 'pe_8ctrl_summary.csv'));
copyfile(fullfile(rootDir, 'Results', 'power_electronics', 'PE7_controller_electrical_comparison_8ctrl.png'), ...
    fullfile(figDir, 'fig_s4_pe7_8ctrl.png'));
copyfile(fullfile(rootDir, 'Results', 'power_electronics', 'PE6_kcl_residuals_8ctrl.png'), ...
    fullfile(figDir, 'fig_s4_pe6_kcl_8ctrl.png'));
copyfile(fullfile(dataDir, 'pe_8ctrl_summary.csv'), fullfile(dataDir, 'fig_s4_pe7_8ctrl.csv'));

% Also compute per-controller T6 Simulink integrated queue (Part D for 5 supported, bl_simulate for all 8 marked honestly)
peTbl = readtable(fullfile(dataDir, 'pe_8ctrl_summary.csv'));
pdMat = load(fullfile(dataDir, 'stage2_data.mat'));
pdRes = pdMat.pd.Results;
p4 = struct();
ctrls8 = {'SITRA','Webster','Actuated','MaxPressure','SOTL','CycleMP','CapBP','ICTMTetris'};
pCfg = bl_config(); netCfg = createNetwork(); scnCfg = bl_scenarios(pCfg);
A6 = bl_make_arrivals(scnCfg(6), pCfg, 0);
for c = 1:numel(ctrls8)
    cn = ctrls8{c};
    rT6 = bl_simulate(cn, A6, pCfg, netCfg);
    rowIdx = find(contains(peTbl.Controller, strrep(cn,'ICTMTetris','ICTM-Tetris')) | contains(peTbl.Controller, strrep(cn,'MaxPressure','Max-Pressure')), 1);
    if isempty(rowIdx), rowIdx = c; end
    mqSim = NaN;
    if isfield(pdRes, cn), mqSim = pdRes.(cn).averageQueue; end
    p4.(cn) = struct( ...
        'peak_sumVc_V',      peTbl.PeakSumVc_V(rowIdx), ...
        'mean_sumVc_V',      peTbl.MeanSumVc_V(rowIdx), ...
        'peak_energy_J',     peTbl.PeakStoredEnergy_J(rowIdx), ...
        'switch_events',     peTbl.GateSwitchEvents(rowIdx), ...
        'conduction_loss_J', peTbl.CumConductionLoss_J(rowIdx), ...
        'mean_queue_veh',    mean(sum(rT6.qHist(:,1:3), 2)), ...
        'mean_queue_simulink_5ctrl_veh', mqSim, ...
        'valid_samples',     numel(rT6.tVec));
end

save(fullfile(dataDir, 'stage4_data.mat'), 'pp', 'T_elec', 'peTbl', 'p4', 'tp', 'vDC', 'vBus', 'iCh');
fprintf('\n=== Stage 3 & 4 COMPLETE ===\n');
end

function save_pub_fig(h, basePath)
try theme(h, 'light'); catch; end
set(h, 'Color', 'w');
savefig(h, [basePath '.fig']);
exportgraphics(h, [basePath '.png'], 'Resolution', 300, 'BackgroundColor', 'white');
close(h);
end
