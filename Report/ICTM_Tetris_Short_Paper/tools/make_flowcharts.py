"""Writes the two draw.io files and renders them with mxGraph, the drawing engine of draw.io.
Usage: python3 tools/make_flowcharts.py MXGRAPH_DIR   (npm i mxgraph; needs playwright + chromium)"""
import json, os, sys
from xml.sax.saxutils import quoteattr
from playwright.sync_api import sync_playwright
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
    d = D(); X = [75, 232, 389, 546, 690]; b = lambda a, c: f"<b>{a}</b><br><font style='font-size:10.5px'>{c}</font>"
    d.box("dem", "io", X[0], 10, 140, 66, b("Demand", "14 tests with<br>events and faults")); d.box("sen", "io", X[1], 10, 136, 66, b("Sensors", "Camera queues,<br>detector counts")); d.box("ctl", "key", X[2], 10, 148, 66, b("Controller (one of 8)", "ICTM-Tetris or SITRA-MPC<br>or one of six baselines"))
    d.box("ilk", "proc", X[3], 10, 130, 66, b("Signal rules", "One green at most,<br>3 s of yellow")); d.box("gat", "io", X[4], 10, 120, 66, b("Gates", "g1, g2, g3<br>(0 or 1)"))
    d.box("pla", "base", X[2], 122, 200, 62, b("Traffic model, closed loop", "Queue model in MATLAB, or<br>single vehicles in SUMO")); d.box("eva", "lose", X[0] + 30, 236, 180, 62, b("Evaluation", "Mean delay, queues,<br>recovery time")); d.box("la", "base", X[2], 236, 200, 62, b("Layer A: traffic circuit", "Simscape and SPICE,<br>recorded gates replayed")); d.box("lb", "base", 640, 236, 190, 62, b("Layer B: power path", "Simscape and SPICE,<br>separate 0.7 s gate test"))
    for p, q in (("dem", "sen"), ("sen", "ctl"), ("ctl", "ilk"), ("ilk", "gat")): d.edge(p, q, "R", "L")
    d.edge("gat", "pla", "B", "R", [(690, 153)], "green or red", .1, 0, -9); d.edge("dem", "pla", "B", (0, .75), [(75, 168.5)], "arrivals", .15, 0, 10); d.edge("pla", "sen", (0, .25), "B", [(232, 137.5)], "queues", -.3, 0, -9)
    d.edge("pla", "la", "B", "T", t="arrivals and gates", lx=0, ox=56); d.edge("pla", "eva", (.08, 1), "T", [(305, 210), (105, 210)]); d.edge("la", "eva", "L", "R", t="voltages", lx=0, oy=-9); return d.write("framework", 760, 308)


HTML = """<body style="margin:0;background:#fff"><div id="c"></div><script>mxBasePath='src';mxLoadResources=false;mxLoadStylesheets=false</script><script src="mxClient.min.js"></script>
<script>function P(){mxActor.call(this)}mxUtils.extend(P,mxActor);P.prototype.redrawPath=function(c,x,y,w,h){var s=14;c.moveTo(0,h);c.lineTo(s,0);c.lineTo(w,0);c.lineTo(w-s,h);c.close()};mxCellRenderer.registerShape('parallelogram',P);
window.draw=function(x){var g=new mxGraph(document.getElementById('c'));g.setHtmlLabels(true);g.view.rendering=true;var d=mxUtils.parseXml(x);new mxCodec(d).decode(d.documentElement,g.getModel());window.G=g;var bad=[];
for(var i in g.getModel().cells){var c=g.getModel().cells[i];if(!c.vertex)continue;var s=g.view.getState(c),n=s.text.node.querySelector('div div div')||s.text.node,r=document.createRange();r.selectNodeContents(n);var b=r.getBoundingClientRect(),o=document.getElementById('c').getBoundingClientRect(),
cx=s.x+s.width/2,cy=s.y+s.height/2,dx=Math.max(Math.abs(b.left-o.left-cx),Math.abs(b.right-o.left-cx)),dy=Math.max(Math.abs(b.top-o.top-cy),Math.abs(b.bottom-o.top-cy)),dia=s.style.shape=='rhombus',u=dia?(dx/(s.width/2)+(dy-3)/(s.height/2)):Math.max((dx+4)/(s.width/2),(dy+1)/(s.height/2));bad.push([i,+u.toFixed(2)])}return bad}</script></body>"""
if __name__ == "__main__":
    mx = os.path.abspath(sys.argv[1]); open(f"{mx}/r.html", "w").write(HTML)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium" if os.path.exists("/opt/pw-browsers/chromium") else None)
        for name, (g, w, h) in (("algorithm", algorithm()), ("framework", framework())):
            q = b.new_page(viewport=dict(width=w, height=h), device_scale_factor=3); q.on("console", lambda m: print(m.text)); q.on("pageerror", lambda e: print("ERR", e)); q.goto(f"file://{mx}/r.html")
            fit = q.evaluate("x=>draw(x)", g); print(name, "largest use of a shape:", max(fit, key=lambda z: z[1]), "outside:", [z for z in fit if z[1] > 1]); q.wait_for_timeout(300); q.screenshot(path=f"{H}/figures/flow_{name}.png")
