"""Editable draw.io files and PNGs: the complete ICTM-Tetris algorithm (2 pages), one second of the MATLAB-SUMO loop, two-way phases, DC power path.
python3 make_drawio.py MXGRAPH_JS_DIR     (npm i mxgraph; playwright with chromium)"""
import os, sys
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, f"{H}/../ICTM_Tetris_Short_Paper/tools")
from make_flowcharts import D, HTML
OUT = f"{H}/drawio"; os.makedirs(OUT, exist_ok=True)


def model(d, w, h): return f'<mxGraphModel dx="800" dy="800" grid="1" gridSize="5" page="1" pageWidth="{w}" pageHeight="{h}" math="0" shadow="0"><root><mxCell id="0"/><mxCell id="1" parent="0"/>{"".join(d.c)}</root></mxGraphModel>', w, h


def chain(rows, C, S, W, SW, y0, gap=26, bus=None):
    """rows: (id, kind, text, height, side text or None, side kind). Diamonds: Yes goes to the side box, No goes down."""
    d = D(); y = y0; pos = []
    for i, k, t, h, side, sk in rows:
        d.box(i, k, C, y, W, h, t); pos.append((i, k, y, h, side))
        if side: d.box(i + "s", sk, S, y + h / 2 - 31, SW, 62, side)
        y += h + gap
    for m, (a, b) in enumerate(zip(pos, pos[1:])):
        if a[1] == "dec": d.edge(a[0], b[0], t="No", lx=-.2, ox=16)
        else: d.edge(a[0], b[0])
        if a[4]:
            d.edge(a[0], a[0] + "s", "R", "L", t="Yes", lx=-.2, oy=-9)
            if bus is None:
                if a[0] == "a3": b = pos[m + 2]          # a frozen camera skips the correction
                x = S; yb = b[2] + 14; d.edge(a[0] + "s", b[0], "B", (1, 14 / b[3]) if b[1] != "dec" else "R", [(x, yb if b[1] != "dec" else b[2] + b[3] / 2)])
    return d, y, pos


def algo1():
    R = [("a0", "term", "Start of one second", 34, None, None), ("a1", "io", "Read queue z of each road, vehicles counted in n, exit road queue", 44, None, None),
         ("a2", "proc", "Predict: x = old x + n; for the green road also − learned discharge ŝ", 44, None, None),
         ("a3", "dec", "Reading unchanged for 8 s although<br>it should move (frozen camera)?", 96, "Ignore the camera:<br>keep the prediction", "proc"),
         ("a4", "proc", "Correct with the camera: x = x + K (z − x)<br>K = 0.6, or 0.25 if the gap is 3 vehicles or more;<br>smaller for a noisy camera, never below 0.15", 62, None, None),
         ("a5", "key", "Learn: arrival rate (gain 0.05) and its trend (gain 0.01),<br>discharge ŝ of the green road (gain 0.05)", 48, None, None),
         ("a6", "proc", "Exit fill f = exit queue / 20 vehicles<br>Emergency on at f ≥ 45%, off below 35%", 48, None, None),
         ("a7", "dec", "f ≥ 80%, or f ≥ 50% and<br>80% expected within 60 s?", 96, "Relay on until f &lt; 60%:<br>pressure p = (f − 0.6)/0.4,<br>limits 0.15 and 1", "proc"),
         ("a8", "proc", "Relay off below 60%: p falls by 0.02 per second<br>Metering μ falls from 1 at f = 30% to 0.05 at f = 45%", 48, None, None),
         ("a9", "dec", "Exit ≥ 25% full, camera frozen,<br>lamp dark or discharge 12% slower?", 100, "Special mode for 300 s:<br>subtract 25% of the<br>exit queue from V", "proc"),
         ("a10", "key", "Score S = ŝ · V · (1 + 0.02 wait) · (1 − p) · (1 − f²) · μ, V = 0.4 x<br>S = 0 if the road is empty or the exit has no room", 50, None, None),
         ("a11", "dec", "Green for over 3 s, vehicles<br>wait, but none leaves?", 92, "Count seconds without<br>flow (3 s end the green)", "proc"), ("a12", "term", "Go to page 2", 34, None, None)]
    d, y, _ = chain(R, 225, 590, 400, 190, 12); return model(d, 720, int(y))


