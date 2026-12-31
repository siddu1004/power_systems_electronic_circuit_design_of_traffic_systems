"""Build Results/Journal_Final/results_summary.json strictly from generated CSV/MAT/JSON outputs."""
import csv
import datetime
import json
import os
import sys
import subprocess

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
JF   = os.path.join(ROOT, "Results", "Journal_Final")
DATA = os.path.join(JF, "data")

def read_lit_csv(fp):
    out = {}
    if not os.path.exists(fp):
        return out
    with open(fp, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        return out
    ctrls = [k for k in rows[0].keys() if k != "Scenario"]
    for c in ctrls:
        out[c] = {"mean": None, "per_scenario": {}}
    for r in rows:
        sc = r["Scenario"]
        for c in ctrls:
            val = float(r[c])
            if sc == "Mean":
                out[c]["mean"] = val
            else:
                out[c]["per_scenario"][sc] = val
    return out

def count_wins_and_margin(per_ctrl):
    if not per_ctrl or "ICTMTetris" not in per_ctrl:
        return 0, {"scenario": "", "s_per_veh": None}
    scns = list(per_ctrl["ICTMTetris"]["per_scenario"].keys())
    wins = 0
    best_margin = None
    best_scn = ""
    for s in scns:
        vals = {c: per_ctrl[c]["per_scenario"][s] for c in per_ctrl}
        ik = vals["ICTMTetris"]
        others = [v for c, v in vals.items() if c != "ICTMTetris"]
        min_other = min(others)
        if ik <= min_other:
            wins += 1
        margin = min_other - ik
        if best_margin is None or margin < best_margin:
            best_margin = margin
            best_scn = s
    return wins, {"scenario": best_scn, "s_per_veh": round(best_margin, 4)}

def load_json_opt(fp):
    if os.path.exists(fp):
        with open(fp, encoding="utf-8") as f:
            return json.load(f)
    return None

def main():
    failures = load_json_opt(os.path.join(DATA, "failures.json")) or []
    matlab_ver = ""
    ver_fp = os.path.join(DATA, "matlab_ver.txt")
    if os.path.exists(ver_fp):
        with open(ver_fp, encoding="utf-8", errors="replace") as f:
            matlab_ver = f.readline().strip()

    git_commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()

    tune = read_lit_csv(os.path.join(DATA, "literature_baselines_tuning.csv"))
    unseen = read_lit_csv(os.path.join(DATA, "literature_baselines_unseen.csv"))
    wins_t, margin_t = count_wins_and_margin(tune)
    wins_u, _ = count_wins_and_margin(unseen)

    abl = {}
    abl_fp = os.path.join(DATA, "ablation_matlab.csv")
    if os.path.exists(abl_fp):
        with open(abl_fp, newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                abl[r["Switch"]] = {
                    "tuning_mean": float(r["AblatedTuning_s"]),
                    "unseen_mean": float(r["AblatedUnseen_s"]),
                }

    # Circuit / Simscape / Power path / PE / S6S7 from MATLAB-exported JSON helper
    meta = load_json_opt(os.path.join(DATA, "matlab_stages_metrics.json")) or {}

    circuit = meta.get("circuit", {
        "equivalence_error_veh": None,
        "kcl_residual_A": None,
        "deadtime_max_simultaneous_on": None,
    })
    simscape = meta.get("simscape", {
        "runs": None,
        "tracking_error_uV": {"min": None, "max": None, "T6_ictm": None},
        "clearance_agree_all": None,
    })
    power_path = meta.get("power_path", {
        "dc_link_V": None,
        "bus_mean_V": None,
        "bus_min_V": None,
        "bus_max_V": None,
        "dual_conduction_samples": None,
    })
    pe_t6 = meta.get("power_electronics_T6", {})
    if not pe_t6:
        pe_fp = os.path.join(DATA, "pe_8ctrl_summary.csv")
        if os.path.exists(pe_fp):
            with open(pe_fp, newline="", encoding="utf-8") as f:
                for r in csv.DictReader(f):
                    pe_t6[r["Controller"]] = {
                        "peak_sumVc_V": float(r["PeakSumVc_V"]),
                        "mean_sumVc_V": float(r["MeanSumVc_V"]),
                        "peak_energy_J": float(r["PeakStoredEnergy_J"]),
                        "switch_events": int(float(r["GateSwitchEvents"])),
                        "conduction_loss_J": float(r["CumConductionLoss_J"]),
                        "mean_queue_veh": None,
                    }

    s6_s7 = meta.get("s6_s7", {"sensitivity": []})
    if "sensitivity" not in s6_s7:
        s6_s7["sensitivity"] = []
    s6_fp = os.path.join(DATA, "s6_s7_summary.csv")
    if os.path.exists(s6_fp):
        with open(s6_fp, newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                s6_s7[r["Controller"]] = {
                    "esr_drop_mV": [float(r["ESR_Nom_mV"]), float(r["ESR_EoL_mV"])],
                    "comp_error_V": float(r["CompError_V"]),
                    "false_triggers": [int(r["FalseTrig_Raw"]), int(r["FalseTrig_Comp"])],
                    "loss_mW": float(r["Loss_Max_mW"]),
                    "Esw_uJ": float(r["Esw_uJ"]),
                    "Tj_peak_C": float(r["Tj_Peak_40C"]),
                    "delay_ns": float(r["Delay_ns"]),
                    "margin_V": float(r["Margin_V"]),
                }
    sens_fp = os.path.join(DATA, "fig_s5_s6s7_sensitivity.csv")
    if os.path.exists(sens_fp):
        sens = []
        with open(sens_fp, newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                sens.append({
                    "controller": r["Controller"],
                    "ambient_C": int(float(r["Ambient_C"])),
                    "esr_mOhm": float(r["ESR_mOhm"]),
                    "esr_drop_mV": float(r["MaxESR_Drop_mV"]),
                    "comp_error_V": float(r["CompError_V"]),
                    "false_triggers_raw": int(r["FalseTrig_Raw"]),
                    "false_triggers_comp": int(r["FalseTrig_Comp"]),
                    "Tj_peak_C": float(r["Tj_Peak_C"]),
                    "thermal_margin_C": float(r["ThermalMargin_C"]),
                })
        s6_s7["sensitivity"] = sens

    stats_fp = os.path.join(ROOT, "Report", "ICTM_Tetris", "stats.json")
    resco_fp = os.path.join(ROOT, "Results", "BlockTetris", "resco", "results.json")
    stats = load_json_opt(stats_fp) or {}
    resco = load_json_opt(resco_fp) or {}

    summary = {
        "generated": datetime.datetime.now().isoformat(timespec="seconds"),
        "matlab_version": matlab_ver,
        "git_commit": git_commit,
        "settings": {
            "ictm_gmax_s": 50,
            "ictm_low_veh": 0.25,
            "act_maxGreen_s": 50,
            "sotl_theta": 1500,
            "cyclemp_cycle_s": 60,
            "capbp_slot_s": 15,
            "seeds_tuning": [101, 105],
            "seeds_unseen": [201, 210],
        },
        "benchmark": {
            "tuning": tune,
            "unseen": unseen,
            "wins_ictm_tuning": wins_t,
            "wins_ictm_unseen": wins_u,
            "closest_margin": margin_t,
        },
        "ablation_matlab": abl,
        "circuit": circuit,
        "simscape": simscape,
        "power_path": power_path,
        "power_electronics_T6": pe_t6,
        "s6_s7": s6_s7,
        "sumo": {
            "source": "Report/ICTM_Tetris/stats.json",
            "corridor": stats.get("corridor", {}),
            "city": stats.get("city", {}),
        },
        "resco": {
            "source": "Results/BlockTetris/resco/results.json",
            "networks": resco.get("table", {}),
        },
        "failures": failures,
    }

    out_fp = os.path.join(JF, "results_summary.json")
    with open(out_fp, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    print(f"Wrote {out_fp}")

if __name__ == "__main__":
    main()
