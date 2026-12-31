function [act, st] = ictm_general(t, z, arr, f, P, st, o, dep)
%ICTM_GENERAL  ICTM-Tetris for one junction with any movements, phases and exits.
%   z   camera queue per movement      arr  vehicles counted in      f  fill of the exit of each movement (0..1)
%   P   phases x movements (1 = green) o    options (see ictm_options)
%   act phase number, or 0 while the signal changes; st.next is then the coming phase
%   Rules and numbers are those of baselines/bl_ctrl_ictm_tetris.m. New here: the score of a phase is the sum over its
%   movements, and every movement looks at its own exit. Not included: police officers.
%   o.frozenQ = 0.5 as in the original for smooth queues. In SUMO a queue of whole vehicles may stand still at red without a
%   fault, so there o.frozenQ = Inf: a reading is frozen only if vehicles are counted in and it does not change.
%   dep (optional): counted departures, used only for the no-flow test when a phase has several movements.
n = numel(z); W = .4;
if isempty(st)
    st = struct('phase', 1, 'mode', 'g', 'timer', 0, 'next', 1, 'x', zeros(1,n), 's', .5*ones(1,n), 'lev', .05*ones(1,n), 'tr', zeros(1,n), 'nu', zeros(1,n), 'zp', [], 'same', zeros(1,n), ...
        'last', zeros(1,n), 'wait', zeros(1,n), 'fp', zeros(1,n), 'rise', zeros(1,n), 'latch', false(1,n), 'pex', zeros(1,n), 'em', false, 'lim', .85*ones(1,n), 'spill', false(1,n), 'inc', -1e9*ones(1,n), ...
        'gmin', o.gmin, 'blk', 0, 'nf', 0, 'pq', [], 'sref', .5*ones(1,n), 'spUntil', -1, 'spOn', false, 'dark', false, 'plan', o.gmin, 'why', '');
end
on = false(1,n); if st.mode == 'g', on = P(st.phase,:) > 0; end
% ---- 1. queue estimate, learned arrivals, frozen camera
xo = st.x; xm = xo + arr; if st.timer > 0, xm(on) = max(0, xm(on) - st.s(on)); end
if ~isempty(st.zp), h = abs(z - st.zp) < 1e-9 & (arr > 0 | z > o.frozenQ); st.same(h) = st.same(h) + 1; st.same(~h) = 0; end
st.zp = z; dead = st.same >= 8; K = .6*ones(1,n); K(abs(z - xm) >= 3) = .25;
st.nu(~dead) = .98*st.nu(~dead) + .02*(z(~dead) - xm(~dead)).^2; R = max(st.nu - .1, 0); j = R > 1e-3;
K(j) = min(K(j), max((sqrt(.01 + .4*R(j)) - .1)./(2*R(j)), .15)); st.x = max(0, xm + K.*(z - xm)); st.x(dead) = xm(dead);
lo = st.lev; st.lev = .05*arr + .95*(lo + st.tr); st.tr = .01*(st.lev - lo) + .99*st.tr;
% ---- 2. learned discharge
if st.timer > 3 && st.nf == 0
    m = xo + arr - st.x; j = on & xo > 2 & ~dead & m > 0 & m < o.mMax;
    st.s(j) = st.s(j) + .05*(m(j) - st.s(j)); st.sref(j) = max(st.sref(j)*(1 - 1e-3), st.s(j));
end
% ---- 3. exits: relay, room, metering, emergency
f = min(1, f); st.rise = .9*st.rise + .1*(f - st.fp); st.fp = f;
trig = f >= .8 | (f + 60*st.rise >= .8 & f >= .5); st.latch(trig) = true; st.latch(~trig & f < .6) = false;
g = zeros(1,n); g(st.latch) = min(max((f(st.latch) - .6)/.4, .15), 1); st.pex = max(g, st.pex - .02);
fm = mean(f); if fm >= .45, st.em = true; elseif fm < .35, st.em = false; end
full = f >= .95; j = full & ~st.spill; st.lim(j) = max(.6, st.lim(j) - .05); st.inc(j) = t; st.spill = full;
if mod(t, 300) == 0, j = t - st.inc >= 300; st.lim(j) = min(.85, st.lim(j) + .01); end
room = f < st.lim + .05; mu = ones(1,n); j = f > .3; mu(j) = min(max(1 - (f(j) - .3)/.15, .05), 1);
if mod(t, 10) == 0
    if fm >= .25 || any(dead) || o.exitDead || st.dark || median(st.sref./max(st.s, 1e-3)) >= 1.12, st.spUntil = t + 300; end
    st.spOn = t < st.spUntil;
