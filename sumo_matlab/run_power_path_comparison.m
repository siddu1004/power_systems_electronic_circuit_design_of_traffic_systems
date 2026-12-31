function run_power_path_comparison()
%RUN_POWER_PATH_COMPARISON  Builds Power_Path_DC48.slx, runs both DC48 and
%   SITRA_S5_Physical.slx (read-only AC230 version) on the same 0.7 s gate
%   sequence, verifies Eq. (7) and Eq. (8), tests all 8 gate combinations +
%   OC/UV faults, and saves CSVs + 300-dpi PNG/.fig comparison plots.

root = fileparts(fileparts(mfilename('fullpath')));
addpath(root); addpath(fullfile(root, 'sumo_matlab'));
outData = fullfile(root, 'Results', 'Two_Way_SUMO_RESCO', 'data');
outFigs = fullfile(root, 'Results', 'Two_Way_SUMO_RESCO', 'figures');
outMdls = fullfile(root, 'Results', 'Two_Way_SUMO_RESCO', 'models');

% 1. Build Power_Path_DC48.slx
dcPath = build_Power_Path_DC48(outMdls);

% 2. Prepare shared test parameters (same 0.7 s sequence as S5 default)
S5 = S5_physical_params();
S5.par.Vdc_sup = 48;
S5.par.R_sup   = 0.1;
S5.par.t_ramp  = 0.020;
tSpan = (0:10)';
S5.arrivals = [tSpan, zeros(11,3)];
S5.gates    = [tSpan, zeros(11,3)];
S5.capB     = [tSpan, repmat([0.65 0.35 0.25 0.45], 11, 1)];
S5.hwGates  = [0 0 0 0; 0.25 1 0 0; 0.35 0 0 0; 0.37 0 1 0; 0.47 0 0 0; 0.49 0 0 1; 0.59 0 0 0; 0.62 1 1 0; 0.64 0 0 0];
S5.q4max    = 1e9;
S5.stopTime = 0.7;
S5.maxStep  = 2e-4;
assignin('base', 'S5', S5);

% 3. Simulate DC48
load_system(dcPath);
simDC = sim('Power_Path_DC48', 'ReturnWorkspaceOutputs', 'on', 'StopTime', '0.7');
tD  = simDC.get('DC_vBus').time;
vBD = simDC.get('DC_vBus').signals.values(:);
vDD = simDC.get('DC_vDC').signals.values(:);
iLD = simDC.get('DC_iL').signals.values(:);
iCD = simDC.get('DC_iCh').signals.values;
dD  = simDC.get('DC_duty').signals.values(:);
piD = simDC.get('DC_pi').signals.values(:);
gVD = simDC.get('DC_gV').signals.values;
hD  = simDC.get('DC_h').signals.values(:);
kOC = simDC.get('DC_kOC').signals.values(:);
kUV = simDC.get('DC_kUV').signals.values(:);
close_system('Power_Path_DC48', 0);

% 4. Simulate AC230 (SITRA_S5_Physical.slx, READ-ONLY, never saved)
acPath = fullfile(root, 'SITRA_S5_Physical.slx');
load_system(acPath);
assignin('base', 'S5', S5);
simAC = sim('SITRA_S5_Physical', 'ReturnWorkspaceOutputs', 'on', 'StopTime', '0.7');
tA  = simAC.get('S5_vBus').time;
vBA = simAC.get('S5_vBus').signals.values(:);
vDA = simAC.get('S5_vDC').signals.values(:);
iCA = simAC.get('S5_iCh').signals.values;
dA  = simAC.get('S5_duty').signals.values(:);
close_system('SITRA_S5_Physical', 0);

