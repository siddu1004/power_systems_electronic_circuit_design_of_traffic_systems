function [active, st] = bl_ctrl_capbp(t, q, info, st, p, net) %#ok<INUSL>
%BL_CTRL_CAPBP  Capacity-aware back-pressure (Gregoire et al., IEEE TCNS 2015).
%
%   Literature baseline: Max-Pressure with pressures normalised by road
%   storage, w_i = s_i (q_i/C_i - q_B4/C_B4), decided every 'slot' seconds.
%   If no movement has positive pressure (the exit is relatively fuller than
%   every approach), no green is given for that slot, so vehicles are not
%   sent into a full road. Storage values are the same assumed values used
%   by ICTM-Tetris (p.ictm.storage, p.ictm.q4Cap).

if isempty(st)
    st.name  = 'CapBP';
    st.phase = 1;
    st.mode  = 'green';
    st.timer = 0;
    st.next  = 1;
end
P = p.cbp;
s = net.capacity(1:3);
C = P.storage * ones(1,3);

if strcmp(st.mode,'yellow') && st.timer >= p.yellow
    st.phase = st.next;
    st.mode  = 'green';
    st.timer = 0;
end

if any(strcmp(st.mode,{'green','hold'})) && st.timer >= P.slot
    qa = q(1:3);
    w = s .* (min(qa, C)./C - min(q(4), P.q4Cap)/P.q4Cap);
    [wBest, best] = max(w);
    if wBest <= 0 || all(qa < P.queueOn)
        if all(qa < P.queueOn) && strcmp(st.mode,'green')
            % nothing waiting: keep the current green (as Max-Pressure does)
        else
            st.mode = 'hold';          % all-red: do not feed the full exit
        end
    elseif strcmp(st.mode,'hold') || best ~= st.phase
        st.next = best;
        st.mode = 'yellow';
    end
    st.timer = 0;
end

if strcmp(st.mode,'green')
    active = net.feedingBranches(st.phase);
else
    active = 0;
end
st.timer = st.timer + p.dt;
end
