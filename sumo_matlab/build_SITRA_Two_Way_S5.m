function maxErrUV = build_SITRA_Two_Way_S5()
%BUILD_SITRA_TWO_WAY_S5  Builds Results/Two_Way_SUMO_RESCO/models/SITRA_Two_Way_S5.slx
%   12 movement capacitors (1 F each) + 4 exit capacitors (1 F each),
%   controlled current sources (1 V = 1 veh, 1 A = 1 veh/s), and matrix
%   conflict interlock (g * C * g' == 0). Replays sitra_twoway_replay.mat and
%   reports the largest voltage error in microvolts against the MATLAB model.

root = fileparts(fileparts(mfilename('fullpath')));
addpath(root); addpath(fullfile(root, 'sumo_matlab'));
outData = fullfile(root, 'Results', 'Two_Way_SUMO_RESCO', 'data');
outFigs = fullfile(root, 'Results', 'Two_Way_SUMO_RESCO', 'figures');
outMdls = fullfile(root, 'Results', 'Two_Way_SUMO_RESCO', 'models');
if ~exist(outMdls, 'dir'), mkdir(outMdls); end

S = load(fullfile(outData, 'sitra_twoway_replay.mat'));
T = size(S.qHist, 1);
tVec = (0:T-1)';

% Prepare replay workspace signals
TW.arr  = [tVec, S.arrRep];
TW.depM = [tVec, S.depHist(:, 1:12)];
TW.depE = [tVec, S.depHist(:, 13:16)];
TW.g    = [tVec, S.gHist];
TW.C    = double(S.cfgRep.conflictMat);
TW.exitOf = S.cfgRep.exitOf;
TW.stopTime = T - 1;
assignin('base', 'TW', TW);

mdl = 'SITRA_Two_Way_S5';
mdlPath = fullfile(outMdls, [mdl '.slx']);
if bdIsLoaded(mdl), close_system(mdl, 0); end
if exist(mdlPath, 'file'), delete(mdlPath); end

for lib = {'simulink', 'nesl_utility', 'fl_lib'}
    load_system(lib{1});
end

new_system(mdl);
try_set(mdl, 'Solver', 'daessc');
set_param(mdl, 'RelTol', '1e-8', 'AbsTol', '1e-10', 'MaxStep', '0.1', 'StopTime', num2str(T - 1));
try_set(mdl, 'AlgebraicLoopMsg', 'none');

fe = 'fl_lib/Electrical/Electrical Elements/';
fs = 'fl_lib/Electrical/Electrical Sources/';
fz = 'fl_lib/Electrical/Electrical Sensors/';

sc = add_block('nesl_utility/Solver Configuration', [mdl '/Solver_Config'], 'Position', [30 30 90 60]);
gnd = add_block([fe 'Electrical Reference'], [mdl '/GND'], 'Position', [30 90 70 120]);
phSC = get_param(sc, 'PortHandles'); phG = get_param(gnd, 'PortHandles');
add_line(mdl, phSC.RConn(1), phG.LConn(1), 'autorouting', 'smart');
G = phG.LConn(1);

% Workspace inputs
add_block('simulink/Sources/From Workspace', [mdl '/Arrivals_12'], 'Position', [30 200 120 230], ...
    'VariableName', 'TW.arr', 'SampleTime', '1', 'Interpolate', 'off', 'OutputAfterFinalValue', 'Holding final value');
add_block('simulink/Sources/From Workspace', [mdl '/Dep_Mov_12'], 'Position', [30 280 120 310], ...
    'VariableName', 'TW.depM', 'SampleTime', '1', 'Interpolate', 'off', 'OutputAfterFinalValue', 'Holding final value');
add_block('simulink/Sources/From Workspace', [mdl '/Dep_Exit_4'], 'Position', [30 360 120 390], ...
    'VariableName', 'TW.depE', 'SampleTime', '1', 'Interpolate', 'off', 'OutputAfterFinalValue', 'Holding final value');
add_block('simulink/Sources/From Workspace', [mdl '/Gates_12'], 'Position', [30 440 120 470], ...
    'VariableName', 'TW.g', 'SampleTime', '1', 'Interpolate', 'off', 'OutputAfterFinalValue', 'Holding final value');

% Matrix conflict interlock: g * C * g' == 0
add_block('simulink/Math Operations/Gain', [mdl '/Conflict_Mat'], 'Position', [180 440 230 470], ...
    'Gain', 'TW.C', 'Multiplication', 'Matrix(K*u)');
add_block('simulink/Math Operations/Dot Product', [mdl '/Conflict_Quad'], 'Position', [270 435 305 475]);
add_block('simulink/Logic and Bit Operations/Compare To Constant', [mdl '/No_Conflict'], 'Position', [335 440 395 470], ...
    'relop', '==', 'const', '0', 'ZeroCross', 'off');
add_block('simulink/Signal Attributes/Data Type Conversion', [mdl '/ok_dbl'], 'Position', [420 440 465 470], 'OutDataTypeStr', 'double');
add_block('simulink/Math Operations/Product', [mdl '/Interlock_Gate'], 'Position', [495 290 525 330], 'Inputs', '**');
add_block('simulink/Sinks/To Workspace', [mdl '/Log_ok'], 'Position', [495 440 565 470], 'VariableName', 'TW_noConflict', 'SaveFormat', 'Structure With Time', 'SampleTime', '1');
add_line(mdl, 'Gates_12/1', 'Conflict_Mat/1', 'autorouting', 'smart');
add_line(mdl, 'Gates_12/1', 'Conflict_Quad/1', 'autorouting', 'smart');
add_line(mdl, 'Conflict_Mat/1', 'Conflict_Quad/2', 'autorouting', 'smart');
add_line(mdl, 'Conflict_Quad/1', 'No_Conflict/1', 'autorouting', 'smart');
add_line(mdl, 'No_Conflict/1', 'ok_dbl/1', 'autorouting', 'smart');
add_line(mdl, 'ok_dbl/1', 'Log_ok/1', 'autorouting', 'smart');
add_line(mdl, 'Dep_Mov_12/1', 'Interlock_Gate/1', 'autorouting', 'smart');
add_line(mdl, 'ok_dbl/1', 'Interlock_Gate/2', 'autorouting', 'smart');

% Net current per movement = arr - depM; per exit = sum(depM into e) - depE
add_block('simulink/Math Operations/Sum', [mdl '/Net_I_Mov'], 'Position', [570 220 600 265], 'Inputs', '+-');
add_line(mdl, 'Arrivals_12/1', 'Net_I_Mov/1', 'autorouting', 'smart');
add_line(mdl, 'Interlock_Gate/1', 'Net_I_Mov/2', 'autorouting', 'smart');
add_block('simulink/Signal Routing/Demux', [mdl '/Dmx_M'], 'Position', [630 160 636 330], 'Outputs', '12');
add_line(mdl, 'Net_I_Mov/1', 'Dmx_M/1', 'autorouting', 'smart');

% Exit mapping matrix (4 x 12)
Emat = zeros(4, 12);
for m = 1:12, Emat(S.cfgRep.exitOf(m), m) = 1; end
TW.Emat = Emat; assignin('base', 'TW', TW);
add_block('simulink/Math Operations/Gain', [mdl '/Exit_Map'], 'Position', [550 340 600 370], ...
    'Gain', 'TW.Emat', 'Multiplication', 'Matrix(K*u)');
add_block('simulink/Math Operations/Sum', [mdl '/Net_I_Exit'], 'Position', [630 345 660 390], 'Inputs', '+-');
add_line(mdl, 'Interlock_Gate/1', 'Exit_Map/1', 'autorouting', 'smart');
add_line(mdl, 'Exit_Map/1', 'Net_I_Exit/1', 'autorouting', 'smart');
add_line(mdl, 'Dep_Exit_4/1', 'Net_I_Exit/2', 'autorouting', 'smart');
add_block('simulink/Signal Routing/Demux', [mdl '/Dmx_E'], 'Position', [690 340 696 400], 'Outputs', '4');
add_line(mdl, 'Net_I_Exit/1', 'Dmx_E/1', 'autorouting', 'smart');

% 16 physical 1 F capacitors + controlled current sources + voltage sensors
add_block('simulink/Signal Routing/Mux', [mdl '/Mux_V'], 'Position', [1060 160 1066 420], 'Inputs', '16');
for k = 1:16
    y = 40 + (k - 1) * 58;
    if k <= 12
        tag = S.cfgRep.movNames{k};
        srcBlk = sprintf('Dmx_M/%d', k);
    else
        tag = S.cfgRep.exitNames{k - 12};
        srcBlk = sprintf('Dmx_E/%d', k - 12);
    end
    sp = add_block('nesl_utility/Simulink-PS Converter', [mdl '/S2P_' tag], 'Position', [740 y+10 770 y+30], 'ShowName', 'off');
    try_set(sp, 'Unit', 'A');
    try_set(sp, 'FilteringAndDerivatives', 'zero');
    add_line(mdl, srcBlk, ['S2P_' tag '/1'], 'autorouting', 'smart');

    ccs = add_block([fs 'Controlled Current Source'], [mdl '/I_' tag], 'Position', [805 y 845 y+40], 'ShowName', 'off');
    P = portlist(ccs);
    phSP = get_param(sp, 'PortHandles');
    [~, P] = connect_ps(mdl, phSP.RConn(1), P, {'left','top','bottom','right'}, true);
    [pOut, pIn] = pair(P); % R2026a cal: ccsOutIsA = true

    cap = add_block([fe 'Capacitor'], [mdl '/C_' tag], 'Position', [890 y 930 y+40], 'Orientation', 'down');
    set_param(cap, 'c', '1');
    phC = get_param(cap, 'PortHandles');
    add_line(mdl, pOut, phC.LConn(1), 'autorouting', 'smart');
    add_line(mdl, phC.RConn(1), G, 'autorouting', 'smart');
    add_line(mdl, pIn, G, 'autorouting', 'smart');

    vs = add_block([fz 'Voltage Sensor'], [mdl '/V_' tag], 'Position', [960 y 1000 y+40], 'ShowName', 'off');
    cv = add_block('nesl_utility/PS-Simulink Converter', [mdl '/P2S_' tag], 'Position', [1015 y+10 1040 y+30], 'ShowName', 'off');
    try_set(cv, 'Unit', 'V');
    Pv = portlist(vs);
    phCV = get_param(cv, 'PortHandles');
    [~, Pv] = connect_ps(mdl, phCV.LConn(1), Pv, {'right','bottom','top','left'}, false);
    [vP, vN] = pair(Pv);
    add_line(mdl, vP, phC.LConn(1), 'autorouting', 'smart');
    add_line(mdl, vN, G, 'autorouting', 'smart');
    add_line(mdl, ['P2S_' tag '/1'], sprintf('Mux_V/%d', k), 'autorouting', 'smart');
end

add_block('simulink/Sinks/To Workspace', [mdl '/Log_vC'], 'Position', [1100 280 1170 310], ...
    'VariableName', 'TW_vC', 'SaveFormat', 'Structure With Time', 'SampleTime', '1');
add_line(mdl, 'Mux_V/1', 'Log_vC/1', 'autorouting', 'smart');

save_system(mdl, mdlPath);
fprintf('Saved %s\n', mdlPath);

% Simulate and compare against MATLAB qHist (note: sample k+1 in Simscape matches end of step k)
simOut = sim(mdl, 'ReturnWorkspaceOutputs', 'on', 'StopTime', num2str(T - 1));
vC = simOut.get('TW_vC').signals.values;
noConf = simOut.get('TW_noConflict').signals.values(:);
tS = simOut.get('TW_vC').time;
close_system(mdl, 0);

% Align: MATLAB qHist(k,:) is queue at START of step k (t=k-1)
nChk = min(size(vC, 1), size(S.qHist, 1));
diffMat = abs(vC(1:nChk, :) - S.qHist(1:nChk, :));
maxErrV = max(diffMat(:));
maxErrUV = maxErrV * 1e6;
meanErrUV = mean(diffMat(:)) * 1e6;
fprintf('SITRA_Two_Way_S5 check: max |vC - q_MATLAB| = %.3f uV (mean %.3f uV), interlock OK all steps = %d\n', ...
    maxErrUV, meanErrUV, all(noConf == 1));

fid = fopen(fullfile(outData, 'sitra_twoway_simscape_check.csv'), 'w');
fprintf(fid, 'channel,max_err_uV,mean_err_uV\n');
allNames = [S.cfgRep.movNames, S.cfgRep.exitNames];
for k = 1:16
    fprintf(fid, '%s,%.4f,%.4f\n', allNames{k}, max(diffMat(:,k))*1e6, mean(diffMat(:,k))*1e6);
end
fclose(fid);

f = figure('Visible', 'off', 'Color', 'w', 'Position', [100 100 940 520]);
tiledlayout(2, 1, 'Padding', 'compact', 'TileSpacing', 'compact');
nexttile; hold on; grid on;
plot(tS(1:nChk), sum(S.qHist(1:nChk, 1:12), 2), 'k-', 'LineWidth', 1.4, 'DisplayName', 'MATLAB queue total (12 movements)');
plot(tS(1:nChk), sum(vC(1:nChk, 1:12), 2), '--', 'Color', [0.00 0.45 0.74], 'LineWidth', 1.2, 'DisplayName', 'Simscape \Sigma v_C (12 caps)');
ylabel('Total queue (veh = V)'); legend('Location', 'northwest');
text(0.01, 0.88, '(a)', 'Units', 'normalized', 'FontWeight', 'bold');

nexttile; grid on;
plot(tS(1:nChk), max(diffMat, [], 2) * 1e6, 'Color', [0.85 0.33 0.10], 'LineWidth', 1.0);
xlabel('Time (s)'); ylabel('Max |v_C - q_{MATLAB}| (\muV)');
text(0.01, 0.88, '(b)', 'Units', 'normalized', 'FontWeight', 'bold');

exportgraphics(f, fullfile(outFigs, 'sitra_twoway_simscape.png'), 'Resolution', 300);
savefig(f, fullfile(outFigs, 'sitra_twoway_simscape.fig'));
close(f);
end

function [hit, P] = connect_ps(sys, src, P, order, srcIsOutput)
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
error('TW5:port', 'No PS port accepted');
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
function ok = try_set(b, prm, val), try, set_param(b, prm, val); ok=true; catch, ok=false; end, end
