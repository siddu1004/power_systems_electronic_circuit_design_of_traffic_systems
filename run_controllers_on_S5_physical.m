%% run_controllers_on_S5_physical.m
% Runs all 5 controllers (SITRA MPC, Webster, Actuated, MaxPressure, ICTM-Tetris v13)
% through the real Simscape physical circuit (SITRA_S5_Physical.slx) on
% benchmark scenarios (T5, T6, T7, T8, T9, T10, T11, T14).
%
% Clearance time is measured by comparing the congested run queue (measured
% from capacitor voltages vC_B1..vC_B3) against a twin run without the
% congestion event (same controller, same seed, same arrivals profile).
%
% Outputs:
%   - Results/S5_physical/controller_clearance_physical.csv
%   - Results/S5_physical/fig_clearance_physical.png (4x2 grid)
%   - Results/dual_domain/*.png (8 synchronized 4-panel figures)

function results = run_controllers_on_S5_physical()

here = fileparts(mfilename('fullpath'));
if isempty(here), here = pwd; end
if exist(fullfile(here, 'baselines'), 'dir')
    root = here;
else
    root = fileparts(here);
end
addpath(here);
addpath(root);
addpath(genpath(fullfile(root, 'baselines')));

outDir = fullfile(root, 'Results', 'S5_physical');
if ~exist(outDir, 'dir'), mkdir(outDir); end

mdl = 'SITRA_S5_Physical';
if ~bdIsLoaded(mdl)
    load_system(mdl);
end

% Ensure S5 parameters are initialized in base workspace
S5_base = S5_physical_params();
assignin('base', 'S5', S5_base);

p = bl_config();
net = createNetwork();
allScn = bl_scenarios(p);

% Target evaluation runs:
% T5: deterministic (seed 0)
% T6: deterministic (seed 0)
% T7: stochastic (seed 101)
% T8: stochastic (seed 101)
% T9: incident (seed 101)
% T10: blockage (seed 101)
% T11: platoon (seed 101)
% T14: signal stuck off (seed 101)
evalRuns = {
    struct('scnIdx', 5,  'seed', 0,   'name', 'T5 (step 600s)')
    struct('scnIdx', 6,  'seed', 0,   'name', 'T6 (surge 200-400s)')
    struct('scnIdx', 7,  'seed', 101, 'name', 'T7 (surge Poisson)')
    struct('scnIdx', 8,  'seed', 101, 'name', 'T8 (congested start)')
    struct('scnIdx', 9,  'seed', 101, 'name', 'T9 (incident B1)')
    struct('scnIdx', 10, 'seed', 101, 'name', 'T10 (blockage B4 spill-back)')
    struct('scnIdx', 11, 'seed', 101, 'name', 'T11 (platoon B2)')
    struct('scnIdx', 14, 'seed', 101, 'name', 'T14 (signal stuck off B3)')
};

controllers = {'SITRA', 'Webster', 'Actuated', 'MaxPressure', 'SOTL', 'CycleMP', 'CapBP', 'ICTMTetris'};
ctrlColors  = struct('SITRA',       [0.000 0.447 0.741], ...
                     'Webster',     [0.851 0.325 0.098], ...
                     'Actuated',    [0.200 0.600 0.302], ...
                     'MaxPressure', [0.494 0.184 0.557], ...
                     'SOTL',        [0.761 0.231 0.353], ...
                     'CycleMP',     [0.290 0.639 0.788], ...
                     'CapBP',       [0.420 0.420 0.420], ...
                     'ICTMTetris',  [0.910 0.631 0.000]);

numRuns = numel(evalRuns) * numel(controllers);
recScenario      = cell(numRuns, 1);
recController    = cell(numRuns, 1);
rectClearModel   = zeros(numRuns, 1);
rectClearCirc    = zeros(numRuns, 1);
recCleared       = false(numRuns, 1);
recMaxErrV       = zeros(numRuns, 1);
recExcessVehS    = zeros(numRuns, 1);
recPeakExcess    = zeros(numRuns, 1);
recQpeak         = zeros(numRuns, 1);
recQbase         = zeros(numRuns, 1);

% Prepare data cache for plotting
plotData = struct();

fprintf('========================================================================\n');
fprintf(' SITRA S5: Controller Clearance Time Comparison on Physical Simscape Circuit\n');
fprintf(' (Evaluated against No-Congestion Twin Model Runs)\n');
fprintf('========================================================================\n');

set_param([mdl '/Power_Path'], 'Commented', 'on');
rowIdx = 0;

for r = 1:numel(evalRuns)
    target = evalRuns{r};
    s = allScn(target.scnIdx);
    pRun = p;
    if isfield(s, 'q0') && ~isempty(s.q0)
        pRun.q0 = s.q0;
    else
        pRun.q0 = zeros(1, 4);
    end
    if isfield(s, 'events') && ~isempty(s.events)
        pRun.events = s.events;
    else
        pRun.events = [];
    end
    
    A = bl_make_arrivals(s, pRun, target.seed);
    if isfield(s, 'events') && ~isempty(s.events)
        A = bl_inject('apply_demand', A, s.events);
    end
    
    % Twin run setup
    sTwin = s;
    if isfield(s, 'twin') && isfield(s.twin, 'demandFcn') && ~isempty(s.twin.demandFcn)
        sTwin.demandFcn = s.twin.demandFcn;
    end
    pTwin = pRun;
    pTwin.events = [];
    if isfield(s, 'twin') && isfield(s.twin, 'q0') && ~isempty(s.twin.q0)
        pTwin.q0 = s.twin.q0;
    else
        pTwin.q0 = zeros(1, 4);
    end
    A_twin = bl_make_arrivals(sTwin, pTwin, target.seed);
    
    % Network modifications for plant
    netRun = net;
    if isfield(s, 'events') && ~isempty(s.events)
        netRun = bl_inject('apply_network', netRun, s.events);
    end
    
    plotData.(sprintf('run_%d', r)).name = s.name;
    plotData.(sprintf('run_%d', r)).tEvent = s.tEvent;
    
    for c = 1:numel(controllers)
        ctrlName = controllers{c};
        rowIdx = rowIdx + 1;
        
        fprintf('\n--- [%d/%d] %s on %s (seed %d) ---\n', ...
            rowIdx, numRuns, ctrlName, s.name, target.seed);
        
        % 1. Baseline model simulation (event run and twin run)
        R = bl_simulate(ctrlName, A, pRun, netRun);
        S = bl_export_for_simulink(R);
        
        R_twin = bl_simulate(ctrlName, A_twin, pTwin, net);
        Qtwin_model = sum(R_twin.qHist(:, 1:3), 2);
        
        % 2. Setup inputs for SITRA_S5_Physical
        S5 = evalin('base', 'S5');
        t0 = S.arrivals(1, 1);
        S5.arrivals = [S.arrivals(:, 1) - t0, S.arrivals(:, 2:end)];
        S5.gates    = [S.gates(:, 1) - t0,    S.gates(:, 2:end)];
        
        hwGates = S5.gates;
        if isfield(s, 'events') && ~isempty(s.events)
            hwGates(:, 2:end) = bl_inject('apply_gates', hwGates(:, 2:end), s.events);
        end
        S5.hwGates  = hwGates;
        S5.vC0      = pRun.q0;  % Initial capacitor charges
        N = size(S.qRef, 1);
        tSpan = (0:N-1)';
        
        if isfield(netRun, 'capFcn') && isa(netRun.capFcn, 'function_handle')
            caps = netRun.capFcn(tSpan);
            if size(caps, 1) == 1
                caps = repmat(caps, N, 1);
            end
            S5.capB = [tSpan, caps];
        else
            S5.capB = [tSpan, repmat(netRun.capacity, N, 1)];
        end
        
        if isfield(netRun, 'q4max') && ~isempty(netRun.q4max)
            S5.q4max = netRun.q4max;
        else
            S5.q4max = 1e9;
        end
        
        S5.stopTime = N - 1;
        S5.maxStep  = 0.05;
        assignin('base', 'S5', S5);
        
        % 3. Run physical circuit
        tic;
        out = sim(mdl, 'ReturnWorkspaceOutputs', 'on');
        simTime = toc;
        
        % 4. Extract capacitor voltages
        vC = out.S5_vC.signals.values(1:N, :);
        tv = out.S5_vC.time(1:N);
        qRef = S.qRef(:, 2:5);
        
        maxErr = max(max(abs(vC - qRef)));
        fprintf('Sim time: %.2f s | Max |vC - qRef| = %.3e V\n', simTime, maxErr);
        assert(maxErr < 1e-3, 'Circuit voltage deviates from queue reference (> 1 mV)');
        
        % 5. Approach queue (branches B1..B3)
        Qcirc  = sum(vC(:, 1:3), 2);
        Qmodel = sum(qRef(:, 1:3), 2);
        
        % 6. Compute clearance against twin run
        Cc = bl_clearance(tv, Qcirc,  Qtwin_model, s.tEvent);
        Cm = bl_clearance(tv, Qmodel, Qtwin_model, s.tEvent);
        
        % Consistency assertion
        if isnan(Cm.tClear)
            assert(isnan(Cc.tClear), 'Circuit clearance should be NaN when model clearance is NaN');
        else
            assert(abs(Cc.tClear - Cm.tClear) <= 1.0, ...
                'Circuit clearance (%.1f s) deviates from model clearance (%.1f s) by > 1 s', ...
                Cc.tClear, Cm.tClear);
        end
        
        fprintf('Clearance: Model = %.1f s | Circuit = %.1f s | Cleared = %d | ExcessVehS = %.1f\n', ...
            Cm.tClear, Cc.tClear, Cc.cleared, Cc.excessVehS);
        
        % Store records
        recScenario{rowIdx}      = s.name;
        recController{rowIdx}    = ctrlName;
        rectClearModel(rowIdx)   = Cm.tClear;
        rectClearCirc(rowIdx)    = Cc.tClear;
        recCleared(rowIdx)       = Cc.cleared;
        recMaxErrV(rowIdx)       = maxErr;
        recExcessVehS(rowIdx)    = Cc.excessVehS;
        recPeakExcess(rowIdx)    = Cc.peakExcess;
        recQpeak(rowIdx)         = Cc.Qpeak;
        recQbase(rowIdx)         = Cc.Qbase;
        
        plotData.(sprintf('run_%d', r)).(ctrlName).t = tv;
        plotData.(sprintf('run_%d', r)).(ctrlName).Q = Qcirc;
        plotData.(sprintf('run_%d', r)).(ctrlName).tClear = Cc.tClear;
    end
end

% Sanity check: Webster must have more excess vehicle-seconds than SITRA on T6
t6WebIdx = find(strcmp(recScenario, allScn(6).name) & strcmp(recController, 'Webster'), 1);
t6SitIdx = find(strcmp(recScenario, allScn(6).name) & strcmp(recController, 'SITRA'), 1);
assert(~isempty(t6WebIdx) && ~isempty(t6SitIdx), 'T6 Webster/SITRA records not found');
assert(recExcessVehS(t6WebIdx) > recExcessVehS(t6SitIdx), ...
    'Sanity check failed: T6 Webster excessVehS (%.1f) must be > SITRA excessVehS (%.1f)', ...
    recExcessVehS(t6WebIdx), recExcessVehS(t6SitIdx));
fprintf('\nSanity check PASS: T6 Webster excessVehS (%.1f) > SITRA (%.1f)\n', ...
    recExcessVehS(t6WebIdx), recExcessVehS(t6SitIdx));

% Format results table
T = table(recScenario, recController, rectClearModel, rectClearCirc, ...
    recCleared, recMaxErrV, recExcessVehS, recPeakExcess, recQpeak, recQbase, ...
    'VariableNames', {'Scenario', 'Controller', 'tClear_Model_s', 'tClear_Circuit_s', ...
                      'Cleared', 'MaxErr_V', 'ExcessVehS', 'PeakExcess_veh', 'Qpeak_veh', 'Qbase_veh'});

csvFile = fullfile(outDir, 'controller_clearance_physical.csv');
writetable(T, csvFile);
fprintf('\nSaved results CSV to: %s\n', csvFile);

% Plot 4x2 grid (8 scenarios)
try set(groot, 'defaultFigureTheme', 'light'); catch; end
fig = figure('Name', 'Circuit Congestion Clearance Comparison', ...
             'Position', [100 100 1200 1100], 'Visible', 'off');

for r = 1:numel(evalRuns)
    subplot(4, 2, r);
    hold on; grid on; box on;
    d = plotData.(sprintf('run_%d', r));
    
    for c = 1:numel(controllers)
        ctrlName = controllers{c};
        cdat = d.(ctrlName);
        clrLabel = sprintf('%.0fs', cdat.tClear);
        if isnan(cdat.tClear), clrLabel = 'NC'; end
        plot(cdat.t, cdat.Q, 'LineWidth', 1.4, 'Color', ctrlColors.(ctrlName), ...
             'DisplayName', sprintf('%s (t_{clear}=%s)', strrep(ctrlName, '_', '-'), clrLabel));
    end
    
    if ~isnan(d.tEvent)
        xline(d.tEvent, 'k--', 'LineWidth', 1.2, 'DisplayName', sprintf('Event (t=%.0fs)', d.tEvent));
    end
    
    title(d.name, 'FontSize', 11, 'FontWeight', 'bold');
    xlabel('Time [s]');
    ylabel('Approach Queue Q_{B1..B3} [veh = V]');
    legend('Location', 'northeast', 'FontSize', 8);
    xlim([0 max(cdat.t)]);
end

figFile = fullfile(outDir, 'fig_clearance_physical.png');
exportgraphics(fig, figFile, 'Resolution', 300, 'BackgroundColor', 'white');
close(fig);
fprintf('Saved comparison figure to: %s\n', figFile);

% Generate 8 synchronized dual-domain figures (electrical <-> real-time traffic)
try
    plot_dual_domain();
catch ME
    warning('Failed to generate dual-domain figures: %s', ME.message);
end

% Print summary ranking
fprintf('\n========================================================================\n');
fprintf(' CIRCUIT CLEARANCE TIME COMPARISON SUMMARY\n');
fprintf('========================================================================\n');
disp(T);

results = T;
end
