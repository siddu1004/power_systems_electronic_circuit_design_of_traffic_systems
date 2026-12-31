function sim_sitra_twoway_matlab()
%SIM_SITRA_TWOWAY_MATLAB  Two-way SITRA Junction MATLAB queue-model study.
%   Compares Plan A (one arm per phase) and Plan B (opposite pairs) across:
%     - 4 demand levels: low, medium, high, one_sided
%     - turning-share sensitivity on medium: 0.75x (-25%) and 1.25x (+25%)
%     - 7 scenarios on medium (Plan B): normal, surge, blocked_exit,
%       frozen_camera, noisy_camera, lamp_fault, platoon
%   Controllers: Webster, Actuated, MaxPressure, SOTL, ICTMTetris (police off).
%   Seeds: 201..210.  Saves CSVs, figures, and a replay MAT for Simscape.

root = fileparts(fileparts(mfilename('fullpath')));
addpath(root); addpath(fullfile(root, 'baselines')); addpath(fullfile(root, 'sumo_matlab'));
outData = fullfile(root, 'Results', 'Two_Way_SUMO_RESCO', 'data');
outFigs = fullfile(root, 'Results', 'Two_Way_SUMO_RESCO', 'figures');

ctrls = {'Webster','Actuated','MaxPressure','SOTL','ICTMTetris','ICTMcity'};
seeds = 201:210;
T = 900; % [s]

% Case list: {tag, plan, demandLevel, turnScale, eventType}
cases = {
    'medium_PlanA',       'PlanA', 'medium',    1.00, 'normal'
    'medium_PlanB',       'PlanB', 'medium',    1.00, 'normal'
    'low_PlanB',          'PlanB', 'low',       1.00, 'normal'
    'high_PlanB',         'PlanB', 'high',      1.00, 'normal'
    'onesided_PlanB',     'PlanB', 'one_sided', 1.00, 'normal'
    'turn_m25_PlanB',     'PlanB', 'medium',    0.75, 'normal'
    'turn_p25_PlanB',     'PlanB', 'medium',    1.25, 'normal'
    'surge_PlanB',        'PlanB', 'medium',    1.00, 'surge'
    'blocked_exit_PlanB', 'PlanB', 'medium',    1.00, 'blocked_exit'
    'frozen_cam_PlanB',   'PlanB', 'medium',    1.00, 'frozen_camera'
    'noisy_cam_PlanB',    'PlanB', 'medium',    1.00, 'noisy_camera'
    'lamp_fault_PlanB',   'PlanB', 'medium',    1.00, 'lamp_fault'
    'platoon_PlanB',      'PlanB', 'medium',    1.00, 'platoon'
};

nCases = size(cases, 1); nC = numel(ctrls); nS = numel(seeds);
delayMat = zeros(nCases, nC, nS);
waitMat  = zeros(nCases, nC, nS);
qPeakMat = zeros(nCases, nC, nS);
thruMat  = zeros(nCases, nC, nS);
violMat  = zeros(nCases, nC, nS);

for ic = 1:nCases
    [tag, plan, dLev, tSc, ev] = cases{ic, :};
    cfg = sitra_twoway_config(plan, dLev, tSc);
    for is = 1:nS
        sd = seeds(is);
        arr = make_twoway_arrivals(cfg, T, sd, ev);
        for ci = 1:nC
            [d, mw, qp, th, viol, ~, ~, ~] = run_one_twoway(cfg, ctrls{ci}, arr, ev, sd);
            delayMat(ic, ci, is) = d;
            waitMat(ic, ci, is)  = mw;
            qPeakMat(ic, ci, is) = qp;
            thruMat(ic, ci, is)  = th;
            violMat(ic, ci, is)  = viol;
        end
    end
    m = mean(delayMat(ic, :, :), 3);
    [~, best] = min(m);
    fprintf('%-20s | Web=%5.1f Act=%5.1f MP=%5.1f SOTL=%5.1f ICTM=%5.1f ICTMcity=%5.1f | best=%s\n', ...
        tag, m(1), m(2), m(3), m(4), m(5), m(6), ctrls{best});
end

