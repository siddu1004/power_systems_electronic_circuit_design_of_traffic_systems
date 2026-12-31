function run_resco_matlab(mapsIn, seedsIn)
%RUN_RESCO_MATLAB  Drive RESCO benchmark maps live from MATLAB via
%   sumo_matlab/sumo_bridge.py using exact RESCO flags, 60 m extended view,
%   time windows, and delay metric (mean(timeLoss + departDelay)).
%   Controllers: SUMO-static (fixed), SUMO-Actuated, MaxPressure, ICTMTetris
%   (police OFF, zero tuning).  Outputs Results/Two_Way_SUMO_RESCO/data/resco_matlab.csv.

root = fileparts(fileparts(mfilename('fullpath')));
addpath(root); addpath(fullfile(root, 'sumo_matlab'));
venvPy = 'C:\Users\saisi\.antigravity-ide\external\sumo_venv\Scripts\python.exe';
rescoDir = 'C:\Users\saisi\.antigravity-ide\external\RESCO';
outData = fullfile(root, 'Results', 'Two_Way_SUMO_RESCO', 'data');
outFigs = fullfile(root, 'Results', 'Two_Way_SUMO_RESCO', 'figures');
workDir = fullfile(root, 'sumo', 'resco_matlab');
if ~exist(workDir, 'dir'), mkdir(workDir); end

allMaps = {'cologne1','cologne3','cologne8','ingolstadt1','ingolstadt7','ingolstadt21','grid4x4','arterial4x4'};
wins = containers.Map(allMaps, {[25200 28800],[25200 28800],[25200 28800],[57600 61200],[57600 61200],[57600 61200],[0 3600],[0 3600]});
if nargin < 1 || isempty(mapsIn), mapsIn = allMaps; end
if nargin < 2 || isempty(seedsIn), seedsIn = 1:5; end

% Reference stored Python numbers (Results/BlockTetris/resco/results.json)
refJSON = jsondecode(fileread(fullfile(root, 'Results', 'BlockTetris', 'resco', 'results.json')));
ctrls = {'Fixed','Actuated','MaxPressure','ICTMTetris'};

% Build actuated networks & unzip grid4x4/arterial4x4 routes via Python helper
prepPy = fullfile(workDir, 'prep_resco.py');
fid = fopen(prepPy, 'w');
fprintf(fid, 'import os, re, zipfile\n');
fprintf(fid, 'resco = r"%s"; out = r"%s"\n', rescoDir, workDir);
fprintf(fid, 'def act_net(src, dst):\n');
fprintf(fid, '    txt = open(src).read()\n');
fprintf(fid, '    def fix_logic(m):\n');
fprintf(fid, '        blk = m.group(0).replace("type=\\"static\\"", "type=\\"actuated\\"")\n');
fprintf(fid, '        def fix_ph(p):\n');
fprintf(fid, '            ph = p.group(0); st = re.search(r"state=\\"([^\\"]+)\\"", ph).group(1)\n');
fprintf(fid, '            if "y" in st.lower() or not re.search("[Gg]", st) or "minDur" in ph: return ph\n');
fprintf(fid, '            dur = float(re.search(r"duration=\\"([^\\"]+)\\"", ph).group(1))\n');
fprintf(fid, '            return ph.replace("<phase ", f"<phase minDur=\\"5\\" maxDur=\\"{max(50.0, dur):g}\\" ", 1)\n');
fprintf(fid, '        return re.sub(r"<phase [^>]*>", fix_ph, blk)\n');
fprintf(fid, '    open(dst, "w").write(re.sub(r"<tlLogic .*?</tlLogic>", fix_logic, txt, flags=re.S))\n');
fprintf(fid, 'for m in %s:\n', sprintf('["%s"]', strjoin(mapsIn, '","')));
fprintf(fid, '    env = os.path.join(resco, "resco_benchmark", "environments", m)\n');
fprintf(fid, '    d = os.path.join(out, m); os.makedirs(d, exist_ok=True)\n');
fprintf(fid, '    na = os.path.join(d, m + "_act.net.xml")\n');
fprintf(fid, '    if not os.path.exists(na): act_net(os.path.join(env, m + ".net.xml"), na)\n');
fprintf(fid, '    if m in ("grid4x4", "arterial4x4"):\n');
fprintf(fid, '        zp = os.path.join(env, m + ".zip")\n');
fprintf(fid, '        with zipfile.ZipFile(zp) as z:\n');
fprintf(fid, '            for s in %s:\n', sprintf('[%s]', strjoin(string(seedsIn), ',')));
fprintf(fid, '                rf = os.path.join(d, f"{m}_{s}.rou.xml")\n');
fprintf(fid, '                if not os.path.exists(rf):\n');
fprintf(fid, '                    nm = next(n for n in z.namelist() if n.endswith(f"{m}_{s}.rou.xml"))\n');
fprintf(fid, '                    open(rf, "wb").write(z.read(nm))\n');
fprintf(fid, 'print("PREP_OK")\n');
fclose(fid);
pe = pyenv;
if strcmp(string(pe.Status), 'NotLoaded')
    pyenv('Version', venvPy, 'ExecutionMode', 'InProcess');
