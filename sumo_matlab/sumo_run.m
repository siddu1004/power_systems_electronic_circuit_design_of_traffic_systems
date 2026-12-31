function M = sumo_run(cfg, name)
%SUMO_RUN  One SUMO run with the signals decided here, second by second.
%   cfg.map 'sitra2' or a RESCO map, cfg.seed, cfg.horizon [s]; see run_two_way_sitra.m and run_resco.m
%   name: Fixed (map's own program), SumoActuated, Webster, Actuated, MaxPressure, ICTM (junction setting), ICTMcity (planned greens)
cfg.actuated = strcmp(name, 'SumoActuated'); N = sumo_link('start', jsonencode(cfg)); nT = numel(N.tls); n = N.n;
if N.conflicts > 0, warning('sumo_run: %d conflicting green pairs in %s', N.conflicts, cfg.map); end
o = struct('gmin', 10, 'gmax', 50, 'change', 5, 'exitCap', 20, 'mMax', 4, 'planned', strcmp(name, 'ICTMcity'), 'green', [], 'frozenQ', Inf, 'exitDead', false);
if isfield(cfg, 'green'), o.green = cfg.green; end
st = cell(1, nT); P = cell(1, nT); ix = cell(1, nT);
for j = 1:nT, L = N.tls(j); ix{j} = L.first:(L.first + L.n - 1); P{j} = reshape(L.P, L.n, L.nP).'; end
v = zeros(1, 5*n); q0 = zeros(1, n); M.balance = 0; M.sumq = zeros(1, n); codes = zeros(1, nT); free = any(strcmp(name, {'Fixed', 'SumoActuated'}));
for t = 0:cfg.horizon-1
    z = v(1:n); arr = v(n+1:2*n); dep = v(2*n+1:3*n); f = v(3*n+1:4*n); hal = v(4*n+1:5*n);
    for j = 1:nT*~free
        i = ix{j};
        if size(P{j},1) == 1, codes(j) = 1; continue; end
        if strncmp(name, 'ICTM', 4), [a, st{j}] = ictm_general(t, z(i), arr(i), f(i), P{j}, st{j}, o, dep(i));
        else, [a, st{j}] = simple_controllers(name, z(i), arr(i), hal(i), P{j}, st{j}, o); end
        if a, codes(j) = a; elseif st{j}.timer <= 3, codes(j) = 100 + st{j}.next; else, codes(j) = 200 + st{j}.next; end
    end
    v = sumo_link('step', codes);
    M.balance = max(M.balance, max(abs(v(1:n) - (q0 + v(n+1:2*n) - v(2*n+1:3*n))))); q0 = v(1:n); M.sumq = M.sumq + q0;
end
r = sumo_link('finish'); M.delay = r.delay; M.vehicles = r.vehicles; M.finished = r.finished; M.longest_wait = r.longest_wait; M.conflicts = N.conflicts;
if isfield(r, 'teleports'), M.teleports = r.teleports; else, M.teleports = 0; end
end
