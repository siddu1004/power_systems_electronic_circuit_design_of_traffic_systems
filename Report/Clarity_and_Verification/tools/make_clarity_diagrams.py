"""Generates the 4 editable .drawio files AND crisp 300-dpi PNG exports in
Report/Clarity_and_Verification/drawio/ for Stage 8:
  1. ictm_tetris_full.drawio / .png
  2. two_way_phase_logic.drawio / .png
  3. matlab_sumo_loop.drawio / .png
  4. power_path_dc.drawio / .png

Standard flowchart shapes:
  - rounded pill: Start / End
  - parallelogram: Input / Output
  - rectangle: Process
  - diamond: Decision (BOTH exits labelled Yes / No)
Zero crossing arrows, zero overlapping text.
"""
import os
from xml.sax.saxutils import quoteattr
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Polygon, Rectangle, FancyArrowPatch

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "drawio")
os.makedirs(OUT, exist_ok=True)

PAL = {
    "term": ("#1b1b1b", "#1b1b1b", "#ffffff"),
    "io":   ("#e4eefb", "#2a78d6", "#1b1b1b"),
    "proc": ("#ffffff", "#4a4f57", "#1b1b1b"),
    "key":  ("#fdebe3", "#eb6834", "#1b1b1b"),
    "dec":  ("#fff7e0", "#c99400", "#1b1b1b"),
    "safe": ("#e9f5ec", "#2f855a", "#1b1b1b"),
}

MX_STYLE = {
    "term": "rounded=1;arcSize=50;fillColor=#1b1b1b;strokeColor=#1b1b1b;fontColor=#ffffff;",
    "io":   "shape=parallelogram;fixedSize=1;size=14;fillColor=#e4eefb;strokeColor=#2a78d6;fontColor=#1b1b1b;",
    "proc": "fillColor=#ffffff;strokeColor=#4a4f57;fontColor=#1b1b1b;",
    "key":  "fillColor=#fdebe3;strokeColor=#eb6834;fontColor=#1b1b1b;",
    "dec":  "rhombus;shape=rhombus;perimeter=rhombusPerimeter;fillColor=#fff7e0;strokeColor=#c99400;fontColor=#1b1b1b;",
    "safe": "fillColor=#e9f5ec;strokeColor=#2f855a;fontColor=#1b1b1b;",
}


