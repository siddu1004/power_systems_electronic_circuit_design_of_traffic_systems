function run_sumo_corridor_city(seedsCorridor, seedsCity)
%RUN_SUMO_CORRIDOR_CITY  Build Coimbatore Peelamedu corridor & full city
%   networks via blocktetris.sumo_net and drive them live from MATLAB via
%   sumo_bridge.py (Stage 2 controllers, police OFF). Compares side by side
%   with stored Python v13 results without overwriting any stored files.

root = fileparts(fileparts(mfilename('fullpath')));
addpath(root); addpath(fullfile(root, 'sumo_matlab'));
venvPy = 'C:\Users\saisi\.antigravity-ide\external\sumo_venv\Scripts\python.exe';
outData = fullfile(root, 'Results', 'Two_Way_SUMO_RESCO', 'data');
outFigs = fullfile(root, 'Results', 'Two_Way_SUMO_RESCO', 'figures');
if nargin < 1 || isempty(seedsCorridor), seedsCorridor = 1; end
if nargin < 2 || isempty(seedsCity), seedsCity = 1; end

% 1. Build both networks & normal-peak route files via Python
prepPy = fullfile(root, 'sumo', 'prep_coimbatore.py');
if ~exist(fullfile(root, 'sumo'), 'dir'), mkdir(fullfile(root, 'sumo')); end
fid = fopen(prepPy, 'w');
fprintf(fid, 'import os, sys; sys.path.insert(0, r"%s")\n', root);
fprintf(fid, 'from blocktetris import sumo_experiments as S\n');
fprintf(fid, 'for name, osm, scale in [("peelamedu", "data/osm/coimbatore_peelamedu.json", 0.08), ("city", "data/osm/coimbatore_city.json", 0.04)]:\n');
fprintf(fid, '    d = S.prepare(os.path.join(r"%s", osm), name)\n', root);
fprintf(fid, '    for sd in %s:\n', sprintf('[%s]', strjoin(string(unique([seedsCorridor(:); seedsCity(:)])), ',')));
fprintf(fid, '        rf = os.path.join(d, f"routes_s{sd}_x{scale:g}.rou.xml")\n');
fprintf(fid, '        if not os.path.exists(rf):\n');
fprintf(fid, '            S.make_routes(d, sd, scale)\n');
fprintf(fid, '    print("READY", name, d)\n');
fclose(fid);
[st0, out0] = system(sprintf('"%s" "%s"', venvPy, prepPy));
fprintf('%s\n', out0);
if st0 ~= 0
    warning('Coimbatore network preparation returned non-zero status; check run_log.md');
end

% 2. Run corridor normal-peak (measure wall time) & city normal-peak
ctrls = {'Fixed','Actuated','MaxPressure','ICTMTetris'};
rows = {};
for netTag = {'peelamedu', 'city'}
    nt = netTag{1};
    d = fullfile(root, 'sumo', nt);
    if strcmp(nt, 'peelamedu'), scale = 0.08; sds = seedsCorridor; else, scale = 0.04; sds = seedsCity; end
    for ci = 1:numel(ctrls)
        c = ctrls{ci};
        for sd = sds(:).'
            rf = fullfile(d, sprintf('routes_s%d_x%g.rou.xml', sd, scale));
            if ~exist(rf, 'file'), continue; end
            [dl, srv, tel, wall, nTls] = run_one_coimbatore(venvPy, root, d, rf, c, sd);
            fprintf('%-10s | %-11s | sd=%d | tls=%3d | delay=%6.1f s | served=%.3f | tel=%d | wall=%.1f s\n', ...
                nt, c, sd, nTls, dl, srv, tel, wall);
            rows(end+1, :) = {nt, c, sd, nTls, dl, srv, tel, wall}; %#ok<AGROW>
        end
    end
end

fid = fopen(fullfile(outData, 'sumo_corridor_city_matlab.csv'), 'w');
fprintf(fid, 'network,controller,seed,n_tls,delay_s,served,teleports,wall_s\n');
for i = 1:size(rows, 1)
    fprintf(fid, '%s,%s,%d,%d,%.3f,%.4f,%d,%.2f\n', rows{i,:});
end
fclose(fid);

% Plot figure if rows exist
if ~isempty(rows)
    f = figure('Visible', 'off', 'Color', 'w', 'Position', [100 100 840 420]);
    try theme(f, 'light'); catch, end
    M = NaN(2, numel(ctrls));
    for ni = 1:2
        nt = {'peelamedu','city'}; nt = nt{ni};
        for ci = 1:numel(ctrls)
            idx = strcmp(rows(:,1), nt) & strcmp(rows(:,2), ctrls{ci});
            if any(idx), M(ni, ci) = mean(cell2mat(rows(idx, 5)), 'omitnan'); end
        end
    end
    bar(1:2, M); xticks(1:2); xticklabels({'Peelamedu corridor', 'Coimbatore city'});
    ylabel('Mean time loss (s/veh)');
    legend(ctrls, 'Location', 'northwest', 'NumColumns', 4); grid on;
    exportgraphics(f, fullfile(outFigs, 'sumo_corridor_city.png'), 'Resolution', 300, 'BackgroundColor', 'white');
    savefig(f, fullfile(outFigs, 'sumo_corridor_city.fig'));
    close(f);
