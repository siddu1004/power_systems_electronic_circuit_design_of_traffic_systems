function run_accept_b_oneway_sitra(seedsIn)
%RUN_ACCEPT_B_ONEWAY_SITRA  Acceptance test B: rebuild the exact 1-way SITRA
%   SUMO junction from blocktetris/micro_check.py and micro_live.py and drive
%   all 8 MATLAB controllers (baselines/bl_ctrl_*.m + mpcSignalModel.m) live
%   from MATLAB via sumo_bridge.py on tests T1..T8 and T11..T14.

root = fileparts(fileparts(mfilename('fullpath')));
addpath(root); addpath(fullfile(root, 'baselines')); addpath(fullfile(root, 'sumo_matlab'));
if nargin < 1 || isempty(seedsIn), seedsIn = 201:210; end

venvPy = 'C:\Users\saisi\.antigravity-ide\external\sumo_venv\Scripts\python.exe';
outData = fullfile(root, 'Results', 'Two_Way_SUMO_RESCO', 'data');
outFigs = fullfile(root, 'Results', 'Two_Way_SUMO_RESCO', 'figures');
workDir = fullfile(root, 'sumo', 'oneway_sitra_matlab');
if ~exist(workDir, 'dir'), mkdir(workDir); end

% Build 1-way SITRA network (write XMLs directly from MATLAB, exact match with micro_check.py)
netFile = fullfile(workDir, 'net.xml');
nFile = fullfile(workDir, 'n.nod.xml'); eFile = fullfile(workDir, 'e.edg.xml'); cFile = fullfile(workDir, 'c.con.xml');
fn = fopen(nFile, 'w');
fprintf(fn, '<nodes><node id="J" x="0" y="0" type="traffic_light"/><node id="i0" x="-900" y="-60"/><node id="o0" x="300" y="20"/><node id="i1" x="0" y="900"/><node id="o1" x="0" y="-300"/><node id="i2" x="900" y="-60"/><node id="o2" x="-300" y="20"/></nodes>');
fclose(fn);
fe = fopen(eFile, 'w');
fprintf(fe, '<edges><edge id="a0" from="i0" to="J" numLanes="2" speed="13.9"/><edge id="d0" from="J" to="o0" numLanes="2" speed="13.9"/><edge id="a1" from="i1" to="J" numLanes="1" speed="13.9"/><edge id="d1" from="J" to="o1" numLanes="1" speed="13.9"/><edge id="a2" from="i2" to="J" numLanes="1" speed="13.9"/><edge id="d2" from="J" to="o2" numLanes="1" speed="13.9"/></edges>');
fclose(fe);
fc = fopen(cFile, 'w');
fprintf(fc, '<connections><connection from="a0" to="d0" fromLane="0" toLane="0"/><connection from="a0" to="d0" fromLane="1" toLane="1"/><connection from="a1" to="d1" fromLane="0" toLane="0"/><connection from="a2" to="d2" fromLane="0" toLane="0"/></connections>');
fclose(fc);
buildCmd = sprintf('"%s" -c "import os,subprocess,sumo; subprocess.run([os.path.join(sumo.SUMO_HOME,''bin'',''netconvert.exe''),''-n'',r''%s'',''-e'',r''%s'',''-x'',r''%s'',''-o'',r''%s'',''--no-turnarounds'',''--no-warnings''],check=True)"', venvPy, nFile, eFile, cFile, netFile);
[st0, out0] = system(buildCmd);
assert(st0 == 0, 'netconvert failed: %s', out0);

% Reference headway taus calibrated to [0.65, 0.35, 0.25] veh/s (run calibration once)
tau = calibrate_taus(venvPy, fullfile(root, 'sumo_matlab'), netFile, workDir);
fprintf('Calibrated 1-way SITRA taus: [%.2f %.2f %.2f] s\n', tau(1), tau(2), tau(3));