end
if count(py.sys.path, fullfile(root, 'sumo_matlab')) == 0
    insert(py.sys.path, int32(0), fullfile(root, 'sumo_matlab'));
end
sbHelper = py.importlib.import_module('sumo_bridge_ml');
out0 = char(sbHelper.run_python_silent(prepPy));
assert(contains(out0, 'PREP_OK'), 'prep_resco failed: %s', out0);

% Build job list
jobs = {};
for mi = 1:numel(mapsIn)
    m = mapsIn{mi};
    for ci = 1:numel(ctrls)
        for si = 1:numel(seedsIn)
            jobs(end+1, :) = {m, ctrls{ci}, seedsIn(si)}; %#ok<AGROW>
        end
    end
end
nJobs = size(jobs, 1);
delays = NaN(nJobs, 1);
served = NaN(nJobs, 1);
walls  = NaN(nJobs, 1);

if isempty(gcp('nocreate'))
    parpool('Processes', min(4, feature('numcores')));
end
fprintf('Running %d RESCO jobs live from MATLAB...\n', nJobs);
tAll = tic;
parfor j = 1:nJobs
    m = jobs{j,1}; c = jobs{j,2}; sd = jobs{j,3};
    wb = wins(m);
    dJ = NaN; sJ = NaN; wJ = NaN;
    for att = 1:2
        try
            [dJ, sJ, wJ] = run_one_resco(venvPy, root, rescoDir, workDir, m, c, sd, wb(1), wb(2));
            break;
        catch ME
            fprintf('WARN retry %d job %d (%s %s s%d): %s\n', att, j, m, c, sd, ME.message);
        end
    end
    delays(j) = dJ; served(j) = sJ; walls(j) = wJ;
end
fprintf('Finished %d RESCO jobs in %.1f s.\n', nJobs, toc(tAll));

% Save every single run (needed to inspect single-run gridlocks)
fidR = fopen(fullfile(outData, 'resco_matlab_runs.csv'), 'w');
fprintf(fidR, 'map,controller,seed,delay_s,served,wall_s\n');
for j = 1:nJobs
    fprintf(fidR, '%s,%s,%d,%.3f,%.4f,%.2f\n', jobs{j,1}, jobs{j,2}, jobs{j,3}, delays(j), served(j), walls(j));
end
fclose(fidR);

% Load Claude Octave medians for direct comparison if present
octCsv = fullfile(root, 'Results', 'Two_Way_SUMO_RESCO', 'octave', 'resco_runs.csv');
octT = [];
if exist(octCsv, 'file'), octT = readtable(octCsv); end
octKeyMap = containers.Map(ctrls, {'Fixed','SumoActuated','MaxPressure','ICTM'});

% Summarise (median AND mean) & compare with stored Python v13 and Octave
fid = fopen(fullfile(outData, 'resco_matlab.csv'), 'w');
fprintf(fid, 'map,controller,matlab_median_s,matlab_mean_s,matlab_sd_s,matlab_served,n_seeds,octave_median_s,stored_python_s,diff_vs_py_s,wall_mean_s\n');
tabM = NaN(numel(mapsIn), numel(ctrls));
tabR = NaN(numel(mapsIn), numel(ctrls));
refKeyMap = containers.Map(ctrls, {'SUMO_static','Actuated','MaxPressure','ICTM_Tetris'});
for mi = 1:numel(mapsIn)
    m = mapsIn{mi};
    for ci = 1:numel(ctrls)
        c = ctrls{ci};
        idx = strcmp(jobs(:,1), m) & strcmp(jobs(:,2), c);
        vals = delays(idx); svs = served(idx); ws = walls(idx);
        medV = median(vals, 'omitnan'); mv = mean(vals, 'omitnan'); sdV = std(vals, 'omitnan');
        refV = NaN;
        if isfield(refJSON.table, m) && isfield(refJSON.table.(m), refKeyMap(c))
            refV = refJSON.table.(m).(refKeyMap(c)).mean;
        end
        octMed = NaN;
        if ~isempty(octT)
            om = strcmp(octT.map, m) & strcmp(octT.controller, octKeyMap(c));
            if any(om), octMed = median(octT.delay_s(om), 'omitnan'); end
        end
        tabM(mi, ci) = medV; tabR(mi, ci) = refV;
        fprintf(fid, '%s,%s,%.3f,%.3f,%.3f,%.4f,%d,%.3f,%.3f,%.3f,%.2f\n', ...
            m, c, medV, mv, sdV, mean(svs, 'omitnan'), sum(~isnan(vals)), octMed, refV, mv - refV, mean(ws, 'omitnan'));
    end
    fprintf('%-14s | Fixed=%6.1f (ref %6.1f) | Act=%6.1f (ref %6.1f) | MP=%6.1f (ref %6.1f) | ICTM=%6.1f (ref %6.1f)\n', ...
        m, tabM(mi,1), tabR(mi,1), tabM(mi,2), tabR(mi,2), tabM(mi,3), tabR(mi,3), tabM(mi,4), tabR(mi,4));
