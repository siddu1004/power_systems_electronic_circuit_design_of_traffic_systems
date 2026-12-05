"""Build the standalone ICTM-Tetris technical report (.docx and .pdf).

Uses Report/SITRA_without_Tetris.docx as the pandoc style reference so that all
styles (Title, Author, Date, Heading 1/2/3 with SectionNumber + tab, First
Paragraph, Body Text, Compact, Captioned Figure, Image Caption, Table,
VerbatimChar, and OMML equations) match the reference report exactly.

    python -m blocktetris.build_standalone_report
"""
import argparse
import json
import os
import re
import subprocess

import docx
from docx.oxml.ns import qn

from .standalone_part1 import OUT, build_part1
from .standalone_part2 import build_part2


def postprocess_docx(docx_path):
    doc = docx.Document(docx_path)

    # 1. Ensure Table captions ("Table X.Y: ...") use Body Text style
    table_cap_re = re.compile(r"^Table\s+[A-Z0-9]+\.[0-9]+:")
    for p in doc.paragraphs:
        if table_cap_re.match(p.text.strip()) and p.style.name != "Body Text":
            p.style = doc.styles["Body Text"]

    # 2. Ensure Word/LibreOffice updates Table of Contents and fields on open
    st = doc.settings.element
    if st.find(qn("w:updateFields")) is None:
        uf = docx.oxml.parse_xml(
            '<w:updateFields xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" w:val="true"/>'
        )
        st.append(uf)

    doc.save(docx_path)

    # Quick structural audit
    styles_used = sorted({p.style.name for p in doc.paragraphs})
    sec_nums = sum(1 for r in doc.element.body.iter(qn("w:rStyle")) if r.get(qn("w:val")) == "SectionNumber")
    omath_inline = sum(1 for _ in doc.element.body.iter("{http://schemas.openxmlformats.org/officeDocument/2006/math}oMath"))
    omath_para = sum(1 for _ in doc.element.body.iter("{http://schemas.openxmlformats.org/officeDocument/2006/math}oMathPara"))
    toc_sdt = sum(1 for _ in doc.element.body.iter(qn("w:sdt")))
    img_caps = sum(1 for p in doc.paragraphs if p.style.name == "Image Caption")
    tbl_caps = sum(1 for p in doc.paragraphs if table_cap_re.match(p.text.strip()))
    words = sum(len(p.text.split()) for p in doc.paragraphs) + sum(
        len(c.text.split()) for t in doc.tables for r in t.rows for c in r.cells
    )
    print(f"DOCX Audit: {words} words | {len(doc.paragraphs)} paras | {len(doc.tables)} tables")
    print(f"  Styles: {styles_used}")
    print(f"  SectionNumber runs: {sec_nums} | TOC SDTs: {toc_sdt}")
    print(f"  OMML equations: {omath_inline} inline/total, {omath_para} display")
    print(f"  Image Captions: {img_caps} | Table Captions: {tbl_caps}")


def export_pdf_word_com(docx_path, pdf_path):
    """Update TOC fields and export to PDF via Microsoft Word COM on Windows."""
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
    ap.add_argument("--ref", default="Report/SITRA_without_Tetris.docx")
    ap.add_argument("--out", default=os.path.join(OUT, "ICTM_Tetris_Technical_Report.docx"))
    ap.add_argument("--no-pdf", action="store_true")
    args = ap.parse_args()

    S = json.load(open(os.path.join(OUT, "stats.json"), encoding="utf-8"))
    md = build_part1(S).rstrip() + "\n\n" + build_part2(S).lstrip()
    md_path = os.path.join(OUT, "ictm_full_report.md")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(md)
    print(f"Wrote {md_path} ({len(md)} chars)")

    cmd = [
        "pandoc",
        md_path,
        "-f", "markdown+tex_math_dollars+pipe_tables+implicit_figures",
        "--reference-doc=" + args.ref,
        "--number-sections",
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
