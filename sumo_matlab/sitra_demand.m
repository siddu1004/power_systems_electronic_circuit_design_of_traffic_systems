function D = sitra_demand(level, shift)
%SITRA_DEMAND  ASSUMED demand of the two-way junction, read from sitra_two_way_demand.csv [veh/h at level 1].
%   level multiplies all flows. shift > 0 moves that share of the straight traffic to the turns (< 0: the other way).
if nargin < 2, shift = 0; end
f = fopen(fullfile(fileparts(mfilename('fullpath')), 'sitra_two_way_demand.csv')); fgetl(f); C = textscan(f, '%s %s %f %s %s', 'Delimiter', ','); fclose(f);
D = struct('arm', C{1}, 'movement', C{2}, 'veh_per_hour', num2cell(C{3}*level));
for i = 1:3:numel(D)                      % rows L, T, R of one arm
    q = [D(i:i+2).veh_per_hour]; d = shift*(q(1) + q(3)); r = q([1 3])/(q(1) + q(3));
    D(i).veh_per_hour = q(1) + d*r(1); D(i+1).veh_per_hour = q(2) - d; D(i+2).veh_per_hour = q(3) + d*r(2);
end
end
