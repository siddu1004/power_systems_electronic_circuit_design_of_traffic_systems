function run_stage2_equiv()
%RUN_STAGE2_EQUIV  Stage 2: Re-export all 8 controllers + Part B, C, D.
clearvars; close all;
try set(groot, 'defaultFigureTheme', 'light'); catch; end
set(groot, 'defaultFigureVisible', 'off');

thisDir = fileparts(mfilename('fullpath'));
jfDir   = fileparts(thisDir);
rootDir = fileparts(fileparts(jfDir));
cd(rootDir);
addpath(rootDir);
addpath(fullfile(rootDir, 'baselines'));

dataDir = fullfile(jfDir, 'data');
figDir  = fullfile(jfDir, 'figures');
expT6   = fullfile(rootDir, 'Results', 'T6_Simulink_Exports');
expAll  = fullfile(dataDir, 'simulink_exports');
if ~exist(expT6,  'dir'), mkdir(expT6);  end
if ~exist(expAll, 'dir'), mkdir(expAll); end

ctrls = {'SITRA','Webster','Actuated','MaxPressure','SOTL','CycleMP','CapBP','ICTMTetris'};
p   = bl_config();
net = createNetwork();
scn = bl_scenarios(p);

%% 2.1 Export all 8 controllers on T6, T5, T7, T8, T9, T10, T11, T14
targetIds  = {'T5','T6','T7','T8','T9','T10','T11','T14'};
targetSeed = [0,   0,   101, 101, 101, 101,  101,  101];
fprintf('\n=== [Stage 2.1] Exporting gate sequences for 8 controllers x 8 scenarios ===\n');
fidExp = fopen(fullfile(dataDir, 'stage2_export_manifest.csv'), 'w');
fprintf(fidExp, 'Scenario,Controller,Seed,Samples,SwitchEvents,GateViolations,MaxKCL_A,File\n');
for si = 1:numel(targetIds)
    sId = targetIds{si};
    idx = find(strcmp({scn.id}, sId), 1);
    s   = scn(idx);
    pp  = p;
    if isfield(s,'q0') && ~isempty(s.q0), pp.q0 = s.q0; else, pp.q0 = zeros(1,4); end
    if isfield(s,'events'), pp.events = s.events; else, pp.events = []; end
    A = bl_make_arrivals(s, pp, targetSeed(si));
    if ~isempty(pp.events), A = bl_inject('apply_demand', A, pp.events); end
    netRun = net;
    if ~isempty(pp.events), netRun = bl_inject('apply_network', netRun, pp.events); end
    for c = 1:numel(ctrls)
        name = ctrls{c};
        R = bl_simulate(name, A, pp, netRun);
        fpAll = fullfile(expAll, sprintf('%s_%s.mat', name, sId));
        bl_export_for_simulink(R, fpAll);
        if strcmp(sId, 'T6')
            fpT6 = fullfile(expT6, sprintf('%s_T6.mat', name));
            bl_export_for_simulink(R, fpT6);
        end
        swEv = sum(diff(R.activeHist) ~= 0);
        gViol = sum(sum(R.gates, 2) > 1);
        fprintf(fidExp, '%s,%s,%d,%d,%d,%d,%.3e,%s\n', ...
            sId, name, targetSeed(si), numel(R.tVec), swEv, gViol, max(abs(R.residual(:))), fpAll);
    end
end
fclose(fidExp);
fprintf('Exported 64 MAT files (8 controllers x 8 scenarios); refreshed Results/T6_Simulink_Exports.\n');