class Chart:
    def __init__(self, name, w, h, figsize):
        self.name = name
        self.w = w
        self.h = h
        self.figsize = figsize
        self.nodes = {}
        self.edges = []

    def add(self, nid, kind, cx, cy, w, h, text, fs=6.1, bold=False):
        self.nodes[nid] = dict(kind=kind, cx=cx, cy=cy, w=w, h=h, text=text, fs=fs, bold=bold)

    def link(self, pts, label="", lx=None, ly=None, col="#3f4752", ls="-", src=None, dst=None):
        self.edges.append(dict(pts=pts, label=label, lx=lx, ly=ly, col=col, ls=ls, src=src, dst=dst))

    def save(self):
        # 1. Editable .drawio XML (y-axis inverted to top-down for draw.io)
        cells = []
        scale = 100.0
        for nid, n in self.nodes.items():
            x = (n["cx"] - n["w"] / 2) * scale
            y = (self.h - (n["cy"] + n["h"] / 2)) * scale
            nw, nh = n["w"] * scale, n["h"] * scale
            val = n["text"].replace("\n", "<br>")
            if n["bold"]:
                val = f"<b>{val}</b>"
            st = MX_STYLE[n["kind"]] + "whiteSpace=wrap;html=1;strokeWidth=1.3;fontFamily=Arial;fontSize=11;"
            cells.append(
                f'<mxCell id="{nid}" value={quoteattr(val)} style="{st}" vertex="1" parent="1">'
                f'<mxGeometry x="{x:.1f}" y="{y:.1f}" width="{nw:.1f}" height="{nh:.1f}" as="geometry"/></mxCell>'
            )
        for i, e in enumerate(self.edges):
            pts = e["pts"]
            x1, y1 = pts[0][0] * scale, (self.h - pts[0][1]) * scale
            x2, y2 = pts[-1][0] * scale, (self.h - pts[-1][1]) * scale
            mid = "".join(f'<mxPoint x="{p[0]*scale:.1f}" y="{(self.h-p[1])*scale:.1f}"/>' for p in pts[1:-1])
            dash = "dashed=1;" if e["ls"] != "-" else ""
            st = f"edgeStyle=none;rounded=1;html=1;{dash}endArrow=block;endFill=1;endSize=5;strokeColor={e['col']};strokeWidth=1.2;labelBackgroundColor=#ffffff;fontFamily=Arial;fontSize=10;fontStyle=1;"
            src_a = f' source="{e["src"]}"' if e["src"] else ""
            dst_a = f' target="{e["dst"]}"' if e["dst"] else ""
            cells.append(
                f'<mxCell id="e{i}" value={quoteattr(e["label"])} style="{st}" edge="1" parent="1"{src_a}{dst_a}>'
                f'<mxGeometry relative="1" as="geometry">'
                f'<mxPoint x="{x1:.1f}" y="{y1:.1f}" as="sourcePoint"/>'
                f'<mxPoint x="{x2:.1f}" y="{y2:.1f}" as="targetPoint"/>'
                f'<Array as="points">{mid}</Array></mxGeometry></mxCell>'
            )
        xml = (
            f'<mxfile host="app.diagrams.net"><diagram id="p1" name="{self.name}">'
            f'<mxGraphModel dx="1000" dy="1000" grid="1" gridSize="10" page="1" '
            f'pageWidth="{int(self.w*scale)}" pageHeight="{int(self.h*scale)}" math="0" shadow="0">'
            f'<root><mxCell id="0"/><mxCell id="1" parent="0"/>{"".join(cells)}</root>'
            f'</mxGraphModel></diagram></mxfile>'
        )
        with open(os.path.join(OUT, f"{self.name}.drawio"), "w", encoding="utf-8") as f:
            f.write(xml)

        # 2. High-DPI PNG export
        plt.rcParams.update({"font.family": "Arial", "savefig.dpi": 300})
        fig, ax = plt.subplots(figsize=self.figsize)
        fig.patch.set_facecolor("white")
        ax.set_facecolor("white")
        ax.set_xlim(0, self.w)
        ax.set_ylim(0, self.h)
        ax.axis("off")

        for n in self.nodes.values():
            fc, ec, tc = PAL[n["kind"]]
            cx, cy, w, h = n["cx"], n["cy"], n["w"], n["h"]
            if n["kind"] == "term":
                ax.add_patch(FancyBboxPatch((cx - w/2, cy - h/2), w, h,
                             boxstyle=f"round,pad=0,rounding_size={h*0.48}",
                             fc=fc, ec=ec, lw=1.2, zorder=3))
            elif n["kind"] == "io":
                sl = min(0.16, h * 0.28)
                pts = [(cx - w/2 + sl, cy + h/2), (cx + w/2, cy + h/2),
                       (cx + w/2 - sl, cy - h/2), (cx - w/2, cy - h/2)]
                ax.add_patch(Polygon(pts, closed=True, fc=fc, ec=ec, lw=1.1, zorder=3))
            elif n["kind"] == "dec":
                pts = [(cx, cy + h/2), (cx + w/2, cy), (cx, cy - h/2), (cx - w/2, cy)]
                ax.add_patch(Polygon(pts, closed=True, fc=fc, ec=ec, lw=1.1, zorder=3))
            else:
                ax.add_patch(FancyBboxPatch((cx - w/2, cy - h/2), w, h,
                             boxstyle="round,pad=0,rounding_size=0.06",
                             fc=fc, ec=ec, lw=1.15 if n["kind"] in ("key", "safe") else 1.05, zorder=3))
            ax.text(cx, cy, n["text"], ha="center", va="center", fontsize=n["fs"],
                    fontweight="bold" if n["bold"] else "normal",
                    color=tc, linespacing=1.18, zorder=4)

        for e in self.edges:
            pts = e["pts"]
            if len(pts) > 2:
                xs, ys = zip(*pts[:-1])
                ax.plot(xs, ys, color=e["col"], lw=1.0, ls=e["ls"], solid_joinstyle="round", zorder=2)
            ax.add_patch(FancyArrowPatch(
                pts[-2], pts[-1],
                arrowstyle="-|>,head_length=3.8,head_width=2.1",
                color=e["col"], lw=1.0, ls=e["ls"], mutation_scale=1.0,
                shrinkA=0, shrinkB=0, zorder=2.5,
            ))
            if e["label"]:
                lx = e["lx"] if e["lx"] is not None else (pts[0][0] + pts[-1][0]) / 2
                ly = e["ly"] if e["ly"] is not None else (pts[0][1] + pts[-1][1]) / 2
                ax.text(lx, ly, e["label"], ha="center", va="center", fontsize=5.3,
                        fontweight="bold", color="#222a33",
                        bbox=dict(boxstyle="square,pad=0.09", fc="white", ec="none", alpha=0.95),
                        zorder=5)

        out_png = os.path.join(OUT, f"{self.name}.png")
        fig.savefig(out_png, bbox_inches="tight", pad_inches=0.08, facecolor="white")
        plt.close(fig)
        print("saved", out_png)


