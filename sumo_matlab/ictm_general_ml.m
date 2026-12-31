function [phaseActive, movGreen, st] = ictm_general_ml(t, qMov, qExit, arrMov, st, cfg)
%ICTM_GENERAL  Generalised ICTM-Tetris controller for any number of movements,
%   phases, and exits. Mirrors baselines/bl_ctrl_ictm_tetris.m rule for rule.
%
%   Inputs:
%     t      - current simulation time [s]
%     qMov   - [1 x M] measured queue on each movement (camera / sensor) [veh]
%     qExit  - [1 x E] measured queue on each exit road [veh]
%     arrMov - [1 x M] upstream detector counts entering each movement [veh]
%     st     - persistent controller state struct (pass [] on first call)
%     cfg    - junction configuration struct:
%                M, P, E (optional; inferred from phaseMat / exitOf)
%                phaseMat    [P x M] logical: movements green in each phase
%                conflictMat [M x M] symmetric logical: conflicting pairs
%                exitOf      [1 x M] integer in 1..E: exit index per movement
%                qExitCap    [1 x E] exit storage capacity [veh]
%                storage     [1 x M] or scalar: max queue per movement [veh]
%                s0          [1 x M] or scalar: initial discharge rate [veh/s]
%                sExit0      [1 x E] or scalar: initial exit discharge [veh/s]
%                dt, yellow, allRed (defaults: 1, 3, 2)
%                plus all p.ictm options (police defaults to FALSE here)
%
%   Outputs:
%     phaseActive - active phase index (1..P), or 0 during yellow / all-red
%     movGreen    - [1 x M] logical vector of movements currently green
%     st          - updated state struct

if nargin < 6 || isempty(cfg)
    error('ictm_general_ml:missingCfg', 'Configuration struct cfg is required.');
end

o = fill_defaults(cfg);
M = o.M; P = o.P; E = o.E; DT = o.dt; W = o.wCar;

if isempty(st)
    st = init_state(o);
end

zMov  = qMov(:).';
zExit = qExit(:).';
arr   = arrMov(:).';

% Which movements were served in the previous step (mode='green' and timer>0)
servedMov = false(1, M);
if strcmp(st.mode, 'green') && st.timer > 0
    servedMov = o.phaseMat(st.phase, :);
end

% =============================== estimator (v11 / v3) =======================
xBefore  = st.x;
xeBefore = st.xe;

% Prediction step for movements & exits
predM = st.x + arr;
depM  = zeros(1, M);
idxServed = find(servedMov);
if ~isempty(idxServed)
    for m = idxServed
        if st.noFlow(m) == 0
            depM(m) = min(predM(m), st.s(m) * DT);
        end
    end
end
predM = predM - depM;
predM = min(max(predM, 0), o.storage);

inExit = zeros(1, E);
for m = 1:M
    e = o.exitOf(m);
    inExit(e) = inExit(e) + depM(m);
end
predE = st.xe + inExit;
for e = 1:E
    predE(e) = predE(e) - min(predE(e), st.sExit(e) * DT);
end
predE = min(max(predE, 0), o.storageExit);

st.lam = st.lam + 0.02 * (arr - st.lam);

