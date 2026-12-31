function run_two_way_sitra(seeds, file, cases)
%RUN_TWO_WAY_SITRA  Two-way SITRA Junction in SUMO: five controllers, two phase plans, the same arrivals for all.
%   Demand is ASSUMED (sitra_two_way_demand.csv). No controller setting was tuned on this junction.
if nargin < 1, seeds = 201:210; end
if nargin < 2, file = 'sitra_two_way.csv'; end
C = {'low', .6, 0, 0; 'medium', .8, 0, 0; 'high', 1, 0, 0; 'more_turns', .8, .25, 0; 'fewer_turns', .8, -.25, 0; 'surge_SW', .8, 0, 1};
if nargin < 3, cases = 1:size(C,1); end
f = fopen(file, 'w'); fprintf(f, 'case,plan,controller,seed,delay_s,longest_wait_s,vehicles,finished,queue_balance_error,conflicts\n');
for i = cases, for pl = 'AB', for s = seeds
    c = struct('map', 'sitra2', 'plan', pl, 'seed', s, 'horizon', 1800); c.demand = sitra_demand(C{i,2}, C{i,3}); c.green = webster_greens(c.demand, pl);
    if C{i,4}, c.surge = {'SW', 300, 700, 2}; end                      % twice the demand from the south-west for 400 s
    for k = {'Webster', 'Actuated', 'MaxPressure', 'ICTM', 'ICTMcity'}
        M = sumo_run(c, k{1}); fprintf(f, '%s,%s,%s,%d,%.3f,%.0f,%d,%d,%g,%d\n', C{i,1}, pl, k{1}, s, M.delay, M.longest_wait, M.vehicles, M.finished, M.balance, M.conflicts); fflush_(f);
    end
end, end, end
fclose(f);
end
function fflush_(f)
if exist('OCTAVE_VERSION', 'builtin'), fflush(f); end
end
