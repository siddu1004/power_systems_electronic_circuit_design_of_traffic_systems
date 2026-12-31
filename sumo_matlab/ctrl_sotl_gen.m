function [phaseActive, movGreen, st] = ctrl_sotl_gen(t, qMov, qExit, arrMov, st, cfg) %#ok<INUSL>
%CTRL_SOTL_GEN  Generalised self-organising traffic lights (Gershenson 2005).
pm = logical(cfg.phaseMat); [P, M] = size(pm);
dt = getf(cfg, 'dt', 1.0);
yellow = getf(cfg, 'yellow', 3); allRed = getf(cfg, 'allRed', 2);
phiMin = getf(cfg, 'phiMin', 10); theta = getf(cfg, 'theta', 1500);
mu = getf(cfg, 'mu', 3); qOn = getf(cfg, 'queueOn', 0.5);
qMov = qMov(:).';

if isempty(st)
    st = struct('name', 'SOTL', 'phase', 1, 'mode', 'green', 'timer', 0, ...
        'next', 1, 'kappa', zeros(1, P));
end

if strcmp(st.mode, 'yellow') && st.timer >= yellow
    if allRed > 0
        st.mode = 'allred'; st.timer = 0;
    else
        st.phase = st.next; st.kappa(st.phase) = 0; st.mode = 'green'; st.timer = 0;
    end
elseif strcmp(st.mode, 'allred') && st.timer >= allRed
    st.phase = st.next; st.kappa(st.phase) = 0; st.mode = 'green'; st.timer = 0;
end

qP = zeros(1, P);
for ph = 1:P
    qP(ph) = sum(qMov(pm(ph, :)));
end
red = true(1, P);
if strcmp(st.mode, 'green'), red(st.phase) = false; end
st.kappa(red) = st.kappa(red) + qP(red) * dt;

if strcmp(st.mode, 'green') && st.timer >= phiMin
    k = st.kappa; k(st.phase) = -Inf;
    [kBest, cand] = max(k);
    qg = qP(st.phase);
    platoon = qg > qOn && qg <= mu;
    request = qg < qOn && qP(cand) >= qOn;
    if (kBest >= theta && ~platoon) || request
        st.next = cand; st.mode = 'yellow'; st.timer = 0;
    end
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