def algo2():
    R = [("b0", "term", "From page 1", 34, None, None), ("b1", "dec", "Police officer at the junction?<br>(called by alert, arrives after 300 s)", 104, "Officer serves the longest<br>queue, 10 to 60 s each", "proc"),
         ("b2", "dec", "Signal is yellow?", 80, "After 3 s start the chosen<br>green, else stay yellow", "proc"), ("b3", "dec", "Green shorter than the minimum?<br>(10 s, may adapt down to 7 s)", 100, "Keep the green", "proc"),
         ("b4", "dec", "Emergency on?", 80, "Next road in turn when green<br>is nearly empty or 50 s old", "proc")]
    d, y, pos = chain(R, 205, 575, 370, 200, 12, bus=1); n = lambda *a: d.box(*a); d.edge("b4", "b4s", "R", "L", t="Yes", lx=-.2, oy=-9)
    n("c1", "dec", 205, y, 370, 116, "Green ≥ 50 s? (≥ 75 s if this queue can clear by<br>75 s and nobody else has waited over 90 s)"); d.edge("b4", "c1", t="No", lx=-.2, ox=16); y1 = y; y += 142
    n("c2", "dec", 205, y, 370, 104, "Another road has waited over 120 s?"); d.edge("c1", "c2", t="No", lx=-.2, ox=16); y2 = y; y += 130
    n("c3", "dec", 205, y, 370, 116, "Queue under 0.25 vehicle and none arriving,<br>exit blocked for 3 s, or no flow for 3 s?"); d.edge("c2", "c3", t="No", lx=-.2, ox=16); y3 = y; y += 142
    n("c3s", "proc", 205, y, 200, 40, "Keep the green"); d.edge("c3", "c3s", t="No", lx=-.2, ox=16); y4 = y
    n("p1", "key", 575, y1 + 27, 200, 62, "End the green. After the<br>maximum green, this road<br>cannot be chosen again"); n("p2", "key", 575, y2 + 6, 200, 92, "Choose the next road:<br>1. longest wait over 120 s<br>2. else unserved over 150 s<br>3. else the highest score S"); n("p3", "dec", 575, y3 + 8, 200, 100, "Same road<br>as now?"); n("p4", "proc", 575, y4, 200, 40, "Start 3 s of yellow")
    d.edge("c1", "p1", "R", "L", t="Yes", lx=-.2, oy=-9)
    for a, yy in (("c2", y2 + 52), ("c3", y3 + 58)): d.edge(a, "p1", "R", (0, .8), [(430, yy), (430, y1 + 27 + 49.6)] if a == "c3" else [(430, yy), (430, y1 + 76.6)], "Yes", -.93, 0, -9)
    d.edge("p1", "p2"); d.edge("p2", "p3"); d.edge("p3", "p4", t="No", lx=-.2, ox=16); d.edge("p3", "c3s", (0, .5), (.8, 0), [(265, y3 + 128), (265, y3 + 128)] if False else [(460, y3 + 58), (460, y4 - 12), (265, y4 - 12)], "Yes", -.93, 0, -9)
    y = y4 + 72; n("o", "io", 390, y, 420, 46, "Send the signals. Never two greens together.<br>Update the timers and wait for the next second"); d.edge("c3s", "o", "B", (.06, 0), [(205, y4 + 40)]) ; d.edge("p4", "o", "B", (.94, 0), [(575, y4 + 40)])
    for i, k, yy, h, side in pos:
        if side: d.edge(i + "s", "o", "R", "R", [(700, yy + h / 2), (700, y + 23)])
    return model(d, 715, int(y + 60))


def loop():
    d = D(); b = lambda a, c: f"<b>{a}</b><br>{c}"
    d.box("s", "base", 130, 20, 220, 84, b("SUMO", "RESCO map, corridor or<br>two-way SITRA Junction<br>moves all vehicles by 1 s")); d.box("br", "proc", 440, 20, 240, 84, b("sumo_bridge.py", "counts queue, arrivals,<br>departures and exit fill of<br>every movement")); d.box("ln", "proc", 750, 20, 220, 84, b("sumo_link.m", "MATLAB: py module<br>Octave: two pipes"))
    d.box("c", "key", 750, 160, 220, 84, b("ictm_general.m", "or Webster, Actuated,<br>MaxPressure<br>one copy for each signal")); d.box("p", "io", 440, 160, 240, 84, b("One code per signal", "green, amber or all red,<br>and the phase")); d.box("ck", "proc", 130, 160, 220, 84, b("Set the signals", "3 s amber, 2 s all red,<br>conflicts checked with<br>SUMO's own table"))
    d.edge("s", "br", "R", "L"); d.edge("br", "ln", "R", "L"); d.edge("ln", "c"); d.edge("c", "p", "L", "R"); d.edge("p", "ck", "L", "R"); d.edge("ck", "s", "T", "B")
    d.box("e", "lose", 440, 290, 500, 50, "At the end: delay = time loss + departure delay, averaged over all<br>vehicles, also those that have not finished"); d.edge("ck", "e", "B", "L", [(130, 315)], "last second", -.55, 0, 0); return model(d, 880, 355)


