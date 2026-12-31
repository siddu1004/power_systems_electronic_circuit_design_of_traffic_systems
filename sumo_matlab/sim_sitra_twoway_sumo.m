function sim_sitra_twoway_sumo(seedsIn)
%SIM_SITRA_TWOWAY_SUMO  Build a genuine two-way, 4-arm, left-hand-driving
%   SITRA Junction SUMO network (3+3 Avinashi Rd, 2+2 Kurumbapalayam SH233,
%   2+2 Airport Rd; G. D. Naidu Flyover excluded) and drive all 5 generalised
%   MATLAB controllers live from MATLAB via sumo_bridge.py on Plan A & Plan B.

root = fileparts(fileparts(mfilename('fullpath')));
addpath(root); addpath(fullfile(root, 'sumo_matlab'));
if nargin < 1 || isempty(seedsIn), seedsIn = 201:205; end

venvPy = 'C:\Users\saisi\.antigravity-ide\external\sumo_venv\Scripts\python.exe';
outData = fullfile(root, 'Results', 'Two_Way_SUMO_RESCO', 'data');
outFigs = fullfile(root, 'Results', 'Two_Way_SUMO_RESCO', 'figures');
workDir = fullfile(root, 'sumo', 'twoway_sitra_matlab');
if ~exist(workDir, 'dir'), mkdir(workDir); end

% Build 2-way LHT 4-arm SITRA network via Python + netconvert
netFile = fullfile(workDir, 'twoway_sitra.net.xml');
buildPy = fullfile(workDir, 'build_twoway_net.py');
fid = fopen(buildPy, 'w');
fprintf(fid, 'import os, subprocess, sumo\n');
fprintf(fid, 'b = os.path.join(sumo.SUMO_HOME, "bin"); d = r"%s"\n', workDir);
fprintf(fid, 'nodes = (\n');
fprintf(fid, '  "<nodes>"\n');
fprintf(fid, '  "<node id=\\"J\\" x=\\"0\\" y=\\"0\\" type=\\"traffic_light\\"/>"\n');
fprintf(fid, '  "<node id=\\"SW\\" x=\\"-300\\" y=\\"0\\"/>"\n');
fprintf(fid, '  "<node id=\\"NE\\" x=\\"300\\" y=\\"0\\"/>"\n');
fprintf(fid, '  "<node id=\\"N\\" x=\\"0\\" y=\\"300\\"/>"\n');
fprintf(fid, '  "<node id=\\"S\\" x=\\"0\\" y=\\"-300\\"/>"\n');
fprintf(fid, '  "</nodes>"\n');
fprintf(fid, ')\n');
fprintf(fid, 'edges = (\n');
fprintf(fid, '  "<edges>"\n');
fprintf(fid, '  "<edge id=\\"in_SW\\" from=\\"SW\\" to=\\"J\\" numLanes=\\"3\\" speed=\\"11.1\\"/>"\n');
fprintf(fid, '  "<edge id=\\"out_SW\\" from=\\"J\\" to=\\"SW\\" numLanes=\\"3\\" speed=\\"11.1\\"/>"\n');
fprintf(fid, '  "<edge id=\\"in_NE\\" from=\\"NE\\" to=\\"J\\" numLanes=\\"3\\" speed=\\"11.1\\"/>"\n');
fprintf(fid, '  "<edge id=\\"out_NE\\" from=\\"J\\" to=\\"NE\\" numLanes=\\"3\\" speed=\\"11.1\\"/>"\n');
fprintf(fid, '  "<edge id=\\"in_N\\" from=\\"N\\" to=\\"J\\" numLanes=\\"2\\" speed=\\"13.9\\"/>"\n');
fprintf(fid, '  "<edge id=\\"out_N\\" from=\\"J\\" to=\\"N\\" numLanes=\\"2\\" speed=\\"13.9\\"/>"\n');
fprintf(fid, '  "<edge id=\\"in_S\\" from=\\"S\\" to=\\"J\\" numLanes=\\"2\\" speed=\\"13.9\\"/>"\n');
fprintf(fid, '  "<edge id=\\"out_S\\" from=\\"J\\" to=\\"S\\" numLanes=\\"2\\" speed=\\"13.9\\"/>"\n');
fprintf(fid, '  "</edges>"\n');
fprintf(fid, ')\n');
fprintf(fid, 'open(os.path.join(d, "n.nod.xml"), "w").write(nodes)\n');
fprintf(fid, 'open(os.path.join(d, "e.edg.xml"), "w").write(edges)\n');
fprintf(fid, 'subprocess.run([os.path.join(b, "netconvert.exe"), "-n", os.path.join(d, "n.nod.xml"), "-e", os.path.join(d, "e.edg.xml"), "-o", r"%s", "--lefthand", "true", "--no-turnarounds", "true", "--tls.yellow.time", "3", "--tls.allred.time", "2", "--no-warnings", "true"], check=True)\n', netFile);
fprintf(fid, 'print("TWOWAY_NET_OK")\n');
fclose(fid);
[st0, out0] = system(sprintf('"%s" "%s"', venvPy, buildPy));
assert(st0 == 0, 'build_twoway_net failed: %s', out0);

