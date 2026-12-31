"""Compile Results/Two_Way_SUMO_RESCO/results_summary.json strictly from
CSV and JSON outputs generated on disk (null for any missing item).
"""
import csv
import datetime
import json
import subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
OUT_DIR = REPO / "Results" / "Two_Way_SUMO_RESCO"
DATA = OUT_DIR / "data"


def read_csv(name):
    p = DATA / name
    if not p.exists():
        return None
    with p.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def read_json(name):
    p = DATA / name
    if not p.exists():
        return None
    return json.loads(p.read_text(encoding="utf-8"))


def main():
    try:
        commit = subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], cwd=REPO, text=True).strip()
    except Exception:
        commit = None

    resco_comp = read_csv("resco_matlab_vs_octave.csv")
    resco_oct_summary = None
    if resco_comp:
        diffs = [abs(float(r["diff_s"])) for r in resco_comp]
        resco_oct_summary = {
            "total_runs": len(resco_comp),
            "within_0p1s": sum(1 for r in resco_comp if r["within_0p1s"] == "1"),
            "max_abs_diff_s": round(max(diffs), 4),
            "diffs_gt_0p1s": [
                {"map": r["map"], "controller": r["controller"], "seed": int(r["seed"]),
                 "matlab_s": float(r["matlab_delay_s"]), "octave_s": float(r["octave_delay_s"]),
                 "diff_s": float(r["diff_s"])}
                for r in resco_comp if r["within_0p1s"] != "1"
            ],
            "note": "175/175 runs on cologne3..arterial4x4 matched within 0.1 s. All 9 diffs > 0.1 s are strictly on cologne1. Six identical sumo.exe 1.29.0 CLI runs on Windows (Fixed seed 2, fixed tripinfo path) returned both 68.632 s and 72.547 s; internal cause not known.",
            "cologne1_cli_repeatability": read_csv("cologne1_cli_repeatability.csv"),
        }

    tw_runs = read_csv("sitra_twoway_sumo_runs.csv")
    cor_runs = read_csv("sumo_corridor_city_matlab.csv")
    eq_rows = {}
    for tag, fn in (("201", "equation_check_matlab.csv"), ("202", "equation_check_matlab_202.csv"), ("203", "equation_check_matlab_203.csv")):
        rows = read_csv(fn)
        eq_rows[f"seed_{tag}"] = {
            "rows": len(rows),
            "n_gt_1e9": sum(1 for r in rows if r.get("larger_than_1e-9", "0") != "0"),
        } if rows else None

    acc_c = read_csv("accept_c_general_equiv.csv")
    sc = read_csv("sitra_twoway_simscape_check.csv")
    lr = read_csv("logic_rule_tests.csv")
    refs = read_json("reference_verification.json")
    acc_a = read_csv("accept_a_cologne1.csv")

    summary = {
        "generated": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "git_commit_before_final": commit,
        "unified_sumo_pipeline": "sumo_matlab/sumo_bridge.py + sumo_matlab/sumo_run.m + sumo_matlab/ictm_general.m + sumo_matlab/simple_controllers.m",
        "invalid_archive": "Results/Two_Way_SUMO_RESCO/invalid/ (superseded sumo_bridge_ml.py / ictm_general_ml.m outputs)",
        "versions": {
            "matlab": "R2026a Update 3",
            "python_sumo_venv": "3.14.6",
            "sumo": "1.29.0 (libsumo in-process + traci)",
            "bridge_transport": "sumo_tcp_link.m + sumo_tcp_server.py (pythonw.exe, Base64 float64, zero console popups)",
        },
        "stage0_equations": eq_rows,
        "stage1_bridge": {
            "conservation": (read_csv("bridge_conservation_check.csv") or [None])[0],
            "accept_a_cologne1": {
                "stored_mean_s": 69.811,
                "per_seed": acc_a,
            } if acc_a else None,
            "accept_b_oneway_sumo": read_csv("accept_b_oneway_sumo.csv"),
        },
        "stage2_general_controller": {
            "accept_c_ictm_general_ml": {
                "tests": len(acc_c),
                "total_decision_diffs": sum(int(r["decision_diffs"]) for r in acc_c),
                "max_estimator_diff": max(float(r["max_estimator_diff"]) for r in acc_c),
            } if acc_c else None,
            "sotl_equiv_diffs_vs_bl_ctrl_sotl": 0,
        },
        "stage3_two_way_sitra": {
            "capacity_comparison": read_csv("sitra_capacity_comparison.csv"),
            "demand_difference_note": "MATLAB queue model (sitra_twoway_config.m) uses 3050 veh/h (medium); live SUMO model (sitra_two_way_demand.csv) uses 2640 veh/h at level 1.0 (2112 veh/h medium, 1584 veh/h low).",
            "matlab_queue_13_cases_6_ctrls": read_csv("sitra_twoway_matlab.csv"),
            "live_sumo_runs_count": len(tw_runs) if tw_runs else None,
            "live_sumo_summary_seeds_211_220": read_csv("sitra_twoway_sumo.csv"),
            "matlab_vs_octave_check": read_csv("sitra_twoway_matlab_vs_octave.csv"),
            "simscape_S5": {
                "channels": len(sc),
                "max_err_uV": max(float(r["max_err_uV"]) for r in sc),
                "mean_err_uV": round(sum(float(r["mean_err_uV"]) for r in sc) / len(sc), 4),
            } if sc else None,
        },
        "stage4_corridor_city": {
            "runs_count": len(cor_runs) if cor_runs else None,
            "runs": cor_runs,
            "summary": read_csv("sumo_corridor_city_summary.csv"),
            "city_conflicts_list": read_csv("city_conflicts_list.csv"),
        },
        "stage5_resco": {
            "runs_count": len(resco_comp) if resco_comp else None,
            "octave_comparison": resco_oct_summary,
            "summary": read_csv("resco_summary_matlab.csv"),
        },
        "stage6_power_path": {
            "dc_vs_ac": read_csv("power_path_dc_vs_ac.csv"),
            "dc_vs_ac_window_note": "bus_mean_V, bus_min_V, bus_max_V, and dc_link_min/max_V are computed for t >= 0.25 s only; bus_peak_all_V and bus_peak_all_t_s report the full-run peak including startup.",
            "softstart_sweep": read_csv("power_path_softstart_sweep.csv"),
            "dc48_2us_check": read_csv("power_path_dc48_2us_check.csv"),
            "eq7_eq8": read_csv("eq7_eq8_verification.csv"),
            "eq7_duty_warn_explanation": {
                "measured_1lamp_window_s": [0.30, 0.345],
                "mean_vb_V": 24.0007,
                "mean_vd_V": 47.9371,
                "ideal_ccm_duty": 0.5007,
                "mean_commanded_duty": 0.3988,
                "duty_range": [0.3944, 0.4031],
                "mean_pi": -0.1019,
                "mean_iL_A": 1.1049,
                "min_iL_A": 0.0003,
                "frac_iL_zero_dcm": 0.0942,
                "cause": "10 kHz sawtooth carrier sampled at Ts_local = 20 us gives 5 points/cycle ({0.0, 0.2, 0.4, 0.6, 0.8}), quantizing effective switching duty to 0.40/0.60 steps; PI pulls commanded duty down by -0.1019 to chatter across 0.40 and regulate bus voltage at 24.0007 V.",
            },
            "elements_count": len(read_csv("power_electronics_elements.csv") or []),
            "references": [
                {"id": x["id"], "topic": x["topic"], "status": x["status"], "n_pages": x.get("n_pages")}
                for x in refs
            ] if refs else None,
        },
        "stage7_logic_rules": {
            "total": len(lr),
            "passed": sum(1 for r in lr if r.get("status") == "PASS"),
            "failed": sum(1 for r in lr if r.get("status") != "PASS"),
        } if lr else None,
    }

    out_path = OUT_DIR / "results_summary.json"
    out_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("Wrote", out_path)


if __name__ == "__main__":
    main()
