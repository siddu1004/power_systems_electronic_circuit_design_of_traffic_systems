function [active, st] = bl_ctrl_ictm_tetris(t, q, info, st, p, net) %#ok<INUSD>
%BL_CTRL_ICTM_TETRIS  FULL ICTM-Tetris (final version, v1..v13 integrated) on the
%   3-approach SITRA bench.
%
%   ICTM-Tetris = Intra-City Traffic Management, Tetris core. MATLAB port of the
%   final controller used in the SUMO validation (blocktetris/sumo_experiments.py:
%   Runner.bt / on_green_bt / relay / special_check / police_*, options
%   BT_V13F = "ICTM-Tetris"), adapted to this plant: 3 approaches B1..B3, each
%   its own phase, all discharging into the exit road B4.
%
%   Layers (all switchable in p.ictm, bl_config.m):
%    v1/v3  Tetris core: every approach is a stack of vehicle blocks (weight
%           0.4 W per car = capacitor charge). Placement score
%             s = (V + 0.01 (V/0.55) age) (1 - p_exit) (1 - f_exit^2)
%           low mark 0.5 W, tap-current test (green but stack not draining ->
%           end, "v3"), platoon hold, rolling re-placement every 5 s when
%           another stack drains > 2x faster (+0.05 W/s)
%    v7     green min / max (bench: 10 / 40 s like the v3 core; city: 15 / 70 s),
%           35 s minimum when saturated, planned green (city setting)
%             T = (2.5 + 1.15 min(V, room) tau)(1 - 0.5 p_exit),
%           120 s service guarantee, starving stacks (> 150 s) served first
%    v2/v4  relay on the exit road: latch at 0.8 fill, release 0.6, pressure
%           clip((f-0.6)/0.4, 0.15, 1), predictive trigger f + 60 df/dt >= 0.8;
%           perimeter metering above 0.30 accumulation; emergency rotation
%           (>= 0.45 on, < 0.35 off)
%    v11    robust estimator per approach: KCL prediction (detector counts in,
%           learned discharge out) + Kalman update of the camera reading,
%           chi^2 gate (nu^2/S > 9 rejected), Huber weighting, frozen-camera
%           test (dead camera -> counts only), non-negative / storage bounds
%    v12b   learned discharge time tau per approach (EWMA), smart police alerts
%           (green >= 30 s, stack > 1 W, no movement, exit not full; at most one
%           per 10 min)
%    v10    adaptive fixed time (gmin shrinks to >= 7 s when wasted, grows back),
%           block area of the exit road (base 0.85, -0.05 per spill-back,
%           +0.01 per 5 quiet minutes)
%    v8/v13 special mode (held 300 s) on degraded discharge (tau +12 %), high
%           accumulation (>= 0.25), dead camera or dark lamp: adds back-pressure
%           (0.25 x exit load)
%    v13    police: alert -> officer (3 available, arrives after 300 s) takes the
%           junction, longest queue first (10..60 s per arm), leaves after 300 s
%           of calm; also on a 120 s jam (exit >= 70 %)
%   Not applicable on this single-junction plant (documented, kept off):
%   rerouting and Google-Maps fusion (no alternative routes), signal-off in
%   light traffic (the plant has no give-way discharge: a dark signal passes
%   nothing), head-of-line attribution (one movement per approach).
%
%   Inputs are the same as for every bl_ctrl_*: q from the (possibly faulty)
%   sensor, info.vehPrev from the upstream detectors. It does NOT use
%   info.rate / info.design. All decisions + police log are kept in st.

o  = p.ictm;
DT = p.dt;
W  = o.wCar;                      % weight units per vehicle (car = 0.4 W)

if isempty(st)
    st = init_state(o);
end

z   = q(:).';                     % camera / detector reading (may be faulty)
arr = info.vehPrev(:).';          % upstream detector counts (vehicles)

% =============================== estimator (v11) ============================
xBefore = st.x;
served  = 0;
if strcmp(st.mode,'green'), served = st.phase; end
pred = st.x;
pred(1:3) = pred(1:3) + arr;
depModel = zeros(1,4);
if served > 0 && st.timer > 0 && st.noFlow == 0
    depModel(served) = min(pred(served), st.s(served) * DT);
