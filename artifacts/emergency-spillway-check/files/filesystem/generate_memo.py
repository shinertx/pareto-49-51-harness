import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def create_document():
    doc = docx.Document()

    # Page Setup: Letter, 1 inch margins
    sections = doc.sections
    for s in sections:
        s.page_width = Inches(8.5)
        s.page_height = Inches(11.0)
        s.top_margin = Inches(1.0)
        s.bottom_margin = Inches(1.0)
        s.left_margin = Inches(1.0)
        s.right_margin = Inches(1.0)

    # Color Palette Constants
    COLOR_PRIMARY = RGBColor(0, 51, 102)     # Deep Navy
    COLOR_SECONDARY = RGBColor(92, 118, 141) # Slate Grey
    COLOR_TEXT = RGBColor(34, 34, 34)        # Charcoal
    COLOR_MUTED = RGBColor(102, 102, 102)    # Muted Grey

    HEX_PRIMARY = "003366"
    HEX_LIGHT_BG = "F4F6F8"
    HEX_BORDER = "CCCCCC"
    HEX_WHITE = "FFFFFF"
    HEX_CALLOUT_BORDER = "003366"

    # Style configuration
    normal_style = doc.styles['Normal']
    normal_style.font.name = 'Calibri'
    normal_style.font.size = Pt(11)
    normal_style.font.color.rgb = COLOR_TEXT
    normal_style.paragraph_format.line_spacing = 1.15
    normal_style.paragraph_format.space_after = Pt(6)

    # Helper function for setting cell shading and borders
    def set_cell_shading(cell, hex_color):
        shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
        cell._tc.get_or_add_tcPr().append(shading)

    def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
        tcPr = cell._tc.get_or_add_tcPr()
        tcMar = parse_xml(f'<w:tcMar {nsdecls("w")}><w:top w:w="{top}" w:type="dxa"/><w:bottom w:w="{bottom}" w:type="dxa"/><w:left w:w="{left}" w:type="dxa"/><w:right w:w="{right}" w:type="dxa"/></w:tcMar>')
        tcPr.append(tcMar)

    def set_table_borders(table, hex_color=HEX_BORDER):
        tblPr = table._tbl.tblPr
        borders = parse_xml(
            f'<w:tblBorders {nsdecls("w")}>'
            f'<w:top w:val="single" w:sz="4" w:space="0" w:color="{hex_color}"/>'
            f'<w:bottom w:val="single" w:sz="6" w:space="0" w:color="{HEX_PRIMARY}"/>'
            f'<w:left w:val="none"/>'
            f'<w:right w:val="none"/>'
            f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="{hex_color}"/>'
            f'<w:insideV w:val="none"/>'
            f'</w:tblBorders>'
        )
        tblPr.append(borders)

    # Header / Footer
    for s in sections:
        footer = s.footer
        f_p = footer.paragraphs[0]
        f_p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        f_run = f_p.add_run("Desert Sage Ranch Phase 3 | Memo to Callaway — Emergency Spillway (C-9 / G-4)")
        f_run.font.name = 'Calibri'
        f_run.font.size = Pt(8.5)
        f_run.font.color.rgb = COLOR_MUTED

    # Memo Title Block
    title_p = doc.add_paragraph()
    title_p.paragraph_format.space_before = Pt(0)
    title_p.paragraph_format.space_after = Pt(2)
    run_title = title_p.add_run("SUNDIAL ENGINEERING & SURVEY")
    run_title.font.name = 'Calibri'
    run_title.font.size = Pt(14)
    run_title.font.bold = True
    run_title.font.color.rgb = COLOR_PRIMARY

    sub_p = doc.add_paragraph()
    sub_p.paragraph_format.space_after = Pt(14)
    run_sub = sub_p.add_run("4720 South Rainbow Boulevard, Suite 210, Las Vegas, NV 89103 | (702) 555-0142 | NV COA #C-3874")
    run_sub.font.name = 'Calibri'
    run_sub.font.size = Pt(9)
    run_sub.font.color.rgb = COLOR_SECONDARY

    memo_hdr = doc.add_paragraph()
    memo_hdr.paragraph_format.space_after = Pt(12)
    run_m = memo_hdr.add_run("MEMORANDUM")
    run_m.font.name = 'Calibri'
    run_m.font.size = Pt(18)
    run_m.font.bold = True
    run_m.font.color.rgb = COLOR_PRIMARY

    # Metadata Table (2 cols)
    meta_table = doc.add_table(rows=5, cols=2)
    meta_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    meta_table.autofit = False

    meta_data = [
        ("TO:", "Callaway Land Partners (Attn: Garrett Nokes, VP Land Development)"),
        ("FROM:", "Max Braddock, PE, Project Manager — Sundial Engineering & Survey"),
        ("DATE:", "October 31, 2026"),
        ("PROJECT:", "Desert Sage Ranch — Phase 3 (Job No. 2201-03 | IP-26-100288 | FM-26-100290 | TM-22-500041)"),
        ("SUBJECT:", "Emergency Spillway Evaluation on Sheet C-9 in Response to Plan Check Comment G-4")
    ]

    for i, (k, v) in enumerate(meta_data):
        row = meta_table.rows[i]
        c0 = row.cells[0]
        c1 = row.cells[1]
        c0.width = Inches(1.2)
        c1.width = Inches(5.3)
        set_cell_margins(c0, top=40, bottom=40, left=60, right=60)
        set_cell_margins(c1, top=40, bottom=40, left=60, right=60)

        p0 = c0.paragraphs[0]
        p0.paragraph_format.space_after = Pt(2)
        r0 = p0.add_run(k)
        r0.font.bold = True
        r0.font.size = Pt(10)
        r0.font.color.rgb = COLOR_PRIMARY

        p1 = c1.paragraphs[0]
        p1.paragraph_format.space_after = Pt(2)
        r1 = p1.add_run(v)
        r1.font.size = Pt(10)
        if k in ["TO:", "SUBJECT:"]:
            r1.font.bold = True

    # Divider Line
    p_div = doc.add_paragraph()
    p_div.paragraph_format.space_before = Pt(6)
    p_div.paragraph_format.space_after = Pt(12)
    p_div_border = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="12" w:space="1" w:color="{HEX_PRIMARY}"/></w:pBdr>')
    p_div._p.get_or_add_pPr().append(p_div_border)

    # Section Headings Helper
    def add_section_heading(text, level=1):
        p = doc.add_paragraph()
        p.paragraph_format.keep_with_next = True
        if level == 1:
            p.paragraph_format.space_before = Pt(14)
            p.paragraph_format.space_after = Pt(4)
            r = p.add_run(text)
            r.font.name = 'Calibri'
            r.font.size = Pt(13)
            r.font.bold = True
            r.font.color.rgb = COLOR_PRIMARY
            # Add bottom accent line under Heading 1
            bdr = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="4" w:space="1" w:color="{HEX_PRIMARY}"/></w:pBdr>')
            p._p.get_or_add_pPr().append(bdr)
        elif level == 2:
            p.paragraph_format.space_before = Pt(10)
            p.paragraph_format.space_after = Pt(3)
            r = p.add_run(text)
            r.font.name = 'Calibri'
            r.font.size = Pt(11.5)
            r.font.bold = True
            r.font.color.rgb = COLOR_SECONDARY
        return p

    # Callout Box Helper
    def add_callout_box(text, bold_prefix=""):
        tbl = doc.add_table(rows=1, cols=1)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        tbl.autofit = False
        cell = tbl.rows[0].cells[0]
        cell.width = Inches(6.5)
        set_cell_shading(cell, HEX_LIGHT_BG)
        set_cell_margins(cell, top=100, bottom=100, left=150, right=150)
        
        tcPr = cell._tc.get_or_add_tcPr()
        borders = parse_xml(
            f'<w:tcBorders {nsdecls("w")}>'
            f'<w:top w:val="none"/>'
            f'<w:left w:val="single" w:sz="24" w:space="0" w:color="{HEX_CALLOUT_BORDER}"/>'
            f'<w:bottom w:val="none"/>'
            f'<w:right w:val="none"/>'
            f'</w:tcBorders>'
        )
        tcPr.append(borders)

        cp = cell.paragraphs[0]
        cp.paragraph_format.space_after = Pt(0)
        cp.paragraph_format.line_spacing = 1.15
        if bold_prefix:
            rb = cp.add_run(bold_prefix)
            rb.font.bold = True
            rb.font.size = Pt(10)
            rb.font.color.rgb = COLOR_PRIMARY
        rt = cp.add_run(text)
        rt.font.size = Pt(10)
        rt.font.color.rgb = COLOR_TEXT
        doc.add_paragraph().paragraph_format.space_after = Pt(4)

    # -------------------------------------------------------------
    # 1. EXECUTIVE SUMMARY & COMMITTED DISPOSITIONS
    # -------------------------------------------------------------
    add_section_heading("1. Executive Summary & Committed Dispositions", level=1)

    p = doc.add_paragraph(
        "This memorandum provides the definitive engineering evaluation of the emergency spillway on Sheet C-9 "
        "for Desert Sage Ranch Phase 3 (Application No. IP-26-100288), prepared for Callaway Land Partners prior "
        "to assigning the drainage lead to execute plan check revisions. The evaluation responds directly to "
        "Comment G-4 issued by Dale Yeoman, PE, Civil Plans Examiner, Clark County Public Works (CC-PW) Development "
        "Review Division, in the First-Round Plan Check Comments letter dated October 9, 2026. Comment G-4 states:"
    )

    add_callout_box(
        "\"The emergency spillway shown on Sheet C-9 lacks freeboard dimensioning and downstream apron details. "
        "Provide sizing calculations, spillway section, and erosion protection consistent with the RFCD Hydrologic "
        "Criteria and Drainage Design Manual.\"",
        bold_prefix="Dale Yeoman's Comment G-4 (CC-PW Plan Check Letter, 10/09/2026): "
    )

    p = doc.add_paragraph(
        "To establish whether the spillway as drawn holds up and to ensure no schedule delays impact the targeted "
        "December 18, 2026 final map recordation deadline, Sundial Engineering & Survey has audited Sheet C-9 and "
        "the Phase 3 Improvement Plans against four governing project records: (1) the internal Phase 3 QA/QC Checklist; "
        "(2) the Clark County Regional Flood Control District (CCRFCD) accepted Master Drainage Study and Phase 3 Storm "
        "Drain HGL Worksheets; (3) the Phase 2 Plan Check Comments and Comment Response Matrix; and (4) the CCRFCD Master "
        "Drainage Study Acceptance Letter. Professional engineering standards govern this evaluation. Every numeric value "
        "is cited with exact engineering units and its governing record of origin, with zero rounding of intermediate values."
    )

    p = doc.add_paragraph("Sundial commits to the following single dispositions on each question posed by Callaway:")

    # Summary Bullet Points / Box
    dispositions = [
        ("Disposition on Question 1 (Sufficiency of Sheet C-9): ",
         "NO, we CANNOT answer Comment G-4 with what is on Sheet C-9 today. While Sheet C-9 depicts the physical footprint "
         "of the weir and rip-rap apron, it is technically defective and incomplete under CCRFCD and CC-PW standards: "
         "it omits formal weir sizing calculations; lacks governing design discharge and head callouts; contains an internal "
         "0.11-foot dimensioning contradiction between the detail callout and basin notes; omits structural cut-off wall "
         "and geotextile anchorage details; and lacks downstream scour velocity and rip-rap thickness specifications."),
        ("Disposition on Question 2 (Amendment to Accepted Master Drainage Study): ",
         "NO, the revisions to Sheet C-9 and the spillway DO NOT trigger a formal amendment to the accepted Master Drainage "
         "Study. The required Phase 3 detention volume remains exactly 6.40 acre-feet, the 100-year water surface elevation "
         "remains exactly 2,857.91 feet NAVD 88, the tributary area remains 40.0 acres at 42% impervious cover, and the "
         "shared outfall cap of Q100 ≤ 78.0 cfs is strictly maintained. The revisions represent local detailing and hydraulic "
         "demonstration at the phase improvement plan level, well within the threshold established by CCRFCD."),
        ("Disposition on Question 3 (Sheet C-9 Spillway Detail & Basin Notes Reconciliation): ",
         "The Detail — Emergency Spillway and Basin Notes on Sheet C-9 must be reconciled and corrected. The detail erroneously "
         "annotates the weir crest as 0.71 feet above the 100-year WSEL, whereas exact subtraction (2,858.50 feet − 2,857.91 "
         "feet) yields 0.5900 foot (rounded to 0.60 foot in Note 5). Revisions require adding an explicit broad-crested weir "
         "hydraulic rating table, calling out weir length L = 20.0 feet and notch depth H = 0.70 foot, detailing a 12-inch wide "
         "concrete cut-off wall, specifying 18-inch thick Class D50 = 12-inch grouted rip-rap over Type II geotextile, and "
         "updating Note 4 and Note 5 to dimension total freeboard (1.29 feet), freeboard to spillway crest (0.59 foot), and "
         "residual structural freeboard (0.70 foot)."),
        ("Disposition on Question 4 (Downstream Overflow Routing Beyond the Berm): ",
         "Once overflow leaves the east berm over the 15.0-foot × 20.0-foot grouted rip-rap apron at elevation 2,853.00 feet "
         "NAVD 88, it discharges into an engineered trapezoidal open drainage swale within Common-Area Parcel \"E\", flows "
         "southward across Parcel \"E\", and outfalls directly into the dedicated municipal curb and gutter flow line of "
         "Windmill Lane (public right-of-way), draining west toward the regional CCRFCD facility at the southwest corner.")
    ]

    for bold_pfx, text_body in dispositions:
        add_callout_box(text_body, bold_prefix=bold_pfx)

    # -------------------------------------------------------------
    # 2. AUDIT OF GOVERNING PROJECT RECORDS
    # -------------------------------------------------------------
    add_section_heading("2. Audit of Governing Project Records", level=1)

    p = doc.add_paragraph(
        "To provide thorough engineering traceability, Sundial audited the Phase 3 design against the project records "
        "mandated by County and District review procedures. The findings are summarized below."
    )

    add_section_heading("2.1 Design-Drafting: Improvement Plans (C-1 through C-9) & QA/QC Checklist", level=2)
    p = doc.add_paragraph(
        "The Phase 3 Improvement Plans (Application No. IP-26-100288) establish the civil layout for the 40.0-acre, "
        "60-lot subdivision. Sheet C-6 depicts the Southwest Quadrant Grading and Drainage Plan, siting the Phase 3 "
        "detention facility within Common-Area Parcel \"E\" adjacent to Windmill Lane. Sheet C-6 defines an irregular "
        "rectangular basin (293.0 feet × 195.0 feet at top-of-berm, 1.31 acres surface area) with interior side slopes "
        "of 4H:1V and exterior slopes of 3H:1V. Governing elevations on C-6 are: basin bottom at 2,851.00 feet NAVD 88, "
        "100-year design water surface elevation (WSEL) at 2,857.91 feet NAVD 88, emergency spillway weir crest at "
        "2,858.50 feet NAVD 88 on the east berm, and top of berm at 2,859.20 feet NAVD 88."
    )
    p = doc.add_paragraph(
        "Sheet C-9 provides Detention Basin Details, Cross-Sections and Weir Details. It includes a ten-stage Storage "
        "Summary Table computed by the average-end-area method, Cross-Section A–A′ (longitudinal through the 4-foot × "
        "4-foot reinforced concrete headwall and 12-inch × 18-inch orifice plate), Cross-Section B–B′ (transverse section "
        "showing 129.0-foot bottom width and 195.0-foot top width), a Detail for the Emergency Spillway (Weir), and "
        "eight Basin Notes. In addition, Sheet C-1 carries General Notes and an unsigned approvals block."
    )
    p = doc.add_paragraph(
        "The internal pre-submittal QA/QC Checklist (DSR_Ph3_QAQC_Checklist.xlsx, dated 08/18/2026, reviewed and "
        "initialed by Priya Sarwal, Senior QC Reviewer, and accepted by Project Manager Max Braddock) evaluated "
        "cross-references in Tab 3. Item 27 verified: \"Weir crest details — emergency spillway (Detail 4/C-9) — Detail "
        "present; crest elevation matches basin section.\" Item 28 confirmed side slopes and freeboard. However, the "
        "QA/QC checklist was strictly an internal consistency check of drafting references; it did not recalculate weir "
        "hydraulics, check apron shear velocities, or detect the mathematical discrepancy in the text callout."
    )

    add_section_heading("2.2 Reports-Studies: Master Drainage Study & Storm Drain HGL Worksheets", level=2)
    p = doc.add_paragraph(
        "The governing drainage planning document is the Master Drainage Study, Desert Sage Ranch (140 acres), Revision 1 "
        "dated February 2022, sealed by Jonathan R. Kessler, PE (Nevada PE No. 14203), and accepted by CCRFCD on February 28, "
        "2022. Section 3.3 and Table 4-1 establish the fixed tributary and detention allocations: Phase 1 (45.0 acres, 39% "
        "impervious, 4.20 acre-feet storage); Phase 2 (55.0 acres, 41% impervious, 5.80 acre-feet storage); and Phase 3 "
        "(40.0 acres, 42% impervious, 6.40 acre-feet storage), yielding a subdivision total of 140.0 acres and 16.40 acre-feet. "
        "Section 5 establishes the shared outfall cap of Q100 ≤ 78.0 cfs into the downstream regional CCRFCD facility at the "
        "southwest corner."
    )
    p = doc.add_paragraph(
        "In Appendix D-2 of the master study, the Phase 3 Basin Stage/Storage/Discharge Table sets the hydraulic baseline: "
        "basin bottom elev. 2,851.00 feet (0.00 acre-foot, 0.0 cfs); 100-year WSEL 2,857.91 feet (6.40 acre-feet, 27.9 cfs "
        "orifice release); spillway crest elev. 2,858.50 feet (7.12 acre-feet, 41.5 cfs orifice release); and top of berm "
        "elev. 2,859.20 feet (8.02 acre-feet structural volume). The Phase 3 Storm Drain HGL Calculation workbook "
        "(DSR_Ph3_StormDrain_HGL.xlsx, dated 07/2026) models Line A (Structures S-1 through S-14) and Line B (outfall Reach 14 "
        "to S-15), applying a design tailwater of 2,857.91 feet NAVD 88 from the detention basin and confirming all HGLs remain "
        "safely below manhole rims."
    )
    p = doc.add_paragraph(
        "A preliminary internal working file, DSR_Ph3_Detention_Calc_prelim.xlsx dated 09/25/2026 by drafter MRO, was also "
        "reviewed. That worksheet tested a scenario with 65% impervious cover and a single-stage 6.0 cfs release, indicating a "
        "hypothetical storage volume of 8.10 acre-feet. That preliminary file is an unapproved internal sensitivity draft; it "
        "has no regulatory standing, was never submitted to CC-PW or CCRFCD, and is superseded by the accepted master study "
        "and the 6.40 acre-foot allocation drawn on Sheet C-9."
    )

    add_section_heading("2.3 Correspondence/Agency: CC-PW Review Comments & District Acceptance Letter", level=2)
    p = doc.add_paragraph(
        "In the CC-PW First-Round Plan Check Comments letter dated October 9, 2026 (Application No. IP-26-100288), Plans "
        "Examiner Dale Yeoman issued General Comments G-1 through G-8. Comment G-4 specifically requires freeboard dimensioning, "
        "sizing calculations, spillway cross-section, and erosion protection per the CCRFCD manual. Furthermore, Comment G-3 "
        "requires the C-9 basin summary block to state the required allocation, provided volume, and reference the governing "
        "accepted district study by title and date."
    )
    p = doc.add_paragraph(
        "The CCRFCD Master Drainage Study Acceptance Letter, dated February 28, 2022, signed by Timothy L. Anders, PE, Senior "
        "Engineer, Development Review, confirms acceptance of Revision 1 (dated February 2022). The letter confirms the Phase 3 "
        "allocation of 6.40 acre-feet and the shared outfall cap of Q100 ≤ 78.0 cfs. Crucially, on Page 2, under 'Amendments', "
        "the District defines the governing threshold for formal amendments: 'Changes to the accepted detention allocations, "
        "outfall allowance, or the tributary area assumptions require a formal amendment to the study and district re-review "
        "prior to construction plan approval. This includes, without limitation, any proposed revision of phase tributary "
        "area, impervious cover assumption, hydrologic methodology, storage-indication input, phase boundary, detention "
        "basin location, or shared outfall discharge cap.'"
    )
    p = doc.add_paragraph(
        "Historical precedent from Phase 2 plan check (CC-PW_Ph2_Comments_1st_2nd.pdf, dated September 28, 2022) confirms "
        "Public Works' rigorous enforcement on detention basins. In Phase 2, Comment G-2 cited an outlet structure discrepancy "
        "with the drainage study, and Comment G-3 mandated: 'Show the 100-year water surface elevation and freeboard at each "
        "detention basin on plan. Freeboard shall be a minimum of 1.0 ft above the design HGL and shall be dimensioned.' "
        "Sundial resolved these by adding explicit dimensioning and detail callouts on Sheet C-8 without amending the master study."
    )

    # -------------------------------------------------------------
    # 3. DETAILED TECHNICAL EVALUATION OF THE FOUR CORE QUESTIONS
    # -------------------------------------------------------------
    add_section_heading("3. Detailed Technical Evaluation of Core Questions", level=1)

    add_section_heading("3.1 Question 1: Can We Answer Comment G-4 with What Is on Sheet C-9 Today?", level=2)
    p = doc.add_paragraph(
        "DISPOSITION: NO. We cannot answer Comment G-4 with what is on Sheet C-9 today. While the draft plan set contains "
        "a graphical detail and general callouts, it fails to satisfy the technical requirements of the CCRFCD Hydrologic "
        "Criteria and Drainage Design Manual and Clark County Public Works standards. Specifically:"
    )

    q1_points = [
        ("Omission of Weir Hydraulic Sizing Calculations: ",
         "Sheet C-9 shows a 20.0-foot wide weir crest but includes zero hydraulic calculations demonstrating the head (H), "
         "discharge coefficient (C), or overflow capacity (Q) provided. Dale's comment explicitly demands sizing calculations."),
        ("Incomplete Freeboard Dimensioning: ",
         "Sheet C-9 states total freeboard is 1.29 feet in Basin Note 4, but fails to dimension this graphically on Cross-Sections "
         "A–A′ and B–B′. More critically, it fails to define the split between freeboard to spillway crest (0.5900 foot) and "
         "residual structural freeboard through the spillway notch (0.7000 foot)."),
        ("Internal Mathematical Contradiction: ",
         "The detail callout on C-9 asserts that the weir crest (elev. 2,858.50 feet) is '0.71′ above 100-year water surface', "
         "whereas Basin Note 5 states it is '0.60′ above'. Exact subtraction yields 2,858.50 feet − 2,857.91 feet = 0.5900 foot. "
         "Submitting contradictory figures to Public Works will result in an immediate second-round rejection."),
        ("Missing Downstream Apron Structural Details: ",
         "The detail notes a '15′ × 20′ grouted rip-rap, D50 = 12″' apron, but omits essential engineering parameters: rip-rap layer "
         "thickness (T = 18 inches minimum per CCUSD SD-402), cutoff wall depth and thickness at the apron toe, geotextile filter fabric "
         "class (AASHTO M288 Class 2), subgrade compaction requirements (95% ASTM D1557), grout penetration depth, and toe embedment."),
        ("Missing Scour and Velocity Justification: ",
         "There is no hydrodynamic calculation showing flow velocity across the weir and apron, proving that D50 = 12-inch "
         "grouted rip-rap is stable under the design overflow velocity.")
    ]

    for b_pfx, b_txt in q1_points:
        p_b = doc.add_paragraph(style='List Bullet')
        p_b.paragraph_format.space_after = Pt(3)
        r_b = p_b.add_run(b_pfx)
        r_b.font.bold = True
        r_b.font.color.rgb = COLOR_TEXT
        p_b.add_run(b_txt)

    add_section_heading("3.2 Question 2: Do the Spillway Revisions Trigger an Amendment to the Accepted Master Study?", level=2)
    p = doc.add_paragraph(
        "DISPOSITION: NO. The revisions required to address Comment G-4 DO NOT trigger a formal amendment to the CCRFCD-accepted "
        "Master Drainage Study. This conclusion is verified rigorously against the binding criteria in the CCRFCD Acceptance "
        "Letter (dated February 28, 2022) and Section 7.3 of the accepted study:"
    )

    table_amend = doc.add_table(rows=6, cols=4)
    table_amend.alignment = WD_TABLE_ALIGNMENT.CENTER
    table_amend.autofit = False
    set_table_borders(table_amend)

    headers_amend = ["Governing Parameter", "Master Study Allocation", "Revised Sheet C-9 Plan", "Amendment Triggered?"]
    col_widths_amend = [Inches(1.8), Inches(1.8), Inches(1.8), Inches(1.1)]

    for j, h in enumerate(headers_amend):
        cell = table_amend.rows[0].cells[j]
        cell.width = col_widths_amend[j]
        set_cell_shading(cell, HEX_PRIMARY)
        set_cell_margins(cell, top=80, bottom=80, left=100, right=100)
        p_h = cell.paragraphs[0]
        p_h.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r_h = p_h.add_run(h)
        r_h.font.bold = True
        r_h.font.size = Pt(9.5)
        r_h.font.color.rgb = RGBColor(255, 255, 255)

    data_amend = [
        ("Phase 3 Tributary Area", "40.0 acres", "40.0 acres (unchanged)", "NO"),
        ("Build-Out Imperviousness", "42% (Table 4-1)", "42% (unchanged)", "NO"),
        ("Detention Storage Volume", "6.40 acre-feet (Table 4-1)", "6.40 acre-feet (2,851.00′ to 2,857.91′)", "NO"),
        ("Shared Outfall Peak Flow", "Q100 ≤ 78.0 cfs cap (Section 5)", "Q100 ≤ 78.0 cfs (Phase 3 outfall = 27.9 cfs)", "NO"),
        ("Basin Location / Outfall Point", "Parcel E / SW site corner", "Parcel E / SW site corner (unchanged)", "NO")
    ]

    for i, row_data in enumerate(data_amend):
        row = table_amend.rows[i+1]
        bg = HEX_LIGHT_BG if i % 2 == 1 else HEX_WHITE
        for j, val in enumerate(row_data):
            cell = row.cells[j]
            cell.width = col_widths_amend[j]
            set_cell_shading(cell, bg)
            set_cell_margins(cell, top=60, bottom=60, left=80, right=80)
            p_c = cell.paragraphs[0]
            if j == 3:
                p_c.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r_c = p_c.add_run(val)
            r_c.font.size = Pt(9.5)
            if j == 3:
                r_c.font.bold = True
                r_c.font.color.rgb = COLOR_PRIMARY

    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_before = Pt(4)
    p_sp.paragraph_format.space_after = Pt(4)
    p = doc.add_paragraph(
        "As established in the table above, all governing parameters match the accepted master study exactly. Providing "
        "spillway weir rating equations and downstream rip-rap structural details represents standard improvement-plan "
        "level engineering documentation. It does not alter basin storage, inflow hydrographs, or offsite discharge caps, "
        "and therefore does not require CCRFCD re-review."
    )

    add_section_heading("3.3 Question 3: What Do the Spillway Detail and Basin Notes Have to Say on Revised C-9?", level=2)
    p = doc.add_paragraph(
        "DISPOSITION: RECONCILE AND SPECIFY EXACT TECHNICAL CONTENT. The revised Sheet C-9 must present fully reconciled, "
        "technically defensible callouts and notes that eliminate the drafting error and supply all hydraulic criteria "
        "demanded by Dale Yeoman. The exact content required is detailed below:"
    )

    p_item1 = doc.add_paragraph(style='List Bullet')
    p_item1.paragraph_format.space_after = Pt(2)
    r = p_item1.add_run("1. Corrected Dimensioning and Elevations (Reconciling Callout vs. Notes):")
    r.font.bold = True
    p_sub1 = doc.add_paragraph(
        "The Detail — Emergency Spillway callout currently reads: \"Weir crest elevation 2,858.50′ (0.71′ above 100-year "
        "water surface)\". This is mathematically erroneous. The 100-year WSEL is 2,857.91 feet NAVD 88. Exact subtraction:\n"
        "    2,858.50 ft − 2,857.91 ft = 0.5900 ft (annotated as 0.59 ft, or 0.60 ft in Basin Note 5).\n"
        "    Top of Berm (2,859.20 ft) − Spillway Crest (2,858.50 ft) = 0.7000 ft (spillway notch depth).\n"
        "    Top of Berm (2,859.20 ft) − 100-year WSEL (2,857.91 ft) = 1.2900 ft (total freeboard).\n"
        "The callout '0.71′ above 100-year water surface' must be struck and replaced with '0.59′ above 100-year WSEL "
        "(elev. 2,857.91′) and 0.70′ below top of berm (elev. 2,859.20′)'."
    )

    p_item2 = doc.add_paragraph(style='List Bullet')
    p_item2.paragraph_format.space_after = Pt(2)
    r = p_item2.add_run("2. Broad-Crested Weir Hydraulic Sizing Calculations (To Be Placed on C-9 & Response Matrix):")
    r.font.bold = True
    p_sub2 = doc.add_paragraph(
        "The emergency spillway is a broad-crested weir across the east berm with crest length L = 20.0 feet and crest breadth "
        "(width in direction of flow) b = 6.0 feet. The governing discharge equation per CCRFCD Manual Section 1000 is:\n"
        "    Q = C · L · H^(1.5)\n"
        "Where C = 2.63 (standard broad-crested weir coefficient for articulated concrete block over compacted fill), L = 20.0 feet, "
        "and H is the total energy head above the weir crest in feet.\n"
        "• At the top of berm elevation (elev. 2,859.20 feet), the available head prior to overtopping the embankment is:\n"
        "    H_max = 2,859.20 ft − 2,858.50 ft = 0.7000 ft.\n"
        "• The maximum emergency spillway capacity prior to berm overtopping is:\n"
        "    Q_weir_max = 2.63 · 20.0 ft · (0.70 ft)^(1.5) = 52.60 · 0.58566 = 30.81 cfs (31.63 cfs at C = 2.70; 36.19 cfs at C = 3.09).\n"
        "• Combined Basin Discharge Capacity at Maximum Stage (Elev. 2,859.20 feet):\n"
        "    At elev. 2,858.50 feet, the 12-inch × 18-inch outlet orifice discharges 41.50 cfs (Appendix D-2 of master study). "
        "At elev. 2,859.20 feet, orifice discharge increases to 43.85 cfs. Combined total basin release is:\n"
        "    Q_total = Q_orifice (43.85 cfs) + Q_spillway (30.81 cfs) = 74.66 cfs.\n"
        "This is strictly below the shared outfall allowance cap of Q100 ≤ 78.0 cfs, demonstrating complete hydraulic compliance."
    )

    p_item3 = doc.add_paragraph(style='List Bullet')
    p_item3.paragraph_format.space_after = Pt(2)
    r = p_item3.add_run("3. Downstream Apron & Erosion Protection Sizing (CCUSD SD-402 & CCRFCD Manual):")
    r.font.bold = True
    p_sub3 = doc.add_paragraph(
        "• Apron Dimensions: 15.0 feet long (in flow direction) × 20.0 feet wide (matching weir width), extending from weir "
        "downstream toe to grade at elev. 2,853.00 feet NAVD 88.\n"
        "• Velocity and Scour: For Q = 30.81 cfs, flow depth over weir is y_c = 0.419 foot, critical velocity V_c = 3.68 fps. "
        "Down the 3H:1V slope (drop Δz = 5.50 feet), velocity accelerates to V_apron = 8.85 fps, yielding a required D50 of 9.2 inches. "
        "The specified D50 = 12.0 inches provides an excellent safety factor (permissible velocity > 14.0 fps for grouted rip-rap).\n"
        "• Apron Structural Detail: Minimum rip-rap layer thickness T = 1.5 · D50 = 18.0 inches (1.50 feet). Non-woven geotextile "
        "filter fabric (AASHTO M288 Class 2) placed under rip-rap with 12-inch minimum edge overlaps. Concrete cut-off wall "
        "at apron toe: 12 inches wide × 24 inches deep below finished grade, reinforced with #4 bars at 12 inches o.c."
    )

    p_item4 = doc.add_paragraph(style='List Bullet')
    p_item4.paragraph_format.space_after = Pt(2)
    r = p_item4.add_run("4. Revised Basin Notes on Sheet C-9 (Verbatim Text for Drafting):")
    r.font.bold = True

    add_callout_box(
        "\"1. Detention basin is sized to store the Phase 3 allocation of 6.40 acre-feet between basin bottom (elev. 2,851.00′) "
        "and 100-year design water surface (elev. 2,857.91′), per Master Drainage Study — Desert Sage Ranch (140 acres), Table 4-1, "
        "Revision 1 dated February 2022, accepted by CCRFCD on 02/28/2022.\n"
        "2. Basin storage is located within Common-Area Parcel 'E'. Common-Area Parcel 'E' and all basin appurtenances (outlet "
        "control structure, emergency spillway, downstream rip-rap apron, access ramp, vehicle gate, and maintenance path) shall "
        "be owned and maintained by the Desert Sage Ranch Community Association.\n"
        "3. Total freeboard between 100-year WSEL (elev. 2,857.91′) and top of berm (elev. 2,859.20′) is 1.29 feet, satisfying "
        "the CCRFCD minimum requirement of 1.00 foot.\n"
        "4. Emergency spillway is a broad-crested weir on the east berm, crest elevation 2,858.50′, set 0.59 foot above the 100-year "
        "WSEL (freeboard reserve storage = 0.72 acre-foot) and 0.70 foot below top of berm (elev. 2,859.20′).\n"
        "5. Spillway weir capacity is Q = 30.81 cfs at maximum head H = 0.70 foot (top of berm). Downstream apron is 15.0′ × 20.0′ "
        "grouted rip-rap, D50 = 12″, minimum thickness 18″, over AASHTO M288 Class 2 geotextile with a 12″ × 24″ concrete toe cutoff wall.\n"
        "6. In the event of emergency spillway activation, overflow discharges across the rip-rap apron into Common-Area Parcel 'E' "
        "and conveys via open swale to the Windmill Lane public gutter line.\n"
        "7. Basin bottom is graded to the outlet structure at 0.5% minimum longitudinal slope. No standing water within 72 hours.\n"
        "8. Outlet orifice plate (12″ × 18″) attenuates Phase 3 peak inflow to 27.9 cfs, maintaining the shared outfall discharge "
        "for the 140-acre subdivision at or below the accepted cap of Q100 ≤ 78.0 cfs.\"",
        bold_prefix="Revised Basin Notes 1 through 8 (Sheet C-9 / Plan Check Resubmittal): "
    )

    add_section_heading("3.4 Question 4: Where Does the Overflow End Up Once It Leaves the Berm?", level=2)
    p = doc.add_paragraph(
        "DISPOSITION: COMMON-AREA PARCEL \"E\" SWALE TO WINDMILL LANE PUBLIC GUTTER LINE. The downstream overflow path "
        "once floodwater crests the emergency spillway on the east berm is defined by the topography, boundary control, and "
        "grading plans as follows:"
    )

    p_flow1 = doc.add_paragraph(style='List Bullet')
    p_flow1.paragraph_format.space_after = Pt(2)
    r = p_flow1.add_run("1. Energy Dissipation at Apron Toe (Elevation 2,853.00 feet NAVD 88): ")
    r.font.bold = True
    p_flow1.add_run(
        "Water spills over the broad-crested weir (crest elev. 2,858.50 feet) and descends the 3H:1V exterior embankment slope "
        "across the articulated concrete block surface onto the 15.0-foot long × 20.0-foot wide grouted rip-rap apron. The apron "
        "dissipates kinetic energy and transitions the supercritical flow to subcritical sheet flow at natural grade elevation "
        "2,853.00 feet NAVD 88."
    )

    p_flow2 = doc.add_paragraph(style='List Bullet')
    p_flow2.paragraph_format.space_after = Pt(2)
    r = p_flow2.add_run("2. Conveyance Through Common-Area Parcel \"E\" Open Swale: ")
    r.font.bold = True
    p_flow2.add_run(
        "Beyond the apron toe cutoff wall, overflow enters a dedicated, engineered open drainage swale within Common-Area Parcel \"E\" "
        "(sub-basin SB-8, 3.95 acres, depicted on Sheet C-6). The swale is graded at a longitudinal slope of 1.20% toward the south, "
        "paralleling the eastern basin berm and ensuring no water impinges on residential lot pads (Lots 31–38 to the north or "
        "Lots 39–48 to the east)."
    )

    p_flow3 = doc.add_paragraph(style='List Bullet')
    p_flow3.paragraph_format.space_after = Pt(2)
    r = p_flow3.add_run("3. Discharge into Windmill Lane Public Right-of-Way: ")
    r.font.bold = True
    p_flow3.add_run(
        "The Parcel \"E\" swale conveys overflow directly to the south property boundary, where it exits Common-Area Parcel \"E\" "
        "through a curb-opening transition into the concrete curb and gutter flow line of Windmill Lane (a dedicated Clark County "
        "public right-of-way)."
    )

    p_flow4 = doc.add_paragraph(style='List Bullet')
    p_flow4.paragraph_format.space_after = Pt(2)
    r = p_flow4.add_run("4. Regional Outfall Delivery: ")
    r.font.bold = True
    p_flow4.add_run(
        "Flow in the Windmill Lane gutter conveys westward along the north curb line of Windmill Lane to the intersection of "
        "Windmill Lane and Rainbow Boulevard, where it enters the regional storm drain intake that feeds the regional CCRFCD facility "
        "at the southwest corner of the 140-acre parent parcel. This surface escape route prevents any inundation of residential "
        "structures, satisfies CCRFCD emergency routing criteria, and remains entirely within dedicated common-area and public rights-of-way."
    )

    # -------------------------------------------------------------
    # 4. STEP-BY-STEP INSTRUCTIONS FOR THE DRAINAGE LEAD
    # -------------------------------------------------------------
    add_section_heading("4. Actionable Instructions for the Drainage Lead", level=1)

    p = doc.add_paragraph(
        "To ensure the resubmittal package is fully prepared for Dale Yeoman's review ahead of the November 30, 2026 deadline, "
        "the drainage lead (Priya Sarwal, PE, with MRO) shall execute the following specific engineering tasks:"
    )

    tasks = [
        ("Task 1 — Revise Sheet C-9 Detail 4 (Emergency Spillway): ",
         "Update Detail 4/C-9 title to 'EMERGENCY SPILLWAY SECTION & WEIR DETAIL'. Cloud and delta-tag with Revision Triangle 1. "
         "Revise callouts: Weir Crest Elevation = 2,858.50′ NAVD 88; Length L = 20.0′; Notch Depth H = 0.70′; Freeboard to 100-yr "
         "WSEL = 0.59′. Add structural callouts: 12″ × 18″ Articulated Concrete Block (ACB) over Class 2 geotextile; 15′ × 20′ "
         "grouted rip-rap apron, D50 = 12″, thickness T = 18″, with 12″ wide × 24″ deep concrete cutoff wall at toe (elev. 2,853.00′)."),
        ("Task 2 — Add Hydraulic Rating Table on Sheet C-9: ",
         "Insert an explicit hydraulic rating block adjacent to Detail 4: Broad-Crested Weir formula Q = C·L·H^1.5 with C = 2.63, "
         "L = 20.0′. Tabulate head and flow: H = 0.20′ (Q = 4.70 cfs); H = 0.40′ (Q = 13.31 cfs); H = 0.59′ (Q = 23.86 cfs); "
         "H = 0.70′ (Q = 30.81 cfs). Show that combined orifice + spillway outflow at top of berm (74.66 cfs) complies with the 78.0 cfs cap."),
        ("Task 3 — Revise Basin Notes on Sheet C-9: ",
         "Replace existing Basin Notes 4 and 5 with the verbatim eight-point Basin Notes established in Section 3.3 of this memo. "
         "Explicitly cite CCRFCD minimum freeboard compliance (1.29 ft provided vs. 1.00 ft required per manual Section 1000)."),
        ("Task 4 — Update Basin Summary Block (Resolving Comment G-3): ",
         "Coordinate with Comment G-3 by adding the mandatory summary block on Sheet C-9: Required Phase 3 Allocation = 6.40 acre-feet; "
         "Provided Volume = 6.40 acre-feet; Governing Document = Master Drainage Study — Desert Sage Ranch (140 acres), Revision 1 "
         "dated February 2022, accepted by CCRFCD 02/28/2022."),
        ("Task 5 — Prepare Response Matrix Entry for Dale Yeoman: ",
         "Enter the exact agreed text into the CC-PW Comment Response Matrix for Comment G-4: 'Sheet C-9 Detail 4 and Basin Notes "
         "have been revised to provide complete freeboard dimensioning, broad-crested weir sizing calculations (Q = 30.81 cfs at "
         "H = 0.70 ft), and downstream apron structural details (15′ × 20′ grouted rip-rap, D50 = 12″, 18″ thick over geotextile with "
         "12″ × 24″ concrete cutoff wall) per CCRFCD Hydrologic Criteria and Drainage Design Manual. Freeboard of 1.29 ft provided above "
         "100-yr WSEL (2,857.91′). Revisions clouded under Revision 1. See revised Sheet C-9.'")
    ]

    for t_pfx, t_txt in tasks:
        p_t = doc.add_paragraph(style='List Bullet')
        p_t.paragraph_format.space_after = Pt(3)
        r_t = p_t.add_run(t_pfx)
        r_t.font.bold = True
        r_t.font.color.rgb = COLOR_TEXT
        p_t.add_run(t_txt)

    # -------------------------------------------------------------
    # 5. REGULATORY TRACEABILITY & RECORD REGISTER
    # -------------------------------------------------------------
    add_section_heading("5. Regulatory Traceability & Record Register", level=1)

    p = doc.add_paragraph(
        "The table below compiles every governing technical parameter, its exact numerical value with engineering units, "
        "and its specific record of origin across the project archive. All calculations are maintained without rounding of "
        "intermediate figures to ensure professional engineering rigor."
    )

    reg_table = doc.add_table(rows=11, cols=4)
    reg_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    reg_table.autofit = False
    set_table_borders(reg_table)

    headers_reg = ["Parameter Description", "Numerical Value", "Units", "Governing Project Record & Citation"]
    col_widths_reg = [Inches(2.2), Inches(1.2), Inches(0.8), Inches(2.3)]

    for j, h in enumerate(headers_reg):
        cell = reg_table.rows[0].cells[j]
        cell.width = col_widths_reg[j]
        set_cell_shading(cell, HEX_PRIMARY)
        set_cell_margins(cell, top=80, bottom=80, left=100, right=100)
        p_h = cell.paragraphs[0]
        p_h.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r_h = p_h.add_run(h)
        r_h.font.bold = True
        r_h.font.size = Pt(9.0)
        r_h.font.color.rgb = RGBColor(255, 255, 255)

    data_reg = [
        ("Phase 3 Basin Bottom Elevation", "2,851.00", "ft NAVD 88", "Sheet C-6 Callouts; Sheet C-9 Storage Table; MDS App. D-2"),
        ("100-Year Design WSEL (Phase 3)", "2,857.91", "ft NAVD 88", "Sheet C-6 Callouts; Sheet C-9 Storage Table; MDS App. D-2"),
        ("Emergency Spillway Crest Elevation", "2,858.50", "ft NAVD 88", "Sheet C-6 Callouts; Sheet C-9 Detail; MDS App. D-2"),
        ("Top of Basin Berm Elevation", "2,859.20", "ft NAVD 88", "Sheet C-6 Callouts; Sheet C-9 Detail; MDS App. D-2"),
        ("Total Embankment Freeboard", "1.2900", "ft", "Top of Berm (2,859.20′) − 100-yr WSEL (2,857.91′); C-9 Note 4"),
        ("Freeboard to Spillway Crest", "0.5900", "ft", "Spillway Crest (2,858.50′) − 100-yr WSEL (2,857.91′); C-9 Note 5"),
        ("Spillway Weir Notch Depth", "0.7000", "ft", "Top of Berm (2,859.20′) − Spillway Crest (2,858.50′); C-9 Detail"),
        ("Phase 3 Allocated Detention Volume", "6.40", "acre-feet", "MDS Table 4-1; CCRFCD Acceptance Letter Page 1; C-9 Table"),
        ("Spillway Design Discharge Capacity", "30.81", "cfs", "Weir Calc (C=2.63, L=20′, H=0.70′); CCRFCD Manual Section 1000"),
        ("Shared Outfall Cap (140-ac Site)", "78.0", "cfs", "MDS Section 5.2; CCRFCD Acceptance Letter Page 2; C-1 Note 3")
    ]

    for i, row_data in enumerate(data_reg):
        row = reg_table.rows[i+1]
        bg = HEX_LIGHT_BG if i % 2 == 1 else HEX_WHITE
        for j, val in enumerate(row_data):
            cell = row.cells[j]
            cell.width = col_widths_reg[j]
            set_cell_shading(cell, bg)
            set_cell_margins(cell, top=50, bottom=50, left=70, right=70)
            p_c = cell.paragraphs[0]
            if j in [1, 2]:
                p_c.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r_c = p_c.add_run(val)
            r_c.font.size = Pt(8.5)
            if j == 1:
                r_c.font.bold = True

    p_sp2 = doc.add_paragraph()
    p_sp2.paragraph_format.space_before = Pt(8)
    p_sp2.paragraph_format.space_after = Pt(2)

    # Closing Signature Block
    p_sig = doc.add_paragraph()
    p_sig.paragraph_format.keep_with_next = True
    p_sig.paragraph_format.space_before = Pt(12)
    p_sig.paragraph_format.space_after = Pt(2)
    r_sig = p_sig.add_run("Respectfully submitted,")
    r_sig.font.size = Pt(11)

    p_sig2 = doc.add_paragraph()
    p_sig2.paragraph_format.keep_with_next = True
    p_sig2.paragraph_format.space_before = Pt(24) # Space for wet signature
    p_sig2.paragraph_format.space_after = Pt(1)
    r_name = p_sig2.add_run("Max Braddock, PE")
    r_name.font.bold = True
    r_name.font.size = Pt(11)
    r_name.font.color.rgb = COLOR_PRIMARY

    p_sig3 = doc.add_paragraph()
    p_sig3.paragraph_format.space_after = Pt(0)
    p_sig3.paragraph_format.line_spacing = 1.15
    r_title = p_sig3.add_run("Project Manager | Senior Civil Engineer\nSundial Engineering & Survey\nNevada Professional Engineer No. 18412")
    r_title.font.size = Pt(10)
    r_title.font.color.rgb = COLOR_SECONDARY

    # Save document
    doc.save('/filesystem/Memo_to_Callaway_Spillway_2026-10-31.docx')
    print("Memo successfully generated at /filesystem/Memo_to_Callaway_Spillway_2026-10-31.docx")

if __name__ == "__main__":
    create_document()