% v14 arrival learning (Holt trend + periodic rhythm profile)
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
    % v3 observer: exact match with bl_ctrl_ictm_tetris.m when M=3, E=1
    pvM = xBefore + arr;
    for m = idxServed
        pvM(m) = max(0, pvM(m) - st.s(m) * DT);
    end
    pvE = xeBefore;

    if ~isempty(st.zPrevM)
        hitM = abs(zMov - st.zPrevM) < 1e-9 & (arr > 0 | zMov > 0.5);
        st.sameM(hitM) = st.sameM(hitM) + 1;
        st.sameM(~hitM) = 0;

        hitE = abs(zExit - st.zPrevE) < 1e-9 & (zExit > 0.5);
        st.sameE(hitE) = st.sameE(hitE) + 1;
        st.sameE(~hitE) = 0;
    end

    for m = 1:M
        st.deadM(m) = st.sameM(m) >= o.frozenS;
        if st.deadM(m)
            st.x(m) = pvM(m);
        else
            if abs(zMov(m) - pvM(m)) < 3, gain = 0.6; else, gain = 0.25; end
            if o.adaptR
                nu = zMov(m) - pvM(m);
                st.nuVarM(m) = (1 - o.rEta) * st.nuVarM(m) + o.rEta * nu^2;
                Rh = max(st.nuVarM(m) - o.qProc, 0);
                if Rh > 1e-3
                    Kss = (sqrt(o.qProc^2 + 4 * o.qProc * Rh) - o.qProc) / (2 * Rh);
                    gain = min(gain, max(Kss, o.gainMin));
                end
            end
            st.x(m) = max(0, pvM(m) + gain * (zMov(m) - pvM(m)));
        end
    end

    for e = 1:E
        st.deadE(e) = st.sameE(e) >= o.frozenS;
        if st.deadE(e)
            st.xe(e) = pvE(e);
        else
            if abs(zExit(e) - pvE(e)) < 3, gain = 0.6; else, gain = 0.25; end
            if o.adaptR
                nu = zExit(e) - pvE(e);
                st.nuVarE(e) = (1 - o.rEta) * st.nuVarE(e) + o.rEta * nu^2;
                Rh = max(st.nuVarE(e) - o.qProc, 0);
                if Rh > 1e-3
                    Kss = (sqrt(o.qProc^2 + 4 * o.qProc * Rh) - o.qProc) / (2 * Rh);
                    gain = min(gain, max(Kss, o.gainMin));
                end
            end
            st.xe(e) = max(0, pvE(e) + gain * (zExit(e) - pvE(e)));
        end
    end
else
    % Kalman estimator (v11) with chi^2 gate and Huber weighting
    if ~isempty(st.zPrevM)
        hitM = abs(zMov - st.zPrevM) < 1e-9 & (arr > 0 | predM > 0.5);
        st.sameM(hitM) = st.sameM(hitM) + 1;
        st.sameM(~hitM) = 0;
        hitE = abs(zExit - st.zPrevE) < 1e-9 & (predE > 0.5);
        st.sameE(hitE) = st.sameE(hitE) + 1;
        st.sameE(~hitE) = 0;
    end
    for m = 1:M
        st.deadM(m) = st.sameM(m) >= o.frozenS;
        Pm = st.P(m) + 0.05 + 0.02 * (arr(m) + depM(m));
        xm = predM(m);
        if ~st.deadM(m)
            Rm = (0.08 * zMov(m) + 0.15)^2 + o.sensorVar;
            Sm = Pm + Rm; nu = zMov(m) - xm;
            if nu^2 / Sm > 9 && st.rejRunM(m) < o.maxReject
                st.rejRunM(m) = st.rejRunM(m) + 1;
                st.nRej = st.nRej + 1;
            else
                if st.rejRunM(m) >= o.maxReject, k = 1; hub = 1;
                else
                    k = Pm / Sm;
                    if abs(nu) <= 2 * sqrt(Sm), hub = 1; else, hub = 2 * sqrt(Sm) / abs(nu); end
                end
                xm = xm + k * hub * nu;
                Pm = (1 - k * hub) * Pm;
                st.rejRunM(m) = 0;
            end
        end
        st.x(m) = min(max(xm, 0), o.storage(m));
        st.P(m) = max(Pm, 0.01);
    end
    for e = 1:E
        st.deadE(e) = st.sameE(e) >= o.frozenS;
        Pe = st.Pe(e) + 0.05 + 0.02 * (inExit(e) + min(xeBefore(e), st.sExit(e) * DT));
        xe = predE(e);
        if ~st.deadE(e)
            Re = (0.08 * zExit(e) + 0.15)^2 + o.sensorVar;
            Se = Pe + Re; nu = zExit(e) - xe;
            if nu^2 / Se > 9 && st.rejRunE(e) < o.maxReject
                st.rejRunE(e) = st.rejRunE(e) + 1;
                st.nRej = st.nRej + 1;
            else
                if st.rejRunE(e) >= o.maxReject, k = 1; hub = 1;
                else
                    k = Pe / Se;
                    if abs(nu) <= 2 * sqrt(Se), hub = 1; else, hub = 2 * sqrt(Se) / abs(nu); end
                end
                xe = xe + k * hub * nu;
                Pe = (1 - k * hub) * Pe;
                st.rejRunE(e) = 0;
            end
        end
        st.xe(e) = min(max(xe, 0), o.storageExit(e));
        st.Pe(e) = max(Pe, 0.01);
    end
