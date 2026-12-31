function mdlPath = build_Power_Path_DC48(outDir)
%BUILD_POWER_PATH_DC48  Build Power_Path_DC48.slx: the main 48 V DC-supplied
%   power-path Simscape model (replaces AC mains + transformer + diode bridge
%   with a 48 V DC source, 0.1 Ohm output R, 20 ms soft-start ramp, ASSUMED).
%   Reuses the exact buck converter, PI + feedforward + 10 kHz PWM, 24 V bus,
%   RC damper, 3 MOSFET lamp channels, interlock, OC trip, and UV trip of
%   SITRA_S5_Physical.slx. Never modifies SITRA_S5_Physical.slx.

root = fileparts(fileparts(mfilename('fullpath')));
addpath(root);
if nargin < 1
    outDir = fullfile(root, 'Results', 'Two_Way_SUMO_RESCO', 'models');
end
if ~exist(outDir, 'dir'), mkdir(outDir); end

mdl = 'Power_Path_DC48';
mdlPath = fullfile(outDir, [mdl '.slx']);
if bdIsLoaded(mdl), close_system(mdl, 0); end
if exist(mdlPath, 'file'), delete(mdlPath); end

for lib = {'simulink', 'nesl_utility', 'fl_lib', 'ee_lib'}
    load_system(lib{1});
end

S5 = S5_physical_params();
S5.par.Vdc_sup = 48;     % [V] ASSUMED 48 V DC supply
S5.par.R_sup   = 0.1;    % [Ohm] ASSUMED supply output resistance
S5.par.t_ramp  = 0.020;  % [s] ASSUMED 20 ms soft-start ramp
S5.par.I_trip  = 2;
S5.hwGates  = [0 0 0 0; 0.25 1 0 0; 0.35 0 0 0; 0.37 0 1 0; 0.47 0 0 0; 0.49 0 0 1; 0.59 0 0 0; 0.62 1 1 0; 0.64 0 0 0];
S5.stopTime = 0.7;
S5.maxStep  = 2e-4;
assignin('base', 'S5', S5);

new_system(mdl);
try_set(mdl, 'Solver', 'daessc');
set_param(mdl, 'RelTol', '1e-6', 'AbsTol', '1e-9', 'MaxStep', 'S5.maxStep', 'StopTime', 'S5.stopTime');
try_set(mdl, 'AlgebraicLoopMsg', 'none');

fe = 'fl_lib/Electrical/Electrical Elements/';
fs = 'fl_lib/Electrical/Electrical Sources/';
fz = 'fl_lib/Electrical/Electrical Sensors/';

sc = addb({'nesl_utility/Solver Configuration'}, [mdl '/Solver_Config'], [30 350 90 380]);
try_set(sc, 'UseLocalSolver', 'on');
try_set(sc, 'LocalSolverChoice', 'NE_BACKWARD_EULER_ADVANCER');
try_set(sc, 'LocalSolverSampleTime', 'S5.par.Ts_local');
gD = addb({[fe 'Electrical Reference']}, [mdl '/GND_dc'], [240 390 280 420]);
GD = cp(gD, 'L', 1);
wire(mdl, cp(sc, 'R', 1), GD);

% --- 48 V DC supply with 20 ms soft start and 0.1 Ohm output resistance ---
blk(mdl, 'simulink/Sources/From Workspace', 'HW_Gates', [30 660 110 690], ...
    'VariableName', 'S5.hwGates', 'Interpolate', 'off', 'OutputAfterFinalValue', 'Holding final value');
blk(mdl, 'simulink/Sources/Repeating Sequence', 'Vsup_cmd', [30 130 100 165], ...
    'rep_seq_t', '[0 S5.par.t_ramp 10]', 'rep_seq_y', '[0 S5.par.Vdc_sup S5.par.Vdc_sup]');
sSup = sps(mdl, 'SPS_vsup', [120 132 155 162], 'V');
add_line(mdl, 'Vsup_cmd/1', 'SPS_vsup/1', 'autorouting', 'smart');
vsup = add_cvs(mdl, 'V_DC48_Source', [175 110 220 180], sSup);
rsup = addb({[fe 'Resistor']}, [mdl '/R_sup_0p1'], [250 85 295 115]);
setp(rsup, '^R$', 'S5.par.R_sup');
wire(mdl, vsup.p, cp(rsup, 'L', 1));
wire(mdl, vsup.n, GD);
DCP = cp(rsup, 'R', 1);