p0 = bl_config();
scn = bl_scenarios(p0);
names = {'SITRA','Webster','Actuated','MaxPressure','SOTL','CycleMP','CapBP','ICTMTetris'};
runTests = [1 2 3 4 5 6 7 8 11 12 13 14];
expectedMean = [33.1, 39.7, 36.0, 33.5, 36.4, 40.5, 47.3, 28.4];

% Run (controller, test, seed) in parallel using OutOfProcess pyenv workers
jobs = [];
for ci = 1:numel(names)
    for ti = 1:numel(runTests)
        for si = 1:numel(seedsIn)
            jobs(end+1, :) = [ci, runTests(ti), seedsIn(si)]; %#ok<AGROW>
        end
    end
end
nJobs = size(jobs, 1);
delays = NaN(nJobs, 1);
maxCons = zeros(nJobs, 1);

if isempty(gcp('nocreate'))
    parpool('Processes', min(6, feature('numcores')));
end
fprintf('Running %d live 1-way SITRA SUMO jobs from MATLAB...\n', nJobs);
tic;
parfor j = 1:nJobs
    ci = jobs(j,1); ti = jobs(j,2); sd = jobs(j,3);
    dJ = NaN; mJ = NaN;
    for att = 1:2
        try
            [dJ, mJ] = run_one_job(venvPy, root, netFile, names{ci}, ti, sd, tau, p0, scn(ti));
            break;
        catch ME
            fprintf('WARN retry %d job %d (%s T%d s%d): %s\n', att, j, names{ci}, ti, sd, ME.message);
        end
    end
    delays(j) = dJ; maxCons(j) = mJ;
end
fprintf('Done %d jobs in %.1f s. Max queue conservation err = %.3e\n', nJobs, toc, max(maxCons));

% Aggregate means
Dmat = NaN(numel(runTests), numel(names), numel(seedsIn));
for j = 1:nJobs
    ti = find(runTests == jobs(j,2), 1);
    si = find(seedsIn == jobs(j,3), 1);
    Dmat(ti, jobs(j,1), si) = delays(j);
end
means = squeeze(mean(Dmat, 3, 'omitnan'));
overall = mean(means, 1, 'omitnan');

% Write CSV
fid = fopen(fullfile(outData, 'accept_b_oneway_sumo.csv'), 'w');
fprintf(fid, 'controller,expected_python_s,measured_matlab_s,diff_s,abs_diff_s,within_0p5s\n');
for ci = 1:numel(names)
    df = overall(ci) - expectedMean(ci);
    fprintf(fid, '%s,%.2f,%.3f,%.3f,%.3f,%d\n', names{ci}, expectedMean(ci), overall(ci), df, abs(df), abs(df) <= 0.5);
    fprintf('%-12s: expected=%5.1f s, measured=%5.2f s, diff=%+5.2f s\n', names{ci}, expectedMean(ci), overall(ci), df);
end
fclose(fid);

% Also save per-test CSV
fid2 = fopen(fullfile(outData, 'accept_b_oneway_sumo_by_test.csv'), 'w');
fprintf(fid2, 'test,%s\n', strjoin(names, ','));
for ti = 1:numel(runTests)
    fprintf(fid2, 'T%d', runTests(ti));
    for ci = 1:numel(names), fprintf(fid2, ',%.3f', means(ti, ci)); end
    fprintf(fid2, '\n');
end
fclose(fid2);

% Plot figure (300 dpi PNG + .fig)
f = figure('Visible', 'off', 'Color', 'w', 'Position', [100 100 920 480]);
try theme(f, 'light'); catch, end
bar(1:numel(names), [expectedMean(:), overall(:)]);
xticks(1:numel(names)); xticklabels(names);
ylabel('Mean delay across 12 tests (s/veh)');
legend({'Stored Python (micro\_live.py)', 'Live MATLAB bridge (SUMO 1.29)'}, 'Location', 'northwest');
grid on;
exportgraphics(f, fullfile(outFigs, 'accept_b_oneway_sumo.png'), 'Resolution', 300, 'BackgroundColor', 'white');
savefig(f, fullfile(outFigs, 'accept_b_oneway_sumo.fig'));
close(f);
end

