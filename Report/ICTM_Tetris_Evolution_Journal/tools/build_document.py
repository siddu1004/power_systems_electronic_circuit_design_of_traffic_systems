"""Builds the evolution paper (Word + PDF) from manuscript_part*.md: numbers figures/equations, checks that every one is
referenced, fills the per-test tables from the result files, and writes FIGURE_INDEX.md. Run: python3 tools/build_document.py"""
import csv, glob, os, re, subprocess, sys
import numpy as np
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from PIL import Image
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ROOT = os.path.dirname(os.path.dirname(H)); os.chdir(H)
NAME = "ICTM_Tetris_Evolution_Journal_DRAFT"; BUILD = sys.argv[1]; os.makedirs(f"{BUILD}/img", exist_ok=True)
TITLE = "From SITRA Junction to ICTM-Tetris: Fourteen Tests, Fourteen Versions and One Circuit"
SUB = "How a capacitor model of a Coimbatore junction became a city traffic controller"
txt = "\n".join(open(f).read() for f in sorted(glob.glob("manuscript_part*.md")))
Z = np.load("data/bench_T1_T14_rerun.npz"); NM = list(Z["names"])
R = {(r["Scenario"], r["Controller"].replace("-", "").replace(" ", "")): r for r in csv.DictReader(open(f"{ROOT}/Results/Journal_Final/data/baseline_comparison_8ctrl.csv"))}
LB = dict(SITRA="SITRA MPC", Webster="Webster", Actuated="Actuated", MaxPressure="Max-Pressure", SOTL="SOTL", CycleMP="Cycle MP", CapBP="Cap.-aware BP", ICTMTetris="ICTM-Tetris")
KEY = {k: k if ("T1", k) in R else next(c for s, c in R if c.lower().startswith(k.lower()[:5])) for k in LB}


def num(v, f="{:.0f}"):
    v = float(v); return "–" if np.isnan(v) else f.format(v)


def test(m):
    i = int(m.group(1)); w = i >= 5; hd = ["Controller", "Delay, tuning (s)", "Delay, unseen (s)", "Mean queue (veh)", "Served (veh)", "Level of service"] + (["Recovery (s)", "Excess (veh·s)"] if w else [])
    out = []
    for k, l in LB.items():
        r = R[f"T{i}", KEY[k]]; j = NM.index(k); assert abs(float(r["AvgDelay_s"]) - Z["tuning"][i - 1, j]) < .001
        c = [l, f"{Z['tuning'][i-1, j]:.1f}", f"{Z['unseen'][i-1, j]:.1f}", num(r["AvgQueue_veh"], "{:.1f}"), num(r["Throughput_veh"]), r["LOS"]] + ([num(r["ClearTime_s"]), num(r["ExcessVehS"])] if w else [])
        out.append("| " + " | ".join(f"**{x}**" if k == "ICTMTetris" else x for x in c) + " |")
    note = " Recovery is the mean over the runs that recovered; – means that no run did." if w else ""
    return (f"FIG q{i} stage_12 T{i:02d}_*_queues :: T{i}: (a) queues of the eight controllers, (b) branch queues and (c) greens of ICTM-Tetris in one run.{' Shaded: the event.' if w and i != 8 else ''}\n\n"
            f"FIG d{i} stage_12 T{i:02d}_*_mean_delay :: T{i}: mean delay of the eight controllers and of every Tetris version.\n\n"
            "| " + " | ".join(hd) + " |\n|" + "---|" * len(hd) + "\n" + "\n".join(out) + f"\n\n: T{i}: results of the eight controllers on the bench.{note}\n")


txt = re.sub(r"^TEST (\d+)$", test, txt, flags=re.M)
fig, eq, idx, SZ = {}, {}, [], []
for m in re.finditer(r"^(FIG|EQ) (\S+)", txt, re.M): d = fig if m[1] == "FIG" else eq; assert m[2] not in d, m[2]; d[m[2]] = len(d) + 1
used = {k: set(re.findall(r"\{%s:(\w+)\}" % k, txt)) for k in "FE"}
assert used["F"] == set(fig), used["F"] ^ set(fig)
print("equations not referenced:", set(eq) - used["E"]); assert used["E"] == set(eq)


def dofig(m):
    k, st, pre, cap = m[1], m[2], m[3], m[4]; f = [g for g in glob.glob(f"figures/{st}*/{pre}*.png")]; assert len(f) == 1, (k, f)
    w, h = Image.open(f[0]).size; W = min({"dict": 5.7}.get(k, 6.7), 8.1 * w / h); SZ.append(W); idx.append((fig[k], f[0], cap)); q = f"{BUILD}/img/{os.path.basename(f[0])}"
    Image.open(f[0]).convert("RGB").quantize(256, dither=Image.Dither.NONE).save(q, optimize=True, dpi=(250, 250))
    return f"![**Fig. {fig[k]}.** {cap}]({q}){{width={W:.2f}in}}"


