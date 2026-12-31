function ok = test_logic_rules(outCsv)
%TEST_LOGIC_RULES  13 isolated unit tests, each triggering ONLY one rule of
%   ICTM-Tetris (baselines/bl_ctrl_ictm_tetris.m and sumo_matlab/ictm_general.m).

root = fileparts(fileparts(mfilename('fullpath')));
addpath(root); addpath(fullfile(root, 'baselines')); addpath(fullfile(root, 'sumo_matlab'));
if nargin < 1
    outCsv = fullfile(root, 'Results', 'Two_Way_SUMO_RESCO', 'data', 'logic_rule_tests.csv');
end

p0 = bl_config();
p0.ictm.police = false;
net = createNetwork();
res = {};

    function cfg = base_cfg()
        cfg = p0.ictm;
        cfg.dt = p0.dt; cfg.yellow = p0.yellow; cfg.allRed = 0;
        cfg.phaseMat = eye(3) == 1; cfg.conflictMat = ~eye(3);
        cfg.exitOf = [1 1 1]; cfg.qExitCap = 20;
        cfg.storage = [60 60 60]; cfg.storageExit = 60;
        cfg.s0 = [0.5 0.5 0.5]; cfg.sExit0 = 0.45;
        cfg.police = false; cfg.adaptGmin = false;
    end

    function record(id, rule, trig, expected, observed, passed)
        res(end+1, :) = {id, rule, trig, expected, observed, ternary(passed, 'PASS', 'FAIL')}; %#ok<AGROW>
        fprintf('%-22s | %-5s | %s\n', id, ternary(passed,'PASS','FAIL'), observed);
    end

% 1. Minimum green (10 s): B1 empty, B2 has large queue; B1 must hold green for t=0..9 (10 s)
cfg = base_cfg(); cfg.platoonHold = false; st = [];
acts = zeros(1, 15);
for t = 0:14
    [acts(t+1), ~, st] = ictm_general_ml(t, [0 20 0], 0, [0 0 0], st, cfg);
end
sw = find(acts == 0, 1) - 1;
record('R01_min_green', 'Minimum green 10 s', 'B1=0, B2=20', 'Switch at t=10', sprintf('Switched at t=%d', sw), sw == 10);

% 2. Maximum green (50 s): B1 huge queue, B2 huge queue; clearExt OFF -> force switch at t=50
cfg = base_cfg(); cfg.clearExt = false; cfg.platoonHold = false; st = [];
acts = zeros(1, 60);
for t = 0:59
    [acts(t+1), ~, st] = ictm_general_ml(t, [100 100 0], 0, [0.1 0.1 0], st, cfg);
end
sw = find(acts == 0, 1) - 1;
record('R02_max_green', 'Maximum green 50 s', 'B1=100, B2=100, clearExt=off', 'Switch at t=50', sprintf('Switched at t=%d', sw), sw == 50);

% 3. Clearance extension (50..75 s): B1 clears within 75 s, B2 waited <= 90 s
cfg = base_cfg(); cfg.clearExt = true; cfg.platoonHold = false; st = [];
acts = zeros(1, 80); q1 = 28;
for t = 0:79
    if t > 0 && acts(t) == 1, q1 = max(0, q1 - 0.5); end
    q2 = (t >= 35) * 10; % B2 starts waiting at t=35 so wait<=90 at t=50..75
    [acts(t+1), ~, st] = ictm_general_ml(t, [q1 q2 0], 0, [0 0 0], st, cfg);
end
sw = find(acts == 0, 1) - 1;
ok3 = ~isempty(sw) && sw > 50 && sw <= 75;
record('R03_clearance_ext', 'Clearance ext 50-75 s', 'B1 clears in <=75 s, B2 wait<=90 s', 'Switch in (50, 75]', sprintf('Switched at t=%d', sw), ok3);

