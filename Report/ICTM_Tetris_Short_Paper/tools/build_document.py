"""Builds the short paper (Word + PDF) from manuscript.md. Usage: python3 tools/build_document.py BUILD_DIR"""
import glob, json, os, re, shutil, subprocess, sys
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH as AL
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(H); B = sys.argv[1]; os.makedirs(B, exist_ok=True); NAME = "ICTM_Tetris_Journal_Paper"
TITLE = "ICTM-Tetris: A Circuit-Based Traffic Signal Controller for SITRA Junction, Tested in Fourteen Conditions"
AUTH = "Sai Siddardh, Sreedev, R. R. Lekshmi, Dr. S. Sampath Kumar"; W = 6.7; NAVY = RGBColor(0x12, 0x3C, 0x74); INK = RGBColor(0x33, 0x33, 0x33)
t = open("manuscript.md").read()
def res(m):
    n, k = m[1], int(m[1]); return f"### {m[2]}\n\nRPAIR q{n} Z{78 + 2 * k:03d} d{n} Z{79 + 2 * k:03d} :: T{n}: queues of the eight controllers, and queues and greens of ICTM-Tetris. || T{n}: mean delay of the controllers and of the Tetris versions.\n\n{m[3]}"


def png(f):
    """Z028 is original figure 28 of all_120_figures_in_timeline_order.zip, used byte for byte"""
    return glob.glob(f"figures/originals/Fig_{f[1:]}_*.png")[0] if re.fullmatch(r"Z\d{3}", f) else f"figures/{f}.png"


t = re.sub(r"^RES (\d+) :: (.+?) :: (.+)$", res, t, flags=re.M)
F, Q, P, T = {}, {}, [], {}
for l in t.split("\n"):
    a = l.split()
    if l.startswith("TAB "): T[a[1]] = len(T) + 1
    if l.startswith("EQ "): Q[a[1]] = len(Q) + 1
    if l.startswith(("FIG ", "LAND ", "PAIR ", "RPAIR ")): F[a[1]] = len(F) + 1
    if l.startswith(("PAIR ", "RPAIR ")): F[a[3]] = len(F) + 1
for d, k in ((F, "F"), (Q, "E"), (T, "T")):
    use = set(re.findall(r"\{%s:(\w+)\}" % k, t)); assert use == set(d), (k, use ^ set(d))
body = "\n".join(l for l in t.split("\n") if not l.startswith(("FIG", "LAND", "PAIR", "RPAIR", "|"))); seen = list(dict.fromkeys(re.findall(r"\{F:(\w+)\}", body))); print("first mention out of order:", [a for i, a in enumerate(seen) if i and F[a] < F[seen[i - 1]]])


R = set()
def rpair(m): P.append([(F[m[1]], m[2], 3.72, m[5]), (F[m[3]], m[4], 2.86, m[6])]); R.add(len(P) - 1); return f"ZZFIG{len(P) - 1}"
def alg(m): return f"ZZALG **{m[1]}**\n\n" + "\n\n".join("ZZALG " + re.sub(r"^(\d+)\. ", "\\1\u2002", l) for l in m[2].strip().split("\n"))
def fig(m): P.append([(F[m[1]], m[2], float(m[3]), m[4])]); return f"ZZFIG{len(P) - 1}"
def pair(m): P.append([(F[m[1]], m[2], 3.25, m[5]), (F[m[3]], m[4], 3.25, m[6])]); return f"ZZFIG{len(P) - 1}"


