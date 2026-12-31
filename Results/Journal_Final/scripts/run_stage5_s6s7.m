function run_stage5_s6s7()
%RUN_STAGE5_S6S7  Stage 5: S6/S7 parasitics, thermal & ambient/ESR sensitivity sweep.
clearvars; close all;
try set(groot, 'defaultFigureTheme', 'light'); catch; end
set(groot, 'defaultFigureVisible', 'off');

thisDir = fileparts(mfilename('fullpath'));
jfDir   = fileparts(thisDir);
rootDir = fileparts(fileparts(jfDir));
cd(rootDir);
addpath(rootDir);
addpath(fullfile(rootDir, 'baselines'));
addpath(fullfile(rootDir, 'S6_S7_parasitics'));

dataDir = fullfile(jfDir, 'data');
figDir  = fullfile(jfDir, 'figures');

%% 5.1 Run existing S6/S7 validation script
fprintf('\n=== [Stage 5.1] Running S6_S7_parasitics/run_all_S6_S7.m ===\n');
cd(fullfile(rootDir, 'S6_S7_parasitics'));
pass_s6s7 = run_all_S6_S7();
cd(rootDir);
fprintf('run_all_S6_S7 pass = %d\n', pass_s6s7);

%% 5.2 Pick best baseline on T6 between SOTL and Actuated using Stage 1 results
p_bl = bl_config();
net  = createNetwork();
scn  = bl_scenarios(p_bl);
A_t6 = bl_make_arrivals(scn(6), p_bl, 0);

rSOTL = bl_simulate('SOTL', A_t6, p_bl, net);
rACT  = bl_simulate('Actuated', A_t6, p_bl, net);
dSOTL = bl_metrics(rSOTL).avgDelay;
dACT  = bl_metrics(rACT).avgDelay;
if dSOTL <= dACT
    bestBL = 'SOTL';
    fprintf('Best baseline on T6: SOTL (%.3f s) vs Actuated (%.3f s)\n', dSOTL, dACT);
else
    bestBL = 'Actuated';
    fprintf('Best baseline on T6: Actuated (%.3f s) vs SOTL (%.3f s)\n', dACT, dSOTL);
end

evalCtrls = {'ICTMTetris', bestBL};
s6s7 = struct();

