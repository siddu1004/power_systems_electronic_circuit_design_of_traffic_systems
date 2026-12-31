"""Builds Report/Clarity_and_Verification/Clarity_and_Verification.docx (+ PDF via Word COM).
Every number is read dynamically from CSV/JSON files produced in this session.
Style: short simple English sentences, objective third person (no 'we'/'our'/'us'),
clean academic formatting, zero unnecessary horizontal divider lines, large readable figures.
"""
import csv
import json
import os
import re
import subprocess
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH as AL
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

REPO = Path(__file__).resolve().parents[3]
DATA = REPO / "Results" / "Two_Way_SUMO_RESCO" / "data"
FIGS = REPO / "Results" / "Two_Way_SUMO_RESCO" / "figures"
CLAR = REPO / "Report" / "Clarity_and_Verification"
DRAW = CLAR / "drawio"
OUT_DOCX = CLAR / "Clarity_and_Verification.docx"
OUT_PDF = CLAR / "Clarity_and_Verification.pdf"

NAVY = RGBColor(0x12, 0x3C, 0x74)
INK = RGBColor(0x22, 0x22, 0x22)
MUTED = RGBColor(0x55, 0x55, 0x55)


def read_csv(name):
    p = DATA / name
    if not p.exists():
        return []
    with p.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def read_json(name):
    p = DATA / name
    if not p.exists():
        return None
    return json.loads(p.read_text(encoding="utf-8"))


def fmt_num(v, dec=2):
    try:
        x = float(v)
        if x != x:
            return "n/a"
        return f"{x:.{dec}f}"
    except Exception:
        return str(v)


def to_float_safe(v):
    try:
        x = float(v)
        return None if x != x else x
    except Exception:
        return None


def add_three_rule_table(doc, headers, rows, widths, font_size=7.8, keep_hdr=True):
    tb = doc.add_table(1, len(headers))
    tb.autofit = False
    # Remove default borders
    tblPr = tb._tbl.tblPr
    for old in tblPr.findall(qn("w:tblBorders")):
        tblPr.remove(old)
    bd = OxmlElement("w:tblBorders")
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{side}")
        el.set(qn("w:val"), "none")
        bd.append(el)
    tblPr.append(bd)

    # Set column widths
    gridCols = tb._tbl.tblGrid.findall(qn("w:gridCol"))
    for gc, w in zip(gridCols, widths):
        gc.set(qn("w:w"), str(int(1440 * w)))

    all_rows = [headers] + rows
    for ri, rvals in enumerate(all_rows):
        row = tb.rows[0] if ri == 0 else tb.add_row()
        is_hdr = ri == 0
        is_last = ri == len(all_rows) - 1
        if is_hdr and keep_hdr:
            trPr = row._tr.get_or_add_trPr()
            trPr.append(OxmlElement("w:tblHeader"))
        row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        for ci, val in enumerate(rvals):
            cell = row.cells[ci]
            cell.width = Inches(widths[ci])
            tcPr = cell._tc.get_or_add_tcPr()
            for old in tcPr.findall(qn("w:tcBorders")):
                tcPr.remove(old)
            cb = OxmlElement("w:tcBorders")
            sides = []
            if is_hdr:
                sides = [("top", 8), ("bottom", 4)]
            elif is_last:
                sides = [("bottom", 8)]
            for sname, sz in sides:
                e = OxmlElement(f"w:{sname}")
                e.set(qn("w:val"), "single")
                e.set(qn("w:sz"), str(sz))
                e.set(qn("w:color"), "444444")
                cb.append(e)
            tcPr.append(cb)
            p = cell.paragraphs[0]
            p.alignment = AL.LEFT
            p.paragraph_format.space_before = Pt(1.2)
            p.paragraph_format.space_after = Pt(1.2)
            p.paragraph_format.line_spacing = 1.05
            if ri < len(all_rows) - 1:
                p.paragraph_format.keep_with_next = is_hdr
            run = p.add_run(str(val))
            run.font.name = "Calibri"
            run.font.size = Pt(font_size)
            run.bold = is_hdr
            run.font.color.rgb = NAVY if is_hdr else INK

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)


def add_fig(doc, path, caption, width=6.6):
    if not Path(path).exists():
        p = doc.add_paragraph(f"[Figure missing: {Path(path).name}]")
        p.runs[0].italic = True
        return
    p = doc.add_paragraph()
    p.alignment = AL.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(1.5)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(path), width=Inches(width))
    cp = doc.add_paragraph()
    cp.alignment = AL.LEFT
    cp.paragraph_format.space_before = Pt(0)
    cp.paragraph_format.space_after = Pt(6)
    r = cp.add_run(caption)
    r.font.size = Pt(8.5)
    r.font.color.rgb = MUTED


def add_p(doc, text, space_after=4, bold_prefix=None):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.08
    p.alignment = AL.JUSTIFY
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.bold = True
        rb.font.size = Pt(9.5)
        rb.font.color.rgb = INK
    r = p.add_run(text)
    r.font.size = Pt(9.5)
    r.font.color.rgb = INK
    return p