def make_ictm_full():
    c = Chart("ictm_tetris_full", 12.2, 9.6, (8.6, 6.8))
    # Column 1: Sensing & learning (x = 1.75)
    x1 = 1.75
    c.add("start", "term", x1, 9.10, 1.4, 0.42, "Start (t = 0)", 6.4, True)
    c.add("io_in", "io",   x1, 8.32, 2.75, 0.62, "Read camera z, detector arr,\nexit queue z_exit (every 1 s)", 5.8)
    c.add("pred",  "proc", x1, 7.42, 2.65, 0.60, "KCL predict: x_pred = x + arr - s·dt\nUpdate Holt trend & rhythm profile", 5.5)
    c.add("frz",   "dec",  x1, 6.26, 2.55, 1.00, "Camera frozen >= 8 s\nwhile traffic moves?", 5.5)
    c.add("dead",  "proc", 0.90, 5.10, 1.40, 0.56, "Use prediction x_pred\nonly (dead=true)", 5.1)
    c.add("kal",   "proc", 2.60, 5.10, 1.55, 0.56, "Fuse camera (adaptR:\nK in [0.15, 0.60])", 5.1)
    c.add("learn", "key",  x1, 4.10, 2.70, 0.64, "Learn discharge s (EWMA 0.05)\n& clear-weather sRef; sExit (0.02)", 5.4)
    c.add("exit",  "key",  x1, 3.10, 2.70, 0.80, "Exit relay (0.80 latch / 0.60 off)\nPred: f+60·df/dt ≥ 0.80 | Area: 0.85\nMetering (>0.30) | Em. rot. (0.45/0.35)", 5.25)
    c.add("spec",  "proc", x1, 2.08, 2.65, 0.64, "Special mode (300 s, check /10 s):\nacc≥0.25, dead, dark, τ≥1.12×\n→ back-pressure mp = 0.25", 5.3)
    c.add("score", "key",  x1, 1.02, 2.70, 0.72, "Score = (Vn + 0.02·age·Vn)\n× (1-pex)·(1-f²)·meter·s\nPhase score = Σ green movs", 5.4)

    # Column 2: Safety, fault, police & phase machine (x = 5.75)
    x2 = 5.75
    c.add("tap",   "dec",  x2, 8.85, 2.45, 0.92, "Green & no flow\n≥ 3 s (tap current)?", 5.6)
    c.add("dark",  "proc", 8.55, 8.85, 2.25, 0.58, "Flag dark/blocked lamp\n(if f < 0.80); end green", 5.4)
    c.add("pol",   "dec",  x2, 7.62, 2.45, 0.92, "Police active\n(jam≥70% 120 s / alert)?", 5.4)
    c.add("polc",  "proc", 8.55, 7.62, 2.25, 0.58, "Officer serves longest\nqueue (10–60 s); 300 s calm", 5.3)
    c.add("yel",   "dec",  x2, 6.40, 2.40, 0.88, "In yellow (3 s)\nor all-red (2 s)?", 5.6)
    c.add("yelb",  "proc", 8.55, 6.40, 2.25, 0.56, "Hold transition; start\nnext phase when done", 5.4)
    c.add("gmin",  "dec",  x2, 5.20, 2.40, 0.88, "Elapsed < gmin\n(10 s; 35 s if sat.)?", 5.5)
    c.add("hold",  "proc", 8.55, 5.20, 2.25, 0.52, "Keep current green", 5.5)
    c.add("emr",   "dec",  x2, 4.00, 2.40, 0.88, "Emergency rotation\n(acc ≥ 0.45 / < 0.35)?", 5.4)
    c.add("emrb",  "proc", 8.55, 4.00, 2.25, 0.56, "If V<0.5 or el≥50 s:\nrotate to next phase", 5.4)
    c.add("gmax",  "dec",  x2, 2.80, 2.55, 0.90, "el ≥ 50 s AND\nextension Tc≤75-el?", 5.4)
    c.add("extb",  "proc", 8.55, 2.80, 2.25, 0.58, "Extend green up to 75 s\n(if others wait ≤ 90 s)", 5.3)
    c.add("endc",  "dec",  x2, 1.56, 2.60, 0.96, "End: empty & ~platoon,\nblocked≥3 s, late>120 s,\nor noFlow≥3 s?", 5.2)
    c.add("pick",  "key",  x2, 0.48, 2.75, 0.66, "Select next phase:\n1) late > 120 s  2) starving > 150 s\n3) argmax phase score", 5.3, True)

    # Column 3 bottom: Interlock & output (x = 10.75)
    x3 = 10.75
    c.add("ilk",   "safe", x3, 2.00, 2.20, 0.72, "Conflict interlock\ng·C·gᵀ == 0\n(force all-red if != 0)", 5.35, True)
    c.add("io_out","io",   x3, 0.95, 2.20, 0.62, "Output phase & gates\n(3 s yellow [+2 s red])", 5.4)
    c.add("done",  "dec",  x3, 4.20, 1.90, 0.86, "Simulation\nfinished?", 5.5)
    c.add("end",   "term", x3, 5.40, 1.30, 0.42, "End", 6.4, True)

    # Column 1 links
    c.link([(x1, 8.89), (x1, 8.63)])
    c.link([(x1, 8.01), (x1, 7.72)])
    c.link([(x1, 7.12), (x1, 6.76)])
    c.link([(0.90, 6.26), (0.90, 5.38)], "Yes", 0.90, 5.88)
    c.link([(2.60, 6.26), (2.60, 5.38)], "No", 2.60, 5.88)
    c.link([(0.90, 4.82), (0.90, 4.54), (1.75, 4.54), (1.75, 4.42)])
    c.link([(2.60, 4.82), (2.60, 4.54), (1.75, 4.54)])
    c.link([(x1, 3.78), (x1, 3.50)])
    c.link([(x1, 2.70), (x1, 2.40)])
    c.link([(x1, 1.76), (x1, 1.38)])
    # Bridge col 1 bottom -> col 2 top
    c.link([(3.10, 1.02), (3.68, 1.02), (3.68, 9.42), (x2, 9.42), (x2, 9.31)])

    # Column 2 vertical "No" chain
    c.link([(x2, 8.39), (x2, 8.08)], "No", x2 + 0.24, 8.24)
    c.link([(x2, 7.16), (x2, 6.84)], "No", x2 + 0.24, 7.00)
    c.link([(x2, 5.96), (x2, 5.64)], "No", x2 + 0.24, 5.80)
    c.link([(x2, 4.76), (x2, 4.44)], "No", x2 + 0.24, 4.60)
    c.link([(x2, 3.56), (x2, 3.25)], "No", x2 + 0.24, 3.40)
    c.link([(x2, 2.35), (x2, 2.04)], "No", x2 + 0.24, 2.20)
    c.link([(x2, 1.08), (x2, 0.81)], "Yes", x2 + 0.26, 0.94)

    # Column 2 horizontal "Yes" branches
    c.link([(6.975, 8.85), (7.425, 8.85)], "Yes", 7.20, 8.99)
    c.link([(6.975, 7.62), (7.425, 7.62)], "Yes", 7.20, 7.76)
    c.link([(6.950, 6.40), (7.425, 6.40)], "Yes", 7.18, 6.54)
    c.link([(6.950, 5.20), (7.425, 5.20)], "Yes", 7.18, 5.34)
    c.link([(6.950, 4.00), (7.425, 4.00)], "Yes", 7.18, 4.14)
    c.link([(7.025, 2.80), (7.425, 2.80)], "Yes", 7.22, 2.94)

    # Collect right-side action boxes neatly down one outer bus into interlock
    for yc in (8.85, 7.62, 6.40, 5.20, 4.00, 2.80):
        c.link([(9.675, yc), (9.92, yc), (9.92, 2.36), (10.75, 2.36)])
    # Also "No" on endc -> keep green -> interlock
    c.link([(7.05, 1.56), (9.92, 1.56), (9.92, 2.00), (9.65, 2.00)] if False else [(7.05, 1.56), (9.45, 1.56), (9.45, 2.00), (9.65, 2.00)], "No (keep)", 8.20, 1.43)
    # Pick -> interlock
    c.link([(7.125, 0.48), (10.75, 0.48), (10.75, 0.64)], "switch", 8.95, 0.35)
    c.link([(x3, 1.64), (x3, 1.26)])
    # Output -> Done -> End / loop back
    c.link([(11.85, 0.95), (12.02, 0.95), (12.02, 4.20), (11.70, 4.20)])
    c.link([(x3, 4.63), (x3, 5.19)], "Yes", x3 + 0.25, 4.91)
    c.link([(x3, 3.77), (x3, 9.52), (0.18, 9.52), (0.18, 8.32), (0.375, 8.32)], "No (next s)", 6.4, 9.52)

    c.save()


