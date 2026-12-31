function [act, st] = simple_controllers(name, z, arr, hal, P, st, o)
%SIMPLE_CONTROLLERS  Webster (fixed greens o.green), Actuated and MaxPressure for any junction.  hal = standing vehicles on the exit
if isempty(st), st = struct('phase', 1, 'mode', 'g', 'timer', 0, 'next', 1, 'gap', 0); end
if st.mode == 'y'
    if st.timer >= o.change, st.phase = st.next; st.mode = 'g'; st.timer = 0; st.gap = 0; end
end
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
    end
    if nx ~= c, st.next = nx; st.mode = 'y'; st.timer = 0; end
end
act = st.phase*(st.mode == 'g'); st.timer = st.timer + 1;
end
