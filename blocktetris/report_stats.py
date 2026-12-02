"""Statistics and figures for the final ICTM-Tetris report.

Reads only committed result files (no new simulation):
  Results/BlockTetris/sitra/results.json            SITRA MATLAB-port benchmark, T1-T14
  Results/BlockTetris/sumo_peelamedu/results_x*.json SUMO corridor, test seeds 11-13
  Results/BlockTetris/sumo_city/results_x0.03.json   SUMO full city, seeds 11-12
  Results/BlockTetris/sumo_tune/jobs/*.pkl            tuning seeds 1-6 (version lineage / ablations)
Writes Report/ICTM_Tetris/stats.json and Report/ICTM_Tetris/figures/*.png.

    python -m blocktetris.report_stats
"""
import glob
import json
import os
import pickle
from collections import defaultdict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import wilcoxon

OUT = "Report/ICTM_Tetris"
FIG = os.path.join(OUT, "figures")
FINAL = "Block-Tetris v13-final"
NOPOL = "Block-Tetris v13-final (no police)"
EVENTS = ["normal peak", "accident", "monsoon rain", "festival surge", "VIP closure",
          "signal power failure", "CCTV failure"]
BASE = ["Fixed-40", "SITRA-MPC", "SCOOT-like", "SCATS-like", "Actuated", "MaxPressure"]
COL = {"Fixed-40": "#9a9a9a", "SITRA-MPC": "#7a3fa0", "SCOOT-like": "#6655dd", "SCATS-like": "#e57aa0",
       "Actuated": "#22aa77", "MaxPressure": "#ee6633", FINAL: "#111111"}
LABEL = {FINAL: "ICTM-Tetris", NOPOL: "ICTM-Tetris (no police)"}


def lab(n):
    return LABEL.get(n, n.replace("Block-Tetris ", "BT "))


def paired(rows, a, b):
    ka = {(r["ev"], r["seed"]): r["delay"] for r in rows if r["name"] == a}
    kb = {(r["ev"], r["seed"]): r["delay"] for r in rows if r["name"] == b}
    keys = sorted(set(ka) & set(kb))
    x, y = np.array([ka[k] for k in keys]), np.array([kb[k] for k in keys])
    p = float(wilcoxon(x, y).pvalue) if len(keys) > 5 and np.any(x != y) else float("nan")
    return dict(n=len(keys), wins=int((x < y).sum()), change=float(100 * (x.mean() / y.mean() - 1)), p=p)


def summarise(rows, names):
    tab = {}
    for n in names:
        rr = [r for r in rows if r["name"] == n]
        if not rr:
            continue
        ev = {e: float(np.mean([r["delay"] for r in rr if r["ev"] == e])) for e in EVENTS if any(r["ev"] == e for r in rr)}
        t = dict(events=ev, mean=float(np.mean([r["delay"] for r in rr])), n=len(rr),
                 served=float(np.mean([r["served"] for r in rr])), teleports=float(np.mean([r["teleports"] for r in rr])))
        for k in ("est_rmse", "cam_rmse", "rejected", "police_alerts", "police_dispatches", "reroutes"):
            v = [r[k] for r in rr if k in r]
            if v:
                t[k] = float(np.mean(v))
        tab[n] = t
    return tab


def bars(ax, tab, names, title):
    w = 0.8 / len(names)
    x = np.arange(len(EVENTS))
    for i, n in enumerate(names):
        ax.bar(x + (i - len(names) / 2 + 0.5) * w, [tab[n]["events"][e] for e in EVENTS], w,
               label=lab(n), color=COL.get(n, "#444"))
    ax.set_xticks(x)
    ax.set_xticklabels([e.replace(" ", "\n", 1) for e in EVENTS], fontsize=8.5)
    ax.set_ylabel("mean time loss per vehicle (s)")
    ax.set_title(title, fontsize=10.5, loc="left")
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", alpha=0.25)


def hbar(path, items, tune, ref=None, xlabel="", size=(9, 5)):
    fig, ax = plt.subplots(figsize=size)
    vals = [tune[k]["mean"] for k, _ in items]
    cols = []
    for k, _ in items:
        cols.append("#ee6633" if k == "MaxPressure" else "#22aa77" if k == "Actuated" else
                    "#111111" if k == "Block-Tetris v13 (+ v3 HOL)" else "#9ecae1")
    ax.barh(range(len(items)), vals, color=cols)
    ax.set_yticks(range(len(items)))
    ax.set_yticklabels([l for _, l in items], fontsize=9)
    ax.invert_yaxis()
    for i, v in enumerate(vals):
        ax.text(v + 4, i, f"{v:.0f}", va="center", fontsize=8.5)
    if ref:
        ax.axvline(tune[ref]["mean"], color="#ee6633", ls="--", lw=1)
    ax.set_xlabel(xlabel)
    ax.set_xlim(0, max(vals) * 1.12)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(path, dpi=170)
    plt.close(fig)