def make_two_way_phase_logic():
    c = Chart("two_way_phase_logic", 10.6, 5.4, (7.8, 4.0))
    c.add("st", "term", 1.1, 4.65, 1.35, 0.42, "Start step t", 6.2, True)
    c.add("in", "io", 3.35, 4.65, 2.45, 0.68, "12 movement queues q[1..12]\n4 exit queues qE[1..4], arr[1..12]", 5.6)
    c.add("sc", "key", 6.45, 4.65, 2.65, 0.68, "Score each movement m = 1..12\nusing its own exit e = exitOf(m)", 5.6)
    c.add("pl", "dec", 9.25, 4.65, 2.05, 0.96, "Plan A or\nPlan B?", 5.8)

    c.add("pA", "proc", 7.80, 3.25, 2.55, 0.72, "Plan A (split arm):\nP1=SW, P2=NE, P3=N, P4=S\n(L, T, R together per arm)", 5.4)
    c.add("pB", "proc", 9.25, 1.95, 2.35, 0.72, "Plan B (opposite pairs):\nSW+NE(L,T) | SW+NE(R)\nN+S(L,T) | N+S(R)", 5.4)
    c.add("agg", "proc", 5.20, 3.25, 2.25, 0.68, "Phase score:\nS(ph) = sum score(m in ph)", 5.5)
    c.add("sel", "key", 2.40, 3.25, 2.35, 0.68, "Select next phase\n(late > starving > max S)", 5.6)
    c.add("chg", "dec", 2.40, 1.85, 2.15, 0.92, "Phase change\nneeded?", 5.7)
    c.add("yel", "proc", 5.05, 1.85, 2.05, 0.62, "Amber: 3 s (all yellow)\nAll-red: 2 s (all gates 0)", 5.4)
    c.add("chk", "dec", 5.05, 0.66, 2.25, 0.86, "g · C · gᵀ == 0\n(conflict table)?", 5.5)
    c.add("ar",  "proc", 7.85, 0.66, 1.95, 0.56, "Force all-red;\nlog violation", 5.5)
    c.add("out", "io",   2.25, 0.66, 2.15, 0.60, "Send 12 gate bits\nto plant / SUMO", 5.6)

    c.link([(1.775, 4.65), (2.125, 4.65)])
    c.link([(4.575, 4.65), (5.125, 4.65)])
    c.link([(7.775, 4.65), (8.225, 4.65)])
    c.link([(8.65, 4.25), (7.80, 4.25), (7.80, 3.61)], "Plan A", 8.15, 4.35)
    c.link([(9.25, 4.17), (9.25, 2.31)], "Plan B", 9.62, 3.20)
    c.link([(6.525, 3.25), (6.325, 3.25)])
    c.link([(8.075, 1.95), (6.325, 1.95), (6.325, 3.05)])
    c.link([(4.075, 3.25), (3.575, 3.25)])
    c.link([(2.40, 2.91), (2.40, 2.31)])
    c.link([(3.475, 1.85), (4.025, 1.85)], "Yes", 3.74, 1.99)
    c.link([(1.325, 1.85), (0.85, 1.85), (0.85, 0.66), (1.175, 0.66)], "No", 0.92, 1.35)
    c.link([(5.05, 1.54), (5.05, 1.09)])
    c.link([(3.925, 0.66), (3.325, 0.66)], "Yes (safe)", 3.62, 0.80)
    c.link([(6.175, 0.66), (6.875, 0.66)], "No", 6.52, 0.80)
    c.link([(7.85, 0.38), (7.85, 0.16), (2.25, 0.16), (2.25, 0.36)])
    c.save()