% Save summary CSV
fid = fopen(fullfile(outData, 'sitra_twoway_matlab.csv'), 'w');
fprintf(fid, 'case,plan,demand,turn_scale,event,controller,delay_mean_s,delay_sd_s,max_wait_s,peak_queue_veh,throughput_veh,conflict_violations,ictm_wins\n');
for ic = 1:nCases
    [tag, plan, dLev, tSc, ev] = cases{ic, :};
    means = squeeze(mean(delayMat(ic, :, :), 3));
    [~, bestIdx] = min(means);
    for ci = 1:nC
        vals = squeeze(delayMat(ic, ci, :));
        fprintf(fid, '%s,%s,%s,%.2f,%s,%s,%.3f,%.3f,%.2f,%.2f,%.1f,%d,%d\n', ...
            tag, plan, dLev, tSc, ev, ctrls{ci}, mean(vals), std(vals), ...
            mean(waitMat(ic, ci, :)), mean(qPeakMat(ic, ci, :)), ...
            mean(thruMat(ic, ci, :)), sum(violMat(ic, ci, :)), double(bestIdx == 5 || bestIdx == 6));
    end
end
fclose(fid);

% Also save Indo-HCM vs old assumed discharge limits comparison CSV
cfgRef = sitra_twoway_config('PlanB', 'medium', 1.0);
fidC = fopen(fullfile(outData, 'sitra_capacity_comparison.csv'), 'w');
fprintf(fidC, 'arm,lanes_in,width_m,indo_hcm_pcu_per_h,pcu_per_veh_assumed,calc_sat_veh_per_s,old_assumed_veh_per_s,label\n');
arms = {'SW_Avinashi','NE_Avinashi','N_Kurumbapalayam','S_Airport'};
oldMap = [0.65, 0.45, 0.35, 0.25];
for a = 1:4
    fprintf(fidC, '%s,%d,%.1f,%.1f,%.3f,%.4f,%.4f,calculated_from_IndoHCM2017_with_assumed_width_and_PCU\n', ...
        arms{a}, cfgRef.lanesIn(a), cfgRef.widthInM(a), cfgRef.satArmPcuHr(a), cfgRef.pcuPerVeh, cfgRef.satArmVehS(a), oldMap(a));
end
fclose(fidC);

% Save one deterministic replay MAT (PlanB, surge, seed 201, ICTMTetris) for Simscape check
cfgRep = sitra_twoway_config('PlanB', 'medium', 1.0);
arrRep = make_twoway_arrivals(cfgRep, 300, 201, 'surge');
[~, ~, ~, ~, ~, qHist, gHist, depHist] = run_one_twoway(cfgRep, 'ICTMTetris', arrRep, 'surge', 201);
replayMat = fullfile(outData, 'sitra_twoway_replay.mat');
save(replayMat, 'cfgRep', 'arrRep', 'qHist', 'gHist', 'depHist');
fprintf('Saved Simscape replay trajectory: %s\n', replayMat);

% Figure 1: Plan A vs Plan B (medium demand)
f1 = figure('Visible', 'off', 'Color', 'w', 'Position', [100 100 900 420]);
try theme(f1, 'light'); catch, end
bar(1:nC, [mean(squeeze(delayMat(1,:,:)), 2), mean(squeeze(delayMat(2,:,:)), 2)]);
xticks(1:nC); xticklabels(ctrls); ylabel('Mean delay (s/veh)');
legend({'Plan A (one arm at a time)', 'Plan B (opposite pairs)'}, 'Location', 'northwest');
grid on;
exportgraphics(f1, fullfile(outFigs, 'sitra_twoway_plans_ab.png'), 'Resolution', 300, 'BackgroundColor', 'white');
savefig(f1, fullfile(outFigs, 'sitra_twoway_plans_ab.fig'));
close(f1);

% Figure 2: Plan B delay across all 12 scenarios/sensitivities
f2 = figure('Visible', 'off', 'Color', 'w', 'Position', [100 100 1160 480]);
try theme(f2, 'light'); catch, end
idxB = 2:nCases;
Mplot = mean(delayMat(idxB, :, :), 3);
bar(1:numel(idxB), Mplot);
xticks(1:numel(idxB));
xticklabels(strrep(cases(idxB, 1), '_PlanB', ''));
xtickangle(25);
ylabel('Mean delay (s/veh)');
legend(ctrls, 'Location', 'northwest', 'NumColumns', 6);
grid on;
exportgraphics(f2, fullfile(outFigs, 'sitra_twoway_matlab_delay.png'), 'Resolution', 300, 'BackgroundColor', 'white');
savefig(f2, fullfile(outFigs, 'sitra_twoway_matlab_delay.fig'));
close(f2);
end

function arr = make_twoway_arrivals(cfg, T, seed, ev)
rng(seed, 'twister');
lam = cfg.designFlow; % [1 x 12] veh/s
arr = zeros(T, 12);
for t = 1:T
    mult = ones(1, 12);
    if strcmp(ev, 'surge') && t >= 200 && t < 400
        mult(1:3) = 2.0; % SW surge
    elseif strcmp(ev, 'platoon')
        if mod(t, 60) < 12, mult(7:9) = 3.2; else, mult(7:9) = 0.45; end
    end
    arr(t, :) = poissrnd(lam .* mult);
