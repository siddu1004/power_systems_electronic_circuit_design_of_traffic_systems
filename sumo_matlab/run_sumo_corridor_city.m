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
fprintf(fid, 'for name, osm, scale in [("peelamedu", "data/osm/coimbatore_peelamedu.json", 0.07), ("city", "data/osm/coimbatore_city.json", 0.03)]:\n');
fprintf(fid, '    d = S.prepare(os.path.join(r"%s", osm), name)\n', root);
fprintf(fid, '    for sd in %s:\n', sprintf('[%s]', strjoin(string(unique([seedsCorridor(:); seedsCity(:)])), ',')));
fprintf(fid, '        rf = os.path.join(d, f"routes_s{sd}_x{scale:g}.rou.xml")\n');
fprintf(fid, '        if not os.path.exists(rf):\n');
fprintf(fid, '            S.make_routes(d, sd, scale)\n');
fprintf(fid, '    print("READY", name, d)\n');
fclose(fid);
pe = pyenv;
if strcmp(string(pe.Status), 'NotLoaded')
    pyenv('Version', venvPy, 'ExecutionMode', 'InProcess');
end
if count(py.sys.path, fullfile(root, 'sumo_matlab')) == 0
    insert(py.sys.path, int32(0), fullfile(root, 'sumo_matlab'));
end
sbH = py.importlib.import_module('sumo_bridge_ml');
out0 = char(sbH.run_python_silent(prepPy));
fprintf('%s\n', out0);

% 2. Run corridor normal-peak (measure wall time) & city normal-peak
ctrls = {'Fixed','Actuated','MaxPressure','ICTMTetris'};
rows = {};
for netTag = {'peelamedu', 'city'}
    nt = netTag{1};
    d = fullfile(root, 'sumo', nt);
    if strcmp(nt, 'peelamedu'), scale = 0.07; sds = seedsCorridor; else, scale = 0.03; sds = seedsCity; end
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
if strcmp(string(pe.Status), 'NotLoaded')
    pyenv('Version', venvPy, 'ExecutionMode', 'InProcess');
end
if count(py.sys.path, fullfile(root, 'sumo_matlab')) == 0
    insert(py.sys.path, int32(0), fullfile(root, 'sumo_matlab'));
end
sbf = py.importlib.import_module('sumo_bridge_fast');

if strcmp(ctrl, 'Actuated')
    nf = fullfile(d, 'net_act.net.xml');
else
    nf = fullfile(d, 'net.net.xml');
end
addF = fullfile(d, 'vtypes.add.xml');

tic;
meta = sbf.start_flat(nf, rf, 1.0, int32(sd), int32(0), int32(5400), ...
    addF, '300', false, false, true, false, false, 60.0);
nTls = double(meta{'n_tls'});

if strcmp(ctrl, 'Fixed') || strcmp(ctrl, 'Actuated')
    while true
        buf = typecast(uint8(sbf.step_fast('')), 'double');
        if buf(1) >= 0.5, break; end
    end
else
    totalL = double(meta{'total_links'});
    offsI = double(typecast(uint8(meta{'offs_flat'}), 'int32'));
    nLinksI = double(typecast(uint8(meta{'n_links_flat'}), 'int32'));
    gLines = strsplit(char(meta{'greens_blob'}), newline, 'CollapseDelimiters', false);
    offs = reshape(offsI, 2, nTls).';
    offs(:, 1) = offs(:, 1) + 1;
    cfgs = cell(1, nTls); sts = cell(1, nTls); greens = cell(1, nTls);
    lastPh = ones(1, nTls);
    for i = 1:nTls
        gStrs = strsplit(gLines{i}, '|');
        P = max(1, numel(gStrs)); nL = nLinksI(i);
        pm = false(P, nL);
        for ph = 1:P
            s = gStrs{ph}; pm(ph, :) = (s == 'G' | s == 'g');
        end
        greens{i} = gStrs;
        cfgs{i} = struct('phaseMat', pm, 'conflictMat', false(nL, nL), 'exitOf', 1:nL, ...
            'qExitCap', repmat(20, 1, nL), 'storage', repmat(60, 1, nL), ...
            'storageExit', repmat(60, 1, nL), 'yellow', 3, 'allRed', 2, ...
            'dt', 1.0, 'police', false, 'slot', 10, 'satFlow', ones(1, nL));
        sts{i} = [];
    end
    buf = typecast(uint8(sbf.step_fast('')), 'double'); tStep = 0;
    stParts = cell(1, nTls);
    while buf(1) < 0.5
        tStep = tStep + 1;
        allQ   = buf(3 : 2 + totalL);
        allArr = buf(3 + totalL : 2 + 2*totalL);
        allOut = buf(3 + 2*totalL : 2 + 3*totalL);
        for i = 1:nTls
            i1 = offs(i, 1); i2 = offs(i, 2);
            qL = allQ(i1:i2); arrL = allArr(i1:i2); eL = allOut(i1:i2);
            if strcmp(ctrl, 'MaxPressure')
                [phA, ~, sts{i}] = ctrl_maxpressure_gen(tStep, qL, eL, arrL, sts{i}, cfgs{i});
            else
                [phA, ~, sts{i}] = ictm_general_ml(tStep, qL, eL, arrL, sts{i}, cfgs{i});
            end
            if phA > 0, lastPh(i) = phA; stStr = greens{i}{phA};
            elseif isfield(sts{i}, 'mode') && strcmp(sts{i}.mode, 'yellow')
                oldG = greens{i}{lastPh(i)}; stStr = oldG; stStr(oldG == 'G' | oldG == 'g') = 'y';
            else, stStr = repmat('r', 1, numel(greens{i}{1}));
            end
            stParts{i} = stStr;
        end
        buf = typecast(uint8(sbf.step_fast(strjoin(stParts, ','))), 'double');
    end
end
fin = typecast(uint8(sbf.finish_flat()), 'double');
wall = toc;
delay = fin(1);
srv   = fin(2);
tel   = fin(4);
end