LANDS = {m[1] for m in re.finditer(r"^LAND (\S+)", t, re.M)}; LN = {F[k] for k in LANDS}; t = re.sub(r"^(?:FIG|LAND) (\S+) (\S+) (\S+) :: (.+)$", fig, t, flags=re.M); t = re.sub(r"^ALG (.+)\n((?:.+\n)+?)END$", alg, t, flags=re.M); t = re.sub(r"^RPAIR (\S+) (\S+) (\S+) (\S+) :: (.+?) \|\| (.+)$", rpair, t, flags=re.M); t = re.sub(r"^PAIR (\S+) (\S+) (\S+) (\S+) :: (.+?) \|\| (.+)$", pair, t, flags=re.M)
t = re.sub(r"^EQ (\S+) :: (.+)$", lambda m: "$$" + m[2].replace(r",\qquad", "\\text{,\u2003\u2003}") + "$$", t, flags=re.M)
t = re.sub(r"^TAB (\S+) :: (.+)$", lambda m: f": **Table {T[m[1]]}.** {m[2]}", t, flags=re.M); t = re.sub(r"\{T:(\w+)\}", lambda m: f"Table\u00a0{T[m[1]]}", t)
t = re.sub(r"^ZZFIG(\d+)$", lambda m: f"ZZFIG{m[1]}\n\n" + "\n\n".join(f"ZZCAP {c}" for *_, c in P[int(m[1])]), t, flags=re.M)
t = re.sub(r"\{F:(\w+)\}", lambda m: f"Fig.\u00a0{F[m[1]]}", t); t = re.sub(r"\{E:(\w+)\}", lambda m: f"Eq.\u00a0({Q[m[1]]})", t)
json.dump([dict(no=n, file=os.path.basename(png(f)), caption=c) for it in P for n, f, _, c in it], open(f"{B}/figures.json", "w")); open(f"{B}/m.md", "w").write(t)
pandoc_bin = shutil.which("pandoc") or r"C:\Users\saisi\AppData\Local\Pandoc\pandoc.exe"
subprocess.run([pandoc_bin, f"{B}/m.md", "-o", f"{B}/raw.docx", "--citeproc", "--csl", "tools/ieee.csl", "--bibliography", "../IEEE_Conference_Paper/refs.bib", "-f", "markdown"], check=True)
d = Document(f"{B}/raw.docx"); s = d.sections[0]; s.page_width, s.page_height = Inches(8.27), Inches(11.69); s.left_margin = s.right_margin = Inches(.785); s.top_margin, s.bottom_margin, s.footer_distance = Inches(.65), Inches(.65), Inches(.35)
for st in d.styles:
    if st.type == 1:
        st.font.name = "Times New Roman"; rf = st.element.get_or_add_rPr().find(qn("w:rFonts")); [rf.attrib.pop(a) for a in list(rf.attrib) if "Theme" in a]; [rf.set(qn(a), "Times New Roman") for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia")]
for n, z, b, a in (("Heading 1", 15, 14, 5), ("Heading 2", 12.5, 10, 3), ("Heading 3", 11, 6, 1)):
    q = next(x for x in d.styles if x.name == n and x.type == 1); q.font.size, q.font.bold, q.font.color.rgb = Pt(z), True, NAVY; q.paragraph_format.space_before, q.paragraph_format.space_after, q.paragraph_format.keep_with_next = Pt(b), Pt(a), True


def caption(p, no, runs):
    f = p.paragraph_format; p.alignment = AL.LEFT; f.space_before, f.space_after, f.line_spacing, f.right_indent = Pt(1), Pt(3), 1.0, Inches(.12); p.add_run(f"Fig. {no}. ").bold = True; [p._p.append(x) for x in runs]
    for r in p.runs: r.font.size = Pt(9); r.font.color.rgb = INK


def add(tb, el):
    """insert into tblPr in the order that Word expects"""
    pr = tb._tbl.tblPr; later = {"tblBorders": ("tblLayout", "tblCellMar", "tblLook"), "tblCellMar": ("tblLook",)}[el.tag.split("}")[1]]
    at = next((x for x in pr if x.tag.split("}")[1] in later), None); pr.append(el) if at is None else at.addprevious(el)


def nobord(tb):
    m = OxmlElement("w:tblCellMar")
    for e, v in (("left", 0), ("right", 0)): x = OxmlElement(f"w:{e}"); x.set(qn("w:w"), str(v)); x.set(qn("w:type"), "dxa"); m.append(x)
    add(tb, m)


def widths(tb, ws):
    tb.autofit = False
    for g, w in zip(tb._tbl.tblGrid.findall(qn("w:gridCol")), ws): g.set(qn("w:w"), str(int(1440 * w)))
    for r in tb.rows:
        for c, w in zip(r.cells, ws): c.width = Inches(w)


ps = list(d.paragraphs); lands = []; INR = set()
for i, p in enumerate(ps):
    m = re.fullmatch(r"ZZFIG(\d+)", p.text.strip())
    if not m: continue
    it = P[int(m[1])]; cp = ps[i + 1:i + 1 + len(it)]; runs = []
    for c in cp:
        assert c.text.startswith("ZZCAP"), c.text; rr = [x for x in c._p if x.tag != qn("w:pPr")]; tx = next(x for x in c._p.iter(qn("w:t"))); assert tx.text.startswith("ZZCAP"); tx.text = tx.text[5:].lstrip(); runs.append(rr)
    if len(it) == 1:
        no, f, w, _ = it[0]; p.clear(); p.add_run().add_picture(png(f), width=Inches(w if no in LN else min(w, 6.5))); p.alignment = AL.CENTER; k = p.paragraph_format; k.keep_with_next, k.space_before, k.space_after = True, Pt(3), Pt(0); q = cp[0].insert_paragraph_before(""); caption(q, no, runs[0]); no in LN and lands.append((p, q))
    else:
        rs = int(m[1]) in R; tb = d.add_table(1, 2); nobord(tb); p._p.addprevious(tb._tbl); widths(tb, (3.8, 2.9) if rs else (W / 2, W / 2)); tb.rows[0]._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        for cell, (no, f, w, _), rr in zip(tb.rows[0].cells, it, runs): a = cell.paragraphs[0]; a.add_run().add_picture(png(f), width=Inches(w)); k = a.paragraph_format; k.space_after, k.space_before, k.keep_with_next = Pt(0), Pt(2), False; caption(cell.add_paragraph(), no, rr)
        if rs: tx = ps[i + 1 + len(it)]; b = tb.rows[0].cells[1]; b._tc.insert(1, tx._p); INR.add(tx._p)
        p._p.getparent().remove(p._p)
    for x in cp: x._p.getparent().remove(x._p)
for p in ps:
    if p._p.getparent() is None or p.style.name.startswith("Heading") or p._p.findall(".//" + qn("w:drawing")) or p._p.findall(qn("m:oMathPara")): continue
    k = p.paragraph_format
    if p.text.startswith("ZZALG"):
        x = next(x for x in p._p.iter(qn("w:t")) if x.text.startswith("ZZALG")); x.text = x.text[5:].lstrip(); first = not x.text; k.space_before, k.space_after, k.line_spacing, k.left_indent, k.first_line_indent = Pt(4 if first else 0), Pt(1.5), 1.0, Inches(.4), Inches(0 if first else -.2); k.keep_together = True; k.keep_with_next = "ZZALG" in "".join(z.text or "" for z in p._p.getnext().iter(qn("w:t")))
        for r in p.runs: r.font.size = Pt(9.5)
        continue
    if "Caption" in p.style.name:
        k.keep_with_next, k.space_before, k.space_after = True, Pt(4), Pt(3)
        for r in p.runs: r.italic = False; r.font.size = Pt(9.5)
        continue
    bib = p.style.name == "Bibliography"; k.space_before, k.space_after, k.line_spacing, k.widow_control = Pt(0), Pt(2 if bib else 5), 1.0 if bib else 1.05, True; p.alignment = AL.LEFT if bib else AL.JUSTIFY
    for r in p.runs: r.font.size = Pt(9 if bib else 10.5)
    for r in p._p.iter(qn("w:r")):
        if r.getparent().tag == qn("w:hyperlink"):
            e = r.get_or_add_rPr(); z = OxmlElement("w:sz"); z.set(qn("w:val"), "18" if bib else "21"); [e.remove(o) for o in e.findall(qn("w:sz"))]; e.append(z)
    if p._p.pPr is not None and p._p.pPr.numPr is not None: k.space_after = Pt(1)
    nx = p._p.getnext()
    if nx is not None and nx.tag == qn("w:tbl"): k.keep_with_next = True
WS = {"Traffic": (2.1, 3.0, 1.6), "Version": (.9, 5.8), "Setting": (1.9, 1.9, 1.5, 1.4), "Group": (1.45, .85, 4.4), "Equation": (1.35, 1.75, 1.6, 2.0), "Abbreviation": (.95, 2.4, .95, 2.4), "Symbol": (.6, 2.75, .75, 2.6)}; todo = [x for x in d.tables if x.rows[0].cells[0].text in WS]; assert len(todo) == len(T) + 2
for tb in todo:                                  # three rules only: top, below the header, bottom
    h0 = tb.rows[0].cells[0].text; sm = h0 in ("Equation", "Abbreviation", "Symbol"); add(tb, OxmlElement("w:tblBorders")); widths(tb, WS[h0])
    for i, r in enumerate(tb.rows):
        for c in r.cells:
            pr = c._tc.get_or_add_tcPr(); [pr.remove(o) for o in pr.findall(qn("w:tcBorders"))]; bd = OxmlElement("w:tcBorders"); sides = (["top", "bottom"] if i == 0 else []) + (["bottom"] if i == len(tb.rows) - 1 else [])
            for e in sides:
                x = OxmlElement(f"w:{e}"); bd.append(x)
                for k, v in (("val", "single"), ("sz", 4 if i == 0 and e == "bottom" else 8), ("color", "444444")): x.set(qn("w:" + k), str(v))
            at = next((o for o in pr if o.tag.split("}")[1] in ("shd", "noWrap", "tcMar", "vAlign")), None); pr.append(bd) if at is None else at.addprevious(bd)
            for p in c.paragraphs:
                p.alignment = AL.LEFT; p.paragraph_format.space_before = p.paragraph_format.space_after = Pt(.8 if sm else 1.3); p.paragraph_format.keep_with_next = i < len(tb.rows) - 1
                for q in p.runs: q.font.size = Pt(8.5 if sm else 9.5); q.bold = i == 0
                for q in p._p.iter(qn("m:r")): e = q.find(qn("w:rPr")); e = e if e is not None else OxmlElement("w:rPr"); e.getparent() is None and q.insert(1 if q.find(qn("m:rPr")) is not None else 0, e); z = OxmlElement("w:sz"); z.set(qn("w:val"), "17" if sm else "19"); e.append(z)
    nx = tb._tbl.getnext()
    if nx.tag == qn("w:p"): d_p = next(p for p in d.paragraphs if p._p is nx); d_p.paragraph_format.space_before = Pt(8)
dis = [p for p in d.paragraphs if p._p.findall(qn("m:oMathPara"))]; assert len(dis) == len(Q)
for i, p in enumerate(dis, 1):
    e = d.add_table(1, 3); p._p.addprevious(e._tbl); widths(e, (.5, 5.7, .5)); c = e.rows[0].cells
    for x in c: x.vertical_alignment = 1
    q = c[2].paragraphs[0]; q.alignment = AL.RIGHT; q.paragraph_format.space_after = Pt(0); q.add_run(f"({i})").font.size = Pt(10.5); o = c[1].paragraphs[0]._p; o.getparent().replace(o, p._p); p.paragraph_format.space_before = p.paragraph_format.space_after = Pt(2)
XS = "{http://www.w3.org/XML/1998/namespace}space"
for x in d.element.body.iter(qn("wp:inline")): [x.set(a, "0") for a in ("distT", "distB", "distL", "distR")]       # otherwise LibreOffice adds a margin and cuts the picture
for r in list(d.element.body.iter(qn("m:r"))):                                                                   # upright words such as min or max as one run, spaces kept, size of the text
    if r.getparent() is None: continue
    q = r.find(qn("m:t")); up = lambda o: o is not None and o.tag == qn("m:r") and o.find(qn("m:rPr")) is not None and (o.findtext(qn("m:t")) or "").isalpha() and len(o.findtext(qn("m:t"))) == 1 and o.find(qn("m:rPr")).find(qn("m:nor")) is None
    n = r.getnext()
    if up(r) and up(n):
        while up(n): q.text += n.findtext(qn("m:t")); z = n.getnext(); n.getparent().remove(n); n = z
        r.find(qn("m:rPr")).insert(0, OxmlElement("m:nor"))
    q is not None and q.set(XS, "preserve")
    if r.find(qn("w:rPr")) is None: e = OxmlElement("w:rPr"); z = OxmlElement("w:sz"); z.set(qn("w:val"), "21"); e.append(z); q.addprevious(e)
next(x for x in d.styles if x.name == "Normal").font.size = Pt(10.5)
f0 = d.paragraphs[0]
for tx, z, b, c, a in ((TITLE, 19, True, NAVY, 8), (AUTH, 11.5, False, None, 2), ("Department of Electrical and Electronics Engineering, Amrita Vishwa Vidyapeetham, Coimbatore, India", 10.5, False, None, 6)):
    p = f0.insert_paragraph_before(""); r = p.add_run(tx); r.font.size = Pt(z); r.bold = b; p.alignment = AL.CENTER; p.paragraph_format.space_after = Pt(a)
    if c: r.font.color.rgb = c
fp = s.footer.paragraphs[0]; fp.alignment = AL.CENTER
for k, x in (("begin", None), (None, "PAGE"), ("end", None)):
    r = fp.add_run(); r.font.size = Pt(9); e = OxmlElement("w:fldChar" if k else "w:instrText"); r._r.append(e)
    if k: e.set(qn("w:fldCharType"), k)
    else: e.text = x
if lands:                                       # the landscape pages form one section of their own
    import copy
    base = d.element.body.sectPr
    def close(before, land):
        x = copy.deepcopy(base); z = x.find(qn("w:pgSz"))
        if land: w, h = z.get(qn("w:w")), z.get(qn("w:h")); z.set(qn("w:w"), h); z.set(qn("w:h"), w); z.set(qn("w:orient"), "landscape")
        before._p.get_or_add_pPr().append(x)
    prev = lands[0][0]._p.getprevious(); close(next(p for p in d.paragraphs if p._p is prev), False); close(lands[-1][1], True)
    for p, _ in lands[1:]: p.paragraph_format.page_break_before = True
for e in d.styles.element.iter(qn("w:tblStylePr")): [q.getparent().remove(q) for q in list(e.iter(qn("w:tcBorders")))]   # Word would draw a line under every equation and figure pair
d.core_properties.title, d.core_properties.author = TITLE, AUTH; d.save(f"{NAME}.docx")
if shutil.which("soffice") and shutil.which("pdfinfo"):
    subprocess.run(["soffice", "--headless", "--convert-to", "pdf", f"{NAME}.docx"], check=True, stdout=subprocess.DEVNULL)
    pages = subprocess.check_output(["pdfinfo", f"{NAME}.pdf"], text=True).split("Pages:")[1].split()[0]
else:
    abs_docx = os.path.abspath(f"{NAME}.docx")
    abs_pdf = os.path.abspath(f"{NAME}.pdf")
    ps = (
        f"$word = $null; $doc = $null; "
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
json.dump({"pages": int(pages), "figures": len(F), "equations": len(Q), "tables": len(T), "words": len(t.split())}, open(f"{B}/meta.json", "w"))
print(len(F), "figures,", len(Q), "equations;", pages, "pages; words", len(t.split()))
