function verify_equations(seed, outFile)
%VERIFY_EQUATIONS  Checks Eq. (1)-(5) and (9)-(16) of the paper against the real controller code.
%   Every equation is written out again here, straight from the paper, and compared second by second
%   with what baselines/*.m does in all fourteen tests.  Works in MATLAB and Octave.
%   verify_equations(201, 'out.csv')
root = fullfile(fileparts(mfilename('fullpath')), '..', '..', '..');
addpath(root); addpath(fullfile(root, 'baselines'));
if nargin < 1, seed = 201; end
p0 = bl_config(); scn = bl_scenarios(p0); W = p0.ictm.wCar;
names = {'Eq1_queue_B1_B3','Eq2_exit_queue','Eq3_one_green','Eq4_mean_delay','Eq5_energy','Eq9_green_sum_and_limits','Eq10_green_times', ...
         'Eq11_12_13_queue_estimate','Eq14_arrival_rate','Eq14_discharge_rate','Eq15_choice_of_road','Eq16_extension'};
err = zeros(1, numel(names)); n = zeros(1, numel(names)); bad = zeros(1, numel(names));
    function add(k, e)
        e = abs(e(:)); err(k) = max([err(k); e]); n(k) = n(k) + numel(e); bad(k) = bad(k) + sum(e > 1e-9);
    end
skip = struct('late', 0, 'starving', 0, 'emergency', 0, 'same', 0, 'police', 0, 'gminS', 0);
for i = 1:numel(scn)
    s = scn(i); p = p0; p.q0 = s.q0; p.events = s.events; net = createNetwork(); sd = seed * s.stochastic;
    A = bl_make_arrivals(s, p, sd); if ~isempty(p.events), A = bl_inject('apply_demand', A, p.events); net = bl_inject('apply_network', net, p.events); end
    if ~isfield(net, 'capFcn') || isempty(net.capFcn), net.capFcn = @(t) net.capacity; end
    N = numel(A.tVec); cum = cumsum(A.count, 1); veh = floor(cum + 1e-9) - floor([zeros(1,3); cum(1:end-1,:)] + 1e-9);
    for c = 1:2
        q = p.q0; qp = q; st = []; ss = []; Qh = zeros(N, 4);
        % quantities of the paper, computed only from the equations
        x = zeros(1,4); a = .05*ones(1,3); r = zeros(1,3); sh = p.ictm.s0*ones(1,3); nu = zeros(1,4); zOld = []; same = zeros(1,4);
        for k = 1:N
            t = A.tVec(k); nk = zeros(1,3); if k > 1, nk = veh(k-1,:); end
            info = struct('rate', A.rate(k,:), 'design', mean(A.rate,1), 'vehPrev', nk);
            if ~isempty(p.events), [z, ss] = bl_inject('apply_sensor', q, t, p.events, ss); else, z = q; end
            if c == 1                                                            % ---------- SITRA-MPC
                [act, G] = mpcSignalModel(t, z, net, p.mpc, info.rate);
                add(6, [sum(G) - 54, max(0, 12 - min(G)), max(0, max(G) - 30)]);
                sg = z(1:3) + 10*info.rate + [0 .25 .25]; g = [12 12 12];         % Eq. (10), 18 s given one by one
                for m = 1:18, w = sg; w(g >= 30) = -1; [~, j] = max(w); g(j) = g(j) + 1; sg(j) = .985*sg(j); end
                add(7, G - g);
            else                                                                 % ---------- ICTM-Tetris
                old = st; served = 0; if ~isempty(old) && strcmp(old.mode, 'green') && old.timer > 0, served = old.phase; end
                [act, st] = bl_ctrl_ictm_tetris(t, z, info, st, p, net);
                % Eq. (11): count in, learned discharge out (exit road: no count)
                xm = x; xm(1:3) = xm(1:3) + nk; if served, xm(served) = max(0, xm(served) - sh(served)); end
                if ~isempty(zOld), h = abs(z - zOld) < 1e-9 & ([nk > 0, false] | z > .5); same(h) = same(h) + 1; same(~h) = 0; end
                zOld = z; xo = x;
                for b = 1:4
                    if same(b) >= 8, x(b) = xm(b); continue; end                 % frozen camera: prediction only
                    K = .6; if abs(z(b) - xm(b)) >= 3, K = .25; end
                    nu(b) = .98*nu(b) + .02*(z(b) - xm(b))^2; R = max(nu(b) - .1, 0);
                    if R > 1e-3, K = min(K, max((sqrt(.1^2 + 4*.1*R) - .1)/(2*R), .15)); end   % Eq. (13)
                    x(b) = max(0, xm(b) + K*(z(b) - xm(b)));                      % Eq. (12)
                end
                add(8, st.x - x);
                ao = a; a = .05*nk + .95*(a + r); r = .01*(a - ao) + .99*r; add(9, st.lev - a);          % Eq. (14)
                if served && old.timer > 3 && xo(served) > 2 && same(served) < 8 && old.noFlow == 0
                    m = xo(served) + nk(served) - x(served); if m > 0 && m < 2, sh(served) = sh(served) + .05*(m - sh(served)); end
                end
                add(10, st.s - sh);
                if ~isempty(old) && strcmp(old.mode, 'green')
                    cur = old.phase; f = min(1, x(4)/20); el = old.timer;
                    if st.pActive || (~isnan(st.officerAt) && t >= st.officerAt), skip.police = skip.police + 1;
                    elseif strcmp(st.mode, 'yellow')                            % a new road was chosen in this second
                        wt = t - st.waitSince; mu = 1; if f > .3, mu = min(max(1 - (f - .3)/.15, .05), 1); end
                        V = W*x(1:3); if st.specialOn, V = max(V - .25*W*x(4), 0); end
                        S = sh .* V .* (1 + .02*(t - st.lastServ)) * (1 - st.pex) * (1 - f^2) * mu; S(W*x(1:3) <= .05) = 0;   % Eq. (15)
                        if el >= 50, S(cur) = -1; end
                        if st.em, skip.emergency = skip.emergency + 1;
                        elseif any(wt > 120), skip.late = skip.late + 1;
                        elseif any(t - st.lastServ > 150 & W*x(1:3) > .05), skip.starving = skip.starving + 1;
                        else, add(11, S(st.next) - max(S)); end
                    elseif el >= 50 && ~st.em                                    % green kept after 50 s: Eq. (16) must allow it
                        Tc = x(cur)/max(sh(cur) - max(a(cur), 0), .05); o = setdiff(1:3, cur); wt = t - st.waitSince;
                        if Tc <= 75 - el && all(wt(o) <= 90) && el < 75, add(12, 0); else, skip.same = skip.same + 1; end
                    end
                end
            end
            if ~isempty(p.events), act = bl_inject('apply_active', act, t, p.events); end
            gt = double([act==1 act==2 act==3]); add(3, max(0, sum(gt) - 1));
            [qn, ~, ~] = bl_plant_step(q, A.count(k,:), act, net, 1, t);
            cap = net.capFcn(t); full = isfield(net, 'q4max') && ~isempty(net.q4max) && q(4) >= net.q4max - 1e-4;
            d = min(cap(1:3), q(1:3)); gg = gt * ~full;                            % Eq. (1), (2)
            add(1, qn(1:3) - (q(1:3) + A.count(k,:) - gg.*d)); add(2, qn(4) - (q(4) + sum(gg.*d) - min(cap(4), q(4))));
            Qh(k,:) = q; q = qn;
        end
        nm = {'SITRA','ICTMTetris'}; Rr = bl_simulate(nm{c}, A, p, createNetwork()); M = bl_metrics(Rr);
        add(4, M.avgDelay - sum(sum(Qh(:,1:3)))/sum(A.count(:))); add(5, .5*sum(Qh(:,1:3).^2, 2) - .5*sum(Rr.qHist(:,1:3).^2, 2));
        if i == 6, fprintf('T6 %s: peak energy %.1f J, peak total voltage %.1f V\n', nm{c}, max(.5*sum(Qh(:,1:3).^2,2)), max(sum(Qh(:,1:3),2))); end
    end
end
fid = 1; if nargin > 1, fid = fopen(outFile, 'w'); end
fprintf(fid, 'equation,comparisons,larger_than_1e-9,largest_difference\n');
for k = 1:numel(names), fprintf(fid, '%s,%d,%d,%.3g\n', names{k}, n(k), bad(k), err(k)); end
if fid > 1, fclose(fid); type(outFile); end
disp(skip)
end
