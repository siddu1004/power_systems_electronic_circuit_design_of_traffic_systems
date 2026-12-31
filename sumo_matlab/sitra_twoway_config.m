function cfg = sitra_twoway_config(planName, demandLevel, turnScale)
%SITRA_TWOWAY_CONFIG  Two-way SITRA Junction geometry, OSM lanes, conflict
%   matrix, Phase Plans A & B, and Indo-HCM (2017) calculated saturation flows.
%
%   India drives on the LEFT.
%   4 arms: SW (Avinashi Rd from Hope College), NE (Avinashi Rd from Goldwins),
%           N (Sitra-Kurumbapalayam Rd, SH233), S (Airport Rd).
%   G. D. Naidu Flyover (OSM 1303123672, 1303123674) is grade-separated and excluded.
%   12 movements: L, T, R from each arm.  4 exits: OUT_NE, OUT_SW, OUT_S, OUT_N.
%
%   Inputs:
%     planName    - 'PlanA' (one arm per phase) or 'PlanB' (opposite pairs)
%     demandLevel - 'low', 'medium', 'high', or 'one_sided'
%     turnScale   - multiplier on L/R turning shares (e.g., 1.0, 0.75, 1.25)

if nargin < 1 || isempty(planName), planName = 'PlanB'; end
if nargin < 2 || isempty(demandLevel), demandLevel = 'medium'; end
if nargin < 3 || isempty(turnScale), turnScale = 1.0; end

% --- Movements (1..12) ---
% Order: SW_L, SW_T, SW_R, NE_L, NE_T, NE_R, N_L, N_T, N_R, S_L, S_T, S_R
% Left-hand traffic exits:
%   From SW (heading NE): L -> N (OUT_N=4), T -> NE (OUT_NE=1), R -> S (OUT_S=3)
%   From NE (heading SW): L -> S (OUT_S=3), T -> SW (OUT_SW=2), R -> N (OUT_N=4)
%   From N  (heading S ): L -> NE(OUT_NE=1),T -> S  (OUT_S=3),  R -> SW(OUT_SW=2)
%   From S  (heading N ): L -> SW(OUT_SW=2),T -> N  (OUT_N=4),  R -> NE(OUT_NE=1)
cfg.movNames = {'SW_L','SW_T','SW_R','NE_L','NE_T','NE_R','N_L','N_T','N_R','S_L','S_T','S_R'};
cfg.armOf    = [1 1 1  2 2 2  3 3 3  4 4 4]; % 1=SW, 2=NE, 3=N, 4=S
cfg.exitNames = {'OUT_NE','OUT_SW','OUT_S','OUT_N'};
cfg.exitOf   = [4 1 3  3 2 4  1 3 2  2 4 1];

% --- OSM lane counts (from sitra_junction_openstreetmap.osm) ---
% Avinashi Rd SW & NE: 3 lanes in / 3 out (OSM 1536797480, 1536797483)
% Sitra-Kurumbapalayam N: no 'lanes' tag in OSM (367982084, 592694809); 2 assumed/SUMO default
% Airport Rd S: 2 lanes in / 2 out (OSM 592694808, 100493153)
cfg.lanesIn  = [3 3 2 2];  % [SW NE N S]
cfg.lanesOut = [3 3 2 2];  % [OUT_NE OUT_SW OUT_S OUT_N]
cfg.laneWidthM = 3.5;      % ASSUMED standard urban lane width [m]
cfg.widthInM   = cfg.lanesIn * cfg.laneWidthM;   % [10.5, 10.5, 7.0, 7.0] m
cfg.widthOutM  = cfg.lanesOut * cfg.laneWidthM;

% --- Indo-HCM (2017) base saturation flow (WCTR 2019 Mumbai_263, p. 2) ---
% w < 7.0 m : 630 PCU/h/m
% 7.0 <= w <= 10.5 m : (1140 - 60*w) PCU/h/m
% w > 10.5 m : 500 PCU/h/m
% PCU-to-vehicle conversion (ASSUMED mixed Indian traffic composition from sumo_experiments.py):
%   45% bike (0.5 PCU), 15% auto (1.0 PCU), 30% car (1.0 PCU), 10% bus/heavy (3.0 PCU)
%   -> mean PCU/veh = 0.45*0.5 + 0.15*1.0 + 0.30*1.0 + 0.10*3.0 = 0.975 PCU/veh
cfg.pcuPerVeh = 0.45*0.5 + 0.15*1.0 + 0.30*1.0 + 0.10*3.0; % 0.975 (ASSUMED weights)
satArmPcuHr = zeros(1, 4);
for a = 1:4
    w = cfg.widthInM(a);
    if w < 7.0
        unit = 630;
    elseif w <= 10.5
        unit = 1140 - 60 * w;
    else
        unit = 500;
    end
    satArmPcuHr(a) = unit * w;
end
% Convert PCU/h -> veh/s per arm, and allocate across [L, T, R] lanes/shares
cfg.satArmPcuHr = satArmPcuHr;                  % [5355, 5355, 5040, 5040] PCU/h
cfg.satArmVehS  = (satArmPcuHr / cfg.pcuPerVeh) / 3600; % [1.5256, 1.5256, 1.4359, 1.4359] veh/s
cfg.oldAssumedArmVehS = [0.65 0.45 0.35 0.25];  % old 1-way createNetwork.m (B1, B4, B2, B3)

