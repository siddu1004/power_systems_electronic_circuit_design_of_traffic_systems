function regen_light_figures()
%REGEN_LIGHT_FIGURES  Re-exports .fig files created under MATLAB R2026a dark
%   theme into crisp white-background 300-dpi PNGs.

root = fileparts(fileparts(mfilename('fullpath')));
figDir = fullfile(root, 'Results', 'Two_Way_SUMO_RESCO', 'figures');
names = {'power_path_dc_vs_ac', 'sitra_twoway_plans_ab', 'sitra_twoway_matlab_delay', 'sitra_twoway_simscape'};
for k = 1:numel(names)
    fp = fullfile(figDir, [names{k} '.fig']);
    if ~exist(fp, 'file'), continue; end
    f = openfig(fp, 'invisible');
    try theme(f, 'light'); catch, end
    set(f, 'Color', 'w');
    axs = findall(f, 'Type', 'axes');
    for a = axs(:).'
        set(a, 'Color', 'w', 'XColor', [0.15 0.15 0.15], 'YColor', [0.15 0.15 0.15], 'GridColor', [0.80 0.80 0.80]);
        t = get(a, 'Title'); if ~isempty(t), set(t, 'Color', [0.1 0.1 0.1]); end
        xl = get(a, 'XLabel'); if ~isempty(xl), set(xl, 'Color', [0.1 0.1 0.1]); end
        yl = get(a, 'YLabel'); if ~isempty(yl), set(yl, 'Color', [0.1 0.1 0.1]); end
        txs = findall(a, 'Type', 'text');
        for tx = txs(:).'
            if ~strcmpi(get(tx, 'String'), '18 V UV trip')
                set(tx, 'Color', [0.1 0.1 0.1]);
            end
        end
    end
    legs = findall(f, 'Type', 'legend');
    for lg = legs(:).'
        set(lg, 'Color', 'w', 'TextColor', [0.1 0.1 0.1], 'EdgeColor', [0.75 0.75 0.75]);
    end
    exportgraphics(f, fullfile(figDir, [names{k} '.png']), 'Resolution', 300, 'BackgroundColor', 'white');
    close(f);
    fprintf('Re-exported light PNG: %s.png\n', names{k});
end
end