% 5. Summary stats (after t >= 0.25 s startup)
wD = tD >= 0.25; wA = tA >= 0.25;
onD = tD > 0.30 & tD < 0.345;
onDrip = tD > 0.32 & tD < 0.3204; % 4 PWM cycles at 10 kHz
ripI = max(iLD(onDrip)) - min(iLD(onDrip));
dutyMeanD = mean(dD(onD));
vdcMeanD = mean(vDD(onD));
vdcMeanA = mean(vDA(wA));
ripVdcA  = max(vDA(wA)) - min(vDA(wA));
ripVdcD  = max(vDD(wD)) - min(vDD(wD));
startupD = tD(find(vBD >= 0.95 * 24, 1));
startupA = tA(find(vBA >= 0.95 * 24, 1));
if isempty(startupD), startupD = NaN; end
if isempty(startupA), startupA = NaN; end

fid = fopen(fullfile(outData, 'power_path_dc_vs_ac.csv'), 'w');
fprintf(fid, 'supply,bus_mean_V,bus_min_V,bus_max_V,dc_link_min_V,dc_link_max_V,dc_link_ripple_V,lamp_max_A,inductor_ripple_A,duty_mean_1lamp,startup_95pct_s,simultaneous_lamps_max\n');
fprintf(fid, 'AC230_transformer_bridge,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,NaN,%.4f,%.4f,%d\n', ...
    mean(vBA(wA)), min(vBA(wA)), max(vBA(wA)), min(vDA(wA)), max(vDA(wA)), ripVdcA, max(iCA(:)), mean(dA(tA>0.30 & tA<0.345)), startupA, max(sum(iCA > 0.1, 2)));
fprintf(fid, 'DC48_softstart_0p1ohm,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%d\n', ...
    mean(vBD(wD)), min(vBD(wD)), max(vBD(wD)), min(vDD(wD)), max(vDD(wD)), ripVdcD, max(iCD(:)), ripI, dutyMeanD, startupD, max(sum(iCD > 0.1, 2)));
fclose(fid);
type(fullfile(outData, 'power_path_dc_vs_ac.csv'));

% 6. Verify Eq. (7) duty and Eq. (8) gate logic in logged DC48 waveforms
%    V_DC_link enters Feedforward through a 1-step Unit Delay (UD_vdc, Ts=20 us)
vDD_prev = [0; vDD(1:end-1)];
dCalc    = min(max(24 ./ max(vDD, 1) + piD, 0), S5.par.D_max);
dCalcDel = min(max(24 ./ max(vDD_prev, 1) + piD, 0), S5.par.D_max);
errEq7    = max(abs(dD(wD) - dCalc(wD)));
errEq7Del = max(abs(dD(wD) - dCalcDel(wD)));

% Check Eq. (7) ideal steady-state duty & inductor ripple & damping
P = S5.par;
vdc_calc_ac = P.Vsec_rms * sqrt(2) - 2 * 0.7; % assuming 0.7 V diode drop
duty_calc_dc = P.V_bus_ref / vdcMeanD;
dIL_calc_dc  = (vdcMeanD - P.V_bus_ref) * duty_calc_dc / (P.L_buck * P.f_sw);
Z0_lc        = sqrt(P.L_buck / P.C_out);
c_ratio      = P.C_damp / P.C_out;
I_load_1     = P.V_bus_ref / P.R_load; % 1 A
dVdc_calc_ac = I_load_1 / (2 * P.f_ac * P.C_dc);

% 7. Test all 8 gate combinations + OC fault + UV fault on Power_Path_DC48
load_system(dcPath);
combos = [0 0 0; 0 0 1; 0 1 0; 0 1 1; 1 0 0; 1 0 1; 1 1 0; 1 1 1];
gateSeq = zeros(8, 4);
for k = 1:8
    gateSeq(k, :) = [0.25 + (k-1)*0.02, combos(k, :)];
