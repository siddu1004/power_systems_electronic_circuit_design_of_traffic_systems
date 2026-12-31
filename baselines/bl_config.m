function p = bl_config()
%BL_CONFIG  Shared settings for the SITRA baseline-controller comparison.
%
%   Every controller in the comparison reads THIS struct, so all of them
%   see the same time step, clearance, initial queues and random seeds.
%   Nothing here changes the frozen S1-S4 / Part 4-9 files.
%
%   Provenance: capacities come from createNetwork.m (ASSUMED placeholders).
%   Signal-timing values below are design choices for the comparison,
%   not field measurements.

% --- Simulation (same as frozen Part 8) ---------------------------------
p.dt = 1.0;                 % [s] traffic step, identical to Part 8
p.q0 = zeros(1,4);          % initial queues [B1 B2 B3 B4] for every run

% --- Common signal constraint --------------------------------------------
p.yellow = 3;               % [s] clearance between phases (Part 8 value)

% --- SITRA's own controller (frozen Part 8 MPC + S4 gate mapping) -------
% Copied verbatim from part8_mpc_controller.m, section 4. Do not tune.
p.mpc.yellow           = 3;
p.mpc.cycleLength      = 63;
p.mpc.minGreen         = 12;
p.mpc.maxGreen         = 30;
p.mpc.predictionCycles = 3;
p.mpc.wTotal           = 1.0;
p.mpc.wB1              = 0.5;
p.mpc.wDelta           = 0.02;

% --- Webster fixed-time ---------------------------------------------------
p.web.minGreen   = 10;      % [s] floor applied to each Webster split
p.web.Cmin       = 30;      % [s] cycle bounds
p.web.Cmax       = 120;
p.web.startLost  = 0;       % [s] start-up lost time per phase (model has none)
p.web.designFlow = 'mean';  % 'mean' or 'peak' of the scenario demand profile

% --- Vehicle-actuated -----------------------------------------------------
p.act.minGreen  = 10;       % [s]
p.act.maxGreen  = 50;       % [s] (= ICTM-Tetris g_max; 40 -> 50 also lowers Actuated 32.31 -> 32.27 s)
p.act.passage   = 3;        % [s] unit extension / allowed gap
p.act.queueOn   = 0.5;      % [veh] queue that still occupies the stop-line detector

% --- Max-pressure (optional baseline) ------------------------------------
p.mp.slot     = 10;         % [s] decision interval = minimum green
p.mp.queueOn  = 0.5;        % [veh] below this every approach counts as empty

% --- ICTM-Tetris v3 junction core (bl_ctrl_ictm_core.m, controller 'ICTMCore')
% Same values as blocktetris/sitra_bench.py BT_DEFAULT (do not tune here).
p.ictmCore.gMin         = 10;     % [s] minimum green
p.ictmCore.gMax         = 40;     % [s] maximum green
p.ictmCore.aAge         = 0.02;   % [1/s] age weight in the placement score
p.ictmCore.low          = 0.5;    % [veh] low mark: stack counted as empty
p.ictmCore.switchMargin = 2.0;    % rolling re-placement margin (only if rolling)
p.ictmCore.observer     = true;   % robust queue observer (detector counts + camera)
p.ictmCore.faultDetect  = true;   % end green when the tap passes no current
p.ictmCore.platoonHold  = true;   % hold green while a platoon is arriving
p.ictmCore.rateScore    = true;   % score x learned discharge (c-mu priority)
p.ictmCore.rolling      = false;  % first variant: rolling re-placement
p.ictmCore.plannedEnd   = false;  % first variant: planned green end

