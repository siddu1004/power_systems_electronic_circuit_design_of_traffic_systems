function [act, st] = simple_controllers(name, z, arr, hal, P, st, o)
%SIMPLE_CONTROLLERS  Webster (fixed greens o.green), Actuated, MaxPressure and SOTL for any junction.  hal = standing vehicles on the exit
if isempty(st), st = struct('phase', 1, 'mode', 'g', 'timer', 0, 'next', 1, 'gap', 0, 'kappa', zeros(1, size(P,1))); end
if st.mode == 'y'
    if st.timer >= o.change, st.phase = st.next; st.mode = 'g'; st.timer = 0; st.gap = 0; st.kappa(st.phase) = 0; end
end
qP = (P * z(:)).';
red = true(1, size(P,1)); if st.mode == 'g', red(st.phase) = false; end
st.kappa(red) = st.kappa(red) + qP(red);
if st.mode == 'g'
    c = st.phase; nP = size(P,1); on = P(c,:) > 0; el = st.timer; nx = c;
    switch name
        case 'Webster'
            if el >= o.green(c), nx = mod(c, nP) + 1; end
        case 'Actuated'                                   % minimum 10 s, gap 3 s, maximum 50 s
            if any(z(on) > .5 | arr(on) > 0), st.gap = 0; else, st.gap = st.gap + 1; end
            if (el >= 10 && st.gap >= 3) || el >= 50
                for k = 1:nP-1, j = mod(c - 1 + k, nP) + 1; if any(z(P(j,:) > 0) > .5), nx = j; break; end, end
            end
        case 'MaxPressure'                                % decision every 10 s
            if el >= 10 && mod(el, 10) == 0, [~, nx] = max(P*(z - hal).'); if ~any(z > .5), nx = c; end, end
        case 'SOTL'                                       % phiMin 10 s, theta 1500, platoon mu 3, queueOn 0.5 (Gershenson 2005)
            if el >= 10
                k = st.kappa; k(c) = -Inf; [kBest, cand] = max(k);
                qg = qP(c);
                if (kBest >= 1500 && ~(qg > 0.5 && qg <= 3)) || (qg < 0.5 && qP(cand) >= 0.5)
                    nx = cand;
                end
            end
    end
    if nx ~= c, st.next = nx; st.mode = 'y'; st.timer = 0; end
end
act = st.phase*(st.mode == 'g'); st.timer = st.timer + 1;
end