end
end

function [avgDelay, maxWait, peakQ, thru, viol, qHist, gHist, depHist] = run_one_twoway(cfg, cname, arr, ev, seed)
rng(seed + 1000, 'twister');
T = size(arr, 1);
qM = zeros(1, 12); qE = zeros(1, 4);
qHist = zeros(T, 16); gHist = zeros(T, 12); depHist = zeros(T, 16);
st = [];
waitAge = zeros(1, 12); maxWait = 0; peakQ = 0; thru = 0; viol = 0;
frozenVal = [];

for t = 1:T
    ts = t - 1;
    qHist(t, :) = [qM qE];
    peakQ = max(peakQ, sum(qM));

    % Sensor faults
    zM = qM; zE = qE;
    if strcmp(ev, 'frozen_camera') && ts >= 250 && ts < 500
        if isempty(frozenVal), frozenVal = qM(1); end
        zM(1) = frozenVal;
    elseif strcmp(ev, 'noisy_camera') && ts >= 200 && ts < 600
        zM = max(0, qM + 0.20 * qM .* randn(1, 12));
        zE = max(0, qE + 0.15 * qE .* randn(1, 4));
    end
    nk = zeros(1, 12); if t > 1, nk = arr(t-1, :); end

    switch cname
        case 'Webster',     [~, mvG, st] = ctrl_webster_gen(ts, zM, zE, nk, st, cfg);
        case 'Actuated',    [~, mvG, st] = ctrl_actuated_gen(ts, zM, zE, nk, st, cfg);
        case 'MaxPressure', [~, mvG, st] = ctrl_maxpressure_gen(ts, zM, zE, nk, st, cfg);
        case 'SOTL',        [~, mvG, st] = ctrl_sotl_gen(ts, zM, zE, nk, st, cfg);
        case 'ICTMTetris',  [~, mvG, st] = ictm_general_ml(ts, zM, zE, nk, st, cfg);
        case 'ICTMcity'
            fEx = min(1, zE(cfg.exitOf) ./ cfg.qExitCap(cfg.exitOf));
            oCity = struct('gmin', 10, 'gmax', 50, 'change', cfg.yellow + cfg.allRed, ...
                'exitCap', mean(cfg.qExitCap), 'mMax', 4, 'planned', true, ...
                'green', [], 'frozenQ', 0.5, 'exitDead', false);
            [actC, st] = ictm_general(ts, zM, nk, fEx, double(cfg.phaseMat), st, oCity);
            if actC > 0, mvG = cfg.phaseMat(actC, :); else, mvG = false(1, 12); end
    end

    % Conflict check
    if any(mvG) && any(any(cfg.conflictMat(mvG, mvG)))
        viol = viol + 1;
        mvG = false(1, 12);
    end

    % Lamp fault event (physical effective green blocked on S arm mov 10..12)
    mvEff = mvG;
    if strcmp(ev, 'lamp_fault') && ts >= 300 && ts < 500
        mvEff(10:12) = false;
    end
    gHist(t, :) = double(mvEff);

    % Effective capacities (blocked exit reduces OUT_NE=1 discharge)
    sM = cfg.satFlow;
    sE = cfg.satExit;
    if strcmp(ev, 'blocked_exit') && ts >= 250 && ts < 550
        sE(1) = 0.20 * sE(1);
    end

    % Plant update (exact KCL conservation)
    qM_in = qM + arr(t, :);
    depM = zeros(1, 12);
    for m = 1:12
        if mvEff(m)
            e = cfg.exitOf(m);
            if qE(e) < cfg.qExitCap(e)
                depM(m) = min(qM_in(m), sM(m));
            end
        end
    end
    qM = qM_in - depM;

    inE = zeros(1, 4);
    for m = 1:12, inE(cfg.exitOf(m)) = inE(cfg.exitOf(m)) + depM(m); end
    qE_in = qE + inE;
    depE = min(qE_in, sE);
    qE = qE_in - depE;
    depHist(t, :) = [depM depE];
    thru = thru + sum(depM);

    % Waiting time tracker
    waitAge(qM > 0.5 & ~mvEff) = waitAge(qM > 0.5 & ~mvEff) + 1;
    waitAge(mvEff | qM <= 0.5) = 0;
    maxWait = max(maxWait, max(waitAge));
end

avgDelay = sum(sum(qHist(:, 1:12))) / max(sum(arr(:)), 1);
end
