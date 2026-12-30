"""Writes reports/Revision_Report.docx from the figure list saved by build_document.py. Usage: python3 tools/make_reports.py BUILD_DIR"""
import hashlib, json, os, re, shutil, subprocess, sys
from docx import Document
from docx.enum.section import WD_ORIENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt

B = sys.argv[1]; os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); F = sorted(json.load(open(f"{B}/figures.json")), key=lambda x: int(x["no"]))
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()[:12]
WAS = {2: "map_sitra.png (same picture)", 25: "model_top.png (redrawn)", 26: "real_traffic.png (enlarged)", 27: "real_power.png (enlarged)", 31: "power_bus.png, power_lamps.png", 28: "proof_voltage.png, proof_error.png", 29: "proof_slope.png, proof_charge.png",
       113: "proof_runs.png", 34: "test_T01 to test_T14", 35: "test_T12, test_T13", 21: "heat_rivals.png, sitra_vs_actuated.png", 11: "sitra_carpet.png", 12: "sitra_carpet.png", 109: "bar_all, heat_controllers, overall_dumbbell", 37: "polar.png",
       75: "version charts", 77: "version charts", 78: "version charts", 65: "map_sumo.png", 71: "net_corridor.png", 73: "net_city.png", 74: "heat_resco.png"}
WEAK = {11: ("Medium", "Replaced. No ZIP file shows the old carpet plot; the original of the same controller and test is used"), 12: ("Medium", "Replaced. Same remark as Fig_011"),
        21: ("Medium", "Replaced. The original shows tuning seeds and four controllers; the earlier graph showed unseen seeds and seven"), 37: ("Medium", "Replaced. The original shows the time course; Fig_038 is the nearest match to the old polar chart"),
        75: ("Medium", "Replaced. The original shows the last versions as a mean; the earlier charts showed all fourteen test by test"), 78: ("Medium", "Replaced. The original shows each version on the test bed of its time, not all on the same tests"), 25: ("High", "Replaced. Original has a low resolution (604 x 473 pixels)")}
OWN = {"flow_framework.png": "Updated architecture diagram showing the closed-loop control cycle, two-layer electrical twin, and three evaluation test beds (SITRA Junction, SUMO corridor/333-signal city, and RESCO 8 public networks)",
       "model_top.png": "Redrawn top-level block diagram of SITRA_S5_Physical.slx with shortened arrows (replaces low-resolution Fig_025 per author request; original preserved untouched in figures/originals/)",
       "flow_algorithm.png": "Flowchart of the final algorithm; the ZIP has none for the final version", "schematic_traffic.png": "Simplified drawing for reading; the original is Fig. 5",
       "schematic_power.png": "Simplified drawing for reading; the original is Fig. 6", "spice_layer_a.png": "New result, SPICE run", "spice_layer_b.png": "New result, SPICE run", "proof_sumo_time.png": "Result newer than the ZIP", "proof_sumo_scatter.png": "Result newer than the ZIP",
       "heat_live.png": "Result newer than the ZIP", "heat_versions.png": "Result newer than the ZIP"}
d = Document(); s = d.sections[0]; s.orientation = WD_ORIENT.LANDSCAPE; s.page_width, s.page_height = Inches(11.69), Inches(8.27); s.left_margin = s.right_margin = Inches(.8); s.top_margin = s.bottom_margin = Inches(.7)
d.styles["Normal"].font.name = "Times New Roman"; d.styles["Normal"].font.size = Pt(10.5)


def table(head, rows, w, size=8.5):
    t = d.add_table(1, len(head)); t.autofit = False; t.style = "Table Grid"
    for r in [head] + rows:
        c = t.rows[0].cells if r is head else t.add_row().cells
        for i, x in enumerate(r):
            c[i].width = Inches(w[i]); p = c[i].paragraphs[0]; p.paragraph_format.space_after = Pt(1); q = p.add_run(str(x)); q.font.size = Pt(size); q.bold = r is head
    for i, c in enumerate(t.columns): c.width = Inches(w[i])
    h = OxmlElement("w:tblHeader"); t.rows[0]._tr.get_or_add_trPr().append(h); d.add_paragraph()


def bullets(L, st="List Number"):
    for x in L: d.add_paragraph(x, style=st).paragraph_format.space_after = Pt(3)


d.add_heading("Revision report: ICTM-Tetris journal paper", 0)
d.add_heading("1. Summary of major changes", 1)
meta_path = os.path.join(B, "meta.json")
if os.path.exists(meta_path):
    n_pages = str(json.load(open(meta_path))["pages"])
elif shutil.which("pdfinfo"):
    n_pages = re.search(r"Pages:\s+(\d+)", subprocess.check_output(["pdfinfo", "ICTM_Tetris_Journal_Paper.pdf"], text=True))[1]