fid = fopen(fullfile(dataDir, 's6_s7_summary.csv'), 'w');
fprintf(fid, 'Controller,T6_Delay_s,ESR_Nom_mV,ESR_EoL_mV,CompError_V,FalseTrig_Raw,FalseTrig_Comp,Loss_Active_mW,Loss_Max_mW,Esw_uJ,Tj_Peak_40C,Delay_ns,Margin_V\n');
for c = 1:numel(evalCtrls)
    cname = evalCtrls{c};
    R = bl_simulate(cname, A_t6, p_bl, net);
    m = bl_metrics(R);
    out_nom = sim_parasitic_circuit(A_t6, R.gates, false);
    out_deg = sim_parasitic_circuit(A_t6, R.gates, true);
    pm = out_nom.params;
    esr_nom_mV = max(abs(out_nom.v_esr_drop), [], 'all') * 1e3;
    esr_eol_mV = max(abs(out_deg.v_esr_drop), [], 'all') * 1e3;
    comp_err_V = max(abs(out_nom.v_term_comp - R.qHist), [], 'all');

    thr = 0.5; tol = 1e-12;
    ref_det = R.qHist >= (thr - tol);
    raw_det = out_nom.v_term_raw >= (thr - tol);
    cmp_det = out_nom.v_term_comp >= (thr - tol);
    ft_raw  = sum(raw_det(:) ~= ref_det(:));
    ft_cmp  = sum(cmp_det(:) ~= ref_det(:));

    loss_max_mW = max(out_nom.p_cond(:)) * 1e3;
    loss_act_mW = mean(out_nom.p_cond(out_nom.p_cond > 0)) * 1e3;
    esw_uJ      = 0.5 * pm.V_source * (pm.V_source / pm.R_load) * (pm.t_rise + pm.t_fall) * 1e6;
    tj_peak_C   = max(out_nom.t_junc(:));
    delay_ns    = (pm.t_don + pm.t_rise + pm.t_doff + pm.t_fall) * 1e9;
    margin_V    = pm.V_ds_max - pm.V_source;

    fprintf(fid, '%s,%.4f,%.4f,%.4f,%.3e,%d,%d,%.4f,%.4f,%.4f,%.4f,%.2f,%.2f\n', ...
        cname, m.avgDelay, esr_nom_mV, esr_eol_mV, comp_err_V, ft_raw, ft_cmp, ...
        loss_act_mW, loss_max_mW, esw_uJ, tj_peak_C, delay_ns, margin_V);

    s6s7.(cname) = struct( ...
        'esr_drop_mV', [esr_nom_mV, esr_eol_mV], ...
        'comp_error_V', comp_err_V, ...
        'false_triggers', [ft_raw, ft_cmp], ...
        'loss_mW', loss_max_mW, ...
        'loss_active_mean_mW', loss_act_mW, ...
        'Esw_uJ', esw_uJ, ...
        'Tj_peak_C', tj_peak_C, ...
        'delay_ns', delay_ns, ...
        'margin_V', margin_V, ...
        't6_delay_s', m.avgDelay);
    fprintf('  %-12s | ESR=[%.2f, %.2f] mV | CompErr=%.2e V | FT=[%d, %d] | Pcond=%.2f mW | Esw=%.3f uJ | Tj=%.2f C\n', ...
        cname, esr_nom_mV, esr_eol_mV, comp_err_V, ft_raw, ft_cmp, loss_max_mW, esw_uJ, tj_peak_C);
end
fclose(fid);

%% 5.3 Sensitivity sweep: ambient {30, 40, 50} C x ESR {5, 10, 20} mOhm
ambList = [30, 40, 50];
esrList = [5e-3, 10e-3, 20e-3];
sensRows = {};
fidS = fopen(fullfile(dataDir, 'fig_s5_s6s7_sensitivity.csv'), 'w');
fprintf(fidS, 'Controller,Ambient_C,ESR_mOhm,MaxESR_Drop_mV,CompError_V,FalseTrig_Raw,FalseTrig_Comp,Tj_Peak_C,ThermalMargin_C\n');

for c = 1:numel(evalCtrls)
    cname = evalCtrls{c};
    R = bl_simulate(cname, A_t6, p_bl, net);
    pm = params_parasitics();
    for ia = 1:numel(ambList)
        for ie = 1:numel(esrList)
            tAmb = ambList(ia);
            rEsr = esrList(ie);
            % Exact same physical equations as sim_parasitic_circuit.m with swept (tAmb, rEsr)
            out_n = sim_parasitic_circuit(A_t6, R.gates, false);
            scaleEsr = rEsr / pm.R_esr_nom(1);
            v_drop = out_n.v_esr_drop * scaleEsr;
            v_raw  = out_n.v_int + v_drop - (out_n.v_int ./ pm.R_leak) * pm.dt_traffic;
            v_cmp  = v_raw - v_drop + (out_n.v_int ./ pm.R_leak) * pm.dt_traffic;
            t_j    = out_n.t_junc - pm.T_ambient + tAmb;

            maxDrop_mV = max(abs(v_drop), [], 'all') * 1e3;
            compErr_V  = max(abs(v_cmp - R.qHist), [], 'all');
            thr = 0.5; tol = 1e-12;
            ref_det = R.qHist >= (thr - tol);
            ftRaw = sum((v_raw(:) >= (thr - tol)) ~= ref_det(:));
            ftCmp = sum((v_cmp(:) >= (thr - tol)) ~= ref_det(:));
            tjPk  = max(t_j(:));
            marg  = pm.T_j_max - tjPk;

            fprintf(fidS, '%s,%d,%.0f,%.4f,%.3e,%d,%d,%.4f,%.4f\n', ...
                cname, tAmb, rEsr*1e3, maxDrop_mV, compErr_V, ftRaw, ftCmp, tjPk, marg);
            sensRows{end+1} = struct('controller',cname,'ambient_C',tAmb,'esr_mOhm',rEsr*1e3, ...
                'esr_drop_mV',maxDrop_mV,'comp_error_V',compErr_V,'false_triggers_raw',ftRaw, ...
                'false_triggers_comp',ftCmp,'Tj_peak_C',tjPk,'thermal_margin_C',marg);
        end
    end
