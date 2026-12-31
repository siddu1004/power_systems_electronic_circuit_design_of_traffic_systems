"""Passes data between MATLAB (or Octave) and SUMO.  No control decision is taken here.

start(json) -> layout (json);  step(codes) -> numbers as text;  finish() -> results (json)
Code per signal: k = green of phase k, 100+k = amber before phase k, 200+k = all red before phase k, 0 = leave the map's own program.
step() returns, for all movements: queue, new arrivals, departures, exit fill, standing vehicles on the exit.
A vehicle joins the queue of its movement when it is within 60 m of the stop line or stands before it, and leaves when it passes.
So queue(t) = queue(t-1) + arrivals - departures holds exactly.  Pipe use: python3 sumo_bridge.py IN OUT
"""
import json, os, subprocess, sys, tempfile, zipfile
if os.name == "nt":
    _NO_WIN = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
    _orig_popen = subprocess.Popen
    class _HiddenPopen(_orig_popen):
        def __init__(self, *args, **kwargs):
            kwargs["creationflags"] = kwargs.get("creationflags", 0) | _NO_WIN
            super().__init__(*args, **kwargs)
    subprocess.Popen = _HiddenPopen
import xml.etree.ElementTree as ET
import numpy as np
import sumo
try: import libsumo as T
except ImportError: import traci as T
BIN = os.path.join(sumo.SUMO_HOME, "bin"); VIEW = 60.
MAPS = {"cologne1": 25200, "cologne3": 25200, "cologne8": 25200, "ingolstadt1": 57600, "ingolstadt7": 57600, "ingolstadt21": 57600, "grid4x4": 0, "arterial4x4": 0}
# ---- two-way SITRA Junction: lanes from OpenStreetMap; positions simplified; left-hand traffic (lane 0 = kerb side)
ARMS = {"SW": (3, -460, -195), "NE": (3, 460, 195), "N": (2, -60, 495), "S": (2, 60, -495)}
TURN = {"SW": dict(L="N", T="NE", R="S"), "NE": dict(L="S", T="SW", R="N"), "N": dict(L="NE", T="S", R="SW"), "S": dict(L="SW", T="N", R="NE")}
PLAN = {"A": [[(a, t) for t in "LTR"] for a in ARMS], "B": [[("SW", "L"), ("SW", "T"), ("NE", "L"), ("NE", "T")], [("SW", "R"), ("NE", "R")], [("N", "L"), ("N", "T"), ("S", "L"), ("S", "T")], [("N", "R"), ("S", "R")]]}
X = {}


def sitra_net(d):
    n = '<nodes><node id="J" x="0" y="0" type="traffic_light"/>' + "".join(f'<node id="i{a}" x="{x}" y="{y}"/><node id="o{a}" x="{x}" y="{y + .1}"/>' for a, (_, x, y) in ARMS.items()) + "</nodes>"
    e = "<edges>" + "".join(f'<edge id="{a}_in" from="i{a}" to="J" numLanes="{k}" speed="11.1"/><edge id="{a}_out" from="J" to="o{a}" numLanes="{k}" speed="11.1"/>' for a, (k, _, _) in ARMS.items()) + "</edges>"
    c = "<connections>"
    for a, (k, _, _) in ARMS.items():
        for t, b in TURN[a].items():
            kb = ARMS[b][0]; L = {"L": [(0, 0)], "R": [(k - 1, kb - 1)], "T": [(i, i) for i in range(k - 1)]}[t]
            c += "".join(f'<connection from="{a}_in" to="{b}_out" fromLane="{i}" toLane="{j}"/>' for i, j in L)
    for f, s in (("n.nod.xml", n), ("e.edg.xml", e), ("c.con.xml", c + "</connections>")): open(f"{d}/{f}", "w").write(s)
    subprocess.run([f"{BIN}/netconvert", "-n", f"{d}/n.nod.xml", "-e", f"{d}/e.edg.xml", "-x", f"{d}/c.con.xml", "-o", f"{d}/net.xml", "--lefthand", "--no-turnarounds", "--no-warnings"], check=True, stdout=subprocess.DEVNULL)
    return f"{d}/net.xml"


def sitra_routes(d, cfg):
    """Random arrivals (one draw per second and movement).  cfg['demand']: [[arm, turn, veh/h], ...]; cfg['surge']: [arm, start, end, factor]"""
    r = np.random.default_rng(cfg["seed"]); v = []; H = cfg["horizon"]
    for a, t, q in [(k['arm'], k['movement'], k['veh_per_hour']) if isinstance(k, dict) else k for k in cfg["demand"]]:
        p = np.full(H, q / 3600.); s = cfg.get("surge")
        if s and s[0] == a: p[int(s[1]):int(s[2])] *= s[3]
        v += [(float(x + r.random()), a, t) for x in np.nonzero(r.random(H) < p)[0]]
    v.sort(); open(f"{d}/r.rou.xml", "w").write("<routes>" + "".join(f'<route id="{a}{t}" edges="{a}_in {b}_out"/>' for a in ARMS for t, b in TURN[a].items()) + "".join(f'<vehicle id="{i}" route="{a}{t}" depart="{x:.2f}" departLane="best" departSpeed="max"/>' for i, (x, a, t) in enumerate(v)) + "</routes>")
    return f"{d}/r.rou.xml"