end
st.zPrevM = zMov;
st.zPrevE = zExit;

% ====================== learned discharge (v12b / v3) =======================
if ~isempty(idxServed) && st.timer > 3
    for m = idxServed
        if xBefore(m) > 2 && ~st.deadM(m) && st.noFlow(m) == 0
            dm = xBefore(m) + arr(m) - st.x(m);
            if dm > 0 && dm < 2
                st.s(m) = st.s(m) + 0.05 * (dm - st.s(m));
                st.sRef(m) = max(st.sRef(m) * (1 - 1e-3), st.s(m));
            end
        end
    end
end
for e = 1:E
    if xeBefore(e) > 2 && ~st.deadE(e)
        de = xeBefore(e) + inExit(e) - st.xe(e);
        if de > 0 && de < 2
            st.sExit(e) = st.sExit(e) + 0.02 * (de - st.sExit(e));
        end
    end
end
tau  = 1 ./ (W * max(st.s, 1e-3));
isat = 1 ./ tau;

% ===================== per-exit relay, area, metering (v2/v4/v10) ===========
f = min(1, st.xe ./ o.qExitCap);
rise = f - st.fPrev;
st.fPrev = f;
st.rise = 0.9 * st.rise + 0.1 * rise;
roomOKe = false(1, E);
meterE  = ones(1, E);
for e = 1:E
    trig = f(e) >= 0.80;
    if o.predRelay
        trig = trig || (f(e) + 60 * st.rise(e) >= 0.80 && f(e) >= 0.5);
    end
    if trig
        st.latched(e) = true;
    elseif f(e) < 0.60
        st.latched(e) = false;
    end
    if st.latched(e)
        target = min(max((f(e) - 0.60) / 0.40, 0.15), 1.0);
    else
        target = 0;
    end
    if target >= st.pex(e)
        st.pex(e) = target;
    else
        st.pex(e) = max(target, st.pex(e) - 0.02);
    end
    if o.area
        full = f(e) >= 0.95;
        if full && ~st.spilled(e)
            st.lim(e) = max(0.6, st.lim(e) - 0.05);
            st.lastInc(e) = t;
        end
        st.spilled(e) = full;
        if t - st.lastInc(e) >= 300 && mod(t, 300) == 0
            st.lim(e) = min(o.limBase, st.lim(e) + 0.01);
        end
        roomOKe(e) = f(e) < st.lim(e) + 0.05;
    else
        roomOKe(e) = f(e) < 0.95;
    end
    if f(e) > 0.30
        meterE(e) = min(max(1 - (f(e) - 0.30) / 0.15, 0.05), 1.0);
    end
end
acc = max(f);
if acc >= 0.45, st.em = true; elseif acc < 0.35, st.em = false; end

% ============================ special mode (v8/v13) =========================
if o.special && mod(t, 10) == 0
    degr = st.sRef ./ max(st.s, 1e-3);
    trigS = acc >= o.spAcc || any(st.deadM) || any(st.deadE) || median(degr) >= o.spTau || any(st.dark);
    if trigS, st.specialUntil = t + 300; end
    st.specialOn = t < st.specialUntil;
end

% ============================ movement & phase scores =======================
V     = W * st.x;
ageM  = (V > 0.05) .* (t - st.lastServM);
mp    = o.mp; if st.specialOn, mp = o.spMp; end
exitQ = st.xe(o.exitOf);
pexM  = st.pex(o.exitOf);
fM    = f(o.exitOf);
metM  = meterE(o.exitOf);
rOKM  = roomOKe(o.exitOf);

Vn = V;
if mp > 0
    Vn = max(V - mp * W * exitQ, 0);
