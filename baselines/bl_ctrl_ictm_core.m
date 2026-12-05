function [active, st] = bl_ctrl_ictm_core(t, q, info, st, p, net) %#ok<INUSD>
%BL_CTRL_ICTM_CORE  ICTM-Tetris v3 junction core on the 3-approach SITRA bench.
%
%   ICTM-Tetris = Intra-City Traffic Management, Tetris core (final version of
%   Block-Tetris). On this single junction the network layers (relay, rerouting,
%   police, perimeter metering) have nothing to act on, so this is the v3
%   junction core that every later version builds on. It is a line-by-line port
%   of blocktetris/sitra_bench.py (class BlockTetrisSITRA), so MATLAB and Python
%   give the same numbers (checked by test_ictm_tetris_port.m).
%
%   Same interface and inputs as the other bl_ctrl_* controllers: q comes from
%   the (possibly faulty) sensor, info.vehPrev from the upstream detectors.
%   It does NOT use info.rate / info.design (the nominal demand that SITRA-MPC
%   and Webster are given).
%
%   * one Tetris piece (vehicle stack = capacitor charge) per approach
%   * observer: q_hat integrates detector arrivals minus the learned discharge
%     and fuses the camera reading (sanity filter + adaptive gain); a reading
%     frozen while vehicles move is flagged and the model is trusted instead
%   * learned saturation flow s per approach from measured discharge
%   * end of green: stack low and no platoon arriving, the tap passes no
%     current for 3 s (exit blocked / lamp fault), or g_max; platoon hold
%   * next piece = highest score  (q + a_age*age*q) * s   (c-mu priority),
%     approaches below the low mark are not placed
%
%   Parameters: p.ictmCore (bl_config.m). The FULL final algorithm is
%   bl_ctrl_ictm_tetris.m; this core is kept to verify MATLAB = Python.

o = p.ictmCore;
DT = p.dt;

if isempty(st)
    st.name      = 'ICTMCore';
    st.phase     = 1;
    st.mode      = 'green';
    st.timer     = 0;
    st.qh        = zeros(1,4);
    st.s         = 0.5 * ones(1,3);     % learned saturation flow, start guess [veh/s]
    st.lam       = 0.05 * ones(1,3);    % arrival-rate estimate [veh/s]
    st.lastServ  = zeros(1,3);
    st.planned   = o.gMin;
    st.noFlow    = 0;
    st.prevSeen  = [];
    st.prevQb    = [];
    st.stuck     = zeros(1,4);
    st.bad       = false(1,4);
end

qs  = q(:).';
arr = info.vehPrev(:).';

% ---- observer (estimator) ---------------------------------------------------
qBefore = st.qh;
st.lam = st.lam + 0.02 * (arr - st.lam);
if ~o.observer
    st.qh = qs;
else
    pred = st.qh;
    pred(1:3) = pred(1:3) + arr;
    if strcmp(st.mode,'green') && st.timer > 0
        b = st.phase;
        pred(b) = max(0, pred(b) - st.s(b) * DT);
    end
    if ~isempty(st.prevSeen)
        same = abs(qs - st.prevSeen) < 1e-9;
        moving = [arr > 0, false];
        hit = same & (moving | (qs > 0.5));
        st.stuck(hit)  = st.stuck(hit) + 1;
        st.stuck(~hit) = 0;
    end
    st.prevSeen = qs;
    for b = 1:4
        st.bad(b) = st.stuck(b) >= 8;
        if st.bad(b)
            st.qh(b) = pred(b);
        else
            if abs(qs(b) - pred(b)) < 3, gain = 0.6; else, gain = 0.25; end
            st.qh(b) = max(0, pred(b) + gain * (qs(b) - pred(b)));
        end
    end
end

% ---- learn the discharge (saturation flow) of the approach in green --------
b = st.phase;
if strcmp(st.mode,'green') && st.timer > 3 && qBefore(b) > 2 && ~st.bad(b) && st.noFlow == 0
    d = qBefore(b) + arr(b) - st.qh(b);
    if d > 0 && d < 2
        st.s(b) = st.s(b) + 0.05 * (d - st.s(b));
    end
end

% ---- yellow finished: place the next piece ----------------------------------
if strcmp(st.mode,'yellow') && st.timer >= p.yellow
    sc = score(st, t, o);
    if any(sc > 0)
        [~, nxt] = max(sc);
    else
        nxt = mod(st.phase, 3) + 1;
    end
    st.phase   = nxt;
    st.mode    = 'green';
    st.timer   = 0;
    st.planned = plan(st, nxt, o);
    st.noFlow  = 0;
    st.prevQb  = [];
end

% ---- green: decide whether this piece is finished ---------------------------
b = st.phase;
if strcmp(st.mode,'green')
    st.lastServ(b) = t;
    if st.bad(b), qIn = st.qh(b); else, qIn = qs(b); end
    % current through the tap: a stack that should drain but does not
    if o.faultDetect && ~isempty(st.prevQb) && st.timer > 3 && qIn > 1.0 && ...
            qIn >= st.prevQb + arr(b) - 0.05
        st.noFlow = st.noFlow + 1;
    else
        st.noFlow = 0;
    end
    st.prevQb = qIn;
    endG = false;
    if st.timer >= o.gMax
        endG = true;
    elseif st.timer >= o.gMin
        platoon = o.platoonHold && arr(b) > 0;
        sc = score(st, t, o);
        if st.qh(b) <= o.low && ~platoon
            endG = true;
        elseif o.faultDetect && st.noFlow >= 3
            endG = true;
        elseif o.rolling && max(sc) > o.switchMargin * max(sc(b), 1e-9) + 2.0 && ~platoon
            endG = true;
        elseif o.plannedEnd && st.timer >= st.planned && ~platoon
            endG = true;
        end
    end
    if endG
        st.mode  = 'yellow';
        st.timer = 0;
    end
end

if strcmp(st.mode,'green')
    active = st.phase;
else
    active = 0;
end
st.timer = st.timer + DT;
end

% -----------------------------------------------------------------------------
function sc = score(st, t, o)
qa  = st.qh(1:3);
age = t - st.lastServ;
sc  = qa + o.aAge * age .* qa;
if o.rateScore
    sc = sc .* st.s;            % charge x discharge current
end
sc(qa <= o.low) = 0;
end

function T = plan(st, b, o)
rho = min(0.8, st.lam(b) / max(st.s(b), 1e-3));
T = 2.0 + st.qh(b) / max(st.s(b), 1e-3) * 1.1 / (1 - rho);
T = min(max(T, o.gMin), o.gMax);
end