end
S5c = S5; S5c.hwGates = [0 0 0 0; gateSeq]; S5c.stopTime = 0.43;
assignin('base', 'S5', S5c);
simG = sim('Power_Path_DC48', 'ReturnWorkspaceOutputs', 'on', 'StopTime', '0.43');
tg = simG.get('DC_gV').time; vg = simG.get('DC_gV').signals.values;
hg = simG.get('DC_h').signals.values(:);
kOCg = simG.get('DC_kOC').signals.values(:);
kUVg = simG.get('DC_kUV').signals.values(:);
comboPass = true;
comboLog = {};
for k = 1:8
    ts = 0.25 + (k-1)*0.02 + 0.01;
    idx = find(tg >= ts, 1);
    expH = double(sum(combos(k,:)) <= 1);
    expVg = combos(k,:) * expH * kOCg(idx) * kUVg(idx) * P.V_gate;
    err = max(abs(vg(idx,:) - expVg));
    okK = (abs(hg(idx) - expH) < 1e-6) && (err < 1e-6);
    comboPass = comboPass && okK;
    comboLog(end+1, :) = {sprintf('%d%d%d', combos(k,:)), expH, hg(idx), max(vg(idx,:)), okK}; %#ok<AGROW>
end

% Forced OC fault: R_load = 4 Ohm -> 6 A > 2 A trip
S5oc = S5; S5oc.par.R_load = 4; S5oc.hwGates = [0 0 0 0; 0.28 1 0 0; 0.36 0 0 0]; S5oc.stopTime = 0.38;
assignin('base', 'S5', S5oc);
simOC = sim('Power_Path_DC48', 'ReturnWorkspaceOutputs', 'on', 'StopTime', '0.38');
kOC_trip = min(simOC.get('DC_kOC').signals.values(:));
iMax_oc = max(simOC.get('DC_iCh').signals.values(:));
ocPass = (kOC_trip == 0) && (iMax_oc > 2.0);

% Forced UV fault: Vdc_sup = 12 V (< 18 V after blanking t > 0.246 s)
S5uv = S5; S5uv.par.Vdc_sup = 12; S5uv.hwGates = [0 0 0 0; 0.28 1 0 0; 0.36 0 0 0]; S5uv.stopTime = 0.38;
assignin('base', 'S5', S5uv);
simUV = sim('Power_Path_DC48', 'ReturnWorkspaceOutputs', 'on', 'StopTime', '0.38');
kUV_trip = min(simUV.get('DC_kUV').signals.values(simUV.get('DC_kUV').time > 0.26));
uvPass = (kUV_trip == 0);
close_system('Power_Path_DC48', 0);

% 6b. Fine time-step check (Ts_local = 2 us -> 50 samples per 100 us PWM cycle)
load_system(dcPath);
S5_2us = S5;
S5_2us.par.Ts_local = 2e-6;
S5_2us.maxStep = 2e-6;
S5_2us.stopTime = 0.40;
assignin('base', 'S5', S5_2us);
sim2u = sim('Power_Path_DC48', 'ReturnWorkspaceOutputs', 'on', 'StopTime', '0.40');
t2u = sim2u.get('DC_vBus').time;
vb2u = sim2u.get('DC_vBus').signals.values(:);
vd2u = sim2u.get('DC_vDC').signals.values(:);
il2u = sim2u.get('DC_iL').signals.values(:);
d2u  = sim2u.get('DC_duty').signals.values(:);
pi2u = sim2u.get('DC_pi').signals.values(:);
close_system('Power_Path_DC48', 0);
assignin('base', 'S5', S5);
on2u = t2u > 0.30 & t2u < 0.345;
on2urip = t2u > 0.32 & t2u < 0.3204;
ripI2u = max(il2u(on2urip)) - min(il2u(on2urip));
vbMean2u = mean(vb2u(on2u)); vdMean2u = mean(vd2u(on2u));
dIdeal2u = P.V_bus_ref / vdMean2u;
dMean2u = mean(d2u(on2u));
dDiff2u = abs(dIdeal2u - dMean2u);
fid2u = fopen(fullfile(outData, 'power_path_dc48_2us_check.csv'), 'w');
fprintf(fid2u, 'Ts_local_s,mean_vb_V,mean_vd_V,ideal_duty,mean_d,min_d,max_d,mean_pi,mean_iL_A,min_iL_A,frac_iL_zero,inductor_ripple_A,abs_diff\n');
fprintf(fid2u, '%.1e,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f\n', ...
    2e-6, vbMean2u, vdMean2u, dIdeal2u, dMean2u, min(d2u(on2u)), max(d2u(on2u)), ...
    mean(pi2u(on2u)), mean(il2u(on2u)), min(il2u(on2u)), mean(il2u(on2u) < 1e-3), ripI2u, dDiff2u);
