"""Writes the two draw.io files and renders them with mxGraph (or matplotlib fallback for framework).
Usage:
  python3 tools/make_flowcharts.py MXGRAPH_DIR            (npm i mxgraph; needs playwright + chromium)
  python  tools/make_flowcharts.py --matplotlib-framework (renders framework.drawio + flow_framework.png without playwright)"""
import os, sys
from xml.sax.saxutils import quoteattr
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.makedirs(f"{H}/drawio", exist_ok=True)
FONT = "fontFamily=Inter,Arial;fontSize=12;fontColor=#1b1b1b;"
K = {"term": "rounded=1;arcSize=50;fillColor=#1b1b1b;strokeColor=#1b1b1b;", "io": "shape=parallelogram;fixedSize=1;size=14;fillColor=#e4eefb;strokeColor=#2a78d6;", "proc": "fillColor=#ffffff;strokeColor=#4a4f57;",
     "key": "fillColor=#fdebe3;strokeColor=#eb6834;", "dec": "rhombus;shape=rhombus;perimeter=rhombusPerimeter;fillColor=#fff7e0;strokeColor=#c99400;", "base": "fillColor=#e4eefb;strokeColor=#2a78d6;", "lose": "fillColor=#f1f2f4;strokeColor=#7d838c;"}


class D:
    def __init__(s): s.c, s.g = [], {}

    def box(s, i, k, cx, y, w, h, t):
        st = K[k] + "whiteSpace=wrap;html=1;strokeWidth=1.3;" + (FONT.replace("#1b1b1b", "#ffffff") if k == "term" else FONT); s.g[i] = (cx - w / 2, y, w, h, k)
        s.c.append(f'<mxCell id="{i}" value={quoteattr(t)} style="{st}" vertex="1" parent="1"><mxGeometry x="{cx - w / 2}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')

    def edge(s, a, b, sa="B", sb="T", pts=(), t="", lx=-.6, ox=0, oy=0):
        P = {"T": (.5, 0), "B": (.5, 1), "L": (0, .5), "R": (1, .5)}
        def pt(n, q): f = P[q] if isinstance(q, str) else q; d = {"L": 7 / s.g[n][2], "R": -7 / s.g[n][2]}.get(q, 0) if s.g[n][4] == "io" and isinstance(q, str) else 0; return f[0] + d, f[1]
        (x1, y1), (x2, y2) = pt(a, sa), pt(b, sb); n = len(s.c)
        s.c.append(f'<mxCell id="e{n}" value="{t}" style="edgeStyle=none;rounded=1;arcSize=8;html=1;endArrow=block;endFill=1;endSize=6;strokeColor=#4a4f57;strokeWidth=1.4;labelBackgroundColor=#ffffff;{FONT}fontStyle=1;exitX={x1};exitY={y1};exitPerimeter=0;entryX={x2};entryY={y2};entryPerimeter=0;" edge="1" parent="1" source="{a}" target="{b}">'
                   f'<mxGeometry x="{lx}" relative="1" as="geometry"><Array as="points">{"".join(f"<mxPoint x=%s y=%s/>" % (quoteattr(str(x)), quoteattr(str(y))) for x, y in pts)}</Array><mxPoint x="{ox}" y="{oy}" as="offset"/></mxGeometry></mxCell>')

    def write(s, name, w, h):
        g = f'<mxGraphModel dx="800" dy="800" grid="1" gridSize="5" page="1" pageWidth="{w}" pageHeight="{h}" math="0" shadow="0"><root><mxCell id="0"/><mxCell id="1" parent="0"/>{"".join(s.c)}</root></mxGraphModel>'
        open(f"{H}/drawio/{name}.drawio", "w").write(f'<mxfile host="app.diagrams.net"><diagram id="p1" name="{name}">{g}</diagram></mxfile>'); return g, w, h


