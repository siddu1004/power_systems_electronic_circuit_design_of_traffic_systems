"""Build the Complete SITRA + ICTM-Tetris Technical Report (.docx and .pdf).

Combines all MATLAB R2026a, Simulink, Simscape Electrical, Python Circuit,
SUMO Coimbatore Corridor (31 signals) & Full City (333 signals), RESCO (8 maps),
and complete codebase documentation (46 .m, 4 .slx, 40 .py).

    python -m blocktetris.build_complete_report
"""
import argparse
import csv
import json
import os
import re
import subprocess
import numpy as np
from scipy.stats import ttest_rel, wilcoxon
import docx
from docx.oxml.ns import qn

from .complete_report_part1 import build_complete_part1
from .complete_report_part2 import build_complete_part2
from .complete_report_part3 import build_complete_part3
from .complete_report_part4 import build_complete_part4

DEFAULT_REF = r"C:\Users\saisi\.gemini\antigravity\brain\ed858b0c-c4a5-4fca-9fa9-a1171c5c2ab7\scratch\ref_doc.docx"
CODEBASE_INV = r"C:\Users\saisi\.gemini\antigravity\brain\ed858b0c-c4a5-4fca-9fa9-a1171c5c2ab7\scratch\codebase_deep_inv.json"


def compute_matlab_stats():
    rows = list(csv.DictReader(open("Results/baselines/baseline_runs_per_seed.csv", encoding="utf-8")))
    by = {(r["Scenario"], r["Seed"], r["Controller"]): float(r["AvgDelay_s"]) for r in rows}
    keys = sorted({(r["Scenario"], r["Seed"]) for r in rows if r["Scenario"] != "T6"})
    ic = np.array([by[(s, sd, "ICTMTetris")] for s, sd in keys])
    out = {}
    for b in ["SITRA", "Webster", "Actuated", "MaxPressure"]:
        bv = np.array([by[(s, sd, b)] for s, sd in keys])
        diff = ic - bv
        _, p_t = ttest_rel(ic, bv)
        _, p_w = wilcoxon(ic, bv)
        se = diff.std(ddof=1) / np.sqrt(len(keys))
        out[b] = dict(
            n=len(keys),
            wins=int((ic < bv).sum()),
            mean_diff=float(diff.mean()),
            ci_lo=float(diff.mean() - 1.96 * se),
            ci_hi=float(diff.mean() + 1.96 * se),
            pct=float(100.0 * (ic.mean() / bv.mean() - 1.0)),
            p_t=float(p_t),
            p_w=float(p_w),
        )
    return out


def postprocess_docx(docx_path):
    doc = docx.Document(docx_path)
    table_cap_re = re.compile(r"^Table\s+[A-Z0-9]+\.[0-9]+:")
    for p in doc.paragraphs:
        if table_cap_re.match(p.text.strip()) and p.style.name != "Body Text":
            p.style = doc.styles["Body Text"]

    st = doc.settings.element
    if st.find(qn("w:updateFields")) is None:
        uf = docx.oxml.parse_xml(
            '<w:updateFields xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" w:val="true"/>'
        )
        st.append(uf)
    doc.save(docx_path)

    omath_inline = sum(1 for _ in doc.element.body.iter("{http://schemas.openxmlformats.org/officeDocument/2006/math}oMath"))
    omath_para = sum(1 for _ in doc.element.body.iter("{http://schemas.openxmlformats.org/officeDocument/2006/math}oMathPara"))
    img_caps = sum(1 for p in doc.paragraphs if p.style.name == "Image Caption")
    tbl_caps = sum(1 for p in doc.paragraphs if table_cap_re.match(p.text.strip()))
    words = sum(len(p.text.split()) for p in doc.paragraphs) + sum(
        len(c.text.split()) for t in doc.tables for r in t.rows for c in r.cells
    )
    print(f"DOCX Audit: {words} words | {len(doc.paragraphs)} paras | {len(doc.tables)} tables")
    print(f"  OMML equations: {omath_inline} inline/total, {omath_para} display")
    print(f"  Image Captions: {img_caps} | Table Captions: {tbl_caps}")