end
% ---- 4. score of each movement and phase
V = W*st.x; Vn = V; if st.spOn, Vn = max(V - .25*W*f*o.exitCap, 0); end
S = Vn .* (1 + .02*(t - st.last)) .* (1 - st.pex) .* (1 - f.^2) .* mu .* st.s; el_ = room & V > .05; S(~el_) = 0; ps = (P*S.').';
age = (V > .05).*(t - st.last); st.wait(~(V > .3 & room) | on) = t; st.last(on & V > .05) = t;
% ---- 5. green, but nothing moves
if any(on)
    q = z(on); if any(dead(on)), q = st.x(on); end
    if nargin > 7 && ~isempty(dep), st.nf = (st.nf + 1)*(st.timer > 3 && sum(q) > 2.5 && sum(dep(on)) == 0);
    else, q = sum(q); st.nf = (st.nf + 1)*(~isempty(st.pq) && st.timer > 3 && q > 1 && q >= st.pq + sum(arr(on)) - .05); st.pq = q; end
    st.dark = st.nf >= 3 && fm < .8;
end
% ---- 6. signal timing
if st.mode == 'y'
    if st.timer >= o.change
        st.phase = st.next; st.mode = 'g'; st.timer = 0; st.blk = 0; st.nf = 0; st.pq = []; on = P(st.phase,:) > 0;
        j = on & V > .05; Tg = (2.5 + 1.15*min(V, max(1 - f, 0)*W*o.exitCap)./(W*st.s)).*(1 - .5*st.pex); st.plan = o.gmin; if any(j), st.plan = min(max(max(Tg(j)), o.gmin), o.gmax); end
    end
    return_();  return
end
el = st.timer; c = st.phase; nP = size(P,1); Vc = sum(V(on)); if el < st.gmin, return_(); return; end
if st.em
    if Vc < .5 || el >= 50, go(mod(c, nP) + 1, 'emergency'); end
    return_(); return
end
forced = el >= o.gmax; wt = t - st.wait;
if forced && el < 1.5*o.gmax
    Tc = max(st.x(on)./max(st.s(on) - max(st.lev(on), 0), .05)); if Tc <= 1.5*o.gmax - el && all(wt(~on) <= 90), forced = false; end
end
fin = forced; plat = any(arr(on) > 0);
if ~fin
    if any(~on & wt > 120), fin = true; end
    if Vc > .05 && ~any(room(on) & V(on) > .05), st.blk = st.blk + 1; else, st.blk = 0; end
    if (Vc < .1 && ~plat) || st.blk >= 3 || st.nf >= 3
        fin = true; if Vc < .1 && el <= st.gmin + 1, st.gmin = max(7, st.gmin - 1); end
    elseif el >= st.plan && Vc >= 2, st.gmin = min(o.gmin, st.gmin + .5); end
    if o.planned && ~fin && el >= st.plan && ~plat, fin = true; end
end
if fin
    if forced, ps(c) = -1; end
    pick = 0; j = find(wt > 120); if ~isempty(j), [~, i] = max(wt(j)); pick = best(j(i)); st.why = 'late'; end
    if ~pick, j = find(el_ & age > 150); if ~isempty(j), [~, i] = max(age(j)); pick = best(j(i)); st.why = 'starving'; end, end
    if ~pick
        [~, pick] = max(ps); st.why = 'score'; if o.planned && ~forced && ps(c) >= .85*ps(pick) && ps(c) > 0, pick = c; end
    end
    if pick == c, st.plan = min(o.gmax, el + 10); else, go(pick, st.why); end
end
return_();
    function k = best(i)          % the best phase that serves movement i; 0 if only the ended phase does
        r = ps; r(~P(:,i).') = -Inf; if forced, r(c) = -Inf; end
        [v, k] = max(r); if isinf(v), k = 0; end
    end
    function go(k, why)
        if k ~= st.phase, st.next = k; st.mode = 'y'; st.timer = 0; st.why = why; end
    end
    function return_()
        act = st.phase*(st.mode == 'g'); st.timer = st.timer + 1;
    end
end