def make_matlab_sumo_loop():
    c = Chart("matlab_sumo_loop", 10.6, 4.9, (7.8, 3.6))
    # Swimlane headers (no horizontal rule lines; soft labels)
    c.add("m_start", "term", 1.10, 4.05, 1.30, 0.42, "Start run", 6.2, True)
    c.add("m_cfg",   "io",   3.20, 4.05, 2.35, 0.62, "MATLAB config\n(net, routes, seed, ctrl)", 5.6)
    c.add("p_start", "proc", 6.25, 4.05, 2.55, 0.66, "sumo_bridge.start(cfg)\nLaunch TraCI + read TLS topology", 5.5)
    c.add("s_init",  "proc", 9.20, 4.05, 2.00, 0.66, "SUMO 1.29 / RESCO\nLoad map & routes", 5.6)

    c.add("m_ctrl",  "key",  2.35, 2.55, 2.75, 0.72, "MATLAB Controller\n(ictm_general / Webster /\nActuated / MaxPressure / SOTL)", 5.4, True)
    c.add("p_step",  "proc", 6.25, 2.55, 2.55, 0.72, "sumo_bridge.step(states)\nSet TLS strings + 1 s advance\n(1 Python call per second)", 5.4)
    c.add("s_sim",   "proc", 9.20, 2.55, 2.00, 0.72, "SUMO simulationStep()\nAggregate lane counts,\nexit fill & ID sets", 5.4)

    c.add("m_cons",  "dec",  2.35, 1.10, 2.45, 0.88, "q_new == q_old\n+ arr - dep ?", 5.6)
    c.add("m_err",   "proc", 0.65, 1.10, 0.95, 0.48, "Log err\n(assert 0)", 5.0)
    c.add("m_done",  "dec",  6.25, 1.10, 2.05, 0.86, "sim_time ≥ end\nor empty?", 5.6)
    c.add("p_fin",   "io",   9.15, 1.10, 2.15, 0.68, "sumo_bridge.finish()\nParse tripinfo delay\n(timeLoss + departDelay)", 5.2)
    c.add("m_end",   "term", 9.15, 0.30, 1.30, 0.38, "End", 6.2, True)

    c.link([(1.75, 4.05), (2.025, 4.05)])
    c.link([(4.375, 4.05), (4.975, 4.05)], "py.sumo_bridge", 4.68, 4.28)
    c.link([(7.525, 4.05), (8.20, 4.05)])
    c.link([(9.20, 3.72), (9.20, 2.91)])
    c.link([(3.725, 2.55), (4.975, 2.55)], "TLS state dict", 4.35, 2.75)
    c.link([(7.525, 2.55), (8.20, 2.55)])
    c.link([(6.25, 2.19), (6.25, 1.85), (2.35, 1.85), (2.35, 1.54)], "obs: q, arr, dep, exit_fill", 4.30, 1.98)
    c.link([(2.35, 1.54), (2.35, 1.54)]) if False else None
    c.link([(1.125, 1.10), (1.125, 1.10)]) if False else None
    c.link([(1.125, 1.10), (1.125, 1.10)]) if False else None
    c.link([(1.125, 1.10), (1.125, 1.10)]) if False else None
    # Clean links from m_cons
    c.edges.pop(); c.edges.pop(); c.edges.pop(); c.edges.pop()
    c.link([(1.125, 1.10), (1.125, 1.10)]) if False else None
    c.link([(1.125, 1.10), (1.125, 1.10)]) if False else None
    # Redraw clean links without dummy entries
    c.link([(1.125, 1.10), (1.125, 1.10)]) if False else None
    # Better: just overwrite edges cleanly
    c.edges = [
        dict(pts=[(1.75, 4.05), (2.025, 4.05)], label="", lx=None, ly=None, col="#3f4752", ls="-", src=None, dst=None),
        dict(pts=[(4.375, 4.05), (4.975, 4.05)], label="py.sumo_bridge", lx=4.68, ly=4.28, col="#3f4752", ls="-", src=None, dst=None),
        dict(pts=[(7.525, 4.05), (8.20, 4.05)], label="TraCI", lx=7.86, ly=4.20, col="#3f4752", ls="-", src=None, dst=None),
        dict(pts=[(9.20, 3.72), (9.20, 2.91)], label="", lx=None, ly=None, col="#3f4752", ls="-", src=None, dst=None),
        dict(pts=[(3.725, 2.55), (4.975, 2.55)], label="TLS states", lx=4.35, ly=2.73, col="#eb6834", ls="-", src=None, dst=None),
        dict(pts=[(7.525, 2.55), (8.20, 2.55)], label="", lx=None, ly=None, col="#3f4752", ls="-", src=None, dst=None),
        dict(pts=[(6.25, 2.19), (6.25, 1.90), (2.35, 1.90), (2.35, 1.54)], label="q, arr, dep, exit_fill", lx=4.30, ly=2.03, col="#2a78d6", ls="-", src=None, dst=None),
        dict(pts=[(1.125, 1.10), (1.125, 1.10)], label="", lx=None, ly=None, col="#3f4752", ls="-", src=None, dst=None),
        dict(pts=[(3.575, 1.10), (5.225, 1.10)], label="Yes (0 err)", lx=4.40, ly=1.24, col="#2f855a", ls="-", src=None, dst=None),
        dict(pts=[(6.25, 1.53), (6.25, 1.66), (0.35, 1.66), (0.35, 2.55), (0.975, 2.55)], label="No (next s)", lx=1.55, ly=1.70, col="#3f4752", ls="-", src=None, dst=None),
        dict(pts=[(7.275, 1.10), (8.075, 1.10)], label="Yes", lx=7.67, ly=1.24, col="#3f4752", ls="-", src=None, dst=None),
        dict(pts=[(9.15, 0.76), (9.15, 0.49)], label="", lx=None, ly=None, col="#3f4752", ls="-", src=None, dst=None),
    ]
    # Remove tiny zero-len edge and draw proper No edge to m_err
    c.edges[7] = dict(pts=[(1.125, 1.10), (1.125, 1.10)], label="", lx=None, ly=None, col="#3f4752", ls="-", src=None, dst=None)
    c.nodes["m_err"]["cx"] = 0.62
    c.edges[7] = dict(pts=[(1.125, 1.10), (1.095, 1.10)], label="", lx=None, ly=None, col="#c53030", ls="-", src=None, dst=None)
    # Give m_cons -> m_err clean breathing room by shifting m_cons slightly right
    c.nodes["m_cons"]["cx"] = 2.65
    c.nodes["m_err"]["cx"] = 0.65
    c.nodes["m_err"]["w"] = 0.90
    c.edges[6]["pts"] = [(6.25, 2.19), (6.25, 1.90), (2.65, 1.90), (2.65, 1.54)]
    c.edges[7] = dict(pts=[(1.425, 1.10), (1.10, 1.10)], label="No", lx=1.26, ly=1.25, col="#c53030", ls="-", src=None, dst=None)
    c.edges[8]["pts"] = [(3.875, 1.10), (5.225, 1.10)]
    c.edges[8]["lx"] = 4.55
    c.edges[9]["pts"] = [(6.25, 0.67), (6.25, 0.36), (0.65, 0.36), (0.65, 0.68)]
    c.edges.pop(9)  # redraw cleanly to m_ctrl bottom-left
    c.edges.insert(9, dict(pts=[(6.25, 0.67), (6.25, 0.36), (2.65, 0.36), (2.65, 0.56)], label="", lx=None, ly=None, col="#3f4752", ls="-", src=None, dst=None))
    # Even cleaner: route "No (next s)" from top of m_done around left of m_ctrl
    c.edges[9] = dict(pts=[(6.25, 1.53), (6.25, 1.66), (4.60, 1.66), (4.60, 2.30), (3.725, 2.30)], label="No (next s)", lx=5.42, ly=1.74, col="#3f4752", ls="-", src=None, dst=None)
    c.save()