end
end

function [delay, srv, tel, wall, nTls] = run_one_coimbatore(venvPy, root, d, rf, ctrl, sd)
addpath(root); addpath(fullfile(root, 'sumo_matlab'));
pe = pyenv;
if ~strcmpi(string(pe.Executable), string(venvPy))
    pyenv('Version', venvPy, 'ExecutionMode', 'OutOfProcess');
end
if count(py.sys.path, fullfile(root, 'sumo_matlab')) == 0
    insert(py.sys.path, int32(0), fullfile(root, 'sumo_matlab'));
end
sb = py.importlib.import_module('sumo_bridge');

if strcmp(ctrl, 'Actuated')
    nf = fullfile(d, 'net_act.net.xml');
else
    nf = fullfile(d, 'net.net.xml');
end
addF = fullfile(d, 'vtypes.add.xml');

tic;
cfgS = py.dict(pyargs( ...
    'net_file', nf, 'route_file', rf, 'additional_files', addF, ...
    'step_length', 1.0, 'seed', int32(sd), 'begin', int32(0), 'end', int32(5400), ...
    'time_to_teleport', '300', 'extrapolate_departpos', false, 'eager_insert', false, ...
    'write_unfinished', true, 'write_undeparted', false, 'use_ext_view', false ...
));
topo = sb.start(cfgS);
tlsIdsPy = cell(topo{'tls_ids'});
nTls = numel(tlsIdsPy);

if strcmp(ctrl, 'Fixed') || strcmp(ctrl, 'Actuated')
    while true
        obs = sb.step(py.dict());
        if logical(obs{'done'}), break; end
    end
else
    offsPy = cell(topo{'tls_offsets'});
    tlsIds = cell(1, nTls); offs = zeros(nTls, 2);
    cfgs = cell(1, nTls); sts = cell(1, nTls); greens = cell(1, nTls);
    lastPh = ones(1, nTls);
    for i = 1:nTls
        tid = char(tlsIdsPy{i}); tlsIds{i} = tid;
        op = cellfun(@double, cell(offsPy{i}));
        offs(i, :) = [op(1) + 1, op(2)];
        info = topo{'tls_info'}{tid};
        gPy = cell(info{'greens'});
        P = max(1, numel(gPy)); nL = double(info{'n_links'});
        gStrs = cell(1, P); pm = false(P, nL);
        for ph = 1:P
            s = char(gPy{ph}); gStrs{ph} = s; pm(ph, :) = (s == 'G' | s == 'g');
        end
        greens{i} = gStrs;
        cfgs{i} = struct('phaseMat', pm, 'conflictMat', false(nL, nL), 'exitOf', 1:nL, ...
            'qExitCap', repmat(20, 1, nL), 'storage', repmat(60, 1, nL), ...
            'storageExit', repmat(60, 1, nL), 'yellow', 3, 'allRed', 2, ...
            'dt', 1.0, 'police', false, 'slot', 10, 'satFlow', ones(1, nL));
        sts{i} = [];
    end
    obs = sb.step(py.dict()); tStep = 0;
    while ~logical(obs{'done'})
        tStep = tStep + 1;
        allQ   = cellfun(@double, cell(obs{'all_q'}));
        allArr = cellfun(@double, cell(obs{'all_arr'}));
        allOut = cellfun(@double, cell(obs{'all_out_n'}));
        stDict = py.dict();
        for i = 1:nTls
            tid = tlsIds{i};
            i1 = offs(i, 1); i2 = offs(i, 2);
            qL   = allQ(i1:i2);
            arrL = allArr(i1:i2);
            eL   = allOut(i1:i2);
            if strcmp(ctrl, 'MaxPressure')
                [phA, ~, sts{i}] = ctrl_maxpressure_gen(tStep, qL, eL, arrL, sts{i}, cfgs{i});
            else
                [phA, ~, sts{i}] = ictm_general(tStep, qL, eL, arrL, sts{i}, cfgs{i});
            end
            if phA > 0, lastPh(i) = phA; stStr = greens{i}{phA};
            elseif isfield(sts{i}, 'mode') && strcmp(sts{i}.mode, 'yellow')
                oldG = greens{i}{lastPh(i)}; stStr = oldG; stStr(oldG == 'G' | oldG == 'g') = 'y';
            else, stStr = repmat('r', 1, numel(greens{i}{1}));
            end
            stDict{tid} = stStr;
        end
        obs = sb.step(stDict);
    end
end
res = sb.finish();
wall = toc;
delay = double(res{'delay'});
srv   = double(res{'served'});
tel   = double(res{'teleports'});
end