%% 2.2 Run Part B (KCL / capacitor consistency)
fprintf('\n=== [Stage 2.2] Running run_part_b.m ===\n');
run(fullfile(rootDir, 'run_part_b.m'));
close all;
pb = load(fullfile(rootDir, 'Results', 'PartB_Electrical_Validation', 'PartB_Results.mat'));
maxVoltErr = pb.PartB.maxVoltageError;
maxCurrErr = pb.PartB.maxCurrentError;
maxB4Err   = pb.PartB.maxB4Error;
partBPass  = pb.PartB.PASS;
fprintf('Part B: PASS=%d | maxVoltErr=%.3e V | maxCurrErr=%.3e A | maxB4Err=%.3e A\n', ...
    partBPass, maxVoltErr, maxCurrErr, maxB4Err);

%% 2.3 Run Part C (5 us dead-time interlock)
fprintf('\n=== [Stage 2.3] Running run_part_c.m ===\n');
run(fullfile(rootDir, 'run_part_c.m'));
close all;
pc = load(fullfile(rootDir, 'Results', 'PartC_Deadtime_Validation', 'PartC_Results.mat'));
if isfield(pc, 'PartC')
    dtMaxSim  = pc.PartC.maxSimultaneousGates;
    partCPass = pc.PartC.PASS;
    tC = pc.PartC.time; reqC = pc.PartC.requestedGates; actC = pc.PartC.actualGates;
else
    dtMaxSim = NaN; partCPass = false; tC = []; reqC = []; actC = [];
end
fprintf('Part C: PASS=%d | maxSimultaneous=%d\n', partCPass, dtMaxSim);

%% 2.4 Run Part D (5-controller integrated Simulink model — fixed 5-input selector)
fprintf('\n=== [Stage 2.4] Running run_part_d_integrated.m (5 supported controllers) ===\n');
run(fullfile(rootDir, 'run_part_d_integrated.m'));
close all;
pd = load(fullfile(rootDir, 'Results', 'PartD_Integrated_Validation', 'PartD_AllControllers.mat'));
copyfile(fullfile(rootDir, 'Results', 'PartD_Integrated_Validation', 'PartD_Summary.csv'), ...
    fullfile(dataDir, 'PartD_Summary_5ctrl_simulink.csv'));

% Compute worst equivalence error & KCL across Part B + Part D
maxEqVeh = maxVoltErr;
maxKclA  = maxCurrErr;
fns = fieldnames(pd.Results);
for k = 1:numel(fns)
    rk = pd.Results.(fns{k});
    maxEqVeh = max(maxEqVeh, rk.voltageError);
    maxKclA  = max(maxKclA,  rk.currentError);
end

% Save Stage 2 summary MAT + CSV
s2.max_equivalence_error_veh = maxEqVeh;
s2.max_kcl_residual_A        = maxKclA;
s2.max_b4_error_A            = maxB4Err;
s2.partB_pass                = logical(partBPass);
s2.deadtime_max_simultaneous = dtMaxSim;
s2.partC_pass                = logical(partCPass);
s2.partD_pass                = logical(pd.overallPASS);
s2.partD_summary             = pd.Summary;
save(fullfile(dataDir, 'stage2_data.mat'), 's2', 'tC', 'reqC', 'actC', 'pd');

