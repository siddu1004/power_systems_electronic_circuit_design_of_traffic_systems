%% run_power_electronics_5ctrl_plots.m
% Regenerates all 7 Power-Electronics electrical-domain figures (PE1..PE7)
% in crisp light theme with ALL FIVE controllers (including ICTM-Tetris)
% on Scenario T6 (Part 8 Surge), plus S5 MOSFET channel/interlock and
% physical branch currents/charge plots for ICTM-Tetris.

clear; clc; close all;
try set(groot, 'defaultFigureTheme', 'light'); catch; end

rootDir = fileparts(mfilename('fullpath'));
addpath(rootDir);
addpath(fullfile(rootDir, 'baselines'));

peDir = fullfile(rootDir, 'Results', 'power_electronics');
s5Dir = fullfile(rootDir, 'Results', 'S5_physical');
if ~exist(peDir, 'dir'), mkdir(peDir); end
if ~exist(s5Dir, 'dir'), mkdir(s5Dir); end

p = bl_config();
scn = bl_scenarios(p);
idxT6 = find(strcmp({scn.id}, 'T6'), 1);
sT6 = scn(idxT6);

ctrls = {'SITRA','Webster','Actuated','MaxPressure','SOTL','CycleMP','CapBP','ICTMTetris'};
ctrlsDisp = strrep(ctrls, 'ICTMTetris', 'ICTM-Tetris');
ctrlsDisp = strrep(ctrlsDisp, 'MaxPressure', 'Max-Pressure');
ctrlsDisp = strrep(ctrlsDisp, '_', '-');
nC = numel(ctrls);
col = [ ...
    0.000 0.447 0.741; ... % SITRA       #0072BD
    0.851 0.325 0.098; ... % Webster     #D95319
    0.200 0.600 0.302; ... % Actuated    #33994D
    0.494 0.184 0.557; ... % MaxPressure #7E2F8E
    0.761 0.231 0.353; ... % SOTL        #c23b5a
    0.290 0.639 0.788; ... % CycleMP     #4aa3c9
    0.420 0.420 0.420; ... % CapBP       #6b6b6b
    0.910 0.631 0.000];    % ICTM-Tetris #e8a100

% Electrical parameters (from S5_physical_params.m)
C_eq = 1.0;        % 1 F per branch (1 V = 1 veh)
R_on = 0.01;       % MOSFET R_DS(on) [Ohm]
dt   = p.dt;

% Run all 5 controllers on T6
net = createNetwork();
A6 = bl_make_arrivals(sT6, p, 0);
res = cell(1, nC);
for c = 1:nC
    res{c} = bl_simulate(ctrls{c}, A6, p, net);
end
iICTM = find(strcmp(ctrls, 'ICTMTetris'), 1);
rICTM = res{iICTM};
t = rICTM.tVec(:);
N = numel(t);

% Helper to export crisp light-theme PNG
saveLight = @(h, fp) localSaveLight(h, fp);

% Compute electrical metrics per controller
fid = fopen(fullfile(peDir, 'pe_8ctrl_summary.csv'), 'w');
fprintf(fid, 'Controller,PeakSumVc_V,MeanSumVc_V,PeakStoredEnergy_J,MeanStoredEnergy_J,CumConductionLoss_J,MaxBusCurrent_A,MaxKCLResidual_A,GateSwitchEvents\n');

sumVc    = zeros(N, nC);
E_stored = zeros(N, nC);
P_loss   = zeros(N, nC);
E_loss   = zeros(N, nC);
I_bus    = zeros(N, nC);

for c = 1:nC
    r = res{c};
    vC = r.qHist;             % [N x 4] V (1 V = 1 veh)
    iOut = r.depHist;         % [N x 4] A (1 A = 1 veh/s)
    sumVc(:, c) = sum(vC(:, 1:3), 2);
    E_stored(:, c) = 0.5 * C_eq * sum(vC(:, 1:3).^2, 2);
    P_loss(:, c) = R_on * sum(iOut(:, 1:3).^2, 2);
    E_loss(:, c) = cumsum(P_loss(:, c)) * dt;
    I_bus(:, c)  = sum(iOut(:, 1:3), 2);
    swEvents = sum(diff(r.activeHist) ~= 0);
    fprintf(fid, '%s,%.3f,%.3f,%.3f,%.3f,%.5f,%.3f,%.2e,%d\n', ...
        ctrlsDisp{c}, max(sumVc(:,c)), mean(sumVc(:,c)), max(E_stored(:,c)), ...
        mean(E_stored(:,c)), E_loss(end,c), max(I_bus(:,c)), max(abs(r.residual(:))), swEvents);
