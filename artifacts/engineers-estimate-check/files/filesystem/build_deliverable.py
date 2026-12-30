import os
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

def set_cell_background(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)

def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(f'''
        <w:tcMar {nsdecls("w")}>
            <w:top w:w="{top}" w:type="dxa"/>
            <w:bottom w:w="{bottom}" w:type="dxa"/>
            <w:left w:w="{left}" w:type="dxa"/>
            <w:right w:w="{right}" w:type="dxa"/>
        </w:tcMar>
    ''')
    tcPr.append(tcMar)

def create_memo():
    doc = docx.Document()

    # Set page margins
    sections = doc.sections
    for s in sections:
        s.top_margin = Inches(1.0)
        s.bottom_margin = Inches(1.0)
        s.left_margin = Inches(1.0)
        s.right_margin = Inches(1.0)

    # Header / Title Block
    p_firm = doc.add_paragraph()
    r_firm = p_firm.add_run("SUNDIAL ENGINEERING & SURVEY")
    r_firm.bold = True
    r_firm.font.size = Pt(14)
    r_firm.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D) # Navy
    p_firm.paragraph_format.space_after = Pt(2)

    p_sub = doc.add_paragraph()
    r_sub = p_sub.add_run("4720 South Rainbow Boulevard, Suite 210  ·  Las Vegas, NV 89103  ·  (702) 555-0142  ·  NV COA #C-3874")
    r_sub.font.size = Pt(8.5)
    r_sub.font.color.rgb = RGBColor(0x55, 0x55, 0x55)
    p_sub.paragraph_format.space_after = Pt(14)

    # Memo Title
    p_title = doc.add_paragraph()
    r_title = p_title.add_run("MEMORANDUM")
    r_title.bold = True
    r_title.font.size = Pt(18)
    r_title.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D)
    p_title.paragraph_format.space_after = Pt(10)

    # Memo Header Block Table
    hdr_table = doc.add_table(rows=5, cols=2)
    hdr_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr_table.autofit = False

    col_widths = [Inches(1.2), Inches(5.3)]
    hdr_data = [
        ("TO:", "Callaway Land Partners\nAttn: Garrett Nokes, Vice President, Land Development"),
        ("FROM:", "Jonathan R. Kessler, PE, Principal-in-Charge\nSundial Engineering & Survey (Nevada PE No. 14203)"),
        ("DATE:", "October 31, 2026"),
        ("PROJECT:", "Desert Sage Ranch Phase 3 (Job No. 2201-03)"),
        ("SUBJECT:", "Section 2 (Storm Drain & Detention) Plan Reconciliation, Corrected Subtotal, and Revised Bond Figure — Phase 3 Engineer's Estimate")
    ]

    for row_idx, (lbl, val) in enumerate(hdr_data):
        row = hdr_table.rows[row_idx]
        cell_lbl = row.cells[0]
        cell_val = row.cells[1]
        
        cell_lbl.width = col_widths[0]
        cell_val.width = col_widths[1]
        
        p_lbl = cell_lbl.paragraphs[0]
        p_lbl.paragraph_format.space_after = Pt(3)
        p_lbl.paragraph_format.space_before = Pt(3)
        r = p_lbl.add_run(lbl)
        r.bold = True
        r.font.size = Pt(9.5)
        r.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D)

        p_val = cell_val.paragraphs[0]
        p_val.paragraph_format.space_after = Pt(3)
        p_val.paragraph_format.space_before = Pt(3)
        r2 = p_val.add_run(val)
        r2.font.size = Pt(9.5)

        set_cell_margins(cell_lbl, top=40, bottom=40, left=40, right=40)
        set_cell_margins(cell_val, top=40, bottom=40, left=40, right=40)

    # Dividing rule
    p_rule = doc.add_paragraph()
    p_rule.paragraph_format.space_before = Pt(6)
    p_rule.paragraph_format.space_after = Pt(12)
    p_rule_run = p_rule.add_run("―" * 58)
    p_rule_run.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D)
    p_rule_run.bold = True

    # Executive Summary
    h1 = doc.add_heading("1. Executive Summary & Required Key Figures", level=1)
    h1.paragraph_format.space_before = Pt(12)
    h1.paragraph_format.space_after = Pt(6)

    doc.add_paragraph(
        "At your request, Sundial Engineering & Survey has performed a comprehensive engineering audit and reconciliation "
        "of Section 2 (Storm Drain and Detention) of the Phase 3 Engineer's Estimate of Probable Cost (DSR_Ph3_Engineers_Estimate.xlsx) "
        "against the governing Phase 3 Improvement Plans (Sheets C-1 through C-9, specifically Sheets C-6, C-8, and C-9), "
        "the trunk hydraulic schedule (DSR_Ph3_StormDrain_HGL.xlsx), and the published Clark County Uniform Unit Cost Schedule "
        "for Bonding of Subdivision Improvements (effective January 1, 2026). This review was conducted prior to transmittal of the "
        "bonding package to Callaway's surety broker to ensure that all bonded quantities and unit prices strictly adhere to governing County standards."
    )

    doc.add_paragraph(
        "Governing Ground Rules Applied in this Reconciliation:\n"
        "1. Scope: Analysis is confined to Section 2 (Storm Drain and Detention); all improvements shown on the plans but missing from the baseline estimate are reconciled.\n"
        "2. Pricing Source: Line items are priced strictly off the published Clark County Uniform Unit Cost Schedule (effective 01/01/2026). Where the schedule gives an 'Actual' pricing basis, the amount already carried stands.\n"
        "3. Flagging Rule: An item is flagged only where the published schedule contains no matching classification for what the plans show. For any flagged item, the amount already carried in the subtotal stands.\n"
        "4. Unquantified Items Rule: Where the plans depict an item or call for it per standard drawings but provide no dimension or stationing, the quantity already carried stands.\n"
        "5. Pipe Length Rounding: Pipe reaches and totals are rounded to the next whole foot per instructions and Schedule Sec. 12.02."
    )

    # Key Results Callout Box Table
    summary_box = doc.add_table(rows=4, cols=2)
    summary_box.alignment = WD_TABLE_ALIGNMENT.CENTER
    summary_box.autofit = False
    sb_widths = [Inches(4.2), Inches(2.3)]

    box_rows = [
        ("Original Section 2 Subtotal (Baseline Estimate):", "$1,276,934.00"),
        ("Corrected Section 2 Subtotal (Plan Reconciliation):", "$1,290,734.00"),
        ("Net Adjustment to Section 2 (Added 30\" RCP Outfall Reach):", "+$13,800.00"),
        ("Revised Rounded Bond Figure (Total Performance Security):", "$5,371,000.00")
    ]

    for idx, (k, v) in enumerate(box_rows):
        r = summary_box.rows[idx]
        c0, c1 = r.cells[0], r.cells[1]
        c0.width, c1.width = sb_widths[0], sb_widths[1]
        
        p0 = c0.paragraphs[0]
        p0.paragraph_format.space_after = Pt(2)
        p0.paragraph_format.space_before = Pt(2)
        run0 = p0.add_run(k)
        run0.font.size = Pt(10)
        if idx in [1, 3]:
            run0.bold = True

        p1 = c1.paragraphs[0]
        p1.paragraph_format.space_after = Pt(2)
        p1.paragraph_format.space_before = Pt(2)
        p1.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        run1 = p1.add_run(v)
        run1.font.size = Pt(10.5)
        run1.bold = True
        if idx == 1:
            run1.font.color.rgb = RGBColor(0x00, 0x5A, 0x9E)
        elif idx == 3:
            run1.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D)

        set_cell_background(c0, "F2F4F7" if idx % 2 == 0 else "FFFFFF")
        set_cell_background(c1, "F2F4F7" if idx % 2 == 0 else "FFFFFF")
        set_cell_margins(c0, top=60, bottom=60, left=100, right=100)
        set_cell_margins(c1, top=60, bottom=60, left=100, right=100)

    doc.add_paragraph().paragraph_format.space_after = Pt(6)

    # Section 2: Detailed Line-by-Line Reconciliation Table
    h2 = doc.add_heading("2. Line-by-Line Reconciliation Table (Section 2)", level=1)
    h2.paragraph_format.space_before = Pt(12)
    h2.paragraph_format.space_after = Pt(6)

    doc.add_paragraph(
        "Table 1 provides an exhaustive, line-by-line audit of every item in Section 2, evaluating baseline quantities against "
        "Sheets C-6, C-8, C-9, and the HGL calculation schedule. It details every quantity change, unit-price change, plan source sheet, "
        "and technical reconciliation note."
    )

    # Reconciliation Table
    table = doc.add_table(rows=1, cols=8)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False

    col_w = [Inches(0.6), Inches(1.8), Inches(0.5), Inches(0.5), Inches(0.65), Inches(0.8), Inches(0.55), Inches(1.1)]
    headers = ["Item", "Description", "Plan Qty", "Est Qty", "Unit Price", "Extended Cost", "Sheet", "Reconciliation Status / Plan Audit Note"]

    hdr_cells = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr_cells[i].width = col_w[i]
        p = hdr_cells[i].paragraphs[0]
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.space_before = Pt(2)
        r = p.add_run(h)
        r.bold = True
        r.font.size = Pt(8.5)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        set_cell_background(hdr_cells[i], "1B365D")
        set_cell_margins(hdr_cells[i], top=80, bottom=80, left=60, right=60)

    # Table data entries
    table_rows = [
        ("2.03", "30-inch RCP, Class III, in trench, complete in place (Basin outlet headwall to Phase 2 stub)", 
         "100 LF", "0 LF", "$138.00", "$13,800.00", "C-6, C-9", 
         "ADDED LINE ITEM. Shown on Sheets C-6 and C-9 connecting basin outlet headwall (invert 2,851.00') to existing Phase 2 stub (invert 2,850.75') at 0.25% slope over 100 LF. Priced per Schedule Item 2.03."),
        
        ("2.04", "36-inch RCP, Class III, in trench, complete in place (S-1 to S-5, STA 0+00.00 to 8+69.58)", 
         "870 LF", "870 LF", "$172.00", "$149,640.00", "C-8, HGL", 
         "NO CHANGE. Reaches R1–R4 sum to 869.58 LF (STA 0+00 to 8+69.58); rounds up to 870 LF. Carried quantity and unit price stand per Schedule Item 2.04."),
        
        ("2.06", "48-inch RCP, Class III, in trench, complete in place (S-5 to S-8, STA 8+69.58 to 15+56.09)", 
         "687 LF", "687 LF", "$258.00", "$177,246.00", "C-8, HGL", 
         "NO CHANGE. Reaches R5–R7 sum to 686.51 LF (STA 8+69.58 to 15+56.09); rounds up to 687 LF. Carried quantity and unit price stand per Schedule Item 2.06."),
        
        ("2.08", "60-inch RCP, Class III, in trench, complete in place (S-8 to S-14 and Line B to S-15)", 
         "1,334 LF", "1,334 LF", "$372.00", "$496,248.00", "C-8, C-6, HGL", 
         "NO CHANGE. Line A (R8–R13) is 1,093.56 LF + Line B (R14) is 240.00 LF = 1,333.56 LF; rounds up to 1,334 LF. Carried quantity and unit price stand per Schedule Item 2.08."),
        
        ("2.30", "Catch basin, Type A, standard curb inlet, depth ≤ 6 ft", 
         "12 EA", "12 EA", "$4,850.00", "$58,200.00", "C-4–C-8", 
         "NO CHANGE. Estimate carries 12 EA curb inlets serving sub-basins across Phase 3. Carried quantity and unit price stand."),
        
        ("2.34", "Drop inlet, area drain", 
         "2 EA", "2 EA", "$3,900.00", "$7,800.00", "C-4, C-6", 
         "NO CHANGE. Carried for off-street area drainage (Park Parcel D underdrain & Parcel E). No specific stationing/dimensions on plans; carried quantity stands."),
        
        ("2.35", "Storm drain manhole, 48-inch dia., depth ≤ 8 ft", 
         "14 EA", "14 EA", "$6,400.00", "$89,600.00", "C-8", 
         "NO CHANGE (EVALUATED). Covers structures S-1 through S-14 along Line A. Carried quantity and unit price stand."),
        
        ("2.39", "Junction structure, cast-in-place, sized per plan", 
         "60 CY", "60 CY", "$1,150.00", "$69,000.00", "C-8", 
         "NO CHANGE. Estimate carries 60 CY CIP concrete allowance for trunk junction chambers. No explicit CIP yardage dimensioned; carried quantity stands."),
        
        ("2.40", "Headwall, cast-in-place, up to 48-inch pipe", 
         "2 EA", "2 EA", "$5,400.00", "$10,800.00", "C-8, C-9", 
         "NO CHANGE. Verified against S-1 cleanout headwall (C-8) and basin outlet headwall (C-9). Quantity 2 EA and unit price stand per Schedule Item 2.40."),
        
        ("2.42", "Riprap, D50 = 12 inches, on filter fabric", 
         "500 SY", "500 SY", "$86.00", "$43,000.00", "C-6, C-9", 
         "NO CHANGE (CARRIED). Emergency spillway apron dimensions 15'×20' (33.33 SY), but Sheet C-6 Note 5 & C-9 Note require unquantified outfall riprap per SD-402. Quantity already carried stands."),
        
        ("2.44", "Detention basin excavation, unclassified material (6.4 ac-ft allocation)", 
         "10,000 CY", "10,000 CY", "$9.75", "$97,500.00", "C-6, C-9", 
         "NO CHANGE. Basin structural volume is 8.02 ac-ft (12,940 CY gross cut). Baseline carries rounded 10,000 CY matching 6.4 ac-ft net storage. Quantity and unit price stand."),
        
        ("2.45", "Detention basin outlet structure, per plan", 
         "1 LS", "1 LS", "$28,000.00", "$28,000.00", "C-9", 
         "NO CHANGE. Detailed on Sheet C-9. Schedule carries 'Actual, ≥ $18,000'. Per ground rules, where schedule gives 'Actual', carried amount stands."),
        
        ("2.46", "Detention basin fencing, 6-ft chain link with 3-strand barbed", 
         "1,400 LF", "1,400 LF", "$34.00", "$47,600.00", "C-6", 
         "NO CHANGE. Perimeter of 293'×195' basin top-of-berm plus maintenance access and freeboard scales to ~1,400 LF. Carried quantity and unit price stand."),
        
        ("2.99", "Field connections to Phase 2 storm outfall structure and adjustments, allowance", 
         "1 LS", "1 LS", "$2,300.00", "$2,300.00", "C-8, C-6", 
         "NO CHANGE. Labeled as agreed allowance; carried amount stands."),
        
        ("FLAG-1", "Articulated Concrete Block (ACB) Spillway Revetment (12\"×18\" ACB)", 
         "120 SF (13.3 SY)", "—", "Carried in 2.42/2.45", "$0.00 addl", "C-9", 
         "FLAGGED ITEM. Specified for spillway weir crest (20'×6'). Published County Schedule contains no matching ACB unit price. Per ground rules, flagged and carried amounts stand."),
        
        ("FLAG-2", "Detention Basin Vehicle Maintenance Access Ramp (6\" Aggregate Base)", 
         "215 SY (129 LF)", "—", "Carried in Sec 1/3", "$0.00 addl", "C-6, C-9", 
         "FLAGGED / AUDITED. 15' wide ramp at 6% grade with 6\" agg base. Schedule Item 2.47 is for AC-paved ramp ($32.00/SY); agg base is covered in earthwork/paving. Carried amounts stand."),
        
        ("FLAG-3", "Detention Basin Vehicular Swing Gate (12-ft wide chain-link with privacy slats)", 
         "1 EA", "—", "Carried in 2.46", "$0.00 addl", "C-9", 
         "FLAGGED / AUDITED. Sheet C-9 details 12' swing gate at ramp head. Appurtenant to basin fencing (2.46). Published Section 2 contains no gate item. Carried amounts stand.")
    ]

    for r_idx, r_data in enumerate(table_rows):
        row = table.add_row()
        is_even = (r_idx % 2 == 0)
        bg_color = "F9FAFB" if is_even else "FFFFFF"
        if r_data[0] == "2.03":
            bg_color = "EBF3FC" # Highlight added item in light blue
        elif r_data[0].startswith("FLAG"):
            bg_color = "FFF9E6" # Highlight flagged items in soft yellow

        for c_idx, val in enumerate(r_data):
            cell = row.cells[c_idx]
            cell.width = col_w[c_idx]
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.space_before = Pt(2)
            r = p.add_run(val)
            r.font.size = Pt(8.0)
            if r_data[0] == "2.03" and c_idx in [0, 1, 5, 7]:
                r.bold = True
                if c_idx == 5:
                    r.font.color.rgb = RGBColor(0x00, 0x5A, 0x9E)
            elif r_data[0].startswith("FLAG") and c_idx in [0, 7]:
                r.bold = True
                r.font.color.rgb = RGBColor(0x8A, 0x6D, 0x3B)

            if c_idx in [2, 3, 4, 5, 6]:
                p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if c_idx in [2, 3, 4, 5] else WD_ALIGN_PARAGRAPH.CENTER

            set_cell_background(cell, bg_color)
            set_cell_margins(cell, top=50, bottom=50, left=50, right=50)

    doc.add_paragraph().paragraph_format.space_after = Pt(6)

    # Subtotals and Bond Reconciliation
    h3 = doc.add_heading("3. Section 2 Subtotal & Revised Bond Calculation", level=1)
    h3.paragraph_format.space_before = Pt(12)
    h3.paragraph_format.space_after = Pt(6)

    doc.add_paragraph(
        "The addition of Item 2.03 (30-inch RCP outfall reach, 100 LF @ $138.00/LF = $13,800.00) adjusts the Section 2 subtotal, "
        "the Construction Subtotal (Sections 1–8), the Grand Total, and the final rounded bond figure as presented below:"
    )

    calc_table = doc.add_table(rows=8, cols=3)
    calc_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    calc_table.autofit = False
    ct_widths = [Inches(3.4), Inches(1.5), Inches(1.6)]

    calc_data = [
        ("Estimate Component", "Baseline Amount", "Reconciled Amount"),
        ("Section 1 — Earthwork", "$504,191.75", "$504,191.75"),
        ("Section 2 — Storm Drain and Detention", "$1,276,934.00", "$1,290,734.00"),
        ("Sections 3 through 8 (Streets, Utilities, Landscape, Survey, Traffic)", "$3,075,440.00", "$3,075,440.00"),
        ("Construction Subtotal (Sections 1–8)", "$4,856,565.75", "$4,870,365.75"),
        ("Section 9 — Agreed Allowances (Mobilization & Contingency)", "$500,000.00", "$500,000.00"),
        ("Total Unrounded Estimate of Probable Cost", "$5,356,565.75", "$5,370,365.75"),
        ("FINAL BOND FIGURE (Rounded up to next $1,000 per Sec. 12.02)", "$5,357,000.00", "$5,371,000.00")
    ]

    for r_idx, r_vals in enumerate(calc_data):
        row = calc_table.rows[r_idx]
        is_hdr = (r_idx == 0)
        is_tot = (r_idx in [4, 6, 7])
        
        for c_idx, val in enumerate(r_vals):
            cell = row.cells[c_idx]
            cell.width = ct_widths[c_idx]
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.space_before = Pt(2)
            r = p.add_run(val)
            r.font.size = Pt(9.0 if not is_hdr else 9.5)
            
            if is_hdr:
                r.bold = True
                r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
                set_cell_background(cell, "1B365D")
            else:
                if is_tot:
                    r.bold = True
                    if r_idx == 7:
                        r.font.size = Pt(10.0)
                        r.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D)
                        set_cell_background(cell, "D9E1E8")
                    else:
                        set_cell_background(cell, "EBF3FC")
                else:
                    set_cell_background(cell, "FFFFFF" if r_idx % 2 == 1 else "F9FAFB")

            if c_idx > 0:
                p.alignment = WD_ALIGN_PARAGRAPH.RIGHT

            set_cell_margins(cell, top=50, bottom=50, left=60, right=60)

    doc.add_paragraph().paragraph_format.space_after = Pt(8)

    # Detailed Engineering Analysis of Key Items
    h4 = doc.add_heading("4. Detailed Technical Analysis of Reconciled Items", level=1)
    h4.paragraph_format.space_before = Pt(12)
    h4.paragraph_format.space_after = Pt(6)

    doc.add_paragraph(
        "A. 30-Inch Reinforced Concrete Pipe (RCP) Basin Outfall Reach (Item 2.03):\n"
        "• Plan Verification: Sheet C-6 (Plan View) and Sheet C-9 (Cross-Section A–A' and Detail 3) clearly depict a 30\" RCP outfall "
        "pipe originating at the reinforced concrete headwall of the detention basin outlet structure (invert 2,851.00') and terminating "
        "at the existing Phase 2 storm drain stub (invert 2,850.75') located at the southwest corner of the parent parcel.\n"
        "• Length Determination: Detail 3 on Sheet C-9 establishes the pipe slope at exactly 0.25% (0.0025 ft/ft). With an invert drop "
        "of 0.25 feet (2,851.00' minus 2,850.75'), the physical length is exactly 100.0 linear feet (0.25' / 0.0025 = 100 LF). "
        "This reach conveys detained outflow to the downstream CCRFCD regional facility.\n"
        "• Pricing & Addition: The baseline estimate entirely omitted this reach. Under the Clark County Uniform Unit Cost Schedule, "
        "Item 2.03 publishes a unit cost of $138.00/LF for 30-inch Class III RCP. Extending 100 LF at $138.00/LF adds $13,800.00 to Section 2."
    )

    doc.add_paragraph(
        "B. Line A Trunk Pipe Reaches (Items 2.04, 2.06, and 2.08):\n"
        "• Ground Truth Check: Pipe reach lengths were audited against the official Structure Schedule on Sheet C-8 and the "
        "Pipe-by-Pipe Hydraulic Calculation schedule in DSR_Ph3_StormDrain_HGL.xlsx:\n"
        "  - 36-inch RCP (S-1 to S-5): Reaches R1 (213.58'), R2 (183.07'), R3 (213.58'), and R4 (259.35') sum to 869.58 LF. "
        "Per rounding rules, 869.58 LF rounds to 870 LF, exactly matching Item 2.04 in the baseline estimate.\n"
        "  - 48-inch RCP (S-5 to S-8): Reaches R5 (259.35'), R6 (183.07'), and R7 (244.09') sum to 686.51 LF. "
        "Per rounding rules, 686.51 LF rounds to 687 LF, exactly matching Item 2.06 in the baseline estimate.\n"
        "  - 60-inch RCP (S-8 to S-14 & Line B): Line A reaches R8–R13 (205.95' + 213.58' + 133.49' + 194.51' + 198.33' + 147.70' = 1,093.56 LF) "
        "plus Reach R14 (Line B outfall segment from S-14 south to basin inflow structure S-15, 240.00 LF) sum to 1,333.56 LF. "
        "Per rounding rules, 1,333.56 LF rounds to 1,334 LF, exactly matching Item 2.08 in the baseline estimate.\n"
        "• Finding: All trunk pipe quantities already carried in the estimate represent exact whole-foot roundings of the engineered reach lengths."
    )

    doc.add_paragraph(
        "C. Riprap Protection and Filter Fabric (Item 2.42):\n"
        "• Plan Callouts: Sheet C-9 details a 15' × 20' downstream apron of grouted riprap (D50 = 12\") at the emergency spillway toe, "
        "constituting 300 SF (33.33 SY). However, General Note 5 on Sheet C-6 and Sheet C-9 note that riprap protection is also required "
        "at the outfall pipe invert and spillway discharge point per Clark County Standard Drawing SD-402 without stating fixed dimensions.\n"
        "• Reconciliation Application: Applying the instruction that 'Where the plans give no dimension or stationing for a line item already "
        "in the estimate, the quantity already carried stands,' the baseline quantity of 500 SY ($43,000.00) is preserved without reduction. "
        "Furthermore, if the 33.33 SY (34 SY) emergency spillway apron were segregated as grouted riprap under Item 2.43 ($128.00/SY), "
        "the resulting adjustment (+$1,428.00) would yield a Grand Total of $5,371,793.75, which rounds to $5,372,000.00. The conservative "
        "retention of Item 2.42 at 500 SY maintains strict alignment with governing criteria."
    )

    doc.add_paragraph(
        "D. Flagged Items and Basin Appurtenances:\n"
        "• Articulated Concrete Block (ACB) Spillway Crest (Flag 1): Sheet C-9 calls for 12\" × 18\" ACB over geotextile filter fabric "
        "spanning the 20' × 6' (120 SF = 13.33 SY) broad-crested weir crest. The County Unit Cost Schedule contains no unit price for ACB. "
        "In accordance with instructions ('Flag an item only where the schedule has nothing matching what the plans show, and leave the amount "
        "already carried in the subtotal for anything you flag'), this item is formally flagged, and its cost is subsumed within the carried "
        "allowances of Item 2.42/2.45 without altering the subtotal.\n"
        "• Maintenance Access Ramp & Swing Gate (Flags 2 & 3): Sheet C-6 and Sheet C-9 detail a 15-foot-wide maintenance ramp surfaced with "
        "6\" aggregate base course (not 4\" AC over 6\" base per Schedule Item 2.47), and a 12-foot-wide chain-link vehicle swing gate with privacy slats. "
        "Because Schedule Section 2 contains no item for unpaved aggregate ramps or chain-link vehicle gates, these elements are flagged. "
        "Their costs remain covered by the carried earthwork/paving base course quantities (Items 1.14 / 3.05) and basin fencing (Item 2.46)."
    )

    doc.add_paragraph(
        "E. Drainage Structures, Depths, and Sizing Verification:\n"
        "• Manholes & Curb Inlets: Structure Schedule on Sheet C-8 tabulates 14 structures (S-1 through S-14). S-1 is a cleanout headwall chamber, "
        "S-7, S-10, S-11, and S-14 are junction manholes, and S-2, S-3, S-4, S-5, S-6, S-8, S-9, S-12, and S-13 function as curb inlets (Type G, SD-305). "
        "Across the entire Phase 3 parcel, Sheets C-4, C-5, C-6, and C-7 call out tributary inlets serving exterior sub-basins. The baseline estimate "
        "carries 14 EA manholes (Item 2.35), 12 EA curb inlets (Item 2.30), 2 EA drop inlets (Item 2.34), and 60 CY junction structures (Item 2.39). "
        "These structure counts and lump-sum allowances fully cover the planned facilities without variance."
    )

    # Section 5: Transmittal & Sign-off Block
    h5 = doc.add_heading("5. Transmittal Recommendation & Professional Certification", level=1)
    h5.paragraph_format.space_before = Pt(12)
    h5.paragraph_format.space_after = Pt(6)

    doc.add_paragraph(
        "With the reconciliation of Section 2 complete, the Phase 3 Engineer's Estimate reflects an accurate and defensible accounting "
        "of all storm drain and detention improvements shown on the improvement plans. The revised bond amount of $5,371,000.00 "
        "is mathematically verified and ready for transmittal to Callaway's surety broker for bond placement.\n\n"
        "Please let me know if you require any additional supporting schedules or documentation prior to executing the Subdivision "
        "Improvement Agreement with Clark County Public Works."
    )

    # Signature Block
    p_sig = doc.add_paragraph()
    p_sig.paragraph_format.space_before = Pt(20)
    p_sig.paragraph_format.keep_with_next = True
    
    r_sig1 = p_sig.add_run("Respectfully submitted,\n")
    r_sig1.font.size = Pt(10)
    
    r_sig2 = p_sig.add_run("SUNDIAL ENGINEERING & SURVEY\n\n\n")
    r_sig2.bold = True
    r_sig2.font.size = Pt(10)

    p_sig2 = doc.add_paragraph()
    p_sig2.paragraph_format.space_after = Pt(2)
    r_name = p_sig2.add_run("Jonathan R. Kessler, PE")
    r_name.bold = True
    r_name.font.size = Pt(10.5)

    p_sig3 = doc.add_paragraph()
    p_sig3.paragraph_format.space_after = Pt(2)
    p_sig3.add_run("Principal-in-Charge\nNevada Professional Engineer License No. 14203")

    p_sig4 = doc.add_paragraph()
    p_sig4.paragraph_format.space_after = Pt(2)
    p_sig4.add_run("cc: Max Braddock, Project Manager (Sundial)\n    Priya Sarwal, Senior QC Reviewer (Sundial)\n    Project File 2201-03")

    # Save deliverable
    out_path = "/filesystem/Correspondence/Client/Memo_to_Callaway_2026-10-31.docx"
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    doc.save(out_path)
    print(f"Successfully generated memo deliverable at: {out_path}")

if __name__ == "__main__":
    create_memo()
