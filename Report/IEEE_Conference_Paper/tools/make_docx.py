"""Build Word versions of the paper (single- and double-column) from main.tex.

Figure, table, section and equation numbers are taken from the LaTeX .aux file, so
the Word files use the same numbering as the PDF. Usage (from the paper folder):
    python3 tools/make_docx.py <main.aux> <ieee.csl> <out_dir>
Needs pandoc (>= 3.1) and python-docx.
"""
import copy, os, re, subprocess, sys, tempfile
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt

aux, csl, outdir = sys.argv[1], sys.argv[2], sys.argv[3]
here = os.getcwd()
WIDE = {"fig_hw.png", "fig_pe.png", "fig_matlab_t1_t14.png", "fig_sumo_summary.png", "fig_resco.png"}

# ------------------------------------------------------------------ labels from the LaTeX build
lab = {}


def group(s, i):
    """Return the balanced {...} group starting at s[i] == '{' and the index after it."""
    depth = 0
    for j in range(i, len(s)):
        depth += {"{": 1, "}": -1}.get(s[j], 0)
        if depth == 0:
            return s[i + 1:j], j + 1
    raise ValueError("unbalanced")


A = open(aux).read()
for m in re.finditer(r"\\newlabel\{([^}]*)\}", A):
    outer, _ = group(A, m.end())
    first, _ = group(outer, 0)
    val = re.sub(r"\\[a-zA-Z]+\s*", "", first).replace("{", "").replace("}", "").strip()
    lab[m.group(1)] = val
tex = open("main.tex").read()


def set_widths(tbl, widths):
    """Fix table column widths (inches) in the cells, the grid and the table width, so Word and LibreOffice agree."""
    t = tbl._tbl
    tw = int(sum(widths) * 1440)
    pr = t.tblPr
    w = pr.find(qn("w:tblW"))
    if w is None:
        w = OxmlElement("w:tblW"); pr.append(w)
    w.set(qn("w:w"), str(tw)); w.set(qn("w:type"), "dxa")
    lay = pr.find(qn("w:tblLayout"))
    if lay is None:
        lay = OxmlElement("w:tblLayout"); pr.append(lay)
    lay.set(qn("w:type"), "fixed")
    grid = t.tblGrid
    for gc, wi in zip(grid.findall(qn("w:gridCol")), widths):
        gc.set(qn("w:w"), str(int(wi * 1440)))
    for row in tbl.rows:
        for cell, wi in zip(row.cells, widths):
            cell.width = Inches(wi)

# ------------------------------------------------------------------ pre-processing for pandoc
tex = re.sub(r"(?m)^\s*%.*$", "", tex)                                  # comment lines
tex = re.sub(r"(?<!\\)%.*", "", tex)                                     # trailing comments
tex = re.sub(r"\\eqref\{([^}]*)\}", lambda m: f"({lab[m.group(1)]})", tex)
tex = re.sub(r"\\ref\{([^}]*)\}", lambda m: lab[m.group(1)], tex)
# title / authors
a, b = tex.index(r"\author{"), tex.index(r"\maketitle")
tex = tex[:a] + r"""\maketitle
\begin{center}
AUTHORLINE1

AUTHORLINE2
\end{center}
""" + tex[b + len(r"\maketitle"):]
tex = tex.replace(r"\begin{IEEEkeywords}", r"\noindent\textbf{\textit{Index Terms}}---").replace(r"\end{IEEEkeywords}", "")
tex = tex.replace(r"\begin{abstract}", r"\noindent\textbf{\textit{Abstract}}---").replace(r"\end{abstract}", "")
tex = re.sub(r"\\shortstack\{([^}]*)\}", lambda m: m.group(1).replace(r"\\", " "), tex)
tex = re.sub(r"\\resizebox\{[^}]*\}\{!\}\{", "", tex)
tex = tex.replace(r"\end{tabular}}", r"\end{tabular}")
tex = tex.replace("figure*", "figure")
tex = re.sub(r"([A-Za-z])\$_\{([^}$]*)\}", r"$\1_{\2}", tex)   # e.g. g$_{\max}$ -> $g_{\max}$
tex = tex.replace(r"$^\circ$", "°")
for x, y in ((r"\Bigl(", "("), (r"\Bigr)", ")"), (r"\bigl(", "("), (r"\bigr)", ")"), (r"\tfrac", r"\frac")):
    tex = tex.replace(x, y)