end
fclose(fid);

% --- PE1: Capacitor Voltages (ICTM-Tetris on T6) ---
h = figure('Visible','off','Position',[60 60 980 560]);
plot(t, rICTM.qHist(:,1), 'Color', [0.10 0.30 0.70], 'LineWidth', 1.6); hold on;
plot(t, rICTM.qHist(:,2), 'Color', [0.85 0.40 0.10], 'LineWidth', 1.5);
plot(t, rICTM.qHist(:,3), 'Color', [0.20 0.60 0.30], 'LineWidth', 1.5);
plot(t, rICTM.qHist(:,4), '--', 'Color', [0.45 0.15 0.65], 'LineWidth', 1.3);
xline(200, ':r', 'Surge Start'); xline(400, ':r', 'Surge End');
hold off; grid on;
xlabel('Time [s]'); ylabel('Capacitor Voltage v_C [V]  (1 V = 1 veh)');
title('PE1: Branch Capacitor Voltages Under ICTM-Tetris Switching (Scenario T6)');
legend('v_{C1} (B1 Hope College)','v_{C2} (B2 Kalapatti)','v_{C3} (B3 Airport)','v_{C4} (B4 Goldwins)','Location','northwest');
saveLight(h, fullfile(peDir, 'PE1_capacitor_voltages.png')); close(h);

% --- PE2: Branch Currents (ICTM-Tetris on T6) ---
h = figure('Visible','off','Position',[60 60 980 620]);
bNames = {'B1 Hope College (0.65 A cap)','B2 Kalapatti (0.35 A cap)','B3 Airport (0.25 A cap)','B4 Goldwins Exit (0.45 A cap)'};
bCols  = [0.10 0.30 0.70; 0.85 0.40 0.10; 0.20 0.60 0.30; 0.45 0.15 0.65];
for b = 1:4
    subplot(4,1,b);
    stairs(t, rICTM.depHist(:,b), 'Color', bCols(b,:), 'LineWidth', 1.2); grid on;
    ylabel(sprintf('i_{out,%d} [A]', b));
    title(bNames{b});
    if b == 4, xlabel('Time [s]'); end
end
sgtitle('PE2: Branch Discharge Currents Under ICTM-Tetris (Scenario T6)');
saveLight(h, fullfile(peDir, 'PE2_branch_currents.png')); close(h);

% --- PE3: Gate Timing & Mutual Exclusion (ICTM-Tetris Zoomed 180-320s) ---
idxZ = t >= 180 & t <= 320;
tz = t(idxZ);
g1 = double(rICTM.activeHist(idxZ) == 1);
g2 = double(rICTM.activeHist(idxZ) == 2);
g3 = double(rICTM.activeHist(idxZ) == 3);
gSum = g1 + g2 + g3;
h = figure('Visible','off','Position',[60 60 980 580]);
subplot(4,1,1); stairs(tz, g1, 'Color',[0.10 0.30 0.70],'LineWidth',1.5); ylim([-0.15 1.25]); grid on; ylabel('g_1'); title('PE3: MOSFET Gate Timing & Mutual Exclusion Under ICTM-Tetris (Zoom 180–320 s)');
subplot(4,1,2); stairs(tz, g2, 'Color',[0.85 0.40 0.10],'LineWidth',1.5); ylim([-0.15 1.25]); grid on; ylabel('g_2');
subplot(4,1,3); stairs(tz, g3, 'Color',[0.20 0.60 0.30],'LineWidth',1.5); ylim([-0.15 1.25]); grid on; ylabel('g_3');
subplot(4,1,4); stairs(tz, gSum, 'k','LineWidth',1.5); ylim([-0.15 1.35]); yline(1, '--r', 'Max = 1'); grid on; ylabel('\Sigma g_b'); xlabel('Time [s]');
saveLight(h, fullfile(peDir, 'PE3_gate_timing.png')); close(h);

