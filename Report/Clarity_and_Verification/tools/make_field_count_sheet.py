"""Builds the 1-page printable field count sheet for students at SITRA Junction:
Report/Clarity_and_Verification/SITRA_Field_Count_Sheet.docx
15-minute slots, vehicle types, 12 movements (4 arms x L/T/R), India LHT.
"""
from pathlib import Path
from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.text import WD_ALIGN_PARAGRAPH as AL
from docx.shared import Inches, Pt, RGBColor

OUT = Path(__file__).resolve().parents[1] / "SITRA_Field_Count_Sheet.docx"

d = Document()
s = d.sections[0]
s.orientation = WD_ORIENT.LANDSCAPE
s.page_width, s.page_height = Inches(11.69), Inches(8.27)
s.left_margin = s.right_margin = Inches(0.45)
s.top_margin = s.bottom_margin = Inches(0.40)

d.styles["Normal"].font.name = "Arial"
d.styles["Normal"].font.size = Pt(8.5)

t = d.add_paragraph()
t.alignment = AL.CENTER
t.paragraph_format.space_after = Pt(2)
r = t.add_run("SITRA Junction — Field Turning-Movement Count Sheet (Two-Way, Ground Level Only)")
r.bold = True; r.font.size = Pt(12); r.font.color.rgb = RGBColor(0x12, 0x3C, 0x74)

sub = d.add_paragraph()
sub.paragraph_format.space_after = Pt(4)
sub.add_run("Date: ______________   Day: ____________   Observer: ______________________   "
            "Arm (circle):  SW (Hope College)  |  NE (Goldwins)  |  N (Kurumbapalayam SH233)  |  S (Airport Rd)   "
            "Weather: ____________").font.size = Pt(8.5)

note = d.add_paragraph()
note.paragraph_format.space_after = Pt(4)
nr = note.add_run("Instructions: Count ONLY ground-level traffic (exclude G. D. Naidu Flyover). Use tally marks in each 15-min slot. "
                  "Record turning movement: L = Left, T = Straight, R = Right.  "
                  "Vehicle types: 2W = Two-wheeler, 3W = Auto, Car = Car/Jeep/Van, HV = Bus/Truck/LCV.  "
                  "PCU factors used in model (verify locally): 2W=0.5, 3W=1.0, Car=1.0, HV=3.0.")
nr.italic = True; nr.font.size = Pt(7.5)

headers = [
    "15-min Slot",
    "L: 2W", "L: 3W", "L: Car", "L: HV",
    "T: 2W", "T: 3W", "T: Car", "T: HV",
    "R: 2W", "R: 3W", "R: Car", "R: HV",
    "Notes / Incidents",
]
slots = [
    "08:00–08:15", "08:15–08:30", "08:30–08:45", "08:45–09:00",
    "09:00–09:15", "09:15–09:30", "09:30–09:45", "09:45–10:00",
    "17:00–17:15", "17:15–17:30", "17:30–17:45", "17:45–18:00",
    "18:00–18:15", "18:15–18:30", "18:30–18:45", "18:45–19:00",
    "TOTAL (AM)", "TOTAL (PM)",
]
widths = [1.05] + [0.68] * 12 + [1.58]

tb = d.add_table(1, len(headers))
tb.style = "Table Grid"
tb.autofit = False
for i, h in enumerate(headers):
    c = tb.rows[0].cells[i]
    c.width = Inches(widths[i])
    p = c.paragraphs[0]
    p.alignment = AL.CENTER
    p.paragraph_format.space_before = p.paragraph_format.space_after = Pt(1.5)
    rn = p.add_run(h)
    rn.bold = True; rn.font.size = Pt(7.5)

for sl in slots:
    row = tb.add_row()
    is_tot = sl.startswith("TOTAL")
    for i in range(len(headers)):
        c = row.cells[i]
        c.width = Inches(widths[i])
        p = c.paragraphs[0]
        p.alignment = AL.LEFT if i == 0 else AL.CENTER
        p.paragraph_format.space_before = p.paragraph_format.space_after = Pt(4.8 if not is_tot else 3.0)
        if i == 0:
            rn = p.add_run(sl)
            rn.font.size = Pt(7.5)
            rn.bold = is_tot

foot = d.add_paragraph()
foot.paragraph_format.space_before = Pt(5)
foot.paragraph_format.space_after = Pt(0)
foot.add_run("Approach lane width measured (m): _________   Median present (Y/N): ____   "
             "Observed max queue (veh): _________   Signal cycle observed (s): _________   "
             "Transfer totals to Results/Two_Way_SUMO_RESCO/data/sitra_two_way_demand.csv.").font.size = Pt(8.0)

d.save(OUT)
print("Saved", OUT)