# captions: add the PDF numbering ("Fig. 3." / "TABLE II")
def fixfloat(env, prefix):
    global tex
    out, pos = [], 0
    for m in re.finditer(r"\\begin\{" + env + r"\}.*?\\end\{" + env + r"\}", tex, re.S):
        block = m.group(0)
        lm = re.search(r"\\label\{([^}]*)\}", block)
        if lm:
            n = lab[lm.group(1)]
            block = block.replace(r"\caption{", r"\caption{" + prefix(n), 1)
        out.append(tex[pos:m.start()]); out.append(block); pos = m.end()
    out.append(tex[pos:]); tex = "".join(out)


fixfloat("figure", lambda n: f"Fig. {n}. ")
fixfloat("table", lambda n: f"TABLE {n}. ")
# algorithm -> numbered list
m = re.search(r"\\begin\{algorithm\}.*?\\end\{algorithm\}", tex, re.S)
alg = m.group(0)
cap = re.search(r"\\caption\{(.*?)\}\n", alg).group(1)
body = alg[alg.index(r"\begin{algorithmic}"):alg.index(r"\end{algorithmic}")]
lines = []
for ln in body.splitlines()[1:]:
    ln = ln.strip()
    if ln.startswith(r"\State"):
        lines.append(r"\item " + ln[6:].strip())
    elif ln.startswith(r"\If{"):
        lines.append(r"\item \textbf{if} " + ln[4:-1] + r" \textbf{then}" + "\n" + r"\begin{enumerate}")
    elif ln.startswith(r"\ElsIf{"):
        lines.append(r"\end{enumerate}" + "\n" + r"\item \textbf{else if} " + ln[7:-1] + r" \textbf{then}" + "\n" + r"\begin{enumerate}")
    elif ln.startswith(r"\EndIf"):
        lines.append(r"\end{enumerate}" + "\n" + r"\item \textbf{end if}")
tex = tex.replace(alg, "\n\\noindent\\textbf{Algorithm " + lab["alg:ictm"] + ".} " + cap + "\n\n\\begin{enumerate}\n" + "\n".join(lines) + "\n\\end{enumerate}\n")
tex = re.sub(r"\\bibliographystyle\{[^}]*\}\s*\\bibliography\{[^}]*\}", r"\\section*{References}", tex)

tmp = os.environ.get("DOCX_TMP") or tempfile.mkdtemp()
src = os.path.join(tmp, "paper.tex")
open(src, "w").write(tex)
raw = os.path.join(tmp, "raw.docx")
subprocess.run(["pandoc", src, "-f", "latex", "-t", "docx", "--citeproc", "--bibliography", "refs.bib", "--csl", csl,
                "--resource-path", "figures", "-o", raw], check=True)

AUTH1 = "Author One, Author Two, Author Three, Supervisor Name"
AUTH2 = "Department of Electrical and Electronics Engineering, Amrita Vishwa Vidyapeetham, Coimbatore, India"


def fix_fonts(style):
    rf = style.element.get_or_add_rPr().get_or_add_rFonts()
    for k in ("asciiTheme", "hAnsiTheme", "eastAsiaTheme", "cstheme"):
        rf.attrib.pop(qn(f"w:{k}"), None)
    for k in ("ascii", "hAnsi", "eastAsia", "cs"):
        rf.set(qn(f"w:{k}"), "Times New Roman")


def sectpr(cols, margins, kind="continuous"):
    s = OxmlElement("w:sectPr")
    t = OxmlElement("w:type"); t.set(qn("w:val"), kind); s.append(t)
    pg = OxmlElement("w:pgSz"); pg.set(qn("w:w"), "12240"); pg.set(qn("w:h"), "15840"); s.append(pg)
    mg = OxmlElement("w:pgMar")
    for k, v in zip(("top", "right", "bottom", "left", "header", "footer", "gutter"), margins + (720, 720, 0)):
        mg.set(qn(f"w:{k}"), str(v))
    s.append(mg)
    c = OxmlElement("w:cols"); c.set(qn("w:num"), str(cols)); c.set(qn("w:space"), "360"); s.append(c)
    return s


def end_section_at(par, cols, margins):
    pPr = par._p.get_or_add_pPr()
    pPr.append(sectpr(cols, margins))


