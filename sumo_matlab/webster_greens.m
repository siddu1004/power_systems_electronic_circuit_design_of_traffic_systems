function g = webster_greens(D, plan)
%WEBSTER_GREENS  Fixed greens [s] from Webster's cycle, C = (1.5 L + 5)/(1 - Y), 40..150 s, with 1800 veh/h per lane (assumed).
%   Straight and left share the lanes left of the right-turn lane. 5 s are lost per phase (3 s amber, 2 s all red).
q = @(a, m) D(strcmp({D.arm}, a) & strcmp({D.movement}, m)).veh_per_hour; k = struct('SW', 2, 'NE', 2, 'N', 1, 'S', 1);
tl = @(a) (q(a,'T') + q(a,'L'))/k.(a)/1800; r = @(a) q(a,'R')/1800;
if plan == 'A', y = cellfun(@(a) max(tl(a), r(a)), {'SW','NE','N','S'}); else, y = [max(tl('SW'), tl('NE')) max(r('SW'), r('NE')) max(tl('N'), tl('S')) max(r('N'), r('S'))]; end
L = 20; C = min(max((1.5*L + 5)/max(1 - sum(y), .05), 40), 150); g = max(round((C - L)*y/sum(y)), 7);
end
