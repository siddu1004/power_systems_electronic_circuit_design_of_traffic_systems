function [active, st] = bl_ctrl_sotl(t, q, info, st, p, net) %#ok<INUSL>
%BL_CTRL_SOTL  Self-organising traffic lights, "sotl-platoon" (Gershenson 2005).
%
%   Literature baseline (C. Gershenson, Complex Systems 16(1):29-53, 2005),
%   adapted to three approaches sharing one exit:
%     - each red approach accumulates kappa_i += q_i*dt (vehicles x waiting time)
%     - after the minimum green phi_min, switch to the red approach with the
%       largest kappa once kappa >= theta
%     - platoon rule: do not cut a green while a short platoon (0 < q <= mu)
%       is still discharging
%     - request rule: if the green approach is empty and another is waiting,
%       switch after phi_min
%   The served approach's counter is reset when it receives green.

if isempty(st)
    st.name  = 'SOTL';
    st.phase = 1;
    st.mode  = 'green';
    st.timer = 0;
    st.next  = 1;
    st.kappa = zeros(1,3);
end
P = p.sotl;
qa = q(1:3);

if strcmp(st.mode,'yellow') && st.timer >= p.yellow
    st.phase = st.next;
    st.kappa(st.phase) = 0;
    st.mode  = 'green';
    st.timer = 0;
end

red = true(1,3);
if strcmp(st.mode,'green'), red(st.phase) = false; end
st.kappa(red) = st.kappa(red) + qa(red) * p.dt;

if strcmp(st.mode,'green') && st.timer >= P.phiMin
    k = st.kappa; k(st.phase) = -Inf;
    [kBest, cand] = max(k);
    qg = qa(st.phase);
    platoon = qg > P.queueOn && qg <= P.mu;
    request = qg < P.queueOn && qa(cand) >= P.queueOn;
    if (kBest >= P.theta && ~platoon) || request
        st.next  = cand;
        st.mode  = 'yellow';
        st.timer = 0;
    end
end

if strcmp(st.mode,'green')
    active = net.feedingBranches(st.phase);
else
    active = 0;
end
st.timer = st.timer + p.dt;
end