def phases():
    d = D(); d.box("t", "term", 370, 10, 700, 34, "Two-way SITRA Junction: 4 roads in, 4 roads out, 12 movements, left-hand traffic")
    A = [("SW: Avinashi Road<br>from Hope College",), ("NE: Avinashi Road<br>from Goldwins",), ("N: Kurumbapalayam<br>Road",), ("S: Airport Road",)]
    B = ["SW + NE<br>straight and left", "SW + NE<br>right", "N + S<br>straight and left", "N + S<br>right"]
    d.box("la", "lose", 70, 74, 100, 64, "<b>Plan A</b><br>one road at<br>a time"); d.box("lb", "lose", 70, 180, 100, 64, "<b>Plan B</b><br>opposite roads<br>together")
    for r, (Y, T, k) in enumerate(((74, [a[0] for a in A], "base"), (180, B, "key"))):
        for i, t in enumerate(T): d.box(f"{r}{i}", k, 205 + 155 * i, Y, 130, 64, f"<b>{i + 1}</b> {t}".replace("N: Kurumbapalayam<br>Road", "N: Sitra-Kurumba-<br>palayam Road"))
        for i in range(3): d.edge(f"{r}{i}", f"{r}{i + 1}", "R", "L")
    d.box("n", "proc", 370, 276, 700, 50, "Between two phases: 3 s amber and 2 s all red. The order above is used by the fixed signal;<br>ICTM-Tetris and MaxPressure may choose any phase next. SUMO's table finds no conflicting greens."); return model(d, 740, 340)


def power():
    d = D(); b = lambda a, c: f"<b>{a}</b><br>{c}"; X = [95, 270, 445, 620, 795]
    for i, (k, t) in enumerate((("base", b("48 V DC supply", "replaces mains,<br>transformer, bridge")), ("proc", b("DC link", "2200 µF<br>steady input")), ("proc", b("Buck converter", "switch, diode,<br>2 mH coil")), ("proc", b("24 V bus", "3300 µF, damper<br>1 Ω + 4.7 mF")), ("proc", b("3 lamp switches", "10 V gate drive<br>10 Ω gate resistor")))): d.box(f"p{i}", k, X[i], 20, 140, 74, t)
    for i in range(4): d.edge(f"p{i}", f"p{i + 1}", "R", "L")
    d.box("l", "base", 970, 20, 130, 74, b("3 lamps", "24 Ω each,<br>1 A at 24 V")); d.edge("p4", "l", "R", "L")
    d.box("pi", "key", 445, 150, 170, 74, b("PI control + PWM", "keeps 24 V,<br>10 kHz, duty ≤ 0.95")); d.edge("p3", "pi", "B", "R", [(620, 187)], "bus voltage", -.55, 38, 0); d.edge("pi", "p2", "T", "B", t="duty", lx=0, ox=20)
    d.box("pr", "key", 795, 150, 210, 74, b("Interlock and protection", "at most one green;<br>off above 2 A or below 18 V")); d.edge("pr", "p4", "T", "B", t="gates", lx=0, ox=22); d.edge("l", "pr", "B", "R", [(970, 187)], "lamp current", -.3, 0, 0)
    d.box("tc", "io", 795, 262, 210, 44, "Green commands g1, g2, g3"); d.edge("tc", "pr", "T", "B"); d.box("n", "lose", 270, 262, 480, 44, "All values are placeholders from S5_physical_params.m,<br>not selected parts"); return model(d, 1045, 320)


if __name__ == "__main__":
    from playwright.sync_api import sync_playwright
    F = {"ictm_tetris_full": [("Measure and score", algo1()), ("Decide", algo2())], "matlab_sumo_loop": [("Loop", loop())], "two_way_phases": [("Phases", phases())], "power_path_dc": [("DC power path", power())]}
    mx = os.path.abspath(sys.argv[1]); open(f"{mx}/r.html", "w").write(HTML)
    with sync_playwright() as p:
        c = "/opt/pw-browsers/chromium"; br = p.chromium.launch(executable_path=c if os.path.exists(c) else None)
        for n, pg in F.items():
            open(f"{OUT}/{n}.drawio", "w").write('<mxfile host="app.diagrams.net">' + "".join(f'<diagram id="p{i}" name="{t}">{g}</diagram>' for i, (t, (g, _, _)) in enumerate(pg)) + "</mxfile>")
            for i, (_, (g, w, h)) in enumerate(pg):
                q = br.new_page(viewport=dict(width=w, height=h), device_scale_factor=2); q.on("pageerror", lambda e: print("ERR", e)); q.goto(f"file://{mx}/r.html"); fit = q.evaluate("x=>draw(x)", g)
                print(n, i + 1, "text outside its shape:", [z for z in fit if z[1] > 1]); q.wait_for_timeout(200); q.screenshot(path=f"{OUT}/{n}{'_' + str(i + 1) if len(pg) > 1 else ''}.png")