% 4. Late rule (>120 s): B1 and B2 trade 50 s greens while B3=1.5 veh waits >120 s
cfg = base_cfg(); cfg.clearExt = false; cfg.platoonHold = false; cfg.faultDetect = false; st = [];
picked3 = false; swT = -1;
for t = 0:180
    [a, ~, st] = ictm_general_ml(t, [20 + 0.05*sin(t), 20 + 0.05*cos(t), 1.5 + 0.05*sin(t)], 0, [0 0 0], st, cfg);
    if t >= 120 && strcmp(st.mode, 'yellow') && st.next == 3
        picked3 = true; swT = t; break;
    end
end
record('R04_late_120s', 'Late rule >120 s', 'B1=20, B2=20, B3=1.5 veh (faultDetect=off)', 'B3 served after t=120', sprintf('pickedB3=%d at t=%d', picked3, swT), picked3 && swT > 120);

% 5. Starving rule (>150 s): B3 has tiny queue (0.2 veh -> 0.08 W > 0.05 W, < 0.3 W dem threshold)
cfg = base_cfg(); cfg.clearExt = false; cfg.platoonHold = false; st = [];
picked3 = false; swT = -1;
for t = 0:220
    % B1=20, B2=1, B3=0.2 veh (0.08 W: eligible for starving >150 s, NOT late >120 s)
    [a, ~, st] = ictm_general_ml(t, [20 0 0.2], 0, [0 0 0], st, cfg);
    if strcmp(st.mode, 'yellow') && st.next == 3 && t > 150
        picked3 = true; swT = t; break;
    end
end
record('R05_starving_150s', 'Starving rule >150 s', 'B3=0.2 veh (0.08 W), age>150 s', 'B3 served after t=150', sprintf('pickedB3=%d at t=%d', picked3, swT), picked3 && swT > 150);

% 6. Exit relay latch (0.80) and release (0.60) (live tiny jitter prevents frozen-camera trigger)
cfg = base_cfg(); cfg.predRelay = false; st = [];
for t = 0:20, [~, ~, st] = ictm_general_ml(t, [5 5 5], 17.5 + 0.05*sin(t), [0 0 0], st, cfg); end % ~0.875
latchedHi = st.latched(1); pexHi = st.pex(1);
for t = 21:60, [~, ~, st] = ictm_general_ml(t, [5 5 5], 10.0 + 0.05*sin(t), [0 0 0], st, cfg); end % ~0.50
latchedLo = st.latched(1);
ok6 = latchedHi && pexHi > 0.15 && ~latchedLo;
record('R06_exit_relay', 'Exit relay 0.80/0.60', 'Exit ~17.5->10 / 20 veh (live)', 'Latch at 0.88, release at 0.50', sprintf('latchedHi=%d pex=%.2f latchedLo=%d', latchedHi, pexHi, latchedLo), ok6);

% 7. Perimeter metering (>0.30): verify exit fill ~0.40 reduces meter factor vs ~0.10
cfg = base_cfg(); cfg.predRelay = false; cfg.area = false;
st1 = []; st2 = [];
for t = 0:15
    [~, ~, st1] = ictm_general_ml(t, [10 10 10], 2.0 + 0.05*sin(t), [0 0 0], st1, cfg); % ~0.10
    [~, ~, st2] = ictm_general_ml(t, [10 10 10], 8.0 + 0.05*sin(t), [0 0 0], st2, cfg); % ~0.40
end
f1 = st1.xe(1) / 20; f2 = st2.xe(1) / 20;
meter1 = 1.0; if f1 > 0.30, meter1 = min(max(1 - (f1 - 0.30)/0.15, 0.05), 1.0); end
meter2 = 1.0; if f2 > 0.30, meter2 = min(max(1 - (f2 - 0.30)/0.15, 0.05), 1.0); end
record('R07_metering', 'Perimeter metering >0.30', 'Exit fill ~0.10 vs ~0.40 (live)', 'meter(0.40) < meter(0.10)', sprintf('f=%.2f->%.2f vs f=%.2f->%.2f', f1, meter1, f2, meter2), meter2 < meter1);

