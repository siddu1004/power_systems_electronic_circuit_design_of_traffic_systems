function [active, st] = bl_ctrl_cyclemp(t, q, info, st, p, net) %#ok<INUSL>
%BL_CTRL_CYCLEMP  Cycle-based Max-Pressure (Le et al. 2015; Anderson et al. 2018).
%
%   Literature baseline: a fixed cycle C with the three phases in fixed
%   cyclic order. At the start of each cycle the controller measures the
%   pressures w_i = s_i (q_i - q_B4) and gives every phase its minimum
%   green plus a share of the remaining green proportional to max(w_i,0)
%   (equal shares if all pressures are zero). The splits are held for the
%   whole cycle, as in the cycle-based variants of Max-Pressure.

if isempty(st)
    st.name   = 'CycleMP';
    st.order  = [1 2 3];
    st.idx    = 0;          % position in the cycle (0 = plan a new cycle)
    st.mode   = 'yellow';
    st.timer  = p.yellow;   % start by planning immediately
    st.green  = zeros(1,3);
    st.phase  = 1;
end
P = p.cmp;
s = net.capacity(1:3);

if strcmp(st.mode,'yellow') && st.timer >= p.yellow
    if st.idx == 0 || st.idx >= 3
        % plan the next cycle from the current pressures
        w = max(s .* (q(1:3) - q(4)), 0);
        free = P.cycle - 3*p.yellow - 3*P.minGreen;
        if sum(w) > 0, share = w / sum(w); else, share = ones(1,3)/3; end
        st.green = P.minGreen + free * share;
        st.idx = 0;
    end
    st.idx   = st.idx + 1;
    st.phase = st.order(st.idx);
    st.mode  = 'green';
    st.timer = 0;
end

if strcmp(st.mode,'green') && st.timer >= st.green(st.phase)
    st.mode  = 'yellow';
    st.timer = 0;
end

if strcmp(st.mode,'green')
    active = net.feedingBranches(st.phase);
else
    active = 0;
end
st.timer = st.timer + p.dt;
end