function tau = calibrate_taus(venvPy, bridgeDir, netFile, workDir)
% Calibrate Kraus tau per approach so saturated discharge matches [0.65 0.35 0.25] veh/s
caps = [0.65 0.35 0.25];
lanes = [2 1 1];
tau = [1.5 1.5 1.5];
cmd = sprintf('"%s" -c "import os,sys,numpy as np,sumo,traci,tempfile; b=os.path.join(sumo.SUMO_HOME,''bin''); caps=[0.65,0.35,0.25]; lanes=[2,1,1]; L=900.; out=[]; \nfor i in range(3):\n best=None\n for tau in np.arange(1.0,4.01,0.1):\n  with tempfile.TemporaryDirectory() as d:\n   rows=[(2.*k/lanes[i],i) for k in range(60)]\n   open(d+''/r.rou.xml'',''w'').write(''<routes><vType id=\"v\" tau=\"''+f''{tau:.2f}''+''\"/><route id=\"r\" edges=\"a''+str(i)+'' d''+str(i)+''\"/>''+''''.join(f''<vehicle id=\"{j}\" type=\"v\" route=\"r\" depart=\"{x:.2f}\" departLane=\"best\" departSpeed=\"max\"/>'' for j,(x,_) in enumerate(rows))+''</routes>'')\n   traci.start([b+''/sumo.exe'',''-n'',r''%s'',''-r'',d+''/r.rou.xml'',''--step-length'',''0.5'',''--seed'',''1'',''--no-step-log'',''--no-warnings'',''--time-to-teleport'',''-1'',''--collision.action'',''none''])\n   links=[int(l[0][0][1]) for l in traci.trafficlight.getControlledLinks(''J'')]\n   st=''''.join(''G'' if k==i else ''r'' for k in links)\n   traci.trafficlight.setRedYellowGreenState(''J'',st)\n   gone=set(); qs=[]\n   for s in range(120+80):\n    if s>=120: qs.append(60-len(gone))\n    traci.simulationStep(); traci.simulationStep()\n    for v in traci.edge.getLastStepVehicleIDs(f''d{i}''): gone.add(v)\n   traci.close()\n   sat=(qs[20]-qs[60])/40.; e=abs(sat-caps[i])\n   if best is None or e<best[0]: best=(e,tau,sat)\n out.append(round(best[1],2))\nprint(''TAUS:'',out[0],out[1],out[2])"', venvPy, netFile);
% Simpler: run a clean tiny python file instead of escaped one-liner
calPy = fullfile(workDir, 'cal_tau.py');
fid = fopen(calPy, 'w');
fprintf(fid, 'import os, tempfile, numpy as np, sumo, traci\n');
fprintf(fid, 'b = os.path.join(sumo.SUMO_HOME, "bin")\n');
fprintf(fid, 'net = r"%s"\n', netFile);
fprintf(fid, 'caps, lanes = [0.65, 0.35, 0.25], [2, 1, 1]\n');
fprintf(fid, 'out = []\n');
fprintf(fid, 'for i in range(3):\n');
fprintf(fid, '    best = None\n');
fprintf(fid, '    for tau in np.arange(1.0, 4.01, 0.1):\n');
fprintf(fid, '        with tempfile.TemporaryDirectory() as d:\n');
fprintf(fid, '            rf = os.path.join(d, "r.rou.xml")\n');
fprintf(fid, '            rows = [2.0 * k / lanes[i] for k in range(60)]\n');
fprintf(fid, '            s = "<routes><vType id=\\"v\\" tau=\\"%.2f\\"/><route id=\\"r\\" edges=\\"a%d d%d\\"/>" %% (tau, i, i)\n');
fprintf(fid, '            s += "".join("<vehicle id=\\"%d\\" type=\\"v\\" route=\\"r\\" depart=\\"%.2f\\" departLane=\\"best\\" departSpeed=\\"max\\"/>" %% (j, x) for j, x in enumerate(rows))\n');
fprintf(fid, '            open(rf, "w").write(s + "</routes>")\n');
fprintf(fid, '            traci.start([os.path.join(b, "sumo.exe"), "-n", net, "-r", rf, "--step-length", "0.5", "--seed", "1", "--no-step-log", "--no-warnings", "--time-to-teleport", "-1", "--collision.action", "none"])\n');
fprintf(fid, '            links = [int(l[0][0][1]) for l in traci.trafficlight.getControlledLinks("J")]\n');
fprintf(fid, '            traci.trafficlight.setRedYellowGreenState("J", "".join("G" if k == i else "r" for k in links))\n');
fprintf(fid, '            gone = set(); qs = []\n');
fprintf(fid, '            for step in range(200):\n');
fprintf(fid, '                if step >= 120: qs.append(60 - len(gone))\n');
fprintf(fid, '                traci.simulationStep(); traci.simulationStep()\n');
fprintf(fid, '                gone.update(traci.edge.getLastStepVehicleIDs("d%d" %% i))\n');
fprintf(fid, '            traci.close()\n');
fprintf(fid, '            sat = (qs[20] - qs[60]) / 40.0; e = abs(sat - caps[i])\n');
fprintf(fid, '            if best is None or e < best[0]: best = (e, float(tau), float(sat))\n');
fprintf(fid, '    out.append(best[1])\n');
fprintf(fid, 'print("TAUS:", out[0], out[1], out[2])\n');
fclose(fid);
[st, out] = system(sprintf('"%s" "%s"', venvPy, calPy));
assert(st == 0, 'cal_tau failed: %s', out);
tk = regexp(out, 'TAUS:\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)', 'tokens', 'once');
tau = [str2double(tk{1}), str2double(tk{2}), str2double(tk{3})];
end