end
if o.learnTime && o.predPlace
    Vn = Vn + W * forecast(st, t, o.yellow, o);
end
if strcmp(o.score, 'v3')
    scoreM = (Vn + o.aAge * (t - st.lastServM) .* Vn) .* (1 - pexM) .* max(1 - fM.^2, 0);
else
    scoreM = (Vn + 0.01 * (V / 0.55) .* ageM) .* (1 - pexM) .* max(1 - fM.^2, 0);
end
scoreM = scoreM .* metM;
if o.rateScore
    scoreM = scoreM .* st.s;
end
eligM = rOKM & (V > 0.05);
scoreM(~eligM) = 0;

% Phase aggregates (when P=M and phaseMat=eye(M), identical to scalar case)
ps    = zeros(1, P);
Vp    = zeros(1, P);
demP  = false(1, P);
eligP = false(1, P);
ageP  = zeros(1, P);
for ph = 1:P
    idx = o.phaseMat(ph, :);
    ps(ph)    = sum(scoreM(idx));
    Vp(ph)    = sum(V(idx));
    demP(ph)  = any((V(idx) > 0.3) & rOKM(idx));
    eligP(ph) = any(eligM(idx));
    if any(V(idx) > 0.05)
        ageP(ph) = max(t - st.lastServM(idx & (V > 0.05)));
    end
end

% Wait & last-served trackers per movement (and phase-level for waiting)
gM = false(1, M);
if ~isempty(idxServed), gM = servedMov; end
demM = (V > 0.3) & rOKM;
st.waitSinceM(~demM | gM) = t;
st.lastServM(gM & (V > 0.05)) = t;

gP = false(1, P);
if strcmp(st.mode, 'green') && st.timer > 0, gP(st.phase) = true; end
st.waitSinceP(~demP | gP) = t;

% Tap current test (v3): movement green with queue not draining
if ~isempty(idxServed)
    for m = idxServed
        if st.deadM(m) || o.tapFiltered
            qIn = st.x(m);
        else
            qIn = zMov(m);
        end
        if o.faultDetect && ~isnan(st.prevQb(m)) && st.timer > 3 && qIn > 1.0 && ...
                qIn >= st.prevQb(m) + arr(m) - 0.05
            st.noFlow(m) = st.noFlow(m) + 1;
        else
            st.noFlow(m) = 0;
            st.lastMove(m) = t;
        end
        st.prevQb(m) = qIn;
        st.dark(m) = st.noFlow(m) >= 3 && f(o.exitOf(m)) < 0.8;
    end
end

% ================================ police (v13) ==============================
if o.police
    if mod(t, 10) == 0 && isnan(st.officerAt)
        jam = max(f) >= 0.7;
        if ~jam, st.jamSince = t; end
        if jam && t - st.jamSince >= 120 && o.policeJam
            st = request_police(st, t, 'jam: exit >= 70 % for 120 s', V, max(f));
        end
    end
    if isnan(st.officerAt) && ~isempty(st.pQueue) && st.freeOfficers > 0
        st.officerAt = st.pQueue(1) + o.policeDelay;
        st.calmP = st.officerAt;
        st.freeOfficers = st.freeOfficers - 1;
        st.dispatches = st.dispatches + 1;
        st.pQueue = [];
    end
    if ~isnan(st.officerAt) && t >= st.officerAt
        [phaseActive, movGreen, st] = police_ctrl(st, t, V, Vp, o, DT);
        return
    end
end

% ======================== phase machine (core, v7) ==========================
if strcmp(st.mode, 'yellow')
    if st.timer >= o.yellow
        if o.allRed > 0
            st.mode = 'allred'; st.timer = 0;
        else
            st.phase = st.next; st.mode = 'green'; st.timer = 0;
            st = on_green(st, V, f, tau, o);
        end
    end
    [phaseActive, movGreen, st] = finish(st, o, DT);
    return
end

if strcmp(st.mode, 'allred')
    if st.timer >= o.allRed
        st.phase = st.next; st.mode = 'green'; st.timer = 0;
        st = on_green(st, V, f, tau, o);
    end
    [phaseActive, movGreen, st] = finish(st, o, DT);
    return