else:
    n_pages = "?"
bullets(["Abstract, introduction, method and conclusions rewritten in the third person and in the requested order.", "Nomenclature added; abbreviations are written out at first use, also in captions.",
         "New section on the one-way assumption and on why the study moves from the circuit to SUMO.", "Sixteen numbered equations, a pseudocode listing and a table from equation to algorithm step, decision and output.",
         "Updated framework diagram showing the closed-loop control cycle, two-layer electrical twin, and three evaluation test beds (SITRA Junction, SUMO including the 333-signal Coimbatore city, and RESCO).",
         "Redrawn top-level Simscape block diagram (model_top.png) with shortened arrows and cleaner layout; original Fig_025 remains untouched in figures/originals/.",
         "Power-electronics twin explained part by part. Both layers were also written as SPICE netlists and run in ngspice.",
         f"{sum(x['file'].startswith('Fig_') for x in F)} figures are the untouched files from the ZIP.", "Results, discussion and limitations separate electrical model, traffic model, algorithm and integration.", "Tables have only three thin rules. The paper has {} pages.".format(n_pages)], "List Bullet")
d.add_heading("2. Points that need your confirmation", 1)
bullets(["SITRA is used as a place name. The project files give no expansion. It probably comes from the South India Textile Research Association; please confirm before printing it.",
         "The brief describes ICTM-Tetris and SITRA-MPC as one chain. In the code they are two alternative controllers. The paper follows the code.",
         "SITRA-MPC does not solve an optimisation over a horizon. It shares out green time with a simple rule. The paper says so; a reviewer may question the name MPC.",
         "The brief calls SITRA a traffic simulator. In the project SITRA is the junction; the first simulator is the MATLAB queue model.",
         "The controllers run in the queue model or live in SUMO. Their gates are then replayed in the Simscape traffic circuit. The power path was tested separately for 0.7 s with a scripted sequence. A live closed loop down to the lamps has not been shown.",
         "All component values of the power path are placeholders and need real datasheets.", "Demand, lane capacities and 310 of the 333 city signals are assumed. There are no field counts.",
         "LTspice was not run. The netlists were run in ngspice 42. Please open the files in spice/ once in LTspice. Two small damping networks and a rounded diode corner were added so that the simulation converges.",
         "The controller code also contains a rule for approaches that starve for more than 150 s. It is not described in the paper.",
         "The original figures show arrival rates in decimals (0.1 vehicles/s). They were not changed. The captions give the conversion: 0.1 vehicles/s = 360 vehicles/h.",
         "The original figures say SITRA MPC, the text says SITRA-MPC. A caption explains this.", "The originals have several panels. An earlier wish was one graph per figure; the newer instruction to use the originals was followed.",
         "Corridor, city and RESCO results come from version 13, not from the final version.", "The full name of R. R. Lekshmi, and whether the target journal wants a statement on the use of AI tools.",
         "The PDF was made in LibreOffice. An earlier build was opened in Microsoft Word, where page breaks fall differently; please check them once more in Word before submission."])
d.add_heading("3. Figure mapping and replacement", 1)
d.add_paragraph("“Identical” means that the file in the paper has the same checksum as the file in all_120_figures_in_timeline_order.zip. Only the printed size differs. Confidence says how sure the match with the earlier figure is.")
R = []
for x in F:
    f = x["file"]; m = re.match(r"Fig_(\d+)", f); k = int(m[1]) if m else 0; cap = re.sub(r"[*$`]", "", x["caption"]); cap = re.sub(r"\s*\[@[^]]+\]", "", re.sub(r"\{F:(\w+)\}", "the original diagram", re.sub(r"\\,|\\", "", cap)))
    if not m: R.append((x["no"], "No match", cap, "–", f"Kept: {f}", OWN[f])); continue
    p = f"figures/originals/{f}"; conf, st = WEAK.get(k, ("High", "Replaced" if k in WAS or 80 <= k <= 107 else "Added from the ZIP"))
    R.append((x["no"], f, cap, conf, WAS.get(k, "switch, slope and bar charts of this test" if 80 <= k <= 107 else "–"), f"{st}. Identical, {sha(p)}"))
table(["Paper fig.", "ZIP file", "Description", "Confidence", "Earlier figure", "Status and checksum"], R, [.55, 2.7, 2.6, .8, 1.5, 1.9], 7.5)
if shutil.which("pdftotext"):
    pdf = subprocess.check_output(["pdftotext", "-layout", "ICTM_Tetris_Journal_Paper.pdf", "-"], text=True)
else:
    paper_doc = Document("ICTM_Tetris_Journal_Paper.docx")
    parts = [p.text for p in paper_doc.paragraphs]
    for tb in paper_doc.tables:
        for row in tb.rows:
            parts.append("  ".join(c.text.replace("\n", " ").strip() for c in row.cells))
    pdf = "\n".join(parts)