def algorithm():
    d = D(); L, C, R = 150, 455, 668
    d.box("start", "term", L, 10, 120, 34, "Start"); d.box("read", "io", L, 72, 250, 48, "Read the queues, the arrivals<br>and the exit road"); d.box("pred", "proc", L, 148, 250, 48, "Predict each queue: old queue<br>+ vehicles in − vehicles out")
    d.box("frz", "dec", L, 224, 230, 92, "Same reading for 8 s<br>while traffic moves?"); d.box("cnt", "proc", 78, 356, 126, 50, "Use the<br>predicted queue"); d.box("cor", "proc", 222, 356, 126, 50, "Correct it with<br>the camera")
    d.box("learn", "key", L, 442, 260, 50, "Learn the arrival rate, the camera<br>noise and the discharge rate"); d.box("score", "key", L, 520, 260, 50, "Score every approach: queue ×<br>waiting × discharge × exit room")
    d.box("y", "dec", C, 28, 210, 80, "Yellow running?"); d.box("yb", "proc", R, 44, 136, 48, "After 3 s, start the<br>chosen green")
    d.box("m", "dec", C, 134, 210, 80, "Minimum green<br>over?"); d.box("mb", "proc", R, 150, 136, 48, "Keep the green")
    d.box("x", "dec", C, 240, 210, 80, "Exit road over<br>45% full?"); d.box("xb", "proc", R, 256, 136, 48, "Rotate the greens to<br>avoid a gridlock")
    d.box("w", "dec", C, 346, 210, 80, "Another road waiting<br>over 120 s?"); d.box("e", "dec", C, 452, 210, 84, "Green empty, blocked<br>or without flow?")
    d.box("g", "dec", C, 562, 210, 84, "50 s reached and<br>no extension?"); d.box("gb", "proc", R, 580, 136, 48, "Keep the green"); d.box("pick", "key", C, 680, 210, 58, "Choose: longest wait over<br>120 s first, otherwise<br>the best score")
    d.box("same", "dec", C, 768, 210, 80, "Same approach?"); d.box("sb", "proc", R, 784, 136, 48, "Keep the green"); d.box("yel", "proc", C, 880, 180, 36, "Start 3 s of yellow")
    d.box("out", "io", L, 852, 250, 48, "Send the gate command<br>(one green at most)"); d.box("fin", "dec", L, 720, 200, 84, "Run finished?"); d.box("end", "term", L, 640, 120, 34, "End")
    for a, b in (("start", "read"), ("read", "pred"), ("pred", "frz"), ("learn", "score"), ("pick", "same")): d.edge(a, b)
    d.edge("frz", "cnt", "L", "T", [(35, 270), (35, 336), (78, 336)], "Yes", -.35, 0, 0); d.edge("frz", "cor", "R", "T", [(265, 270), (265, 336), (222, 336)], "No", -.35)
    d.edge("cnt", "learn", "B", (.223, 0)); d.edge("cor", "learn", "B", (.777, 0)); d.edge("score", "y", "R", "T", [(305, 545), (305, 10), (455, 10)])
    for a, b, q in (("y", "m", "No"), ("m", "x", "Yes"), ("x", "w", "No"), ("w", "e", "No"), ("e", "g", "No")): d.edge(a, b, t=q, lx=-.1, ox=16)
    for a, b, q in (("y", "yb", "Yes"), ("m", "mb", "No"), ("x", "xb", "Yes"), ("g", "gb", "No"), ("same", "sb", "Yes")): d.edge(a, b, "R", "L", t=q, lx=-.25, oy=-9)
    for a, y in (("w", 386), ("e", 494), ("g", 604)): d.edge(a, "pick", "L", "L", [(328, y), (328, 709)], "Yes", -1, -9 if a != "z" else 0, -9)
    d.edge("same", "yel", t="No", lx=-.1, ox=16)
    for a, y in (("yb", 68), ("mb", 174), ("xb", 280), ("gb", 604), ("sb", 808)): d.edge(a, "out", "R", (.75, 1), [(750, y), (750, 936), (212.5, 936)])
    d.edge("yel", "out", "L", "R", [(330, 898), (330, 876)]); d.edge("out", "fin", "T", "B"); d.edge("fin", "end", "T", "B", t="Yes", lx=-.1, ox=16); d.edge("fin", "read", "L", "L", [(10, 762), (10, 96)], "No", -.97, 0, -9)
    return d.write("ictm_tetris_algorithm", 765, 945)