def build(two_col, path):
    d = Document(raw)
    margins = (1080, 1080, 1080, 1080) if two_col else (1440, 1440, 1440, 1440)  # twips
    textw = 7.0 if two_col else 6.5
    colw = (textw - 0.25) / 2 if two_col else textw
    st = {x.name: x for x in d.styles}
    for name in ("Normal", "Body Text", "First Paragraph", "Compact", "Abstract", "Bibliography"):
        if name in st:
            f = st[name].font; f.name = "Times New Roman"; f.size = Pt(10)
            fix_fonts(st[name])
            pf = st[name].paragraph_format; pf.space_after = Pt(2); pf.space_before = Pt(0)
    for name, size in (("Heading 1", 10), ("Heading 2", 10), ("Heading 3", 10), ("Title", 22),
                       ("Image Caption", 8), ("Table Caption", 8), ("Captioned Figure", 8)):
        if name in st:
            f = st[name].font; f.name = "Times New Roman"; f.size = Pt(size); f.color.rgb = None
            f.bold = False
            fix_fonts(st[name])
    st["Heading 1"].font.small_caps = True
    st["Heading 2"].font.italic = True
    if "Bibliography" in st:
        st["Bibliography"].font.size = Pt(8)
    body_pars = d.paragraphs
    for p in body_pars:
        if p.style.name in ("Heading 1",):
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        elif p.style.name in ("Body Text", "First Paragraph", "Compact", "Normal"):
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        if p.text.strip() == "AUTHORLINE1":
            p.text = AUTH1; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        elif p.text.strip() == "AUTHORLINE2":
            p.text = AUTH2; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for r in p.runs:
                r.italic = True
    for p in d.paragraphs:
        if p.style.name == "Title":
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    # image sizes
    for shp in d.inline_shapes:
        wide = shp.width > Inches(5.0)          # wide figures are drawn 7.0 in wide, the others 3.45 in
        ratio = shp.height / shp.width
        w = textw if wide else (min(colw, 3.45) if two_col else 3.45)
        shp.width = Inches(w); shp.height = int(Inches(w) * ratio)
    # mark wide figures (found by their caption text, which pandoc keeps next to the image)
    if two_col:
        pars = d.paragraphs
        # title block (everything before the abstract) in one column
        for i, p in enumerate(pars):
            if p.text.startswith("Abstract"):
                end_section_at(pars[i - 1], 1, margins)
                break
        for i, p in enumerate(pars):
            imgs = p._p.findall(".//" + qn("wp:inline"))
            if not imgs:
                continue
            if shp_is_wide(p):
                # 2-col section ends before the figure, 1-col section ends at its caption
                if i > 0:
                    end_section_at(pars[i - 1], 2, margins)
                cap = pars[i + 1] if i + 1 < len(pars) else p
                end_section_at(cap, 1, margins)
        # tables with more than four columns span the page as well
        from docx.text.paragraph import Paragraph
        for tbl in d.tables:
            if len(tbl.columns) <= 4:
                share = [0.56, 0.26, 0.18] if len(tbl.columns) == 3 else [1 / len(tbl.columns)] * len(tbl.columns)
                set_widths(tbl, [colw * x for x in share])
                continue
            t = tbl._tbl
            before = t.getprevious()         # skip the caption paragraph and bookmarks
            seen_caption = False
            while before is not None and not (before.tag == qn("w:p") and seen_caption):
                if before.tag == qn("w:p"):
                    seen_caption = True
                before = before.getprevious()
            if before is not None:
                end_section_at(Paragraph(before, d._body), 2, margins)
            w0 = 2.0
            set_widths(tbl, [w0] + [(textw - w0) / (len(tbl.columns) - 1)] * (len(tbl.columns) - 1))
            spacer = OxmlElement("w:p")
            t.addnext(spacer)
            end_section_at(Paragraph(spacer, d._body), 1, margins)
    else:
        for tbl in d.tables:
            n = len(tbl.columns)
            if n == 3:
                set_widths(tbl, [textw * 0.6, textw * 0.24, textw * 0.16])
            else:
                set_widths(tbl, [2.0] + [(textw - 2.0) / (n - 1)] * (n - 1))
    # final section
    body = d.element.body
    old = body.find(qn("w:sectPr"))
    if old is not None:
        body.remove(old)
    fin = sectpr(2 if two_col else 1, margins, "continuous")
    body.append(fin)
    d.save(path)


def shp_is_wide(p):
    for inl in p._p.findall(".//" + qn("wp:inline")):
        ext = inl.find(qn("wp:extent"))
        if ext is not None and int(ext.get("cx")) > Inches(5.0):
            return True
    return False


os.makedirs(outdir, exist_ok=True)
build(False, os.path.join(outdir, "ICTM_Tetris_paper_single_column.docx"))
build(True, os.path.join(outdir, "ICTM_Tetris_paper_double_column.docx"))
print("written to", outdir)