ctrls = {'Webster','Actuated','MaxPressure','SOTL','ICTMTetris'};
cases = {
    'medium_PlanA', 'PlanA', 'medium'
    'medium_PlanB', 'PlanB', 'medium'
    'low_PlanB',    'PlanB', 'low'
    'high_PlanB',   'PlanB', 'high'
    'onesided_PlanB','PlanB','one_sided'
};

jobs = {};
for ic = 1:size(cases, 1)
    for ci = 1:numel(ctrls)
        for si = 1:numel(seedsIn)
            jobs(end+1, :) = {cases{ic,1}, cases{ic,2}, cases{ic,3}, ctrls{ci}, seedsIn(si)}; %#ok<AGROW>
        end
    end
end
nJobs = size(jobs, 1);
delays = NaN(nJobs, 1);
served = NaN(nJobs, 1);
walls  = NaN(nJobs, 1);

if isempty(gcp('nocreate')), parpool('Processes', min(4, feature('numcores'))); end
fprintf('Running %d live two-way SITRA SUMO jobs (4 workers)...\n', nJobs);
t0 = tic;
parfor j = 1:nJobs
    okJ = false; dJ = NaN; sJ = NaN; wJ = NaN;
    for att = 1:2
        try
            [dJ, sJ, wJ] = run_one_twoway_sumo( ...
                venvPy, root, netFile, workDir, jobs{j,2}, jobs{j,3}, jobs{j,4}, jobs{j,5});
            okJ = true; break;
        catch ME
            fprintf('WARN retry %d job %d (%s %s s%d): %s\n', att, j, jobs{j,1}, jobs{j,4}, jobs{j,5}, ME.message);
        end
    end
    delays(j) = dJ; served(j) = sJ; walls(j) = wJ;
end
fprintf('Finished %d two-way SITRA SUMO jobs in %.1f s.\n', nJobs, toc(t0));

% Save CSV & figure
fid = fopen(fullfile(outData, 'sitra_twoway_sumo.csv'), 'w');
fprintf(fid, 'case,plan,demand,controller,delay_mean_s,delay_sd_s,served_mean,n_seeds,ictm_wins,wall_mean_s\n');
tab = zeros(size(cases, 1), numel(ctrls));
for ic = 1:size(cases, 1)
    tag = cases{ic,1};
    for ci = 1:numel(ctrls)
        idx = strcmp(jobs(:,1), tag) & strcmp(jobs(:,4), ctrls{ci});
        tab(ic, ci) = mean(delays(idx), 'omitnan');
    end
    [~, bestIdx] = min(tab(ic, :));
    for ci = 1:numel(ctrls)
        idx = strcmp(jobs(:,1), tag) & strcmp(jobs(:,4), ctrls{ci});
        v = delays(idx); sv = served(idx); ws = walls(idx);
        fprintf(fid, '%s,%s,%s,%s,%.3f,%.3f,%.4f,%d,%d,%.2f\n', ...
            tag, cases{ic,2}, cases{ic,3}, ctrls{ci}, mean(v,'omitnan'), std(v,'omitnan'), ...
            mean(sv,'omitnan'), sum(~isnan(v)), bestIdx == 5, mean(ws,'omitnan'));
    end
    fprintf('%-16s | Web=%5.1f Act=%5.1f MP=%5.1f SOTL=%5.1f ICTM=%5.1f | best=%s\n', ...
        tag, tab(ic,1), tab(ic,2), tab(ic,3), tab(ic,4), tab(ic,5), ctrls{bestIdx});
end
fclose(fid);

f = figure('Visible', 'off', 'Color', 'w', 'Position', [100 100 920 440]);
try theme(f, 'light'); catch, end
bar(1:size(cases, 1), tab);
xticks(1:size(cases, 1)); xticklabels(strrep(cases(:,1), '_', ' '));
ylabel('Mean delay: timeLoss + departDelay (s/veh)');
legend(ctrls, 'Location', 'northwest', 'NumColumns', 5);
grid on;
exportgraphics(f, fullfile(outFigs, 'sitra_twoway_sumo_delay.png'), 'Resolution', 300, 'BackgroundColor', 'white');
savefig(f, fullfile(outFigs, 'sitra_twoway_sumo_delay.fig'));
close(f);
end

function [delay, srv, wall] = run_one_twoway_sumo(venvPy, root, netFile, workDir, planName, dLev, ctrlName, sd)
addpath(root); addpath(fullfile(root, 'sumo_matlab'));
pe = pyenv;
if ~strcmpi(string(pe.Executable), string(venvPy))
    pyenv('Version', venvPy, 'ExecutionMode', 'OutOfProcess');
end
if count(py.sys.path, fullfile(root, 'sumo_matlab')) == 0
    insert(py.sys.path, int32(0), fullfile(root, 'sumo_matlab'));
end
sb = py.importlib.import_module('sumo_bridge_ml');

