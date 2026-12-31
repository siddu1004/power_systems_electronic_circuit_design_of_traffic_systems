function [phaseActive, movGreen, st] = ctrl_webster_gen(t, qMov, qExit, arrMov, st, cfg) %#ok<INUSL>
%CTRL_WEBSTER_GEN  Generalised Webster fixed-time controller for P phases.
if isempty(st)
    pm = logical(cfg.phaseMat); [P, M] = size(pm);
    yellow = getf(cfg, 'yellow', 3); allRed = getf(cfg, 'allRed', 2);
    minG = getf(cfg, 'minGreen', 10); Cmin = getf(cfg, 'Cmin', 30); Cmax = getf(cfg, 'Cmax', 120);
    s = getf(cfg, 'satFlow', 0.5 * ones(1, M));
    flow = getf(cfg, 'designFlow', 0.1 * ones(1, M));
    y = zeros(1, P);
    for ph = 1:P
        idx = pm(ph, :);
        y(ph) = max(flow(idx) ./ max(s(idx), 1e-6));
    end
    Y = sum(y); L = P * (yellow + allRed);
    if Y < 0.95 && Y > 0
        C0 = (1.5 * L + 5) / (1 - Y);
    else
        C0 = Cmax;
    end
    C0 = min(max(C0, max(Cmin, P * minG + L)), Cmax);
    if Y > 0
        g = (C0 - L) * y / Y;
    else
        g = (C0 - L) * ones(1, P) / P;
    end
    g = max(round(g), minG);
    st = struct('name', 'Webster', 'green', g, 'yellow', yellow, 'allRed', allRed, ...
        'C', sum(g) + L, 'Y', Y, 'phaseMat', pm, 'P', P, 'M', M);
end
tau = mod(t, st.C);
cur = 0; phaseActive = 0; movGreen = false(1, st.M);
for ph = 1:st.P
    gEnd = cur + st.green(ph);
    if tau >= cur && tau < gEnd
        phaseActive = ph;
        movGreen = st.phaseMat(ph, :);
        return
    end
    cur = gEnd + st.yellow + st.allRed;
end
end

function v = getf(s, f, d)
if isfield(s, f) && ~isempty(s.(f)), v = s.(f); else, v = d; end
end