d.add_heading("4. Abbreviations and nomenclature", 1)
A = [("AC", "Alternating current"), ("BP", "Back-pressure"), ("CCTV", "Closed-circuit television"), ("DC", "Direct current"), ("ESR", "Equivalent series resistance"), ("ICTM", "Intra-City Traffic Management"), ("KCL", "Kirchhoff’s current law"),
     ("MOSFET", "Metal-oxide-semiconductor field-effect transistor"), ("MP", "Max-pressure"), ("MPC", "Model predictive control"), ("PI", "Proportional-integral"), ("PWM", "Pulse-width modulation"), ("RESCO", "Reinforcement learning benchmarks for traffic signal control (title of its paper)"),
     ("SCATS", "Sydney coordinated adaptive traffic system"), ("SCOOT", "Split, cycle and offset optimisation technique"), ("SITRA", "Place name; expansion not confirmed"), ("SOTL", "Self-organizing traffic lights"), ("SPICE", "Simulation Program with Integrated Circuit Emphasis"),
     ("SUMO", "Simulation of Urban MObility"), ("VIP", "Very important person"), ("veh", "Vehicles (only inside original figures)")]
assert all(re.search(rf"\b{a}s?\b", pdf) for a, _ in A), [a for a, _ in A if not re.search(rf"\b{a}s?\b", pdf)]; table(["Abbreviation", "Meaning"], A, [1.4, 6])
S = [("v_i", "Queue on road i = capacitor voltage (vehicles = V)"), ("a_i, d_i", "Arrival and departure rate (vehicles/s = A)"), ("s_i, g_i", "Road capacity (vehicles/s); gate, 0 or 1"), ("C, Δt", "Capacitance, 1 F; time step, 1 s"), ("D, N, T", "Mean delay (s); vehicles arrived; test length (s)"),
     ("G_i, σ_i, b_i", "Green time (s), score and side-road bonus in SITRA-MPC"), ("x_i, x_i⁻", "Estimated and predicted queue (vehicles)"), ("z_i, n_i", "Camera queue; detector count in 1 s (vehicles)"), ("K, Q, R̂", "Camera gain; count and camera noise (vehicles²)"), ("â_i, r_i, ŝ_i, m_i", "Learned arrival rate, its trend, learned discharge rate, measured outflow (vehicles/s)"),
     ("f, p, μ(f)", "Fill of the exit road; exit alarm; hold-back factor (0 to 1)"), ("S_i, V_i, w_i, T_c", "Score; weighted queue; time since green (s); clearing time (s)"), ("L, C_o, i_L, i_o, u", "Buck inductor and output capacitor; their currents; switch state"), ("V_dc, V_b, e, δ", "DC link and bus voltage; voltage error; duty ratio"), ("V_g,i, h, k_oc, k_uv", "Gate voltage; interlock; over-current and under-voltage flags")]
table(["Symbol", "Meaning (unit)"], S, [1.8, 6])
d.add_heading("5. From equation to algorithm", 1)
if shutil.which("pdftotext"):
    i = pdf.index("From equation to algorithm, decision and output."); L = [re.split(r"\s{2,}", z.strip()) for z in pdf[i:].split("\n")[1:] if z.strip()]; n = next(k for k, z in enumerate(L) if z[0].startswith("Eq. (16)")); L = L[:n + 1]; assert all(len(z) == 4 for z in L), L
else:
    eq_tb = next(tb for tb in paper_doc.tables if tb.rows[0].cells[0].text.strip().startswith("Equation"))
    L = [[c.text.replace("\n", " ").strip() for c in row.cells] for row in eq_tb.rows]
    assert all(len(z) == 4 for z in L), L
table(L[0], L[1:], [1.6, 2.3, 2.3, 3.2]); d.save("reports/Revision_Report.docx")
if shutil.which("soffice"):
    subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", B, "reports/Revision_Report.docx"], check=True, capture_output=True)
else:
    abs_docx = os.path.abspath("reports/Revision_Report.docx")
    abs_pdf = os.path.abspath(os.path.join(B, "Revision_Report.pdf"))
    ps = (
        f"$word = $null; $doc = $null; "
        f"try {{ "
        f"$word = New-Object -ComObject Word.Application; "
        f"$word.Visible = $false; $word.DisplayAlerts = 0; "
        f"$doc = $word.Documents.Open('{abs_docx}', $false, $true); "
        f"$doc.ExportAsFixedFormat('{abs_pdf}', 17); "
        f"}} finally {{ "
        f"if ($doc -ne $null) {{ $doc.Close(0) }}; "
        f"if ($word -ne $null) {{ $word.Quit() }} "
        f"}}"
    )
    subprocess.run(["powershell", "-NoProfile", "-Command", ps], check=True)
