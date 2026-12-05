function ok = test_ictm_tetris()
%TEST_ICTM_TETRIS  Checks for the ICTM-Tetris MATLAB controllers.
%
%   1. Port check: ICTMCore (v3 junction core) must reproduce the Python
%      reference (Results/BlockTetris/sitra/results.json, "BlockTetris")
%      on T1-T14 within 0.5 % average delay.
%   2. Runs the FULL ICTM-Tetris next to the four existing controllers on
%      T1-T14 (5 seeds) and prints the average-delay table, so a broken
%      controller is visible at once (it must serve every vehicle class:
%      finite delay, no approach left unserved for the whole run).
%
%   test_ictm_tetris          % from the repo root or baselines/

here = fileparts(mfilename('fullpath'));
root = fileparts(here);
addpath(root); addpath(here);
p = bl_config();
net = createNetwork();
scn = bl_scenarios(p);
ctrls = {'SITRA','Webster','Actuated','MaxPressure','ICTMCore','ICTMTetris'};
nS = numel(scn); nC = numel(ctrls);
D = zeros(nS, nC);
starve = false(nS, nC);
for i = 1:nS
    s = scn(i);
    pp = p;
    if isfield(s,'q0') && ~isempty(s.q0), pp.q0 = s.q0; else, pp.q0 = zeros(1,4); end
    if isfield(s,'events'), pp.events = s.events; else, pp.events = []; end
    if s.stochastic, seeds = p.seeds; else, seeds = 0; end
    for j = 1:numel(seeds)
        A = bl_make_arrivals(s, pp, seeds(j));
        if ~isempty(pp.events), A = bl_inject('apply_demand', A, pp.events); end
        for c = 1:nC
            R = bl_simulate(ctrls{c}, A, pp, net);
            M = bl_metrics(R);
            D(i,c) = D(i,c) + M.avgDelay / numel(seeds);
            for b = 1:3
                if sum(R.activeHist == b) == 0 && sum(A.count(:,b)) > 0
                    starve(i,c) = true;
                end
            end
        end
    end
end

fprintf('\nAverage delay [s/veh], mean of seeds\n%-5s', 'Scn');
fprintf('%13s', ctrls{:}); fprintf('\n');
for i = 1:nS
    fprintf('%-5s', scn(i).id); fprintf('%13.2f', D(i,:)); fprintf('\n');
end
fprintf('%-5s', 'Mean'); fprintf('%13.2f', mean(D,1)); fprintf('\n');
[~, best] = min(D, [], 2);
for c = 1:nC
    fprintf('%-12s best in %2d of %d scenarios\n', ctrls{c}, sum(best == c), nS);
end

ok = true;
% --- 1. port check against Python -------------------------------------------
ref = fullfile(root, 'Results', 'BlockTetris', 'sitra', 'results.json');
if exist(ref, 'file')
    J = jsondecode(fileread(ref));
    worst = 0;
    for i = 1:nS
        key = matlab.lang.makeValidName([scn(i).id '|BlockTetris']);
        if isfield(J, key)
            worst = max(worst, abs(D(i,5) - J.(key).avgDelay) / J.(key).avgDelay);
        end
    end
    fprintf('\nICTMCore vs Python reference: worst relative error %.4f %%\n', 100*worst);
    ok = ok && worst < 0.005;
else
    fprintf('\n(reference %s not found, port check skipped)\n', ref);
end
% --- 2. sanity of the full controller ---------------------------------------
if any(~isfinite(D(:))), fprintf('FAIL: non-finite delay\n'); ok = false; end
if any(starve(:,nC)), fprintf('FAIL: ICTMTetris never served an approach in %s\n', ...
        strjoin({scn(starve(:,nC)).id}, ', ')); ok = false; end
if ok, fprintf('test_ictm_tetris: PASS\n'); else, fprintf('test_ictm_tetris: FAIL\n'); end
end