end

el  = st.timer;
cur = st.phase;
curMov = o.phaseMat(cur, :);

% Smart police alert
if o.alert && ~st.alerted && el >= 30 && Vp(cur) > 1.0 && ...
        min(t - st.lastMove(curMov)) >= 30 && Vp(cur) > 0.3 && ...
        max(f(o.exitOf(curMov))) < 0.8 && t - st.lastAlert >= 600
    st.lastAlert = t; st.alerted = true;
    st = request_police(st, t, 'local blockage under green', V, max(f));
end

gmin = o.gmin;
if o.adaptGmin && ~isnan(st.gminJ), gmin = st.gminJ; end
busy = V > 0.5;
if sum(busy) >= 6 && median(V(busy) ./ isat(busy)) > 40, gmin = o.gsat; end
if el < gmin
    [phaseActive, movGreen, st] = finish(st, o, DT);
    return
end

if st.em
    if Vp(cur) < 0.5 || el >= 50
        st = go(st, mod(cur, P) + 1);
    end
    [phaseActive, movGreen, st] = finish(st, o, DT);
    return
end

forced = el >= o.gmax;
if forced && o.learnTime && o.clearExt && el < 1.5 * o.gmax
    Tc = max(st.x(curMov) ./ max(st.s(curMov) - max(st.lev(curMov), 0), 0.05));
    others = setdiff(1:P, cur);
    if Tc <= 1.5 * o.gmax - el && all(t - st.waitSinceP(others) <= 90)
        forced = false;
    end
end

endG = forced;
platoon = o.platoonHold && any(arr(curMov) > 0);
if o.learnTime && o.lookHold && ~platoon
    Af = forecast(st, t, 3, o);
    platoon = any(Af(curMov) >= 1.0);
end

if ~endG
    waitedP = t - st.waitSinceP;
    if any((1:P) ~= cur & waitedP > 120), endG = true; end

    blk = (Vp(cur) > 0.05) && ~any(rOKM(curMov) & (V(curMov) > 0.05));
    if blk, st.blockedRun = st.blockedRun + 1; else, st.blockedRun = 0; end

    noFlowCur = any(st.noFlow(curMov) >= 3);
    if (Vp(cur) < o.low && ~platoon) || st.blockedRun >= 3 || (o.faultDetect && noFlowCur)
        endG = true;
        if o.adaptGmin && Vp(cur) < o.low && el <= gmin + 1
            st.gminJ = max(7, nz(st.gminJ, o.gmin) - 1);
        end
    elseif o.adaptGmin && el >= st.planned && Vp(cur) >= 2.0
        st.gminJ = min(o.gmin, nz(st.gminJ, o.gmin) + 0.5);
    end

    if o.rolling && ~endG && mod(round(el), 5) == 0 && ~platoon
        rM = isat .* min(1, V / 0.4) .* rOKM .* (1 - pexM);
        rP = zeros(1, P);
        for ph = 1:P
            rP(ph) = sum(rM(o.phaseMat(ph, :)));
        end
        if max(rP) > o.roll * rP(cur) + 0.05, endG = true; end
    end
    if o.plannedEnd && ~endG && el >= st.planned && ~platoon
        endG = true;
    end
end

if endG
    if forced, ps(cur) = -1; end
    waitedP = t - st.waitSinceP;
    pick = [];
    late = find(waitedP > 120);
    starving = find(eligP & ageP > 150);
    if ~isempty(late)
        [~, i] = max(waitedP(late)); cand = late(i);
        if ~(forced && cand == cur), pick = cand; end
    end
    if isempty(pick) && ~isempty(starving)
        [~, i] = max(ageP(starving)); cand = starving(i);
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

[phaseActive, movGreen, st] = finish(st, o, DT);
end

% ============================================================================
function o = fill_defaults(cfg)
o = cfg;
if ~isfield(o, 'phaseMat')
    error('ictm_general_ml:noPhaseMat', 'cfg.phaseMat is required.');
