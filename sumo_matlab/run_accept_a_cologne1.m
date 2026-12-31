function ok = run_accept_a_cologne1()
%RUN_ACCEPT_A_COLOGNE1  Acceptance test A: drive RESCO cologne1 (fixed native
%   program) live from MATLAB via sumo_matlab/sumo_bridge.py, seeds 1..5.
%   Checks mean delay against stored 69.8 s (Results/BlockTetris/resco/results.json).

root = fileparts(fileparts(mfilename('fullpath')));
addpath(fullfile(root, 'sumo_matlab'));
outCsv = fullfile(root, 'Results', 'Two_Way_SUMO_RESCO', 'data', 'accept_a_cologne1.csv');
venvPy = 'C:\Users\saisi\.antigravity-ide\external\sumo_venv\Scripts\python.exe';
rescoDir = 'C:\Users\saisi\.antigravity-ide\external\RESCO';

% Configure pyenv once per MATLAB session
pe = pyenv;
if ~strcmpi(string(pe.Executable), string(venvPy))
    pyenv('Version', venvPy, 'ExecutionMode', 'OutOfProcess');
end
if count(py.sys.path, fullfile(root, 'sumo_matlab')) == 0
    insert(py.sys.path, int32(0), fullfile(root, 'sumo_matlab'));
end
sb = py.importlib.import_module('sumo_bridge_ml');

envDir = fullfile(rescoDir, 'resco_benchmark', 'environments', 'cologne1');
netFile = fullfile(envDir, 'cologne1.net.xml');
rouFile = fullfile(envDir, 'cologne1.rou.xml');

seeds = 1:5;
delays = zeros(1, numel(seeds));
served = zeros(1, numel(seeds));
nVeh   = zeros(1, numel(seeds));
tRun   = zeros(1, numel(seeds));

if isempty(gcp('nocreate'))
    parpool('Processes', 5);
end

parfor k = 1:numel(seeds)
    sd = seeds(k);
    pe = pyenv;
    if ~strcmpi(string(pe.Executable), string(venvPy))
        pyenv('Version', venvPy, 'ExecutionMode', 'OutOfProcess');
    end
    if count(py.sys.path, fullfile(root, 'sumo_matlab')) == 0
        insert(py.sys.path, int32(0), fullfile(root, 'sumo_matlab'));
    end
    sb = py.importlib.import_module('sumo_bridge_ml');
    tic;
    cfg = py.dict(pyargs( ...
        'net_file', netFile, ...
        'route_file', rouFile, ...
        'step_length', 1.0, ...
        'seed', int32(sd), ...
        'begin', int32(25200), ...
        'end', int32(28800), ...
        'time_to_teleport', '-1', ...
        'extrapolate_departpos', true, ...
        'eager_insert', true, ...
        'write_unfinished', true, ...
        'write_undeparted', true, ...
        'use_ext_view', false ...
    ));
    sb.start(cfg);
    emptyDict = py.dict();
    while true
        obs = sb.step(emptyDict);
        if logical(obs{'done'})
            break
        end
    end
    res = sb.finish();
    tRun(k) = toc;
    delays(k) = double(res{'delay'});
    served(k) = double(res{'served'});
    nVeh(k)   = double(res{'n_vehicles'});
    fprintf('cologne1 fixed seed %d: delay=%.3f s, served=%.4f, n=%d (%.1f s wall)\n', ...
        sd, delays(k), served(k), nVeh(k), tRun(k));
end

meanD = mean(delays);
refD  = 69.81050421836228;
diffD = abs(meanD - refD);
ok = (diffD <= 0.1);

fid = fopen(outCsv, 'w');
fprintf(fid, 'seed,delay_s,served,n_vehicles,wall_s\n');
for k = 1:numel(seeds)
    fprintf(fid, '%d,%.6f,%.6f,%d,%.3f\n', seeds(k), delays(k), served(k), nVeh(k), tRun(k));
end
fprintf(fid, 'mean,%.6f,%.6f,%.1f,%.3f\n', meanD, mean(served), mean(nVeh), mean(tRun));
fclose(fid);

fprintf('ACCEPTANCE TEST A: mean=%.3f s vs stored=%.3f s (|diff|=%.4f s) -> %s\n', ...
    meanD, refD, diffD, tern(ok, 'PASS', 'FAIL'));
end

function o = tern(c, a, b), if c, o = a; else, o = b; end, end