% --- DC link capacitor, ESR, bleed, voltage sensor ---
re = addb({[fe 'Resistor']}, [mdl '/R_ESR_dc'], [340 120 385 150], 'Orientation', 'down'); setp(re, '^R$', 'S5.par.R_esr');
cd = addb({[fe 'Capacitor']}, [mdl '/C_DC_link'], [340 175 385 230], 'Orientation', 'down'); setp(cd, '^c$', 'S5.par.C_dc');
rb = addb({[fe 'Resistor']}, [mdl '/R_bleed'], [415 140 455 195], 'Orientation', 'down'); setp(rb, '^R$', 'S5.par.R_bleed');
vdc = add_vs(mdl, 'V_DC_link', [485 140 525 195]);
wire(mdl, DCP, cp(re, 'L', 1)); wire(mdl, cp(re, 'R', 1), cp(cd, 'L', 1)); wire(mdl, cp(cd, 'R', 1), GD);
wire(mdl, DCP, cp(rb, 'L', 1)); wire(mdl, cp(rb, 'R', 1), GD);
wire(mdl, vdc.p, DCP); wire(mdl, vdc.n, GD);

% --- Buck converter (identical to SITRA_S5_Physical.slx) ---
sB = sps(mdl, 'SPS_buck_gate', [560 250 595 275], '1');
qb = add_mos(mdl, 'Q_buck', [615 60 665 120], sB);
wire(mdl, qb.D, DCP);
SW = qb.S;
dfw = addb({[fe 'Diode']}, [mdl '/D_freewheel'], [685 165 730 190]);
wire(mdl, cp(dfw, 'R', 1), SW); wire(mdl, cp(dfw, 'L', 1), GD);
lb = addb({[fe 'Inductor']}, [mdl '/L_buck'], [755 80 800 105]); setp(lb, '^l$', 'S5.par.L_buck');
isL = add_is(mdl, 'I_L_buck', [820 70 860 115]);
wire(mdl, SW, cp(lb, 'L', 1)); wire(mdl, cp(lb, 'R', 1), isL.p);
BUS = isL.n;
co   = addb({[fe 'Capacitor']}, [mdl '/C_bus'], [890 140 930 195], 'Orientation', 'down'); setp(co, '^c$', 'S5.par.C_out');
rd   = addb({[fe 'Resistor']},  [mdl '/R_damp'], [955 120 995 155], 'Orientation', 'down'); setp(rd, '^R$', 'S5.par.R_damp');
cdm  = addb({[fe 'Capacitor']}, [mdl '/C_damp'], [955 180 995 230], 'Orientation', 'down'); setp(cdm, '^c$', 'S5.par.C_damp');
rmin = addb({[fe 'Resistor']},  [mdl '/R_bus_minload'], [1020 140 1060 195], 'Orientation', 'down'); setp(rmin, '^R$', 'S5.par.R_busbleed');
vbus = add_vs(mdl, 'V_Bus_24V', [1090 140 1130 195]);
wire(mdl, BUS, cp(co, 'L', 1)); wire(mdl, cp(co, 'R', 1), GD);
wire(mdl, BUS, cp(rd, 'L', 1)); wire(mdl, cp(rd, 'R', 1), cp(cdm, 'L', 1)); wire(mdl, cp(cdm, 'R', 1), GD);
wire(mdl, BUS, cp(rmin, 'L', 1)); wire(mdl, cp(rmin, 'R', 1), GD);
wire(mdl, vbus.p, BUS); wire(mdl, vbus.n, GD);

