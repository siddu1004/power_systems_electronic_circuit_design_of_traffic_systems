"""Build the 100% MATLAB/Simscape SITRA + ICTM-Tetris Research Report (.docx and .pdf).

Matches Report/SITRA_Research_Report.pdf formatting (clean single-numbered headings,
Team 22 author block, native Word TOC, horizontal dividers between results, OMML
equations, and 34 MATLAB/Simscape figures). Every numerical value is computed strictly
from committed native MATLAB R2026a / Simscape CSV outputs (zero SUMO data).

    python -m blocktetris.build_matlab_research_report
"""
import argparse
import csv
import os
import re
import subprocess
import numpy as np
from scipy.stats import ttest_rel, wilcoxon
import docx
from docx.oxml.ns import qn

from .matlab_report_part1 import build_matlab_part1
from .matlab_report_part2 import build_matlab_part2


def compute_matlab_stats():
    rows = list(csv.DictReader(open("Results/baselines/baseline_runs_per_seed.csv", encoding="utf-8")))
    by = {(r["Scenario"], r["Seed"], r["Controller"]): float(r["AvgDelay_s"]) for r in rows}
    keys = sorted({(r["Scenario"], r["Seed"]) for r in rows if r["Scenario"] != "T6"})
    ic = np.array([by[(s, sd, "ICTM_Tetris")] for s, sd in keys])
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
    ap.add_argument("--ref", default="Report/SITRA_Research_Report.docx")
    ap.add_argument("--out", default="Report/SITRA_ICTM_Tetris_MATLAB_Report.docx")
    ap.add_argument("--no-pdf", action="store_true")
    args = ap.parse_args()

    mat_bl = list(csv.DictReader(open("Results/baselines/baseline_comparison.csv", encoding="utf-8")))
    mat_s5 = list(csv.DictReader(open("Results/S5_physical/controller_clearance_physical.csv", encoding="utf-8")))
    mat_el = list(csv.DictReader(open("Results/S5_physical/ictm_tetris_electrical_suite.csv", encoding="utf-8")))
    mat_rt = list(csv.DictReader(open("Results/ICTM_MATLAB/matlab_runtime_and_power.csv", encoding="utf-8")))
    mat_pe = list(csv.DictReader(open("Results/power_electronics/pe_5ctrl_summary.csv", encoding="utf-8")))

    D = dict(
        mat_bl=mat_bl,
        mat_s5=mat_s5,
        mat_el=mat_el,
        mat_pe=mat_pe,
        rt={r["Controller"]: r for r in mat_rt},
        el={r["Controller"]: r for r in mat_el},
        stats=compute_matlab_stats(),
    )

    md = build_matlab_part1(D).rstrip() + "\n\n" + build_matlab_part2(D).lstrip()
    md_path = "Report/SITRA_ICTM_Tetris_MATLAB_Report.md"
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(md)
    print(f"Wrote {md_path} ({len(md)} chars)")

    # Verify zero SUMO leakage
    sumo_hits = len(re.findall(r"\bsumo\b", md, re.I))
    print(f"SUMO mentions in MATLAB-only report: {sumo_hits}")

    # Notice: NO --number-sections so headings match Report/SITRA_Research_Report.pdf cleanly!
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
        print("Saved", pdf_path)


if __name__ == "__main__":
    main()