end
pred = pred - depModel;
pred(4) = pred(4) + sum(depModel(1:3));     % what B1..B3 discharge enters B4 (KCL)
pred(4) = pred(4) - min(pred(4), st.s4 * DT);
pred = min(max(pred, 0), o.storage);
st.lam = st.lam + 0.02 * (arr - st.lam);
% ---- v14 learning: arrival trend (Holt) + rhythm (periodic platoon profile) ----
if o.learnTime
    levOld = st.lev;
    st.lev = o.hAlpha * arr + (1 - o.hAlpha) * (st.lev + st.tr);
    st.tr  = o.hGamma * (st.lev - levOld) + (1 - o.hGamma) * st.tr;
    for kP = 1:numel(o.periods)
        bin = floor(mod(t, o.periods(kP)) / o.binW) + 1;
        st.prof{kP}(:, bin) = (1 - o.pEta) * st.prof{kP}(:, bin) + o.pEta * arr(:);
    end
end
if strcmp(o.estimator, 'v3')
    % v3 observer (bench-proven): KCL prediction + camera fusion with sanity gain,
    % frozen reading (8 s identical while moving) -> trust the model
    pv = xBefore; pv(1:3) = pv(1:3) + arr;
    if served > 0 && st.timer > 0
        pv(served) = max(0, pv(served) - st.s(served) * DT);
    end
    if ~isempty(st.zPrev)
        hit = abs(z - st.zPrev) < 1e-9 & ([arr > 0, false] | (z > 0.5));
        st.same(hit) = st.same(hit) + 1; st.same(~hit) = 0;
    end
    for b = 1:4
        st.dead(b) = st.same(b) >= o.frozenS;
        if st.dead(b)
            st.x(b) = pv(b);
        else
            if abs(z(b) - pv(b)) < 3, gain = 0.6; else, gain = 0.25; end
            if o.adaptR
                % v14 noise learning: innovation variance -> camera noise R -> Kalman gain
                nu = z(b) - pv(b);
                st.nuVar(b) = (1 - o.rEta) * st.nuVar(b) + o.rEta * nu^2;
                Rh = max(st.nuVar(b) - o.qProc, 0);
                if Rh > 1e-3
                    Kss = (sqrt(o.qProc^2 + 4 * o.qProc * Rh) - o.qProc) / (2 * Rh);
                    gain = min(gain, max(Kss, o.gainMin));
                end
            end
            st.x(b) = max(0, pv(b) + gain * (z(b) - pv(b)));
        end
    end
    estDone = true;
else
    estDone = false;
end
for b = 1:4 * ~estDone
    % frozen-camera test: identical readings while vehicles move
    moving = (b <= 3 && arr(b) > 0) || pred(b) > 0.5;
    if ~isempty(st.zPrev) && abs(z(b) - st.zPrev(b)) < 1e-9 && moving
        st.same(b) = st.same(b) + 1;
    else
        st.same(b) = 0;
    end
    st.dead(b) = st.same(b) >= o.frozenS;
    if b <= 3, inflow = arr(b); else, inflow = sum(depModel(1:3)); end
    P = st.P(b) + 0.05 + 0.02 * (inflow + depModel(b));
    x = pred(b);
    if ~st.dead(b)
        R  = (0.08 * z(b) + 0.15)^2 + o.sensorVar;
        S  = P + R;
        nu = z(b) - x;
        if nu^2 / S > 9 && st.rejRun(b) < o.maxReject
            st.rejRun(b) = st.rejRun(b) + 1;           % bad data rejected
            st.nRej = st.nRej + 1;
        else
            if st.rejRun(b) >= o.maxReject           % model lost: re-anchor
                k = 1; hub = 1;
            else
                k = P / S;
                if abs(nu) <= 2 * sqrt(S), hub = 1; else, hub = 2 * sqrt(S) / abs(nu); end
            end
            x = x + k * hub * nu;
            P = (1 - k * hub) * P;
            st.rejRun(b) = 0;
        end
    end
    st.x(b) = min(max(x, 0), o.storage);
    st.P(b) = max(P, 0.01);
end
st.zPrev = z;

% ====================== learned discharge (v12b / v3) =======================
b = served;
if b > 0 && st.timer > 3 && xBefore(b) > 2 && ~st.dead(b) && st.noFlow == 0
    d = xBefore(b) + arr(b) - st.x(b);
    if d > 0 && d < 2
        st.s(b) = st.s(b) + 0.05 * (d - st.s(b));
        st.sRef(b) = max(st.sRef(b) * (1 - 1e-3), st.s(b));   % slow memory of the clear-weather rate
    end
end
if xBefore(4) > 2 && ~st.dead(4)
    d4 = xBefore(4) + sum(depModel(1:3)) - st.x(4);
    if d4 > 0 && d4 < 2, st.s4 = st.s4 + 0.02 * (d4 - st.s4); end
end
tau = 1 ./ (W * st.s);            % s per W, per approach
isat = 1 ./ tau;                  % W/s