% --- Three signal-head MOSFET channels ---
ys = [40 175 310];
for b = 1:3
    n = sprintf('B%d', b); y = ys(b);
    sG = sps(mdl, ['SPS_gate_' n], [1220 y+70 1255 y+95], '1');
    q  = add_mos(mdl, ['Q_' n], [1280 y 1330 y+60], sG);
    is = add_is(mdl, ['I_' n], [1370 y+10 1410 y+55]);
    rl = addb({[fe 'Resistor']}, [mdl '/Load_SignalHead_' n], [1465 y 1505 y+55], 'Orientation', 'down');
    setp(rl, '^R$', 'S5.par.R_load');
    wire(mdl, q.D, BUS); wire(mdl, q.S, is.p); wire(mdl, is.n, cp(rl, 'L', 1)); wire(mdl, cp(rl, 'R', 1), GD);
end

% --- Buck Voltage Closed-Loop PI + Feedforward + 10 kHz PWM ---
blk(mdl, 'simulink/Sources/Constant', 'V_bus_ref', [400 475 445 500], 'Value', 'S5.par.V_bus_ref');
blk(mdl, 'simulink/Math Operations/Sum', 'V_error', [485 475 510 515], 'Inputs', '+-');
blk(mdl, 'simulink/Continuous/PID Controller', 'PI_bus', [540 480 595 510]);
try_set([mdl '/PI_bus'], 'Controller', 'PI');
try_set([mdl '/PI_bus'], 'P', 'S5.par.Kp');
try_set([mdl '/PI_bus'], 'I', 'S5.par.Ki');
try_set([mdl '/PI_bus'], 'LimitOutput', 'on');
try_set([mdl '/PI_bus'], 'UpperSaturationLimit', '0.5');
try_set([mdl '/PI_bus'], 'LowerSaturationLimit', '-0.5');
try_set([mdl '/PI_bus'], 'AntiWindupMode', 'clamping');

blk(mdl, 'simulink/Discrete/Unit Delay', 'UD_vdc', [400 525 435 555], 'SampleTime', 'S5.par.Ts_local', 'InitialCondition', '0');
blk(mdl, 'simulink/Sources/Constant', 'One_V', [400 570 435 595], 'Value', '1');
blk(mdl, 'simulink/Math Operations/MinMax', 'Vdc_floor', [470 535 505 575], 'Function', 'max', 'Inputs', '2');
blk(mdl, 'simulink/Math Operations/Product', 'Feedforward', [540 530 575 570], 'Inputs', '*/');
blk(mdl, 'simulink/Math Operations/Sum', 'Duty_sum', [625 485 650 530], 'Inputs', '++');
blk(mdl, 'simulink/Discontinuities/Saturation', 'Duty_limit', [680 492 720 522], 'UpperLimit', 'S5.par.D_max', 'LowerLimit', '0', 'ZeroCross', 'off');
blk(mdl, 'simulink/Sources/Repeating Sequence', 'PWM_carrier', [680 545 720 575], 'rep_seq_t', '[0 1/S5.par.f_sw]', 'rep_seq_y', '[0 1]');
blk(mdl, 'simulink/Logic and Bit Operations/Relational Operator', 'PWM_compare', [755 495 785 545], 'Operator', '>', 'ZeroCross', 'off');
blk(mdl, 'simulink/Signal Attributes/Data Type Conversion', 'pwm_dbl', [815 505 860 535], 'OutDataTypeStr', 'double');
blk(mdl, 'simulink/Math Operations/Gain', 'Buck_gate_V', [890 505 935 535], 'Gain', 'S5.par.V_gate');

% --- Gate Interlock, Over-Current Latch, Under-Voltage Trip ---
blk(mdl, 'simulink/Math Operations/Sum', 'Gate_count', [140 660 170 690], 'Inputs', '+', 'CollapseMode', 'All dimensions');
blk(mdl, 'simulink/Logic and Bit Operations/Compare To Constant', 'One_green_max', [205 660 260 690], 'relop', '<=', 'const', '1', 'ZeroCross', 'off');
blk(mdl, 'simulink/Signal Attributes/Data Type Conversion', 'ok_dbl', [290 660 335 690], 'OutDataTypeStr', 'double');
blk(mdl, 'simulink/Math Operations/Product', 'Interlock', [370 655 405 705], 'Inputs', '**');
blk(mdl, 'simulink/Math Operations/Product', 'Protect_OC', [445 655 480 705], 'Inputs', '**');
blk(mdl, 'simulink/Math Operations/Product', 'Protect_UV', [520 655 555 705], 'Inputs', '**');
blk(mdl, 'simulink/Math Operations/Gain', 'Gate_drive_V', [595 665 640 695], 'Gain', 'S5.par.V_gate');
blk(mdl, 'simulink/Signal Routing/Demux', 'Dmx_gate', [680 645 686 715], 'Outputs', '3');