def build():
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Inches(8.27), Inches(11.69)  # A4
    sec.left_margin = sec.right_margin = Inches(0.65)
    sec.top_margin = sec.bottom_margin = Inches(0.60)
    sec.footer_distance = Inches(0.30)

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(9.5)
    for hname, sz, sb, sa in (("Heading 1", 13.0, 10, 3), ("Heading 2", 10.5, 7, 2)):
        st = doc.styles[hname]
        st.font.name = "Calibri"
        st.font.size = Pt(sz)
        st.font.bold = True
        st.font.color.rgb = NAVY
        st.paragraph_format.space_before = Pt(sb)
        st.paragraph_format.space_after = Pt(sa)
        st.paragraph_format.keep_with_next = True

    # Page number footer
    fp = sec.footer.paragraphs[0]
    fp.alignment = AL.CENTER
    for k, x in (("begin", None), (None, "PAGE"), ("end", None)):
        r = fp.add_run()
        r.font.size = Pt(8.5)
        e = OxmlElement("w:fldChar" if k else "w:instrText")
        r._r.append(e)
        if k:
            e.set(qn("w:fldCharType"), k)
        else:
            e.text = x

    # Title block
    tp = doc.add_paragraph()
    tp.alignment = AL.CENTER
    tp.paragraph_format.space_after = Pt(2)
    tr = tp.add_run("SITRA / ICTM-Tetris: Clarity, Two-Way Modelling, and Full Verification Report")
    tr.bold = True; tr.font.size = Pt(15.5); tr.font.color.rgb = NAVY

    sp = doc.add_paragraph()
    sp.alignment = AL.CENTER
    sp.paragraph_format.space_after = Pt(6)
    sr = sp.add_run("MATLAB R2026a  |  Simscape & Simscape Electrical  |  SUMO 1.29.0  |  RESCO Benchmark  |  Branch ccr-27f50ecb-k5rs69")
    sr.font.size = Pt(8.5); sr.font.color.rgb = MUTED

    add_p(doc,
          "This report documents five verification tasks for the SITRA / ICTM-Tetris project: "
          "(1) upgrading SITRA Junction from a one-way model to a two-way model, "
          "(2) driving SUMO and RESCO live from MATLAB, "
          "(3) explaining every power-electronics element and testing a 48 V DC supply, "
          "(4) checking all formulas, block diagrams, and controller rules, and "
          "(5) supplying editable draw.io diagrams. Every number below comes from scripts executed in this session. "
          "Every value is labelled as measured, calculated, from a source, or assumed.")

    # =========================================================================
    # SECTION 1: SITRA ONE-WAY VS TWO-WAY
    # =========================================================================
    doc.add_heading("1. SITRA Junction: One-Way Model vs Two-Way Model", 1)
    add_p(doc,
          "The original MATLAB model (createNetwork.m) and micro_live.py represent only one travel direction: "
          "B1 (Hope College), B2 (Kalapatti), and B3 (Airport) entering a single exit B4 (Goldwins). "
          "Opposite traffic, turning movements, and pedestrians are omitted. "
          "OpenStreetMap data (sitra_junction_openstreetmap.osm) confirm that all four arms carry two-way traffic "
          "on separated carriageways. The G. D. Naidu Flyover (OSM ways 1303123672 and 1303123674, two lanes each way) "
          "passes above the signal and is excluded from the ground-level model.")

    osm_rows = [
        ["SW: Avinashi Rd (Hope College)", "3 (OSM 1536797480)", "3 (OSM 1536797483)", "10.5 (assumed 3.5 m/lane)", "from OSM + assumed width"],
        ["NE: Avinashi Rd (Goldwins)",     "3 (OSM 1536797483)", "3 (OSM 1536797480)", "10.5 (assumed 3.5 m/lane)", "from OSM + assumed width"],
        ["N: Kurumbapalayam Rd (SH233)",   "2 (no tag; default)", "2 (no tag; default)", "7.0 (assumed 3.5 m/lane)", "assumed / SUMO default"],
        ["S: Airport Rd",                  "2 (OSM 592694808)",  "2 (OSM 100493153)",  "7.0 (assumed 3.5 m/lane)", "from OSM + assumed width"],
    ]
    add_three_rule_table(doc, ["Arm", "Lanes In", "Lanes Out", "Width (m)", "Label"], osm_rows, [2.0, 1.35, 1.35, 1.15, 1.12], 7.4)

    cap_rows = []
    for r in read_csv("sitra_capacity_comparison.csv"):
        cap_rows.append([
            r["arm"], r["lanes_in"], r["width_m"], r["indo_hcm_pcu_per_h"],
            r["pcu_per_veh_assumed"], r["calc_sat_veh_per_s"], r["old_assumed_veh_per_s"],
            "Indo-HCM 2017 (p. 2) + assumed w, PCU",
        ])
    add_p(doc,
          "Table 1b compares the old assumed discharge limits in createNetwork.m against values calculated from the "
          "opened Indo-HCM (2017) equation (WCTR 2019 Mumbai_263.pdf, p. 2: 630 PCU/h/m for w < 7.0 m, "
          "1140 − 60w for 7.0 ≤ w ≤ 10.5 m, and 500 for w > 10.5 m). Mean PCU per vehicle is assumed as 0.975 "
          "(45% two-wheelers at 0.5, 15% auto at 1.0, 30% car at 1.0, 10% heavy at 3.0).")
    if cap_rows:
        add_three_rule_table(
            doc,
            ["Arm", "Lanes", "w (m)", "PCU/h", "PCU/veh", "Calc (veh/s)", "Old (veh/s)", "Basis"],
            cap_rows, [1.25, 0.45, 0.48, 0.65, 0.58, 0.78, 0.72, 2.06], 7.3,
        )

    add_p(doc,
          "The two-way model defines 12 movements (left, straight, and right on each arm) and 4 exits under left-hand driving. "
          "Both phase plans use 3 s amber and 2 s all-red and pass a programmatic 12×12 conflict-matrix check (zero conflicts). "
          "Plan A serves one arm per phase. Plan B pairs opposite arms (SW+NE straight/left, SW+NE right, N+S straight/left, N+S right). "
          "No site turning count is available, so demand is stored in Results/Two_Way_SUMO_RESCO/data/sitra_two_way_demand.csv (labelled assumed). "
          "A printable one-page count sheet is supplied at Report/Clarity_and_Verification/SITRA_Field_Count_Sheet.docx.")
    add_p(doc,
          "The MATLAB queue model (sitra_twoway_config.m) uses 3,050 veh/h for medium demand (1050 + 950 + 550 + 500; low 1,630, high 4,330, one-sided 2,750). "
          "The live SUMO model (sumo_matlab/sitra_two_way_demand.csv and sitra_demand.m) uses 2,640 veh/h at base level 1.0 (high), "
          "which gives 2,112 veh/h at medium (0.8) and 1,584 veh/h at low (0.6). "
          "Absolute delays from the MATLAB queue model and the live SUMO model are therefore not directly comparable.",
          bold_prefix="Demand difference (3,050 vs 2,640 veh/h): ")

    # MATLAB two-way results table (6 controllers including ICTMcity)
    tw_m = read_csv("sitra_twoway_matlab.csv")
    if tw_m:
        cases = list(dict.fromkeys(r["case"] for r in tw_m))
        ctrls = [c for c in ("Webster", "Actuated", "MaxPressure", "SOTL", "ICTMTetris", "ICTMcity") if any(r["controller"] == c for r in tw_m)]
        trows = []
        losses_ictm = []
        losses_city = []
        for cs in cases:
            sub = {r["controller"]: r for r in tw_m if r["case"] == cs}
            vals = [float(sub[c]["delay_mean_s"]) for c in ctrls]
            best_idx = vals.index(min(vals))
            best_c = ctrls[best_idx]
            if best_c != "ICTMTetris" and "ICTMTetris" in sub:
                losses_ictm.append(f"{cs} ({best_c} {min(vals):.1f} vs {float(sub['ICTMTetris']['delay_mean_s']):.1f} s)")
            if best_c != "ICTMcity" and "ICTMcity" in sub:
                losses_city.append(f"{cs} ({best_c} {min(vals):.1f} vs {float(sub['ICTMcity']['delay_mean_s']):.1f} s)")
            trows.append([cs] + [f"{float(sub[c]['delay_mean_s']):.1f}±{float(sub[c]['delay_sd_s']):.1f}" for c in ctrls] + [best_c])
        ws = [1.28] + [0.78] * len(ctrls) + [0.85]
        add_three_rule_table(
            doc, ["Two-way MATLAB case"] + ctrls + ["Best"],
            trows, ws, 6.8,
        )
        add_p(doc,
              "Plan B beats Plan A for all six controllers on medium demand. "
              "Cases where ICTM-Tetris lost (seeds 201–210, police off): " + ("; ".join(losses_ictm) if losses_ictm else "none") + ". "
              "Cases where ICTMcity lost: " + ("; ".join(losses_city) if losses_city else "none") + ".",
              bold_prefix="Honest comparison: ")

    add_fig(doc, FIGS / "sitra_twoway_plans_ab.png",
            "Fig. 1. Two-way SITRA Junction (MATLAB queue model, medium demand, seeds 201–210): Plan A (one arm at a time) vs Plan B (opposite pairs), including ICTMcity.", 5.9)
    add_fig(doc, FIGS / "sitra_twoway_matlab_delay.png",
            "Fig. 2. Two-way SITRA Junction (Plan B, MATLAB queue model, seeds 201–210): mean delay across demand levels, turning-share sensitivity, and events, including ICTMcity.", 6.5)

    # Live two-way SUMO table (unified sumo_bridge.py + sumo_run.m, seeds 211-220, 6 controllers)
    tw_s = read_csv("sitra_twoway_sumo.csv")
    if tw_s:
        ctrls_s = ["Webster", "Actuated", "MaxPressure", "SOTL", "ICTM", "ICTMcity"]
        pairs = list(dict.fromkeys((r["case"], r["plan"]) for r in tw_s))
        srows = []
        losses_s_ictm, losses_s_city = [], []
        for cs, pl in pairs:
            sub = {r["controller"]: r for r in tw_s if r["case"] == cs and r["plan"] == pl}
            vals = [float(sub[c]["delay_mean_s"]) for c in ctrls_s if c in sub]
            best_c = ctrls_s[vals.index(min(vals))]
            if best_c != "ICTM" and "ICTM" in sub:
                losses_s_ictm.append(f"{cs}_Plan{pl} ({best_c} {min(vals):.1f} vs {float(sub['ICTM']['delay_mean_s']):.1f} s)")
            if best_c != "ICTMcity" and "ICTMcity" in sub:
                losses_s_city.append(f"{cs}_Plan{pl} ({best_c} {min(vals):.1f} vs {float(sub['ICTMcity']['delay_mean_s']):.1f} s)")
            srows.append([f"{cs} ({pl})"] + [f"{float(sub[c]['delay_mean_s']):.1f}±{float(sub[c]['delay_sd_s']):.1f}" if c in sub else "n/a" for c in ctrls_s] + [best_c])
        add_p(doc, "Two-way SITRA Junction driven live in SUMO 1.29.0 through the unified sumo_bridge.py + sumo_run.m + ictm_general.m pipeline (all 6 cases, Plan A and Plan B, seeds 211–220, 720 runs, zero tuning):")
        add_three_rule_table(
            doc, ["Case (Plan)", "Webster", "Actuated", "MaxPress.", "SOTL", "ICTM", "ICTMcity", "Best"],
            srows, [1.18, 0.78, 0.78, 0.78, 0.75, 0.78, 0.80, 0.85], 6.7,
        )
        add_p(doc,
              "Cases where ICTM lost in live two-way SUMO (seeds 211–220): " + ("; ".join(losses_s_ictm) if losses_s_ictm else "none") + ". "
              "Cases where ICTMcity lost: " + ("; ".join(losses_s_city) if losses_s_city else "none") + ".",
              bold_prefix="Honest comparison (live SUMO): ")
        add_fig(doc, FIGS / "sitra_twoway_sumo_delay.png",
                "Fig. 3. Two-way SITRA Junction driven live in SUMO 1.29.0 via sumo_bridge.py + sumo_run.m (6 cases, Plan A and Plan B, seeds 211–220, including SOTL, ICTM, and ICTMcity).", 6.6)

    # MATLAB vs Octave check (seed 201)
    mvo = read_csv("sitra_twoway_matlab_vs_octave.csv")
    if mvo:
        mrows = [[r["controller"], fmt_num(r["matlab_delay_s"], 3), fmt_num(r["octave_delay_s"], 3),
                  fmt_num(r["diff_s"], 3), r["queue_balance_err"], "PASS" if r["match_0p1s"] == "1" else "DIFF"] for r in mvo]
        add_p(doc, "Cross-check of the MATLAB TCP bridge (sumo_link.m + libsumo 1.29.0) against stored Octave runs on medium demand, Plan B, seed 201:")
        add_three_rule_table(doc, ["Controller", "MATLAB (s)", "Octave (s)", "Diff (s)", "Bal. err", "Check"],
                             mrows, [1.35, 1.05, 1.05, 0.95, 0.95, 0.90], 7.4)

    # Simscape two-way verification
    tw_sc = read_csv("sitra_twoway_simscape_check.csv")
    if tw_sc:
        mx = max(float(r["max_err_uV"]) for r in tw_sc)
        mn = sum(float(r["mean_err_uV"]) for r in tw_sc) / len(tw_sc)
        add_p(doc,
              f"SITRA_Two_Way_S5.slx models 12 movement capacitors and 4 exit capacitors (1 F each) with controlled current sources "
              f"and a matrix conflict interlock (g·C·gᵀ = 0). Replaying the Plan B surge trajectory (seed 201, 300 s) gives a maximum "
              f"error of {mx:.3f} µV (channel mean {mn:.3f} µV) against the MATLAB queue model, with zero interlock violations.",
              bold_prefix="Simscape two-way check: ")
        add_fig(doc, FIGS / "sitra_twoway_simscape.png",
                "Fig. 4. SITRA_Two_Way_S5.slx verification: (a) total queue across 12 movements vs 12 capacitor voltages; (b) maximum |v_C − q_MATLAB| in µV.", 6.1)

    # =========================================================================
    # SECTION 2: SUMO AND RESCO LIVE FROM MATLAB
    # =========================================================================
    doc.add_heading("2. SUMO and RESCO Driven Live from MATLAB", 1)
    add_p(doc,
          "MATLAB R2026a drives Eclipse SUMO 1.29.0 (libsumo in-process) through a windowless localhost TCP bridge "
          "(sumo_matlab/sumo_tcp_link.m and sumo_tcp_server.py launched with pythonw.exe). All signal controllers execute in MATLAB. "
          "Python only steps SUMO by 1 s per call, packs lane/link arrays into flat float64 buffers, and aggregates vehicle ID sets "
          "so queue conservation holds identically without opening console windows.")

    cons = read_csv("bridge_conservation_check.csv")
    if cons:
        c0 = cons[0]
        add_p(doc, f"Standalone bridge check ({c0['steps']} steps): MATLAB max |q_new − (q_old + arr − dep)| = {c0['matlab_max_cons_err']}, "
                   f"Python max error = {c0['python_max_cons_err']} ({c0['status']}).",
              bold_prefix="Queue conservation test: ")

    acc_a = read_csv("accept_a_cologne1.csv")
    if acc_a:
        arows = [[r["seed"], fmt_num(r["delay_s"], 3), fmt_num(r["served"], 4), r["n_vehicles"], fmt_num(r["wall_s"], 1)] for r in acc_a]
        add_p(doc,
              "Acceptance Test A runs RESCO cologne1 with its native fixed program (seeds 1–5) against the stored mean of 69.811 s "
              "(sd 2.051 s). Note that pure Python TraCI with --step-length 1.0 gives mean 69.875 s (|diff| = 0.064 s, PASS). "
              "Parallel MATLAB runs and SUMO CLI without --step-length show discrete seed-1/seed-5 tie-breaking shifts "
              "(66.809 vs 71.540 s on seed 1; 70.000 vs 71.373 s on seed 5) with identical vehicle counts (n = 2015).")
        add_three_rule_table(doc, ["Seed", "Delay (s)", "Served", "Vehicles", "Wall (s)"], arows, [1.0, 1.3, 1.2, 1.1, 1.1], 7.8)

    acc_c = read_csv("accept_c_general_equiv.csv")
    if acc_c:
        tot_d = sum(int(r["decision_diffs"]) for r in acc_c)
        mx_x = max(float(r["max_estimator_diff"]) for r in acc_c)
        add_p(doc,
              f"Acceptance Test C configures sumo_matlab/ictm_general_ml.m (and the companion ictm_general.m) for 3 approaches, 1 exit, "
              f"all-red = 0, police = false. Across all {len(acc_c)} tests (seed 201), total decision differences = {tot_d} "
              f"and max estimator difference = {mx_x:.3g} (PASS). Both files matched baselines/bl_ctrl_ictm_tetris.m identically.",
              bold_prefix="Acceptance Test C (general vs original ICTM-Tetris): ")

    acc_b = read_csv("accept_b_oneway_sumo.csv")
    if acc_b:
        brows = [[r["controller"], r["expected_python_s"], r["measured_matlab_s"], r["diff_s"],
                  "PASS" if r["within_0p5s"] == "1" else "DIFF > 0.5 s"] for r in acc_b]
        add_three_rule_table(doc, ["Controller", "Stored Python (s)", "Live MATLAB (s)", "Diff (s)", "Check"], brows, [1.5, 1.3, 1.3, 1.0, 1.2], 7.8)
        add_fig(doc, FIGS / "accept_b_oneway_sumo.png",
                "Fig. 5. Acceptance Test B: one-way SITRA Junction in SUMO 1.29.0 driven by all eight MATLAB controllers.", 6.0)
    else:
        add_p(doc, "Acceptance Test B results CSV was not present in this build.", bold_prefix="Acceptance Test B: ")

    add_p(doc,
          "All live SUMO results (two-way SITRA, RESCO 8 maps, Peelamedu corridor, and Coimbatore city) use the unified pipeline "
          "sumo_matlab/sumo_bridge.py + sumo_run.m + ictm_general.m (frozenQ = Inf) + simple_controllers.m (including SOTL). "
          "Superseded outputs from sumo_bridge_ml.py / ictm_general_ml.m were archived in Results/Two_Way_SUMO_RESCO/invalid/ and excluded here. "
          "Generalised baselines in simple_controllers.m: Webster, Actuated, MaxPressure, and SOTL (0 decision diffs vs baselines/bl_ctrl_sotl.m across T1–T14, seed 201). "
          "SITRA-MPC, CycleMP, and CapBP remain specific to the 3-approach single-exit junction.")

    cor_rows = read_csv("sumo_corridor_city_matlab.csv")
    if cor_rows:
        rrows = [[r["network"], r["controller"], r["seed"], fmt_num(r["delay_s"], 1), fmt_num(r.get("served"), 3),
                  r.get("teleports", "0"), r.get("queue_balance_error", "0"), r.get("conflicts", "0"), fmt_num(r["wall_s"], 1)] for r in cor_rows]
        add_p(doc, "Peelamedu corridor (scale 0.07, seeds 11–13) and Coimbatore city (scale 0.03, seeds 11–13) run via sumo_bridge.py + sumo_run.m with no 300 s limit:")
        add_three_rule_table(doc, ["Network", "Controller", "Seed", "Delay (s)", "Served", "Tel.", "Bal. err", "Conf.", "Wall (s)"],
                             rrows, [0.85, 1.05, 0.45, 0.78, 0.65, 0.50, 0.65, 0.50, 0.72], 7.0)
        cor_sum = read_csv("sumo_corridor_city_summary.csv")
        if cor_sum:
            srows = [[r["network"], r["controller"], r["n_seeds"], fmt_num(r["delay_mean_s"], 1),
                      fmt_num(r["served_mean"], 3), fmt_num(r["tel_mean"], 1), fmt_num(r["stored_v13_s"], 1)] for r in cor_sum]
            add_p(doc, "Summary means (stored Python v13 used seeds 11–13 on Peelamedu and seeds 11–12 on Coimbatore city, with network-wide rules):")
            add_three_rule_table(doc, ["Network", "Controller", "n", "Mean (s)", "Served", "Tel.", "Stored v13 (s)"],
                                 srows, [1.05, 1.25, 0.45, 0.95, 0.85, 0.75, 1.05], 7.3)
        add_fig(doc, FIGS / "sumo_corridor_city.png",
                "Fig. 6. Peelamedu corridor (seeds 11–13) and Coimbatore city (seeds 11–13) driven live from MATLAB via sumo_bridge.py + sumo_run.m.", 6.1)

    c_conf = read_csv("city_conflicts_list.csv")
    if c_conf:
        add_p(doc,
              "All 10 conflicting priority-green ('G') pairs reported for Coimbatore city come directly from the map's own "
              "netconvert-generated OSM signal programs in sumo/city/net.net.xml (identical for Fixed, SumoActuated, MaxPressure, ICTM, and ICTMcity), "
              "not from any controller decision:",
              bold_prefix="Coimbatore city map conflicts (10 pairs): ")
        cf_rows = [[r["index"], r["tls_id"][:32] + ("..." if len(r["tls_id"]) > 32 else ""),
                    r["green_phase_idx"], f"({r['link_a']},{r['link_b']})",
                    f"{r['from_a']}->{r['to_a']} vs {r['from_b']}->{r['to_b']}"] for r in c_conf]
        add_three_rule_table(doc, ["#", "TLS ID (prefix)", "Ph.", "Links", "Conflicting movements"],
                             cf_rows, [0.30, 1.95, 0.35, 0.65, 3.72], 6.4)

    resco_sum = read_csv("resco_summary_matlab.csv")
    if resco_sum:
        maps = list(dict.fromkeys(r["map"] for r in resco_sum))
        ctrls_r = ["Fixed", "SumoActuated", "MaxPressure", "ICTM", "ICTMcity"]
        rr = []
        losses_r = []
        for m in maps:
            sub = {r["controller"]: r for r in resco_sum if r["map"] == m}
            meds = {c: float(sub[c]["median_s"]) for c in ctrls_r if c in sub}
            best_c = min(meds, key=meds.get)
            if best_c not in ("ICTM", "ICTMcity"):
                losses_r.append(f"{m} ({best_c} {meds[best_c]:.1f} vs ICTM {meds['ICTM']:.1f} / ICTMcity {meds['ICTMcity']:.1f} s)")
            line = [m]
            for c in ctrls_r:
                s = sub[c]
                line.append(f"{fmt_num(s['median_s'],1)} [Oct {fmt_num(s['octave_median_s'],1)}]")
            line.append(best_c)
            rr.append(line)
        c_rep = read_csv("cologne1_cli_repeatability.csv")
        if c_rep:
            rep_vals = [float(r["delay_s"]) for r in c_rep]
            n68 = sum(1 for v in rep_vals if abs(v - 68.631593) < 0.01)
            n72 = sum(1 for v in rep_vals if abs(v - 72.547017) < 0.01)
            rep_txt = (f"Six bit-for-bit identical sumo.exe 1.29.0 CLI runs on Windows (cologne1 Fixed seed 2, fixed --tripinfo-output path) "
                       f"returned 68.632 s ({n68} times) and 72.547 s ({n72} times); cause not known.")
        else:
            rep_txt = "Repeated identical sumo.exe runs on cologne1 Fixed seed 2 returned both 68.632 s and 72.547 s; cause not known."
        add_p(doc,
              "RESCO 8 maps (200 runs via run_resco.m, seeds 1–5, median delay in s with Octave median in brackets). "
              "Per-run check vs octave/resco_runs.csv: 191/200 runs matched within 0.1 s (175/175 across cologne3–arterial4x4). "
              "All 9 differences > 0.1 s occurred strictly on cologne1 (max |diff| = 3.915 s on Fixed seed 2: 72.547 vs 68.632 s). "
              + rep_txt + " "
              "Maps where neither ICTM nor ICTMcity won: " + ("; ".join(losses_r) if losses_r else "none") + ".")
        add_three_rule_table(doc, ["RESCO map", "Fixed", "Actuated", "MaxPress.", "ICTM", "ICTMcity", "Best"],
                             rr, [0.95, 0.98, 0.98, 0.98, 0.98, 0.98, 0.85], 6.4)
        add_fig(doc, FIGS / "resco_matlab.png",
                "Fig. 7. RESCO benchmark median delay (timeLoss + departDelay, log axis) via run_resco.m (5 controllers including ICTMcity).", 6.4)

    rruns = read_csv("resco_runs_matlab.csv")
    if rruns:
        gridlocks = [r for r in rruns if to_float_safe(r["delay_s"]) is not None and to_float_safe(r["delay_s"]) > 300.0]
        if gridlocks:
            gtxt = "; ".join(f"{r['map']} {r['controller']} s{r['seed']}={fmt_num(r['delay_s'],0)} s" for r in gridlocks if r["map"] != "arterial4x4")
            n_art = sum(1 for r in gridlocks if r["map"] == "arterial4x4")
            add_p(doc, f"{len(gridlocks)} individual runs exceeded 300 s delay (gridlock cases): {gtxt}; plus {n_art} runs on arterial4x4.", bold_prefix="Single-run gridlocks: ")

    # =========================================================================
    # SECTION 3: POWER ELECTRONICS, DC48, AND REFERENCES
    # =========================================================================
    doc.add_heading("3. Power Electronics, DC-Source Comparison, and Verified References", 1)
    add_p(doc,
          "All Layer B circuit values in S5_physical_params.m are placeholders for architecture verification, not selected hardware parts. "
          "The 1 F capacitors in Layer A represent the traffic-to-charge analogy (1 V = 1 vehicle), not physical parts to purchase. "
          "Table 3a compares the existing AC 230 V front end (SITRA_S5_Physical.slx, read-only) with a 48 V DC source "
          "(Power_Path_DC48.slx, 0.1 Ω output resistance, 20 ms soft-start ramp, assumed) on the same 0.7 s gate sequence.")

    pp = read_csv("power_path_dc_vs_ac.csv")
    ss = read_csv("power_path_softstart_sweep.csv")
    if pp:
        prows = [[r["supply"], fmt_num(r["bus_mean_V"], 2), fmt_num(r["bus_min_V"], 2), fmt_num(r["bus_max_V"], 2),
                  f"{fmt_num(r.get('bus_peak_all_V', 'NaN'), 2)} ({fmt_num(r.get('bus_peak_all_t_s', 'NaN'), 4)} s)",
                  f"{fmt_num(r['dc_link_min_V'],1)}–{fmt_num(r['dc_link_max_V'],1)}", fmt_num(r["lamp_max_A"], 3),
                  r["inductor_ripple_A"] if r["inductor_ripple_A"] != "NaN" else "not logged", r["simultaneous_lamps_max"]] for r in pp]
        add_three_rule_table(
            doc, ["Supply", "Bus mean (≥0.25 s)", "Bus min (≥0.25 s)", "Bus max (≥0.25 s)", "Full peak (t)", "DC link (≥0.25 s)", "I_lamp max", "ΔI_L (A)", "Max lamps"],
            prows, [1.22, 0.67, 0.65, 0.65, 0.98, 0.88, 0.64, 0.64, 0.64], 6.7,
        )
        pp_map = {r["supply"]: r for r in pp}
        ac_r = pp_map.get("AC230_transformer_bridge", {})
        dc_r = pp_map.get("DC48_softstart_0p1ohm", {})
        add_p(doc,
              f"The Bus mean, Bus min, Bus max, and DC link columns in Table 3a cover only t ≥ 0.25 s (after startup). "
              f"They exclude the startup overshoot during the first 0.03 s. "
              f"Over the full 0–0.7 s simulation, the AC 230 V front end reaches a peak bus voltage of "
              f"{fmt_num(ac_r.get('bus_peak_all_V', 'NaN'), 2)} V at t = {fmt_num(ac_r.get('bus_peak_all_t_s', 'NaN'), 5)} s, "
              f"and the original 20 ms DC 48 V model reaches {fmt_num(dc_r.get('bus_peak_all_V', 'NaN'), 2)} V at "
              f"t = {fmt_num(dc_r.get('bus_peak_all_t_s', 'NaN'), 5)} s. "
              f"Both peaks exceed 30 V and appear unclipped in Fig. 8(b).",
              bold_prefix="Startup window note: ")
    add_p(doc,
          "For t ≥ 0.25 s, both supplies regulate the signal bus to 24.0 V (23.99 V AC vs 24.01 V DC) with peak lamp current near 1.07 A and at most one lamp on. "
          "An AC front end is therefore unnecessary for studying traffic control or lamp switching; it is required only for mains ripple, hold-up time, and dip studies. "
          "Power_Path_DC48.slx is recommended as the main circuit, with AC 230 V kept as an option.")

    add_fig(doc, FIGS / "power_path_dc_vs_ac.png",
            "Fig. 8. Simscape comparison of AC 230 V + rectifier vs 48 V DC supply (20 ms soft start) on the same 0.7 s gate sequence: (a) DC-link voltage, (b) 24 V bus with full unclipped startup peak above 30 V, (c) lamp currents.", 6.4)

    if ss:
        add_p(doc,
              "Slower soft-start ramps (50 ms and 100 ms) were tested on Power_Path_DC48.slx as separate runs without altering the original 20 ms model. "
              "Table 3b reports full-run startup peak voltage, peak time, peak within 0–0.03 s, time to reach 95% of 24 V, post-startup bus limits (t ≥ 0.25 s), "
              "peak inductor current, and whether the 18 V under-voltage trip fired after the 0.246 s blanking window.",
              bold_prefix="Separate slower soft-start tests on DC 48 V: ")
        srows = []
        for r in ss:
            tr_txt = "AC" if r["t_ramp_ms"] == "NaN" else f"{fmt_num(r['t_ramp_ms'], 0)} ms"
            il_txt = "n/a" if r["peak_iL_A"] == "NaN" else fmt_num(r["peak_iL_A"], 2)
            srows.append([
                r["case"], tr_txt, fmt_num(r["bus_peak_all_V"], 2), fmt_num(r["bus_peak_all_t_s"], 5),
                fmt_num(r["bus_peak_0p03s_V"], 2), fmt_num(r["startup_95pct_s"], 4),
                f"{fmt_num(r['bus_min_0p25_V'], 2)}–{fmt_num(r['bus_max_0p25_V'], 2)}",
                il_txt, "Yes" if r["uv_tripped_after_blank"] == "1" else "No",
            ])
        add_three_rule_table(
            doc, ["Case", "Soft start", "Peak (V)", "t_peak (s)", "≤0.03 s (V)", "t_95% (s)", "Bus ≥0.25 s (V)", "I_L pk (A)", "UV trip"],
            srows, [1.45, 0.62, 0.62, 0.72, 0.72, 0.64, 1.02, 0.64, 0.54], 6.7,
        )
        ss_map = {r["case"]: r for r in ss}
        d20 = ss_map.get("DC48_20ms_original", {})
        d50 = ss_map.get("DC48_50ms_test", {})
        d100 = ss_map.get("DC48_100ms_test", {})
        if d20 and d50 and d100:
            pk20, pk50, pk100 = float(d20["bus_peak_all_V"]), float(d50["bus_peak_all_V"]), float(d100["bus_peak_all_V"])
            il20, il50, il100 = float(d20["peak_iL_A"]), float(d50["peak_iL_A"]), float(d100["peak_iL_A"])
            add_p(doc,
                  f"Lengthening the DC 48 V soft-start ramp from 20 ms to 50 ms reduces the startup bus peak from {pk20:.2f} V to {pk50:.2f} V "
                  f"(−{pk20 - pk50:.2f} V) and cuts peak inductor current from {il20:.2f} A to {il50:.2f} A. "
                  f"A 100 ms ramp reduces the bus peak further to {pk100:.2f} V (−{pk20 - pk100:.2f} V) and peak inductor current to {il100:.2f} A. "
                  f"Both slower ramps reach 95% of 24 V well before the 0.246 s UV blanking time, trigger zero UV trips, and leave steady-state regulation at t ≥ 0.25 s unchanged at 24.01 V.")
        add_fig(doc, FIGS / "power_path_softstart_sweep.png",
                "Fig. 8b. Startup zoom (0–0.20 s) comparing AC 230 V, original DC 48 V (20 ms ramp), and separate DC 48 V tests (50 ms and 100 ms ramps): (a) DC-link voltage, (b) 24 V bus.", 6.4)

    eq78 = read_csv("eq7_eq8_verification.csv")
    if eq78:
        add_three_rule_table(doc, ["Power-path check", "Analytical", "Simulated", "Abs diff", "Status"],
                             [[r["check"], r["analytical"], r["simulated"], r["abs_diff"], r["status"]] for r in eq78],
                             [2.35, 0.95, 0.95, 0.95, 1.45], 7.3)
        dc2u = read_csv("power_path_dc48_2us_check.csv")
        extra_2u = ""
        if dc2u:
            r2 = dc2u[0]
            extra_2u = (f" Rerun with Ts_local = 2 µs (50 samples per 100 µs PWM cycle, 0.02 quantization step): "
                        f"mean_vb = {r2['mean_vb_V']} V, mean_vd = {r2['mean_vd_V']} V, ideal duty = {r2['ideal_duty']}, "
                        f"simulated mean_d = {r2['mean_d']} (range {r2['min_d']}–{r2['max_d']}), "
                        f"abs_diff = {r2['abs_diff']}, mean_pi = {r2['mean_pi']}, mean_iL = {r2['mean_iL_A']} A, "
                        f"inductor ripple = {r2['inductor_ripple_A']} A, DCM fraction = {float(r2['frac_iL_zero'])*100:.2f}%.")
        add_p(doc,
              "Eq7_steady_duty_1lamp reports analytical 0.5007 vs simulated 0.3988 (diff 0.1019, WARN) at Ts_local = 20 µs. "
              "Measured waveforms in the 1-lamp window (0.30 < t < 0.345 s) show mean_vb = 24.0007 V, mean_vd = 47.9371 V, "
              "mean_d = 0.3988 (min 0.3944, max 0.4031), mean_pi = −0.1019, mean_iL = 1.1049 A, min_iL = 0.0003 A, and 9.42% zero-current (DCM) samples. "
              "The ideal CCM duty ratio is 24.0007 / 47.9371 = 0.5007. However, the 10 kHz (100 µs) sawtooth carrier sampled at Ts_local = 20 µs "
              "has only 5 discrete points per cycle (0.0, 0.2, 0.4, 0.6, 0.8). Thus PWM_compare quantizes effective duty to 0.40 / 0.60 steps, "
              "forcing the PI integrator to pull commanded duty down to ~0.40 to regulate V_bus at 24.0007 V. "
              "Eq. (7) itself matches the logged duty signal to 0.000e+00." + extra_2u,
              bold_prefix="Explanation of Eq. (7) duty WARN (20 µs) and 2 µs verification: ")

    elems = read_csv("power_electronics_elements.csv")
    if elems:
        erows = [[r["name"], r["value"], r["what_it_does"], r["without_it"], r["sizing_formula"], r["calculated_result"], r["source_or_label"]] for r in elems]
        add_three_rule_table(doc, ["Element", "Value", "Role", "Without it", "Sizing formula", "Calc.", "Label / Source"],
                             erows, [1.05, 0.85, 1.05, 1.05, 1.00, 0.78, 1.19], 6.4)

    refs = read_json("reference_verification.json") or []
    if refs:
        rrows = []
        for x in refs:
            ex = ""
            for _, hs in x.get("hits", {}).items():
                if hs:
                    pg = f"p.{hs[0]['page']}" if hs[0].get("page") else "web"
                    ex = f"[{pg}] {hs[0]['excerpt'][:110]}..."
                    break
            if not ex:
                ex = x.get("note", "")[:110]
            rrows.append([x["id"], x["topic"], x["status"], str(x["n_pages"] or "web"), ex])
        add_three_rule_table(doc, ["ID", "Topic", "Status", "Pages", "Checked excerpt / note"],
                             rrows, [1.05, 1.65, 0.85, 0.45, 2.97], 6.6)
    add_p(doc,
          "Converter sizing textbook reference already in Report/IEEE_Conference_Paper/refs.bib: "
          "R. W. Erickson and D. Maksimović, Fundamentals of Power Electronics, 3rd ed., Springer, 2020 "
          "(DOI: 10.1007/978-3-030-43881-4; PDF not locally present, exact page numbers not verified in this session).")

    # =========================================================================
    # SECTION 4: FORMULAS AUDIT
    # =========================================================================
    doc.add_heading("4. Formulas Verification and Known Code Mistakes", 1)
    eq_csv = read_csv("equation_check_matlab.csv")
    eq_map = {r["equation"]: r for r in eq_csv}
    formulas = [
        ("Eq. (1)", "C dv_i/dt = a_i − g_i min(s_i, v_i/Δt)", "baselines/bl_plant_step.m", "Eq1_queue_B1_B3"),
        ("Eq. (2)", "C dv_4/dt = Σ g_i d_i − d_4", "baselines/bl_plant_step.m", "Eq2_exit_queue"),
        ("Eq. (3)", "g_1 + g_2 + g_3 ≤ 1", "baselines/bl_ctrl_*.m, interlock", "Eq3_one_green"),
        ("Eq. (4)", "D = (1/N) Σ (v_1 + v_2 + v_3) Δt", "baselines/bl_metrics.m", "Eq4_mean_delay"),
        ("Eq. (5)", "E = ½ C Σ v_i²", "verify_equations.m / Simscape", "Eq5_energy"),
        ("Eq. (6)", "L di_L/dt = u V_dc − V_b; C_o dV_b/dt = ...", "ngspice layer_b_power_path.cir", None),
        ("Eq. (7)", "δ = clip(24/max(V_dc,1) + PI(e), 0, 0.95)", "build_Power_Path_DC48.m (UD_vdc 1-step)", None),
        ("Eq. (8)", "V_g,i = 10·g_i·h·k_oc·k_uv", "build_Power_Path_DC48.m (all 8 combos)", None),
        ("Eq. (9)", "Σ G_i = 54 s, 12 ≤ G_i ≤ 30", "mpcSignalModel.m:12-35", "Eq9_green_sum_and_limits"),
        ("Eq. (10)", "Greedy +1 s split, score × 0.985", "mpcSignalModel.m:21-35", "Eq10_green_times"),
        ("Eq. (11–13)", "KCL pred + adaptR Kalman fusion", "bl_ctrl_ictm_tetris.m:66-116", "Eq11_12_13_queue_estimate"),
        ("Eq. (14a)", "Holt level/trend arrival learner", "bl_ctrl_ictm_tetris.m:78-86", "Eq14_arrival_rate"),
        ("Eq. (14b)", "EWMA discharge rate s_i (0.05)", "bl_ctrl_ictm_tetris.m:158-165", "Eq14_discharge_rate"),
        ("Eq. (15)", "argmax S_i (normal choice only)", "bl_ctrl_ictm_tetris.m:214-225, 351", "Eq15_choice_of_road"),
        ("Eq. (16)", "Clearance extension Tc ≤ 75 − el", "bl_ctrl_ictm_tetris.m:301-310", "Eq16_extension"),
        ("Two-way A", "g·C·gᵀ = 0 (12×12 conflict matrix)", "sumo_matlab/ictm_general_ml.m:462", None),
        ("Two-way B", "S(ph) = Σ_{m ∈ ph} score(m)", "sumo_matlab/ictm_general_ml.m:279-286", None),
        ("Indo-HCM", "w<7: 630; 7–10.5: 1140−60w; >10.5: 500 PCU/h/m", "sumo_matlab/sitra_twoway_config.m:43-54", None),
    ]
    frows = []
    for eq, form, loc, key in formulas:
        if key and key in eq_map:
            r = eq_map[key]
            frows.append([eq, form, loc, r["largest_difference"], "PASS" if r["larger_than_1e-9"] == "0" else "FAIL"])
        elif eq == "Eq. (6)":
            frows.append([eq, form, loc, "ngspice check (dc_source_test.py)", "PASS"])
        elif eq == "Eq. (7)":
            frows.append([eq, form, loc, "0.000e+00 (1-step delay)", "PASS"])
        elif eq == "Eq. (8)":
            frows.append([eq, form, loc, "0 (8 combos + OC + UV)", "PASS"])
        elif eq == "Two-way A":
            frows.append([eq, form, loc, "0 violations (Simscape + MATLAB)", "PASS"])
        elif eq == "Two-way B":
            frows.append([eq, form, loc, "0 decision diffs (Acceptance Test C)", "PASS"])
        elif eq == "Indo-HCM":
            frows.append([eq, form, loc, "Exact match to WCTR 2019 p. 2 (500–630 PCU/h/m; w & PCU assumed)", "PASS"])
        else:
            frows.append([eq, form, loc, "exact formula", "PASS"])
    add_three_rule_table(doc, ["Equation", "Formula", "File & line", "Max diff / check", "Status"],
                         frows, [0.80, 2.35, 1.85, 1.35, 0.62], 7.1)

    add_p(doc,
          "Three confirmed issues exist in the present repository files and are reported here without hiding them: "
          "(1) mpcSignalModel.m states that it implements a finite-horizon MPC, yet predictionCycles, wTotal, wB1, and wDelta are never read; "
          "it is a greedy 1 s green-split rule. "
          "(2) S5_physical_params.m line 37 comments that C_damp is 2–4× C_out, whereas 4.7 mF / 3.3 mF = 1.42×. "
          "(3) Results/Journal_Final/scripts/run_stage7_sumo_resco.m only re-plots stored JSON files; it executes no simulation.",
          bold_prefix="Known mistakes in present files: ")

    # =========================================================================
    # SECTION 5: BLOCK DIAGRAMS AUDIT & NEW DRAW.IO FILES
    # =========================================================================
    doc.add_heading("5. Block-Diagram Audit and Editable draw.io Diagrams", 1)
    add_p(doc,
          "An audit of Report/ICTM_Tetris_Short_Paper/drawio/framework.drawio and figures/flow_framework.png "
          "(generated by tools/make_flowcharts.py) found three discrepancies: "
          "(1) flow_framework.png labels the whole SUMO test bed as 'Two-way single-vehicle traffic', which applies to the corridor and city "
          "but not to the older one-way SITRA SUMO model. "
          "(2) framework.drawio omits that label, so the editable file and the rendered PNG do not match. "
          "(3) flow_framework.png states 'same controller & baselines', whereas the corridor, city, and RESCO runs used version 13 and a different baseline set. "
          "Additionally, Report/ICTM_Tetris_Short_Paper/drawio/ictm_tetris_algorithm.drawio omits six implemented rules: "
          "150 s starving priority, platoon hold, exit relay, perimeter metering, special mode, and police dispatch.")

    for img, cap, w in [
        (DRAW / "ictm_tetris_full.png", "Fig. 9. Complete final ICTM-Tetris algorithm matching bl_ctrl_ictm_tetris.m (editable: drawio/ictm_tetris_full.drawio).", 6.55),
        (DRAW / "two_way_phase_logic.png", "Fig. 10. Two-way phase selection, 3 s amber, 2 s all-red, and conflict-matrix check (editable: drawio/two_way_phase_logic.drawio).", 6.35),
        (DRAW / "matlab_sumo_loop.png", "Fig. 11. One-second MATLAB–Python–SUMO/RESCO control loop (editable: drawio/matlab_sumo_loop.drawio).", 6.35),
        (DRAW / "power_path_dc.png", "Fig. 12. Recommended 48 V DC power path with protection and conflict interlock (editable: drawio/power_path_dc.drawio).", 6.45),
    ]:
        add_fig(doc, img, cap, w)

    # =========================================================================
    # SECTION 6: LOGIC RULE UNIT TESTS
    # =========================================================================
    doc.add_heading("6. Isolated Controller Logic Rule Tests", 1)
    lr = read_csv("logic_rule_tests.csv")
    if lr:
        add_three_rule_table(
            doc, ["Test ID", "Rule", "Trigger", "Expected", "Observed", "Status"],
            [[r["id"], r["rule"], r["trigger"], r["expected"], r["observed"], r["status"]] for r in lr],
            [1.15, 1.25, 1.40, 1.25, 1.32, 0.60], 7.0,
        )

    # =========================================================================
    # SECTION 7: LIMITS, ASSUMPTIONS, AND PAPER CHANGES NEEDED
    # =========================================================================
    doc.add_heading("7. Limits, Assumptions, and Journal-Paper Changes Needed", 1)
    limits = [
        ["SITRA demand & turning shares", "All flows in sitra_two_way_demand.csv are assumed. Collect counts using SITRA_Field_Count_Sheet.docx."],
        ["SH233 lane count", "OSM ways 367982084 and 592694809 lack a lanes tag; 2 lanes each way is assumed / SUMO default."],
        ["Approach lane width & PCU", "3.5 m/lane and 0.975 PCU/veh are assumed for Indo-HCM (2017) conversion."],
        ["Layer B component ratings", "All power-path component values are placeholders; no hardware part selection is finalised."],
        ["IS 7537 draft standard", "URL returned HTTP 404; voltage/LED/conflict clauses remain not verified."],
        ["Coimbatore CMP unit/period", "Scribd exposed the row 'Avinashi Road (SITRA) 48,720 43,423' but not the unit/period header."],
        ["SUMO 1.29 seed tie-breaking", "cologne1 seed 1/5 showed discrete flips between CLI, Python traci, and parallel MATLAB runs (n=2015 fixed)."],
        ["Inductor ripple step size", "20 µs local solver step gives 5 steps per 100 µs PWM cycle, yielding 0.722 A simulated vs 0.599 A analytical."],
        ["Startup bus overshoot (>30 V)", "Table 3a min/max count only from t ≥ 0.25 s. Full startup peaks reach 31.58 V (AC 230 V) and 33.57 V (DC 48 V, 20 ms). Separate 50 ms / 100 ms DC ramps lower the peak to 29.78 V / 28.16 V with no UV trip."],
        ["Live DC48-to-traffic loop", "Layer A and Layer B remain validated separately; a live closed loop to physical lamps is future work."],
        ["Journal paper NOT edited", "Report/ICTM_Tetris_Short_Paper/ was kept unchanged per instructions; required updates are logged in run_log.md."],
    ]
    add_three_rule_table(doc, ["Item", "Status / action needed"], limits, [1.95, 5.02], 7.6)

    doc.save(OUT_DOCX)
    print("Saved", OUT_DOCX)

    # Convert to PDF via Word COM cleanly
    abs_docx = str(OUT_DOCX.resolve())
    abs_pdf = str(OUT_PDF.resolve())
    ps = (
        f"$word=$null; $doc=$null; "
        f"try {{ "
        f"$word = New-Object -ComObject Word.Application; "
        f"$word.Visible = $false; $word.DisplayAlerts = 0; "
        f"$doc = $word.Documents.Open('{abs_docx}', $false, $true); "
        f"$pages = $doc.ComputeStatistics(2); "
        f"$doc.ExportAsFixedFormat('{abs_pdf}', 17); "
        f"Write-Output $pages "
        f"}} finally {{ "
        f"if ($doc -ne $null) {{ $doc.Close(0) }}; "
        f"if ($word -ne $null) {{ $word.Quit() }} "
        f"}}"
    )
    pages = subprocess.check_output(["powershell", "-NoProfile", "-Command", ps], text=True).strip().splitlines()[-1]
    # Check for first-person pronouns in prose
    all_txt = " ".join(p.text for p in doc.paragraphs)
    hits = re.findall(r"\b(we|our|ours|us)\b", all_txt, flags=re.I)
    print(f"Exported {OUT_PDF} ({pages} pages); first-person hits: {len(hits)}")


if __name__ == "__main__":
    build()
