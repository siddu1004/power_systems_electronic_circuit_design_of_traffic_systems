function run_resco(resco, maps, seeds, file, ctrls)
%RUN_RESCO  The public RESCO maps with the signals decided in MATLAB or Octave. No setting was tuned on these maps.
%   resco: folder of a clone of github.com/Pi-Star-Lab/RESCO
if nargin < 2 || isempty(maps), maps = {'cologne1','cologne3','cologne8','ingolstadt1','ingolstadt7','ingolstadt21','grid4x4','arterial4x4'}; end
if nargin < 3 || isempty(seeds), seeds = 1:5; end
if nargin < 4, file = 'resco.csv'; end
if nargin < 5, ctrls = {'Fixed','SumoActuated','MaxPressure','ICTM','ICTMcity'}; end
jobs = cell(numel(maps)*numel(seeds)*numel(ctrls), 3);
idx = 0;
for m = maps, for s = seeds, for k = ctrls
    idx = idx + 1; jobs(idx, :) = {m{1}, k{1}, s};
end, end, end
nJ = size(jobs, 1);
res = cell(nJ, 1); walls = zeros(nJ, 1);
if ~exist('OCTAVE_VERSION', 'builtin') && nJ > 1
    if isempty(gcp('nocreate')), parpool('Processes', min(6, feature('numcores'))); end
    here = fileparts(mfilename('fullpath'));
    parfor j = 1:nJ
        addpath(here);
        t0 = tic;
        res{j} = sumo_run(struct('map', jobs{j,1}, 'seed', jobs{j,3}, 'horizon', 3600, 'resco', resco), jobs{j,2});
        walls(j) = toc(t0);
    end
else
    for j = 1:nJ
        t0 = tic;
        res{j} = sumo_run(struct('map', jobs{j,1}, 'seed', jobs{j,3}, 'horizon', 3600, 'resco', resco), jobs{j,2});
        walls(j) = toc(t0);
    end
end
f = fopen(file, 'w'); fprintf(f, 'map,controller,seed,delay_s,longest_wait_s,vehicles,finished,queue_balance_error,conflicts,run_time_s\n');
for j = 1:nJ
    M = res{j};
    fprintf(f, '%s,%s,%d,%.3f,%.0f,%d,%d,%g,%d,%.1f\n', jobs{j,1}, jobs{j,2}, jobs{j,3}, M.delay, M.longest_wait, M.vehicles, M.finished, M.balance, M.conflicts, walls(j));
    if exist('OCTAVE_VERSION', 'builtin'), fflush(f); end
end
fclose(f);
end
