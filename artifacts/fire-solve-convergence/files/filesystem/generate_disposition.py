import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def create_document():
    doc = docx.Document()

    # Page setup - Margins: 1 inch (1440 dxa)
    sections = doc.sections
    for s in sections:
        s.top_margin = Inches(1.0)
        s.bottom_margin = Inches(1.0)
        s.left_margin = Inches(1.0)
        s.right_margin = Inches(1.0)
        s.different_first_page_header_footer = False
        
        # Header / Footer
        header = s.header
        p_hdr = header.paragraphs[0]
        p_hdr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        r_hdr = p_hdr.add_run("THE CFD ME  |  TECHNICAL DISPOSITION CFDME-2025-041-DISP-01 rev A")
        r_hdr.font.name = "Segoe UI"
        r_hdr.font.size = Pt(8.5)
        r_hdr.font.color.rgb = RGBColor(0x66, 0x66, 0x66)
        
        footer = s.footer
        p_ftr = footer.paragraphs[0]
        p_ftr.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r_ftr = p_ftr.add_run("CFDME-2025-041  •  Tucson, Arizona  •  Signed Disposition: Steady Solve Attempt 3  •  Date: 10/10/2025")
        r_ftr.font.name = "Segoe UI"
        r_ftr.font.size = Pt(8.5)
        r_ftr.font.color.rgb = RGBColor(0x66, 0x66, 0x66)

    # Styles
    normal_style = doc.styles['Normal']
    normal_style.font.name = 'Segoe UI'
    normal_style.font.size = Pt(10.0)
    normal_style.font.color.rgb = RGBColor(0x1F, 0x29, 0x37) # Off-black
    normal_style.paragraph_format.line_spacing = 1.15
    normal_style.paragraph_format.space_after = Pt(4.0)

    # Color Palette
    NAVY = RGBColor(0x0E, 0x2A, 0x47)
    SLATE = RGBColor(0x2C, 0x3E, 0x50)
    CHARCOAL = RGBColor(0x1F, 0x29, 0x37)
    GREY = RGBColor(0x55, 0x55, 0x55)
    HEX_NAVY = "0E2A47"
    HEX_SLATE = "2C3E50"
    HEX_LIGHT_GREY = "F2F4F7"
    HEX_BORDER = "CCCCCC"
    HEX_CALLOUT_BG = "F8F9FA"

    # Helper functions
    def set_cell_background(cell, fill_hex):
        shading_xml = f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>'
        cell._tc.get_or_add_tcPr().append(parse_xml(shading_xml))

    def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
        tcPr = cell._tc.get_or_add_tcPr()
        tcMar = OxmlElement('w:tcMar')
        for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
            node = OxmlElement(f'w:{m}')
            node.set(qn('w:w'), str(val))
            node.set(qn('w:type'), 'dxa')
            tcMar.append(node)
        tcPr.append(tcMar)

    def set_cell_borders(cell, top=None, bottom=None, left=None, right=None):
        tcPr = cell._tc.get_or_add_tcPr()
        tcBorders = OxmlElement('w:tcBorders')
        borders = {'top': top, 'bottom': bottom, 'left': left, 'right': right}
        for b_name, b_val in borders.items():
            if b_val:
                node = OxmlElement(f'w:{b_name}')
                node.set(qn('w:val'), b_val.get('val', 'single'))
                node.set(qn('w:sz'), str(b_val.get('sz', 4)))
                node.set(qn('w:space'), '0')
                node.set(qn('w:color'), b_val.get('color', 'auto'))
                tcBorders.append(node)
            else:
                node = OxmlElement(f'w:{b_name}')
                node.set(qn('w:val'), 'none')
                tcBorders.append(node)
        tcPr.append(tcBorders)

    def add_p(text="", bold=False, italic=False, color=CHARCOAL, size=10.0, space_before=0.0, space_after=4.0, align=WD_ALIGN_PARAGRAPH.LEFT):
        p = doc.add_paragraph()
        p.alignment = align
        p.paragraph_format.space_before = Pt(space_before)
        p.paragraph_format.space_after = Pt(space_after)
        p.paragraph_format.line_spacing = 1.15
        if text:
            r = p.add_run(text)
            r.bold = bold
            r.italic = italic
            r.font.name = "Segoe UI"
            r.font.size = Pt(size)
            r.font.color.rgb = color
        return p

    def add_h1(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(14.0)
        p.paragraph_format.space_after = Pt(4.0)
        p.paragraph_format.keep_with_next = True
        r = p.add_run(text)
        r.font.name = "Trebuchet MS"
        r.font.size = Pt(13.0)
        r.bold = True
        r.font.color.rgb = NAVY
        return p

    def add_h2(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(10.0)
        p.paragraph_format.space_after = Pt(3.0)
        p.paragraph_format.keep_with_next = True
        r = p.add_run(text)
        r.font.name = "Trebuchet MS"
        r.font.size = Pt(11.0)
        r.bold = True
        r.font.color.rgb = SLATE
        return p

    # --- LETTERHEAD ---
    p_lh = doc.add_paragraph()
    p_lh.paragraph_format.space_before = Pt(0.0)
    p_lh.paragraph_format.space_after = Pt(2.0)
    r_lh1 = p_lh.add_run("THE CFD ME")
    r_lh1.font.name = "Segoe UI"
    r_lh1.font.size = Pt(10.5)
    r_lh1.bold = True
    r_lh1.font.color.rgb = NAVY
    
    r_lh2 = p_lh.add_run("   |   Tucson, Arizona   |   AZ PE #42798 / #48213   |   CFDME-2025-041 rev A")
    r_lh2.font.name = "Segoe UI"
    r_lh2.font.size = Pt(9.5)
    r_lh2.bold = True
    r_lh2.font.color.rgb = NAVY

    p_org = doc.add_paragraph()
    p_org.paragraph_format.space_before = Pt(0.0)
    p_org.paragraph_format.space_after = Pt(8.0)
    r_org = p_org.add_run("The CFD Mechanical Engineer, LLC  •  4820 E River Rd, Suite 220, Tucson, AZ 85718  •  www.thecfdme.com")
    r_org.font.name = "Segoe UI"
    r_org.font.size = Pt(8.5)
    r_org.font.color.rgb = GREY

    # Title
    p_title = doc.add_paragraph()
    p_title.paragraph_format.space_before = Pt(4.0)
    p_title.paragraph_format.space_after = Pt(10.0)
    p_title.paragraph_format.keep_with_next = True
    r_title = p_title.add_run("TECHNICAL DISPOSITION — STEADY-SOLVE ATTEMPT 3 & TRANSIENT AUTHORIZATION")
    r_title.font.name = "Trebuchet MS"
    r_title.font.size = Pt(15.0)
    r_title.bold = True
    r_title.font.color.rgb = NAVY

    # Meta Table (Letterhead block)
    table_meta = doc.add_table(rows=6, cols=2)
    table_meta.alignment = WD_TABLE_ALIGNMENT.CENTER
    table_meta.autofit = False

    meta_data = [
        ("Date:", "10/10/2025"),
        ("Project Reference:", "CFDME-2025-041 (Ocotillo WUI Wildfire, Phase 1)"),
        ("Document ID:", "CFDME-2025-041-DISP-01 (rev A)"),
        ("Subject:", "Formal Disposition on Steady-State Attempt 3 and Authorization of Transient fireFoam Solve"),
        ("Originator / Reviewer:", "Marguerite Falk, PE (AZ PE #42798), Technical Director & Reviewing Engineer"),
        ("Distribution / Copies:", "Gordon Selby, PE (The CFD ME); Sartaj Bhatia & Ananya Deshmukh (Mulshi Simulation Labs); Renata Ellsworth (The CFD ME)")
    ]

    col_widths_meta = [Inches(1.8), Inches(4.7)]
    for row_idx, (k, v) in enumerate(meta_data):
        row = table_meta.rows[row_idx]
        cell_k, cell_v = row.cells[0], row.cells[1]
        cell_k.width = col_widths_meta[0]
        cell_v.width = col_widths_meta[1]
        set_cell_background(cell_k, HEX_LIGHT_GREY)
        set_cell_background(cell_v, "FFFFFF")
        set_cell_margins(cell_k, top=60, bottom=60, left=100, right=100)
        set_cell_margins(cell_v, top=60, bottom=60, left=100, right=100)
        
        border_spec = {'val': 'single', 'sz': 4, 'color': HEX_BORDER}
        set_cell_borders(cell_k, top=border_spec, bottom=border_spec, left=border_spec, right=border_spec)
        set_cell_borders(cell_v, top=border_spec, bottom=border_spec, left=border_spec, right=border_spec)

        pk = cell_k.paragraphs[0]
        pk.paragraph_format.space_before = Pt(0)
        pk.paragraph_format.space_after = Pt(0)
        rk = pk.add_run(k)
        rk.font.name = "Segoe UI"
        rk.font.size = Pt(9.0)
        rk.bold = True
        rk.font.color.rgb = NAVY

        pv = cell_v.paragraphs[0]
        pv.paragraph_format.space_before = Pt(0)
        pv.paragraph_format.space_after = Pt(0)
        rv = pv.add_run(v)
        rv.font.name = "Segoe UI"
        rv.font.size = Pt(9.0)
        rv.bold = (row_idx in [0, 3])
        rv.font.color.rgb = CHARCOAL

    doc.add_paragraph().paragraph_format.space_after = Pt(4.0)

    print("Meta table added")
    return doc

doc = create_document()
doc.save("/filesystem/CFDME-2025-041_transient_solve_disposition_revA.docx")
print("Saved baseline document")
