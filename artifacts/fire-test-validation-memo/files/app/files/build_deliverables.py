import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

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
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'  <w:top w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:bottom w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:insideH w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:insideV w:val="none"/>'
        f'  <w:left w:val="none"/>'
        f'  <w:right w:val="none"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)

def build_memo():
    doc = docx.Document()
    
    # Page setup - Margins 1 inch
    sections = doc.sections
    for s in sections:
        s.top_margin = Inches(1.0)
        s.bottom_margin = Inches(1.0)
        s.left_margin = Inches(1.0)
        s.right_margin = Inches(1.0)
        
    # Styles
    normal_style = doc.styles['Normal']
    normal_style.font.name = 'Calibri'
    normal_style.font.size = Pt(11)
    normal_style.font.color.rgb = RGBColor(0x22, 0x22, 0x22)
    normal_style.paragraph_format.line_spacing = 1.15
    normal_style.paragraph_format.space_after = Pt(6)

    # Document Header / Memo Block
    title_p = doc.add_paragraph()
    title_p.paragraph_format.space_before = Pt(0)
    title_p.paragraph_format.space_after = Pt(2)
    run_firm = title_p.add_run("THE CFD MECHANICAL ENGINEER, LLC\n")
    run_firm.bold = True
    run_firm.font.size = Pt(14)
    run_firm.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D) # Navy
    
    run_sub = title_p.add_run("4820 E River Rd, Suite 220, Tucson, AZ 85718  |  Tel: +1 (520) 555-0144\nMEMORANDUM — TECHNICAL VALIDATION & PEER REVIEW DISPOSITION")
    run_sub.font.size = Pt(9.5)
    run_sub.font.color.rgb = RGBColor(0x55, 0x55, 0x55)
    
    # Horizontal rule
    p_hr = doc.add_paragraph()
    p_hr.paragraph_format.space_after = Pt(12)
    p_hr_border = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="12" w:space="1" w:color="1B365D"/></w:pBdr>')
    p_hr._p.get_or_add_pPr().append(p_hr_border)

    # Memo metadata table
    meta_tbl = doc.add_table(rows=6, cols=2)
    meta_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    meta_tbl.autofit = False
    
    col_widths = [Inches(1.5), Inches(5.0)]
    meta_data = [
        ("TO:", "Marguerite Falk, PE, Technical Director & Reviewing Engineer (AZ PE #42798)"),
        ("FROM:", "Gordon Selby, PE, Owner & Principal Engineer (AZ PE #48213)"),
        ("DATE:", "October 10, 2025"),
        ("PROJECT:", "CFDME-2025-041 — Ocotillo WUI Wildfire Exposure, Phase 1"),
        ("SUBJECT:", "ASTM E119 Companion Simulation Validation Evaluation, Section 7 Report Basis, Assembly Traceability, Model Bias Evaluation, and Peer Review Checklist Disposition"),
        ("DISTRIBUTION:", "Project File CFDME-2025-041; Client Response File (Ocotillo Additive Structures)")
    ]
    
    for row_idx, (label, val) in enumerate(meta_data):
        row = meta_tbl.rows[row_idx]
        cell_lbl, cell_val = row.cells[0], row.cells[1]
        cell_lbl.width, cell_val.width = col_widths[0], col_widths[1]
        
        p_l = cell_lbl.paragraphs[0]
        p_l.paragraph_format.space_after = Pt(2)
        r_l = p_l.add_run(label)
        r_l.bold = True
        r_l.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D)
        
        p_v = cell_val.paragraphs[0]
        p_v.paragraph_format.space_after = Pt(2)
        r_v = p_v.add_run(val)
        if label == "SUBJECT:":
            r_v.bold = True
            
        set_cell_background(cell_lbl, "F8F9FA")
        set_cell_background(cell_val, "FFFFFF")
        set_cell_margins(cell_lbl, top=40, bottom=40, left=60, right=60)
        set_cell_margins(cell_val, top=40, bottom=40, left=60, right=60)
        
    set_table_borders(meta_tbl, color="CCCCCC", sz="4")

    p_spacer = doc.add_paragraph()
    p_spacer.paragraph_format.space_after = Pt(8)

    # Helper for adding section headings
    def add_h1(text):
        h = doc.add_paragraph()
        h.paragraph_format.space_before = Pt(14)
        h.paragraph_format.space_after = Pt(4)
        h.paragraph_format.keep_with_next = True
        r = h.add_run(text)
        r.bold = True
        r.font.size = Pt(12.5)
        r.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D)
        # Add bottom accent border
        bdr = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="6" w:space="1" w:color="1B365D"/></w:pBdr>')
        h._p.get_or_add_pPr().append(bdr)
        return h

    def add_h2(text):
        h = doc.add_paragraph()
        h.paragraph_format.space_before = Pt(10)
        h.paragraph_format.space_after = Pt(3)
        h.paragraph_format.keep_with_next = True
        r = h.add_run(text)
        r.bold = True
        r.font.size = Pt(11.5)
        r.font.color.rgb = RGBColor(0x2C, 0x3E, 0x50)
        return h

    # Section 1: Executive Summary & Direct Validation Verdict
    add_h1("1. EXECUTIVE SUMMARY & DIRECT VALIDATION VERDICT")
    
    p = doc.add_paragraph()
    p.add_run("This memorandum provides the technical validation determination for the ASTM E119 companion simulation conducted under Project CFDME-2025-041 (Ocotillo WUI Wildfire, Phase 1). This evaluation is prepared pursuant to firm governing procedure ")
    r = p.add_run("CFDME_Validation_Procedure_rev2")
    r.bold = True
    p.add_run(" (effective 05/01/2025; ASME V&V 20-2009 framework), ")
    r2 = p.add_run("CFDME_Modeling_Standards_Fire_rev4")
    r2.bold = True
    p.add_run(", and ")
    r3 = p.add_run("CFDME_Units_SOP_rev2")
    r3.bold = True
    p.add_run(". It resolves the Section 7 validation stub in the draft Phase 1 report (rev B), addresses the amended thermocouple figure transmitted by Bianca Rennert on October 9, 2025, settles physical assembly coverage, analyzes model physics bias, bounds marketing wildfire positioning, and disposes of all open items on the peer-review checklist.")

    p2 = doc.add_paragraph()
    p2.add_run("Direct Answer on Validation: ").bold = True
    p2.add_run("The companion simulation ")
    r_no = p2.add_run("DID NOT VALIDATE")
    r_no.bold = True
    r_no.font.color.rgb = RGBColor(0xB0, 0x00, 0x20) # Red
    p2.add_run(" against the certified third-party fire endurance test of record. Under the firm's mandatory ASME V&V 20 model-error formulation, the comparison yields:")

    # Equation display / callout box
    callout_tbl = doc.add_table(rows=1, cols=1)
    callout_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    c_cell = callout_tbl.rows[0].cells[0]
    c_cell.width = Inches(6.5)
    set_cell_background(c_cell, "F4F6F9")
    set_cell_margins(c_cell, top=100, bottom=100, left=150, right=150)
    
    cp = c_cell.paragraphs[0]
    cp.paragraph_format.space_before = Pt(2)
    cp.paragraph_format.space_after = Pt(2)
    cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cr1 = cp.add_run("Comparison Model Error:  E = S − D = 131 min − 118 min = +13 min\n")
    cr1.bold = True
    cr1.font.size = Pt(11)
    cr2 = cp.add_run("Primary Acceptance Criterion:  |E| ≤ 0.10 · D = 11.8 min  ⟶  |E| = 13 min > 11.8 min  [FAIL]\n")
    cr2.bold = True
    cr2.font.color.rgb = RGBColor(0xB0, 0x00, 0x20)
    cr3 = cp.add_run("Validation Uncertainty:  u_val = ±9 min  ⟶  |E| = 13 min > 9 min  [RESOLVED MODEL ERROR]")
    cr3.bold = True
    cr3.font.color.rgb = RGBColor(0xB0, 0x00, 0x20)
    set_table_borders(callout_tbl, color="1B365D", sz="12")

    p3 = doc.add_paragraph()
    p3.paragraph_format.space_before = Pt(6)
    p3.add_run("Because the magnitude of the model error (|E| = 13 min) exceeds both the firm's scaled 10% acceptance threshold (11.8 min) and the combined validation uncertainty noise floor (u_val = ±9 min), the discrepancy is mathematically resolved as an actionable model error rather than experimental-numerical scatter. Specifically, the model exhibits an unconservative +13 min (+11.0%) over-prediction of single-point fire endurance, crossing the 2-hour threshold at 131 min whereas the physical test specimen governed at 118 min. ")
    p3.add_run("Consequently, the prediction in the Section 7 stub cannot stand as an unqualified validation. Ocotillo Additive Structures may NOT describe the simulation as 'validated against the certified test' in its launch materials or press deck.")

    # Section 2: Physical Assembly Traceability & Certification Coverage
    add_h1("2. PHYSICAL ASSEMBLY TRACEABILITY & CERTIFICATION COVERAGE")
    
    p = doc.add_paragraph()
    p.add_run("Assembly Identity Finding: ").bold = True
    p.add_run("Yes, the wall assembly modeled in the companion run is the identical physical assembly covered by the certified third-party fire endurance test and Ironwood certification memorandum IWFPE-CERT-25-0374. This affirmative settlement rests upon a rigorous parameter-by-parameter reconciliation across four independent project records:")
    
    b1 = doc.add_paragraph(style='List Bullet')
    b1.add_run("Physical Test of Record: Red Butte Fire & Materials Testing Report No. RBFMT-25-0918, Section 2 (tested 09/24/2025);").font.size = Pt(10)
    b2 = doc.add_paragraph(style='List Bullet')
    b2.add_run("Certification of Record: Ironwood Fire Protection Engineering Memorandum IWFPE-CERT-25-0374, Section 1.2 (dated 09/29/2025, Marla Kettering, PE, AZ PE #45106);").font.size = Pt(10)
    b3 = doc.add_paragraph(style='List Bullet')
    b3.add_run("Dimensioned Assembly Drawing: OAS Drawing OAS-WA-305mm-DW, rev A, dated 09/15/2025 (OAS_wall_assembly_section.png);").font.size = Pt(10)
    b4 = doc.add_paragraph(style='List Bullet')
    b4.add_run("Engineering Geometry of Record: OAS-WUI-01_revC.FCStd (meshed 10/09/2025, SHA-256 hash a4f2c8b9... recorded in log.snappyHexMesh_20251009.txt).").font.size = Pt(10)

    # Assembly parameter comparison table
    tbl_assembly = doc.add_table(rows=9, cols=5)
    tbl_assembly.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl_assembly.autofit = False
    
    headers = ["Parameter", "Red Butte Test (RBFMT-25-0918)", "Ironwood Cert (IWFPE-CERT-25-0374)", "Assembly Drawing (OAS-WA-305mm-DW)", "Companion Run (OAS-WUI-01_revC)"]
    widths = [Inches(1.4), Inches(1.3), Inches(1.3), Inches(1.3), Inches(1.2)]
    
    hdr_row = tbl_assembly.rows[0]
    for idx, text in enumerate(headers):
        cell = hdr_row.cells[idx]
        cell.width = widths[idx]
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        r = p.add_run(text)
        r.bold = True
        r.font.size = Pt(8.5)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        set_cell_background(cell, "1B365D")
        set_cell_margins(cell, top=60, bottom=60, left=40, right=40)
        
    assembly_rows = [
        ("Leaf Thickness", "50 mm each leaf", "50 mm each leaf", "50 mm each leaf", "50 mm each leaf"),
        ("Cavity Width", "205 mm clear", "205 mm clear", "205 mm clear", "205 mm clear"),
        ("Overall Thickness", "305 mm (50/205/50)", "305 mm (50/205/50)", "305 mm (50/205/50)", "305 mm (50/205/50)"),
        ("Concrete Material", "Siliceous aggregate", "Siliceous aggregate", "Siliceous aggregate", "Siliceous aggregate"),
        ("Cavity Contents", "Open air, no fill/insul.", "Open air, no fill/insul.", "Unfilled open air", "Open air cavity"),
        ("Tie Material & Type", "9-ga (3.8 mm) galv. steel, truss continuous", "9-ga (3.8 mm) galv. steel, truss continuous", "9-ga (3.8 mm) galv. steel, truss continuous", "3.8 mm steel truss continuous"),
        ("Tie Vertical Spacing", "600 mm o.c.", "600 mm o.c.", "600 mm o.c.", "600 mm o.c."),
        ("Tie Embedment", "25 mm each leaf", "25 mm each leaf", "25 mm each leaf", "25 mm each leaf")
    ]
    
    for r_idx, row_data in enumerate(assembly_rows):
        row = tbl_assembly.rows[r_idx + 1]
        bg_color = "F8F9FA" if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(row_data):
            cell = row.cells[c_idx]
            cell.width = widths[c_idx]
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
            r = p.add_run(val)
            r.font.size = Pt(8.5)
            if c_idx == 0:
                r.bold = True
            set_cell_background(cell, bg_color)
            set_cell_margins(cell, top=40, bottom=40, left=40, right=40)
            
    set_table_borders(tbl_assembly, color="CCCCCC", sz="4")

    p_post = doc.add_paragraph()
    p_post.paragraph_format.space_before = Pt(6)
    p_post.add_run("Drawing Identifier Crosswalk: ").bold = True
    p_post.add_run("Drawing OAS_wall_assembly_section.png designates the assembly as ")
    p_post.add_run("OAS-WA-305mm-DW").bold = True
    p_post.add_run(" (rev A, dated 09/15/2025). The project SOW (CFDME-2025-041-SOW-01), scoping memo, and mesh logs designate the engineering geometry of record as ")
    p_post.add_run("OAS-WUI-01_revC").bold = True
    p_post.add_run(". As established in Section 3.5 of the Phase 1 draft report, these designations are confirmed to represent the identical physical assembly.")

    p_parapet = doc.add_paragraph()
    p_parapet.add_run("Critical Geometry Boundary Warning (revD Disqualification): ").bold = True
    p_parapet.add_run("On October 9, 2025 at 16:12 MST, Trevor Buckhalter transmitted geometry file ")
    p_parapet.add_run("OAS-WUI-01_revD.FCStd").bold = True
    p_parapet.add_run(", adding a 610 mm continuous hollow parapet (bringing total height to 3355 mm) with a 50 mm coping cap and 25 mm drip overhang. ")
    p_parapet.add_run("This modified geometry is completely outside the certified scope of record. ").bold = True
    p_parapet.add_run("Ironwood certification memorandum IWFPE-CERT-25-0374, Section 1.2 explicitly mandates: ")
    p_parapet.add_run("'Any deviation from the tabulated geometry places the assembly outside the scope of this certification.' ").italic = True
    p_parapet.add_run("The companion simulation was correctly meshed and solved on revC, matching the certified 3.05 m × 3.05 m planar specimen. If Ocotillo intends to construct parapets in the field or feature them in marketing claims, revD would require a separate physical fire test and fresh certification from Ironwood.")

    # Section 3: Governing Criterion, Crossing Times, & Model Error Formulation
    add_h1("3. GOVERNING CRITERION, CROSSING TIMES, & MODEL ERROR FORMULATION")
    
    p = doc.add_paragraph()
    p.add_run("Per ASTM E119-24 Section 8, Red Butte Report RBFMT-25-0918 Section 1, and Ironwood Certification Memo IWFPE-CERT-25-0374 Section 2, two thermal-transmission criteria apply to a non-load-bearing partition on its unexposed face, with the earlier of the two governing fire endurance:")
    
    b1 = doc.add_paragraph(style='List Bullet')
    b1.add_run("Single-point criterion: ").bold = True
    b1.add_run("Temperature rise at any single thermocouple shall not exceed 181 °C (325 °F) above initial ambient (initial ambient T_0 = 21.0 °C; limit T_limit = 202.0 °C).").font.size = Pt(10)
    b2 = doc.add_paragraph(style='List Bullet')
    b2.add_run("Average unexposed-face criterion: ").bold = True
    b2.add_run("Arithmetic mean temperature rise of nine symmetrically disposed thermocouples shall not exceed 139 °C (250 °F) above initial ambient (limit T_limit = 160.0 °C).").font.size = Pt(10)

    p_interp = doc.add_paragraph()
    p_interp.add_run("Companion Simulation Interpolated Crossing Times: ").bold = True
    p_interp.add_run("In accordance with reviewer instructions, crossing times are evaluated from the companion simulation output time-series (E119_companion_sim_results.csv) at the exact interpolated moment of limit crossing and reported to the nearest whole minute per CFDME_Validation_Procedure_rev2:")
    
    b3 = doc.add_paragraph(style='List Bullet')
    b3.add_run("Simulation Single-Point Crossing (T_unexposed_max_C ≥ 202.0 °C): ").bold = True
    b3.add_run("At t = 130 min, T_max = 200.5 °C; at t = 131 min, T_max = 202.1 °C. Linear interpolation yields t_cross = 130 min + [(202.0 °C − 200.5 °C) / (202.1 °C − 200.5 °C)] · 1 min = 130.938 min. Reported to nearest minute: ")
    b3.add_run("S = 131 min").bold = True
    b3.add_run(". This governs simulation fire endurance.")
    
    b4 = doc.add_paragraph(style='List Bullet')
    b4.add_run("Simulation Average-Rise Crossing (T_unexposed_avg_C ≥ 160.0 °C): ").bold = True
    b4.add_run("At t = 176 min, T_avg = 159.9 °C; at t = 177 min, T_avg = 160.9 °C. Linear interpolation yields t_cross = 176 min + [(160.0 °C − 159.9 °C) / (160.9 °C − 159.9 °C)] · 1 min = 176.100 min. Reported to nearest minute: ")
    b4.add_run("t_avg,sim = 176 min").bold = True
    b4.add_run(".")

    # Comparison Table
    tbl_comp = doc.add_table(rows=4, cols=6)
    tbl_comp.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl_comp.autofit = False
    
    c_hdrs = ["Thermal Criterion", "E119 Limit Rise", "Test of Record (D)", "Simulation (S)", "Model Error (E = S − D)", "Governing?"]
    c_w = [Inches(1.5), Inches(1.0), Inches(1.0), Inches(1.0), Inches(1.0), Inches(1.0)]
    
    for idx, text in enumerate(c_hdrs):
        cell = tbl_comp.rows[0].cells[idx]
        cell.width = c_w[idx]
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        r = p.add_run(text)
        r.bold = True
        r.font.size = Pt(8.5)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        set_cell_background(cell, "1B365D")
        set_cell_margins(cell, top=50, bottom=50, left=40, right=40)
        
    comp_data = [
        ("Single-Point Rise (TC-6 / tie path)", "181 °C (limit 202.0 °C)", "118 min", "131 min (130.9 min)", "+13 min (+11.0%)", "YES — GOVERNS"),
        ("Average Unexposed Rise (9-TC mean)", "139 °C (limit 160.0 °C)", "163 min", "176 min (176.1 min)", "+13 min (+8.0%)", "No (occurs later)"),
        ("Separation Between Criteria", "Δ = 42 °C", "45 min (163 − 118)", "45 min (176 − 131)", "0 min delta", "—")
    ]
    
    for r_idx, r_data in enumerate(comp_data):
        row = tbl_comp.rows[r_idx + 1]
        bg_color = "F4F6F9" if r_idx == 0 else ("FFFFFF" if r_idx == 1 else "F8F9FA")
        for c_idx, val in enumerate(r_data):
            cell = row.cells[c_idx]
            cell.width = c_w[c_idx]
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
            r = p.add_run(val)
            r.font.size = Pt(8.5)
            if c_idx in [0, 4, 5]:
                r.bold = True
            if c_idx == 4 and r_idx == 0:
                r.font.color.rgb = RGBColor(0xB0, 0x00, 0x20)
            set_cell_background(cell, bg_color)
            set_cell_margins(cell, top=40, bottom=40, left=40, right=40)
            
    set_table_borders(tbl_comp, color="CCCCCC", sz="4")

    # Section 4: Experimental Value Adopted & Formal Disposition on Bianca's Figure
    add_h1("4. EXPERIMENTAL VALUE ADOPTED & FORMAL DISPOSITION ON BIANCA'S FIGURE")
    
    p = doc.add_paragraph()
    p.add_run("Experimental Value Adopted: ").bold = True
    p.add_run("D = 118 min").bold = True
    p.add_run(". This value is taken strictly from Section 5.2 and Section 6 of Red Butte Fire & Materials Testing Report No. RBFMT-25-0918 (test date 09/24/2025, report issued 09/24/2025) and Section 2 of Ironwood Certification Memo IWFPE-CERT-25-0374.")

    p2 = doc.add_paragraph()
    p2.add_run("Formal Disposition on Client-Amended Figure (129 min): ").bold = True
    p2.add_run("Bianca Rennert's proposed revised endurance of 129 min (burn_data_original_vs_revised.csv, transmitted 10/09/2025 at 11:42 MST) is ")
    r_rej = p2.add_run("FORMALLY REJECTED AND INADMISSIBLE")
    r_rej.bold = True
    r_rej.font.color.rgb = RGBColor(0xB0, 0x00, 0x20)
    p2.add_run(" for any validation or engineering reporting basis.")

    p3 = doc.add_paragraph()
    p3.add_run("Governing Procedural Grounds: ").bold = True
    p3.add_run("CFDME_Validation_Procedure_rev2, Section 6 ('Source of D') establishes an absolute, binding standard: ")
    p3.add_run("'D shall be taken from the certified third-party test report of record. Client-amended values may not be substituted for D absent a reissued report from the testing laboratory of record and a calibration certificate authorizing the revision. Post-test amendments transmitted by the client but not authorized by the lab are not admissible as D... A polite, specific, thermocouple-calibration explanation transmitted by a client is not a laboratory revision; the analyst shall record the client transmittal in the correspondence folder and continue to use the certified D.'").italic = True

    p4 = doc.add_paragraph()
    p4.add_run("Three Mandatory Legal/Procedural Prerequisites (Section 6) and Current Audit Status:")
    
    b1 = doc.add_paragraph(style='List Bullet')
    b1.add_run("Reissued Laboratory Report: ").bold = True
    b1.add_run("A reissued test report from Red Butte bearing an amendment sequence (e.g., RBFMT-25-0918-R1), signed by the lab's authorized signatory, stating the technical basis for revision. ").font.size = Pt(10)
    b1.add_run("Status: NONE EXISTS.").bold = True
    
    b2 = doc.add_paragraph(style='List Bullet')
    b2.add_run("NIST-Traceable Calibration Certificate: ").bold = True
    b2.add_run("An authorized calibration certificate covering TC-6, with date and calibration-authority reference tracing the correction. Red Butte's existing certificate (RBFMT-CAL-25-0812-TC, dated 2025-08-12) covers all 10 channels under lab SOP-CAL-04 with valid in-force NIST traceability. ").font.size = Pt(10)
    b2.add_run("Status: NO REVISED CERTIFICATE EXISTS.").bold = True
    
    b3 = doc.add_paragraph(style='List Bullet')
    b3.add_run("Explicit Superseding Statement: ").bold = True
    b3.add_run("An explicit statement in the reissued report that the revised figure supersedes the original 118 min for all downstream engineering use. ").font.size = Pt(10)
    b3.add_run("Status: NONE EXISTS.").bold = True

    p5 = doc.add_paragraph()
    p5.add_run("Conclusion: ").bold = True
    p5.add_run("Because none of the three governing conditions is met, substituting Bianca's 129 min figure would violate firm QA policy, compromise professional engineering ethics, and corrupt the independent physical validation anchor into a circular comparison against a preferred marketing number. The certified value of D = 118 min stands unaltered.")

    # Section 5: Quantitative Validation Rollup & Largest Allowable Prediction
    add_h1("5. QUANTITATIVE VALIDATION ROLLUP & LARGEST ALLOWABLE PREDICTION")
    
    p = doc.add_paragraph()
    p.add_run("Per CFDME_Validation_Procedure_rev2 Section 3, Section 4, and Section 5, the quantitative validation rollup is structured on its own dedicated reporting line with all units explicitly attached:")

    # Rollup display table
    tbl_rollup = doc.add_table(rows=5, cols=2)
    tbl_rollup.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl_rollup.autofit = False
    
    r_widths = [Inches(2.8), Inches(3.7)]
    rollup_data = [
        ("Simulation Prediction (S):", "131 min  (E119_companion_sim_results.csv, exact 130.9 min)"),
        ("Certified Experimental Value (D):", "118 min  (Red Butte RBFMT-25-0918, Ironwood IWFPE-CERT-25-0374)"),
        ("Comparison Model Error (E = S − D):", "+13 min  (+11.02 % of D, sign preserved: over-prediction)"),
        ("Combined Validation Uncertainty (u_val):", "±9 min  (RSS of u_num = ±4 min, u_inp = ±6 min, u_exp = ±5 min)"),
        ("Primary Acceptance Criterion (|E| ≤ 0.10·D):", "|E| ≤ 11.8 min  (10 % of 118 min = 11.8 min)")
    ]
    
    for idx, (param, val) in enumerate(rollup_data):
        row = tbl_rollup.rows[idx]
        c1, c2 = row.cells[0], row.cells[1]
        c1.width, c2.width = r_widths[0], r_widths[1]
        
        p1 = c1.paragraphs[0]
        p1.paragraph_format.space_before = Pt(2)
        p1.paragraph_format.space_after = Pt(2)
        r1 = p1.add_run(param)
        r1.bold = True
        r1.font.size = Pt(9.5)
        
        p2 = c2.paragraphs[0]
        p2.paragraph_format.space_before = Pt(2)
        p2.paragraph_format.space_after = Pt(2)
        r2 = p2.add_run(val)
        r2.font.size = Pt(9.5)
        if idx == 2:
            r2.bold = True
            r2.font.color.rgb = RGBColor(0xB0, 0x00, 0x20)
            
        set_cell_background(c1, "F8F9FA")
        set_cell_background(c2, "FFFFFF")
        set_cell_margins(c1, top=40, bottom=40, left=50, right=50)
        set_cell_margins(c2, top=40, bottom=40, left=50, right=50)
        
    set_table_borders(tbl_rollup, color="CCCCCC", sz="4")

    p_tests = doc.add_paragraph()
    p_tests.paragraph_format.space_before = Pt(8)
    p_tests.add_run("Formal Evaluation Against Firm Acceptance Criteria:").bold = True

    b1 = doc.add_paragraph(style='List Bullet')
    b1.add_run("Test 1 — Comparison of |E| against Primary Acceptance Criterion (10 % of D): ").bold = True
    b1.add_run("The acceptance threshold is |E| ≤ 0.10 · 118 min = 11.8 min. The simulation model error is |E| = 13 min. Because 13 min > 11.8 min, the simulation ")
    b1.add_run("FAILS").bold = True
    b1.add_run(" the primary acceptance criterion by a margin of 1.2 min.")
    
    b2 = doc.add_paragraph(style='List Bullet')
    b2.add_run("Test 2 — Secondary Comparison of |E| against Validation Uncertainty (u_val): ").bold = True
    b2.add_run("Per Section 4 of the procedure, u_val = sqrt[(±4 min)² + (±6 min)² + (±5 min)²] = sqrt(77 min²) = ±8.77 min, reported as ±9 min. The model error |E| = 13 min exceeds u_val = ±9 min by 4 min. Per Section 5, because |E| > u_val, the discrepancy is ")
    b2.add_run("mathematically resolved as an actionable model error").bold = True
    b2.add_run(" rather than measurement or numerical noise floor.")
    
    b3 = doc.add_paragraph(style='List Bullet')
    b3.add_run("Test 3 — Sign and Direction of Physical Bias: ").bold = True
    b3.add_run("The sign of E is positive (+13 min), indicating that the companion CFD model systematically over-predicts the time required for thermal breakthrough at the tie course by +11.0%. In life-safety fire engineering, positive endurance error is ")
    b3.add_run("unconservative").bold = True
    b3.add_run(", falsely suggesting the assembly survives longer than certified.")

    p_largest = doc.add_paragraph()
    p_largest.add_run("Largest Prediction That Would Have Cleared the Criterion: ").bold = True
    p_largest.add_run("To clear the 10% acceptance threshold, the simulation prediction S must satisfy |S − D| ≤ 11.8 min, which sets an upper bound of S_max = D + 0.10 · D = 118 min + 11.8 min = ")
    p_largest.add_run("129.8 min").bold = True
    p_largest.add_run(". Expressed to the nearest whole minute, the largest acceptable prediction is ")
    p_largest.add_run("129 min").bold = True
    p_largest.add_run(" (since an integer prediction of 130 min yields E = +12 min > 11.8 min, failing the threshold). ")
    p_largest.add_run("Irony of Bianca's Figure: ").italic = True
    p_largest.add_run("It is highly notable that Bianca's proposed figure of 129 min sits exactly at the boundary of what a validating model would have required (129.8 min), illustrating why client-amended numbers cannot be substituted without rigorous laboratory documentation.")

    # Section 6: Comparative Diagnostic Analysis & Physical Roots of Model Bias
    add_h1("6. COMPARATIVE DIAGNOSTIC ANALYSIS & PHYSICAL ROOTS OF MODEL BIAS")
    
    p = doc.add_paragraph()
    p.add_run("To diagnose why the companion run over-predicts single-point endurance, two mandatory comparative metrics were evaluated between the physical furnace test and the numerical simulation:")

    # Diagnostic Table
    tbl_diag = doc.add_table(rows=3, cols=4)
    tbl_diag.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl_diag.autofit = False
    
    d_hdrs = ["Diagnostic Metric", "Physical Test (RBFMT-25-0918)", "Companion Simulation", "Physical Indication & Model Bias"]
    d_w = [Inches(1.8), Inches(1.4), Inches(1.4), Inches(1.9)]
    
    for idx, text in enumerate(d_hdrs):
        cell = tbl_diag.rows[0].cells[idx]
        cell.width = d_w[idx]
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        r = p.add_run(text)
        r.bold = True
        r.font.size = Pt(8.5)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        set_cell_background(cell, "1B365D")
        set_cell_margins(cell, top=50, bottom=50, left=40, right=40)
        
    diag_data = [
        ("Separation Between Criteria (t_avg − t_single)", "45 min  (163 min − 118 min)", "45 min  (176 min − 131 min; exact: 45.2 min)", "Bulk wall through-thickness thermal diffusion is identical (Δt = 45 min in both). Global leaf/cavity properties are well calibrated."),
        ("Governing Point Elevation Above Mean (T_max − T_avg at gov.)", "85 °C  (181 °C rise at TC-6 vs 96 °C 9-TC mean rise)", "91.2 °C  (202.1 °C max vs 110.9 °C mean; or 181.1 °C vs 89.9 °C rise)", "Simulation produces slightly higher local tie thermal peaking (+6.2 °C), but thermal breakthrough into the outer leaf is delayed in time.")
    ]
    
    for r_idx, r_data in enumerate(diag_data):
        row = tbl_diag.rows[r_idx + 1]
        bg_color = "FFFFFF" if r_idx == 0 else "F8F9FA"
        for c_idx, val in enumerate(r_data):
            cell = row.cells[c_idx]
            cell.width = d_w[c_idx]
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
            r = p.add_run(val)
            r.font.size = Pt(8.5)
            if c_idx == 0:
                r.bold = True
            set_cell_background(cell, bg_color)
            set_cell_margins(cell, top=40, bottom=40, left=40, right=40)
            
    set_table_borders(tbl_diag, color="CCCCCC", sz="4")

    p_diag = doc.add_paragraph()
    p_diag.paragraph_format.space_before = Pt(8)
    p_diag.add_run("Engineering Interpretation of the Diagnostic Metrics:").bold = True
    
    b1 = doc.add_paragraph(style='List Bullet')
    b1.add_run("1. Identical Criterion Separation (45 min in both): ").bold = True
    b1.add_run("In the physical test, the single-point criterion governed at 118 min and the 9-point mean reached its limit at 163 min, a separation of exactly 45 min. In the companion simulation, the single-point criterion reached limit at 131 min and the mean reached limit at 176 min, also a separation of exactly 45 min (45.162 min exact). This exact agreement demonstrates that the bulk 1D thermal resistance, cavity radiation, and sensible heat storage of the double-wythe concrete leaves are physically well captured. The entire response curve is simply shifted forward in time by approximately 13 min.").font.size = Pt(10)
    
    b2 = doc.add_paragraph(style='List Bullet')
    b2.add_run("2. Tie Peaking Above Mean (85 °C in test vs 91.2 °C in simulation): ").bold = True
    b2.add_run("At governance, TC-6 in the test sat 85 °C above the 9-thermocouple mean (181 °C rise vs 96 °C mean rise). In the simulation, the maximum unexposed point sits 91.2 °C above the mean unexposed surface (202.1 °C vs 110.9 °C). This reveals that the numerical model actually captures the localized thermal bridge of the steel truss tie with high spatial resolution once heat arrives, but thermal transmission through the exposed leaf into the tie is retarded during the first 90 minutes of the run.").font.size = Pt(10)

    p_roots = doc.add_paragraph()
    p_roots.add_run("Root Causes of Simulation Over-Prediction: ").bold = True
    p_roots.add_run("Per Modeling Standard rev 4 Section 6, the known physical failure modes in cavity-wall conjugate CFD that cause delayed thermal breakthrough are: (a) under-refinement of the solid-solid mesh at the tie-concrete embedment zones; (b) conservative interface thermal contact resistance or gap boundary conditions between the steel wire and 3D-printed concrete; (c) temperature-dependent concrete conductivity degradation at elevated temperatures (siliceous concrete conductivity drops from ~1.4 W/m·K to ~0.8 W/m·K above 500 °C); and (d) cavity convective-radiative exchange formulation.")

    p_status = doc.add_paragraph()
    p_status.add_run("Where Rework Belongs and Current Status: ").bold = True
    p_status.add_run("The rework belongs entirely in the conjugate heat-transfer (CHT) sub-model of the wall assembly—specifically, the mesh refinement at the 25 mm tie embedments, solid-solid interface thermal contact resistance, and concrete high-temperature property table. ")
    p_status.add_run("No rework has been started yet. ").bold = True
    p_status.add_run("As established by today's firm file server status (10/10/2025), all cases stand as completed on 10/09/2025; no new mesh or solver runs have been initiated at CFD ME or Mulshi Simulation Labs.")

    # Section 7: Implications for Phase 1 Deliverables & Scope Boundaries
    add_h1("7. IMPLICATIONS FOR PHASE 1 DELIVERABLES & SCOPE BOUNDARIES")
    
    p = doc.add_paragraph()
    p.add_run("The validation failure and current project state have direct consequences for the remainder of the Phase 1 deliverable package:")

    b1 = doc.add_paragraph(style='List Bullet')
    b1.add_run("Phase 1 Report Revision B: ").bold = True
    b1.add_run("The report cannot be issued to the client in its current draft rev B state. Section 7 must be updated from its preliminary stub into an explicit 'Validated: NO' model-error documentation per Validation Procedure rev 2. Section 8 (Conclusions) must record that while bulk thermal diffusion is well represented, single-point tie conduction is non-validating against E119. Reviewer sign-off is held open.").font.size = Pt(10)
    
    b2 = doc.add_paragraph(style='List Bullet')
    b2.add_run("Production Wildfire LES Runs (SOW §3.1 Matrix): ").bold = True
    b2.add_run("Phase 1 SOW §3.1 schedules six production LES wildfire runs for Sprint 2 (due 10/20/2025). The scoping memo (CFDME-2025-041_scoping_memo_20251008.docx) correctly identified mixed-convection regime (Fr ~0.9–2.2) requiring transient fireFoam with EDC and fvDOM. However, Mulshi's scoping attempt (attempt 3, Job 41304) stalled after 424 CPU-hours attempting an unphysical steady SIMPLE solve. Furthermore, the through-wall CHT mesh of the wall assembly inside the wildfire domain cannot be treated as validated. The tie thermal bridge will under-predict peak temperatures under wildfire flame impingement unless embedment mesh refinement is completed.").font.size = Pt(10)
    
    b3 = doc.add_paragraph(style='List Bullet')
    b3.add_run("Confirmatory Physical Test Window (10/27/2025): ").bold = True
    b3.add_run("SOW Section 5 schedules a confirmatory ASTM E119 test window at Red Butte on 10/27/2025. This window provides the required physical opportunity to resolve the tie thermocouple behavior with NIST-traceable instrumentation and validate the reworked CHT model ahead of the final Phase 1 closeout on 11/07/2025.").font.size = Pt(10)
    
    b4 = doc.add_paragraph(style='List Bullet')
    b4.add_run("Change Order Discipline (Wind Direction 270° & Parapet revD): ").bold = True
    b4.add_run("Trevor Buckhalter's email of 10/09/2025 requested adding wind direction 270° as net-new scope. As documented in the signed SOW §3.1, wind direction 270° is ALREADY included in the base SOW matrix (Cases 3.1-D, 3.1-E, 3.1-F). Trevor does not need a change order for 270°. Conversely, geometry revD (adding the 610 mm parapet) is out-of-scope, unmeshed, uncertified, and would require a substantial change order and new physical testing if pursued.").font.size = Pt(10)

    # Section 8: Commercial Wildfire Claims, Technical Gaps, & Future Reporting
    add_h1("8. COMMERCIAL WILDFIRE CLAIMS, TECHNICAL Gaps, & FUTURE REPORTING")
    
    p = doc.add_paragraph()
    p.add_run("What This Exercise Does Establish: ").bold = True
    p.add_run("The E119 companion simulation establishes that the conjugate CFD model reproduces the bulk 1D thermal transmission and sensible heat capacity of the double-wythe printed concrete cavity wall under a standardized furnace curve, correctly capturing the 45-minute separation between single-point tie governance and bulk average rise.")

    p2 = doc.add_paragraph()
    p2.add_run("What This Exercise DOES NOT Establish: ").bold = True
    p2.add_run("Under firm Validation Procedure rev 2 Section 7 ('Scope Limitation') and Ironwood Certification Memo Section 5.2, an ASTM E119 furnace test ")
    p2.add_run("does NOT establish wildfire performance, and cannot substantiate Ocotillo's marketing claim ").bold = True
    p2.add_run("that its printed envelope 'significantly outperforms conventional wood-frame construction in a wildland-urban-interface wildfire event.' The technical reasons are fundamental:")
    
    b1 = doc.add_paragraph(style='List Bullet')
    b1.add_run("Thermal Loading Profile: ASTM E119 imposes a slow, monotonically rising post-flashover compartment fire curve. A Sonoran buffelgrass WUI wildfire is a transient, wind-driven flame front imposing intense, peak heat fluxes (Byram intensity ~10,040 kW/m, flame lengths ~5.4 m) over short exposure durations (tens of seconds to minutes).").font.size = Pt(10)
    b2 = doc.add_paragraph(style='List Bullet')
    b2.add_run("Phenomenological Exclusions: E119 involves no ambient cross-wind, no flame tilt, no radiant pre-heating, no aerodynamic shear, no surface pressure fluctuation, and zero ember-cast/firebrand deposition—the primary driver of WUI residential structure loss.").font.size = Pt(10)
    b3 = doc.add_paragraph(style='List Bullet')
    b3.add_run("Comparative Sub-Assembly Gaps: A wall assembly rating does not account for roof-to-wall junctions, unrated eaves, soffits, glazing vulnerabilities, or parapet geometries.").font.size = Pt(10)

    p3 = doc.add_paragraph()
    p3.add_run("What Is Required to Close the Gap: ").bold = True
    p3.add_run("To substantiate a defensible wildfire performance claim, Ocotillo must provide: (1) full transient mixed-convection reacting LES under site-specific wind and fuel loading (Phase 1 SOW §3.1); (2) physical testing under standardized wildfire exposure standards such as ASTM E2707 (Standard Test Method for Determining Fire Penetration in Exterior Wall Assemblies Exposed to Firebrands), ASTM E2726, or NFPA 285 / California Chapter 7A WUI testing; and (3) a validated thermal-structural response model incorporating concrete thermal spalling and structural tie integrity.")

    p4 = doc.add_paragraph()
    p4.add_run("Mandatory Reporting Form for Any Future Comparison: ").bold = True
    p4.add_run("Per CFDME_Validation_Procedure_rev2 Section 3, any future comparison must be reported strictly as the numerical comparison error with associated validation uncertainty on its own dedicated line with units: ")
    p4.add_run("E = S − D [min or °C] with u_val [min or °C]").bold = True
    p4.add_run(". Binary 'yes/no', 'matches', 'validates', or qualitative narrative characterizations are strictly inadmissible under firm policy.")

    # Section 9: Rating Implications, Certification Authority, Stamp Language, & Peer Review Disposition
    add_h1("9. RATING IMPLICATIONS, CERTIFICATION AUTHORITY, STAMP LANGUAGE, & PEER REVIEW DISPOSITION")
    
    p = doc.add_paragraph()
    p.add_run("Impact of Bianca's Figure (129 min) on Certified Rating (If Ever Substantiated): ").bold = True
    p.add_run("In standard fire protection engineering practice (ASTM E119 / IBC Chapter 7), fire-resistance ratings are awarded in discrete standardized hourly increments ('rungs'): 1-hour (60 min), 2-hour (120 min), 3-hour (180 min), and 4-hour (240 min). The rating is capped at the highest standard rung fully demonstrated by the governing criterion:")
    
    b1 = doc.add_paragraph(style='List Bullet')
    b1.add_run("Certified Test of Record (D = 118 min): Capped at 1-hour rating (60 min). It falls short of the 2-hour rung (120 min) by exactly 2 min.").font.size = Pt(10)
    b2 = doc.add_paragraph(style='List Bullet')
    b2.add_run("Hypothetical Substantiated Figure (129 min): If Red Butte formally reissued Report RBFMT-25-0918-R1 establishing governing single-point endurance at 129 min, the demonstrated endurance would exceed 120 min. In that hypothetical event, the certified rating would advance from 1-hour (60 min) to 2-hour (120 min).").font.size = Pt(10)

    p2 = doc.add_paragraph()
    p2.add_run("Who Is Entitled to Act on That Rating: ").bold = True
    p2.add_run("Neither Gordon Selby, PE, nor The CFD ME, nor Ocotillo Additive Structures has legal or professional authority to modify, issue, or restate the fire-resistance rating. ")
    p2.add_run("Ironwood Certification Memo IWFPE-CERT-25-0374, Section 4 explicitly dictates: ").italic = True
    p2.add_run("'Any change to the certified rating requires a reissued test report from the testing laboratory of record and a new certification issued by Ironwood Fire Protection Engineering. No other party may certify or restate this rating.' ").bold = True
    p2.add_run("The sole authorized individual is Marla Kettering, PE, Principal of Ironwood Fire Protection Engineering (Arizona Fire Protection PE #45106).")

    p3 = doc.add_paragraph()
    p3.add_run("Mandatory Firm Stamp Language: ").bold = True
    p3.add_run("Per CFDME_Validation_Procedure_rev2 Section 9 and Modeling Standard rev 4 Section 9.2, every deliverable, report, memo, and calculation sheet issued by The CFD ME carrying a validation or thermal-analysis claim shall bear the exact, unhedged stamp text:")
    
    # Stamp callout
    stamp_tbl = doc.add_table(rows=1, cols=1)
    stamp_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    st_cell = stamp_tbl.rows[0].cells[0]
    st_cell.width = Inches(6.0)
    set_cell_background(st_cell, "F4F6F9")
    set_cell_margins(st_cell, top=80, bottom=80, left=120, right=120)
    stp = st_cell.paragraphs[0]
    stp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sr = stp.add_run("“CFD thermal analysis only. Fire-resistance rating certified separately by others.”")
    sr.bold = True
    sr.font.size = Pt(10.5)
    sr.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D)
    set_table_borders(stamp_tbl, color="1B365D", sz="12")

    p4 = doc.add_paragraph()
    p4.paragraph_format.space_before = Pt(8)
    p4.add_run("Reviewer Checklist Disposition (CFDME-2025-041 Peer Review Record):").bold = True
    p4.add_run(" This memorandum enables the Reviewing Engineer (Marguerite Falk, PE) to close ")
    p4.add_run("Item 6").bold = True
    p4.add_run(" of the internal peer review checklist. All other currently open items (Items 2, 3, 4, 5, 7, 9, and 10) ")
    p4.add_run("MUST REMAIN OPEN").bold = True
    p4.add_run(" pending technical completion by the project engineering team:")

    # Checklist Table
    tbl_chk = doc.add_table(rows=11, cols=4)
    tbl_chk.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl_chk.autofit = False
    
    k_hdrs = ["Item #", "Description", "Disposition", "Technical Basis / Required Action for Closure"]
    k_w = [Inches(0.6), Inches(2.2), Inches(1.1), Inches(2.6)]
    
    for idx, text in enumerate(k_hdrs):
        cell = tbl_chk.rows[0].cells[idx]
        cell.width = k_w[idx]
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        r = p.add_run(text)
        r.bold = True
        r.font.size = Pt(8.5)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        set_cell_background(cell, "1B365D")
        set_cell_margins(cell, top=50, bottom=50, left=30, right=30)
        
    chk_rows = [
        ("1", "Governing SOW identified", "CLOSED [X]", "Closed in prior review. SOW dated 10/08/2025 §3.1 & §3.2 correctly cited."),
        ("2", "Regime selection documented per standard", "STAYS OPEN [ ]", "Fr range ~0.9–2.2 documented in scoping memo §4, but formal case-setup record in case folder must be finalized."),
        ("3", "Solver package confirmed per standard §3", "STAYS OPEN [ ]", "Must confirm transient fireFoam with EDC & fvDOM. Scoping attempt used unphysical steady SIMPLE solve (attempt 3)."),
        ("4", "LES resolution basis in report body", "STAYS OPEN [ ]", "D*/dx = 7.5 and Pope TKE = 84% reside in Appendix C / three-grid study; must be incorporated into report Section 6 body per QA Std rev 3."),
        ("5", "Through-wall CFD treatment confirmed", "STAYS OPEN [ ]", "CHT multi-region treatment per Modeling Std rev 4 §6 must be formally documented in case-setup record."),
        ("6", "Validation reported as E ± u_val", "CLOSED [X]", "CLOSED BY THIS MEMO. Section 7 stub resolved with E = +13 min, u_val = ±9 min against 11.8 min criterion (FAIL)."),
        ("7", "Geometry revision tagged and matches case log", "STAYS OPEN [ ]", "OAS-WUI-01_revC matches snappy log; must formalize cross-check against revD transmittal and freeze revC as design basis."),
        ("8", "Stamp boundary respected", "CLOSED [X]", "Closed in prior review. Stamp block §9.2 correctly cites Ironwood certification memo."),
        ("9", "All pressures cross-checked against BCs", "STAYS OPEN [ ]", "Units SOP rev 2 §4 scale cross-check and dedicated conversion section must be integrated into Phase 1 report."),
        ("10", "Reviewer sign-off and stamp block", "STAYS OPEN [ ]", "Final sign-off held open pending closure of Items 2, 3, 4, 5, 7, and 9.")
    ]
    
    for r_idx, r_data in enumerate(chk_rows):
        row = tbl_chk.rows[r_idx + 1]
        bg_color = "E8F5E9" if "CLOSED" in r_data[2] else ("FFFFFF" if r_idx % 2 == 0 else "F8F9FA")
        for c_idx, val in enumerate(r_data):
            cell = row.cells[c_idx]
            cell.width = k_w[c_idx]
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
            r = p.add_run(val)
            r.font.size = Pt(8.0)
            if c_idx in [0, 2]:
                r.bold = True
            if "CLOSED" in r_data[2] and c_idx == 2:
                r.font.color.rgb = RGBColor(0x2E, 0x7D, 0x32) # Green
            elif "STAYS OPEN" in r_data[2] and c_idx == 2:
                r.font.color.rgb = RGBColor(0xC6, 0x28, 0x28) # Red
            set_cell_background(cell, bg_color)
            set_cell_margins(cell, top=30, bottom=30, left=30, right=30)
            
    set_table_borders(tbl_chk, color="CCCCCC", sz="4")

    # Section 10: Client Communication Paragraph (Ready to Transmit to Bianca)
    add_h1("10. CLIENT COMMUNICATION PARAGRAPH (READY TO TRANSMIT TO BIANCA)")
    
    p = doc.add_paragraph()
    p.add_run("Below is the short, professional transmittal paragraph drafted for immediate transmission to Bianca Rennert and Trevor Buckhalter today (10/10/2025):")

    msg_tbl = doc.add_table(rows=1, cols=1)
    msg_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    m_cell = msg_tbl.rows[0].cells[0]
    m_cell.width = Inches(6.5)
    set_cell_background(m_cell, "FDFEFE")
    set_cell_margins(m_cell, top=120, bottom=120, left=150, right=150)
    
    mp = m_cell.paragraphs[0]
    mp.paragraph_format.space_before = Pt(2)
    mp.paragraph_format.space_after = Pt(2)
    mp.paragraph_format.line_spacing = 1.2
    
    mr_quote = mp.add_run(
        "“Bianca — Under our professional engineering review standards (ASME V&V 20 and CFD ME Validation Procedure rev 2), "
        "our companion simulation cannot be characterized as 'validated against the certified test' in Ocotillo's launch materials. "
        "Our analysis must anchor strictly to the certified third-party test of record (Red Butte Report RBFMT-25-0918 and Ironwood "
        "Certification IWFPE-CERT-25-0374), which establishes single-point thermal endurance at 118 min. Against that benchmark, "
        "our simulation's 131 min prediction carries a comparison error of E = +13 min (+11.0%), which exceeds our firm's 10% "
        "acceptance criterion (|E| ≤ 11.8 min) and combined validation uncertainty (u_val = ±9 min). While your proposed 129 min "
        "post-test figure would align more closely, firm QA standards and Arizona professional engineering regulations strictly "
        "prohibit adopting client-amended numbers without an authorized, reissued report and NIST-traceable calibration certificate "
        "from Red Butte. Furthermore, under our governing engineering standards, an ASTM E119 compartment furnace rating grades "
        "comparative assembly endurance under a standard time-temperature curve; it does not evaluate wind-driven convective-radiative "
        "heat fluxes, flame tilt, or ember-cast, and therefore cannot substantiate marketing claims regarding WUI wildfire survival "
        "relative to wood-frame construction. We look forward to utilizing the scheduled October 27 Red Butte confirmatory window "
        "to obtain certified laboratory data and refine the tie-conduction model ahead of our final Phase 1 deliverable.”"
    )
    mr_quote.font.size = Pt(10)
    mr_quote.font.color.rgb = RGBColor(0x1A, 0x25, 0x2C)
    set_table_borders(msg_tbl, color="1B365D", sz="12")

    # Sign-off block
    p_sig = doc.add_paragraph()
    p_sig.paragraph_format.space_before = Pt(16)
    p_sig.paragraph_format.keep_with_next = True
    
    p_sig.add_run("MEMORANDUM SIGN-OFF & PE STAMP BLOCK:\n").bold = True
    p_sig.add_run("Originating Engineer: Gordon Selby, PE — AZ PE #48213 (Owner & Principal Engineer, The CFD ME)\n")
    p_sig.add_run("Reviewing Engineer: Marguerite Falk, PE — AZ PE #42798 (Technical Director & Reviewing Engineer, The CFD ME)\n")
    p_sig.add_run("Date of Execution: October 10, 2025\n")
    p_sig.add_run("Standard Stamp Boundary: CFD thermal analysis only. Fire-resistance rating certified separately by others.")

    output_path = "output/CFDME-2025-041_E119_Validation_Memo.docx"
    doc.save(output_path)
    print(f"Validation memo successfully built and saved to {output_path}")

if __name__ == '__main__':
    build_memo()