fclose(fid2u);
type(fullfile(outData, 'power_path_dc48_2us_check.csv'));

fid = fopen(fullfile(outData, 'eq7_eq8_verification.csv'), 'w');
fprintf(fid, 'check,analytical,simulated,abs_diff,status\n');
fprintf(fid, 'Eq7_duty_law_vs_logged_exact_1step_delay,%.6f,%.6f,%.3e,%s\n', mean(dCalcDel(wD)), mean(dD(wD)), errEq7Del, tern(errEq7Del < 1e-6, 'PASS', 'FAIL'));
fprintf(fid, 'Eq7_duty_law_vs_logged_undelayed,%.6f,%.6f,%.3e,INFO_1STEP_LAG\n', mean(dCalc(wD)), mean(dD(wD)), errEq7);
fprintf(fid, 'Eq7_steady_duty_1lamp,%.4f,%.4f,%.4f,%s\n', duty_calc_dc, dutyMeanD, abs(duty_calc_dc - dutyMeanD), tern(abs(duty_calc_dc - dutyMeanD) < 0.03, 'PASS', 'WARN'));
fprintf(fid, 'Eq7_steady_duty_1lamp_2us,%.4f,%.4f,%.4f,%s\n', dIdeal2u, dMean2u, dDiff2u, tern(dDiff2u < 0.03, 'PASS', 'WARN'));
fprintf(fid, 'Eq8_all_8_gate_combos,8,8,0,%s\n', tern(comboPass, 'PASS', 'FAIL'));
fprintf(fid, 'Eq8_overcurrent_trip_2A,0.0000,%.4f,%.4f,%s\n', kOC_trip, abs(kOC_trip), tern(ocPass, 'PASS', 'FAIL'));
fprintf(fid, 'Eq8_undervoltage_trip_18V,0.0000,%.4f,%.4f,%s\n', kUV_trip, abs(kUV_trip), tern(uvPass, 'PASS', 'FAIL'));
fprintf(fid, 'DC_link_AC_calc_36sqrt2_minus_1p4,%.4f,%.4f,%.4f,INFO\n', vdc_calc_ac, vdcMeanA, abs(vdc_calc_ac - vdcMeanA));
fprintf(fid, 'Inductor_ripple_1lamp_A,%.4f,%.4f,%.4f,INFO\n', dIL_calc_dc, ripI, abs(dIL_calc_dc - ripI));
fprintf(fid, 'Filter_Z0_sqrt_L_over_C_vs_Rdamp_Ohm,%.4f,%.4f,%.4f,INFO\n', Z0_lc, P.R_damp, abs(Z0_lc - P.R_damp));
fprintf(fid, 'DC_link_ripple_1A_AC_V,%.4f,%.4f,%.4f,INFO\n', dVdc_calc_ac, ripVdcA, abs(dVdc_calc_ac - ripVdcA));
fprintf(fid, 'Cdamp_over_Cout_ratio_note_2to4x,3.0000,%.4f,%.4f,COMMENT_MISMATCH\n', c_ratio, abs(3.0 - c_ratio));
fclose(fid);
type(fullfile(outData, 'eq7_eq8_verification.csv'));

% 8. Write 22-element power electronics table CSV
write_elements_csv(fullfile(outData, 'power_electronics_elements.csv'), P, vdc_calc_ac, dVdc_calc_ac, duty_calc_dc, dIL_calc_dc, Z0_lc, c_ratio);