def make_power_path_dc():
    c = Chart("power_path_dc", 11.8, 5.2, (8.4, 3.8))
    # Power row (top, y = 3.85)
    c.add("sup",  "io",   1.25, 3.85, 1.95, 0.78, "48 V DC supply\n0.1 Ω, 20 ms ramp\n(assumed main)", 5.4)
    c.add("dcl",  "proc", 3.35, 3.85, 1.65, 0.78, "DC link\nC_dc 2.2 mF\nESR 50 mΩ, 10 kΩ", 5.25)
    c.add("buck", "key",  5.45, 3.85, 1.85, 0.78, "Buck stage\nQ_buck + D_fw\nL_buck 2.0 mH", 5.4, True)
    c.add("bus",  "proc", 7.60, 3.85, 1.80, 0.78, "24 V signal bus\nC_out 3.3 mF\n1 Ω + 4.7 mF, 240 Ω", 5.15)
    c.add("lamp", "io",   9.95, 3.85, 2.00, 0.86, "3 MOSFET channels\nQ_B1–Q_B3, I_B1–I_B3\n24 Ω loads (1 A ea.)", 5.25)

    # Control row (middle, y = 2.15)
    c.add("pi",   "proc", 5.45, 2.15, 2.35, 0.74, "Buck voltage control (Eq. 7)\nPI (Kp=0.03, Ki=25) + 24/V_dc\n10 kHz PWM (D_max = 0.95)", 5.15)
    c.add("uv",   "dec",  7.95, 2.15, 1.85, 0.88, "V_bus < 18 V\n(t > 0.246 s)?", 5.4)
    c.add("oc",   "dec",  10.10, 2.15, 1.75, 0.88, "|I_ch| > 2 A\n(any lamp)?", 5.4)

    # Gate & protection row (bottom, y = 0.72)
    c.add("gcmd", "io",   1.25, 0.72, 1.95, 0.64, "Controller gates\ng1, g2, g3 (0 or 1)", 5.5)
    c.add("ilk",  "dec",  3.65, 0.72, 1.95, 0.88, "sum(g) <= 1\n(or g·C·gᵀ == 0)?", 5.4)
    c.add("blk",  "proc", 6.20, 0.72, 2.10, 0.64, "Block all gates:\nV_g = [0, 0, 0] (safe)", 5.35)
    c.add("drv",  "safe", 9.05, 0.72, 2.40, 0.70, "Gate drive (Eq. 8):\nV_g = 10 V · g · h · k_oc · k_uv\n(R_gate = 10 Ω)", 5.2, True)

    # Power flow arrows
    c.link([(2.225, 3.85), (2.525, 3.85)], "48 V", 2.38, 4.02)
    c.link([(4.175, 3.85), (4.525, 3.85)])
    c.link([(6.375, 3.85), (6.70, 3.85)])
    c.link([(8.50, 3.85), (8.95, 3.85)], "24 V", 8.72, 4.02)

    # Feedback & protection arrows (zero crossing, zero overlap)
    c.link([(3.35, 3.46), (3.35, 2.15), (4.275, 2.15)], "V_dc", 3.80, 2.30, col="#2a78d6")
    c.link([(7.60, 3.46), (7.60, 2.95), (5.45, 2.95), (5.45, 2.52)], "V_bus", 6.55, 3.09, col="#2a78d6")
    c.link([(7.60, 2.95), (7.95, 2.95), (7.95, 2.59)], "", col="#2a78d6")
    c.link([(4.85, 2.52), (4.85, 3.46)], "PWM", 4.55, 3.05, col="#eb6834")
    c.link([(10.10, 3.42), (10.10, 2.59)], "I_B1–B3", 10.52, 3.02, col="#2a78d6")

    # Fault trips -> safe block (routed cleanly ABOVE Gate drive box)
    c.link([(7.95, 1.71), (7.95, 1.28), (6.20, 1.28), (6.20, 1.04)], "Yes (k_uv=0)", 7.05, 1.41, col="#c53030")
    c.link([(10.10, 1.71), (10.10, 1.28), (7.95, 1.28)], "Yes (latch k_oc=0)", 9.15, 1.41, col="#c53030")
    # Gate path
    c.link([(2.225, 0.72), (2.675, 0.72)])
    c.link([(4.625, 0.72), (5.15, 0.72)], "No (h=0)", 4.89, 0.87, col="#c53030")
    c.link([(3.65, 0.28), (3.65, 0.14), (9.05, 0.14), (9.05, 0.37)], "Yes (h=1, k_oc=1, k_uv=1)", 6.35, 0.23, col="#2f855a")
    c.link([(10.25, 0.72), (11.25, 0.72), (11.25, 3.85), (10.95, 3.85)], "V_g1–V_g3", 11.25, 2.25, col="#2f855a")
    c.save()


if __name__ == "__main__":
    make_ictm_full()
    make_two_way_phase_logic()
    make_matlab_sumo_loop()
    make_power_path_dc()
    print("All 4 draw.io + PNG diagrams built.")