def main():
    os.makedirs(FIG, exist_ok=True)
    S = {}

    # ── SITRA benchmark (exact MATLAB port) ──
    sb = json.load(open("Results/BlockTetris/sitra/results.json"))
    ctr = ["SITRA", "Webster", "Actuated", "MaxPressure", "BlockTetris"]
    sc = sorted({k.split("|")[0] for k in sb}, key=lambda s: int(s[1:]))
    S["sitra"] = {s: {c: sb[f"{s}|{c}"]["avgDelay"] for c in ctr if f"{s}|{c}" in sb} for s in sc}
    S["sitra_names"] = {s: sb[f"{s}|SITRA"].get("name", s) for s in sc}
    S["sitra_bt_best"] = sum(1 for s in sc if min(S["sitra"][s], key=S["sitra"][s].get) == "BlockTetris")
    import csv
    errs = [float(r["RelErr"]) for r in csv.DictReader(open("Results/BlockTetris/sitra/port_verification.csv"))
            if r["RelErr"] not in ("", "NaN")]
    S["port_max_rel_err"] = max(errs)

    # ── SUMO corridor (test seeds) ──
    names_c = BASE + ["Block-Tetris v7-final", "Block-Tetris v7-final + reroute", "Block-Tetris v12", NOPOL, FINAL]
    S["corridor"] = {}
    for sc_ in ("0.07", "0.1"):
        d = json.load(open(f"Results/BlockTetris/sumo_peelamedu/results_x{sc_}.json"))
        rows = d["rows"]
        S["corridor"][sc_] = dict(table=summarise(rows, names_c),
                                  paired={f"{a}|{b}": paired(rows, a, b) for a in (FINAL, NOPOL)
                                          for b in BASE + ["Block-Tetris v7-final", "Block-Tetris v12"]},
                                  reroute_gain=paired(rows, "Block-Tetris v7-final + reroute", "Block-Tetris v7-final"),
                                  seeds=d["seeds"])
    # ── SUMO city ──
    d = json.load(open("Results/BlockTetris/sumo_city/results_x0.03.json"))
    rows = d["rows"]
    names_city = ["Fixed-40", "SITRA-MPC", "Actuated", "MaxPressure", FINAL]
    S["city"] = dict(table=summarise(rows, names_city),
                     paired={f"{FINAL}|{b}": paired(rows, FINAL, b) for b in names_city[:-1]}, seeds=d["seeds"])

    # ── tuning seeds 1-6: version lineage and ablations ──
    tr = [pickle.load(open(f, "rb")) for f in glob.glob("Results/BlockTetris/sumo_tune/jobs/*.pkl")]
    tr = [r for r in tr if r["seed"] in range(1, 7) and r["ev"] in EVENTS]
    by = defaultdict(list)
    for r in tr:
        by[r["name"]].append(r)
    tune = {}
    for n, rr in by.items():
        if len({r["ev"] for r in rr}) == 7 and len(rr) == 42:
            tune[n] = dict(mean=float(np.mean([r["delay"] for r in rr])),
                           events={e: float(np.mean([r["delay"] for r in rr if r["ev"] == e])) for e in EVENTS})
    S["tune"] = tune
    json.dump(S, open(os.path.join(OUT, "stats.json"), "w"), indent=1)

    # ── figures ──
    plt.rcParams.update({"font.size": 9.5})
    show = ["Fixed-40", "SITRA-MPC", "Actuated", "MaxPressure", FINAL]
    fig, axs = plt.subplots(2, 1, figsize=(10, 7.6))
    for ax, sc_, ttl in zip(axs, ("0.07", "0.1"), ("(a) normal peak demand (0.07)", "(b) high demand (0.10)")):
        bars(ax, S["corridor"][sc_]["table"], show, ttl)
    axs[0].legend(ncol=5, fontsize=8.5, frameon=False, loc="upper left")
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "fig_corridor_events.png"), dpi=170)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(10, 4.2))
    bars(ax, S["city"]["table"], names_city, "Full Coimbatore city, 333 signals (demand 0.03)")
    ax.legend(ncol=5, fontsize=8.5, frameon=False, loc="upper left")
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "fig_city_events.png"), dpi=170)
    plt.close(fig)

    lineage = [("MaxPressure", "MaxPressure"), ("Actuated", "Actuated"),
               ("Block-Tetris v7-final", "v7-final (perfect queue view)"),
               ("Block-Tetris v7-final (real camera, no estimator)", "v7-final on real cameras"),
               ("Block-Tetris v9", "v9 (+ dynamic green, rerouting)"),
               ("Block-Tetris v10", "v10 (+ signal-off, block area)"),
               ("Block-Tetris v11 (unified)", "v11 (real cameras + estimator)"),
               ("Block-Tetris v12", "v12 (v11 without dynamic green)"),
               ("Block-Tetris v12b", "v12b (+ discharge learning)"),
               ("Block-Tetris v13", "v13 (+ v4/v6/v7/police integration)"),
               ("Block-Tetris v13 (+ v3 HOL)", "ICTM-Tetris (v13 + head-of-line)")]
    hbar(os.path.join(FIG, "fig_lineage.png"), [(k, l) for k, l in lineage if k in tune], tune,
         xlabel="mean time loss per vehicle (s), tuning seeds 1–6, 7 events")
    abl = [("Block-Tetris v13 (+ v3 HOL)", "ICTM-Tetris (all parts)"), ("Block-Tetris v13", "without head-of-line"),
           ("Block-Tetris v13 (no v4/v6 prediction)", "without predictive relay / travel-time fusion"),
           ("Block-Tetris v13 (no police)", "without police officers"),
           ("Block-Tetris v12", "without discharge learning, police, prediction"),
           ("Block-Tetris v10 (real camera, no estimator)", "without estimator (and with dynamic green)"),
           ("Block-Tetris v10 (no reroute)", "without rerouting (and with dynamic green)"),
           ("MaxPressure", "MaxPressure (reference)")]
    hbar(os.path.join(FIG, "fig_ablation.png"), [(k, l) for k, l in abl if k in tune], tune, ref="MaxPressure",
         xlabel="mean time loss per vehicle (s), tuning seeds 1–6", size=(9, 4))

    fig, ax = plt.subplots(figsize=(6.5, 3.4))
    t07, t10 = S["corridor"]["0.07"]["table"][FINAL], S["corridor"]["0.1"]["table"][FINAL]
    x = np.arange(2)
    ax.bar(x - 0.18, [t07["cam_rmse"], t10["cam_rmse"]], 0.36, color="#9ecae1", label="raw 60 m camera")
    ax.bar(x + 0.18, [t07["est_rmse"], t10["est_rmse"]], 0.36, color="#f58518", label="robust estimator")
    ax.set_xticks(x)
    ax.set_xticklabels(["demand 0.07", "demand 0.10"])
    ax.set_ylabel("lane-queue RMSE (W)")
    ax.legend(frameon=False)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "fig_estimator.png"), dpi=170)
    plt.close(fig)

    try:  # network map of the SUMO city with the corridor highlighted (optional)
        import sumolib
        nc = sumolib.net.readNet("sumo/city/net.net.xml")
        npc = sumolib.net.readNet("sumo/peelamedu/net.net.xml")
        # both nets are cut from the same OSM data; align the corridor by its offset in UTM
        off = np.array(nc.getLocationOffset()) - np.array(npc.getLocationOffset())
        fig, ax = plt.subplots(figsize=(8, 7))
        for e in nc.getEdges():
            sh = np.array(e.getShape()) / 1000.0
            ax.plot(sh[:, 0], sh[:, 1], color="#bdbdbd", lw=0.5 + 0.4 * e.getLaneNumber())
        for e in npc.getEdges():
            sh = (np.array(e.getShape()) + off) / 1000.0
            ax.plot(sh[:, 0], sh[:, 1], color="#d7301f", lw=1.6)
        tl = np.array([n.getCoord() for n in nc.getNodes() if n.getType() == "traffic_light"]) / 1000.0
        ax.scatter(tl[:, 0], tl[:, 1], s=6, color="#111111", zorder=3, label=f"signal-controlled node ({len(nc.getTrafficLights())} signals)")
        ax.plot([], [], color="#d7301f", lw=2, label="Peelamedu–Avinashi corridor (31 signals)")
        ax.set_aspect("equal")
        ax.set_xlabel("x (km)")
        ax.set_ylabel("y (km)")
        ax.legend(frameon=False, loc="lower left", fontsize=8.5)
        ax.spines[["top", "right"]].set_visible(False)
        fig.tight_layout()
        fig.savefig(os.path.join(FIG, "fig_sumo_map.png"), dpi=170)
        plt.close(fig)
    except Exception as ex:
        print("map skipped:", ex)

    print("sitra BT best in", S["sitra_bt_best"], "of", len(sc), "| port max rel err", S["port_max_rel_err"])
    for sc_ in ("0.07", "0.1"):
        print(sc_, {lab(k): round(v["mean"]) for k, v in S["corridor"][sc_]["table"].items()})
        print("  ", {k.split("|")[1]: (round(v["change"], 1), v["wins"], v["n"], f'{v["p"]:.1g}')
                     for k, v in S["corridor"][sc_]["paired"].items() if k.startswith(FINAL + "|")})
    print("city", {lab(k): round(v["mean"]) for k, v in S["city"]["table"].items()})
    print("tune", {k: round(v["mean"]) for k, v in sorted(tune.items(), key=lambda kv: kv[1]["mean"])})


if __name__ == "__main__":
    main()
