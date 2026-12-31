function [phaseActive, movGreen, st] = ctrl_maxpressure_gen(t, qMov, qExit, arrMov, st, cfg) %#ok<INUSL>
%CTRL_MAXPRESSURE_GEN  Generalised Varaiya max-pressure controller for P phases.
pm = logical(cfg.phaseMat); [P, M] = size(pm);
exitOf = cfg.exitOf(:).';
dt = getf(cfg, 'dt', 1.0);
yellow = getf(cfg, 'yellow', 3); allRed = getf(cfg, 'allRed', 2);
slot = getf(cfg, 'slot', 10); qOn = getf(cfg, 'queueOn', 0.5);
s = getf(cfg, 'satFlow', ones(1, M));
qMov = qMov(:).'; qExit = qExit(:).';

if isempty(st)
    st = struct('name', 'MaxPressure', 'phase', 1, 'mode', 'green', 'timer', 0, 'next', 1);
end

if strcmp(st.mode, 'yellow') && st.timer >= yellow
    if allRed > 0
        st.mode = 'allred'; st.timer = 0;
    else
        st.phase = st.next; st.mode = 'green'; st.timer = 0;
    end
elseif strcmp(st.mode, 'allred') && st.timer >= allRed
    st.phase = st.next; st.mode = 'green'; st.timer = 0;
end

if strcmp(st.mode, 'green') && st.timer >= slot
    if any(qMov >= qOn)
        wMov = s .* (qMov - qExit(exitOf));
        wP = zeros(1, P);
        for ph = 1:P
            wP(ph) = sum(wMov(pm(ph, :)));
        end
        [~, best] = max(wP);
        if best ~= st.phase
            st.next = best; st.mode = 'yellow';
        end
    end
    st.timer = 0;
end

if strcmp(st.mode, 'green')
    phaseActive = st.phase; movGreen = pm(st.phase, :);
else
    phaseActive = 0; movGreen = false(1, M);
end
st.timer = st.timer + dt;
end

function v = getf(s, f, d)
if isfield(s, f) && ~isempty(s.(f)), v = s.(f); else, v = d; end
end