def start(text):
    c = json.loads(text); X.clear(); X["tmp"] = tempfile.TemporaryDirectory(); d = X["tmp"].name; m = c["map"]
    X["map"] = m; X["teleports"] = 0
    if m == "sitra2":
        net, rou, b = sitra_net(d), sitra_routes(d, c), 0
        cmd = [f"{BIN}/sumo", "-n", net, "-r", rou, "--tripinfo-output", f"{d}/trip.xml", "--seed", str(c["seed"]), "--no-warnings", "true", "--no-step-log", "true", "--time-to-teleport", "-1", "--extrapolate-departpos", "true",
               "--tripinfo-output.write-unfinished", "true", "--tripinfo-output.write-undeparted", "true", "--eager-insert", "true", "--begin", str(b), "--end", str(b + c["horizon"])]
    elif m in ("peelamedu", "city"):
        base_d = c.get("dir") or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "sumo", m)
        scale = float(c.get("scale", 0.07 if m == "peelamedu" else 0.03))
        net = os.path.join(base_d, "net_act.net.xml" if c.get("actuated") else "net.net.xml")
        rou = os.path.join(base_d, f"routes_s{c['seed']}_x{scale:g}.rou.xml")
        add = os.path.join(base_d, "vtypes.add.xml")
        H = int(c.get("horizon", 5400))
        X["rou"] = rou; X["horizon"] = H
        cmd = [f"{BIN}/sumo", "-n", net, "-r", rou, "--additional-files", add, "--tripinfo-output", f"{d}/trip.xml", "--tripinfo-output.write-unfinished", "true",
               "--time-to-teleport", "300", "--seed", str(c["seed"]), "--no-warnings", "true", "--no-step-log", "true", "--end", str(H)]
    else:
        env = f"{c['resco']}/resco_benchmark/environments/{m}"; net, b = f"{env}/{m}.net.xml", MAPS[m]; rou = f"{env}/{m}.rou.xml"
        if m in ("grid4x4", "arterial4x4"):
            rou = f"{d}/r.rou.xml"; z = zipfile.ZipFile(f"{env}/{m}.zip"); open(rou, "wb").write(z.read(next(n for n in z.namelist() if n.endswith(f"{m}_{c['seed']}.rou.xml"))))
        if c.get("actuated"):
            from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1])); from blocktetris.resco_benchmark import actuated_net
            actuated_net(net, f"{d}/act.net.xml"); net = f"{d}/act.net.xml"
        cmd = [f"{BIN}/sumo", "-n", net, "-r", rou, "--tripinfo-output", f"{d}/trip.xml", "--seed", str(c["seed"]), "--no-warnings", "true", "--no-step-log", "true", "--time-to-teleport", "-1", "--extrapolate-departpos", "true",
               "--tripinfo-output.write-unfinished", "true", "--tripinfo-output.write-undeparted", "true", "--eager-insert", "true", "--begin", str(b), "--end", str(b + c["horizon"])]
    X["trip"] = f"{d}/trip.xml"; X["net"] = net
    T.start(cmd)
    X.update(tls=[], mv={}, exits=[], member={}); out = []
    for tid in T.trafficlight.getIDList():
        L = T.trafficlight.getControlledLinks(tid); e = lambda l: l.rsplit("_", 1)[0]; mv = []; key = {}
        for i, l in enumerate(L):
            if not l: continue
            k = (e(l[0][0]), e(l[0][1]))
            if k not in key: key[k] = len(X["exits"]); X["exits"].append(k[1]); mv.append([key[k], k[0], k[1]])
            X["mv"][tid, i] = key[k]
        if m == "sitra2": G = ["".join("G" if any(l[0][0].startswith(a + "_in") and l[0][1].startswith(TURN[a][t] + "_out") for a, t in p) else "r" for l in L) for p in PLAN[c["plan"]]]
        else: G = list(dict.fromkeys(p.state for p in T.trafficlight.getAllProgramLogics(tid)[0].phases if "y" not in p.state.lower() and "g" in p.state.lower()))
        if not mv or not G: continue
        P = [[int(any(s[i] in "Gg" and X["mv"].get((tid, i)) == g[0] for i in range(len(L)))) for g in mv] for s in G]
        X["tls"].append(dict(id=tid, G=G, last=G[0])); out.append(dict(id=tid, first=mv[0][0] + 1, n=len(mv), P=[x for p in P for x in p], nP=len(G), names=[f"{g[1]}>{g[2]}" for g in mv]))
    return json.dumps(dict(tls=out, n=len(X["exits"]), conflicts=conflicts()))