def framework():
    d = D(); X = [80, 236, 396, 556, 704]; b = lambda a, c: f"<b>{a}</b><br><font style='font-size:10.5px'>{c}</font>"
    # Row 1: Control loop
    d.box("dem", "io", X[0], 10, 138, 64, b("Demand &amp; Events", "Arrivals, surges,<br>blocks and faults"))
    d.box("sen", "io", X[1], 10, 136, 64, b("Sensors", "Camera queues,<br>detector counts"))
    d.box("ctl", "key", X[2], 10, 152, 64, b("Controller (one of 8)", "ICTM-Tetris or SITRA-MPC<br>or one of six baselines"))
    d.box("ilk", "proc", X[3], 10, 130, 64, b("Signal rules", "One green at most,<br>3 s of yellow"))
    d.box("gat", "io", X[4], 10, 118, 64, b("Gates", "g1, g2, g3<br>(0 or 1)"))
    # Row 2: Closed-loop plant + electrical twin
    d.box("pla", "base", X[2], 112, 224, 58, b("Closed-loop traffic model", "MATLAB queue model or SUMO"))
    d.box("la", "base", 252, 206, 224, 58, b("Layer A: traffic circuit", "Simscape and SPICE,<br>recorded gates replayed"))
    d.box("lb", "base", 564, 206, 224, 58, b("Layer B: power path", "Simscape and SPICE,<br>separate 0.7 s gate test"))
    # Row 3: Three evaluation test beds
    d.box("tb1", "dec", 136, 304, 224, 72, b("Test Bed 1: SITRA Junction", "MATLAB 14 tests (normal, surge, faults)<br>8 controllers + 14 Tetris versions;<br>Simscape/SPICE check"))
    d.box("tb2", "dec", 396, 304, 232, 72, b("Test Bed 2: SUMO Microscopic", "SITRA junction (live),<br>Avinashi Road corridor,<br>Coimbatore city (333 signals)"))
    d.box("tb3", "dec", 656, 304, 224, 72, b("Test Bed 3: RESCO Benchmarks", "8 public road networks<br>against public baselines<br>(no new tuning)"))
    # Row 4: Final comparative evaluation & conclusions
    d.box("eva", "lose", 396, 422, 460, 60, b("Comparative Evaluation &amp; Conclusions", "Mean delay, queues, recovery time, electrical tracking (&le; 8.7 &mu;V) &rarr; Findings &amp; limitations"))
    for p, q in (("dem", "sen"), ("sen", "ctl"), ("ctl", "ilk"), ("ilk", "gat")): d.edge(p, q, "R", "L")
    d.edge("gat", "pla", "B", "R", [(704, 141)], "green or red", .1, 0, -9)
    d.edge("dem", "pla", "B", (0, .72), [(80, 154)], "arrivals", .15, 0, 10)
    d.edge("pla", "sen", (0, .28), "B", [(236, 128)], "queues", -.3, 0, -9)
    d.edge("pla", "la", (.28, 1), "T", [(347, 188), (252, 188)], "arrivals &amp; gates", 0, -56, -8)
    d.edge("pla", "tb1", (.10, 1), "T", [(306, 182), (136, 182)])
    d.edge("la", "tb1", "B", (.72, 0), [(252, 286), (185, 286)], "voltages", 0, -34, -8)
    d.edge("pla", "tb2", "B", "T", [(396, 286)])
    d.edge("ctl", "tb3", (.88, 1), "T", [(463, 92), (766, 92), (766, 286), (656, 286)], "same controller", -.5, 0, -8)
    d.edge("tb1", "eva", "B", (.22, 0), [(136, 400), (267, 400)], "SITRA performance", -.4, 0, -9)
    d.edge("tb2", "eva", "B", "T", t="SUMO performance", lx=0, ox=58)
    d.edge("tb3", "eva", "B", (.78, 0), [(656, 400), (525, 400)], "RESCO performance", -.4, 0, -9)
    return d.write("framework", 792, 496)