% OC chain
blk(mdl, 'simulink/Signal Routing/Mux', 'Mux_I', [1520 450 1526 520], 'Inputs', '3');
for b = 1:3
    add_line(mdl, sprintf('I_B%d_PS2S/1', b), sprintf('Mux_I/%d', b), 'autorouting', 'smart');
end
blk(mdl, 'simulink/Discrete/Unit Delay', 'UD_i', [1560 470 1595 500], 'SampleTime', 'S5.par.Ts_local', 'InitialCondition', '0');
blk(mdl, 'simulink/Math Operations/Abs', 'Abs_I', [1620 470 1650 500], 'ZeroCross', 'off');
blk(mdl, 'simulink/Logic and Bit Operations/Compare To Constant', 'Over_current', [1675 470 1730 500], 'relop', '>', 'const', 'S5.par.I_trip', 'ZeroCross', 'off');
blk(mdl, 'simulink/Logic and Bit Operations/Logical Operator', 'Trip_latch', [1760 465 1795 505], 'Operator', 'OR', 'Inputs', '2');
blk(mdl, 'simulink/Discrete/Unit Delay', 'Latch_mem', [1760 530 1795 555], 'SampleTime', 'S5.par.Ts_local', 'InitialCondition', '0', 'Orientation', 'left');
blk(mdl, 'simulink/Logic and Bit Operations/Logical Operator', 'Not_tripped', [1825 470 1855 500], 'Operator', 'NOT');
blk(mdl, 'simulink/Signal Attributes/Data Type Conversion', 'nt_dbl', [1880 470 1925 500], 'OutDataTypeStr', 'double');

% UV chain
blk(mdl, 'simulink/Discrete/Unit Delay', 'UD_vbus', [1180 585 1215 615], 'SampleTime', 'S5.par.Ts_local', 'InitialCondition', '0');
blk(mdl, 'simulink/Logic and Bit Operations/Compare To Constant', 'Bus_undervolt', [1245 585 1305 615], 'relop', '<', 'const', 'S5.par.UV_frac*S5.par.V_bus_ref', 'ZeroCross', 'off');
blk(mdl, 'simulink/Sources/Clock', 'Clock', [1245 635 1270 660]);
blk(mdl, 'simulink/Logic and Bit Operations/Compare To Constant', 'After_blanking', [1300 632 1355 662], 'relop', '>', 'const', 'S5.par.t_blank', 'ZeroCross', 'off');
blk(mdl, 'simulink/Logic and Bit Operations/Logical Operator', 'UV_trip', [1390 590 1425 660], 'Operator', 'AND', 'Inputs', '2');
blk(mdl, 'simulink/Logic and Bit Operations/Logical Operator', 'Not_UV', [1455 610 1485 640], 'Operator', 'NOT');
blk(mdl, 'simulink/Signal Attributes/Data Type Conversion', 'nuv_dbl', [1515 610 1560 640], 'OutDataTypeStr', 'double');