cfgTW = sitra_twoway_config(planName, dLev, 1.0);
T = 900;
tmpDir = tempname; mkdir(tmpDir);
rouFile = fullfile(tmpDir, 'r.rou.xml');

% Build identical Poisson routes per movement using MATLAB rng(sd)
rng(sd, 'twister');
inEdges  = {'in_SW','in_SW','in_SW','in_NE','in_NE','in_NE','in_N','in_N','in_N','in_S','in_S','in_S'};
outEdges = {'out_N','out_NE','out_S','out_S','out_SW','out_N','out_NE','out_S','out_SW','out_SW','out_N','out_NE'};
rows = [];
for m = 1:12
    cnts = poissrnd(cfgTW.designFlow(m), T, 1);
    for t = 1:T
        for k = 1:cnts(t)
            rows(end+1, :) = [(t - 1) + rand(), m]; %#ok<AGROW>
        end
    end
end
[~, ord] = sort(rows(:,1)); rows = rows(ord, :);
fid = fopen(rouFile, 'w');
fprintf(fid, '<routes><vType id="car" accel="2.4" decel="4.5" length="4.5" minGap="2.0" maxSpeed="13.9"/>\n');
for m = 1:12
    fprintf(fid, '<route id="m%d" edges="%s %s"/>\n', m, inEdges{m}, outEdges{m});
end
for j = 1:size(rows, 1)
    fprintf(fid, '<vehicle id="v%d" type="car" route="m%d" depart="%.2f" departLane="best" departSpeed="max"/>\n', j-1, rows(j,2), rows(j,1));
end
fprintf(fid, '</routes>\n'); fclose(fid);

tic;
cfgS = py.dict(pyargs( ...
    'net_file', netFile, 'route_file', rouFile, 'step_length', 1.0, ...
    'seed', int32(sd), 'begin', int32(0), 'end', int32(T), ...
    'time_to_teleport', '-1', 'extrapolate_departpos', true, 'eager_insert', true, ...
    'write_unfinished', true, 'write_undeparted', true, 'use_ext_view', true, 'ext_view_m', 60.0 ...
));
topo = sb.start(cfgS);
jInfo = topo{'tls_info'}{'J'};
inL  = cell(jInfo{'in_lanes'});
outL = cell(jInfo{'out_lanes'});
nL = numel(inL);

% Map each SUMO link to our 12 movements (1..12) by (inEdge, outEdge)
linkMov = zeros(1, nL);
for k = 1:nL
    il = char(inL{k}); ol = char(outL{k});
    ie = il(1:end-2); oe = ol(1:end-2);
    for m = 1:12
        if strcmp(ie, inEdges{m}) && strcmp(oe, outEdges{m})
            linkMov(k) = m; break;
        end
    end
end

% Build exact SUMO signal strings from Plan A / Plan B phaseMat
P = size(cfgTW.phaseMat, 1);
gStrs = cell(1, P);
for ph = 1:P
    sc = repmat('r', 1, nL);
    for k = 1:nL
        if linkMov(k) > 0 && cfgTW.phaseMat(ph, linkMov(k))
            sc(k) = 'G';
        end
    end
    gStrs{ph} = sc;
end

st = []; lastPh = 1;
obs = sb.step(py.dict());
tStep = 0;
while ~logical(obs{'done'})
    tStep = tStep + 1;
    qLink = cellfun(@double, cell(obs{'tls_q'}{'J'}));
    eLink = cellfun(@double, cell(obs{'tls_out_n'}{'J'}));
    qMov = zeros(1, 12); qExit = zeros(1, 4);
    for k = 1:nL
        m = linkMov(k);
        if m > 0
            qMov(m) = qMov(m) + qLink(k);
            qExit(cfgTW.exitOf(m)) = max(qExit(cfgTW.exitOf(m)), eLink(k));
        end
    end
    arrZ = zeros(1, 12);
    switch ctrlName
        case 'Webster',     [phA, ~, st] = ctrl_webster_gen(tStep, qMov, qExit, arrZ, st, cfgTW);
        case 'Actuated',    [phA, ~, st] = ctrl_actuated_gen(tStep, qMov, qExit, arrZ, st, cfgTW);
        case 'MaxPressure', [phA, ~, st] = ctrl_maxpressure_gen(tStep, qMov, qExit, arrZ, st, cfgTW);
        case 'SOTL',        [phA, ~, st] = ctrl_sotl_gen(tStep, qMov, qExit, arrZ, st, cfgTW);
        case 'ICTMTetris',  [phA, ~, st] = ictm_general_ml(tStep, qMov, qExit, arrZ, st, cfgTW);
    end
    if phA > 0
        lastPh = phA; stStr = gStrs{phA};
    elseif isfield(st, 'mode') && strcmp(st.mode, 'yellow')
        oldG = gStrs{lastPh}; stStr = oldG; stStr(oldG == 'G') = 'y';
    else
        stStr = repmat('r', 1, nL);
    end
    obs = sb.step(py.dict(pyargs('J', stStr)));
end
res = sb.finish();
wall = toc;
delay = double(res{'delay'});
srv   = double(res{'served'});
rmdir(tmpDir, 's');
end
