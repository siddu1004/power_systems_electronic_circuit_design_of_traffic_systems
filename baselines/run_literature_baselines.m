function [D, ctrls, ids] = run_literature_baselines(seeds, ctrls, p, csvName)
%RUN_LITERATURE_BASELINES  ICTM-Tetris against baselines taken from the literature.
%
%   [D, ctrls, ids] = run_literature_baselines(seeds, ctrls, p, csvName)
%
%   Runs every controller in CTRLS on scenarios T1-T14 with the given SEEDS
%   (identical arrivals for all controllers) and returns D(scenario,controller),
%   the mean average delay [s/veh]. Defaults: seeds 101:105 (tuning),
%   all original and literature controllers, bl_config() parameters.
%   With CSVNAME the table is written to Results/baselines/<csvName>.
%
%   Literature baselines added for the paper:
%     SOTL     Gershenson 2005 (self-organising lights, sotl-platoon)
%     CycleMP  Le et al. 2015 / Anderson et al. 2018 (cycle-based Max-Pressure)
%     CapBP    Gregoire et al. 2015 (capacity-aware back-pressure)

here = fileparts(mfilename('fullpath'));
root = fileparts(here);
addpath(root); addpath(here);
if nargin < 1 || isempty(seeds), seeds = 101:105; end
if nargin < 2 || isempty(ctrls)
    ctrls = {'SITRA','Webster','Actuated','MaxPressure','SOTL','CycleMP','CapBP','ICTMTetris'};
end
if nargin < 3 || isempty(p), p = bl_config(); end
net = createNetwork();
scn = bl_scenarios(p);
nS = numel(scn); nC = numel(ctrls);
D = zeros(nS, nC);
ids = cell(1, nS);
for i = 1:nS
    s = scn(i);
    ids{i} = s.id;
    pp = p;
    if isfield(s,'q0') && ~isempty(s.q0), pp.q0 = s.q0; else, pp.q0 = zeros(1,4); end
    if isfield(s,'events'), pp.events = s.events; else, pp.events = []; end
    if s.stochastic, sd = seeds; else, sd = 0; end
    for j = 1:numel(sd)
        A = bl_make_arrivals(s, pp, sd(j));
        if ~isempty(pp.events), A = bl_inject('apply_demand', A, pp.events); end
        for c = 1:nC
            R = bl_simulate(ctrls{c}, A, pp, net);
            M = bl_metrics(R);
            D(i,c) = D(i,c) + M.avgDelay / numel(sd);
        end
    end
end

if nargin >= 4 && ~isempty(csvName)
    outDir = fullfile(root, 'Results', 'baselines');
    if ~exist(outDir, 'dir'), mkdir(outDir); end
    fid = fopen(fullfile(outDir, csvName), 'w');
    fprintf(fid, 'Scenario'); fprintf(fid, ',%s', ctrls{:}); fprintf(fid, '\n');
    for i = 1:nS
        fprintf(fid, '%s', ids{i}); fprintf(fid, ',%.3f', D(i,:)); fprintf(fid, '\n');
    end
    fprintf(fid, 'Mean'); fprintf(fid, ',%.3f', mean(D,1)); fprintf(fid, '\n');
    fclose(fid);
end
end