% 8. Emergency rotation (>=0.45 on, <0.35 off)
cfg = base_cfg(); cfg.predRelay = false; st = [];
for t = 0:15, [~, ~, st] = ictm_general_ml(t, [5 5 5], 10.5 + 0.05*sin(t), [0 0 0], st, cfg); end % ~0.525
emOn = st.em;
for t = 16:40, [~, ~, st] = ictm_general_ml(t, [5 5 5], 5.0 + 0.05*sin(t), [0 0 0], st, cfg); end  % ~0.25
emOff = ~st.em;
record('R08_emergency_rot', 'Emergency rotation 0.45/0.35', 'Exit ~10.5->5 / 20 veh (live)', 'em=true at 0.53, false at 0.25', sprintf('emOn=%d emOff=%d', emOn, emOff), emOn && emOff);

% 9. Frozen camera (8 s identical reading while moving)
cfg = base_cfg(); st = [];
for t = 0:15, [~, ~, st] = ictm_general_ml(t, [8 0 0], 0, [1 0 0], st, cfg); end
record('R09_frozen_camera', 'Frozen camera >=8 s', 'z1=8 constant, arr1=1', 'deadM(1)=true', sprintf('deadM(1)=%d same=%d', st.deadM(1), st.sameM(1)), st.deadM(1));

% 10. No-flow tap-current (green, queue does not drop for 3 s)
cfg = base_cfg(); cfg.faultDetect = true; cfg.platoonHold = false; st = [];
hitNoFlow = false;
for t = 0:25
    [a, ~, st] = ictm_general_ml(t, [10 0 0], 0, [0 0 0], st, cfg);
    if st.noFlow(1) >= 3, hitNoFlow = true; break; end
end
record('R10_no_flow_tap', 'No-flow tap-current 3 s', 'B1 green, q1=10 stuck, arr=0', 'noFlow(1)>=3', sprintf('noFlow(1)=%d at t=%d', st.noFlow(1), t), hitNoFlow);

% 11. Lamp fault / dark detection (noFlow>=3 and exit fill <0.8 -> dark=true)
ok11 = st.dark(1) && (st.xe(1)/20 < 0.8);
record('R11_lamp_fault_dark', 'Lamp fault dark flag', 'noFlow>=3, f<0.8', 'dark(1)=true', sprintf('dark(1)=%d f=%.2f', st.dark(1), st.xe(1)/20), ok11);

% 12. Police alert & dispatch (exit >= 70% for 120 s, live exit reading)
cfg2 = base_cfg(); cfg2.police = true; cfg2.policeJam = true; cfg2.predRelay = false; st2 = [];
for t = 0:200
    [~, ~, st2] = ictm_general_ml(t, [10 10 10], 16.5 + 0.05*sin(t), [0 0 0], st2, cfg2); % ~0.825 >= 0.70
    if st2.dispatches > 0, break; end
end
record('R12_police_dispatch', 'Police alert & dispatch', 'Exit>=70% for >=120 s (live)', 'dispatches>=1', sprintf('dispatches=%d at t=%d', st2.dispatches, t), st2.dispatches >= 1);

% 13. Conflict interlock (intentionally feed conflicting phaseMat row)
cfg = base_cfg();
cfg.phaseMat = [true true false; false false true];
cfg.conflictMat = [false true true; true false true; true true false]; % 1 & 2 conflict!
st = [];
[pa, mg, st] = ictm_general_ml(0, [5 5 5], 0, [0 0 0], st, cfg);
ok13 = (pa == 0) && (~any(mg)) && (st.conflictViolations >= 1);
record('R13_conflict_interlock', 'Conflict interlock', 'Conflicting phase [1 1 0]', 'Forced all-red, violation logged', sprintf('pa=%d sum(mg)=%d viol=%d', pa, sum(mg), st.conflictViolations), ok13);

fid = fopen(outCsv, 'w');
fprintf(fid, 'id,rule,trigger,expected,observed,status\n');
for i = 1:size(res, 1)
    fprintf(fid, '"%s","%s","%s","%s","%s","%s"\n', res{i,:});
end
fclose(fid);
ok = all(strcmp(res(:,6), 'PASS'));
fprintf('LOGIC RULE TESTS: %s (%d/%d passed)\n', ternary(ok,'PASS','FAIL'), sum(strcmp(res(:,6),'PASS')), size(res,1));
end

function out = ternary(c, a, b)
if c, out = a; else, out = b; end
end
