"""Clean redraw of the two layers of SITRA_S5_Physical.slx (same parts and connections as build_SITRA_S5_Physical.m).
Long signal wires are replaced by named tags. Run: python3 tools/make_schematics.py"""
import os, sys
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch, Polygon, Rectangle
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); BL, BK, TG = "#2a5fb8", "#1b1b1b", "#c4501f"
plt.rcParams.update({"font.family": "Inter", "font.size": 7.6, "text.color": BK, "savefig.dpi": 320, "mathtext.fontset": "custom", "mathtext.rm": "Inter", "mathtext.it": "Inter"}); LW = 1.15


class S:
    def __init__(s, x0, x1, y0, y1, w=6.7):
        s.f = plt.figure(figsize=(w, w * (y1 - y0) / (x1 - x0))); s.a = s.f.add_axes([0, 0, 1, 1]); s.a.set_xlim(x0, x1); s.a.set_ylim(y0, y1); s.a.axis("off"); s.a.set_aspect("equal")
    def t(s, x, y, q, z=7.6, ha="center", **k): s.a.text(x, y, q, fontsize=z, ha=ha, va="center", linespacing=1.15, zorder=9, **k)
    def w(s, *p, c=BL, arrow=False, dots=()):
        x, y = zip(*p); s.a.plot(x, y, color=c, lw=LW, solid_joinstyle="round", solid_capstyle="round", zorder=2)
        if arrow: s.a.annotate("", p[-1], ((p[-2][0] * .02 + p[-1][0] * .98 if p[-2][0] == p[-1][0] else p[-1][0] - .3 * np.sign(p[-1][0] - p[-2][0])), (p[-1][1] if p[-2][0] != p[-1][0] else p[-1][1] - .3 * np.sign(p[-1][1] - p[-2][1]))), arrowprops=dict(arrowstyle="-|>,head_width=.3,head_length=.6", color=c, lw=0, shrinkA=0, shrinkB=0), zorder=3)
    def dot(s, *p, c=BL): [s.a.add_patch(Circle(q, .085, color=c, zorder=5)) for q in p]
    def tag(s, x, y, q, side="R", w=1.7):
        k = .22; x1 = x + w if side == "R" else x - w; g = np.sign(x1 - x); s.a.add_patch(Polygon([(x, y), (x + g * k, y + .3), (x1, y + .3), (x1, y - .3), (x + g * k, y - .3)], fc="#fdebe3", ec=TG, lw=.9, zorder=4)); s.t((x + x1) / 2 + g * k / 3, y - .01, q)
    def blk(s, x, y, q, w=1.9, h=1.0): s.a.add_patch(Rectangle((x - w / 2, y - h / 2), w, h, fc="white", ec=BK, lw=1, zorder=4)); s.t(x, y, q)
    def gnd(s, x, y): s.w((x, y), (x, y - .25)); [s.w((x - r, y - .25 - d), (x + r, y - .25 - d)) for r, d in ((.32, 0), (.2, .13), (.08, .26))]
    def leads(s, p, q, r):
        p, q = np.array(p, float), np.array(q, float); u = (q - p) / np.linalg.norm(q - p); m = (p + q) / 2; s.w(p, m - u * r); s.w(m + u * r, q); return m, u, np.array([-u[1], u[0]])
    def cur(s, p, q, r=.52):
        """controlled current source, arrow from p to q"""
        m, u, n = s.leads(p, q, r); s.a.add_patch(Polygon([m + u * r, m + n * r, m - u * r, m - n * r], fc="white", ec=BL, lw=LW, zorder=3)); s.a.annotate("", m + u * r * .62, m - u * r * .6, arrowprops=dict(arrowstyle="-|>,head_width=.14,head_length=.26", color=BL, lw=LW, shrinkA=0, shrinkB=0), zorder=4)
    def rnd(s, p, q, t, r=.45): m, u, n = s.leads(p, q, r); s.a.add_patch(Circle(m, r, fc="white", ec=BL, lw=LW, zorder=3)); s.t(*m, t, 8, color=BL); return m
    def cap(s, p, q, r=.42): m, u, n = s.leads(p, q, .1); [s.a.plot(*zip(m + k * u * .1 - n * r, m + k * u * .1 + n * r), color=BL, lw=2, zorder=3) for k in (-1, 1)]
    def res(s, p, q, r=.5): m, u, n = s.leads(p, q, r); v = [m - u * r] + [m + u * r * (-1 + (2 * i + 1) / 6) + n * .2 * (-1) ** i for i in range(6)] + [m + u * r]; s.w(*[tuple(z) for z in v])
    def ind(s, p, q, r=.6, k=4, side=1):
        m, u, n = s.leads(p, q, r); th = np.linspace(np.pi, 0, 20); s.w(*[tuple(m + u * (-r + (2 * i + 1) * r / k + r / k * np.cos(a)) + side * n * r / k * 1.15 * np.sin(a)) for i in range(k) for a in th])
    def dio(s, p, q, r=.26): m, u, n = s.leads(p, q, r); s.a.add_patch(Polygon([m - u * r + n * r, m - u * r - n * r, m + u * r], fc=BL, ec=BL, zorder=3)); s.w(m + u * r - n * r, m + u * r + n * r)
    def fet(s, x, y0, y1, gate=None):
        """N-MOSFET, vertical, drain on top; gate on the left"""
        m = (y0 + y1) / 2; s.w((x, y1), (x, m + .3), (x - .35, m + .3)); s.w((x, y0), (x, m - .3), (x - .35, m - .3)); [s.a.plot([x - .35] * 2, [m + d - .11, m + d + .11], color=BL, lw=2, zorder=3) for d in (.3, 0, -.3)]
        s.w((x - .35, m), (x, m), (x, m - .3)); s.a.add_patch(Polygon([(x - .32, m), (x - .12, m + .1), (x - .12, m - .1)], color=BL, zorder=4)); s.a.plot([x - .52] * 2, [m - .36, m + .36], color=BL, lw=1.6, zorder=3); s.w((x - .52, m - .3), (x - .8, m - .3)); return x - .8, m - .3
    def fet_h(s, x0, x1, y):
        """N-MOSFET in a horizontal wire, gate on top"""
        m = (x0 + x1) / 2; s.w((x0, y), (m - .3, y), (m - .3, y + .35)); s.w((x1, y), (m + .3, y), (m + .3, y + .35)); [s.a.plot([m + d - .11, m + d + .11], [y + .35] * 2, color=BL, lw=2, zorder=3) for d in (.3, 0, -.3)]
        s.w((m, y + .35), (m, y), (m + .3, y)); s.a.add_patch(Polygon([(m, y + .32), (m - .1, y + .12), (m + .1, y + .12)], color=BL, zorder=4)); s.a.plot([m - .36, m + .36], [y + .52] * 2, color=BL, lw=1.6, zorder=3); return m, y + .52
    def save(s, n): s.f.savefig(f"{H}/figures/{n}.png"); plt.close(s.f)