% Allocate arm saturation flow across 3 movements (L=0.25, T=0.50, R=0.25 share of lane capacity)
% (Left-hand driving: straight gets primary width, left/right share outer/inner lanes)
movFrac = [0.25 0.50 0.25];
cfg.satFlow = zeros(1, 12);
for a = 1:4
    cfg.satFlow((a-1)*3 + (1:3)) = cfg.satArmVehS(a) * movFrac;
end
cfg.satExit = (satArmPcuHr / cfg.pcuPerVeh) / 3600; % exit discharge [OUT_NE, OUT_SW, OUT_S, OUT_N]

% --- 12x12 conflict matrix (left-hand traffic, symmetric) ---
C = false(12, 12);
% Conflicting pairs (crossing & opposing right-turn vs through):
% Straight conflicts:
%   SW_T (2) vs N_T(8), N_R(9), S_T(11), S_R(12), NE_R(6)
%   NE_T (5) vs N_T(8), N_R(9), S_T(11), S_R(12), SW_R(3)
%   N_T  (8) vs SW_T(2), SW_R(3), NE_T(5), NE_R(6), S_R(12)
%   S_T (11) vs SW_T(2), SW_R(3), NE_T(5), NE_R(6), N_R(9)
% Right-turn vs right-turn (in left-hand traffic, opposite right turns cross paths):
%   SW_R (3) vs NE_R(6)? Note: left-hand driving opposite R turns DO NOT cross if hook-free,
%   Wait: in LHT, SW->S (R) crosses NE->SW (T), N->S (T), S->N (T), N->SW (R), S->NE (R).
pairs = [
    % SW_T vs crossing & opposing R
    2 8; 2 9; 2 11; 2 12; 2 6;
    % NE_T vs crossing & opposing R
    5 8; 5 9; 5 11; 5 12; 5 3;
    % N_T vs crossing & opposing R
    8 3; 8 6; 8 12;
    % S_T vs crossing & opposing R
    11 3; 11 6; 11 9;
    % Crossing right-turns (perpendicular arms)
    3 9; 3 12; 6 9; 6 12;
];
for k = 1:size(pairs, 1)
    C(pairs(k,1), pairs(k,2)) = true;
    C(pairs(k,2), pairs(k,1)) = true;
end
cfg.conflictMat = C;

% --- Phase plans ---
pmA = false(4, 12);
pmA(1, 1:3)   = true; % SW (L,T,R)
pmA(2, 4:6)   = true; % NE (L,T,R)
pmA(3, 7:9)   = true; % N  (L,T,R)
pmA(4, 10:12) = true; % S  (L,T,R)

pmB = false(4, 12);
pmB(1, [1 2 4 5])   = true; % SW+NE straight & left
pmB(2, [3 6])       = true; % SW+NE right
pmB(3, [7 8 10 11]) = true; % N+S straight & left
pmB(4, [9 12])      = true; % N+S right

switch planName
    case 'PlanA'
        cfg.phaseMat = pmA;
        cfg.phaseNames = {'SW (L,T,R)','NE (L,T,R)','N (L,T,R)','S (L,T,R)'};
    case 'PlanB'
        cfg.phaseMat = pmB;
        cfg.phaseNames = {'SW+NE (L,T)','SW+NE (R)','N+S (L,T)','N+S (R)'};
    otherwise
        error('Unknown planName: %s', planName);
end

% Programmatic conflict verification of chosen phase plan
for ph = 1:size(cfg.phaseMat, 1)
    idx = find(cfg.phaseMat(ph, :));
    assert(~any(any(cfg.conflictMat(idx, idx))), ...
        'Conflict found inside %s phase %d!', planName, ph);
end

% --- Timing & storage parameters ---
cfg.dt = 1.0;
cfg.yellow = 3;
cfg.allRed = 2;
cfg.qExitCap = [30 30 20 20];  % ASSUMED exit storage (3 lanes x 10, 2 lanes x 10) [veh]
cfg.storage  = repmat(60, 1, 12);
cfg.storageExit = repmat(60, 1, 4);
cfg.s0 = cfg.satFlow;
cfg.sExit0 = cfg.satExit;
cfg.police = false;

% --- Assumed base demand (veh/h per arm) ---
% Labelled ASSUMED; no turning count exists yet (see SITRA_Field_Count_Sheet.docx)
switch lower(demandLevel)
    case 'low'
        armVph = [550 500 300 280];
    case 'medium'
        armVph = [1050 950 550 500];
    case 'high'
        armVph = [1500 1350 780 700];
    case 'one_sided'
        armVph = [1600 450 400 300];
    otherwise
        error('Unknown demandLevel: %s', demandLevel);
end

% Base turning shares [L, T, R] (scaled by turnScale)
lShare = min(0.45, 0.20 * turnScale);
rShare = min(0.45, 0.20 * turnScale);
tShare = max(0.10, 1.0 - lShare - rShare);
shares = [lShare, tShare, rShare];

cfg.demandLevel = demandLevel;
cfg.turnScale = turnScale;
cfg.demandVph = zeros(1, 12);
for a = 1:4
    cfg.demandVph((a-1)*3 + (1:3)) = armVph(a) * shares;
end
cfg.designFlow = cfg.demandVph / 3600; % [veh/s]
end
