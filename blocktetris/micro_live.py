"""SITRA Junction with single vehicles: the eight controllers decide live on a SUMO model of the junction.

python -m blocktetris.micro_live OUT.npz [SEEDS]
Tests T1-T8 and T11-T14 (T9 and T10 change a road capacity, which this SUMO model does not do).  SUMO set-up as in micro_check.py.
The ports of SOTL, Cycle MP and capacity-aware back-pressure (baselines/bl_ctrl_*.m) are first checked against the stored MATLAB results.
"""
import os, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from . import bench_versions as V, sitra_bench as B, micro_check as M

B.P["act"]["maxGreen"] = 50
NAMES = ["SITRA", "Webster", "Actuated", "MaxPressure", "SOTL", "CycleMP", "CapBP", "ICTMTetris"]
RUN = [0, 1, 2, 3, 4, 5, 6, 7, 10, 11, 12, 13]
Y = B.YELLOW


def sotl(t, q, info, st):
    st = st or dict(ph=0, mode="g", timer=0., nxt=0, k=np.zeros(3)); qa = q[:3]
    if st["mode"] == "y" and st["timer"] >= Y: st["ph"] = st["nxt"]; st["k"][st["ph"]] = 0; st["mode"] = "g"; st["timer"] = 0.
    red = np.ones(3, bool)
    if st["mode"] == "g": red[st["ph"]] = False
    st["k"][red] += qa[red]
    if st["mode"] == "g" and st["timer"] >= 10:
        k = st["k"].copy(); k[st["ph"]] = -np.inf; c = int(np.argmax(k)); qg = qa[st["ph"]]
        if (k[c] >= 1500 and not .5 < qg <= 3) or (qg < .5 and qa[c] >= .5): st.update(nxt=c, mode="y", timer=0.)
    a = st["ph"] + 1 if st["mode"] == "g" else 0; st["timer"] += 1; return a, st


def cyclemp(t, q, info, st):
    st = st or dict(idx=0, mode="y", timer=Y, green=np.zeros(3))
    if st["mode"] == "y" and st["timer"] >= Y:
        if st["idx"] in (0, 3):
            w = np.maximum(B.CAP[:3] * (q[:3] - q[3]), 0); st["green"] = CMP_MIN + (CMP_C - 3 * Y - 3 * CMP_MIN) * (w / w.sum() if w.sum() > 0 else np.ones(3) / 3); st["idx"] = 0
        st["idx"] += 1; st["mode"] = "g"; st["timer"] = 0.
    if st["mode"] == "g" and st["timer"] >= st["green"][st["idx"] - 1]: st["mode"] = "y"; st["timer"] = 0.
    a = st["idx"] if st["mode"] == "g" else 0; st["timer"] += 1; return a, st


def capbp(t, q, info, st):
    st = st or dict(ph=0, mode="g", timer=0., nxt=0)
    if st["mode"] == "y" and st["timer"] >= Y: st.update(ph=st["nxt"], mode="g", timer=0.)
    if st["mode"] in "gh" and st["timer"] >= CBP["slot"]:
        qa = q[:3]; w = B.CAP[:3] * (np.minimum(qa, CBP["storage"]) / CBP["storage"] - min(q[3], CBP["q4"]) / CBP["q4"]); b = int(np.argmax(w)); none = (qa < CBP["on"]).all()
        if w[b] <= 0 or none:
            if not (none and st["mode"] == "g"): st["mode"] = "h"
        elif st["mode"] == "h" or b != st["ph"]: st.update(nxt=b, mode="y")
        st["timer"] = 0.
    a = st["ph"] + 1 if st["mode"] == "g" else 0; st["timer"] += 1; return a, st


def config():
    import re
    s = open(os.path.join(os.path.dirname(__file__), "..", "baselines", "bl_config.m")).read(); g = lambda k: float(re.search(rf"^p\.{re.escape(k)}\s*=\s*([\d.]+)", s, re.M)[1])
    def first(*k):
        for x in k:
            try: return g(x)
            except TypeError: pass
        raise KeyError(k)
    ref = lambda k, alt: first(k, alt)
    return g("cmp.cycle"), g("cmp.minGreen"), dict(slot=g("cbp.slot"), on=g("cbp.queueOn"), storage=ref("cbp.storage", "ictm.storage"), q4=ref("cbp.q4Cap", "ictm.q4Cap"))


CMP_C, CMP_MIN, CBP = config()
B.CTRLS.update(SOTL=sotl, CycleMP=cyclemp, CapBP=capbp)


def ctrl(n): return V.controller("final") if n == "ICTMTetris" else B.CTRLS[n]


def demand(i, sd):
    s = B.scenarios()[i]; t, r, n = B.make_arrivals(s["f"], s["T"], s["stoch"], sd); r, n = B.apply_demand(t, r, n, s["events"]); return s, t, r, n