def render_framework_matplotlib():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyBboxPatch, Polygon, FancyArrowPatch

    plt.rcParams.update({"font.family": "Arial", "text.color": "#1b1b1b", "savefig.dpi": 320})
    fig, ax = plt.subplots(figsize=(7.6, 5.15))
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")
    ax.set_xlim(0, 10.6)
    ax.set_ylim(0, 7.25)
    ax.axis("off")

    PAL = {
        "io":   ("#e4eefb", "#2a78d6"),
        "key":  ("#fdebe3", "#eb6834"),
        "proc": ("#ffffff", "#4a4f57"),
        "base": ("#e4eefb", "#2a78d6"),
        "tb":   ("#fff7e0", "#c99400"),
        "eva":  ("#f1f2f4", "#7d838c"),
    }

    def pbox(cx, cy, w, h, kind, title, sub, slant=0.14, title_dy=0.22, sub_dy=-0.14, tfs=7.2):
        fc, ec = PAL[kind]
        if kind == "io":
            pts = [(cx - w/2 + slant, cy + h/2), (cx + w/2, cy + h/2),
                   (cx + w/2 - slant, cy - h/2), (cx - w/2, cy - h/2)]
            ax.add_patch(Polygon(pts, closed=True, fc=fc, ec=ec, lw=1.15, zorder=3))
        else:
            ax.add_patch(FancyBboxPatch(
                (cx - w/2, cy - h/2), w, h,
                boxstyle="round,pad=0,rounding_size=0.07",
                fc=fc, ec=ec, lw=1.2 if kind in ("key", "tb", "eva") else 1.1, zorder=3,
            ))
        ax.text(cx, cy + h * title_dy, title, ha="center", va="center",
                fontsize=tfs, fontweight="bold", color="#1b1b1b", zorder=4)
        ax.text(cx, cy + h * sub_dy, sub, ha="center", va="center",
                fontsize=6.05, color="#2d343d", linespacing=1.24, zorder=4)

    def path_arrow(pts, label=None, lx=0, ly=0, ha="center", va="center", ls="-", col="#4a4f57"):
        if len(pts) > 2:
            xs, ys = zip(*pts[:-1])
            ax.plot(xs, ys, color=col, lw=1.05, ls=ls, solid_joinstyle="round", zorder=2)
        ax.add_patch(FancyArrowPatch(
            pts[-2], pts[-1],
            arrowstyle="-|>,head_length=4.0,head_width=2.3",
            color=col, lw=1.05, ls=ls, mutation_scale=1.0,
            shrinkA=0, shrinkB=0, zorder=2.5,
        ))
        if label:
            ax.text(lx, ly, label, ha=ha, va=va, fontsize=5.9, fontweight="bold",
                    color="#2a323b",
                    bbox=dict(boxstyle="square,pad=0.12", fc="white", ec="none", alpha=0.96),
                    zorder=5)

    # Row 1 — Control Loop
    y1, h1 = 6.38, 0.88
    pbox(1.04, y1, 1.82, h1, "io",   "Demand & Events",      "Arrivals, surges,\nblocks and faults", slant=0.12, tfs=6.7)
    pbox(3.00, y1, 1.62, h1, "io",   "Sensors",              "Camera queues,\ndetector counts", slant=0.12, tfs=6.9)
    pbox(5.08, y1, 2.02, h1, "key",  "Controller (one of 8)", "ICTM-Tetris or SITRA-MPC\nor one of six baselines")
    pbox(7.16, y1, 1.56, h1, "proc", "Signal rules",         "One green at most,\n3 s of yellow")
    pbox(9.02, y1, 1.48, h1, "io",   "Gates",                "g1, g2, g3\n(0 or 1)", slant=0.12, tfs=6.9)

    ax.text(5.08, 7.04, "1. Closed-Loop Signal Control (every 1 s)",
            ha="center", va="center", fontsize=6.7, fontweight="bold", color="#64748b")

    path_arrow([(1.89, y1), (2.25, y1)])
    path_arrow([(3.75, y1), (4.07, y1)])
    path_arrow([(6.09, y1), (6.38, y1)])
    path_arrow([(7.94, y1), (8.34, y1)])

    # Row 2 — Closed-Loop Plant
    y2, h2 = 4.96, 0.78
    pbox(5.08, y2, 3.05, h2, "base", "Traffic model, closed loop",
         "Queue model in MATLAB, or\nsingle vehicles in SUMO")

    path_arrow([(9.02, y1 - h1/2), (9.02, y2), (6.605, y2)],
               label="green or red", lx=7.84, ly=y2 + 0.14)
    path_arrow([(1.04, y1 - h1/2), (1.04, y2 - 0.12), (3.555, y2 - 0.12)],
               label="arrivals", lx=2.16, ly=y2 - 0.27)
    path_arrow([(3.555, y2 + 0.16), (3.00, y2 + 0.16), (3.00, y1 - h1/2)],
               label="queues", lx=3.00, ly=5.52)

    # Row 3 — Electrical Twin (Layer A replayed from plant; Layer B separate scripted test)
    y3, h3 = 3.66, 0.78
    pbox(3.32, y3, 2.75, h3, "base", "Layer A: traffic circuit",
         "Simscape and SPICE,\nrecorded gates replayed")
    pbox(7.16, y3, 2.75, h3, "base", "Layer B: power path",
         "Simscape and SPICE,\nseparate 0.7 s gate test")

    path_arrow([(4.60, y2 - h2/2), (4.60, 4.30), (3.32, 4.30), (3.32, y3 + h3/2)],
               label="arrivals & gates", lx=3.96, ly=4.34)
    # Standalone input stub for Layer B (clearly NOT fed from live Gates)
    path_arrow([(9.62, y3), (8.535, y3)], ls=(0, (3, 2)), col="#7d838c")
    ax.text(9.18, y3 + 0.14, "scripted 0.7 s\ngate sequence", ha="center", va="bottom",
            fontsize=5.6, style="italic", color="#5b6572", linespacing=1.15)

    # Subtle section header for Evaluation Test Beds (in white pill, clear of arrows)
    # Row 4 — Three Evaluation Test Beds
    y4, h4 = 1.98, 1.24
    pbox(1.90, y4, 2.95, h4, "tb", "Test Bed 1: SITRA Junction",
         "MATLAB queue model (14 tests:\nnormal, surge, blocks, faults)\n8 controllers + 14 Tetris versions\nSimscape & SPICE verification",
         title_dy=0.31, sub_dy=-0.10)
    pbox(5.30, y4, 3.05, h4, "tb", "Test Bed 2: SUMO Microscopic",
         "SITRA junction (live, 12 tests)\nAvinashi Road corridor\nCoimbatore full city (333 signals)\nTwo-way single-vehicle traffic",
         title_dy=0.31, sub_dy=-0.10)
    pbox(8.70, y4, 2.95, h4, "tb", "Test Bed 3: RESCO Benchmarks",
         "8 public road networks\nPublic RL / traffic baselines\nNo new tuning (version 13)\nNeutral cross-city check",
         title_dy=0.31, sub_dy=-0.10)

    # Clean feeders to the 3 Test Beds
    path_arrow([(3.555, y2 - 0.26), (1.30, y2 - 0.26), (1.30, y4 + h4/2)],
               col="#4a4f57")
    path_arrow([(2.40, y3 - h3/2), (2.40, y4 + h4/2)],
               label="voltages", lx=2.40, ly=3.02)
    path_arrow([(5.30, y2 - h2/2), (5.30, y4 + h4/2)],
               label="SUMO runs", lx=5.30, ly=4.16)
    path_arrow([(5.78, y1 - h1/2), (5.78, 5.70), (10.00, 5.70), (10.00, 2.86), (8.70, 2.86), (8.70, y4 + h4/2)],
               label="controller tested", lx=7.88, ly=5.70, ls=(0, (3, 2)), col="#eb6834")

    # Section 2 label cleanly placed over center area with white pill backing
    ax.text(5.30, 2.94, "2. Three Evaluation Test Beds (same controller & baselines)",
            ha="center", va="center", fontsize=6.5, fontweight="bold", color="#64748b",
            bbox=dict(boxstyle="square,pad=0.18", fc="white", ec="none", alpha=0.98), zorder=6)

    # Row 5 — Final Comparative Evaluation & Conclusions
    y5, h5 = 0.54, 0.84
    pbox(5.30, y5, 6.50, h5, "eva", "3. Comparative Performance Evaluation & Conclusions",
         "Mean delay, queue lengths, recovery time, and electrical tracking (≤ 8.7 µV)\n"
         "Synthesised across SITRA, SUMO, and RESCO  →  Key findings, trade-offs & limitations")

    # Three performance arrows converging into Final Evaluation
    path_arrow([(1.90, y4 - h4/2), (1.90, 1.15), (3.65, 1.15), (3.65, y5 + h5/2)],
               label="SITRA performance", lx=2.70, ly=1.18)
    path_arrow([(5.30, y4 - h4/2), (5.30, y5 + h5/2)],
               label="SUMO performance", lx=5.30, ly=1.18)
    path_arrow([(8.70, y4 - h4/2), (8.70, 1.15), (6.95, 1.15), (6.95, y5 + h5/2)],
               label="RESCO performance", lx=7.90, ly=1.18)

    out = f"{H}/figures/flow_framework.png"
    fig.savefig(out, bbox_inches="tight", pad_inches=0.08, facecolor="white")
    plt.close(fig)
    print("saved", out)


