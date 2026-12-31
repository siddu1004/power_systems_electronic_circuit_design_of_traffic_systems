function ok = test_bridge_conservation(outCsv)
%TEST_BRIDGE_CONSERVATION  Verifies exact queue conservation
%   q_new == q_old + arrivals - departures every second across SUMO steps
%   using sumo_matlab/sumo_bridge.py from MATLAB.

root = fileparts(fileparts(mfilename('fullpath')));
addpath(fullfile(root, 'sumo_matlab'));
if nargin < 1
    outCsv = fullfile(root, 'Results', 'Two_Way_SUMO_RESCO', 'data', 'bridge_conservation_check.csv');
end
venvPy = 'C:\Users\saisi\.antigravity-ide\external\sumo_venv\Scripts\python.exe';
pe = pyenv;
if ~strcmpi(string(pe.Executable), string(venvPy))
    pyenv('Version', venvPy, 'ExecutionMode', 'OutOfProcess');
end
if count(py.sys.path, fullfile(root, 'sumo_matlab')) == 0
    insert(py.sys.path, int32(0), fullfile(root, 'sumo_matlab'));
end
sb = py.importlib.import_module('sumo_bridge_ml');

% Build tiny 2-way test junction in temp dir (write XMLs directly from MATLAB)
tmpDir = tempname; mkdir(tmpDir);
netFile = fullfile(tmpDir, 't.net.xml');
rouFile = fullfile(tmpDir, 't.rou.xml');
nFile = fullfile(tmpDir, 'n.xml'); eFile = fullfile(tmpDir, 'e.xml');
fn = fopen(nFile, 'w'); fprintf(fn, '<nodes><node id="J" x="0" y="0" type="traffic_light"/><node id="W" x="-200" y="0"/><node id="E" x="200" y="0"/></nodes>'); fclose(fn);
fe = fopen(eFile, 'w'); fprintf(fe, '<edges><edge id="inW" from="W" to="J" numLanes="2" speed="13.9"/><edge id="outE" from="J" to="E" numLanes="2" speed="13.9"/></edges>'); fclose(fe);
pyCmd = sprintf('"%s" -c "import os,subprocess,sumo; subprocess.run([os.path.join(sumo.SUMO_HOME,''bin'',''netconvert.exe''),''-n'',r''%s'',''-e'',r''%s'',''-o'',r''%s'',''--no-turnarounds'',''--no-warnings''],check=True)"', venvPy, nFile, eFile, netFile);
[st0, out0] = system(pyCmd); assert(st0 == 0, out0);
fid = fopen(rouFile, 'w');
fprintf(fid, '<routes><route id="r" edges="inW outE"/>');
for k = 0:99
    fprintf(fid, '<vehicle id="v%d" route="r" depart="%.1f"/>', k, k * 1.5);
end
fprintf(fid, '</routes>'); fclose(fid);

movs = py.list({py.dict(pyargs('id','W2E','in_lanes',py.list({'inW_0','inW_1'}),'out_lanes',py.list({'outE_0','outE_1'})))});
sb.start(py.dict(pyargs('net_file',netFile,'route_file',rouFile,'step_length',1.0,'seed',int32(1), ...
    'begin',int32(0),'end',int32(200),'time_to_teleport','-1','movements',movs,'use_ext_view',false)));

qPrev = 0; maxErr = 0; nSteps = 0;
while true
    obs = sb.step(py.dict());
    qNow = cellfun(@double, cell(obs{'queue'}));
    arr  = cellfun(@double, cell(obs{'arrivals'}));
    dep  = cellfun(@double, cell(obs{'departures'}));
    err  = max(abs(qNow - (qPrev + arr - dep)));
    maxErr = max(maxErr, err);
    qPrev = qNow; nSteps = nSteps + 1;
    if logical(obs{'done'}), break; end
end
res = sb.finish();
rmdir(tmpDir, 's');
ok = (maxErr == 0) && (double(res{'max_cons_err'}) == 0);

fid = fopen(outCsv, 'w');
fprintf(fid, 'steps,matlab_max_cons_err,python_max_cons_err,status\n');
fprintf(fid, '%d,%.3e,%.3e,%s\n', nSteps, maxErr, double(res{'max_cons_err'}), tern(ok, 'PASS', 'FAIL'));
fclose(fid);
fprintf('Bridge conservation test: steps=%d maxErr=%.3e -> %s\n', nSteps, maxErr, tern(ok, 'PASS', 'FAIL'));
end

function o = tern(c, a, b), if c, o = a; else, o = b; end, end