end
fclose(fidS);

% Sensitivity figure (2 panels: ESR drop vs ESR, Tj_peak vs ambient)
h = figure('Visible','off','Position',[60 60 1000 440]);
tiledlayout(1, 2, 'TileSpacing', 'compact', 'Padding', 'compact');
nexttile;
hold on; grid on; box on;
cols = [0.910 0.631 0.000; 0.761 0.231 0.353];
if strcmp(bestBL, 'Actuated'), cols(2,:) = [0.200 0.600 0.302]; end
for c = 1:numel(evalCtrls)
    cname = evalCtrls{c};
    dispC = strrep(cname, 'ICTMTetris', 'ICTM-Tetris');
    drops = zeros(size(esrList));
    for ie = 1:numel(esrList)
        for k = 1:numel(sensRows)
            sr = sensRows{k};
            if strcmp(sr.controller, cname) && sr.ambient_C == 40 && abs(sr.esr_mOhm - esrList(ie)*1e3) < 1e-6
                drops(ie) = sr.esr_drop_mV;
            end
        end
    end
    plot(esrList*1e3, drops, '-o', 'Color', cols(c,:), 'LineWidth', 1.8, 'MarkerFaceColor', cols(c,:), 'DisplayName', dispC);
end
xlabel('Capacitor ESR [m\Omega]'); ylabel('Peak \Delta V_{ESR} [mV]');
legend('Location', 'southeast');
text(0.03, 0.93, '(a)', 'Units','normalized','FontWeight','bold');
hold off;

nexttile;
hold on; grid on; box on;
for c = 1:numel(evalCtrls)
    cname = evalCtrls{c};
    dispC = strrep(cname, 'ICTMTetris', 'ICTM-Tetris');
    tjs = zeros(size(ambList));
    for ia = 1:numel(ambList)
        for k = 1:numel(sensRows)
            sr = sensRows{k};
            if strcmp(sr.controller, cname) && sr.ambient_C == ambList(ia) && abs(sr.esr_mOhm - 5) < 1e-6
                tjs(ia) = sr.Tj_peak_C;
            end
        end
    end
    plot(ambList, tjs, '-s', 'Color', cols(c,:), 'LineWidth', 1.8, 'MarkerFaceColor', cols(c,:), 'DisplayName', dispC);
end
yline(150, '--k', 'LineWidth', 1.2, 'DisplayName', 'T_{j,max} (150 ^\circC)');
xlabel('Cabinet Ambient Temperature [^\circC]'); ylabel('Peak MOSFET T_j [^\circC]');
legend('Location', 'east');
text(0.03, 0.93, '(b)', 'Units','normalized','FontWeight','bold');
hold off;
save_pub_fig(h, fullfile(figDir, 'fig_s5_s6s7_sensitivity'));

save(fullfile(dataDir, 'stage5_data.mat'), 's6s7', 'sensRows', 'bestBL', 'pass_s6s7');
fprintf('=== Stage 5 COMPLETE (bestBL=%s) ===\n', bestBL);
end

function save_pub_fig(h, basePath)
try theme(h, 'light'); catch; end
set(h, 'Color', 'w');
savefig(h, [basePath '.fig']);
exportgraphics(h, [basePath '.png'], 'Resolution', 300, 'BackgroundColor', 'white');
close(h);
end