end
o.phaseMat = logical(o.phaseMat);
[o.P, o.M] = size(o.phaseMat);
if ~isfield(o, 'exitOf'), o.exitOf = ones(1, o.M); end
o.exitOf = o.exitOf(:).';
o.E = max(o.exitOf);
if ~isfield(o, 'conflictMat'), o.conflictMat = false(o.M, o.M); end
o.conflictMat = logical(o.conflictMat);
o.conflictMat = (o.conflictMat | o.conflictMat.') & ~eye(o.M);

d = struct('dt', 1.0, 'yellow', 3, 'allRed', 2, 'wCar', 0.4, ...
    'gmin', 10, 'gsat', 35, 'gmax', 50, 'rateScore', true, ...
    'plannedEnd', false, 'rolling', false, 'estimator', 'v3', ...
    'score', 'v3', 'aAge', 0.02, 'adaptR', true, 'rEta', 0.02, ...
    'qProc', 0.1, 'gainMin', 0.15, 'tapFiltered', false, ...
    'learnTime', true, 'hAlpha', 0.05, 'hGamma', 0.01, ...
    'periods', [30 45 60 90 120], 'binW', 5, 'pEta', 0.1, ...
    'pContrast', 3, 'predPlace', false, 'lookHold', false, ...
    'clearExt', true, 'low', 0.1, 'roll', 2.0, 'mp', 0.0, 'spMp', 0.25, ...
    'special', true, 'spTau', 1.12, 'spAcc', 0.25, 'predRelay', true, ...
    'area', true, 'limBase', 0.85, 'adaptGmin', true, 'alert', true, ...
    'police', false, 'policeJam', true, 'officers', 3, 'policeDelay', 300, ...
    'faultDetect', true, 'platoonHold', true, 'qExitCap', 20, ...
    'storage', 60, 's0', 0.5, 'sExit0', 0.45, 'sensorVar', 0.25, ...
    'frozenS', 8, 'maxReject', 5);
fn = fieldnames(d);
for k = 1:numel(fn)
    if ~isfield(o, fn{k}), o.(fn{k}) = d.(fn{k}); end
end
if isscalar(o.qExitCap), o.qExitCap = repmat(o.qExitCap, 1, o.E); else, o.qExitCap = o.qExitCap(:).'; end
if isscalar(o.storage),  o.storage  = repmat(o.storage, 1, o.M);  else, o.storage  = o.storage(:).';  end
if isfield(o, 'storageExit')
    if isscalar(o.storageExit), o.storageExit = repmat(o.storageExit, 1, o.E); else, o.storageExit = o.storageExit(:).'; end
else
    o.storageExit = repmat(max(o.storage), 1, o.E);
end
if isscalar(o.s0),     o.s0     = repmat(o.s0, 1, o.M);     else, o.s0     = o.s0(:).';     end
if isscalar(o.sExit0), o.sExit0 = repmat(o.sExit0, 1, o.E); else, o.sExit0 = o.sExit0(:).'; end
end

function st = init_state(o)
M = o.M; P = o.P; E = o.E;
st.name = 'ICTMGeneral';
st.phase = 1; st.mode = 'green'; st.timer = 0; st.next = 1;
st.x = zeros(1, M); st.xe = zeros(1, E);
st.P = ones(1, M);  st.Pe = ones(1, E);
st.zPrevM = []; st.zPrevE = [];
st.sameM = zeros(1, M); st.sameE = zeros(1, E);
st.deadM = false(1, M); st.deadE = false(1, E);
st.rejRunM = zeros(1, M); st.rejRunE = zeros(1, E); st.nRej = 0;
st.s = o.s0; st.sRef = o.s0; st.sExit = o.sExit0;
st.lam = 0.05 * ones(1, M);
st.fPrev = zeros(1, E); st.rise = zeros(1, E);
st.latched = false(1, E); st.pex = zeros(1, E); st.em = false;
st.lim = o.limBase * ones(1, E); st.spilled = false(1, E); st.lastInc = -1e9 * ones(1, E);
st.specialOn = false; st.specialUntil = -1; st.specialS = 0;
st.lastServM = zeros(1, M); st.waitSinceM = zeros(1, M); st.waitSinceP = zeros(1, P);
st.lev = 0.05 * ones(1, M); st.tr = zeros(1, M);
st.nuVarM = zeros(1, M); st.nuVarE = zeros(1, E);
st.prof = cell(1, numel(o.periods));
for kP = 1:numel(o.periods)
    st.prof{kP} = 0.05 * ones(M, ceil(o.periods(kP) / o.binW));
end
st.planned = o.gmin; st.gminJ = NaN; st.blockedRun = 0;
st.noFlow = zeros(1, M); st.prevQb = NaN(1, M); st.lastMove = zeros(1, M); st.dark = false(1, M);
st.alerted = false; st.lastAlert = -1e9;
st.pQueue = []; st.officerAt = NaN; st.calmP = 0; st.pActive = false;
st.freeOfficers = o.officers; st.dispatches = 0; st.jamSince = 0;
st.conflictViolations = 0;
st.log = struct('t', {}, 'why', {}, 'queue_W', {}, 'exit_fill', {}, 'decision', {});
end

function st = on_green(st, V, f, tau, o)
cur = st.phase;
idx = o.phaseMat(cur, :);
eList = unique(o.exitOf(idx));
room = sum((1 - f(eList)) * o.wCar .* o.qExitCap(eList));
drain = min(sum(V(idx)), max(room, 0)) * mean(tau(idx));
T = (2.5 + 1.15 * drain) * (1 - 0.5 * max(st.pex(eList)));
if sum(V(idx)) <= 0.05, T = o.gmin; end
st.planned = min(max(T, o.gmin), o.gmax);
st.blockedRun = 0; st.alerted = false;
st.noFlow(idx) = 0; st.prevQb(idx) = NaN;
end

function st = go(st, nxt)
if nxt == st.phase, return; end
st.next = nxt; st.mode = 'yellow'; st.timer = 0;
end

function [phaseActive, movGreen, st] = finish(st, o, DT)
if strcmp(st.mode, 'green')
    phaseActive = st.phase;
    movGreen = o.phaseMat(st.phase, :);
else
    phaseActive = 0;
    movGreen = false(1, o.M);
end
% Conflict interlock checked every single second
if any(movGreen) && any(any(o.conflictMat(movGreen, movGreen)))
    st.conflictViolations = st.conflictViolations + 1;
    phaseActive = 0;
    movGreen = false(1, o.M);
    st.mode = 'allred';
    st.timer = 0;
end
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

function [phaseActive, movGreen, st] = police_ctrl(st, t, V, Vp, o, DT)
if sum(V) >= 2.0, st.calmP = t; end
if t - st.calmP >= 300
    st.officerAt = NaN; st.pActive = false;
    st.freeOfficers = st.freeOfficers + 1;
    [phaseActive, movGreen, st] = finish(st, o, DT);
    return
end
if ~st.pActive
    st.pActive = true;
    if ~strcmp(st.mode, 'green'), st.phase = st.next; end
    st.mode = 'green'; st.timer = 0;
end
if strcmp(st.mode, 'yellow')
    if st.timer >= o.yellow
        if o.allRed > 0, st.mode = 'allred'; st.timer = 0;
        else, st.phase = st.next; st.mode = 'green'; st.timer = 0;
        end
    end
elseif strcmp(st.mode, 'allred')
    if st.timer >= o.allRed
        st.phase = st.next; st.mode = 'green'; st.timer = 0;
    end
else
    el = st.timer;
    qv = Vp;
    if el >= 10 && (qv(st.phase) < 0.5 || el >= 60)
        qv(st.phase) = -1;
        [~, k] = max(qv);
        st = go(st, k);
    end
end
[phaseActive, movGreen, st] = finish(st, o, DT);
end

function v = nz(x, d)
if isnan(x), v = d; else, v = x; end
end

function A = forecast(st, t, h, o)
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
    for m = 1:o.M
        if max(pr(m, :)) / max(mean(pr(m, :)), 1e-6) > o.pContrast
            tau = t + (1:h);
            bins = floor(mod(tau, o.periods(kBest)) / o.binW) + 1;
            A(m) = sum(pr(m, bins));
        end
    end
end
end