txt = re.sub(r"^FIG (\S+) (\S+) (\S+) :: (.+)$", dofig, txt, flags=re.M)
txt = re.sub(r"^EQ (\S+) :: (.+)$", lambda m: "$$" + m[2].replace(r",\qquad", r"\text{  ,    }") + "$$", txt, flags=re.M)
txt = re.sub(r"\{F:(\w+)\}", lambda m: f"Fig.\u00a0{fig[m[1]]}", txt); txt = re.sub(r"\{E:(\w+)\}", lambda m: f"Eq.\u00a0({eq[m[1]]})", txt)
n = [0]
def tab(m): n[0] += 1; return f": **Table {n[0]}.** {m[1]}"
txt = re.sub(r"^: (.+)$", tab, txt, flags=re.M)
allf = {g for g in glob.glob("figures/*/*.png")}; print(len(fig), "figures,", len(eq), "equations,", n[0], "tables; files not used:", allf - {f for _, f, _ in idx})
open("FIGURE_INDEX.md", "w").write("# Figure index, in timeline order\n\n| Fig. | File | What it shows |\n|---|---|---|\n" + "".join(f"| {a} | [{os.path.basename(b)}]({b}) | {c} |\n" for a, b, c in idx))
md = f"{BUILD}/m.md"; open(md, "w").write(txt)
subprocess.run(["pandoc", md, "-o", f"{BUILD}/raw.docx", "--citeproc", "--csl", "tools/ieee.csl", "--bibliography", "../IEEE_Conference_Paper/refs.bib", "--resource-path", ".", "-f", "markdown"], check=True)

BLUE = RGBColor(0x1F, 0x3A, 0x6E)


def fld(p, code):
    for t, x in (("begin", None), (None, code), ("end", None)):
        r = p.add_run()
        if t: e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), t)
        else: e = OxmlElement("w:instrText"); e.text = x
        r._r.append(e)