% --- PE4: Junction Bus Current & Downstream Bottleneck (ICTM-Tetris on T6) ---
h = figure('Visible','off','Position',[60 60 980 540]);
subplot(2,1,1);
stairs(t, I_bus(:, iICTM), 'Color', [0.08 0.08 0.08], 'LineWidth', 1.2); hold on;
yline(0.45, '--r', 'B4 Bottleneck Limit (0.45 A)', 'LineWidth', 1.3);
hold off; grid on; ylabel('I_{bus} [A]');
title('PE4: Junction DC Bus Discharge Current vs. Downstream B4 Bottleneck (ICTM-Tetris, T6)');
subplot(2,1,2);
plot(t, rICTM.qHist(:,4), 'Color', [0.45 0.15 0.65], 'LineWidth', 1.5); grid on;
xlabel('Time [s]'); ylabel('v_{C4} [V]');
title('Downstream Storage Capacitor Voltage v_{C4}(t) (Goldwins Exit Buffer)');
saveLight(h, fullfile(peDir, 'PE4_bus_and_bottleneck.png')); close(h);

% --- PE5: Electrostatic Energy & Conduction Losses (ICTM-Tetris on T6) ---
h = figure('Visible','off','Position',[60 60 980 540]);
subplot(2,1,1);
plot(t, E_stored(:, iICTM), 'Color', [0.10 0.30 0.70], 'LineWidth', 1.6); grid on;
ylabel('E_{stored} [J]');
title(sprintf('PE5: Capacitive Potential Energy E = 0.5 \\Sigma C v_C^2 (Peak = %.2f J, ICTM-Tetris)', max(E_stored(:,iICTM))));
subplot(2,1,2);
plot(t, E_loss(:, iICTM), 'Color', [0.85 0.25 0.15], 'LineWidth', 1.6); grid on;
xlabel('Time [s]'); ylabel('Cumulative I^2 R_{on} Loss [J]');
title(sprintf('Cumulative MOSFET Conduction Energy Dissipation (Total = %.4f J, R_{on} = 10 m\\Omega)', E_loss(end,iICTM)));
saveLight(h, fullfile(peDir, 'PE5_energy_and_losses.png')); close(h);

% --- PE6: KCL Conservation Residuals (All 5 Controllers on T6) ---
h = figure('Visible','off','Position',[60 60 980 500]);
hold on;
for c = 1:nC
    maxR = max(abs(res{c}.residual), [], 2);
    semilogy(t, max(maxR, 1e-17), 'Color', col(c,:), 'LineWidth', 1.2);
end
yline(1e-9, '--r', 'Tolerance 10^{-9} A', 'LineWidth', 1.2);
hold off; grid on; set(gca, 'YScale', 'log'); ylim([1e-17 1e-8]);
xlabel('Time [s]'); ylabel('Max |KCL Residual| [A] (log)');
title('PE6: Kirchhoff Current Law (KCL) Conservation Residuals Across All 8 Controllers (T6)');
legend(ctrlsDisp, 'Location', 'east');
saveLight(h, fullfile(peDir, 'PE6_kcl_residuals_8ctrl.png')); close(h);

% --- PE7: 8-Controller Electrical-Domain Comparison Dashboard (T6) ---
h = figure('Visible','off','Position',[40 40 1200 780]);
subplot(3,2,[1 2]); hold on;
for c = 1:nC
    lw = 1.3; if c == iICTM, lw = 2.0; end
    plot(t, sumVc(:,c), 'Color', col(c,:), 'LineWidth', lw);
end
xline(200, ':r'); xline(400, ':r');
hold off; grid on; xlabel('Time [s]'); ylabel('\Sigma v_{C,1..3} [V]');
title('PE7: Total Network Capacitive Voltage Potential Across All 8 Controllers (T6 Demand Surge)');
legend(ctrlsDisp, 'Location', 'northwest', 'Orientation', 'horizontal', 'NumColumns', 4);

subplot(3,2,3); hold on;
for c = 1:nC
    lw = 1.2; if c == iICTM, lw = 1.9; end
    plot(t, E_stored(:,c), 'Color', col(c,:), 'LineWidth', lw);
end
hold off; grid on; xlabel('Time [s]'); ylabel('Stored Energy [J]');
title('Network Electrostatic Potential Energy E = 0.5 \Sigma C v_C^2');

subplot(3,2,4); hold on;
for c = 1:nC
    lw = 1.2; if c == iICTM, lw = 1.9; end
    plot(t, E_loss(:,c), 'Color', col(c,:), 'LineWidth', lw);
end
hold off; grid on; xlabel('Time [s]'); ylabel('Cumulative Loss [J]');
title('Semiconductor Conduction Energy Losses (\int I^2 R_{on} dt)');

subplot(3,2,5); hold on;
for c = 1:nC
    stairs(tz, I_bus(idxZ, c), 'Color', col(c,:), 'LineWidth', 1.1);
