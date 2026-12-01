function [active, st] = bl_ctrl_ictm_tetris(t, qs, info, st, p, net) %#ok<INUSD>
%BL_CTRL_ICTM_TETRIS  ICTM-Tetris (Block-Tetris v3 junction core) on SITRA 3-approach plant.
%
%   Exact MATLAB implementation matching blocktetris/sitra_bench.py (BlockTetrisSITRA).
%   Uses only sensor readings qs (possibly noisy or stuck) and upstream detector
%   counts info.vehPrev -- never the nominal demand rate given to SITRA MPC / Webster.
%
%   Key mechanisms:
%     1. KCL observer with adaptive Kalman-like gain + frozen-sensor detection (8 s).
%     2. Online saturation-flow learning s_b from measured discharge.
%     3. c-mu discharge-rate phase scoring: (q_hat + a_age * age * q_hat) * s_b.
%     4. Physical green termination: stack low (<= 0.5 veh) with no platoon arriving,
%        no-flow fault detection (3 consecutive blocked/dark steps), or g_max = 40 s.

if isempty(st)
    st.name        = 'ICTM_Tetris';
    st.phase       = 1;
    st.mode        = 'green';
    st.timer       = 0.0;
    st.qh          = zeros(1, 4);
    st.s           = [0.5, 0.5, 0.5];
    st.lam         = [0.05, 0.05, 0.05];
    st.last_served = zeros(1, 3);
    st.planned     = 10.0;
    st.no_flow     = 0;
    st.prev_seen   = [];
    st.prev_qb     = NaN;
    st.stuck_s     = zeros(1, 4);
    st.bad         = false(1, 4);
end

% Parameters (matching BT_DEFAULT in blocktetris/sitra_bench.py)
g_min   = 10.0;
g_max   = 40.0;
a_age   = 0.02;
low_q   = 0.5;
dt      = p.dt;
yellow  = p.yellow;

q_before = st.qh;
arr      = info.vehPrev(:)';

% ---- 1. Observer: KCL prediction + frozen-sensor detection + adaptive fusion ----
st.lam = st.lam + 0.02 * (arr - st.lam);
pred   = st.qh;
pred(1:3) = pred(1:3) + arr;
if strcmp(st.mode, 'green') && st.timer > 0
    b = st.phase;
    pred(b) = max(0.0, pred(b) - st.s(b) * dt);
end

if ~isempty(st.prev_seen)
    same = abs(qs - st.prev_seen) < 1e-9;
    moving = false(1, 4);
    moving(1:3) = arr > 0;
    st.stuck_s = (same & (moving | (qs > 0.5))) .* (st.stuck_s + 1);
end
st.prev_seen = qs;

for b = 1:4
    st.bad(b) = st.stuck_s(b) >= 8;
    if st.bad(b)
        st.qh(b) = pred(b);
    else
        if abs(qs(b) - pred(b)) < 3.0
            gain = 0.6;
        else
            gain = 0.25;
        end
        st.qh(b) = max(0.0, pred(b) + gain * (qs(b) - pred(b)));
    end
end

% ---- 2. Online saturation-flow learning ----
b_cur = st.phase;
if strcmp(st.mode, 'green') && st.timer > 3 && q_before(b_cur) > 2.0 && ~st.bad(b_cur) && st.no_flow == 0
    d = q_before(b_cur) + arr(b_cur) - st.qh(b_cur);
    if d > 0 && d < 2.0
        st.s(b_cur) = st.s(b_cur) + 0.05 * (d - st.s(b_cur));
    end
end

% ---- 3. Phase transition out of yellow ----
if strcmp(st.mode, 'yellow') && st.timer >= yellow
    q3  = st.qh(1:3);
    age = t - st.last_served;
    sc  = (q3 + a_age .* age .* q3) .* st.s;
    sc(q3 <= low_q) = 0.0;
    if any(sc > 0)
        [~, nxt] = max(sc);
    else
        nxt = mod(st.phase, 3) + 1;
    end
    st.phase   = nxt;
    st.mode    = 'green';
    st.timer   = 0.0;
    rho        = min(0.8, st.lam(nxt) / max(st.s(nxt), 1e-3));
    Tplan      = 2.0 + st.qh(nxt) / max(st.s(nxt), 1e-3) * 1.1 / (1.0 - rho);
    st.planned = min(g_max, max(g_min, Tplan));
    st.no_flow = 0;
    st.prev_qb = NaN;
end

% ---- 4. Active green monitoring & termination ----
b = st.phase;
if strcmp(st.mode, 'green')
    st.last_served(b) = t;
    if ~st.bad(b)
        q_in = qs(b);
    else
        q_in = st.qh(b);
    end
    if ~isnan(st.prev_qb) && st.timer > 3 && q_in > 1.0 && q_in >= st.prev_qb + arr(b) - 0.05
        st.no_flow = st.no_flow + 1;
    else
        st.no_flow = 0;
    end
    st.prev_qb = q_in;

    end_green = false;
    if st.timer >= g_max
        end_green = true;
    elseif st.timer >= g_min
        platoon = arr(b) > 0;
        if st.qh(b) <= low_q && ~platoon
            end_green = true;
        elseif st.no_flow >= 3
            end_green = true;
        end
    end

    if end_green
        st.mode  = 'yellow';
        st.timer = 0.0;
    end
end

if strcmp(st.mode, 'green')
    active = st.phase;
else
    active = 0;
end
st.timer = st.timer + dt;
end
