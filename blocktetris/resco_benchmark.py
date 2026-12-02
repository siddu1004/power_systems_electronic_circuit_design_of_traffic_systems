"""ICTM-Tetris on the public RESCO benchmark (Ault & Sharon, NeurIPS 2021 Datasets & Benchmarks;
github.com/Pi-Star-Lab/RESCO, v2.0 code).

Same networks, demand files, time windows, SUMO flags and delay metric as RESCO
(mean timeLoss + departDelay per vehicle, unfinished + undeparted vehicles counted,
teleporting off). Nothing in ICTM-Tetris is re-tuned for these maps: the Coimbatore
parameters are used as they are (out-of-sample test).

Controllers run here (our harness, identical phase sets from each map's own tlLogic,
3 s amber + 2 s all-red):
  SUMO-static        the map's own fixed-time program
  Actuated           same phases, SUMO's gap-based actuated control (min 5 s / max 50 s)
  MaxPressure        Varaiya max-pressure, decision every 10 s
  ICTM-Tetris        final version, police layer OFF (officers are not part of RESCO)
  ICTM-Tetris+police final version as deployed (3 officers) - reported separately
RESCO's own FIXED and MAXPRESSURE agents are run with RESCO's code (resco_official.py)
as the reference baselines.

    python -m blocktetris.resco_benchmark --resco <path to RESCO repo> --seeds 5
"""
import argparse
import json
import os
import pickle
import re
import zipfile
from multiprocessing import Pool

import numpy as np

from . import sumo_experiments as S

MAPS = {  # name: (begin, end)  -- resco_benchmark/config/config.yaml
    "cologne1": (25200, 28800), "cologne3": (25200, 28800), "cologne8": (25200, 28800),
    "ingolstadt1": (57600, 61200), "ingolstadt7": (57600, 61200), "ingolstadt21": (57600, 61200),
    "grid4x4": (0, 3600), "arterial4x4": (0, 3600),
}
PRETTY = {"cologne1": "Cologne Single", "cologne3": "Cologne Corridor", "cologne8": "Cologne Region",
          "ingolstadt1": "Ingolstadt Single", "ingolstadt7": "Ingolstadt Corridor",
          "ingolstadt21": "Ingolstadt Region", "grid4x4": "4x4 Grid", "arterial4x4": "4x4 Avenues"}
CTRLS = {"SUMO-static": "SUMO-static", "Actuated": "Actuated", "MaxPressure": "MaxPressure",
         "ICTM-Tetris": "Block-Tetris v13-final (no police)",
         "ICTM-Tetris+police": "Block-Tetris v13-final"}
# post-hoc diagnostics (NOT the out-of-sample result): the as-is run showed v10 signal-off darkening
# German junctions for ~2/3 of the hour (give-way gridlock in some seeds) and the rain/special trigger
# (learned discharge vs the Coimbatore 4.62 s/W reference) staying on all hour on Ingolstadt Single
S.BT_VARIANTS["Block-Tetris RESCO no-signal-off"] = dict(S.BT_V13F, police=False, lowoff=False)
S.BT_VARIANTS["Block-Tetris RESCO no-signal-off no-special"] = dict(S.BT_V13F, police=False, lowoff=False,
                                                                    special=False)
CTRLS["ICTM-Tetris (no signal-off)"] = "Block-Tetris RESCO no-signal-off"
CTRLS["ICTM-Tetris (no signal-off + no special)"] = "Block-Tetris RESCO no-signal-off no-special"
OUT = "Results/BlockTetris/resco"
# v2 sensor (2 Dec): stop-line view continues 60 m upstream through very short approach lanes
# (sumo_experiments.Runner.build_ext_view). The first run (approach lane only) deadlocked Ingolstadt
# Corridor/Region for MaxPressure and ICTM-Tetris; it is kept as results_lane_only_sensor.json.
JOBS = "jobs_extview"


def actuated_net(src, dst):
    """Same tlLogic phases, type actuated: green phases get minDur 5 / maxDur max(50, duration)."""
    txt = open(src).read()

    def fix_logic(m):
        blk = m.group(0).replace('type="static"', 'type="actuated"')

        def fix_phase(p):
            ph = p.group(0)
            st = re.search(r'state="([^"]+)"', ph).group(1)
            if "y" in st.lower() or not re.search("[Gg]", st) or "minDur" in ph:
                return ph
            dur = float(re.search(r'duration="([^"]+)"', ph).group(1))
            return ph.replace("<phase ", f'<phase minDur="5" maxDur="{max(50.0, dur):g}" ', 1)
        return re.sub(r"<phase [^>]*>", fix_phase, blk)
    txt = re.sub(r"<tlLogic .*?</tlLogic>", fix_logic, txt, flags=re.S)
    open(dst, "w").write(txt)