% Save Stage 2 clean figures (dead-time 5 us & Part D equivalence)
if ~isempty(tC)
    h = figure('Visible','off','Position',[60 60 980 540]);
    tUs = tC * 1e6;
    subplot(2,1,1);
    stairs(tUs, reqC(:,1), 'b-', 'LineWidth', 1.3); hold on;
    stairs(tUs, reqC(:,2)+1.3, 'Color',[0.85 0.33 0.10], 'LineWidth', 1.3);
    stairs(tUs, reqC(:,3)+2.6, 'Color',[0.20 0.60 0.30], 'LineWidth', 1.3);
    hold off; grid on; yticks([0.5 1.8 3.1]); yticklabels({'g_1 req','g_2 req','g_3 req'});
    ylim([-0.2 3.9]); xlim([0 max(tUs)]); ylabel('Requested');
    text(0.01, 0.90, '(a)', 'Units','normalized','FontWeight','bold');
    subplot(2,1,2);
    stairs(tUs, actC(:,1), 'b-', 'LineWidth', 1.3); hold on;
    stairs(tUs, actC(:,2)+1.3, 'Color',[0.85 0.33 0.10], 'LineWidth', 1.3);
    stairs(tUs, actC(:,3)+2.6, 'Color',[0.20 0.60 0.30], 'LineWidth', 1.3);
    hold off; grid on; yticks([0.5 1.8 3.1]); yticklabels({'g_1 out','g_2 out','g_3 out'});
    ylim([-0.2 3.9]); xlim([0 max(tUs)]); xlabel('Time [\mus]'); ylabel('Interlocked (5 \mus)');
    text(0.01, 0.90, '(b)', 'Units','normalized','FontWeight','bold');
    save_pub_fig(h, fullfile(figDir, 'fig_s2_deadtime_5us'));

    fid = fopen(fullfile(dataDir, 'fig_s2_deadtime_5us.csv'), 'w');
    fprintf(fid, 'Time_us,Req_g1,Req_g2,Req_g3,Act_g1,Act_g2,Act_g3,Sum_Act\n');
    for k = 1:numel(tUs)
        fprintf(fid, '%.1f,%g,%g,%g,%g,%g,%g,%g\n', tUs(k), reqC(k,1), reqC(k,2), reqC(k,3), ...
            actC(k,1), actC(k,2), actC(k,3), sum(actC(k,:)));
    end
    fclose(fid);
end

% Stage 2 Part D equivalence figure (SITRA & ICTM-Tetris Vcap vs Q)
rIK = pd.Results.ICTMTetris;
h = figure('Visible','off','Position',[60 60 980 540]);
subplot(2,1,1);
plot(rIK.time, sum(rIK.queue(:,1:3),2), 'Color',[0.00 0.45 0.74], 'LineWidth', 1.8, 'DisplayName','Discrete \Sigma q_{1..3} [veh]'); hold on;
plot(rIK.time, sum(rIK.Vcap(:,1:3),2),  '--', 'Color',[0.91 0.63 0.00], 'LineWidth', 1.6, 'DisplayName','Circuit \Sigma v_{C,1..3} [V]');
hold off; grid on; box on; ylabel('Queue / Voltage [veh = V]');
legend('Location','northwest');
text(0.01, 0.90, '(a)', 'Units','normalized','FontWeight','bold');
subplot(2,1,2);
errVec = max(abs(rIK.Vcap - rIK.queue), [], 2);
plot(rIK.time, errVec, 'Color',[0.76 0.23 0.35], 'LineWidth', 1.4, 'DisplayName','max|v_C - q| [V]');
grid on; box on; xlabel('Time [s]'); ylabel('Tracking Error [V]');
legend('Location','northeast');
text(0.01, 0.90, '(b)', 'Units','normalized','FontWeight','bold');
save_pub_fig(h, fullfile(figDir, 'fig_s2_partd_equivalence_ictm'));
fid = fopen(fullfile(dataDir, 'fig_s2_partd_equivalence_ictm.csv'), 'w');
fprintf(fid, 'Time_s,SumQ_veh,SumVc_V,MaxAbsErr_V\n');
for k = 1:numel(rIK.time)
    fprintf(fid, '%.2f,%.6f,%.6f,%.3e\n', rIK.time(k), sum(rIK.queue(k,1:3)), sum(rIK.Vcap(k,1:3)), errVec(k));
end
fclose(fid);

fprintf('\n=== Stage 2 COMPLETE (eqErr=%.3e veh, kclErr=%.3e A, deadtimeMaxSim=%g) ===\n', ...
    maxEqVeh, maxKclA, dtMaxSim);
end

function save_pub_fig(h, basePath)
try theme(h, 'light'); catch; end
set(h, 'Color', 'w');
savefig(h, [basePath '.fig']);
exportgraphics(h, [basePath '.png'], 'Resolution', 300, 'BackgroundColor', 'white');
close(h);
end