% Wire loops
add_line(mdl, 'V_bus_ref/1', 'V_error/1', 'autorouting', 'smart');
add_line(mdl, 'UD_vbus/1', 'V_error/2', 'autorouting', 'smart');
add_line(mdl, 'V_error/1', 'PI_bus/1', 'autorouting', 'smart');
add_line(mdl, 'V_DC_link_PS2S/1', 'UD_vdc/1', 'autorouting', 'smart');
add_line(mdl, 'UD_vdc/1', 'Vdc_floor/1', 'autorouting', 'smart');
add_line(mdl, 'One_V/1', 'Vdc_floor/2', 'autorouting', 'smart');
add_line(mdl, 'V_bus_ref/1', 'Feedforward/1', 'autorouting', 'smart');
add_line(mdl, 'Vdc_floor/1', 'Feedforward/2', 'autorouting', 'smart');
add_line(mdl, 'PI_bus/1', 'Duty_sum/1', 'autorouting', 'smart');
add_line(mdl, 'Feedforward/1', 'Duty_sum/2', 'autorouting', 'smart');
add_line(mdl, 'Duty_sum/1', 'Duty_limit/1', 'autorouting', 'smart');
add_line(mdl, 'Duty_limit/1', 'PWM_compare/1', 'autorouting', 'smart');
add_line(mdl, 'PWM_carrier/1', 'PWM_compare/2', 'autorouting', 'smart');
add_line(mdl, 'PWM_compare/1', 'pwm_dbl/1', 'autorouting', 'smart');
add_line(mdl, 'pwm_dbl/1', 'Buck_gate_V/1', 'autorouting', 'smart');
add_line(mdl, 'Buck_gate_V/1', 'SPS_buck_gate/1', 'autorouting', 'smart');

add_line(mdl, 'Mux_I/1', 'UD_i/1', 'autorouting', 'smart');
add_line(mdl, 'UD_i/1', 'Abs_I/1', 'autorouting', 'smart');
add_line(mdl, 'Abs_I/1', 'Over_current/1', 'autorouting', 'smart');
add_line(mdl, 'Over_current/1', 'Trip_latch/1', 'autorouting', 'smart');
add_line(mdl, 'Latch_mem/1', 'Trip_latch/2', 'autorouting', 'smart');
add_line(mdl, 'Trip_latch/1', 'Latch_mem/1', 'autorouting', 'smart');
add_line(mdl, 'Trip_latch/1', 'Not_tripped/1', 'autorouting', 'smart');
add_line(mdl, 'Not_tripped/1', 'nt_dbl/1', 'autorouting', 'smart');

add_line(mdl, 'V_Bus_24V_PS2S/1', 'UD_vbus/1', 'autorouting', 'smart');
add_line(mdl, 'UD_vbus/1', 'Bus_undervolt/1', 'autorouting', 'smart');
add_line(mdl, 'Bus_undervolt/1', 'UV_trip/1', 'autorouting', 'smart');
add_line(mdl, 'Clock/1', 'After_blanking/1', 'autorouting', 'smart');
add_line(mdl, 'After_blanking/1', 'UV_trip/2', 'autorouting', 'smart');
add_line(mdl, 'UV_trip/1', 'Not_UV/1', 'autorouting', 'smart');
add_line(mdl, 'Not_UV/1', 'nuv_dbl/1', 'autorouting', 'smart');

add_line(mdl, 'HW_Gates/1', 'Gate_count/1', 'autorouting', 'smart');
add_line(mdl, 'Gate_count/1', 'One_green_max/1', 'autorouting', 'smart');
add_line(mdl, 'One_green_max/1', 'ok_dbl/1', 'autorouting', 'smart');
add_line(mdl, 'HW_Gates/1', 'Interlock/1', 'autorouting', 'smart');
add_line(mdl, 'ok_dbl/1', 'Interlock/2', 'autorouting', 'smart');
add_line(mdl, 'Interlock/1', 'Protect_OC/1', 'autorouting', 'smart');
add_line(mdl, 'nt_dbl/1', 'Protect_OC/2', 'autorouting', 'smart');
add_line(mdl, 'Protect_OC/1', 'Protect_UV/1', 'autorouting', 'smart');
add_line(mdl, 'nuv_dbl/1', 'Protect_UV/2', 'autorouting', 'smart');
add_line(mdl, 'Protect_UV/1', 'Gate_drive_V/1', 'autorouting', 'smart');
add_line(mdl, 'Gate_drive_V/1', 'Dmx_gate/1', 'autorouting', 'smart');
for b = 1:3
    add_line(mdl, sprintf('Dmx_gate/%d', b), sprintf('SPS_gate_B%d/1', b), 'autorouting', 'smart');
end

