function T_elec = run_ictm_tetris_electrical_suite()
%RUN_ICTM_TETRIS_ELECTRICAL_SUITE  Run all 5 controllers (incl. ICTM_Tetris)
%   through MATLAB Power-Path Simscape, KCL/dead-time checks, and Stage S6/S7
%   parasitics (ESR compensation & MOSFET thermal rise) on Scenario T6.
%
%   Saves:
%     Results/S5_physical/ictm_tetris_electrical_suite.csv
%     Results/S6_S7/S6_ICTM_Tetris_parasitics.png
%     Results/S6_S7/S7_ICTM_Tetris_thermal.png

here = fileparts(mfilename('fullpath'));
if isempty(here), here = pwd; end
addpath(here);
addpath(fullfile(here, 'baselines'));
addpath(fullfile(here, 'S6_S7_parasitics'));

try set(groot, 'defaultFigureTheme', 'light'); catch; end
p = bl_config();
net = createNetwork();
scn = bl_scenarios(p);
s6 = scn(6);  % T6 deterministic surge (0-600 s)
A_t6 = bl_make_arrivals(s6, p, 0);

ctrls = {'SITRA', 'Webster', 'Actuated', 'MaxPressure', 'SOTL', 'CycleMP', 'CapBP', 'ICTMTetris'};
nC = numel(ctrls);

avgQ       = zeros(nC, 1);
peakQ      = zeros(nC, 1);
peakB1     = zeros(nC, 1);
maxKCL     = zeros(nC, 1);
gateViol   = zeros(nC, 1);
numSwitch  = zeros(nC, 1);
maxESR_mV  = zeros(nC, 1);
compErr_mV = zeros(nC, 1);
degESR_mV  = zeros(nC, 1);
peakPcond  = zeros(nC, 1);
peakPsw    = zeros(nC, 1);
peakTj_C   = zeros(nC, 1);
simscapeErrV = zeros(nC, 1);
vBusMin    = zeros(nC, 1);
vBusMax    = zeros(nC, 1);

mdl = 'SITRA_S5_Physical';
if ~bdIsLoaded(mdl), load_system(mdl); end
S5_base = S5_physical_params();
set_param([mdl '/Power_Path'], 'Commented', 'on');

