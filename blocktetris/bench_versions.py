"""Every Tetris version, v1 to final, on the SITRA test bench (T1-T14).

Until now only v3, v13, v14 and the final version had been run on this bench; the
others were judged on city networks. Here each version keeps the decision rules it
had, with the same limits for all: 10 s minimum green, 40 s maximum, 3 s yellow
(final: 50 s, its own setting). Sources of the rules:
  v1, v2     params.V1 / V2 and controllers.BlockTetris
  v3         sitra_bench.BlockTetrisSITRA (unchanged)
  v4 - v6    v3 core + Kalman estimator + predictive relay
  v7 - v12   sumo_experiments.BT_V7F ... BT_V12B
  v13, v14, final   baselines/bl_ctrl_ictm_tetris.m (ported line by line)
One junction has no neighbours, so these parts have nothing to act on: look-ahead over
three roads (v4), rebuilding a blind junction from its neighbours (v5), 60 m camera
view (v6, the bench camera sees the whole queue), rerouting (v9), signals off (v10).

    python -m blocktetris.bench_versions OUT.npz      # about 2 min on 4 cores
"""
import math
import sys
from collections import deque
from multiprocessing import Pool

import numpy as np

from . import sitra_bench as B

NAN = math.nan
W = 0.4                                   # weight units per car
FULL = dict(gmin=10., gmax=40., low=.2, rateScore=True, plannedEnd=False, rolling=False, estimator="v3", score="v3",
            adaptR=False, clearExt=False, mp=0., special=True, predRelay=True, area=True, adaptGmin=True, alert=True,
            police=True, faultDetect=True, platoonHold=True, learnTau=True, guard=True, dyn=False)
V13 = FULL
V14 = dict(V13, adaptR=True, clearExt=True)
FINAL = dict(V14, gmax=50., low=.1)
V4 = dict(FULL, estimator="kalman", special=False, area=False, adaptGmin=False, alert=False, police=False, guard=False)
V7 = dict(FULL, low=.5, rateScore=False, plannedEnd=True, rolling=True, estimator="raw", score="city", special=False,
          predRelay=False, area=False, adaptGmin=False, alert=False, police=False, faultDetect=False,
          platoonHold=False, learnTau=False)
V8 = dict(V7, mp=.25)
V9 = dict(V7, dyn=True, alert=True)
V10 = dict(V9, adaptGmin=True, area=True)
V11 = dict(V10, estimator="kalman")
V12 = dict(V11, dyn=False, learnTau=True)
VERSIONS = {"v1": "v1", "v2": "v2", "v3": "core", "v4": V4, "v5": V4, "v6": V4, "v7": V7, "v8": V8, "v9": V9,
            "v10": V10, "v11": V11, "v12": V12, "v13": V13, "v14": V14, "final": FINAL}


