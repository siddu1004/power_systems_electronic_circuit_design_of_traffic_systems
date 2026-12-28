"""Builds the short paper (Word + PDF) from manuscript.md. Usage: python3 tools/build_document.py BUILD_DIR"""
import os, re, subprocess, sys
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
    n, k = m[1], int(m[1])
    return f"### {m[2]}\n\n{m[3]}\n\nPAIR a{n} switch_T{k:02d}_ICTMTetris b{n} switch_T{k:02d}_SITRA :: T{n}: switching of ICTM-Tetris. || T{n}: switching of SITRA MPC.\n\nPAIR c{n} slope_T{k:02d} d{n} bar_T{k:02d} :: T{n}: filling and emptying, eight controllers. || T{n}: mean delay."


t = re.sub(r"^RES (\d+) :: (.+?) :: (.+)$", res, t, flags=re.M)
F, Q, P, T = {}, {}, [], {}
for l in t.split("\n"):
    a = l.split()
    if l.startswith("TAB "): T[a[1]] = len(T) + 1
    if l.startswith("EQ "): Q[a[1]] = len(Q) + 1
    if l.startswith(("FIG ", "LAND ", "PAIR ")): F[a[1]] = len(F) + 1
    if l.startswith("PAIR "): F[a[3]] = len(F) + 1
for d, k in ((F, "F"), (Q, "E"), (T, "T")):
    use = set(re.findall(r"\{%s:(\w+)\}" % k, t)); assert use == set(d), (k, use ^ set(d))
body = "\n".join(l for l in t.split("\n") if not l.startswith(("FIG", "LAND", "PAIR"))); seen = list(dict.fromkeys(re.findall(r"\{F:(\w+)\}", body))); print("first mention out of order:", [a for i, a in enumerate(seen) if i and F[a] < F[seen[i - 1]]])


def fig(m): P.append([(F[m[1]], m[2], float(m[3]), m[4])]); return f"ZZFIG{len(P) - 1}"
def pair(m): P.append([(F[m[1]], m[2], 3.25, m[5]), (F[m[3]], m[4], 3.25, m[6])]); return f"ZZFIG{len(P) - 1}"


LANDS = {m[1] for m in re.finditer(r"^LAND (\S+)", t, re.M)}; LN = {F[k] for k in LANDS}; t = re.sub(r"^(?:FIG|LAND) (\S+) (\S+) (\S+) :: (.+)$", fig, t, flags=re.M); t = re.sub(r"^PAIR (\S+) (\S+) (\S+) (\S+) :: (.+?) \|\| (.+)$", pair, t, flags=re.M)
t = re.sub(r"^EQ (\S+) :: (.+)$", lambda m: "$$" + m[2].replace(r",\qquad", "\\text{,\u2003\u2003}") + "$$", t, flags=re.M)
t = re.sub(r"^TAB (\S+) :: (.+)$", lambda m: f": **Table {T[m[1]]}.** {m[2]}", t, flags=re.M); t = re.sub(r"\{T:(\w+)\}", lambda m: f"Table\u00a0{T[m[1]]}", t)
t = re.sub(r"^ZZFIG(\d+)$", lambda m: f"ZZFIG{m[1]}\n\n" + "\n\n".join(f"ZZCAP {c}" for *_, c in P[int(m[1])]), t, flags=re.M)
t = re.sub(r"\{F:(\w+)\}", lambda m: f"Fig.\u00a0{F[m[1]]}", t); t = re.sub(r"\{E:(\w+)\}", lambda m: f"Eq.\u00a0({Q[m[1]]})", t)
open(f"{B}/m.md", "w").write(t)
subprocess.run(["pandoc", f"{B}/m.md", "-o", f"{B}/raw.docx", "--citeproc", "--csl", "tools/ieee.csl", "--bibliography", "../IEEE_Conference_Paper/refs.bib", "-f", "markdown"], check=True)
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


