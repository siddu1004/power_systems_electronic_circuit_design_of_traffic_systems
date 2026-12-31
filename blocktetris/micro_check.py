"""Does the capacitor model behave like single vehicles?  Same arrivals and same greens in the circuit model and in SUMO.

python -m blocktetris.micro_check OUT.npz
Only the discharge headway of the SUMO drivers is set (one saturated queue per approach, so that it matches the assumed capacity).
Everything else in SUMO (car following, reaction, start-up, braking at yellow) keeps its default value and is not fitted to the queues.
"""
import os, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import sumo
sys.path.insert(0, os.path.join(sumo.SUMO_HOME, "tools"))
from . import bench_versions as V, sitra_bench as B

LANES, CAP, L, WARM = (2, 1, 1), (.65, .35, .25), 900., 120
BIN = os.path.join(sumo.SUMO_HOME, "bin")


def net(d):
    open(f"{d}/n.nod.xml", "w").write('<nodes><node id="J" x="0" y="0" type="traffic_light"/>' + "".join(f'<node id="i{b}" x="{x}" y="{y}"/><node id="o{b}" x="{-x / 3}" y="{-y / 3}"/>' for b, (x, y) in enumerate(((-L, -60), (0, L), (L, -60)))) + "</nodes>")
    open(f"{d}/e.edg.xml", "w").write("<edges>" + "".join(f'<edge id="a{b}" from="i{b}" to="J" numLanes="{LANES[b]}" speed="13.9"/><edge id="d{b}" from="J" to="o{b}" numLanes="{LANES[b]}" speed="13.9"/>' for b in range(3)) + "</edges>")
    open(f"{d}/c.con.xml", "w").write("<connections>" + "".join(f'<connection from="a{b}" to="d{b}" fromLane="{k}" toLane="{k}"/>' for b in range(3) for k in range(LANES[b])) + "</connections>")
    subprocess.run([f"{BIN}/netconvert", "-n", f"{d}/n.nod.xml", "-e", f"{d}/e.edg.xml", "-x", f"{d}/c.con.xml", "-o", f"{d}/net.xml", "--no-turnarounds", "--no-warnings"], check=True, stdout=subprocess.DEVNULL)


def micro(cnt, act, q0, tau, seed=1):
    """cnt[t, b] vehicles reaching the stop line area at t, act[t] = 0 (yellow) or 1..3. Returns the queue of each approach per second."""
    import libsumo as T
    with tempfile.TemporaryDirectory() as d:
        net(d); tt = L / 13.9; rows = []
        for b in range(3):
            rows += [(0. + 2 * k / LANES[b], b) for k in range(int(q0[b]))] + [(WARM + t - tt + (k + .5) / cnt[t, b], b) for t in range(len(cnt)) for k in range(int(cnt[t, b]))]
        rows.sort()
        open(f"{d}/r.rou.xml", "w").write("<routes>" + "".join(f'<vType id="v{b}" tau="{tau[b]}"/><route id="r{b}" edges="a{b} d{b}"/>' for b in range(3)) + "".join(f'<vehicle id="{i}" type="v{b}" route="r{b}" depart="{t:.2f}" departLane="best" departSpeed="max"/>' for i, (t, b) in enumerate(rows)) + "</routes>")
        T.start([f"{BIN}/sumo", "-n", f"{d}/net.xml", "-r", f"{d}/r.rou.xml", "--step-length", "0.5", "--seed", str(seed), "--no-step-log", "--no-warnings", "--time-to-teleport", "-1", "--collision.action", "none"])
        links = [int(l[0][0][1]) for l in T.trafficlight.getControlledLinks("J")]; n = len(cnt); out = np.zeros((n, 3)); gone = [0] * 3; seen = set(); last = 0
        for s in range(WARM + n):
            g = act[s - WARM] if s >= WARM else 0
            if g: last = g
            T.trafficlight.setRedYellowGreenState("J", "".join("G" if b + 1 == g else "y" if g == 0 and b + 1 == last and s >= WARM else "r" for b in links))
            if s >= WARM: out[s - WARM] = np.asarray(q0[:3]) + (cnt[:s - WARM].sum(0)) - gone
            T.simulationStep(); T.simulationStep()
            for b in range(3):
                for v in T.edge.getLastStepVehicleIDs(f"d{b}"):
                    if v not in seen: seen.add(v); gone[b] += 1
        T.close()
    return out


def headway(b):
    """Reaction time that gives the assumed capacity in a saturated queue."""
    best = None
    for tau in np.arange(1., 4.01, .1):
        c = np.zeros((150, 3)); q0 = [0] * 3; q0[b] = 60; q = micro(c, np.full(150, b + 1), q0, [tau] * 3)[:, b]
        s = (q[20] - q[60]) / 40; e = abs(s - CAP[b])
        if best is None or e < best[0]: best = (e, tau, s)
    return best[1:]


def case(a):
    c, i, sd, tau = a; s = B.scenarios()[i]; t, r, n = B.make_arrivals(s["f"], s["T"], s["stoch"], sd); r, n = B.apply_demand(t, r, n, s["events"]); act = []
    k = B.CTRLS["SITRA"] if c == "SITRA" else V.controller("final")
    def w(*x):
        o = k(*x); act.append(o if not isinstance(o, tuple) else o[0]); return o
    B.CTRLS["_m"] = w; R = B.simulate("_m", t, r, n, s["q0"], s["events"])
    if not s["stoch"]: n = np.diff(np.floor(np.vstack([np.zeros(3), np.cumsum(n, 0)]) + 1e-9), axis=0)
    return a[:3], R["qH"][:, :3], micro(n, np.array(act), s["q0"], tau, sd + 1), np.array(act)


if __name__ == "__main__":
    with ProcessPoolExecutor(3) as ex:
        h = list(ex.map(headway, range(3))); print("reaction time and discharge:", h); tau = [x[0] for x in h]
        jobs = [(c, i, sd, tau) for c in ("SITRA", "ICTM") for i in range(8) for sd in ((201, 202, 203) if i != 5 else (0,))]; res = {}
        for (c, i, sd), q, m, act in ex.map(case, jobs):
            res[f"{c}_{i + 1}_{sd}_circuit"], res[f"{c}_{i + 1}_{sd}_sumo"], res[f"{c}_{i + 1}_{sd}_act"] = q, m, act; a, b = q.sum(1), m.sum(1)
            print(f"{c} T{i + 1} {sd}: mean queue circuit {a.mean():6.2f} sumo {b.mean():6.2f}  r = {np.corrcoef(a, b)[0, 1]:.3f}  mean |diff| {abs(a - b).mean():.2f}")
    np.savez_compressed(sys.argv[1], tau=tau, sat=[x[1] for x in h], **res)