def scenario(resco, m, seed):
    env = os.path.join(resco, "resco_benchmark", "environments", m)
    d = os.path.join("sumo", "resco", m)
    os.makedirs(d, exist_ok=True)
    na = os.path.join(d, f"{m}_act.net.xml")
    if not os.path.exists(na):
        actuated_net(os.path.join(env, f"{m}.net.xml"), na)
    if m in ("grid4x4", "arterial4x4"):         # 1400 demand samples ship zipped: episode k = file k
        rf = os.path.join(d, f"{m}_{seed}.rou.xml")
        if not os.path.exists(rf):
            with zipfile.ZipFile(os.path.join(env, f"{m}.zip")) as z:
                name = next(n for n in z.namelist() if n.endswith(f"{m}_{seed}.rou.xml"))
                open(rf, "wb").write(z.read(name))
    else:
        rf = os.path.join(env, f"{m}.rou.xml")
    b, e = MAPS[m]
    return d, dict(net=os.path.join(env, f"{m}.net.xml"), net_act=na, begin=b, end=e), rf


def _job(a):
    resco, m, label, seed = a
    d, rc, rf = scenario(resco, m, seed)
    try:
        r = S.Runner(d, CTRLS[label], "normal peak", seed, rf, {})
        r.resco = rc
        out = r.run()
    except Exception:
        import traceback
        raise RuntimeError(f"{m} | {label} | {seed}\n" + traceback.format_exc()) from None
    out.update(map=m, ctrl=label, seed=seed)
    out.pop("alert_log", None)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--resco", required=True)
    ap.add_argument("--seeds", type=int, default=5)
    ap.add_argument("--maps", default=",".join(MAPS))
    ap.add_argument("--controllers", default=",".join(CTRLS))
    ap.add_argument("--procs", type=int, default=None)
    a = ap.parse_args()
    maps, ctrls = a.maps.split(","), a.controllers.split(",")
    seeds = list(range(1, a.seeds + 1))
    os.makedirs(os.path.join(OUT, JOBS), exist_ok=True)
    for m in maps:                               # unpack shared files before the pool starts
        for s in seeds:
            scenario(a.resco, m, s)
    rows, jobs = [], []
    fp = lambda m, c, s: os.path.join(OUT, JOBS, f"{m}|{c}|{s}".replace("+", "_p_") + ".pkl")
    for m in maps:
        for c in ctrls:
            for s in seeds:
                if os.path.exists(fp(m, c, s)):
                    rows.append(pickle.load(open(fp(m, c, s), "rb")))
                else:
                    jobs.append((a.resco, m, c, s))
    with Pool(a.procs) as p:
        for i, r in enumerate(p.imap_unordered(_job, jobs, chunksize=1)):
            pickle.dump(r, open(fp(r["map"], r["ctrl"], r["seed"]), "wb"))
            rows.append(r)
            print(f"[{i + 1}/{len(jobs)}] {r['map']} | {r['ctrl']} | {r['seed']}: {r['delay']:.1f}", flush=True)
    summarise(rows, maps, ctrls)


def summarise(rows, maps, ctrls):
    tab = {}
    for m in maps:
        tab[m] = {}
        for c in ctrls:
            sel = [r for r in rows if r["map"] == m and r["ctrl"] == c]
            if sel:
                v = [r["delay"] for r in sel]
                tab[m][c] = dict(mean=float(np.mean(v)), sd=float(np.std(v, ddof=1)) if len(v) > 1 else 0.0,
                                 n=len(v), seeds=sorted(r["seed"] for r in sel),
                                 served=float(np.mean([r["served"] for r in sel])))
    json.dump(dict(maps=maps, controllers=ctrls, table=tab, internal_names=CTRLS),
              open(os.path.join(OUT, "results.json"), "w"), indent=1)
    print(f"\n{'map':22s}" + "".join(f"{c:>20s}" for c in ctrls))
    for m in maps:
        print(f"{PRETTY[m]:22s}" + "".join(f"{tab[m][c]['mean']:14.1f}±{tab[m][c]['sd']:<5.1f}" if c in tab[m]
                                           else f"{'-':>20s}" for c in ctrls))


if __name__ == "__main__":
    main()