% ===================== exit road: relay, area, metering (v2/v4/v10) =========
f = min(1, st.x(4) / o.q4Cap);
rise = f - st.fPrev; st.fPrev = f;
st.rise = 0.9 * st.rise + 0.1 * rise;
trig = f >= 0.80;
if o.predRelay, trig = trig || (f + 60 * st.rise >= 0.80 && f >= 0.5); end
if trig, st.latched = true; elseif f < 0.60, st.latched = false; end
if st.latched, target = min(max((f - 0.60) / 0.40, 0.15), 1.0); else, target = 0; end
if target >= st.pex, st.pex = target; else, st.pex = max(target, st.pex - 0.02); end
acc = f;
if acc >= 0.45, st.em = true; elseif acc < 0.35, st.em = false; end
if o.area
    full = f >= 0.95;
    if full && ~st.spilled, st.lim = max(0.6, st.lim - 0.05); st.lastInc = t; end
    st.spilled = full;
    if t - st.lastInc >= 300 && mod(t, 300) == 0, st.lim = min(o.limBase, st.lim + 0.01); end
    lim = st.lim; roomOK = f < lim + 0.05;
else
    roomOK = f < 0.95;
end
meter = 1.0;
if acc > 0.30, meter = min(max(1 - (acc - 0.30) / 0.15, 0.05), 1.0); end

% ============================ special mode (v8/v13) =========================
if o.special && mod(t, 10) == 0
    degr = st.sRef(1:3) ./ max(st.s(1:3), 1e-3);
    trigS = acc >= o.spAcc || any(st.dead) || median(degr) >= o.spTau || st.dark;
    if trigS, st.specialUntil = t + 300; end
    st.specialOn = t < st.specialUntil;
end

% ============================ stacks and scores ============================
V   = W * st.x(1:3);                         % W per approach
age = (V > 0.05) .* (t - st.lastServ);
mp  = o.mp; if st.specialOn, mp = o.spMp; end
Vn  = V;
if mp > 0, Vn = max(V - mp * W * st.x(4), 0); end
if o.learnTime && o.predPlace
    % time awareness: place on the queue expected when this green would START
    Vn = Vn + W * forecast(st, t, p.yellow, o);
end
if strcmp(o.score, 'v3')
    score = (Vn + o.aAge * (t - st.lastServ) .* Vn) * (1 - st.pex) * max(1 - f^2, 0);
else
    score = (Vn + 0.01 * (V / 0.55) .* age) * (1 - st.pex) * max(1 - f^2, 0);
end
score = score * meter;                       % all three approaches are network gates
if o.rateScore
    score = score .* st.s;                   % v3: charge x learned discharge current (c-mu)
end
elig  = roomOK & (V > 0.05);
score(~elig) = 0;
ps = score;                                  % one phase per approach

dem = (V > 0.3) & roomOK;
g = false(1,3); if served > 0, g(served) = true; end
st.waitSince(~dem | g) = t;
st.lastServ(g & (V > 0.05)) = t;

% tap current (v3): stack that should drain under green but does not
if served > 0
    if st.dead(served) || o.tapFiltered
        qIn = st.x(served);          % filtered estimate (noise-robust tap-current test)
    else
        qIn = z(served);
    end
    if o.faultDetect && ~isempty(st.prevQb) && st.timer > 3 && qIn > 1.0 && ...
            qIn >= st.prevQb + arr(served) - 0.05
        st.noFlow = st.noFlow + 1;
    else
        st.noFlow = 0;
        st.lastMove = t;
    end
    st.prevQb = qIn;
    st.dark = st.noFlow >= 3 && f < 0.8;     % lamp / local blockage, exit free
end

% ================================ police (v13) =============================
if o.police
    if mod(t, 10) == 0 && isnan(st.officerAt)
        jam = f >= 0.7;
        if ~jam, st.jamSince = t; end
        if jam && t - st.jamSince >= 120 && o.policeJam
            st = request_police(st, t, 'jam: exit >= 70 % for 120 s', V, f);
        end
    end
    if isnan(st.officerAt) && ~isempty(st.pQueue) && st.freeOfficers > 0
        st.officerAt = st.pQueue(1) + o.policeDelay;  % 5-min travel
        st.calmP = st.officerAt;
        st.freeOfficers = st.freeOfficers - 1;
        st.dispatches = st.dispatches + 1;
        st.pQueue = [];
    end
    if ~isnan(st.officerAt) && t >= st.officerAt
        [active, st] = police_ctrl(st, t, V, o, p, DT);
        return
    end
end

