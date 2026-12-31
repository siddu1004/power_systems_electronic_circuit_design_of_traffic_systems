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


def to_f(v):
    try:
        x = float(v)
        return None if x != x else x
    except Exception:
        return None


def main():
    try:
        commit = subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], cwd=REPO, text=True).strip()
    except Exception:
        commit = None

    summary = {
        "generated": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "git_commit_before_final": commit,
        "versions": {
            "matlab": "R2026a Update 3",
            "python_sumo_venv": "3.14.6",
            "sumo": "1.29.0 (libsumo + traci)",
            "bridge": "sumo_tcp_link.m + sumo_tcp_server.py (pythonw.exe, zero console popups)",
        },
        "stage0_equations": {},
        "stage1_bridge": {},
        "stage2_general_controller": {},
        "stage3_two_way_sitra": {},
        "stage4_corridor_city": read_csv("sumo_corridor_city_matlab.csv"),
        "stage5_resco_matlab": read_csv("resco_matlab.csv"),
        "stage5_resco_runs_count": None,
        "stage6_power_path": {
            "dc_vs_ac": read_csv("power_path_dc_vs_ac.csv"),
            "eq7_eq8": read_csv("eq7_eq8_verification.csv"),
            "elements_count": len(read_csv("power_electronics_elements.csv") or []),
            "references": None,
        },
        "stage7_logic_rules": {},
    }

    # Stage 0: equation checks (seeds 201, 202, 203)
    for tag, fn in (("201", "equation_check_matlab.csv"), ("202", "equation_check_matlab_202.csv"), ("203", "equation_check_matlab_203.csv")):
        rows = read_csv(fn)
        if rows is not None:
            summary["stage0_equations"][f"seed_{tag}"] = {
                "rows": len(rows),
                "n_gt_1e9": sum(1 for r in rows if r.get("larger_than_1e-9", "0") != "0"),
            }
        else:
            summary["stage0_equations"][f"seed_{tag}"] = None

    # Stage 1: bridge conservation, Acceptance Test A, Acceptance Test B
    cons = read_csv("bridge_conservation_check.csv")
    summary["stage1_bridge"]["conservation"] = cons[0] if cons else None
    acc_a = read_csv("accept_a_cologne1.csv")
    if acc_a:
        vals = [to_f(r["delay_s"]) for r in acc_a if to_f(r["delay_s"]) is not None]
        summary["stage1_bridge"]["accept_a_cologne1"] = {
            "matlab_parfor_mean_s": round(sum(vals) / len(vals), 3) if vals else None,
            "stored_mean_s": 69.811,
            "per_seed": acc_a,
        }
    else:
        summary["stage1_bridge"]["accept_a_cologne1"] = None
    summary["stage1_bridge"]["accept_b_oneway_sumo"] = read_csv("accept_b_oneway_sumo.csv")

    # Stage 2: Acceptance Test C
    acc_c = read_csv("accept_c_general_equiv.csv")
    if acc_c:
        summary["stage2_general_controller"]["accept_c_ictm_general_ml"] = {
            "tests": len(acc_c),
            "total_decision_diffs": sum(int(r["decision_diffs"]) for r in acc_c),
            "max_estimator_diff": max(float(r["max_estimator_diff"]) for r in acc_c),
        }
    else:
        summary["stage2_general_controller"]["accept_c_ictm_general_ml"] = None

    # Stage 3: Two-way SITRA
    summary["stage3_two_way_sitra"]["capacity_comparison"] = read_csv("sitra_capacity_comparison.csv")
    summary["stage3_two_way_sitra"]["matlab_queue_summary"] = read_csv("sitra_twoway_matlab.csv")
    summary["stage3_two_way_sitra"]["live_sumo_summary"] = read_csv("sitra_twoway_sumo.csv")
    summary["stage3_two_way_sitra"]["matlab_vs_octave_check"] = read_csv("sitra_twoway_matlab_vs_octave.csv")
    summary["stage3_two_way_sitra"]["planned_greens_check"] = read_csv("sitra_twoway_planned_check.csv")
    sc = read_csv("sitra_twoway_simscape_check.csv")
    if sc:
        summary["stage3_two_way_sitra"]["simscape_S5"] = {
            "channels": len(sc),
            "max_err_uV": max(float(r["max_err_uV"]) for r in sc),
            "mean_err_uV": round(sum(float(r["mean_err_uV"]) for r in sc) / len(sc), 4),
        }
    else:
        summary["stage3_two_way_sitra"]["simscape_S5"] = None

    # Stage 5 runs count
    rr = read_csv("resco_matlab_runs.csv")
    summary["stage5_resco_runs_count"] = len(rr) if rr is not None else None

    # Stage 6 refs summary
    refs = read_json("reference_verification.json")
    if refs:
        summary["stage6_power_path"]["references"] = [
            {"id": x["id"], "topic": x["topic"], "status": x["status"], "n_pages": x.get("n_pages")}
            for x in refs
        ]

    # Stage 7 logic rules
    lr = read_csv("logic_rule_tests.csv")
    if lr:
        summary["stage7_logic_rules"] = {
            "total": len(lr),
            "passed": sum(1 for r in lr if r.get("status") == "PASS"),
            "failed": sum(1 for r in lr if r.get("status") != "PASS"),
        }
    else:
        summary["stage7_logic_rules"] = None

    out_path = OUT_DIR / "results_summary.json"
    out_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("Wrote", out_path)


if __name__ == "__main__":
    main()
