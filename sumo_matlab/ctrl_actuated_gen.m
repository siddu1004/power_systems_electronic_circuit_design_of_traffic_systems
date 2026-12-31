function [phaseActive, movGreen, st] = ctrl_actuated_gen(t, qMov, qExit, arrMov, st, cfg) %#ok<INUSL>
%CTRL_ACTUATED_GEN  Generalised gap-out / max-out actuated controller for P phases.
pm = logical(cfg.phaseMat); [P, M] = size(pm);
dt = getf(cfg, 'dt', 1.0);
yellow = getf(cfg, 'yellow', 3); allRed = getf(cfg, 'allRed', 2);
minG = getf(cfg, 'minGreen', 10); maxG = getf(cfg, 'maxGreen', 50);
passage = getf(cfg, 'passage', 3); qOn = getf(cfg, 'queueOn', 0.5);
qMov = qMov(:).'; arrMov = arrMov(:).';

if isempty(st)
    st = struct('name', 'Actuated', 'phase', 1, 'mode', 'green', ...
        'timer', 0, 'gap', 0, 'call', false(1, P));
end

for ph = 1:P
    idx = pm(ph, :);
    if any(arrMov(idx) > 0) || any(qMov(idx) >= qOn)
        st.call(ph) = true;
    end
end

if strcmp(st.mode, 'yellow') && st.timer >= yellow
    if allRed > 0
        st.mode = 'allred'; st.timer = 0;
    else
        st = next_phase(st, P);
    end
elseif strcmp(st.mode, 'allred') && st.timer >= allRed
    st = next_phase(st, P);
end

if strcmp(st.mode, 'green')
    ph = st.phase; st.call(ph) = false;
    idx = pm(ph, :);
    actuated = any(arrMov(idx) > 0) || any(qMov(idx) >= qOn);
    if actuated
        st.gap = 0;
    elseif st.timer > 0
        st.gap = st.gap + dt;
    end
    if st.timer >= maxG || (st.timer >= minG && st.gap >= passage)
        st.mode = 'yellow'; st.timer = 0;
    end
end

if strcmp(st.mode, 'green')
    phaseActive = st.phase; movGreen = pm(st.phase, :);
else
    phaseActive = 0; movGreen = false(1, M);
end
st.timer = st.timer + dt;
end

function st = next_phase(st, P)
nxt = 0;
for k = 1:P
    ph = mod(st.phase - 1 + k, P) + 1;
    if st.call(ph), nxt = ph; break; end
end
if nxt == 0, nxt = mod(st.phase, P) + 1; end
st.phase = nxt; st.mode = 'green'; st.timer = 0; st.gap = 0;
end

function v = getf(s, f, d)
if isfield(s, f) && ~isempty(s.(f)), v = s.(f); else, v = d; end
end