% ======================== phase machine (core, v7) =========================
if strcmp(st.mode,'yellow')
    if st.timer >= p.yellow
        st.phase = st.next; st.mode = 'green'; st.timer = 0;
        st = on_green(st, V, f, tau, o);
    end
    [active, st] = finish(st, DT);
    return
end

el = st.timer;
cur = st.phase;
% smart police alert: green, stack waiting, nothing moving, exit not full
if o.alert && ~st.alerted && el >= 30 && V(cur) > 1.0 && t - st.lastMove >= 30 && ...
        V(cur) > 0.3 && f < 0.8 && t - st.lastAlert >= 600
    st.lastAlert = t; st.alerted = true;
    st = request_police(st, t, 'local blockage under green', V, f);
end
gmin = o.gmin; if o.adaptGmin && ~isnan(st.gminJ), gmin = st.gminJ; end
busy = V > 0.5;
if sum(busy) >= 6 && median(V(busy) ./ isat(busy)) > 40, gmin = o.gsat; end
if el < gmin
    [active, st] = finish(st, DT); return
end
if st.em                                      % emergency rotation (gridlock guard)
    if V(cur) < 0.5 || el >= 50, st = go(st, mod(cur, 3) + 1); end
    [active, st] = finish(st, DT); return
end
forced = el >= o.gmax;
if forced && o.learnTime && o.clearExt && el < 1.5 * o.gmax
    % clearance-aware max green: extend only if this stack will clear in time and
    % nobody else has waited > 90 s
    lamC = max(st.lev(cur), 0);
    Tc = st.x(cur) / max(st.s(cur) - lamC, 0.05);
    others = setdiff(1:3, cur);
    if Tc <= 1.5 * o.gmax - el && all(t - st.waitSince(others) <= 90)
        forced = false;
    end
end
endG = forced;
platoon = o.platoonHold && arr(cur) > 0;
if o.learnTime && o.lookHold && ~platoon
    Af = forecast(st, t, 3, o);
    platoon = Af(cur) >= 1.0;                 % a vehicle expected within 3 s: hold
end
if ~endG
    waited = t - st.waitSince;
    if any((1:3) ~= cur & waited > 120), endG = true; end
    blk = V(cur) > 0.05 && ~roomOK;
    if blk, st.blockedRun = st.blockedRun + 1; else, st.blockedRun = 0; end
    if (V(cur) < o.low && ~platoon) || st.blockedRun >= 3 || (o.faultDetect && st.noFlow >= 3)
        endG = true;
        if o.adaptGmin && V(cur) < o.low && el <= gmin + 1
            st.gminJ = max(7, nz(st.gminJ, o.gmin) - 1);   % fixed part outlasted the stack
        end
    elseif o.adaptGmin && el >= st.planned && V(cur) >= 2.0
        st.gminJ = min(o.gmin, nz(st.gminJ, o.gmin) + 0.5);
    end
    if o.rolling && ~endG && mod(round(el), 5) == 0 && ~platoon
        r = isat .* min(1, V / 0.4) * roomOK * (1 - st.pex);
        if max(r) > o.roll * r(cur) + 0.05, endG = true; end
    end
    if o.plannedEnd && ~endG && el >= st.planned && ~platoon, endG = true; end
end
if endG
    if forced, ps(cur) = -1; end
    waited = t - st.waitSince;
    pick = [];
    late = find(waited > 120);
    starving = find(elig & age > 150);
    if ~isempty(late)
        [~, i] = max(waited(late)); cand = late(i);
        if ~(forced && cand == cur), pick = cand; end
    end
    if isempty(pick) && ~isempty(starving)
        [~, i] = max(age(starving)); cand = starving(i);
        if ~(forced && cand == cur), pick = cand; end
    end
    if isempty(pick)
        [~, pick] = max(ps);
        if o.plannedEnd && ~forced && ps(cur) >= 0.85 * ps(pick) && ps(cur) > 0
            st.planned = min(o.gmax, el + 10);
            pick = cur;
        end
    end
    if pick == cur
        st.planned = min(o.gmax, el + 10);
    else
        st = go(st, pick);
    end
end
[active, st] = finish(st, DT);
end

