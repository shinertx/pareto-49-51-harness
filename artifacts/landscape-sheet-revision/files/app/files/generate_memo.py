import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
import subprocess
import os

def set_cell_background(cell, fill_hex):
    shading_elm = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading_elm)

def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        node = OxmlElement(f'w:{m}')
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

def set_table_borders(table, color="CCCCCC", sz="4", val="single"):
    tblPr = table._tbl.tblPr
    borders = parse_xml(f'''
        <w:tblBorders {nsdecls("w")}>
            <w:top w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>
            <w:bottom w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>
            <w:insideH w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>
            <w:insideV w:val="none"/>
            <w:left w:val="none"/>
            <w:right w:val="none"/>
        </w:tblBorders>
    ''')
    tblPr.append(borders)

doc = docx.Document()

# Page setup: Letter, 1 inch margins
sections = doc.sections
for section in sections:
    section.page_width = Inches(8.5)
    section.page_height = Inches(11.0)
    section.top_margin = Inches(1.0)
    section.bottom_margin = Inches(1.0)
    section.left_margin = Inches(1.0)
    section.right_margin = Inches(1.0)

# Styling palette: Executive Navy & Slate
# Primary: Deep Navy #1A365D
# Secondary: Slate Grey #4A5568
# Dark Neutral: Charcoal #2D3748
# Light Neutral: Off-White/Grey #F7FAFC
# Highlight: Amber/Rust #C53030

styles = doc.styles
normal_style = styles['Normal']
normal_font = normal_style.font
normal_font.name = 'Calibri'
normal_font.size = Pt(10.5)
normal_font.color.rgb = RGBColor(0x2D, 0x37, 0x48) # Charcoal
normal_style.paragraph_format.line_spacing = 1.15
normal_style.paragraph_format.space_after = Pt(4)

# Header block / Memo Header
title_p = doc.add_paragraph()
title_p.paragraph_format.space_before = Pt(0)
title_p.paragraph_format.space_after = Pt(2)
title_run = title_p.add_run("SUNDIAL ENGINEERING & SURVEY")
title_run.font.size = Pt(14)
title_run.font.bold = True
title_run.font.color.rgb = RGBColor(0x1A, 0x36, 0x5D)

sub_p = doc.add_paragraph()
sub_p.paragraph_format.space_after = Pt(14)
sub_run = sub_p.add_run("4720 South Rainbow Boulevard, Suite 210 · Las Vegas, NV 89103 · (702) 555-0142 · NV COA #C-3874")
sub_run.font.size = Pt(8.5)
sub_run.font.color.rgb = RGBColor(0x71, 0x80, 0x96)

# Divider line
rule_p = doc.add_paragraph()
rule_p.paragraph_format.space_after = Pt(12)
pBdr = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="18" w:space="1" w:color="1A365D"/></w:pBdr>')
rule_p._p.get_or_add_pPr().append(pBdr)

# Memo Metadata Table
memo_tbl = doc.add_table(rows=6, cols=2)
memo_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
memo_tbl.autofit = False
for row in memo_tbl.rows:
    row.cells[0].width = Inches(1.2)
    row.cells[1].width = Inches(5.3)

memo_headers = [
    ("TO:", "Garrett Nokes, Vice President — Land Development, Callaway Land Partners"),
    ("FROM:", "Max Braddock, Project Manager, Sundial Engineering & Survey"),
    ("DATE:", "October 31, 2026"),
    ("SUBJECT:", "Desert Sage Ranch Phase 3 (Job No. 2201-03) — Engineering & Entitlement Review: L-4 Street Tree Revision, Resubmittal Readiness, and Required Precedent Actions for 11/30/2026 Target"),
    ("APPLICATIONS:", "Tentative Map: TM-22-500041 | Improvement Plans: IP-26-100288 | Final Map: FM-26-100290"),
    ("STATUS / ACTION:", "RECOMMENDATION AGAINST 11/30 RESUBMITTAL COMMITMENT; IDENTIFICATION OF CRITICAL PRECEDENT GATES AND FORMAL SCHEDULE RESET")
]

for idx, (lbl, val) in enumerate(memo_headers):
    c0 = memo_tbl.cell(idx, 0)
    c1 = memo_tbl.cell(idx, 1)
    set_cell_margins(c0, top=40, bottom=40, left=40, right=60)
    set_cell_margins(c1, top=40, bottom=40, left=60, right=40)
    
    p0 = c0.paragraphs[0]
    p0.paragraph_format.space_after = Pt(2)
    r0 = p0.add_run(lbl)
    r0.font.bold = True
    r0.font.size = Pt(9.5)
    r0.font.color.rgb = RGBColor(0x1A, 0x36, 0x5D)
    
    p1 = c1.paragraphs[0]
    p1.paragraph_format.space_after = Pt(2)
    r1 = p1.add_run(val)
    r1.font.bold = (idx in [0, 1, 2, 3, 5])
    r1.font.size = Pt(9.5)
    if idx == 5:
        r1.font.color.rgb = RGBColor(0xC5, 0x30, 0x30) # Alert Red
    else:
        r1.font.color.rgb = RGBColor(0x2D, 0x37, 0x48)

# Another divider
rule_p2 = doc.add_paragraph()
rule_p2.paragraph_format.space_before = Pt(8)
rule_p2.paragraph_format.space_after = Pt(14)
pBdr2 = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="6" w:space="1" w:color="CBD5E0"/></w:pBdr>')
rule_p2._p.get_or_add_pPr().append(pBdr2)

print("Header written successfully.")
doc.save("output/test_memo.docx")