def traffic():
    s = S(-.25, 19.0, -5.9, 9.75)
    for i, y in enumerate((8.6, 5.9, 3.2)):
        lo = y - 1.8; m = y - .9; k = i + 1; s.cur((1.7, lo), (1.7, y)); s.cap((3.7, y), (3.7, lo)); s.rnd((5.9, y), (5.9, lo), "V"); s.w((1.7, y), (7.6, y)); s.w((1.7, lo), (5.9, lo)); s.gnd(3.7, lo); s.dot((3.7, y), (3.7, lo), (5.9, y))
        s.w((1.18, m), (.95, m), c=TG); s.tag(.95, m, f"$a_{k}$", "L", .95); s.t(1.7, y + .32, f"I_arrival_B{k}", 7); s.t(4.3, m, f"C_B{k}\n1 F", 7, ha="left"); s.w((6.35, m), (6.6, m), c=TG); s.tag(6.6, m, f"$v_{k}$", "R", .95)
        s.cur((8.2, y), (9.8, y)); s.w((7.6, y), (8.2, y)); s.w((9.8, y), (11.2, y)); s.t(9.0, y + .82, f"I_depart_B{k}_to_B4", 7); s.w((9.0, y - .52), (9.0, y - .95), (9.3, y - .95), c=TG); s.tag(9.3, y - .95, f"$d_{k}$", "R", .95)
    y, lo = 5.9, 4.1; s.w((11.2, 8.6), (11.2, 3.2)); s.w((11.2, y), (17.0, y)); s.cap((12.4, y), (12.4, lo)); s.rnd((14.6, y), (14.6, lo), "V"); s.cur((17.0, y), (17.0, lo)); s.w((12.4, lo), (17.0, lo)); s.gnd(14.6, lo); s.dot((11.2, y), (12.4, y), (14.6, y), (14.6, lo))
    s.t(13.0, 5.0, "C_B4\n1 F", 7, ha="left"); s.w((15.05, 5), (15.2, 5), c=TG); s.tag(15.2, 5, "$v_4$", "R", .95); s.w((17.52, 5), (17.7, 5), c=TG); s.tag(17.7, 5, "$d_4$", "R", .95); s.t(17.0, y + .32, "I_exit_Goldwins", 7); s.t(12.9, y + .32, "B4 node", 7)
    s.a.add_patch(FancyBboxPatch((12.5, 7.35), 5.9, 1.75, boxstyle="round,pad=0,rounding_size=.15", fc="#eef4fc", ec="none")); s.t(15.45, 8.22, "1 vehicle = 1 coulomb\n1 vehicle per second = 1 ampere\n1 volt on 1 farad = 1 vehicle", 7.6)
    s.t(-.1, .25, "Departure law, sampled every second", 8, ha="left", fontweight="semibold"); y = -1.0; B = [(3.0, "Sample\nand hold"), (5.7, "Divide\nby Δt"), (8.4, "Minimum"), (11.1, "Not below\nzero"), (13.8, "Multiply\nby green")]
    s.tag(1.3, y, "$v_1$ to $v_4$", "L", 1.5); s.w((1.3, y), (2.05, y), c=BK, arrow=True); [s.blk(x, y, q) for x, q in B]; [s.w((a + .95, y), (b - .95, y), c=BK, arrow=True) for (a, _), (b, _) in zip(B, B[1:])]; s.w((14.75, y), (15.6, y), c=BK, arrow=True); s.tag(15.6, y, "$d_1$ to $d_4$", "R", 1.7)
    s.tag(7.6, -2.6, "Capacity", "L", 1.7); s.w((7.6, -2.6), (8.4, -2.6), (8.4, -1.5), c=BK, arrow=True); g = -4.1; s.tag(1.3, g, "Gates", "L", 1.5); s.w((1.3, g), (2.3, g), c=BK, arrow=True); s.blk(3.25, g, "Count\nthe greens"); s.w((4.2, g), (5.1, g), c=BK, arrow=True); s.blk(6.05, g, "At most 1?")
    s.w((7.0, g), (8.1, g), c=BK, arrow=True); s.blk(9.05, g, "Interlock"); s.w((1.75, g), (1.75, g - 1.3), (9.05, g - 1.3), (9.05, g - .5), c=BK, arrow=True); s.dot((1.75, g), c=BK); s.w((10.0, g), (13.8, g), (13.8, -1.5), c=BK, arrow=True); s.t(11.9, g + .3, "one green at most", 7); s.save("schematic_traffic")