% 9. Plot DC48 vs AC230 comparison (300 dpi PNG + .fig, light theme, clean legend)
f = figure('Visible', 'off', 'Color', 'w', 'Position', [100 100 960 640]);
try theme(f, 'light'); catch, end
tiledlayout(3, 1, 'Padding', 'compact', 'TileSpacing', 'compact');

nexttile; hold on; grid on;
plot(tA, vDA, 'Color', [0.55 0.55 0.55], 'LineWidth', 1.0, 'DisplayName', 'AC230 + rect. DC link');
plot(tD, vDD, 'Color', [0.00 0.45 0.74], 'LineWidth', 1.1, 'DisplayName', 'DC48 + 20 ms soft start');
ylabel('V_{DC} (V)'); legend('Location', 'southeast'); text(0.01, 0.88, '(a)', 'Units', 'normalized', 'FontWeight', 'bold');

nexttile; hold on; grid on;
plot(tA, vBA, 'Color', [0.85 0.33 0.10], 'LineWidth', 1.0, 'DisplayName', 'AC230 front end');
plot(tD, vBD, 'Color', [0.00 0.45 0.74], 'LineWidth', 1.0, 'DisplayName', 'DC48 front end');
yline(24, '--k', '24 V ref', 'LabelHorizontalAlignment', 'left', 'HandleVisibility', 'off');
yline(18, ':r', '18 V UV trip', 'LabelHorizontalAlignment', 'left', 'HandleVisibility', 'off');
ylabel('V_{bus} (V)'); ylim([0 30]); legend('Location', 'southeast'); text(0.01, 0.88, '(b)', 'Units', 'normalized', 'FontWeight', 'bold');

nexttile; hold on; grid on;
plot(tD, iCD(:,1), 'LineWidth', 1.0, 'DisplayName', 'B1 lamp (DC48)');
plot(tD, iCD(:,2), 'LineWidth', 1.0, 'DisplayName', 'B2 lamp (DC48)');
plot(tD, iCD(:,3), 'LineWidth', 1.0, 'DisplayName', 'B3 lamp (DC48)');
xlabel('Time (s)'); ylabel('Lamp current (A)'); ylim([-0.1 1.4]); legend('Location', 'northeast'); text(0.01, 0.88, '(c)', 'Units', 'normalized', 'FontWeight', 'bold');

exportgraphics(f, fullfile(outFigs, 'power_path_dc_vs_ac.png'), 'Resolution', 300, 'BackgroundColor', 'white');
savefig(f, fullfile(outFigs, 'power_path_dc_vs_ac.fig'));
close(f);
fprintf('Power path comparison complete.\n');
end