% Fine logging for Eq. (7), (8) & ripple checks
tows(mdl, 'Log_vDC',  'DC_vDC',  '2e-5', [340 528 415 552]);
tows(mdl, 'Log_vBus', 'DC_vBus', '2e-5', [1180 535 1255 558]);
tows(mdl, 'Log_iL',   'DC_iL',   '2e-5', [880 42 955 65]);
tows(mdl, 'Log_iCh',  'DC_iCh',  '2e-5', [1560 530 1630 553]);
tows(mdl, 'Log_gCmd', 'DC_gCmd', '2e-5', [595 725 665 748]);
tows(mdl, 'Log_gV',   'DC_gV',   '2e-5', [680 725 750 748]);
tows(mdl, 'Log_duty', 'DC_duty', '2e-5', [745 445 815 468]);
tows(mdl, 'Log_pi',   'DC_pi',   '2e-5', [625 445 695 468]);
tows(mdl, 'Log_kOC',  'DC_kOC',  '2e-5', [1940 470 2010 493]);
tows(mdl, 'Log_kUV',  'DC_kUV',  '2e-5', [1580 610 1650 633]);
tows(mdl, 'Log_h',    'DC_h',    '2e-5', [340 698 410 722]);

add_line(mdl, 'V_DC_link_PS2S/1', 'Log_vDC/1', 'autorouting', 'smart');
add_line(mdl, 'V_Bus_24V_PS2S/1', 'Log_vBus/1', 'autorouting', 'smart');
add_line(mdl, 'I_L_buck_PS2S/1', 'Log_iL/1', 'autorouting', 'smart');
add_line(mdl, 'Mux_I/1', 'Log_iCh/1', 'autorouting', 'smart');
add_line(mdl, 'Protect_UV/1', 'Log_gCmd/1', 'autorouting', 'smart');
add_line(mdl, 'Gate_drive_V/1', 'Log_gV/1', 'autorouting', 'smart');
add_line(mdl, 'Duty_limit/1', 'Log_duty/1', 'autorouting', 'smart');
add_line(mdl, 'PI_bus/1', 'Log_pi/1', 'autorouting', 'smart');
add_line(mdl, 'nt_dbl/1', 'Log_kOC/1', 'autorouting', 'smart');
add_line(mdl, 'nuv_dbl/1', 'Log_kUV/1', 'autorouting', 'smart');
add_line(mdl, 'ok_dbl/1', 'Log_h/1', 'autorouting', 'smart');

save_system(mdl, mdlPath);
fprintf('Saved %s\n', mdlPath);
close_system(mdl, 0);
end

% --- local helpers (calibrated for R2026a, same as build_SITRA_S5_Physical.m) ---
function e = add_cvs(sys, name, pos, spsPath)
b = addb({'fl_lib/Electrical/Electrical Sources/Controlled Voltage Source'}, [sys '/' name], pos);
P = portlist(b);
[~, P] = connect_ps(sys, cp(spsPath, 'R', 1), P, {'left','top','right','bottom'}, true, name);
[e.p, e.n] = pair(P);
end
function e = add_vs(sys, name, pos)
b = addb({'fl_lib/Electrical/Electrical Sensors/Voltage Sensor'}, [sys '/' name], pos);
cv = addb({'nesl_utility/PS-Simulink Converter'}, [sys '/' name '_PS2S'], [pos(3)+45, pos(2)+15, pos(3)+75, pos(2)+35], 'ShowName', 'off');
try_set(cv, 'Unit', 'V');
P = portlist(b);
[~, P] = connect_ps(sys, cp(cv, 'L', 1), P, {'right','bottom','top','left'}, false, name);
[e.p, e.n] = pair(P);
end
function e = add_is(sys, name, pos)
b = addb({'fl_lib/Electrical/Electrical Sensors/Current Sensor'}, [sys '/' name], pos);
cv = addb({'nesl_utility/PS-Simulink Converter'}, [sys '/' name '_PS2S'], [pos(1)+8, pos(4)+25, pos(1)+32, pos(4)+45], 'ShowName', 'off');
try_set(cv, 'Unit', 'A');
P = portlist(b);
[~, P] = connect_ps(sys, cp(cv, 'L', 1), P, {'bottom','right','top','left'}, false, name);
[e.p, e.n] = pair(P);
end
function m = add_mos(sys, name, pos, spsPath)
b = addb({'ee_lib/Semiconductors & Converters/MOSFET (Ideal, Switching)', ...
          'ee_lib/Semiconductors & Converters/N-Channel MOSFET'}, [sys '/' name], pos);