def finish(pages):
    d = Document(f"{BUILD}/raw.docx"); s = d.sections[0]; s.page_width, s.page_height = Inches(8.27), Inches(11.69); s.left_margin = s.right_margin = Inches(.78); s.top_margin = s.bottom_margin = Inches(.8)
    for st in d.styles:
        if st.type == 1:
            st.font.name = "Times New Roman"; rp = st.element.get_or_add_rPr(); rf = rp.find(qn("w:rFonts"))
            for a in list(rf.attrib): 
                if "Theme" in a: del rf.attrib[a]
            for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"): rf.set(qn(a), "Times New Roman")
    for nme, z, c, b, a in (("Heading 1", 17, BLUE, 0, 8), ("Heading 2", 13, BLUE, 14, 5)):
        t = next(q for q in d.styles if q.name == nme and q.type == 1); t.font.size, t.font.bold, t.font.color.rgb = Pt(z), True, c; t.paragraph_format.space_before, t.paragraph_format.space_after, t.paragraph_format.keep_with_next = Pt(b), Pt(a), True
    small = {"References", "Abstract", "Limitations", "Conclusion", "Data and reproduction", "How to read this paper"}; heads = []
    for p in d.paragraphs:
        sn = p.style.name
        if sn == "Heading 1": heads.append((1, p.text)); p.paragraph_format.page_break_before = p.text not in small; p.paragraph_format.space_before = Pt(16 if p.text in small else 0)
        elif sn == "Heading 2": heads.append((2, p.text)); p.paragraph_format.page_break_before = p.text[:2] == "T2" or bool(re.match(r"T\d+\.", p.text)) and not p.text.startswith("T1.")
        elif p._p.findall(".//" + qn("w:drawing")): p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.keep_with_next = True; p.paragraph_format.space_after = Pt(0)
        elif "Caption" in sn:
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT; p.paragraph_format.space_after = Pt(12 if "Image" in sn else 4); p.paragraph_format.space_before = Pt(3 if "Image" in sn else 8); p.paragraph_format.keep_with_next = "Table" in sn
            for r in p.runs: r.italic = False; r.font.size = Pt(10); r.font.color.rgb = RGBColor(0x22, 0x22, 0x22)
        elif sn == "Bibliography":
            p.paragraph_format.space_after = Pt(2)
            for r in p.runs: r.font.size = Pt(10)
        elif not p._p.findall(".//" + qn("m:oMathPara")):
            p.paragraph_format.space_after = Pt(7); p.paragraph_format.line_spacing = 1.1
            for r in p.runs: r.font.size = Pt(11.5)
    assert len(d.inline_shapes) == len(SZ)
    for q, w in zip(d.inline_shapes, SZ): ratio = q.height / q.width; q.width = Inches(w); q.height = int(Inches(w) * ratio)
    for t in d.tables:
        t.autofit = True; pr = t._tbl.tblPr; bd = OxmlElement("w:tblBorders")
        for e, z in (("top", 8), ("bottom", 8), ("insideH", 4)):
            x = OxmlElement(f"w:{e}"); [x.set(qn("w:" + k), str(v)) for k, v in (("val", "single"), ("sz", z), ("color", "444444" if z == 8 else "CCCCCC"))]; bd.append(x)
        pr.append(bd)
        for i, r in enumerate(t.rows):
            tp = r._tr.get_or_add_trPr(); cs = OxmlElement("w:cantSplit"); tp.append(cs)
            for j, c in enumerate(r.cells):
                if i == 0: sh = OxmlElement("w:shd"); [sh.set(qn("w:" + k), v) for k, v in (("val", "clear"), ("fill", "DBE7F7"))]; c._tc.get_or_add_tcPr().append(sh)
                for p in c.paragraphs:
                    p.paragraph_format.space_after = p.paragraph_format.space_before = Pt(2); p.paragraph_format.keep_with_next = i < len(t.rows) - 1
                    if len(t.columns) >= 6 and j: p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    for q in p.runs: q.font.size = Pt(9.5 if len(t.columns) >= 6 else 10); q.bold = True if i == 0 else q.bold
        w0 = {8: 1.2, 6: 1.6, 4: .95 if t.rows[0].cells[0].text == "Version" else 1.9, 2: 2.2 if len(t.rows) < 7 else 3.2}.get(len(t.columns))
        if w0:
            rest = (6.7 - w0) / (len(t.columns) - 1); t.autofit = False
            for i, g in enumerate(t._tbl.tblGrid.findall(qn("w:gridCol"))): g.set(qn("w:w"), str(int(1440 * (rest if i else w0))))
            for r in t.rows:
                for i, c in enumerate(r.cells): c.width = Inches(rest if i else w0)
    # numbered equations: borderless table, equation in the middle, number at the right margin
    dis = [p for p in d.paragraphs if p._p.findall(qn("m:oMathPara"))]; assert len(dis) == len(eq), len(dis)
    for i, p in enumerate(dis, 1):
        t = d.add_table(1, 3); t.autofit = False; p._p.addprevious(t._tbl)
        for g, c, w in zip(t._tbl.tblGrid.findall(qn("w:gridCol")), t.rows[0].cells, (.5, 5.7, .5)): g.set(qn("w:w"), str(int(1440 * w))); c.width = Inches(w); c.vertical_alignment = 1
        c = t.rows[0].cells; q = c[2].paragraphs[0]; q.alignment = WD_ALIGN_PARAGRAPH.RIGHT; q.add_run(f"({i})").font.size = Pt(11.5)
        empty = c[1].paragraphs[0]._p; empty.getparent().replace(empty, p._p)
        p.paragraph_format.space_before = p.paragraph_format.space_after = Pt(5)
    first = d.paragraphs[0]

    def before(t, z=11.5, b=False, c=None, al=1, sp=6):
        p = first.insert_paragraph_before(""); r = p.add_run(t); r.font.size = Pt(z); r.bold = b; p.alignment = al; p.paragraph_format.space_after = Pt(sp)
        if c: r.font.color.rgb = c
        return p
    before("DRAFT FOR APPROVAL", 11, True, RGBColor(0xB0, 0x20, 0x20), sp=30).paragraph_format.space_before = Pt(20); before(TITLE, 23, True, BLUE, sp=8); before(SUB, 14, sp=16)
    before("Sai Siddardh, Sreedev, Lekshmi, Dr. S. Sampath Kumar", 12, sp=2); before("Department of Electrical and Electronics Engineering", 12, sp=2); before("Amrita Vishwa Vidyapeetham, Coimbatore, India", 12, sp=18)
    before("Contents", 14, True, BLUE, 0, 4)
    for l, h in heads:
        if l == 2: continue
        p = before(h, 11, al=0, sp=2); p.paragraph_format.tab_stops.add_tab_stop(Inches(6.65), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS); p.add_run("\t" + str(pages.get(h, ""))).font.size = Pt(11)
    first.paragraph_format.page_break_before = True
    fp = s.footer.paragraphs[0]; fp.alignment = 1; r = fp.add_run("ICTM-Tetris evolution paper, draft for approval   |   "); fld(fp, "PAGE")
    for r in fp.runs: r.font.size = Pt(9)
    d.core_properties.title = TITLE; d.core_properties.author = "Sai Siddardh, Sreedev, Lekshmi, Dr. S. Sampath Kumar"
    d.save(f"{BUILD}/{NAME}.docx"); subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", BUILD, f"{BUILD}/{NAME}.docx"], check=True, stdout=subprocess.DEVNULL)
    pt = subprocess.check_output(["pdftotext", "-layout", f"{BUILD}/{NAME}.pdf", "-"], text=True).split("\f"); out = {}
    for l, h in heads:
        for i, t in enumerate(pt[1:], 2):
            if re.search(r"^\s*" + re.escape(h[:45]), t, re.M) and "Contents" not in t: out[h] = i; break
    return out, len(pt) - 1


pg, k = finish({}); pg2, k = finish(pg); print("pages", k, "| contents stable:", pg == pg2, "| missing:", [h for h in pg if h not in pg2])