% --- ICTM-Tetris FULL v14 (= v13 + learned arrivals + clearance-aware max green) = THE STANDARD (bl_ctrl_ictm_tetris.m, 'ICTMTetris')
% Values = the final SUMO version (blocktetris/sumo_experiments.py BT_V13F).
% Bench-specific values are marked ASSUMED (B4 storage is not in createNetwork).
p.ictm.wCar        = 0.4;     % [W/veh] block weight of a car
% Junction decision = v3 core (the bench-proven part, owner: "V3 was a major hit,
% integrate that"): greens 10..40 s, c-mu score, stack-empty / tap-current end.
% The city/SUMO timing (15/70 s, planned end, rolling re-placement) is kept
% selectable: set gmin=15, gmax=70, plannedEnd=true, rolling=true, rateScore=false.
p.ictm.gmin        = 10;      % [s] fixed (minimum) green
p.ictm.gsat        = 35;      % [s] minimum green when saturated
p.ictm.gmax        = 50;      % [s] maximum green (40 -> 50 s and low 0.2 -> 0.1 W chosen on seeds 101-105
                               %     after adding SOTL/CycleMP/CapBP: 27.66 -> 26.82 s; checked on 201-210)
p.ictm.rateScore   = true;    % v3 c-mu score (stack x learned discharge)
p.ictm.plannedEnd  = false;   % v7 planned green end (city setting)
p.ictm.rolling     = false;   % v7 rolling re-placement (city setting)
p.ictm.estimator   = 'v3';    % 'v3' observer (bench-proven) or 'kalman' (v11, city)
p.ictm.score       = 'v3';    % 'v3' (q + aAge*age*q) or 'city' (q + 0.01 (q/0.55) age)
p.ictm.aAge        = 0.02;    % [1/s] v3 age weight
p.ictm.adaptR      = true;    % v14 camera-noise learning (ADOPTED: T13 noise 19.50 -> 19.10 s tuning, 19.18 -> 17.33 s unseen; clean scenarios unchanged) (innovation variance -> Kalman gain)
p.ictm.rEta        = 0.02;    % innovation-variance learning gain
p.ictm.qProc       = 0.1;     % [veh^2/s] process (arrival) noise of the queue model
p.ictm.gainMin     = 0.15;    % lowest camera gain (never ignore the camera fully)
p.ictm.tapFiltered = false;   % (tested, rejected: T13 better, T8 worse, mean no gain) tap-current test on the filtered estimate, not the raw camera
% --- v14 learning + time awareness (see bl_ctrl_ictm_tetris.m, forecast())
p.ictm.learnTime   = true;    % v14 arrival learners (Holt trend + periodic rhythm)
p.ictm.hAlpha      = 0.05;    % Holt level gain
p.ictm.hGamma      = 0.01;    % Holt trend gain
p.ictm.periods     = [30 45 60 90 120];   % [s] candidate rhythms (platoons, upstream cycles)
p.ictm.binW        = 5;       % [s] profile bin
p.ictm.pEta        = 0.1;     % profile learning gain
p.ictm.pContrast   = 3;       % peak/mean needed to trust a rhythm
p.ictm.predPlace   = false;   % place on the queue expected at green start (tested: no gain)
p.ictm.lookHold    = false;   % hold green when a vehicle is forecast within 3 s (tested: no gain)
p.ictm.clearExt    = true;    % clearance-aware extension of g_max (<= 1.5 g_max): ADOPTED
% chosen on seeds 101-105 (27.89 -> 27.68 s), confirmed on unseen seeds 201-210 (27.10 -> 27.00 s)
p.ictm.low         = 0.1;     % [W] low mark: stack counted as empty (= 0.25 veh; was 0.2 W = 0.5 veh, v3 value;
                              %     the city 0.5 W is 1.25 cars on this single-lane bench)
p.ictm.roll        = 2.0;     % rolling re-placement factor (+0.05 W/s)
p.ictm.mp          = 0.0;     % back-pressure in normal mode
p.ictm.spMp        = 0.25;    % back-pressure in special mode
p.ictm.special     = true;    % v13 special mode
p.ictm.spTau       = 1.12;    % degraded discharge trigger (tau +12 %)
p.ictm.spAcc       = 0.25;    % accumulation trigger
p.ictm.predRelay   = true;    % v4 predictive relay
p.ictm.area        = true;    % v10 block area with incident history
p.ictm.limBase     = 0.85;    % base block area of the exit road (2 lanes)
p.ictm.adaptGmin   = true;    % v10 adaptive fixed time
p.ictm.alert       = true;    % v12b smart police alerts
p.ictm.police      = true;    % v13 police failsafe
p.ictm.policeJam   = true;    % officer also on a 120 s jam
p.ictm.officers    = 3;
p.ictm.policeDelay = 300;     % [s] officer travel time
p.ictm.faultDetect = true;    % v3 tap-current test
p.ictm.platoonHold = true;    % v3 platoon hold
p.ictm.q4Cap       = 20;      % [veh] ASSUMED storage of exit road B4 (~150 m, 2 lanes)
p.ictm.storage     = 60;      % [veh] ASSUMED estimator upper bound per branch
p.ictm.s0          = 0.5;     % [veh/s] start guess of learned discharge
p.ictm.s40         = 0.45;    % [veh/s] start guess of B4 discharge
p.ictm.sensorVar   = 0.25;    % [veh^2] camera noise floor in R
p.ictm.frozenS     = 8;       % [s] identical readings while moving = frozen camera
p.ictm.maxReject   = 5;       % consecutive gate rejections before re-anchoring

% --- Literature baselines (run_literature_baselines.m) --------------------
% Parameters follow the cited papers where they give values; theta and the
% cycle length are chosen by a small sweep on the tuning seeds (101-105),
% the same seeds used to design ICTM-Tetris.
p.sotl.phiMin  = 10;        % [s] minimum green (same as the other controllers)
p.sotl.theta   = 1500;      % [veh*s] switching threshold (swept 10-1e9 on seeds 101-105; best 1500)
p.sotl.mu      = 3;         % [veh] short-platoon protection
p.sotl.queueOn = 0.5;       % [veh]
p.cmp.cycle    = 60;        % [s] fixed cycle incl. 3 yellows (swept 40-120; best 60)
p.cmp.minGreen = 10;        % [s]
p.cbp.slot     = 15;        % [s] decision interval (swept 5,10,15; best 15)
p.cbp.storage  = 60;        % [veh] approach storage (= p.ictm.storage)
p.cbp.q4Cap    = 20;        % [veh] exit storage (= p.ictm.q4Cap)
p.cbp.queueOn  = 0.5;       % [veh]

% --- Random arrivals -------------------------------------------------------
% Seeds are fixed, and arrivals are generated ONCE per (scenario, seed)
% and then fed to every controller.
p.seeds = 101:105;

% --- Controllers in the comparison (order = table/plot order) -----------
p.controllers = {'SITRA','Webster','Actuated','MaxPressure','SOTL','CycleMP','CapBP','ICTMTetris'};

% --- Output ---------------------------------------------------------------
p.showFigures = true;       % false = render off-screen (batch runs)
end