try_set(spsPath, 'Unit', '1');
P = portlist(b);
[~, P] = connect_ps(sys, cp(spsPath, 'R', 1), P, {'left','top','bottom','right'}, true, name);
it = find(strcmp({P.side}, 'top'), 1); ib = find(strcmp({P.side}, 'bottom'), 1);
if isempty(it) || isempty(ib), [~, i] = sort([P.rank]); it = i(1); ib = i(2); end
m.D = P(it).h; m.S = P(ib).h;
end
function p = sps(sys, name, pos, unit)
p = addb({'nesl_utility/Simulink-PS Converter'}, [sys '/' name], pos, 'ShowName', 'off');
if ~isempty(unit), try_set(p, 'Unit', unit); end
if ~try_set(p, 'FilteringAndDerivatives', 'zero'), try_set(p, 'InputFilterOrder', '0'); end
end
function [hit, P] = connect_ps(sys, src, P, order, srcIsOutput, name)
hit = [];
for s = 1:numel(order)
    for k = find(strcmp({P.side}, order{s}))
        try
            if srcIsOutput, add_line(sys, src, P(k).h, 'autorouting', 'smart');
            else, add_line(sys, P(k).h, src, 'autorouting', 'smart'); end
            hit = P(k).h; P(k) = []; return
        catch
        end
    end
end
error('DC48:port', '%s: no PS port accepted', name);
end
function [a, z] = pair(P), [~, i] = sort([P.rank]); a = P(i(1)).h; z = P(i(2)).h; end
function P = portlist(b)
ph = get_param(b, 'PortHandles'); hs = [ph.LConn(:); ph.RConn(:)]; bp = get_param(b, 'Position');
names = {'top','left','right','bottom'}; P = struct('h', {}, 'side', {}, 'rank', {});
for k = 1:numel(hs)
    q = get_param(hs(k), 'Position');
    d = [abs(q(2)-bp(2)), abs(q(1)-bp(1)), abs(q(1)-bp(3)), abs(q(2)-bp(4))];
    [~, s] = min(d); P(end+1) = struct('h', hs(k), 'side', names{s}, 'rank', s); %#ok<AGROW>
end
end
function h = cp(b, side, k), ph = get_param(b,'PortHandles'); if side=='L', h=ph.LConn(k); else, h=ph.RConn(k); end, end
function wire(sys, h1, h2), add_line(sys, h1, h2, 'autorouting', 'smart'); end
function p = addb(cands, dst, pos, varargin)
last = [];
for i = 1:numel(cands)
    try
        add_block(cands{i}, dst, 'Position', pos);
        if ~isempty(varargin), set_param(dst, varargin{:}); end
        p = dst; return
    catch ME
        last = ME; if getSimulinkBlockHandle(dst) > 0, delete_block(dst); end
    end
end
error('DC48:lib', '%s: %s', dst, last.message);
end
function blk(sys, lib, name, pos, varargin)
add_block(lib, [sys '/' name], 'Position', pos);
if ~isempty(varargin), set_param([sys '/' name], varargin{:}); end
end
function setp(b, pattern, value)
dp = fieldnames(get_param(b, 'DialogParameters'));
hit = dp(~cellfun(@isempty, regexpi(dp, pattern, 'once')));
if isempty(regexpi(pattern, '_specify|_priority|_unit|_conf', 'once'))
    hit = hit(cellfun(@isempty, regexpi(hit, '_unit$|_conf$|_priority$|_specify$', 'once')));
end
set_param(b, hit{1}, value);
end
function ok = try_set(b, prm, val), try, set_param(b, prm, val); ok=true; catch, ok=false; end, end
function tows(sys, name, var, ts, pos)
add_block('simulink/Sinks/To Workspace', [sys '/' name], 'Position', pos, ...
    'VariableName', var, 'SaveFormat', 'Structure With Time', 'SampleTime', ts);
end