class Full:
    """Port of bl_ctrl_ictm_tetris.m, with switches for the rules of v4 to v12."""

    def __init__(self, **o):
        self.o = o
        self.phase, self.mode, self.timer, self.next = 0, "green", 0., 0
        self.x, self.P, self.z, self.same = np.zeros(4), np.ones(4), None, np.zeros(4)
        self.dead, self.rej = np.zeros(4, bool), np.zeros(4)
        self.s, self.sRef, self.s4 = np.full(3, .5), np.full(3, .5), .45
        self.fPrev = self.rise = self.pex = 0.
        self.latched = self.em = self.spilled = self.specialOn = self.dark = self.alerted = self.pActive = False
        self.lim, self.lastInc, self.specialUntil = .85, -1e9, -1
        self.lastServ, self.waitSince = np.zeros(3), np.zeros(3)
        self.lev, self.tr, self.nu = np.full(3, .05), np.zeros(3), np.zeros(4)
        self.planned, self.gminJ, self.blockedRun = o["gmin"], NAN, 0
        self.noFlow, self.prevQb, self.lastMove, self.lastAlert = 0, None, 0, -1e9
        self.pq, self.officerAt, self.calm, self.free, self.jam = [], NAN, 0, 3, 0
        self.mu, self.var, self.fmu, self.fvar = np.zeros(3), np.zeros(3), 0., 0.

    def finish(self):
        a = self.phase + 1 if self.mode == "green" else 0
        self.timer += 1
        return a, None

    def go(self, n):
        if n != self.phase:
            self.next, self.mode, self.timer = n, "yellow", 0.

    def request(self, t):
        if math.isnan(self.officerAt) and not self.pq and self.o["police"]:
            self.pq = [t]

    def estimate(self, z, arr):
        o, xB = self.o, self.x.copy()
        srv = self.phase if self.mode == "green" else -1
        pred = self.x.copy(); pred[:3] += arr
        dm = np.zeros(4)
        if srv >= 0 and self.timer > 0 and self.noFlow == 0:
            dm[srv] = min(pred[srv], self.s[srv])
        pred -= dm
        pred[3] += dm[:3].sum(); pred[3] -= min(pred[3], self.s4)
        pred = np.clip(pred, 0, 60)
        lo = self.lev.copy()
        self.lev = .05 * arr + .95 * (self.lev + self.tr)
        self.tr = .01 * (self.lev - lo) + .99 * self.tr
        if o["estimator"] == "raw":
            self.x = z.copy()
        elif o["estimator"] == "v3":
            pv = xB.copy(); pv[:3] += arr
            if srv >= 0 and self.timer > 0:
                pv[srv] = max(0, pv[srv] - self.s[srv])
            if self.z is not None:
                hit = (np.abs(z - self.z) < 1e-9) & (np.append(arr > 0, False) | (z > .5))
                self.same = np.where(hit, self.same + 1, 0)
            for b in range(4):
                self.dead[b] = self.same[b] >= 8
                if self.dead[b]:
                    self.x[b] = pv[b]; continue
                g = .6 if abs(z[b] - pv[b]) < 3 else .25
                if o["adaptR"]:
                    nu = z[b] - pv[b]
                    self.nu[b] = .98 * self.nu[b] + .02 * nu * nu
                    R = max(self.nu[b] - .1, 0)
                    if R > 1e-3:
                        g = min(g, max((math.sqrt(.01 + .4 * R) - .1) / (2 * R), .15))
                self.x[b] = max(0, pv[b] + g * (z[b] - pv[b]))
        else:
            for b in range(4):
                moving = (b < 3 and arr[b] > 0) or pred[b] > .5
                same = self.z is not None and abs(z[b] - self.z[b]) < 1e-9 and moving
                self.same[b] = self.same[b] + 1 if same else 0
                self.dead[b] = self.same[b] >= 8
                infl = arr[b] if b < 3 else dm[:3].sum()
                P, x = self.P[b] + .05 + .02 * (infl + dm[b]), pred[b]
                if not self.dead[b]:
                    S = P + (.08 * z[b] + .15) ** 2 + .25
                    nu = z[b] - x
                    if nu * nu / S > 9 and self.rej[b] < 5:
                        self.rej[b] += 1
                    else:
                        k = hub = 1.
                        if self.rej[b] < 5:
                            k = P / S
                            hub = 1. if abs(nu) <= 2 * math.sqrt(S) else 2 * math.sqrt(S) / abs(nu)
                        x += k * hub * nu
                        P *= 1 - k * hub
                        self.rej[b] = 0
                self.x[b], self.P[b] = min(max(x, 0), 60), max(P, .01)
        self.z = z.copy()
        if o["learnTau"] and srv >= 0 and self.timer > 3 and xB[srv] > 2 and not self.dead[srv] and self.noFlow == 0:
            d = xB[srv] + arr[srv] - self.x[srv]
            if 0 < d < 2:
                self.s[srv] += .05 * (d - self.s[srv])
                self.sRef[srv] = max(self.sRef[srv] * (1 - 1e-3), self.s[srv])
        if xB[3] > 2 and not self.dead[3]:
            d = xB[3] + dm[:3].sum() - self.x[3]
            if 0 < d < 2:
                self.s4 += .02 * (d - self.s4)
        return srv

    def __call__(self, t, z, info, st):
        o, arr = self.o, np.asarray(info["vehPrev"], float)
        srv = self.estimate(np.asarray(z, float), arr)
        isat = W * self.s
        f = min(1, self.x[3] / 20)
        self.rise = .9 * self.rise + .1 * (f - self.fPrev); self.fPrev = f
        trig = f >= .8 or (o["predRelay"] and f + 60 * self.rise >= .8 and f >= .5)
        self.latched = True if trig else (False if f < .6 else self.latched)
        tg = min(max((f - .6) / .4, .15), 1.) if self.latched else 0.
        self.pex = tg if tg >= self.pex else max(tg, self.pex - .02)
        self.em = True if f >= .45 else (False if f < .35 else self.em)
        if o["area"]:
            full = f >= .95
            if full and not self.spilled:
                self.lim, self.lastInc = max(.6, self.lim - .05), t
            self.spilled = full
            if t - self.lastInc >= 300 and t % 300 == 0:
                self.lim = min(.85, self.lim + .01)
            room = f < self.lim + .05
        else:
            room = f < .95
        if o["special"] and t % 10 == 0:
            deg = self.sRef / np.maximum(self.s, 1e-3)
            if f >= .25 or self.dead.any() or np.median(deg) >= 1.12 or self.dark:
                self.specialUntil = t + 300
            self.specialOn = t < self.specialUntil
        V = W * self.x[:3]
        age = (V > .05) * (t - self.lastServ)
        mp = .25 if self.specialOn else o["mp"]
        Vn = np.maximum(V - mp * W * self.x[3], 0) if mp > 0 else V
        ex = max(1 - f * f, 0)
        if o["dyn"]:                       # v9: queue statistics and the chance that the exit does not overflow
            d = V - self.mu; self.mu = self.mu + .05 * d; self.var = .95 * (self.var + .05 * d * d)
            d = f - self.fmu; self.fmu += .05 * d; self.fvar = .95 * (self.fvar + .05 * d * d)
            lim = self.lim if o["area"] else .9
            ex = .5 * (1 + math.erf((lim - max(self.fmu, f)) / (math.sqrt(self.fvar) + .03) / math.sqrt(2)))
        if o["score"] == "v3":
            sc = (Vn + .02 * (t - self.lastServ) * Vn) * (1 - self.pex) * ex
        else:
            sc = (Vn + .01 * (V / .55) * age) * (1 - self.pex) * ex
        sc = sc * (min(max(1 - (f - .3) / .15, .05), 1.) if f > .3 else 1.)
        if o["rateScore"]:
            sc = sc * self.s
        elig = room & (V > .05)
        ps = np.where(elig, sc, 0.)
        g = np.arange(3) == srv
        self.waitSince[~((V > .3) & room) | g] = t
        self.lastServ[g & (V > .05)] = t
        if srv >= 0:
            q = self.x[srv] if self.dead[srv] else z[srv]
            if self.prevQb is not None and self.timer > 3 and q > 1 and q >= self.prevQb + arr[srv] - .05:
                self.noFlow += o["faultDetect"]
            else:
                self.noFlow, self.lastMove = 0, t
            self.prevQb = q
            self.dark = self.noFlow >= 3 and f < .8
        if o["police"]:
            if t % 10 == 0 and math.isnan(self.officerAt):
                if f < .7:
                    self.jam = t
                elif t - self.jam >= 120:
                    self.request(t)
            if math.isnan(self.officerAt) and self.pq and self.free > 0:
                self.officerAt = self.calm = self.pq[0] + 300
                self.free -= 1; self.pq = []
            if not math.isnan(self.officerAt) and t >= self.officerAt:
                return self.police(t, V)
        if self.mode == "yellow":
            if self.timer >= 3:
                self.phase, self.mode, self.timer = self.next, "green", 0.
                self.on_green(V, f, isat)
            return self.finish()
        el, cur = self.timer, self.phase
        if o["alert"] and not self.alerted and el >= 30 and V[cur] > 1 and t - self.lastMove >= 30 and f < .8 \
                and t - self.lastAlert >= 600:
            self.lastAlert, self.alerted = t, True
            self.request(t)
        gmin = self.gminJ if o["adaptGmin"] and not math.isnan(self.gminJ) else o["gmin"]
        if el < gmin:
            return self.finish()
        if self.em:
            if V[cur] < .5 or el >= 50:
                self.go((cur + 1) % 3)
            return self.finish()
        forced = el >= o["gmax"]
        others = np.arange(3) != cur
        if forced and o["clearExt"] and el < 1.5 * o["gmax"]:
            Tc = self.x[cur] / max(self.s[cur] - max(self.lev[cur], 0), .05)
            if Tc <= 1.5 * o["gmax"] - el and (t - self.waitSince[others] <= 90).all():
                forced = False
        end, platoon = forced, o["platoonHold"] and arr[cur] > 0
        wait = t - self.waitSince
        if not end:
            end = o["guard"] and bool((others & (wait > 120)).any())
            self.blockedRun = self.blockedRun + 1 if V[cur] > .05 and not room else 0
            nz = o["gmin"] if math.isnan(self.gminJ) else self.gminJ
            if (V[cur] < o["low"] and not platoon) or self.blockedRun >= 3 or (o["faultDetect"] and self.noFlow >= 3):
                end = True
                if o["adaptGmin"] and V[cur] < o["low"] and el <= gmin + 1:
                    self.gminJ = max(7, nz - 1)
            elif o["adaptGmin"] and el >= self.planned and V[cur] >= 2:
                self.gminJ = min(o["gmin"], nz + .5)
            if o["rolling"] and not end and round(el) % 5 == 0 and not platoon:
                r = isat * np.minimum(1, V / .4) * room * (1 - self.pex)
                end = bool(r.max() > 2 * r[cur] + .05)
            if o["plannedEnd"] and not end and el >= self.planned and not platoon:
                end = True
        if end:
            if forced:
                ps[cur] = -1
            pick = None
            if o["guard"]:
                for grp, key in ((wait > 120, wait), (elig & (age > 150), age)):
                    if pick is None and grp.any():
                        c = int(np.argmax(np.where(grp, key, -1)))
                        if not (forced and c == cur):
                            pick = c
            if pick is None:
                pick = int(np.argmax(ps))
                if o["plannedEnd"] and not forced and ps[cur] >= .85 * ps[pick] and ps[cur] > 0:
                    pick = cur
            if pick == cur:
                self.planned = min(o["gmax"], el + 10)
            else:
                self.go(pick)
        return self.finish()

    def on_green(self, V, f, isat):
        o, c = self.o, self.phase
        T = (2.5 + 1.15 * min(V[c], (1 - f) * W * 20) / isat[c]) * (1 - .5 * self.pex) if V[c] > .05 else o["gmin"]
        if o["dyn"]:                       # v9: fixed part + share of the rest by queue mean + spread
            S = self.mu + np.sqrt(self.var); tot = S[S > .05].sum()
            T = o["gmin"] + (o["gmax"] - o["gmin"]) * (S[c] / tot if tot > 0 else 0)
            head = max(0, (self.lim if o["area"] else .9) - self.fmu - math.sqrt(self.fvar)) * W * 20
            T = min(T, max(o["gmin"], head / isat[c]))
        self.planned = min(max(T, o["gmin"]), o["gmax"])
        self.blockedRun, self.alerted, self.noFlow, self.prevQb = 0, False, 0, None

    def police(self, t, V):
        if V.sum() >= 2:
            self.calm = t
        if t - self.calm >= 300:
            self.officerAt, self.pActive = NAN, False
            self.free += 1
            return self.finish()
        if not self.pActive:
            self.pActive = True
            if self.mode == "yellow":
                self.phase = self.next
            self.mode, self.timer = "green", 0.
        if self.mode == "yellow":
            if self.timer >= 3:
                self.phase, self.mode, self.timer = self.next, "green", 0.
        elif self.timer >= 10 and (V[self.phase] < .5 or self.timer >= 60):
            q = V.copy(); q[self.phase] = -1
            self.go(int(np.argmax(q)))
        return self.finish()