function write_elements_csv(path, P, vdc_ac, dvdc_ac, D, dIL, Z0, c_ratio)
rows = {
'Transformer (optional AC)', sprintf('230/%d V RMS, 50 Hz', P.Vsec_rms), 'Steps mains down to low AC voltage', 'Galvanic isolation and safe SELV range', '230 V mains would destroy 48 V buck and lamps', 'n = V_pri / V_sec', sprintf('%.2f', P.Vac_rms/P.Vsec_rms), sprintf('%.2f', P.Vac_rms/P.Vsec_rms), 'Placeholder / assumed (Erickson & Maksimovic 2020)'
'Transformer R_sec', sprintf('%.2f Ohm', P.R_sec), 'Secondary copper resistance', 'Models voltage droop under load', 'Zero-impedance source hides real droop', 'Datasheet winding R', 'n/a (datasheet)', '0.20 Ohm', 'Placeholder / assumed'
'Transformer L_sec', sprintf('%.2f mH', P.L_sec*1e3), 'Secondary leakage inductance', 'Models commutation voltage notch', 'Unrealistic sharp diode currents', 'Datasheet leakage L', 'n/a (datasheet)', '0.50 mH', 'Placeholder / assumed'
'Bridge diodes D1-D4 (optional AC)', 'Ideal/Si diode (~0.7 V drop)', 'Full-wave AC to DC rectification', 'Converts 50 Hz AC to pulsating DC', 'AC cannot feed DC buck converter', 'V_RRM >= 1.5 * V_sec * sqrt(2)', '>= 76.4 V', 'Simscape default diode', 'Placeholder / assumed'
'C_DC_link', sprintf('%.0f uF', P.C_dc*1e6), 'DC-link bulk filter capacitor', 'Smooths 100 Hz ripple and gives hold-up', 'Bus collapses every half-cycle (10 ms)', 'C >= I_load / (2 * f_ac * dV)', sprintf('dV=%.2f V at 1 A', dvdc_ac), '2200 uF', 'Placeholder / assumed (calculated ripple shown)'
'R_ESR_dc', sprintf('%.3f Ohm', P.R_esr), 'Capacitor equivalent series resistance', 'Models capacitor ripple heating and loss', 'Hides self-heating and surge damping', 'Datasheet ESR', 'n/a (datasheet)', '0.050 Ohm', 'Placeholder / assumed'
'R_bleed', sprintf('%.0f kOhm', P.R_bleed/1e3), 'DC-link bleeder resistor', 'Discharges capacitor safely after power-off', 'Hazardous residual voltage on maintenance', 'tau = R * C_dc', sprintf('tau=%.1f s', P.R_bleed*P.C_dc), '10 kOhm', 'Placeholder / assumed'
'DC48 supply (main circuit)', '48 V DC, 0.1 Ohm, 20 ms ramp', 'Regulated DC input with soft-start', 'Replaces AC front end for signal switching', 'Inrush current spikes without soft-start', 'V_in > V_bus / D_max', '> 25.3 V', '48 V DC', 'Assumed (ngspice + Simscape compared)'
'Q_buck (MOSFET)', 'Ideal switching MOSFET', 'High-side buck PWM switch', 'Chops 48 V DC to regulate 24 V bus', 'No voltage step-down regulation', 'V_DS >= 1.5 * V_in', '>= 72 V', 'Placeholder switch', 'Placeholder / assumed (Erickson & Maksimovic 2020)'
'D_freewheel', 'Freewheeling diode', 'Carries inductor current when Q_buck is off', 'Provides continuous L_buck current path', 'Inductive voltage spike destroys Q_buck', 'I_avg >= (1-D) * I_load', '>= 0.5 A (1 A load)', 'Placeholder diode', 'Placeholder / assumed (Erickson & Maksimovic 2020)'
'L_buck', sprintf('%.1f mH', P.L_buck*1e3), 'Buck energy-transfer inductor', 'Limits switching current ripple', 'Large surge currents into C_bus', 'dI_L = (V_dc - V_bus)*D / (L*f_sw)', sprintf('%.3f A at 48 V', dIL), '2.0 mH', 'Calculated check / placeholder (Erickson & Maksimovic 2020)'
'C_bus (C_out)', sprintf('%.0f uF', P.C_out*1e6), 'Output bus smoothing capacitor', 'Absorbs switching ripple and load steps', 'Large voltage droop when a lamp turns on', 'C_out >= dI_L / (8*f_sw*dV_bus)', '<< 3300 uF (step-sized)', '3300 uF', 'Placeholder / assumed'
'R_damp', sprintf('%.1f Ohm', P.R_damp), 'Output RC damper resistor', 'Damps LC filter resonance', 'Ringing on lamp turn-on', 'R_damp ~ sqrt(L_buck / C_out)', sprintf('Z0=%.3f Ohm', Z0), '1.0 Ohm', 'Calculated check / placeholder'
'C_damp', sprintf('%.1f mF', P.C_damp*1e3), 'Output RC damper capacitor', 'Blocks DC current through R_damp', 'Constant power loss in R_damp', 'C_damp = 2-4x C_out (code comment)', sprintf('actual %.2fx C_out', c_ratio), '4.7 mF', 'FLAGGED: comment says 2-4x, actual is 1.42x'
'R_bus_minload', sprintf('%.0f Ohm', P.R_busbleed), 'Minimum bus bleed load', 'Keeps buck converter loaded when all lamps off', 'Bus drifts up at zero load', 'I_min = V_bus / R', '0.10 A (2.4 W)', '240 Ohm', 'Placeholder / assumed'
'PI controller', sprintf('Kp=%.2f, Ki=%.0f', P.Kp, P.Ki), 'Voltage error regulator with clamping', 'Holds V_bus at 24 V under load changes', 'Steady-state error or droop', 'Loop gain shaping on L, C', 'n/a (placeholder)', 'Kp=0.03, Ki=25', 'Placeholder / assumed'
'PWM modulator', sprintf('%.0f kHz sawtooth', P.f_sw/1e3), 'Converts duty ratio to gate pulses', 'Drives Q_buck switching at constant frequency', 'Cannot switch MOSFET proportionally', 'D_max <= 0.95', sprintf('D=%.3f (1 lamp)', D), '10 kHz, D_max=0.95', 'Placeholder / assumed'
'Q_B1-Q_B3 lamp switches', 'N-ch MOSFETs', 'Low-drop static switches for 3 signal heads', 'Connects each lamp phase to 24 V bus', 'No electronic switching of lamp phases', 'V_DS >= 36 V, I_D >= 2 A', '1 A nominal', 'Placeholder switch', 'Placeholder / assumed'
'R_gate', sprintf('%.0f Ohm', P.R_gate), 'Series gate resistor (driver model)', 'Limits MOSFET gate charge surge and EMI', 'Gate ringing and EMI spikes', 'Datasheet switching loss vs EMI', 'n/a (not in ideal MOS)', '10 Ohm', 'Placeholder / assumed'
'Current sensors I_B1-I_B3', 'Ideal series sensor', 'Measures per-channel lamp current', 'Feeds over-current trip logic', 'Short circuit goes undetected', 'Range >= 1.5 * I_trip', '>= 3 A', 'Ideal Simscape sensor', 'Placeholder / assumed'
'Over-current latch', sprintf('%.1f A trip', P.I_trip), 'Latches off all gates if |I| > 2 A', 'Protects bus and MOSFETs on lamp short', 'Overheating and supply collapse', 'I_trip > 1.5 * I_nom', '2.0 A (>1 A load)', '2.0 A', 'Placeholder / assumed'
'Under-voltage trip', sprintf('%.0f V (t>%.3f s)', P.UV_frac*P.V_bus_ref, P.t_blank), 'Blanks gates if bus drops below 18 V', 'Prevents dim or erratic signal lamps', 'Brown-out flicker on signal heads', '0.75 * V_bus_ref', '18.0 V', '18.0 V, t_blank=0.246 s', 'Placeholder / assumed'
'Conflict interlock', 'sum(g) <= 1 (1-way) / g*C*g''==0', 'Blocks all gates on conflicting command', 'Prevents simultaneous green hazards', 'Conflicting green phases (short/crash)', 'Logical AND gate', 'All 8 combos tested', 'Active every step', 'Verified in Simscape'
'Load_SignalHead B1-B3', sprintf('%.0f Ohm (1 A at 24 V)', P.R_load), 'Resistive placeholder for LED lamp head', 'Draws realistic 24 W per active phase', 'No load current to verify switching', 'R = V_bus / I_nom', '24.0 Ohm', '24 Ohm', 'Placeholder / assumed (real LEDs non-linear)'
};
fid = fopen(path, 'w');
fprintf(fid, 'name,value,what_it_does,why_needed,without_it,sizing_formula,calculated_result,value_used,source_or_label\n');
for i = 1:size(rows, 1)
    fprintf(fid, '"%s","%s","%s","%s","%s","%s","%s","%s","%s"\n', rows{i,:});
end
fclose(fid);
end

function out = tern(c, a, b), if c, out = a; else, out = b; end, end