for c = 1:nC
    name = ctrls{c};
    R = bl_simulate(name, A_t6, p, net);
    S = bl_export_for_simulink(R);

    qTot = sum(R.qHist(:, 1:3), 2);
    avgQ(c)     = mean(qTot);
    peakQ(c)    = max(qTot);
    peakB1(c)   = max(R.qHist(:, 1));
    maxKCL(c)   = max(max(abs(R.residual)));
    gateViol(c) = sum(sum(R.gates, 2) > 1);
    numSwitch(c)= sum(diff(R.activeHist) ~= 0);

    % Stage S6 & S7 parasitics
    out_nom = sim_parasitic_circuit(A_t6, R.gates, false);
    out_deg = sim_parasitic_circuit(A_t6, R.gates, true);
    maxESR_mV(c)  = max(max(abs(out_nom.v_esr_drop))) * 1e3;
    degESR_mV(c)  = max(max(abs(out_deg.v_esr_drop))) * 1e3;
    compErr_mV(c) = max(max(abs(out_nom.v_term_comp - R.qHist))) * 1e3;
    peakPcond(c)  = max(max(out_nom.p_cond));
    peakPsw(c)    = max(max(out_nom.p_sw));
    peakTj_C(c)   = max(max(out_nom.t_junc));

    if strcmp(name, 'ICTMTetris')
        t = out_nom.tVec;
        outDir67 = fullfile(here, 'Results', 'S6_S7');
        if ~exist(outDir67, 'dir'), mkdir(outDir67); end

        f1 = figure('Visible', 'off', 'Position', [100 100 850 600]);
        subplot(2, 1, 1);
        plot(t, out_nom.v_term_raw(:, 1), 'r', 'LineWidth', 1.1); hold on;
        plot(t, out_nom.v_term_comp(:, 1), 'b--', 'LineWidth', 1.2);
        plot(t, R.qHist(:, 1), 'k:', 'LineWidth', 1.0);
        ylabel('Branch 1 Queue [V]'); grid on;
        legend('Raw Terminal (ESR + Leakage)', 'Compensated Sensor', 'Reference qRef');
        title('Stage S6 (ICTM-Tetris, T6): Capacitor Terminal Voltage & Active ESR Compensation');
        subplot(2, 1, 2);
        plot(t, out_nom.v_esr_drop(:, 1)*1e3, 'r', 'LineWidth', 1.1); hold on;
        plot(t, out_deg.v_esr_drop(:, 1)*1e3, 'm--', 'LineWidth', 1.1);
        ylabel('\Delta V_{ESR} [mV]'); xlabel('Time [s]'); grid on;
        legend('Nominal ESR (5 m\Omega)', 'Degraded EoL ESR (10 m\Omega)');
        title('ICTM-Tetris ESR Voltage Drop Under Dynamic Phase Switching');
        saveas(f1, fullfile(outDir67, 'S6_ICTM_Tetris_parasitics.png'));
        close(f1);

        f2 = figure('Visible', 'off', 'Position', [100 100 850 600]);
        subplot(2, 1, 1);
        plot(t, out_nom.p_cond(:, 1), 'b', 'LineWidth', 1.1); hold on;
        plot(t, out_nom.p_sw(:, 1), 'r', 'LineWidth', 1.1);
        ylabel('Power [W]'); grid on;
        legend('Conduction Loss P_{cond}', 'Switching Loss P_{sw}');
        title('Stage S7 (ICTM-Tetris, T6): MOSFET Dynamic Power Dissipation (Branch 1)');
        subplot(2, 1, 2);
        plot(t, out_nom.t_junc(:, 1), 'r', 'LineWidth', 1.2); hold on;
        yline(out_nom.params.T_j_max, 'k--', 'Max Silicon Limit (150 ^\circC)');
        yline(out_nom.params.T_ambient, 'g:', 'Ambient (40 ^\circC)');
        ylabel('T_{junction} [^\circC]'); xlabel('Time [s]'); grid on;
        legend('Junction Temp T_j', 'Silicon Limit', 'Cabinet Ambient');
        title('ICTM-Tetris MOSFET Junction Thermal Equilibrium (TO-263 / D2PAK Model)');
        saveas(f2, fullfile(outDir67, 'S7_ICTM_Tetris_thermal.png'));
        close(f2);
    end

    % Run full Simscape S5 with Power_Path ON
    S5 = S5_base;
    t0 = S.arrivals(1, 1);
    N = size(S.qRef, 1);
    tSpan = (0:N-1)';
    S5.arrivals = [S.arrivals(:, 1) - t0, S.arrivals(:, 2:end)];
    S5.gates    = [S.gates(:, 1) - t0,    S.gates(:, 2:end)];
    S5.hwGates  = S5.gates;
    S5.vC0      = zeros(1, 4);
    S5.capB     = [tSpan, repmat(net.capacity, N, 1)];
    S5.q4max    = 1e9;
    S5.stopTime = N - 1;
    S5.maxStep  = 0.05;
    assignin('base', 'S5', S5);

    out = sim(mdl, 'ReturnWorkspaceOutputs', 'on');
    vC = out.S5_vC.signals.values(1:N, :);
    qRef = S.qRef(:, 2:5);
    simscapeErrV(c) = max(max(abs(vC - qRef)));
    if isprop(out, 'S5_vBus') || isfield(out, 'S5_vBus')
        vb = out.S5_vBus.signals.values;
        vBusMin(c) = min(vb);
        vBusMax(c) = max(vb);
    else
        vBusMin(c) = NaN;
        vBusMax(c) = NaN;
    end
    fprintf('[Elec Suite] %-12s | AvgQ=%.2f | PeakQ=%.2f | KCL=%.2e | S5Err=%.2e V | ESR=%.2f mV | Tj=%.2f C\n', ...
        name, avgQ(c), peakQ(c), maxKCL(c), simscapeErrV(c), maxESR_mV(c), peakTj_C(c));
end

set_param([mdl '/Power_Path'], 'Commented', 'on');

T_elec = table(ctrls(:), avgQ, peakQ, peakB1, maxKCL, gateViol, numSwitch, ...
    simscapeErrV, vBusMin, vBusMax, maxESR_mV, degESR_mV, compErr_mV, peakPcond, peakPsw, peakTj_C, ...
    'VariableNames', {'Controller', 'AvgQueue_veh', 'PeakQueue_veh', 'PeakB1_veh', ...
    'MaxKCL_A', 'GateViolations', 'SwitchEvents', 'SimscapeErr_V', 'VbusMin_V', 'VbusMax_V', ...
    'MaxESR_mV', 'DegESR_mV', 'CompErr_mV', 'PeakPcond_W', 'PeakPsw_W', 'PeakTj_C'});

outCsv = fullfile(here, 'Results', 'S5_physical', 'ictm_tetris_electrical_suite.csv');
writetable(T_elec, outCsv);
fprintf('Saved electrical suite CSV: %s\n', outCsv);
disp(T_elec);
end