class Early:
    """v1 (the first specification) and v2 (its eleven repairs) on one junction with one movement per approach."""
    CAR, BLOCK = 5.5, 2                   # metres per car; cars per 7.5 m block
    GMIN, GMAX, BASE = 10., 40., 40.

    def __init__(self, fixed):
        self.v2 = fixed
        self.phase, self.mode, self.timer, self.next = 0, "green", 0., 0
        self.tau, self.L, self.n = np.full(3, 2.), 2.5, 0
        self.res = [deque(maxlen=30) for _ in range(3)]
        self.good, self.raw, self.tg, self.per = np.zeros(4), np.zeros(4), np.zeros(4), np.zeros(4)
        self.join = [deque() for _ in range(3)]
        self.lam, self.planned = np.zeros(3), self.BASE
        self.latched, self.p, self.blockedRun = False, 0., 0
        self.cross, self.cnt, self.tref, self.first, self.bad = [], 0., 0., True, False

    def ix(self, b):
        return b if self.v2 else 0        # v1 learns one discharge time for everything

    def sense(self, z, arr, t):
        for b in range(4):
            ref, dt = (self.good[b], t - self.tg[b]) if self.v2 else (self.raw[b], 1.)
            d = (z[b] - ref) * self.CAR
            ok = -40 - 15 * dt <= d <= 25 + 10 * dt
            if not ok and self.v2:
                self.per[b] = self.per[b] + 1 if abs(z[b] - self.raw[b]) * self.CAR <= 25 else 0
                ok = self.per[b] >= 4
            if ok:
                self.good[b], self.tg[b], self.per[b] = z[b], t, 0
            self.raw[b] = z[b]
        for b in range(3):
            self.join[b].extend([t] * int(arr[b]))
            n = int(math.ceil(self.good[b] - 1e-9))
            while len(self.join[b]) > n:
                self.join[b].popleft()
            while len(self.join[b]) < n:
                self.join[b].append(t)
        self.lam += .01 * (W * arr - self.lam)

    def learn(self, t, out, blocked, empty):
        """stop-line crossings of the green approach, one sample per block"""
        b, k = self.phase, self.ix(self.phase)
        self.cnt += out
        if int(self.cnt) > int(self.cnt - out + 1e-9):
            self.cross.append(t)
        self.bad |= self.v2 and (blocked or empty)
        if self.cnt < self.BLOCK:
            return
        d, w, first, bad = t - self.tref, W * self.BLOCK, self.first, self.bad
        self.cnt, self.tref, self.first, self.bad = 0., t, False, False
        if bad:
            return
        if first:
            Ls = d - w * self.tau[k]
            if 0 <= Ls <= 8:
                self.L += .15 * (Ls - self.L)
        elif 0 < d <= 60:
            self.res[k].append(d - w * self.tau[k])
            self.tau[k] += .15 * (d / w - self.tau[k]); self.n += 1

    def evaluate(self, t):
        room = max(0, 20 - self.good[3])
        S, T, E, A = np.zeros(3), np.zeros(3), np.zeros(3, bool), np.zeros(3)
        for b in range(3):
            q = self.good[b]
            if q < .05:
                continue
            J, k = list(self.join[b]), self.ix(b)
            E[b] = room >= min(q, self.BLOCK) if self.v2 else room >= q
            S[b] = (W * q + sum(.01 * (t - J[i]) for i in range(0, len(J), self.BLOCK))) * (1 - self.p) * E[b]
            A[b] = t - J[0]
            T[b] = self.BASE
            if self.n >= 8:
                m = min(q, room) if self.v2 else q
                sg = max(.3, float(np.std(self.res[k]))) if len(self.res[k]) >= 5 else 1.
                T[b] = W * m * self.tau[k] + sg * math.sqrt(math.ceil(m / self.BLOCK))
                if self.v2:
                    T[b] /= 1 - min(self.lam[b] * self.tau[k], .8)
                T[b] += self.L
            T[b] *= 1 - .5 * self.p
        return S, T, E, A

    def plan(self, T, E, b):
        return min(self.GMAX, max(self.GMIN, T[b] if E[b] else self.GMIN))

    def __call__(self, t, z, info, st):
        arr = np.asarray(info["vehPrev"], float)
        old = self.good.copy()
        self.sense(np.asarray(z, float), arr, t)
        f = min(1, self.good[3] / 20)
        self.latched = f >= .8 or (self.v2 and self.latched and f >= .6)
        tg = min(max((f - .6) / .4, .15), 1.) if self.latched else 0.
        self.p = tg if tg >= self.p else max(tg, self.p - .02)
        b = self.phase
        if self.mode == "yellow":
            if self.timer >= 3:
                b = self.phase = self.next
                self.mode, self.timer, self.cross = "green", 0., []
                self.cnt, self.tref, self.first, self.bad, self.blockedRun = 0., t, True, False, 0
                S, T, E, A = self.evaluate(t); self.planned = self.plan(T, E, b)
            return self.finish()
        if self.timer > 0:
            blocked = f >= .95
            self.blockedRun = self.blockedRun + 1 if blocked and self.good[b] > .05 else 0
            self.learn(t, max(0, old[b] + arr[b] - self.good[b]), blocked, self.good[b] < .05)
        el = self.timer
        if el >= self.GMIN and self.wants_end(t, el, arr[b] > 0):
            forced = el >= self.GMAX
            S, T, E, A = self.evaluate(t)
            sc = S.copy()
            if forced:
                sc[b] = -1
            starve = E & (A > 150) & ~((np.arange(3) == b) & forced)
            pick = int(np.argmax(np.where(starve, A, -1))) if self.v2 and starve.any() else int(np.argmax(sc))
            if self.v2 and not starve.any() and not forced and S[b] >= .85 * S[pick] and S[b] > 0:
                pick = b
            if pick == b:
                self.planned = min(self.GMAX, el + .5 * self.plan(T, E, b))
            else:
                self.next, self.mode, self.timer = pick, "yellow", 0.
        return self.finish()

    def wants_end(self, t, el, platoon):
        if el >= self.GMAX:
            return True
        qw = W * self.good[self.phase]
        low, c = qw <= .25, self.cross[-12:]
        gaps = np.diff(c)
        since, mg = t - (c[-1] if c else t - el), gaps.mean() if len(gaps) else 2.
        spike = since > max(3 * mg, 4) or (len(gaps) >= 5 and gaps.std() > 2 * mg)
        if low and not platoon:
            return True
        if self.v2:
            if (spike and qw < 1.5 and not platoon) or self.blockedRun >= 3:
                return True
            if int(el) % 5 == 0:
                S = self.evaluate(t)[0]
                if S.max() > 1.3 * S[self.phase] + 1 and not platoon:
                    return True
        elif spike:
            return True
        return el >= self.planned and not platoon

    finish = Full.finish


