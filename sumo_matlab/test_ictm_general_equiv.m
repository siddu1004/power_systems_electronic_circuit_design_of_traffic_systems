function ok = test_ictm_general_equiv(outCsv)
%TEST_ICTM_GENERAL_EQUIV  Acceptance test C: ictm_general configured for
%   3 approaches, 1 exit, eye(3) phases, allRed=0, police=false must produce
%   ZERO decision differences second-by-second against bl_ctrl_ictm_tetris
%   (police=false) across all 14 scenarios, seed 201.

root = fileparts(fileparts(mfilename('fullpath')));
addpath(root);
addpath(fullfile(root, 'baselines'));
addpath(fullfile(root, 'sumo_matlab'));

if nargin < 1
    outCsv = fullfile(root, 'Results', 'Two_Way_SUMO_RESCO', 'data', 'accept_c_general_equiv.csv');
end

p0 = bl_config();
p0.ictm.police = false;
scn = bl_scenarios(p0);

% Build matching cfg struct for ictm_general
cfg = p0.ictm;
cfg.dt = p0.dt;
cfg.yellow = p0.yellow;
cfg.allRed = 0;
cfg.phaseMat = eye(3) == 1;
cfg.conflictMat = ~eye(3);
cfg.exitOf = [1 1 1];
cfg.qExitCap = p0.ictm.q4Cap;
cfg.storage = repmat(p0.ictm.storage, 1, 3);
cfg.storageExit = p0.ictm.storage;
cfg.s0 = repmat(p0.ictm.s0, 1, 3);
cfg.sExit0 = p0.ictm.s40;
cfg.police = false;

rows = cell(numel(scn), 5);
totalDiff = 0;
for i = 1:numel(scn)
    s = scn(i); p = p0; p.q0 = s.q0; p.events = s.events;
    net = createNetwork(); sd = 201 * s.stochastic;
    A = bl_make_arrivals(s, p, sd);
    if ~isempty(p.events)
        A = bl_inject('apply_demand', A, p.events);
        net = bl_inject('apply_network', net, p.events);
    end
    N = numel(A.tVec);
    cum = cumsum(A.count, 1);
    veh = floor(cum + 1e-9) - floor([zeros(1,3); cum(1:end-1,:)] + 1e-9);

    q1 = p.q0; q2 = p.q0;
    st1 = []; st2 = []; ss1 = []; ss2 = [];
    nDiff = 0; firstT = -1; maxXdiff = 0;
    for k = 1:N
        t = A.tVec(k);
        nk = zeros(1,3); if k > 1, nk = veh(k-1,:); end
        info = struct('rate', A.rate(k,:), 'design', mean(A.rate,1), 'vehPrev', nk);
        if ~isempty(p.events)
            [z1, ss1] = bl_inject('apply_sensor', q1, t, p.events, ss1);
            [z2, ss2] = bl_inject('apply_sensor', q2, t, p.events, ss2);
        else
            z1 = q1; z2 = q2;
        end
        [a1, st1] = bl_ctrl_ictm_tetris(t, z1, info, st1, p, net);
        [a2, mv2, st2] = ictm_general_ml(t, z2(1:3), z2(4), nk, st2, cfg);
        assert(sum(mv2) <= 1, 'Conflict detected in 1-way test');
        if a1 ~= a2
            nDiff = nDiff + 1;
            if firstT < 0, firstT = t; end
        end
        maxXdiff = max(maxXdiff, max(abs([st2.x st2.xe] - st1.x)));

        if ~isempty(p.events)
            a1 = bl_inject('apply_active', a1, t, p.events);
            a2 = bl_inject('apply_active', a2, t, p.events);
        end
        [q1, ~, ~] = bl_plant_step(q1, A.count(k,:), a1, net, 1, t);
        [q2, ~, ~] = bl_plant_step(q2, A.count(k,:), a2, net, 1, t);
    end
    totalDiff = totalDiff + nDiff;
    rows(i, :) = {s.id, N, nDiff, firstT, maxXdiff};
    fprintf('T%02d (%s): steps=%d diffs=%d first_t=%g max_x_diff=%.3g\n', ...
        i, s.id, N, nDiff, firstT, maxXdiff);
end

fid = fopen(outCsv, 'w');
fprintf(fid, 'scenario,steps,decision_diffs,first_diff_t,max_estimator_diff\n');
for i = 1:numel(scn)
    fprintf(fid, '%s,%d,%d,%g,%.6g\n', rows{i,1}, rows{i,2}, rows{i,3}, rows{i,4}, rows{i,5});
end
fclose(fid);
ok = (totalDiff == 0);
fprintf('ACCEPTANCE TEST C: %s (total diffs = %d)\n', ternary(ok, 'PASS', 'FAIL'), totalDiff);
end

function out = ternary(c, a, b)
if c, out = a; else, out = b; end
end