def bench(a):
    n, i, sd = a; s, t, r, c = demand(i, sd); B.CTRLS["_c"] = ctrl(n); return a, B.metrics(B.simulate("_c", t, r, c, s["q0"], s["events"]))["avgDelay"]


def live(a):
    import libsumo as T
    n, i, sd, tau = a; s, t, r, c = demand(i, sd); design = r.mean(0); W, L = M.WARM, M.L
    v = c if s["stoch"] else np.diff(np.floor(np.vstack([np.zeros(3), np.cumsum(c, 0)]) + 1e-9), axis=0)
    f, st, plant, q0 = ctrl(n), None, B.Plant(s["events"]), s["q0"]; N = len(t); H = np.zeros((N, 4)); gone = np.zeros(3); seen = set(); q4 = 0.; last = 0
    with tempfile.TemporaryDirectory() as d:
        M.net(d); rows = [(2. * k / M.LANES[b], b) for b in range(3) for k in range(int(q0[b]))] + [(W + x - L / 13.9 + (k + .5) / v[x, b], b) for b in range(3) for x in range(N) for k in range(int(v[x, b]))]; rows.sort()
        open(f"{d}/r.rou.xml", "w").write("<routes>" + "".join(f'<vType id="v{b}" tau="{tau[b]}"/><route id="r{b}" edges="a{b} d{b}"/>' for b in range(3)) + "".join(f'<vehicle id="{j}" type="v{b}" route="r{b}" depart="{x:.2f}" departLane="best" departSpeed="max"/>' for j, (x, b) in enumerate(rows)) + "</routes>")
        T.start([f"{M.BIN}/sumo", "-n", f"{d}/net.xml", "-r", f"{d}/r.rou.xml", "--step-length", "0.5", "--seed", str(sd + 1), "--no-step-log", "--no-warnings", "--time-to-teleport", "-1", "--collision.action", "none"])
        links = [int(l[0][0][1]) for l in T.trafficlight.getControlledLinks("J")]; cum = np.vstack([np.zeros(3), np.cumsum(v, 0)])
        for x in range(-W, N):
            g = 0; new = 0
            if x >= 0:
                q = np.r_[np.maximum(0, q0[:3] + cum[x] - gone), q4]; H[x] = q
                g, st = f(t[x], plant.sensor(q, t[x]), dict(rate=r[x], design=design, vehPrev=v[x - 1] if x else np.zeros(3)), st); g = plant.active_eff(g, t[x])
                if g: last = g
            T.trafficlight.setRedYellowGreenState("J", "".join("G" if b + 1 == g else "y" if x >= 0 and g == 0 and b + 1 == last else "r" for b in links)); T.simulationStep(); T.simulationStep()
            for b in range(3):
                for k in T.edge.getLastStepVehicleIDs(f"d{b}"):
                    if k not in seen: seen.add(k); gone[b] += 1; new += 1
            q4 = max(0, q4 + new - min(.45, q4))
        T.close()
    return a[:3], H[:, :3].sum() / (v.sum()), H.astype("float32")


if __name__ == "__main__":
    Z = np.load(os.path.join(os.path.dirname(__file__), "..", "Report", "ICTM_Tetris_Short_Paper", "data", "bench_T1_T14_rerun.npz")); ix = [list(Z["names"]).index(n) for n in NAMES]; U = Z["unseen"][:, ix]
    ns = int(sys.argv[2]) if len(sys.argv) > 2 else 10; sd = range(201, 201 + ns)
    with ProcessPoolExecutor(3) as ex:
        X = np.full((14, 8, 10), np.nan)
        for (n, i, s), d in ex.map(bench, [(n, i, s) for n in NAMES for i in range(14) for s in range(201, 211)], chunksize=20): X[i, NAMES.index(n), s - 201] = d
        print("largest difference to the stored results (s):", dict(zip(NAMES, abs(X.mean(2) - U).max(0).round(4))))
        tau = [h[0] for h in ex.map(M.headway, range(3))]; D = np.full((14, 8, ns), np.nan); R = {}
        for (n, i, s), d, H in ex.map(live, [(n, i, s, tau) for n in NAMES for i in RUN for s in sd], chunksize=4):
            D[i, NAMES.index(n), s - 201] = d
            if s == 201: R[f"H_{i + 1}_{n}"] = H
    np.set_printoptions(precision=1, suppress=True, linewidth=200); print(NAMES); print(D.mean(2)[RUN]); print("mean live  ", D.mean(2)[RUN].mean(0)); print("mean circuit", U[RUN].mean(0)); print("best:", [NAMES[k] for k in D.mean(2)[RUN].argmin(1)])
    np.savez_compressed(sys.argv[1], names=NAMES, tests=np.array(RUN) + 1, delay=D, circuit=U, **R)
