function run_stage2_finalize()
%RUN_STAGE2_FINALIZE  Package Stage 2 outputs produced by run_stage2_equiv.
clearvars; close all;
try set(groot, 'defaultFigureTheme', 'light'); catch; end
set(groot, 'defaultFigureVisible', 'off');

thisDir = fileparts(mfilename('fullpath'));
jfDir   = fileparts(thisDir);
rootDir = fileparts(fileparts(jfDir));
cd(rootDir);
dataDir = fullfile(jfDir, 'data');
figDir  = fullfile(jfDir, 'figures');

pb = load(fullfile(rootDir, 'Results', 'PartB_Electrical_Validation', 'PartB_Results.mat'));
pc = load(fullfile(rootDir, 'Results', 'PartC_Deadtime_Validation', 'PartC_Results.mat'));
pd = load(fullfile(rootDir, 'Results', 'PartD_Integrated_Validation', 'PartD_AllControllers.mat'));

copyfile(fullfile(rootDir, 'Results', 'PartD_Integrated_Validation', 'PartD_Summary.csv'), ...
    fullfile(dataDir, 'PartD_Summary_5ctrl_simulink.csv'));

maxEqVeh = pb.PartB.maxVoltageError;
maxKclA  = pb.PartB.maxCurrentError;
fns = fieldnames(pd.Results);
for k = 1:numel(fns)
    rk = pd.Results.(fns{k});
    maxEqVeh = max(maxEqVeh, rk.voltageError);
    maxKclA  = max(maxKclA,  rk.currentError);
end

tC = pc.PartC.time; reqC = pc.PartC.requestedGates; actC = pc.PartC.actualGates;
s2.max_equivalence_error_veh = maxEqVeh;
s2.max_kcl_residual_A        = maxKclA;
s2.max_b4_error_A            = pb.PartB.maxB4Error;
s2.partB_pass                = logical(pb.PartB.PASS);
s2.deadtime_max_simultaneous = pc.PartC.maxSimultaneousGates;
s2.partC_pass                = logical(pc.PartC.PASS);
s2.partD_pass                = logical(pd.overallPASS);
s2.partD_summary             = pd.Summary;
save(fullfile(dataDir, 'stage2_data.mat'), 's2', 'tC', 'reqC', 'actC', 'pd');

% Dead-time 5 us figure + CSV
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

% Part D equivalence figure (ICTM-Tetris Vcap vs Q)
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

fprintf('=== Stage 2 FINALIZED (eqErr=%.3e veh, kclErr=%.3e A, deadtimeMaxSim=%d) ===\n', ...
    maxEqVeh, maxKclA, s2.deadtime_max_simultaneous);
end

function save_pub_fig(h, basePath)
try theme(h, 'light'); catch; end
set(h, 'Color', 'w');
savefig(h, [basePath '.fig']);
exportgraphics(h, [basePath '.png'], 'Resolution', 300, 'BackgroundColor', 'white');
close(h);
end