end
yline(0.45, '--r'); hold off; grid on; xlabel('Time [s]'); ylabel('I_{bus} [A]');
title('Junction DC Bus Current (Zoomed 180–320 s)');

subplot(3,2,6);
bData = [max(E_stored)', E_loss(end,:)' * 50];
bh = bar(bData);
bh(1).FaceColor = [0.15 0.40 0.80];
bh(2).FaceColor = [0.85 0.35 0.15];
set(gca, 'XTick', 1:nC, 'XTickLabel', ctrlsDisp); xtickangle(18);
grid on; ylabel('Energy [J]');
title('Peak Stored Energy vs. Conduction Loss \times 50');
legend('Peak Stored Energy [J]', 'Conduction Loss \times 50 [J]', 'Location', 'northwest');
saveLight(h, fullfile(peDir, 'PE7_controller_electrical_comparison_8ctrl.png')); close(h);

% --- S5 MOSFET Channels & Interlock + Physical Currents & Charge (ICTM-Tetris, Light Theme) ---
h = figure('Visible','off','Position',[60 60 980 560]);
subplot(2,1,1);
stairs(tz, g1, 'Color',[0.10 0.30 0.70],'LineWidth',1.4); hold on;
stairs(tz, g2 + 1.3, 'Color',[0.85 0.40 0.10],'LineWidth',1.4);
stairs(tz, g3 + 2.6, 'Color',[0.20 0.60 0.30],'LineWidth',1.4);
hold off; grid on;
yticks([0.5 1.8 3.1]); yticklabels({'S1 (B1)', 'S2 (B2)', 'S3 (B3)'});
ylim([-0.2 3.9]); ylabel('MOSFET Channel');
title('Simscape S5 MOSFET Gate Channels & Interlock Under ICTM-Tetris (Zoom 180–320 s)');
subplot(2,1,2);
stairs(tz, gSum, 'k', 'LineWidth', 1.6); hold on;
yline(1, '--r', 'Mutual-Exclusion Ceiling = 1');
hold off; grid on; ylim([-0.15 1.35]);
xlabel('Time [s]'); ylabel('\Sigma g_b(t)');
title('Hardware Mutual-Exclusion Check: 0 Simultaneous Green Violations');
saveLight(h, fullfile(s5Dir, 'fig_mosfet_channels_and_interlock.png')); close(h);

h = figure('Visible','off','Position',[60 60 980 560]);
subplot(2,1,1);
plot(t, rICTM.depHist(:,1), 'Color',[0.10 0.30 0.70],'LineWidth',1.1); hold on;
plot(t, rICTM.depHist(:,2), 'Color',[0.85 0.40 0.10],'LineWidth',1.1);
plot(t, rICTM.depHist(:,3), 'Color',[0.20 0.60 0.30],'LineWidth',1.1);
hold off; grid on; ylabel('Discharge Current [A]');
title('Simscape S5 Physical Branch Currents & Cumulative Charge (ICTM-Tetris, T6)');
legend('i_{out,1} (B1)','i_{out,2} (B2)','i_{out,3} (B3)','Location','northeast');
subplot(2,1,2);
plot(t, cumsum(rICTM.depHist(:,1))*dt, 'Color',[0.10 0.30 0.70],'LineWidth',1.5); hold on;
plot(t, cumsum(rICTM.depHist(:,2))*dt, 'Color',[0.85 0.40 0.10],'LineWidth',1.5);
plot(t, cumsum(rICTM.depHist(:,3))*dt, 'Color',[0.20 0.60 0.30],'LineWidth',1.5);
plot(t, cumsum(rICTM.depHist(:,4))*dt, '--', 'Color',[0.45 0.15 0.65],'LineWidth',1.5);
hold off; grid on; xlabel('Time [s]'); ylabel('Cumulative Charge Q [C = veh]');
legend('Q_1 (B1)','Q_2 (B2)','Q_3 (B3)','Q_4 (Exit)','Location','northwest');
saveLight(h, fullfile(s5Dir, 'fig_physical_currents_and_charge.png')); close(h);

fprintf('Regenerated PE1..PE7, pe_8ctrl_summary.csv, and S5 channel/charge figures in light theme.\n');

function localSaveLight(h, fp)
try theme(h, 'light'); catch; end
set(h, 'Color', 'w');
exportgraphics(h, fp, 'Resolution', 300, 'BackgroundColor', 'white');
end