def export_pdf_word_com(docx_path, pdf_path):
    abs_docx = os.path.abspath(docx_path)
    abs_pdf = os.path.abspath(pdf_path)
    ps = f"""
$ErrorActionPreference = "Stop"
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {{
    $doc = $word.Documents.Open("{abs_docx}")
    foreach ($toc in $doc.TablesOfContents) {{
        $toc.Update()
    }}
    $doc.Fields.Update() | Out-Null
    $doc.Repaginate()
    $doc.Save()
    $doc.ExportAsFixedFormat("{abs_pdf}", 17)
    $doc.Close($false)
}} finally {{
    $word.Quit()
    [System.Runtime.Interopservices.Marshal]::ReleaseComObject($word) | Out-Null
}}
"""
    subprocess.run(["powershell", "-NoProfile", "-Command", ps], check=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ref", default=DEFAULT_REF)
    ap.add_argument("--out", default="Report/SITRA_ICTM_Tetris_Complete_Report.docx")
    ap.add_argument("--no-pdf", action="store_true")
    args = ap.parse_args()

    mat_bl = list(csv.DictReader(open("Results/baselines/baseline_comparison.csv", encoding="utf-8")))
    mat_bl_seed = list(csv.DictReader(open("Results/baselines/baseline_runs_per_seed.csv", encoding="utf-8")))
    mat_s5 = list(csv.DictReader(open("Results/S5_physical/controller_clearance_physical.csv", encoding="utf-8")))
    mat_el = list(csv.DictReader(open("Results/S5_physical/ictm_tetris_electrical_suite.csv", encoding="utf-8")))
    mat_rt = list(csv.DictReader(open("Results/ICTM_MATLAB/matlab_runtime_and_power.csv", encoding="utf-8")))
    mat_pe = list(csv.DictReader(open("Results/power_electronics/pe_5ctrl_summary.csv", encoding="utf-8")))
    mat_pd = list(csv.DictReader(open("Results/PartD_Integrated_Validation/PartD_Summary.csv", encoding="utf-8")))

    D = dict(
        mat_bl=mat_bl,
        mat_bl_seed=mat_bl_seed,
        mat_s5=mat_s5,
        mat_el=mat_el,
        mat_pe=mat_pe,
        mat_pd=mat_pd,
        rt={r["Controller"]: r for r in mat_rt},
        mat_stats=compute_matlab_stats(),
        sitra_py=json.load(open("Results/BlockTetris/sitra/results.json", encoding="utf-8")),
        sumo07=json.load(open("Results/BlockTetris/sumo_peelamedu/results_x0.07.json", encoding="utf-8")),
        sumo10=json.load(open("Results/BlockTetris/sumo_peelamedu/results_x0.1.json", encoding="utf-8")),
        city=json.load(open("Results/BlockTetris/sumo_city/results_x0.03.json", encoding="utf-8")),
        resco=json.load(open("Results/BlockTetris/resco/results.json", encoding="utf-8")),
        codebase_inv=json.load(open(CODEBASE_INV, encoding="utf-8")),
        sumo07_summary={},
        sumo10_summary={},
        city_summary={},
    )

    parts = [
        build_complete_part1(D).rstrip(),
        build_complete_part2(D).strip(),
        build_complete_part3(D).strip(),
        build_complete_part4(D).lstrip(),
    ]
    md = "\n\n".join(parts)
    md_path = "Report/SITRA_ICTM_Tetris_Complete_Report.md"
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(md)
    print(f"Wrote {md_path} ({len(md)} chars)")

    cmd = [
        "pandoc",
        md_path,
        "-f", "markdown+tex_math_dollars+pipe_tables+implicit_figures",
        "--reference-doc=" + args.ref,
        "--toc",
        "--toc-depth=3",
        "--resource-path=.",
        "-o", args.out,
    ]
    subprocess.run(cmd, check=True)
    postprocess_docx(args.out)
    print("Saved", args.out)

    if not args.no_pdf:
        pdf_path = args.out.replace(".docx", ".pdf")
        export_pdf_word_com(args.out, pdf_path)
        import pymupdf as fitz
        pdf = fitz.open(pdf_path)
        print(f"Saved {pdf_path} ({len(pdf)} pages)")


if __name__ == "__main__":
    main()
