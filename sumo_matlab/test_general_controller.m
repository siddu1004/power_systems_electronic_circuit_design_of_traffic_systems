function bad = test_general_controller(seed)
%TEST_GENERAL_CONTROLLER  With three roads, one exit and one road per phase, ictm_general must decide exactly like
%   baselines/bl_ctrl_ictm_tetris.m (police off in both) in every second of the fourteen tests.
root = fileparts(fileparts(mfilename('fullpath'))); addpath(root); addpath(fullfile(root, 'baselines'));
if nargin < 1, seed = 201; end
p0 = bl_config(); p0.ictm.police = false; p0.ictm.alert = false; scn = bl_scenarios(p0); bad = zeros(1, numel(scn)); first = nan(1, numel(scn));
o = struct('gmin', 10, 'gmax', 50, 'change', 3, 'exitCap', 20, 'mMax', 2, 'planned', false, 'frozenQ', .5, 'exitDead', false);
for i = 1:numel(scn)
    s = scn(i); p = p0; p.q0 = s.q0; p.events = s.events; net = createNetwork(); A = bl_make_arrivals(s, p, seed*s.stochastic);
    if ~isempty(p.events), A = bl_inject('apply_demand', A, p.events); net = bl_inject('apply_network', net, p.events); end
    if ~isfield(net, 'capFcn') || isempty(net.capFcn), net.capFcn = @(t) net.capacity; end
    cum = cumsum(A.count, 1); veh = floor(cum + 1e-9) - floor([zeros(1,3); cum(1:end-1,:)] + 1e-9); q = p.q0; sa = []; sb = []; ss = [];
    for k = 1:numel(A.tVec)
        t = A.tVec(k); nk = zeros(1,3); if k > 1, nk = veh(k-1,:); end
        if ~isempty(p.events), [z, ss] = bl_inject('apply_sensor', q, t, p.events, ss); else, z = q; end
        [a, sa] = bl_ctrl_ictm_tetris(t, z, struct('rate', A.rate(k,:), 'design', mean(A.rate,1), 'vehPrev', nk), sa, p, net);
        o.exitDead = sa.dead(4); [b, sb] = ictm_general(t, z(1:3), nk, sa.x(4)/20*ones(1,3), eye(3), sb, o);
        if a ~= b, bad(i) = bad(i) + 1; if isnan(first(i)), first(i) = t; end, end
        if ~isempty(p.events), a = bl_inject('apply_active', a, t, p.events); end
        q = bl_plant_step(q, A.count(k,:), a, net, 1, t);
    end
end
fprintf('seed %d, seconds with a different decision in T1..T14: %s\n', seed, mat2str(bad)); if any(bad), fprintf('first at: %s\n', mat2str(first)); end
end