def power():
    s = S(-.9, 22.6, -5.3, 8.3, 6.9); P, M = 6.6, 1.2; m1, m2 = 5.2, 2.5; md = (P + M) / 2
    s.rnd((0, m2), (0, m1), ""); th = np.linspace(-np.pi, np.pi, 40); s.a.plot(.25 * th / np.pi, (m1 + m2) / 2 + .16 * np.sin(th), color=BL, lw=LW, zorder=5); s.w((0, m1), (1.2, m1)); s.w((0, m2), (1.2, m2)); s.ind((1.2, m1), (1.2, m2), .9, 4, 1); s.ind((2.0, m1), (2.0, m2), .9, 4, -1); s.w((1.54, 4.8), (1.54, 2.9)); s.w((1.66, 4.8), (1.66, 2.9))
    s.t(.15, m2 - .55, "AC mains\n230 V, 50 Hz", 7); s.t(1.35, m1 + .75, "Transformer to 36 V", 7); s.w((2.0, m1), (2.5, m1)); s.res((2.5, m1), (3.7, m1), .42); s.ind((3.7, m1), (4.9, m1), .45, 3); s.t(3.1, m1 - .45, "R_leak", 6.8); s.t(4.35, m1 - .45, "L_leak", 6.8)
    a, b = 5.5, 7.0; s.w((4.9, m1), (a, m1)); s.dio((a, m1), (a, P)); s.dio((b, m2), (b, P)) if False else (s.w((b, m2), (b, m1)), s.dio((b, m1), (b, P))); s.w((a, m1), (a, m2 + .2)); t = np.linspace(np.pi / 2, -np.pi / 2, 20); s.w(*[(a + .2 * np.cos(q), m2 + .2 * np.sin(q)) for q in t]); s.w((a, m2 - .2), (a, m2 - .25)); s.dio((a, M), (a, m2 - .2)); s.dio((b, M), (b, m2)); s.w((2.0, m2), (b, m2)); s.dot((a, m1), (b, m2), (b, P), (b, M))
    [s.t(x + .4, y, q, 7, ha="left") for x, y, q in ((a, 5.9, "D1"), (b, 5.9, "D2"), (a, 1.8, "D3"), (b, 1.8, "D4"))]
    s.w((a, P), (10.9, P)); s.w((a, M), (21.7, M)); s.res((8.5, P), (8.5, 5.0), .42); s.w((8.5, 5.0), (8.5, 4.4)); s.cap((8.5, 4.4), (8.5, 3.0)); s.w((8.5, 3.0), (8.5, M)); s.t(8.8, 5.8, "ESR 50 mΩ", 6.8, ha="left"); s.t(9.05, 3.7, "C_DC_link\n2.2 mF", 6.8, ha="left"); s.res((10.6, 5.0), (10.6, 3.0), .5) if False else None
    s.t(9.1, P + .4, "DC link, about 47 V", 7.4, fontweight="semibold"); gx, gy = s.fet_h(10.9, 12.3, P); s.w((gx, gy + .85), (gx, gy), c=TG); s.tag(gx - .0, gy + .85, "PWM", "R", 1.35); s.t(gx, P - .38, "Q_buck", 7); s.w((12.3, P), (13.4, P)); s.dio((12.8, M), (12.8, P)); s.t(12.5, 3.2, "D_free-\nwheel", 6.8, ha="right"); s.ind((13.4, P), (14.8, P), .55, 4); s.t(14.1, P + .5, "L_buck 2 mH", 7); s.w((14.8, P), (21.7, P))
    s.cap((15.0, P), (15.0, M)); s.t(14.5, 3.2, "C_bus\n3.3 mF", 6.8, ha="right"); s.res((16.0, P), (16.0, 4.4), .45); s.cap((16.0, 4.4), (16.0, M)); s.t(16.3, 5.5, "1 Ω", 6.8, ha="left"); s.t(16.5, 2.8, "4.7\nmF", 6.8, ha="left"); s.t(17.6, P + .4, "24 V signal bus", 7.4, fontweight="semibold"); s.dot((8.5, P), (8.5, M), (12.8, P), (12.8, M), (15, P), (15, M), (16, P), (16, M)); s.gnd(10.4, M); s.dot((10.4, M))
    for i, x in enumerate((18.5, 20.1, 21.7)):
        gx, gy = s.fet(x, 4.9, P); s.rnd((x, 4.9), (x, 3.5), "A", .36); s.res((x, 3.5), (x, M), .5); s.t(x + .12, 5.4, f"B{i + 1}", 7, ha="left"); s.dot(*([(x, P), (x, M)] if i < 2 else [])); s.t(x - .3, 2.35, "24 Ω", 6.8, ha="right"); s.w((gx, gy), (gx - .02, gy), c=TG)
    s.t(20.1, M - .4, "Signal heads, 1 A each", 7); y = -1.2; s.t(-.75, y + 1.0, "24 V control", 8, ha="left", fontweight="semibold"); s.tag(1.0, y, "V bus", "L", 1.7); B = [(3.0, "Error\nto 24 V", 2.2), (6.0, "PI", 1.8), (9.6, "Add 24 V ÷\nV DC link", 2.9), (13.1, "Limit\nthe duty", 2.2), (16.5, "10 kHz\ncompare", 2.3)]
    def chain(B, y, x0, end, q, w): [s.blk(x, y, l, k, 1.15) for x, l, k in B]; e = [(x0, B[0][0] - B[0][2] / 2)] + [(p[0] + p[2] / 2, r[0] - r[2] / 2) for p, r in zip(B, B[1:])] + [(B[-1][0] + B[-1][2] / 2, end)]; [s.w((p, y), (r, y), c=BK, arrow=True) for p, r in e]; s.tag(end, y, q, "R", w)
    chain(B, y, 1.0, 18.7, "PWM", 1.6); y = -3.9; s.t(-.75, y + 1.0, "Gate protection", 8, ha="left", fontweight="semibold"); s.tag(1.0, y, "Gates", "L", 1.7); chain([(3.4, "One green\nat most", 2.6), (7.3, "Over-current\nlatch, 2 A", 3.0), (11.5, "Under-voltage\ntrip, 18 V", 3.2), (15.6, "Gate drive\n10 V", 2.6)], y, 1.0, 18.0, "B1, B2, B3", 2.6); s.save("schematic_power")


traffic(); power(); print("schematics done")