function [delay, maxCons] = run_one_job(venvPy, root, netFile, cname, ti, sd, tau, p0, s)
addpath(root); addpath(fullfile(root, 'baselines')); addpath(fullfile(root, 'sumo_matlab'));
pe = pyenv;
if ~strcmpi(string(pe.Executable), string(venvPy))
    pyenv('Version', venvPy, 'ExecutionMode', 'OutOfProcess');
end
if count(py.sys.path, fullfile(root, 'sumo_matlab')) == 0
    insert(py.sys.path, int32(0), fullfile(root, 'sumo_matlab'));
end
sb = py.importlib.import_module('sumo_bridge_ml');

p = p0; p.q0 = s.q0; p.events = s.events;
net = createNetwork();
A = bl_make_arrivals(s, p, sd * s.stochastic);
if ~isempty(p.events)
    A = bl_inject('apply_demand', A, p.events);
    net = bl_inject('apply_network', net, p.events);
end
N = numel(A.tVec);
if s.stochastic
    v = A.count;
else
    cum = cumsum(A.count, 1);
    v = floor(cum + 1e-9) - floor([zeros(1,3); cum(1:end-1,:)] + 1e-9);
end

% Write temporary route file (exact micro_live.py logic)
W = 120; L = 900; tt = L / 13.9; lanes = [2 1 1];
tmpDir = tempname; mkdir(tmpDir);
rouFile = fullfile(tmpDir, 'r.rou.xml');
rows = [];
for b = 1:3
    for k = 0:(round(s.q0(b)) - 1)
        rows(end+1, :) = [2.0 * k / lanes(b), b - 1]; %#ok<AGROW>
    end
    for x = 1:N
        cnt = round(v(x, b));
        for k = 0:(cnt - 1)
            rows(end+1, :) = [W + (x - 1) - tt + (k + 0.5) / cnt, b - 1]; %#ok<AGROW>
        end
    end
end
[~, ord] = sort(rows(:,1)); rows = rows(ord, :);
fid = fopen(rouFile, 'w');
fprintf(fid, '<routes>');
for b = 1:3, fprintf(fid, '<vType id="v%d" tau="%.2f"/><route id="r%d" edges="a%d d%d"/>', b-1, tau(b), b-1, b-1, b-1); end
for j = 1:size(rows, 1)
    fprintf(fid, '<vehicle id="%d" type="v%d" route="r%d" depart="%.2f" departLane="best" departSpeed="max"/>', j-1, rows(j,2), rows(j,2), max(0, rows(j,1)));
