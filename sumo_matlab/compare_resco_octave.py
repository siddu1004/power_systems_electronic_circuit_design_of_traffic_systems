"""Compare MATLAB run_resco.m outputs against octave/resco_runs.csv (every run,
tolerance 0.1 s), produce resco_summary_matlab.csv, and plot resco_matlab.{png,fig}.
"""
import csv
import json
import statistics
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

REPO = Path(__file__).resolve().parents[1]
DATA = REPO / "Results" / "Two_Way_SUMO_RESCO" / "data"
OCT = REPO / "Results" / "Two_Way_SUMO_RESCO" / "octave" / "resco_runs.csv"
FIGS = REPO / "Results" / "Two_Way_SUMO_RESCO" / "figures"
REF_JSON = REPO / "Results" / "BlockTetris" / "resco" / "results.json"

MAPS = ["cologne1", "cologne3", "cologne8", "ingolstadt1", "ingolstadt7", "ingolstadt21", "grid4x4", "arterial4x4"]
CTRLS = ["Fixed", "SumoActuated", "MaxPressure", "ICTM", "ICTMcity"]
REF_KEY = {"Fixed": "SUMO_static", "SumoActuated": "Actuated", "MaxPressure": "MaxPressure", "ICTM": "ICTM_Tetris", "ICTMcity": "ICTM_Tetris"}


def main():
    ml_rows = list(csv.DictReader((DATA / "resco_runs_matlab.csv").open(encoding="utf-8")))
    oc_rows = list(csv.DictReader(OCT.open(encoding="utf-8")))
    oc_map = {(r["map"], r["controller"], int(r["seed"])): float(r["delay_s"]) for r in oc_rows}
    ref = json.loads(REF_JSON.read_text(encoding="utf-8"))["table"]

    comp = []
    diffs_gt = []
    for r in ml_rows:
        k = (r["map"], r["controller"], int(r["seed"]))
        md = float(r["delay_s"])
        od = oc_map.get(k, float("nan"))
        df = md - od
        ok = abs(df) <= 0.1
        if not ok:
            diffs_gt.append((k, md, od, df))
        comp.append({
            "map": r["map"], "controller": r["controller"], "seed": r["seed"],
            "matlab_delay_s": f"{md:.3f}", "octave_delay_s": f"{od:.3f}",
            "diff_s": f"{df:.3f}", "within_0p1s": "1" if ok else "0",
            "queue_balance_error": r["queue_balance_error"], "conflicts": r["conflicts"],
        })

    with (DATA / "resco_matlab_vs_octave.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(comp[0].keys()))
        w.writeheader()
        w.writerows(comp)

    max_abs = max(abs(float(x["diff_s"])) for x in comp)
    n_ok = sum(1 for x in comp if x["within_0p1s"] == "1")
    print(f"Octave comparison: {n_ok}/{len(comp)} runs within 0.1 s (max |diff| = {max_abs:.4f} s)")
    for k, md, od, df in diffs_gt:
        print(f"  DIFF > 0.1 s: {k} MATLAB={md:.3f} Octave={od:.3f} diff={df:+.3f}")

    # Build summary table
    sum_rows = []
    mat = np.full((len(MAPS), len(CTRLS)), np.nan)
    for mi, m in enumerate(MAPS):
        meds = {}
        for ci, c in enumerate(CTRLS):
            sub = [float(r["delay_s"]) for r in ml_rows if r["map"] == m and r["controller"] == c]
            oc_sub = [oc_map[(m, c, s)] for s in range(1, 6) if (m, c, s) in oc_map]
            med = statistics.median(sub)
            mn = statistics.mean(sub)
            sd = statistics.stdev(sub) if len(sub) > 1 else 0.0
            omed = statistics.median(oc_sub) if oc_sub else float("nan")
            rv = ref[m][REF_KEY[c]]["mean"] if m in ref and REF_KEY[c] in ref[m] else float("nan")
            gl = sum(1 for x in sub if x > 300.0)
            mat[mi, ci] = med
            meds[c] = med
            sum_rows.append({
                "map": m, "controller": c, "n": len(sub),
                "median_s": f"{med:.3f}", "mean_s": f"{mn:.3f}", "sd_s": f"{sd:.3f}",
                "min_s": f"{min(sub):.3f}", "max_s": f"{max(sub):.3f}",
                "octave_median_s": f"{omed:.3f}", "stored_v13_mean_s": f"{rv:.3f}",
                "gridlocks_gt300s": gl,
            })
        best_c = min(meds, key=meds.get)
        print(f"{m:<13} | " + " | ".join(f"{c}={meds[c]:.1f}" for c in CTRLS) + f" | best={best_c}")

    with (DATA / "resco_summary_matlab.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(sum_rows[0].keys()))
        w.writeheader()
        w.writerows(sum_rows)

    # Light-theme 300-dpi figure
    fig, ax = plt.subplots(figsize=(10.5, 4.6), dpi=300)
    x = np.arange(len(MAPS))
    width = 0.16
    colors = ["#7f8c8d", "#3498db", "#e67e22", "#1f4e79", "#2ca02c"]
    for ci, c in enumerate(CTRLS):
        ax.bar(x + (ci - 2) * width, mat[:, ci], width, label=c, color=colors[ci])
    ax.set_yscale("log")
    ax.set_xticks(x)
    ax.set_xticklabels(MAPS, rotation=18, ha="right")
    ax.set_ylabel("Median delay: timeLoss + departDelay (s/veh, log)")
    ax.legend(ncol=5, frameon=False, loc="upper left")
    ax.grid(axis="y", alpha=0.35)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()
    fig.savefig(FIGS / "resco_matlab.png", dpi=300, facecolor="white")
    plt.close(fig)
    print("Saved resco_matlab.png")


if __name__ == "__main__":
    main()