HTML = """<body style="margin:0;background:#fff"><div id="c"></div><script>mxBasePath='src';mxLoadResources=false;mxLoadStylesheets=false</script><script src="mxClient.min.js"></script>
<script>function P(){mxActor.call(this)}mxUtils.extend(P,mxActor);P.prototype.redrawPath=function(c,x,y,w,h){var s=14;c.moveTo(0,h);c.lineTo(s,0);c.lineTo(w,0);c.lineTo(w-s,h);c.close()};mxCellRenderer.registerShape('parallelogram',P);
window.draw=function(x){var g=new mxGraph(document.getElementById('c'));g.setHtmlLabels(true);g.view.rendering=true;var d=mxUtils.parseXml(x);new mxCodec(d).decode(d.documentElement,g.getModel());window.G=g;var bad=[];
for(var i in g.getModel().cells){var c=g.getModel().cells[i];if(!c.vertex)continue;var s=g.view.getState(c),n=s.text.node.querySelector('div div div')||s.text.node,r=document.createRange();r.selectNodeContents(n);var b=r.getBoundingClientRect(),o=document.getElementById('c').getBoundingClientRect(),
cx=s.x+s.width/2,cy=s.y+s.height/2,dx=Math.max(Math.abs(b.left-o.left-cx),Math.abs(b.right-o.left-cx)),dy=Math.max(Math.abs(b.top-o.top-cy),Math.abs(b.bottom-o.top-cy)),dia=s.style.shape=='rhombus',u=dia?(dx/(s.width/2)+(dy-3)/(s.height/2)):Math.max((dx+4)/(s.width/2),(dy+1)/(s.height/2));bad.push([i,+u.toFixed(2)])}return bad}</script></body>"""
if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--matplotlib-framework":
        framework()
        render_framework_matplotlib()
    else:
        from playwright.sync_api import sync_playwright
        mx = os.path.abspath(sys.argv[1]); open(f"{mx}/r.html", "w").write(HTML)
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium" if os.path.exists("/opt/pw-browsers/chromium") else None)
            for name, (g, w, h) in (("algorithm", algorithm()), ("framework", framework())):
                q = b.new_page(viewport=dict(width=w, height=h), device_scale_factor=3); q.on("console", lambda m: print(m.text)); q.on("pageerror", lambda e: print("ERR", e)); q.goto(f"file://{mx}/r.html")
                fit = q.evaluate("x=>draw(x)", g); print(name, "largest use of a shape:", max(fit, key=lambda z: z[1]), "outside:", [z for z in fit if z[1] > 1]); q.wait_for_timeout(300); q.screenshot(path=f"{H}/figures/flow_{name}.png")
