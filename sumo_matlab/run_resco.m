function run_resco(resco, maps, seeds, file, ctrls)
%RUN_RESCO  The public RESCO maps with the signals decided in MATLAB or Octave. No setting was tuned on these maps.
%   resco: folder of a clone of github.com/Pi-Star-Lab/RESCO
if nargin < 2 || isempty(maps), maps = {'cologne1','cologne3','cologne8','ingolstadt1','ingolstadt7','ingolstadt21','grid4x4','arterial4x4'}; end
if nargin < 3 || isempty(seeds), seeds = 1:5; end
if nargin < 4, file = 'resco.csv'; end
if nargin < 5, ctrls = {'Fixed','SumoActuated','MaxPressure','ICTM','ICTMcity'}; end
f = fopen(file, 'w'); fprintf(f, 'map,controller,seed,delay_s,longest_wait_s,vehicles,finished,queue_balance_error,conflicts,run_time_s\n');
for m = maps, for s = seeds, for k = ctrls
    t0 = tic; M = sumo_run(struct('map', m{1}, 'seed', s, 'horizon', 3600, 'resco', resco), k{1});
    fprintf(f, '%s,%s,%d,%.3f,%.0f,%d,%d,%g,%d,%.1f\n', m{1}, k{1}, s, M.delay, M.longest_wait, M.vehicles, M.finished, M.balance, M.conflicts, toc(t0)); if exist('OCTAVE_VERSION', 'builtin'), fflush(f); end
end, end, end
fclose(f);
end