end
fclose(fid);

% Plot Figure (light theme explicitly!)
f = figure('Visible', 'off', 'Color', 'w', 'Position', [100 100 1040 480]);
try theme(f, 'light'); catch, end
bar(1:numel(mapsIn), tabM);
set(gca, 'YScale', 'log');
xticks(1:numel(mapsIn)); xticklabels(mapsIn); xtickangle(20);
ylabel('Median delay: timeLoss + departDelay (s/veh, log)');
legend(ctrls, 'Location', 'northwest', 'NumColumns', 4);
grid on;
exportgraphics(f, fullfile(outFigs, 'resco_matlab.png'), 'Resolution', 300, 'BackgroundColor', 'white');
savefig(f, fullfile(outFigs, 'resco_matlab.fig'));
close(f);
end

function [delay, srv, wall] = run_one_resco(venvPy, root, rescoDir, workDir, m, ctrl, sd, tBeg, tEnd)
addpath(root); addpath(fullfile(root, 'sumo_matlab'));
pe = pyenv;
if strcmp(string(pe.Status), 'NotLoaded')
    pyenv('Version', venvPy, 'ExecutionMode', 'InProcess');
end
if count(py.sys.path, fullfile(root, 'sumo_matlab')) == 0
    insert(py.sys.path, int32(0), fullfile(root, 'sumo_matlab'));
end
sbf = py.importlib.import_module('sumo_bridge_fast');

env = fullfile(rescoDir, 'resco_benchmark', 'environments', m);
if strcmp(ctrl, 'Actuated')
    netFile = fullfile(workDir, m, [m '_act.net.xml']);
else
    netFile = fullfile(env, [m '.net.xml']);
end
if strcmp(m, 'grid4x4') || strcmp(m, 'arterial4x4')
    rouFile = fullfile(workDir, m, sprintf('%s_%d.rou.xml', m, sd));
else
    rouFile = fullfile(env, [m '.rou.xml']);
end

tic;
meta = sbf.start_flat(netFile, rouFile, 1.0, int32(sd), int32(tBeg), int32(tEnd), ...
    '', '-1', true, true, true, true, true, 60.0);

if strcmp(ctrl, 'Fixed') || strcmp(ctrl, 'Actuated')
    while true
        buf = typecast(uint8(sbf.step_fast('')), 'double');
        if buf(1) >= 0.5, break; end
    end
else
    nT = double(meta{'n_tls'});
    totalL = double(meta{'total_links'});
    offsI = double(typecast(uint8(meta{'offs_flat'}), 'int32'));
    nLinksI = double(typecast(uint8(meta{'n_links_flat'}), 'int32'));
    gLines = strsplit(char(meta{'greens_blob'}), newline, 'CollapseDelimiters', false);
    offs = reshape(offsI, 2, nT).';
    offs(:, 1) = offs(:, 1) + 1;

    cfgs = cell(1, nT); sts = cell(1, nT); greens = cell(1, nT);
    lastPh = ones(1, nT);
    for i = 1:nT
        gStrs = strsplit(gLines{i}, '|');
        P = max(1, numel(gStrs));
        nL = nLinksI(i);
        pm = false(P, nL);
        for ph = 1:P
            s = gStrs{ph};
            pm(ph, :) = (s == 'G' | s == 'g');
        end
        greens{i} = gStrs;
        cfgs{i} = struct('phaseMat', pm, 'conflictMat', false(nL, nL), 'exitOf', 1:nL, ...
            'qExitCap', repmat(20, 1, nL), 'storage', repmat(60, 1, nL), ...
            'storageExit', repmat(60, 1, nL), 'yellow', 3, 'allRed', 2, ...
            'dt', 1.0, 'police', false, 'slot', 10, 'satFlow', ones(1, nL));
        sts{i} = [];
    end

    buf = typecast(uint8(sbf.step_fast('')), 'double');
    tStep = 0;
    stParts = cell(1, nT);
    while buf(1) < 0.5
        tStep = tStep + 1;
        allQ   = buf(3 : 2 + totalL);
        allArr = buf(3 + totalL : 2 + 2*totalL);
        allOut = buf(3 + 2*totalL : 2 + 3*totalL);
        for i = 1:nT
            i1 = offs(i, 1); i2 = offs(i, 2);
            qL = allQ(i1:i2); arrL = allArr(i1:i2); eL = allOut(i1:i2);
            if strcmp(ctrl, 'MaxPressure')
                [phA, ~, sts{i}] = ctrl_maxpressure_gen(tStep, qL, eL, arrL, sts{i}, cfgs{i});
            else
                [phA, ~, sts{i}] = ictm_general_ml(tStep, qL, eL, arrL, sts{i}, cfgs{i});
            end
            if phA > 0
                lastPh(i) = phA; stStr = greens{i}{phA};
            elseif isfield(sts{i}, 'mode') && strcmp(sts{i}.mode, 'yellow')
                oldG = greens{i}{lastPh(i)}; stStr = oldG; stStr(oldG == 'G' | oldG == 'g') = 'y';
            else
                stStr = repmat('r', 1, numel(greens{i}{1}));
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
end