def controller(name):
    v = VERSIONS[name]
    return Early(v == "v2") if v in ("v1", "v2") else B.BlockTetrisSITRA() if v == "core" else Full(**v)


def run_one(a):
    name, i, seed = a
    s = B.scenarios()[i]
    t, rate, count = B.make_arrivals(s["f"], s["T"], s["stoch"], seed)
    rate, count = B.apply_demand(t, rate, count, s["events"])
    c = controller(name)
    B.CTRLS["_v"] = c                      # same loop, plant and faults as every other controller
    R = B.simulate("_v", t, rate, count, s["q0"], s["events"])
    return a, B.metrics(R)["avgDelay"], R["qH"].astype("float32")


def main(out):
    S = B.scenarios()
    jobs = [(n, i, sd) for n in VERSIONS for i in range(14)
            for sd in (list(range(101, 106)) + list(range(201, 211)) if S[i]["stoch"] else [0])]
    N = list(VERSIONS); D = {}; Q = {}
    with Pool() as p:
        for a, d, q in p.imap_unordered(run_one, jobs, 16):
            D[a] = d; Q.setdefault(a[:2], {})[a[2]] = q[:, :3].sum(1)
    mean = lambda n, i, sd: np.mean([D[n, i, k] for k in (sd if S[i]["stoch"] else [0])])
    T, U = (np.array([[mean(n, i, sd) for n in N] for i in range(14)]) for sd in (range(101, 106), range(201, 211)))
    E = {f"Q_{i + 1}_{n}": np.mean([v for k, v in Q[n, i].items() if k > 200 or k == 0], 0) for n in N for i in range(14)}
    np.savez_compressed(out, names=N, tuning=T, unseen=U, **E)
    return N, T, U


if __name__ == "__main__":
    N, T, U = main(sys.argv[1])
    np.set_printoptions(precision=2, suppress=True, linewidth=200)
    print(N); print("unseen seeds"); print(U); print("mean unseen", U.mean(0)); print("mean tuning", T.mean(0))