end
fprintf(fid, '</routes>'); fclose(fid);

movs = py.list({ ...
    py.dict(pyargs('id','B1','in_lanes',py.list({'a0_0','a0_1'}),'out_lanes',py.list({'d0_0','d0_1'}))), ...
    py.dict(pyargs('id','B2','in_lanes',py.list({'a1_0'}),'out_lanes',py.list({'d1_0'}))), ...
    py.dict(pyargs('id','B3','in_lanes',py.list({'a2_0'}),'out_lanes',py.list({'d2_0'}))) ...
});
cfg = py.dict(pyargs( ...
    'net_file', netFile, 'route_file', rouFile, 'step_length', 0.5, ...
    'seed', int32(sd + 1), 'time_to_teleport', '-1', 'collision_action', 'none', ...
    'movements', movs, 'use_ext_view', false, 'write_unfinished', false, 'write_undeparted', false ...
));
topo = sb.start(cfg);
jInfo = topo{'tls_info'}{'J'};
inL = cell(jInfo{'in_lanes'});
links = zeros(1, numel(inL));
for k = 1:numel(inL)
    sIn = char(inL{k});
    links(k) = str2double(sIn(2)) + 1; % 'a0_0' -> 1, 'a1_0' -> 2, 'a2_0' -> 3
end

% Warmup 120 s (all red)
allRed = repmat('r', 1, numel(links));
for w = 1:W
    sb.step(py.dict(pyargs('J', allRed)));
end

% Run live MATLAB controller for N seconds
st = []; ss = []; last = 0; q4 = 0; design = mean(A.rate, 1);
cumArr = [zeros(1,3); cumsum(v, 1)];
gone = zeros(1, 3); Hsum = 0; maxCons = 0;
for x = 1:N
    t = A.tVec(x);
    q = [max(0, s.q0(1:3) + cumArr(x,:) - gone), q4];
    Hsum = Hsum + sum(q(1:3));
    if ~isempty(p.events), [z, ss] = bl_inject('apply_sensor', q, t, p.events, ss); else, z = q; end
    nk = zeros(1,3); if x > 1, nk = v(x-1,:); end
    info = struct('rate', A.rate(x,:), 'design', design, 'vehPrev', nk);
    switch cname
        case 'SITRA',       [g, ~] = mpcSignalModel(t, z, net, p.mpc, info.rate);
        case 'Webster',     [g, st] = bl_ctrl_webster(t, z, info, st, p, net);
        case 'Actuated',    [g, st] = bl_ctrl_actuated(t, z, info, st, p, net);
        case 'MaxPressure', [g, st] = bl_ctrl_maxpressure(t, z, info, st, p, net);
        case 'SOTL',        [g, st] = bl_ctrl_sotl(t, z, info, st, p, net);
        case 'CycleMP',     [g, st] = bl_ctrl_cycle_mp(t, z, info, st, p, net);
        case 'CapBP',       [g, st] = bl_ctrl_cap_bp(t, z, info, st, p, net);
        case 'ICTMTetris',  [g, st] = bl_ctrl_ictm_tetris(t, z, info, st, p, net);
    end
    if ~isempty(p.events), g = bl_inject('apply_active', g, t, p.events); end
    if g > 0, last = g; end
    stChars = repmat('r', 1, numel(links));
    for k = 1:numel(links)
        if links(k) == g, stChars(k) = 'G';
        elseif g == 0 && links(k) == last, stChars(k) = 'y';
        end
    end
    obs = sb.step(py.dict(pyargs('J', stChars)));
    dep = cellfun(@double, cell(obs{'departures'}));
    gone = gone + dep;
    q4 = max(0, q4 + sum(dep) - min(0.45, q4));
    maxCons = max(maxCons, double(obs{'max_cons_err'}));
end
sb.finish();
rmdir(tmpDir, 's');
delay = Hsum / max(sum(v(:)), 1);
end