def conflicts():
    """Number of green pairs with priority ('G') that cross each other in any phase, from SUMO's own conflict table."""
    import sumolib
    N = sumolib.net.readNet(X["net"]); bad = 0
    for t in X["tls"]:
        ln = {}
        for c in N.getTLS(t["id"]).getConnections(): ln.setdefault(c[2], []).append((c[0], c[1]))
        for s in t["G"]:
            on = [i for i, ch in enumerate(s) if ch == "G" and i in ln]
            for a in on:
                for b in on:
                    (fa, ta), (fb, tb) = ln[a][0], ln[b][0]; nd = fa.getEdge().getToNode()
                    if a < b and nd is fb.getEdge().getToNode():
                        ca = [c for c in fa.getOutgoing() if c.getToLane() is ta]; cb = [c for c in fb.getOutgoing() if c.getToLane() is tb]
                        if ca and cb and nd.areFoes(nd.getLinkIndex(ca[0]), nd.getLinkIndex(cb[0])): bad += 1
    return bad


def step(codes):
    for t, c in zip(X["tls"], codes):
        c = int(c)
        if c == 0: continue
        if c < 100: s = t["last"] = t["G"][c - 1]
        else:
            nx = t["G"][c % 100 - 1]; s = "".join(a if a in "Gg" and b in "Gg" else ("y" if c < 200 else "r") if a in "Gg" else "r" for a, b in zip(t["last"], nx))
        T.trafficlight.setRedYellowGreenState(t["id"], s)
    T.simulationStep()
    X["teleports"] = X.get("teleports", 0) + int(T.simulation.getStartingTeleportNumber())
    n = len(X["exits"]); q, a, d = np.zeros(n, int), np.zeros(n, int), np.zeros(n, int); old, new = X["member"], {}
    for v in T.vehicle.getIDList():
        nx = T.vehicle.getNextTLS(v)
        if not nx: continue
        g = X["mv"].get((nx[0][0], nx[0][1]))
        if g is None: continue
        if old.get(v) == g or nx[0][2] <= VIEW or (T.vehicle.getSpeed(v) < 1 and nx[0][2] <= 250): new[v] = g; q[g] += 1
    for v, g in new.items():
        if old.get(v) != g: a[g] += 1
    for v, g in old.items():
        if new.get(v) != g: d[g] += 1
    X["member"] = new; E = {e: (min(1., T.edge.getLastStepOccupancy(e) / 100 * 1.35), T.edge.getLastStepHaltingNumber(e)) for e in set(X["exits"])}
    return " ".join(map(str, [*q, *a, *d])) + " " + " ".join(f"{E[e][0]:.4f}" for e in X["exits"]) + " " + " ".join(str(E[e][1]) for e in X["exits"])


def finish():
    T.close()
    tel = int(X.get("teleports", 0))
    if X.get("map") in ("peelamedu", "city"):
        tl, waits, arrived, seen = [], [], 0, set()
        H = X["horizon"]
        for _, el in ET.iterparse(X["trip"]):
            if el.tag != "tripinfo" or el.get("id", "").startswith("_"):
                continue
            seen.add(el.get("id"))
            tl.append(float(el.get("timeLoss")) + float(el.get("departDelay")))
            waits.append(float(el.get("waitingTime")))
            if el.get("arrival", "-1") not in ("-1", "-1.00"):
                arrived += 1
            el.clear()
        for _, el in ET.iterparse(X["rou"]):
            if el.tag == "vehicle" and el.get("id") not in seen:
                dep = float(el.get("depart"))
                if dep < H:
                    tl.append(H - dep)
                    waits.append(H - dep)
            if el.tag == "vehicle":
                el.clear()
        X["tmp"].cleanup()
        return json.dumps(dict(delay=float(np.mean(tl)), vehicles=len(tl), finished=int(arrived), longest_wait=float(max(waits)) if waits else 0.0, teleports=tel))
    z = [(float(e.get("timeLoss")) + float(e.get("departDelay")), float(e.get("arrival")) >= 0, float(e.get("waitingTime"))) for e in ET.parse(X["trip"]).getroot().iter("tripinfo")]; X["tmp"].cleanup()
    return json.dumps(dict(delay=float(np.mean([a[0] for a in z])), vehicles=len(z), finished=int(sum(a[1] for a in z)), longest_wait=max(a[2] for a in z), teleports=tel))


if __name__ == "__main__":
    with open(sys.argv[1]) as i, open(sys.argv[2], "w") as o:
        for l in i:
            k, _, r = l.strip().partition(" "); o.write((start(r) if k == "start" else step(r.split()) if k == "step" else finish()) + "\n "); o.flush()   # the extra space: Octave reads one character past the line end
            if k == "finish": break