% ============================================================================
function st = init_state(o)
st.name = 'ICTMTetris';
st.phase = 1; st.mode = 'green'; st.timer = 0; st.next = 1;
st.x = zeros(1,4); st.P = ones(1,4); st.zPrev = []; st.same = zeros(1,4);
st.dead = false(1,4); st.rejRun = zeros(1,4); st.nRej = 0;
st.s = o.s0 * ones(1,3); st.sRef = st.s; st.s4 = o.s40; st.lam = 0.05 * ones(1,3);
st.fPrev = 0; st.rise = 0; st.latched = false; st.pex = 0; st.em = false;
st.lim = o.limBase; st.spilled = false; st.lastInc = -1e9;
st.specialOn = false; st.specialUntil = -1; st.specialS = 0;
st.lastServ = zeros(1,3); st.waitSince = zeros(1,3);
st.lev = 0.05 * ones(1,3); st.tr = zeros(1,3);
st.nuVar = zeros(1,4);
st.prof = cell(1, numel(o.periods));
for kP = 1:numel(o.periods)
    st.prof{kP} = 0.05 * ones(3, ceil(o.periods(kP) / o.binW));
end
st.planned = o.gmin; st.gminJ = NaN; st.blockedRun = 0;
st.noFlow = 0; st.prevQb = []; st.lastMove = 0; st.dark = false;
st.alerted = false; st.lastAlert = -1e9;
st.pQueue = []; st.officerAt = NaN; st.calmP = 0; st.pActive = false;
st.freeOfficers = o.officers; st.dispatches = 0; st.jamSince = 0;
st.log = struct('t', {}, 'why', {}, 'queue_W', {}, 'exit_fill', {}, 'decision', {});
end

function st = on_green(st, V, f, tau, o)
cur = st.phase;
room = (1 - f) * o.wCar * o.q4Cap;                    % W of room on the exit road
drain = min(V(cur), max(room, 0)) * tau(cur);
T = (2.5 + 1.15 * drain) * (1 - 0.5 * st.pex);
if V(cur) <= 0.05, T = o.gmin; end
st.planned = min(max(T, o.gmin), o.gmax);
st.blockedRun = 0; st.alerted = false; st.noFlow = 0; st.prevQb = [];
end

function st = go(st, nxt)
if nxt == st.phase, return; end
st.next = nxt; st.mode = 'yellow'; st.timer = 0;
end

function [active, st] = finish(st, DT)
if strcmp(st.mode,'green'), active = st.phase; else, active = 0; end
if st.specialOn, st.specialS = st.specialS + DT; end
st.timer = st.timer + DT;
end

function st = request_police(st, t, why, V, f)
if ~isnan(st.officerAt) || ~isempty(st.pQueue), return; end
st.pQueue = t;
st.log(end+1) = struct('t', t, 'why', why, 'queue_W', round(sum(V)*100)/100, ...
    'exit_fill', round(f*100)/100, 'decision', ...
    'officer requested; upstream feed throttled by the exit-road relay');
end

function [active, st] = police_ctrl(st, t, V, o, p, DT)
% officer on duty: longest queue first, hold until the arm clears (10..60 s);
% leaves after 300 s of calm
if sum(V) >= 2.0, st.calmP = t; end
if t - st.calmP >= 300
    st.officerAt = NaN; st.pActive = false;
    st.freeOfficers = st.freeOfficers + 1;
    [active, st] = finish(st, DT); return
end
if ~st.pActive
    st.pActive = true;
    if strcmp(st.mode,'yellow'), st.phase = st.next; end
    st.mode = 'green'; st.timer = 0;
end
if strcmp(st.mode,'yellow')
    if st.timer >= p.yellow, st.phase = st.next; st.mode = 'green'; st.timer = 0; end
else
    el = st.timer;
    qv = V;
    if el >= 10 && (qv(st.phase) < 0.5 || el >= 60)
        qv(st.phase) = -1;
        [~, k] = max(qv);
        st = go(st, k);
    end
end
[active, st] = finish(st, DT);
end

function v = nz(x, d)
if isnan(x), v = d; else, v = x; end
end

function A = forecast(st, t, h, o)
% expected arrivals per approach in (t, t+h]: periodic profile where a clear rhythm
% was learned (peak / mean > o.pContrast after two periods), else Holt level + trend
A = max(st.lev * h + st.tr * h * (h + 1) / 2, 0);
best = 0; kBest = 0;
for kP = 1:numel(o.periods)
    if t < 2 * o.periods(kP), continue; end
    pr = st.prof{kP};
    c = max(max(pr, [], 2) ./ max(mean(pr, 2), 1e-6));
    if c > o.pContrast && c > best, best = c; kBest = kP; end
end
if kBest > 0
    pr = st.prof{kBest};
    for b = 1:3
        if max(pr(b,:)) / max(mean(pr(b,:)), 1e-6) > o.pContrast
            tau = t + (1:h);
            bins = floor(mod(tau, o.periods(kBest)) / o.binW) + 1;
            A(b) = sum(pr(b, bins));
        end
    end
end
end