ps = list(d.paragraphs); lands = []
for i, p in enumerate(ps):
    m = re.fullmatch(r"ZZFIG(\d+)", p.text.strip())
    if not m: continue
    it = P[int(m[1])]; cp = ps[i + 1:i + 1 + len(it)]; runs = []
    for c in cp:
        assert c.text.startswith("ZZCAP"), c.text; rr = [x for x in c._p if x.tag != qn("w:pPr")]; tx = next(x for x in c._p.iter(qn("w:t"))); assert tx.text.startswith("ZZCAP"); tx.text = tx.text[5:].lstrip(); runs.append(rr)
    if len(it) == 1:
        no, f, w, _ = it[0]; p.clear(); p.add_run().add_picture(f"figures/{f}.png", width=Inches(w if no in LN else min(w, 6.5))); p.alignment = AL.CENTER; k = p.paragraph_format; k.keep_with_next, k.space_before, k.space_after = True, Pt(3), Pt(0); q = cp[0].insert_paragraph_before(""); caption(q, no, runs[0]); no in LN and lands.append((p, q))
    else:
        tb = d.add_table(1, 2); nobord(tb); p._p.addprevious(tb._tbl); widths(tb, (W / 2, W / 2)); tb.rows[0]._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        for cell, (no, f, w, _), rr in zip(tb.rows[0].cells, it, runs): a = cell.paragraphs[0]; a.add_run().add_picture(f"figures/{f}.png", width=Inches(w)); k = a.paragraph_format; k.space_after, k.space_before, k.keep_with_next = Pt(0), Pt(2), False; caption(cell.add_paragraph(), no, rr)
        p._p.getparent().remove(p._p)
    for x in cp: x._p.getparent().remove(x._p)
for p in ps:
    if p._p.getparent() is None or p.style.name.startswith("Heading") or p._p.findall(".//" + qn("w:drawing")) or p._p.findall(qn("m:oMathPara")): continue
    k = p.paragraph_format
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
WS = {"Traffic": (2.2, 2.4, 2.1), "Version": (.9, 5.8), "Setting": (2.3, 3.1, 1.3), "Group": (1.7, .9, 4.1)}; todo = [x for x in d.tables if x.rows[0].cells[0].text in WS]; assert len(todo) == len(T)
for tb in todo:
    bd = OxmlElement("w:tblBorders")
    for e, z, c in (("top", 8, "444444"), ("bottom", 8, "444444"), ("insideH", 4, "CCCCCC")):
        x = OxmlElement(f"w:{e}"); bd.append(x)
        for k, v in (("val", "single"), ("sz", z), ("color", c)): x.set(qn("w:" + k), str(v))
    add(tb, bd); widths(tb, WS[tb.rows[0].cells[0].text])
    for i, r in enumerate(tb.rows):
        for c in r.cells:
            for p in c.paragraphs:
                p.paragraph_format.space_before = p.paragraph_format.space_after = Pt(1.5); p.paragraph_format.keep_with_next = i < len(tb.rows) - 1
                for q in p.runs: q.font.size = Pt(9.5); q.bold = i == 0
    nx = tb._tbl.getnext()
    if nx.tag == qn("w:p"): d_p = next(p for p in d.paragraphs if p._p is nx); d_p.paragraph_format.space_before = Pt(8)
dis = [p for p in d.paragraphs if p._p.findall(qn("m:oMathPara"))]; assert len(dis) == len(Q)
for i, p in enumerate(dis, 1):
    e = d.add_table(1, 3); p._p.addprevious(e._tbl); widths(e, (.5, 5.7, .5)); c = e.rows[0].cells
    for x in c: x.vertical_alignment = 1
    q = c[2].paragraphs[0]; q.alignment = AL.RIGHT; q.paragraph_format.space_after = Pt(0); q.add_run(f"({i})").font.size = Pt(10.5); o = c[1].paragraphs[0]._p; o.getparent().replace(o, p._p); p.paragraph_format.space_before = p.paragraph_format.space_after = Pt(2)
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
d.core_properties.title, d.core_properties.author = TITLE, AUTH; d.save(f"{NAME}.docx")
subprocess.run(["soffice", "--headless", "--convert-to", "pdf", f"{NAME}.docx"], check=True, stdout=subprocess.DEVNULL); print(len(F), "figures,", len(Q), "equations;", subprocess.check_output(["pdfinfo", f"{NAME}.pdf"], text=True).split("Pages:")[1].split()[0], "pages; words", len(t.split()))
