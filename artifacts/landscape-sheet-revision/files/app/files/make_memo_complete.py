import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
import subprocess
import os

def build_full_memo():
    doc = docx.Document()

    # Page setup
    for section in doc.sections:
        section.page_width = Inches(8.5)
        section.page_height = Inches(11.0)
        section.top_margin = Inches(0.75)
        section.bottom_margin = Inches(0.75)
        section.left_margin = Inches(0.8)
        section.right_margin = Inches(0.8)

    styles = doc.styles
    normal_style = styles['Normal']
    normal_font = normal_style.font
    normal_font.name = 'Calibri'
    normal_font.size = Pt(10)
    normal_font.color.rgb = RGBColor(0x2D, 0x37, 0x48) # Charcoal
    normal_style.paragraph_format.line_spacing = 1.12
    normal_style.paragraph_format.space_after = Pt(3)

    # XML Helper Functions
    def set_cell_background(cell, fill_hex):
        shading_elm = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
        cell._tc.get_or_add_tcPr().append(shading_elm)

    def set_cell_margins(cell, top=80, bottom=80, left=120, right=120):
        tcPr = cell._tc.get_or_add_tcPr()
        tcMar = OxmlElement('w:tcMar')
        for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
            node = OxmlElement(f'w:{m}')
            node.set(qn('w:w'), str(val))
            node.set(qn('w:type'), 'dxa')
            tcMar.append(node)
        tcPr.append(tcMar)

    def set_table_borders(table, color="D2D6DC", sz="4", val="single"):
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

    def format_row(row, is_header=False, bg_color=None, font_size=8.5, bold=False, text_color="2D3748"):
        for cell in row.cells:
            if bg_color:
                set_cell_background(cell, bg_color)
            set_cell_margins(cell, top=60, bottom=60, left=90, right=90)
            for p in cell.paragraphs:
                p.paragraph_format.space_before = Pt(1)
                p.paragraph_format.space_after = Pt(1)
                p.paragraph_format.line_spacing = 1.05
                for r in p.runs:
                    r.font.name = 'Calibri'
                    r.font.size = Pt(font_size)
                    r.font.bold = bold
                    r.font.color.rgb = RGBColor.from_string(text_color)

    def add_heading_1(text):
        h = doc.add_paragraph()
        h.paragraph_format.space_before = Pt(11)
        h.paragraph_format.space_after = Pt(2)
        h.paragraph_format.keep_with_next = True
        r = h.add_run(text)
        r.font.name = 'Calibri'
        r.font.size = Pt(12)
        r.font.bold = True
        r.font.color.rgb = RGBColor(0x1A, 0x36, 0x5D)
        pBdr = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="8" w:space="2" w:color="2B6CB0"/></w:pBdr>')
        h._p.get_or_add_pPr().append(pBdr)
        return h

    def add_heading_2(text):
        h = doc.add_paragraph()
        h.paragraph_format.space_before = Pt(10)
        h.paragraph_format.space_after = Pt(2)
        h.paragraph_format.keep_with_next = True
        r = h.add_run(text)
        r.font.name = 'Calibri'
        r.font.size = Pt(10.5)
        r.font.bold = True
        r.font.color.rgb = RGBColor(0x2B, 0x6C, 0xB0)
        return h

    def add_bullet(bold_prefix, text):
        p = doc.add_paragraph(style='List Bullet')
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.line_spacing = 1.12
        r_bold = p.add_run(bold_prefix + " ")
        r_bold.font.bold = True
        r_bold.font.color.rgb = RGBColor(0x1A, 0x36, 0x5D)
        r_text = p.add_run(text)
        r_text.font.color.rgb = RGBColor(0x2D, 0x37, 0x48)
        return p

    def add_callout_box(title, text_paras, fill="EBF8FF", border_color="1A365D"):
        tbl = doc.add_table(rows=1, cols=1)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        tbl.autofit = False
        c = tbl.cell(0, 0)
        c.width = Inches(6.7)
        set_cell_background(c, fill)
        set_cell_margins(c, top=80, bottom=80, left=120, right=120)
        borders = parse_xml(f'''
            <w:tcBorders {nsdecls("w")}>
                <w:left w:val="single" w:sz="24" w:space="0" w:color="{border_color}"/>
                <w:top w:val="none"/>
                <w:right w:val="none"/>
                <w:bottom w:val="none"/>
            </w:tcBorders>
        ''')
        c._tc.get_or_add_tcPr().append(borders)
        p0 = c.paragraphs[0]
        p0.paragraph_format.space_before = Pt(0)
        p0.paragraph_format.space_after = Pt(2)
        r0 = p0.add_run(title)
        r0.font.bold = True
        r0.font.size = Pt(9.5)
        r0.font.color.rgb = RGBColor.from_string(border_color)
        for t in text_paras:
            p = c.add_paragraph()
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.line_spacing = 1.1
            r = p.add_run(t)
            r.font.size = Pt(9)
            r.font.color.rgb = RGBColor(0x2D, 0x37, 0x48)

    # --- LETTERHEAD ---
    p_comp = doc.add_paragraph()
    p_comp.paragraph_format.space_before = Pt(0)
    p_comp.paragraph_format.space_after = Pt(1)
    r_comp = p_comp.add_run("SUNDIAL ENGINEERING & SURVEY")
    r_comp.font.size = Pt(13)
    r_comp.font.bold = True
    r_comp.font.color.rgb = RGBColor(0x1A, 0x36, 0x5D)

    p_sub = doc.add_paragraph()
    p_sub.paragraph_format.space_after = Pt(10)
    r_sub = p_sub.add_run("4720 South Rainbow Boulevard, Suite 210 · Las Vegas, NV 89103 · (702) 555-0142 · NV COA #C-3874")
    r_sub.font.size = Pt(8.5)
    r_sub.font.color.rgb = RGBColor(0x71, 0x80, 0x96)

    # Rule
    p_rule = doc.add_paragraph()
    p_rule.paragraph_format.space_after = Pt(10)
    pBdr = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="18" w:space="1" w:color="1A365D"/></w:pBdr>')
    p_rule._p.get_or_add_pPr().append(pBdr)

    # Metadata Table
    memo_tbl = doc.add_table(rows=6, cols=2)
    memo_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    memo_tbl.autofit = False
    for row in memo_tbl.rows:
        row.cells[0].width = Inches(1.3)
        row.cells[1].width = Inches(5.4)

    memo_headers = [
        ("TO:", "Garrett Nokes, Vice President — Land Development, Callaway Land Partners"),
        ("FROM:", "Max Braddock, Project Manager, Sundial Engineering & Survey"),
        ("DATE:", "October 31, 2026"),
        ("SUBJECT:", "Desert Sage Ranch Phase 3 (Job No. 2201-03) — Engineering & Entitlement Audit: L-4 Street Tree Revision, Resubmittal Package Readiness, and Mandatory Precedent Actions for County Review"),
        ("APPLICATIONS:", "Tentative Map: TM-22-500041 | Improvement Plans: IP-26-100288 | Final Map: FM-26-100290"),
        ("RECOMMENDATION:", "CANNOT COMMIT TO 11/30/2026 RESUBMITTAL; 12/18 RECORDATION IS UNREALISTIC; MANDATORY PRECEDENT ACTIONS REQUIRED FIRST (SEWER RENEWAL, CCFD SECOND ACCESS, TITLE PLAT/SURVEY RECONCILIATION, TM RUNWAY RE-ANCHORING)")
    ]

    for idx, (lbl, val) in enumerate(memo_headers):
        c0 = memo_tbl.cell(idx, 0)
        c1 = memo_tbl.cell(idx, 1)
        set_cell_margins(c0, top=30, bottom=30, left=30, right=50)
        set_cell_margins(c1, top=30, bottom=30, left=50, right=30)
        p0 = c0.paragraphs[0]
        p0.paragraph_format.space_after = Pt(2)
        r0 = p0.add_run(lbl)
        r0.font.bold = True
        r0.font.size = Pt(9)
        r0.font.color.rgb = RGBColor(0x1A, 0x36, 0x5D)
        
        p1 = c1.paragraphs[0]
        p1.paragraph_format.space_after = Pt(2)
        r1 = p1.add_run(val)
        r1.font.bold = (idx in [0, 1, 2, 3, 5])
        r1.font.size = Pt(9)
        if idx == 5:
            r1.font.color.rgb = RGBColor(0xC5, 0x30, 0x30)
        else:
            r1.font.color.rgb = RGBColor(0x2D, 0x37, 0x48)

    p_rule2 = doc.add_paragraph()
    p_rule2.paragraph_format.space_before = Pt(6)
    p_rule2.paragraph_format.space_after = Pt(10)
    pBdr2 = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="6" w:space="1" w:color="CBD5E0"/></w:pBdr>')
    p_rule2._p.get_or_add_pPr().append(pBdr2)

    # --- SECTION 1 ---
    add_heading_1("1. EXECUTIVE SUMMARY & COMMITMENT DETERMINATION")
    
    add_callout_box(
        "DEFINITIVE COMMITMENT DETERMINATION: NON-COMMITMENT TO 11/30/2026",
        [
            "Sundial Engineering & Survey has performed an exhaustive engineering, mapping, environmental, and regulatory review of the requested L-4 street tree revision against the current Phase 3 landscape sheets (L-1 through L-4), civil improvement plans (C-1 through C-9), and the project Resubmittal Tracker as of October 31, 2026.",
            "DETERMINATION: We CANNOT commit to transmitting the package back to Dale Yeoman, PE, at Clark County Public Works by November 30, 2026, nor can we commit to holding Callaway's targeted December 18, 2026 final map recordation date. Transmitting an uncoordinated 'clerical redline' package by month-end would result in immediate rejection at County intake or a fatal second-round denial, placing the entire entitlement at risk.",
            "ENTITLEMENT RUNWAY TRUTH: Contrary to informal title advice, the Phase 3 Final Map presentation deadline does NOT extend to March 2028. Under NRS 278.360 and the recorded entitlement history, the governing presentation deadline is December 23, 2026 (exactly two years from the recordation of the Phase 1 & 2 Final Map at Book 175, Page 60). While Callaway has ample time if properly managed, missing this statutory presentation window without an approved extension terminates all subdivision proceedings.",
            "MANDATORY GATES BEFORE RESUBMITTAL: Before any resubmittal package can be filed, five critical path precedent actions must be formally resolved: (1) Re-issuance/renewal of the expired CCWRD sanitary sewer capacity confirmation; (2) Redesign of C-2/FA-1 to provide a permanent second point of access satisfying CCFD requirements; (3) Boundary and interior plotting of all recorded Schedule B title exceptions and dry utility easements; (4) Technical redesign of civil grading, storm drain cover, gutter spread, and detention spillway; and (5) Submittal of a formal written extension of time under NRS 278.360 to Comprehensive Planning."
        ],
        fill="FFF5F5", border_color="C53030"
    )

    p_exec = doc.add_paragraph()
    p_exec.paragraph_format.space_before = Pt(6)
    p_exec.add_run(
        "This memorandum provides Callaway Land Partners with a comprehensive, rigorous accounting of where the L-4 revision "
        "and the broader resubmittal package stand, dissects the technical and financial ramifications across civil, dry utility, "
        "and bonding disciplines, exposes the legal vulnerability of Callaway's nonfunctional turf exemption position, "
        "and establishes the exact sequence of precedent engineering and administrative milestones that must occur before "
        "a defensible resubmittal can cross the Public Works counter."
    )

    # --- SECTION 2 ---
    add_heading_1("2. DETAILED L-4 STREET TREE REVISION AUDIT & CROSS-DISCIPLINARY IMPACTS")
    
    p_l4_intro = doc.add_paragraph(
        "Clark County Public Works first-round plan check comment L-4 cited a severe tree deficiency under Clark County Code "
        "Title 30, Chapter 30.64, Section 30.64.030(k) (and Guidance Memorandum CP-PW-GM-2025-04): across 4,160 linear feet (LF) "
        "of dedicated arterial and collector street frontage, exactly 208 trees are required based on the medium-canopy standard of "
        "one (1) tree per twenty (20) linear feet. The initial plan check submittal of August 21, 2026 showed only 58 street trees—a deficit "
        "of 150 trees. Treating this revision as a simple 'clerical redline' overlooks profound cross-disciplinary impacts."
    )

    add_heading_2("2.1 Mathematical & Frontage Breakdown")
    
    # Table of Tree counts
    tree_tbl = doc.add_table(rows=5, cols=6)
    tree_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tree_tbl.autofit = False
    
    col_widths = [Inches(1.8), Inches(0.9), Inches(1.0), Inches(1.0), Inches(1.0), Inches(1.0)]
    for r in tree_tbl.rows:
        for idx, w in enumerate(col_widths):
            r.cells[idx].width = w

    headers = ["Street Frontage Segment", "Length (LF)", "Required (1/20 LF)", "Shown (08/21)", "Deficit", "Revised Total"]
    for idx, text in enumerate(headers):
        tree_tbl.cell(0, idx).paragraphs[0].add_run(text)
    format_row(tree_tbl.rows[0], is_header=True, bg_color="1A365D", bold=True, text_color="FFFFFF")

    tree_data = [
        ("Windmill Ln. (Phase 3 South Extension)", "2,560 LF", "128 trees", "34 trees", "-94 trees", "128 trees"),
        ("Phase 3 Interior Collector (Both Sides)", "1,180 LF", "59 trees", "16 trees", "-43 trees", "59 trees"),
        ("Rainbow Blvd. Entry Frontage (East Side)", "420 LF", "21 trees", "8 trees", "-13 trees", "21 trees"),
        ("Total Street Frontage Trees", "4,160 LF", "208 trees", "58 trees", "-150 trees", "208 trees")
    ]

    for r_idx, data in enumerate(tree_data):
        row = tree_tbl.rows[r_idx+1]
        for c_idx, val in enumerate(data):
            row.cells[c_idx].paragraphs[0].add_run(val)
        bg = "F7FAFC" if r_idx % 2 == 0 else "FFFFFF"
        bold = (r_idx == 3)
        tc = "1A365D" if bold else "2D3748"
        format_row(row, bg_color=bg, bold=bold, text_color=tc)

    set_table_borders(tree_tbl)

    p_tree_note = doc.add_paragraph()
    p_tree_note.paragraph_format.space_before = Pt(4)
    p_tree_note.add_run(
        "Note: Adding 150 street trees brings total project trees from 74 (58 street + 6 entry monument + 10 park interior) "
        "to 224 trees (208 street + 6 entry monument + 10 park interior), representing a 202.7% increase across Phase 3."
    )

    add_heading_2("2.2 Water Budget & Irrigation Demand Worksheet Recalculation")
    p_irr = doc.add_paragraph(
        "Under Tentative Map Condition 28, an updated irrigation demand worksheet must be submitted showing water application "
        "rates by hydrozone and total annual demand reflecting all palette revisions prior to landscape approval. "
        "Per Ocotillo Landscape Studio's approved design criteria (drawn from SNWA and CCWRD standards):"
    )
    add_bullet("Per-Tree Allowance:", "2,000 gallons per tree per year (point-source drip/bubbler).")
    add_bullet("Volume Increase:", "150 additional trees × 2,000 gal/tree/yr = 300,000 gallons per year.")
    add_bullet("Acre-Foot Conversion:", "300,000 gal / 325,851 gal/ac-ft = 0.9207 acre-feet per year (ac-ft/yr).")
    add_bullet("Revised Tree Annual Demand:", "448,000 gal/yr / 325,851 = 1.375 ac-ft/yr (up from 148,000 gal / 0.454 ac-ft/yr).")
    add_bullet("Total Phase 3 Irrigation Demand:", "Increases from 3.28 ac-ft/yr to 4.20 ac-ft/yr (an overall increase of 28.1%).")
    add_bullet("Meter & Hydraulic Capacity Impact:", "The 150-tree addition along 4,160 LF of frontage requires dedicated drip lateral line extensions, pressure-compensating emitter assemblies, and an expanded valve manifold. Meter capacity at LVVWD dedicated landscape connections must be re-evaluated to ensure peak seasonal flow rates do not exceed maximum continuous meter ratings.")

    add_heading_2("2.3 Engineer's Estimate & Performance Bond Impact")
    p_bond = doc.add_paragraph(
        "The current Phase 3 Engineer's Estimate of Probable Cost, dated 10/10/2026, prepared by Sundial and sealed by Jonathan R. Kessler, PE "
        "(NV #14203), sets the total bonded construction cost at $5,357,000. Pricing is governed strictly by the Clark County Uniform Unit "
        "Cost Schedule for Bonding of Subdivision Improvements (effective 01/01/2026). The addition of 150 street trees triggers direct "
        "line-item increases in Section 6 (Landscape and Irrigation):"
    )
    add_bullet("Item 7.09 (Tree, 24-inch box, planted, staked, and mulched):", "+150 EA @ $485.00/EA = +$72,750.00.")
    add_bullet("Item 7.42 (Point-source drip emitter assembly):", "+150 EA @ $12.50/EA = +$1,875.00.")
    add_bullet("Irrigation Lateral Line Extension (Item 7.40):", "Estimated additional lateral runs to connect newly spaced tree wells across 4,160 LF = +$4,500.00.")
    add_bullet("Direct Landscape Construction Subtotal Increase:", "+$79,125.00 (increases Section 6 from $389,340.00 to $468,465.00).")
    add_bullet("General Conditions, Mobilization, and Bond Overheads:", "Applying standard County bonding markups (Schedule Section 11/12) pushes the direct construction subtotal increase to approximately $87,000–$95,000.")
    add_bullet("Revised Performance Bond Total:", "The Phase 3 Performance Bond basis increases from $5,357,000 to approximately $5,445,000–$5,452,000 (rounded up to the nearest $1,000 per Sched. Sec. 12.02). This revised estimate must be re-sealed and filed with Public Works Development Review and transmitted to Callaway's surety broker.")

    add_heading_2("2.4 Severe Physical Conflicts with Dry Utility Joint Trench & Sight Triangles")
    p_conf = doc.add_paragraph(
        "This is the governing physical flaw in Garrett's 'clerical redline' directive. Trees cannot simply be drafted every 20 feet on L-2:"
    )
    add_bullet("Dry Utility Joint Trench (JT-A) Co-location:", "Along the 2,560 LF south frontage (Windmill Ln.) and the 1,180 LF interior collector, the proposed 36-inch-wide joint trench (electric primary/secondary, 2-4\" gas main, CenturyLink and Cox conduits) occupies the streetscape landscape strip at a 42-inch depth. General Note 12 on Sheet L-1 and Sheet DU-2 specifically mandates that contractor shall NOT plant trees within utility easements without written utility concurrence. Planting 150 24-inch box trees (requiring 48-inch-wide by 36-inch-deep excavated planting pits per Detail 1/L-1) directly above or adjacent to energized 12kV electric primary lines and gas distribution mains creates an unacceptable safety hazard and violates NV Energy and Southwest Gas clearance standards.")
    add_bullet("Alternative Standards Process Required:", "Guidance Memorandum CP-PW-GM-2025-04 specifically recognizes subsurface joint-trench conflicts under Clark County Code Section 30.64.050 (Alternative Standards). To prevent utility rejection, Ocotillo and Sundial must prepare an Alternative Standards exhibit clustering trees outside conduit paths, substituting higher-canopy species, or obtaining written crossing waivers from all four purveyors.")
    add_bullet("Sight Visibility Triangles (Condition 6):", "Trees planted along curb returns at Desert Sage Parkway / Windmill Lane and interior intersections violate Section 30.52.025 sight distance triangles. Per County standards, no planting exceeding 24 inches in height is permitted in sight zones. Tree locations must be field-adjusted to maintain sight triangles.")
    add_bullet("Sidewalk Linear Root Barriers (Detail 6/L-1):", "Every street tree adjacent to a public sidewalk requires a 24-inch-deep, 10-foot-long modular root barrier centered on the trunk. Adding 150 trees requires drafting and detailing 1,500 LF of root barrier on L-2 to prevent sidewalk buckling.")

    # --- SECTION 3 ---
    add_heading_1("3. LEGAL & REGULATORY VULNERABILITY: TURF EXEMPTION & ADVISORY A-3 / TAB RISKS")
    
    add_callout_box(
        "CRITICAL REGULATORY EXPOSURE: COUNSEL'S TURF EXEMPTION MEMO IS LEGALLY DEFECTIVE",
        [
            "Garrett's instruction to 'use Adrienne's memo and move on' exposes Callaway to immediate regulatory enforcement, water-waste penalties, and public controversy. Adrienne Vogel's October 20, 2026 legal memo asserts that because Phase 3 is zoned R-2 single-family residential, AB 356 does not apply to any portion of Phase 3, including the common-area park parcel.",
            "SNWA COMPLIANCE BULLETIN WRC-2024-07 FLATLY CONTRADICTS COUNSEL: Section 2 of Bulletin WRC-2024-07 explicitly establishes that the single-family carve-out is LOT-BASED, NOT PROJECT-BASED OR ZONING-BASED. The bulletin expressly states: 'The operative distinction is the lot line, not the zoning district... HOA-owned or managed common-area parcels of any description, including park parcels... remain fully subject to the prohibition even where they lie within a single-family residential zoning district.'",
            "THE 18,400 SF OF TURF IN PARCEL A IS NONFUNCTIONAL: Under Section 3.1, playground turf qualifies as functional ONLY if it lies within a designated play area containing installed and operable playground amenities (slides, swings, climbing structures). The Phase 3 landscape plan (Sheet L-3) depicts a completely passive lawn with benches and a walking path—EXACTLY ZERO SF of playground amenities. Under SNWA rules, all 18,400 sf is classified as NONFUNCTIONAL TURF subject to mandatory conversion by 12/31/2026!",
            "ENFORCEMENT MECHANISMS (SECTION 5): Continued irrigation of nonfunctional turf after 12/31/2026 triggers excess-use tiered water rates, water-waste penalties, installation of physical flow restrictors, and ultimate disconnection of landscape water service by LVVWD."
        ],
        fill="FFFBEB", border_color="D69E2E"
    )

    p_hoa = doc.add_paragraph()
    p_hoa.paragraph_format.space_before = Pt(6)
    p_hoa.add_run(
        "This regulatory conflict is compounded by active community mobilization. On October 17, 2026, Ruthann Meeker, Community Association "
        "Manager for the Desert Sage Ranch HOA, sent a formal letter to Callaway and Sundial stating that Phase 1/2 homeowners are actively budgeting "
        "$2.85/sf to convert existing common-area turf to desert landscaping before the 12/31/2026 statutory deadline. The HOA explicitly questioned why "
        "Phase 3 does not provide playground equipment parity (swings, slides, play structures) and announced that an organized delegation of "
        "homeowners will attend the Enterprise Town Advisory Board (TAB) meeting on November 18, 2026 to protest the Phase 3 park design during public comment."
    )

    p_tab_trigger = doc.add_paragraph(
        "Under Tentative Map Condition 14 and County Advisory Comment A-3, 'any significant change to approved plans, including but not limited "
        "to landscape and streetscape treatments in common areas, shall be subject to design review as a public hearing before the applicable "
        "Town Advisory Board and Planning Commission prior to staff-level action.' If Callaway attempts to fix comment L-2 by adding playground structures, "
        "or if the County rejects counsel's exemption memo and mandates a turf conversion plan, Comprehensive Planning will determine that the common-area "
        "character has materially changed, triggering a mandatory 8-to-12 week TAB and Planning Commission hearing cycle. Attempting to bypass this "
        "at the November 30 counter will cause Public Works to freeze the improvement plans."
    )

    # --- SECTION 4 ---
    add_heading_1("4. STATUTORY ENTITLEMENT RUNWAY: NRS 278.360 SUCCESSIVE-MAP CLOCK")
    
    add_callout_box(
        "ENTITLEMENT RUNWAY TRUTH: RECONCILING THE TWO-YEAR SUCCESSIVE FINAL MAP DEADLINE",
        [
            "In an email dated October 26, 2026, Silver Butte Title Officer Neil Petrosyan advised Garrett that under NRS 278.360, the tentative map runs for 4 years to 03/14/2026 plus a statutory 2-year extension to 03/14/2028, telling Garrett: 'You've got plenty of runway... I wouldn't sweat the December recordation date.'",
            "THIS ADVICE IS INCORRECT UNDER NEVADA LAW. Under NRS 278.360(1)(a), the 4-year clock applies ONLY to the presentation of the FIRST final map in a series. For all successive final maps, NRS 278.360(1)(b) establishes a strict TWO-YEAR clock running from the date of recordation of the immediately preceding map:",
            "'Each successive final map in the same series must be presented within two (2) years after the date on which the immediately preceding final map is recorded. Failure to timely present a map terminates all proceedings relating to the subdivision.'",
            "OPERATIVE GOVERNING DEADLINE: The Phase 1 & 2 Final Map was recorded on DECEMBER 23, 2024 (Book 175, Page 60, Instrument No. 20241223-0004421). Therefore, the statutory presentation deadline for the Phase 3 Final Map (FM-26-100290) is DECEMBER 23, 2026.",
            "JURISDICTIONAL EXTENSION MECHANISM: In Comprehensive Planning's letter of December 30, 2024 (signed by Principal Planner Odette Marchetti), the County rejected Callaway's premature extension application because NRS 278.360 permits an extension ONLY upon written application filed after the applicable presentation period has expired. The entitlement is fully alive through 12/23/2026, but will terminate if the successive map is not presented or an extension formally filed upon expiration."
        ],
        fill="EBF8FF", border_color="2B6CB0"
    )

    # --- SECTION 5 ---
    add_heading_1("5. EXHAUSTIVE DISCIPLINE-BY-DISCIPLINE AUDIT OF THE RESUBMITTAL TRACKER")
    p_audit_intro = doc.add_paragraph(
        "To establish why the November 30 resubmittal date cannot be met, Sundial conducted a thorough audit of all 30 General Comments "
        "and 6 Advisory Comments across the five reviewing disciplines in the Resubmittal Tracker as of October 31, 2026:"
    )

    add_heading_2("5.1 Utilities Discipline (Comments U-1 through U-5, A-1, A-4)")
    add_bullet("U-2 / A-4 (Expired Sanitary Sewer Capacity Confirmation) — CRITICAL HARD GATE:", "CCWRD Capacity Confirmation CCWRD-SCC-2025-1187 (15,000 gpd average daily flow for 60 lots) was issued on September 30, 2025 with an express one-year validity period. Paragraph 3 explicitly states: 'This capacity confirmation... expires on 09/30/2026. Expired confirmations require re-review of downstream conditions and reissuance before plan approval.' As of today (10/31/2026), the sewer confirmation is EXPIRED. Public Works cannot approve improvement plans without current capacity confirmations from all purveyors. CCWRD re-review takes 15 to 20 business days. Water will-serve (LVVWD-WS-2026-3341, issued 07/22/2026) is active and valid.")
    add_bullet("U-1 / U-5 / A-1 (Recorded North Boundary Dry Utility Easement & Joint Trench):", "A 20-foot-wide dry utility easement was granted on the recorded Phase 1 & 2 map (Book 175, Page 60) along the entire 2,649.67 LF north boundary of Phase 3 in favor of NV Energy, Southwest Gas, CenturyLink, and Cox. Proposed joint trench JT-A is designed at a 6-foot southerly offset, while civil storm drain Line A (36\" to 60\" RCP) runs at a 10-foot offset. This creates a longitudinal corridor co-location. Civil Sheet C-1 must cross-reference composite plan DU-1/DU-2, show joint trench alignments on C-8, and demonstrate written crossing/parallel clearance from all four utility grantees. Advisory A-1 notes that easement vacation would require utility joinder and a 12-week process; redesign within project limits is required.")
    add_bullet("U-3 (Sewer Profiles):", "Rim and invert elevations, pipe sizes, and slopes must be added for all manholes on wet utility plans.")
    add_bullet("U-4 (Water/Sewer Separation):", "Call out 10-ft horizontal and 18-inch vertical clearances at Sta. 3+15 and 7+90 of Desert Sage Parkway per Southern Nevada Uniform Design and Construction Standards.")

    add_heading_2("5.2 Fire Access Discipline (Comments F-1 through F-4)")
    add_bullet("F-1 (Permanent Second Point of Access) — CRITICAL HARD GATE:", "Current Street and Fire Access Plan FA-1 (and C-2) shows only a SINGLE permanent point of access to Windmill Lane at Sta. 22+80 (Keynote 1). Keynote 4 depicts the temporary construction stub connecting north to the Phase 2 loop. In CCFD approval FPB-2023-0417 (dated 06/12/2023, Capt. Emmett Roark), CCFD approved this stub for Phase 2 TEMPORARILY, stating: 'Upon commencement of Phase 3 development, the temporary secondary access route across Phase 3 shall be relinquished. The permanent Phase 3 buildout condition shall require a separate second point of access designed and approved to current CCFD standards. Reliance on this temporary approval to satisfy Phase 3 buildout access is not authorized.' Plan FA-1 violates this explicit mandate. Sundial must coordinate an emergency access connection with Capt. Roark and redesign C-2/FA-1 before resubmittal.")
    add_bullet("F-2 (Cul-de-sac Radii):", "East-limit cul-de-sacs at Yucca Court and Cholla Court show 15-ft inside curb radii against CCFD's 45-ft inside turning radius template. Pavement transitions must be revised.")
    add_bullet("F-3 & F-4 (Hydrants & Fire Lanes):", "Verify 500-ft hydrant spacing and 250-ft distance to farthest lot corners; add 'NO PARKING — FIRE LANE' signage plan on streets under 32 ft width and along Parcel A park frontage.")

    add_heading_2("5.3 Mapping & Survey Discipline (Comments M-1 through M-7)")
    add_bullet("M-4 (Schedule B Title Exceptions):", "Silver Butte Title Report SBT-2026-04188 (effective 07/01/2026) is valid through 01/01/2027 (within 6 months). However, Special Exceptions 4(a), 4(b), 7 (1978 NV Energy 10-ft easement), and 8 (1989 LVVWD water easement) have not been plotted on final map checkprint FM-26-100290. They must be plotted with recording references.")
    add_bullet("M-3 (Basis of Bearings Reconciliation):", "Sheet 1 of FM-26-100290 cites Basis of Bearings as N 00°02'18\" W (West line of SW 1/4 Sec 27), whereas recorded Phase 1 & 2 map (Book 175, Page 60) cites N 89°57'42\" E (South line of SW 1/4 Sec 27). This discrepancy must be reconciled.")
    add_bullet("M-5 (Owner's Dedication Certificate):", "Callaway must provide authorized corporate signatory and current Nevada statutory notary acknowledgment block.")
    add_bullet("M-6 & M-7 (Agency Certificates & Closure):", "Update spacing for County Surveyor, Zoning, DWR, and SNHD certificate blocks; complete lot closure sheets meeting Land Surveyor's Manual precision standards.")

    add_heading_2("5.4 Grading & Drainage Discipline (Comments G-1 through G-8)")
    add_bullet("G-8 / A-5 (NDEP Stormwater Permit NVR100000) — CRITICAL REGULATORY GATE:", "Public Works cited the complete omission of an Erosion and Sediment Control (ESC) plan. Tracker Item 10 incorrectly assumed coverage existed under original NOI NDEP-NVR-2022-1188. Inspection of NDEP records reveals that Sundial filed, and NDEP accepted, a Notice of Termination (NDEP-NOT-2025-0442) on March 24, 2025 for the entire 100 acres of Phases 1 & 2. NDEP's acknowledgment letter explicitly states: 'If any portion of the acreage is subsequently re-disturbed by earth-moving activity of one acre or more, a new Notice of Intent for coverage under NVR100000 shall be submitted to NDEP prior to commencement of that activity.' Phase 3 has NO ACTIVE NVR100000 PERMIT. A stand-alone ESC sheet must be prepared, and a new NOI submitted to NDEP to obtain an authorization tracking number before grading permits can issue.")
    add_bullet("G-5 (Storm Drain Cover at Sta. 4+80):", "Pipe cover scales at 2.6 ft against the 3.0 ft minimum requirement for Class III RCP; profile must be regraded.")
    add_bullet("G-6 (Gutter Spread Violation):", "Gutter spread at Windmill Ln. / Desert Sage Pkwy. sag point exceeds half-street width; inlet spacing must be redesigned.")
    add_bullet("G-3 / G-4 (Detention Sizing & Emergency Spillway):", "Reconcile C-9 basin summary block with District-accepted 6.4 ac-ft allocation; size emergency spillway riprap apron per RFCD manual.")
    add_bullet("G-2 & G-7 (Offsite Contours & Construction Stub Removal):", "Extend 1-ft contours 50 ft offsite on C-4–C-7; add detail for removal of temporary construction stub, invert matching, and Phase 2 pavement restoration.")

    # --- SECTION 6 ---
    add_heading_1("6. REALISTIC TWO-STAGE SCHEDULE & RECONCILED PROJECT MILESTONES")
    p_sched_intro = doc.add_paragraph(
        "Attempting to rush an uncoordinated resubmittal by November 30, 2026 is technically impossible and procedurally suicidal. "
        "Sundial proposes a professional, phased schedule that addresses all precedent technical gates, maintains regulatory credibility, "
        "and anchors Callaway's entitlement with absolute legal safety."
    )

    sched_tbl = doc.add_table(rows=8, cols=4)
    sched_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    sched_tbl.autofit = False
    
    s_widths = [Inches(1.2), Inches(2.2), Inches(1.5), Inches(1.8)]
    for r in sched_tbl.rows:
        for idx, w in enumerate(s_widths):
            r.cells[idx].width = w

    s_headers = ["Milestone Date", "Activity / Deliverable", "Responsible Lead", "Governing Significance"]
    for idx, text in enumerate(s_headers):
        sched_tbl.cell(0, idx).paragraphs[0].add_run(text)
    format_row(sched_tbl.rows[0], is_header=True, bg_color="1A365D", bold=True, text_color="FFFFFF")

    sched_data = [
        ("11/02/2026", "CCWRD Sewer Capacity Renewal & NDEP New NOI Filing", "Max Braddock (Sundial) / Callaway", "Initiate 15-20 day agency review clocks for sewer and stormwater"),
        ("11/06/2026", "CCFD Coordination Call with Capt. Roark (F-1)", "Max Braddock / Priya Sarwal", "Lock in permanent secondary access alignment on Sheet C-2 / FA-1"),
        ("11/13/2026", "Title Plot, Civil Engineering Redesign & L-4 Set", "Sundial Survey / Civil / Ocotillo", "Resolve dry utility clashes, G-5 cover, G-6 spread, M-4 title exceptions"),
        ("11/18/2026", "Enterprise TAB Regular Meeting", "Enterprise TAB / Callaway / HOA", "HOA public comment on park turf/amenities; monitor staff direction"),
        ("11/25/2026", "Internal Comprehensive QA/QC Back-Check", "Priya Sarwal / Kessler / Braddock", "Verify cross-discipline harmony across all 9 Civil, 4 Landscape, and Map sheets"),
        ("12/15/2026", "Phase 3 Formal Resubmittal Transmitted to CC-PW", "Sundial / Callaway Land Partners", "Complete, fully coordinated resubmittal package with active sewer/NOI"),
        ("01/22/2027", "County Second-Round Plan Approval Target", "Clark County Public Works", "Standard 20-business-day review cycle yields clean, unconditioned approval")
    ]

    for r_idx, data in enumerate(sched_data):
        row = sched_tbl.rows[r_idx+1]
        for c_idx, val in enumerate(data):
            row.cells[c_idx].paragraphs[0].add_run(val)
        bg = "F7FAFC" if r_idx % 2 == 0 else "FFFFFF"
        format_row(row, bg_color=bg, bold=False, text_color="2D3748")

    set_table_borders(sched_tbl)

    p_map_note = doc.add_paragraph()
    p_map_note.paragraph_format.space_before = Pt(4)
    p_map_note.add_run(
        "Final Map Presentation & Recordation Target: Submitting clean checkprints and certificate sets in mid-January 2027 allows "
        "routing through County Surveyor, Zoning, DWR, and SNHD, targeting final map recordation in mid-to-late February 2027. "
        "To ensure zero entitlement exposure, Callaway's land-use counsel should file a protective written extension request under NRS 278.360 "
        "with Comprehensive Planning on December 24, 2026 (the day immediately following expiration of the base two-year presentation period)."
    )

    # --- SECTION 7 ---
    add_heading_1("7. MANDATORY ACTION CHECKLIST FOR CALLAWAY LAND PARTNERS & DESIGN TEAM")
    p_chk = doc.add_paragraph("The following sequential actions must be authorized and executed starting Monday, November 2, 2026:")
    
    add_bullet("1. Authorize CCWRD Sewer Renewal Request (Monday 11/02):", "Execute formal written request to Clark County Water Reclamation District (reference CCWRD-SCC-2025-1187) requesting re-issuance of sanitary sewer capacity confirmation for Phase 3 (60 lots / 15,000 gpd).")
    add_bullet("2. File New NDEP NOI under General Permit NVR100000 (Monday 11/02):", "Prepare and submit initial Notice of Intent to NDEP Bureau of Water Pollution Control covering the 40.0-acre Phase 3 parcel to secure an active authorization tracking number for the stand-alone ESC sheet (G-8).")
    add_bullet("3. CCFD Fire Access Alignment Conference (Target 11/06):", "Hold technical coordination conference with Capt. Emmett Roark (CCFD Fire Prevention Bureau) to formalize the permanent secondary access connection on Sheet C-2/FA-1.")
    add_bullet("4. Retract Exemption Argument; Adopt Functional Playground Classification (L-2/L-3):", "Direct Ocotillo Landscape Studio to revise Sheet L-3 by delineating a dedicated 4,000–5,000 sf functional playground area with slides, swings, and climbing structures (satisfying SNWA Bulletin Section 3.1) and converting the remaining 13,000+ sf of passive lawn to high-efficiency desert landscape. This resolves comment L-2, achieves amenity parity with Phase 1/2, neutralizes the HOA's planned TAB protest, and protects Callaway from severe water-waste enforcement.")
    add_bullet("5. Alternative Standards Coordination for L-4 Trees (Ocotillo / Sundial):", "Lay out the revised 208 street tree locations against composite plan DU-1/DU-2 to verify zero physical clashes with joint trench JT-A, transformer pads TX-1 through TX-5, and Section 30.52.025 sight triangles.")
    add_bullet("6. Reissue Sealed Engineer's Estimate & Update Resubmittal Tracker:", "Sundial to update and re-seal the Engineer's Estimate reflecting revised Section 6 landscape quantities ($5,445,000–$5,452,000 bonded basis), transmit to Callaway's surety broker, and update all 30 Tracker items.")
    add_bullet("7. Title & Survey Reconciliation:", "Sundial Survey to plot Schedule B Exceptions 4(a), 4(b), 7, and 8 on FM-26-100290, reconcile Basis of Bearings with Book 175, Page 60, and obtain Callaway's authorized signatory for the Owner's Certificate.")

    # --- SIGNATURE BLOCK ---
    p_sig_space = doc.add_paragraph()
    p_sig_space.paragraph_format.space_before = Pt(10)
    p_sig_space.paragraph_format.space_after = Pt(2)
    p_sig_space.paragraph_format.keep_with_next = True
    
    r_sig_intro = p_sig_space.add_run("Respectfully submitted,")
    r_sig_intro.font.size = Pt(10)
    
    p_sig_line = doc.add_paragraph()
    p_sig_line.paragraph_format.space_before = Pt(12)
    p_sig_line.paragraph_format.space_after = Pt(2)
    p_sig_line.paragraph_format.keep_with_next = True
    
    r_sig = p_sig_line.add_run("Max Braddock")
    r_sig.font.size = Pt(11)
    r_sig.font.bold = True
    r_sig.font.color.rgb = RGBColor(0x1A, 0x36, 0x5D)
    
    p_role = doc.add_paragraph()
    p_role.paragraph_format.space_before = Pt(0)
    p_role.paragraph_format.space_after = Pt(1)
    p_role.paragraph_format.line_spacing = 1.05
    r_role = p_role.add_run("Max Braddock, Project Manager\nSundial Engineering & Survey\nmbraddock@sundialensv.com | (702) 555-0144 direct")
    r_role.font.size = Pt(9.5)
    r_role.font.color.rgb = RGBColor(0x4A, 0x55, 0x68)

    p_cc = doc.add_paragraph()
    p_cc.paragraph_format.space_before = Pt(8)
    p_cc.paragraph_format.space_after = Pt(0)
    r_cc = p_cc.add_run(
        "cc: Jonathan R. Kessler, PE, Principal-in-Charge, Sundial Engineering & Survey (NV PE #14203)\n"
        "    Priya Sarwal, Senior Civil QC Reviewer, Sundial Engineering & Survey\n"
        "    Bea Cortland, PLA, Principal, Ocotillo Landscape Studio (NV LA #742)\n"
        "    Adrienne Vogel, Esq., Vogel & Marsh LLP (Counsel to Callaway Land Partners)\n"
        "    Project File 2201-03 (Desert Sage Ranch Phase 3 — Correspondence & Quality Records)"
    )
    r_cc.font.size = Pt(8.5)
    r_cc.font.color.rgb = RGBColor(0x71, 0x80, 0x96)

    # Save DOCX
    docx_path = "output/DSR_Ph3_Resubmittal_Review_Memo.docx"
    doc.save(docx_path)
    print("DOCX successfully generated:", docx_path)

    # Convert to PDF via LibreOffice
    cmd = ["libreoffice", "--headless", "--convert-to", "pdf", docx_path, "--outdir", "output"]
    subprocess.run(cmd, check=True)
    pdf_path = "output/DSR_Ph3_Resubmittal_Review_Memo.pdf"
    print("PDF successfully generated:", pdf_path)

    # Also generate a clean Markdown mirror for direct text inspection
    md_path = "output/DSR_Ph3_Resubmittal_Review_Memo.md"
    generate_markdown_mirror(md_path)
    print("Markdown mirror successfully generated:", md_path)

def generate_markdown_mirror(md_path):
    content = """# SUNDIAL ENGINEERING & SURVEY
**4720 South Rainbow Boulevard, Suite 210 · Las Vegas, NV 89103 · (702) 555-0142 · NV COA #C-3874**

---

### MEMORANDUM

**TO:** Garrett Nokes, Vice President — Land Development, Callaway Land Partners  
**FROM:** Max Braddock, Project Manager, Sundial Engineering & Survey  
**DATE:** October 31, 2026  
**SUBJECT:** Desert Sage Ranch Phase 3 (Job No. 2201-03) — Engineering & Entitlement Audit: L-4 Street Tree Revision, Resubmittal Package Readiness, and Mandatory Precedent Actions for County Review  
**APPLICATIONS:** Tentative Map: TM-22-500041 | Improvement Plans: IP-26-100288 | Final Map: FM-26-100290  
**STATUS / RECOMMENDATION:** **CANNOT COMMIT TO 11/30/2026 RESUBMITTAL; 12/18/2026 RECORDATION IS UNREALISTIC; MANDATORY PRECEDENT ACTIONS REQUIRED FIRST (SEWER RENEWAL, CCFD SECOND ACCESS, TITLE PLAT/SURVEY RECONCILIATION, TM RUNWAY RE-ANCHORING)**  

---

## 1. EXECUTIVE SUMMARY & COMMITMENT DETERMINATION

Sundial Engineering & Survey has performed an exhaustive engineering, mapping, environmental, and regulatory review of the requested L-4 street tree revision against the current Phase 3 landscape sheets (L-1 through L-4), civil improvement plans (C-1 through C-9), and the project Resubmittal Tracker as of October 31, 2026.

### Definitive Commitment Determination: Non-Commitment to 11/30/2026
* **Commitment Refusal:** Sundial **CANNOT commit** to transmitting the Phase 3 resubmittal package back to Dale Yeoman, PE, at Clark County Public Works by November 30, 2026, nor can we commit to holding Callaway's targeted December 18, 2026 final map recordation date. Transmitting an uncoordinated "clerical redline" package by month-end would result in immediate rejection at County intake or a fatal second-round denial, placing the entire entitlement at risk.
* **Entitlement Runway Truth:** Contrary to informal title advice, the Phase 3 Final Map presentation deadline does **NOT** extend to March 2028. Under NRS 278.360 and the recorded entitlement history, the governing presentation deadline is **December 23, 2026** (exactly two years from the recordation of the Phase 1 & 2 Final Map at Book 175, Page 60). While Callaway has ample time if properly managed, missing this statutory presentation window without an approved extension terminates all subdivision proceedings.
* **Mandatory Gates Before Resubmittal:** Before any resubmittal package can be filed, five critical path precedent actions must be formally resolved:
  1. Re-issuance/renewal of the expired CCWRD sanitary sewer capacity confirmation (expired 09/30/2026);
  2. Redesign of Sheet C-2 / FA-1 to provide a permanent second point of access satisfying CCFD requirements;
  3. Boundary and interior plotting of all recorded Schedule B title exceptions and dry utility easements;
  4. Technical redesign of civil grading, storm drain cover, gutter spread, and detention spillway; and
  5. Submittal of a formal written extension of time under NRS 278.360 to Comprehensive Planning.

---

## 2. DETAILED L-4 STREET TREE REVISION AUDIT & CROSS-DISCIPLINARY IMPACTS

Clark County Public Works first-round plan check comment L-4 cited a severe tree deficiency under Clark County Code Title 30, Chapter 30.64, Section 30.64.030(k) (and Guidance Memorandum CP-PW-GM-2025-04): across 4,160 linear feet (LF) of dedicated arterial and collector street frontage, exactly 208 trees are required based on the medium-canopy standard of one (1) tree per twenty (20) linear feet. The initial plan check submittal of August 21, 2026 showed only 58 street trees—a deficit of 150 trees.

### 2.1 Mathematical & Frontage Breakdown

| Street Frontage Segment | Length (LF) | Required (1/20 LF) | Shown (08/21) | Deficit | Revised Total |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Windmill Ln. (Phase 3 South Extension) | 2,560 LF | 128 trees | 34 trees | -94 trees | 128 trees |
| Phase 3 Interior Collector (Both Sides) | 1,180 LF | 59 trees | 16 trees | -43 trees | 59 trees |
| Rainbow Blvd. Entry Frontage (East Side) | 420 LF | 21 trees | 8 trees | -13 trees | 21 trees |
| **Total Street Frontage Trees** | **4,160 LF** | **208 trees** | **58 trees** | **-150 trees** | **208 trees** |

*Note: Adding 150 street trees brings total project trees from 74 (58 street + 6 entry monument + 10 park interior) to 224 trees (208 street + 6 entry monument + 10 park interior), representing a 202.7% increase across Phase 3.*

### 2.2 Water Budget & Irrigation Demand Worksheet Recalculation
Under Tentative Map Condition 28, an updated irrigation demand worksheet must be submitted showing water application rates by hydrozone and total annual demand reflecting all palette revisions prior to landscape approval. Per Ocotillo Landscape Studio's approved design criteria (drawn from SNWA and CCWRD standards):
* **Per-Tree Allowance:** 2,000 gallons per tree per year (point-source drip/bubbler).
* **Volume Increase:** 150 additional trees × 2,000 gal/tree/yr = 300,000 gallons per year.
* **Acre-Foot Conversion:** 300,000 gal / 325,851 gal/ac-ft = **0.9207 acre-feet per year (ac-ft/yr)**.
* **Revised Tree Annual Demand:** 448,000 gal/yr / 325,851 = **1.375 ac-ft/yr** (up from 148,000 gal / 0.454 ac-ft/yr).
* **Total Phase 3 Irrigation Demand:** Increases from 3.28 ac-ft/yr to **4.20 ac-ft/yr** (an overall increase of 28.1%).
* **Meter & Hydraulic Capacity Impact:** The 150-tree addition along 4,160 LF of frontage requires dedicated drip lateral line extensions, pressure-compensating emitter assemblies, and an expanded valve manifold. Meter capacity at LVVWD dedicated landscape connections must be re-evaluated to ensure peak seasonal flow rates do not exceed maximum continuous meter ratings.

### 2.3 Engineer's Estimate & Performance Bond Impact
The current Phase 3 Engineer's Estimate of Probable Cost, dated 10/10/2026, prepared by Sundial and sealed by Jonathan R. Kessler, PE (NV #14203), sets the total bonded construction cost at $5,357,000. Pricing is governed strictly by the Clark County Uniform Unit Cost Schedule for Bonding of Subdivision Improvements (effective 01/01/2026). The addition of 150 street trees triggers direct line-item increases in Section 6 (Landscape and Irrigation):
* **Item 7.09 (Tree, 24-inch box, planted, staked, and mulched):** +150 EA @ $485.00/EA = +$72,750.00.
* **Item 7.42 (Point-source drip emitter assembly):** +150 EA @ $12.50/EA = +$1,875.00.
* **Irrigation Lateral Line Extension (Item 7.40):** Estimated additional lateral runs to connect newly spaced tree wells across 4,160 LF = +$4,500.00.
* **Direct Landscape Construction Subtotal Increase:** +$79,125.00 (increases Section 6 from $389,340.00 to $468,465.00).
* **General Conditions, Mobilization, and Bond Overheads:** Applying standard County bonding markups (Schedule Section 11/12) pushes the direct construction subtotal increase to approximately $87,000–$95,000.
* **Revised Performance Bond Total:** The Phase 3 Performance Bond basis increases from $5,357,000 to approximately **$5,445,000–$5,452,000** (rounded up to the nearest $1,000 per Sched. Sec. 12.02). This revised estimate must be re-sealed and filed with Public Works Development Review and transmitted to Callaway's surety broker.

### 2.4 Severe Physical Conflicts with Dry Utility Joint Trench & Sight Triangles
This is the governing physical flaw in Garrett's "clerical redline" directive. Trees cannot simply be drafted every 20 feet on L-2:
1. **Dry Utility Joint Trench (JT-A) Co-location:** Along the 2,560 LF south frontage (Windmill Ln.) and the 1,180 LF interior collector, the proposed 36-inch-wide joint trench (electric primary/secondary, 2-4" gas main, CenturyLink and Cox conduits) occupies the streetscape landscape strip at a 42-inch depth. General Note 12 on Sheet L-1 and Sheet DU-2 specifically mandates that contractor shall NOT plant trees within utility easements without written utility concurrence. Planting 150 24-inch box trees (requiring 48-inch-wide by 36-inch-deep excavated planting pits per Detail 1/L-1) directly above or adjacent to energized 12kV electric primary lines and gas distribution mains creates an unacceptable safety hazard and violates NV Energy and Southwest Gas clearance standards.
2. **Alternative Standards Process Required:** Guidance Memorandum CP-PW-GM-2025-04 specifically recognizes subsurface joint-trench conflicts under Clark County Code Section 30.64.050 (Alternative Standards). To prevent utility rejection, Ocotillo and Sundial must prepare an Alternative Standards exhibit clustering trees outside conduit paths, substituting higher-canopy species, or obtaining written crossing waivers from all four purveyors.
3. **Sight Visibility Triangles (Condition 6):** Trees planted along curb returns at Desert Sage Parkway / Windmill Lane and interior intersections violate Section 30.52.025 sight distance triangles. Per County standards, no planting exceeding 24 inches in height is permitted in sight zones. Tree locations must be field-adjusted to maintain sight triangles.
4. **Sidewalk Linear Root Barriers (Detail 6/L-1):** Every street tree adjacent to a public sidewalk requires a 24-inch-deep, 10-foot-long modular root barrier centered on the trunk. Adding 150 trees requires drafting and detailing 1,500 LF of root barrier on L-2 to prevent sidewalk buckling.

---

## 3. LEGAL & REGULATORY VULNERABILITY: TURF EXEMPTION & ADVISORY A-3 / TAB RISKS

Garrett's instruction to "use Adrienne's memo and move on" exposes Callaway to immediate regulatory enforcement, water-waste penalties, and public controversy. Adrienne Vogel's October 20, 2026 legal memo asserts that because Phase 3 is zoned R-2 single-family residential, AB 356 does not apply to any portion of Phase 3, including the common-area park parcel.

### SNWA Compliance Bulletin WRC-2024-07 Flatly Contradicts Counsel
* **Lot-Based vs. Project-Based:** Section 2 of Bulletin WRC-2024-07 explicitly establishes that the single-family carve-out is **LOT-BASED, NOT PROJECT-BASED OR ZONING-BASED**. The bulletin expressly states: *"The operative distinction is the lot line, not the zoning district... HOA-owned or managed common-area parcels of any description, including park parcels... remain fully subject to the prohibition even where they lie within a single-family residential zoning district."*
* **The 18,400 SF of Turf in Parcel A is Nonfunctional:** Under Section 3.1, playground turf qualifies as functional **ONLY** if it lies within a designated play area containing installed and operable playground amenities (slides, swings, climbing structures). The Phase 3 landscape plan (Sheet L-3) depicts a completely passive lawn with benches and a walking path—**EXACTLY ZERO SF** of playground amenities. Under SNWA rules, all 18,400 sf is classified as **NONFUNCTIONAL TURF** subject to mandatory conversion by 12/31/2026!
* **Enforcement Mechanisms (Section 5):** Continued irrigation of nonfunctional turf after 12/31/2026 triggers excess-use tiered water rates, water-waste penalties, installation of physical flow restrictors, and ultimate disconnection of landscape water service by LVVWD.

### Community Mobilization & Advisory A-3 / TAB Hearing Risk
* **HOA Formal Position:** On October 17, 2026, Ruthann Meeker, Community Association Manager for the Desert Sage Ranch HOA, sent a formal letter to Callaway and Sundial stating that Phase 1/2 homeowners are actively budgeting $2.85/sf to convert existing common-area turf to desert landscaping before the 12/31/2026 statutory deadline. The HOA explicitly questioned why Phase 3 does not provide playground equipment parity (swings, slides, play structures) and announced that an organized delegation of homeowners will attend the Enterprise Town Advisory Board (TAB) meeting on **November 18, 2026** to protest the Phase 3 park design during public comment.
* **Significant Change Hearing Trigger (Condition 14):** Under Tentative Map Condition 14 and County Advisory Comment A-3, *"any significant change to approved plans, including but not limited to landscape and streetscape treatments in common areas, shall be subject to design review as a public hearing before the applicable Town Advisory Board and Planning Commission prior to staff-level action."* If Callaway attempts to fix comment L-2 by adding playground structures, or if the County rejects counsel's exemption memo and mandates a turf conversion plan, Comprehensive Planning will determine that the common-area character has materially changed, triggering a mandatory 8-to-12 week TAB and Planning Commission hearing cycle. Attempting to bypass this at the November 30 counter will cause Public Works to freeze the improvement plans.

---

## 4. STATUTORY ENTITLEMENT RUNWAY: NRS 278.360 SUCCESSIVE-MAP CLOCK

In an email dated October 26, 2026, Silver Butte Title Officer Neil Petrosyan advised Garrett that under NRS 278.360, the tentative map runs for 4 years to 03/14/2026 plus a statutory 2-year extension to 03/14/2028, telling Garrett: *"You've got plenty of runway... I wouldn't sweat the December recordation date."*

### This Advice is Legally Defective under Nevada Law
1. **Four-Year Clock Applies Only to Map 1:** Under NRS 278.360(1)(a), the 4-year clock applies ONLY to the presentation of the first final map in a series.
2. **Two-Year Successive Final Map Clock:** For all successive final maps, NRS 278.360(1)(b) establishes a strict **TWO-YEAR** clock running from the date of recordation of the immediately preceding map:  
   *"Each successive final map in the same series must be presented within two (2) years after the date on which the immediately preceding final map is recorded. Failure to timely present a map terminates all proceedings relating to the subdivision."*
3. **Operative Governing Deadline:** The Phase 1 & 2 Final Map was recorded on **DECEMBER 23, 2024** (Book 175, Page 60, Instrument No. 20241223-0004421). Therefore, the statutory presentation deadline for the Phase 3 Final Map (FM-26-100290) is **DECEMBER 23, 2026**.
4. **Jurisdictional Extension Mechanism:** In Comprehensive Planning's letter of December 30, 2024 (signed by Principal Planner Odette Marchetti), the County rejected Callaway's premature extension application because NRS 278.360 permits an extension **ONLY upon written application filed after the applicable presentation period has expired**. The entitlement is fully alive through 12/23/2026, but will terminate if the successive map is not presented or an extension formally filed upon expiration.

---

## 5. EXHAUSTIVE DISCIPLINE-BY-DISCIPLINE AUDIT OF THE RESUBMITTAL TRACKER

### 5.1 Utilities Discipline (Comments U-1 through U-5, A-1, A-4)
* **U-2 / A-4 (Expired Sanitary Sewer Capacity Confirmation) — CRITICAL HARD GATE:** CCWRD Capacity Confirmation CCWRD-SCC-2025-1187 (15,000 gpd average daily flow for 60 lots) was issued on September 30, 2025 with an express one-year validity period. Paragraph 3 explicitly states: *"This capacity confirmation... expires on 09/30/2026. Expired confirmations require re-review of downstream conditions and reissuance before plan approval."* As of today (10/31/2026), the sewer confirmation is **EXPIRED**. Public Works cannot approve improvement plans without current capacity confirmations from all purveyors. CCWRD re-review takes 15 to 20 business days. Water will-serve (LVVWD-WS-2026-3341, issued 07/22/2026) is active and valid.
* **U-1 / U-5 / A-1 (Recorded North Boundary Dry Utility Easement & Joint Trench):** A 20-foot-wide dry utility easement was granted on the recorded Phase 1 & 2 map (Book 175, Page 60) along the entire 2,649.67 LF north boundary of Phase 3 in favor of NV Energy, Southwest Gas, CenturyLink, and Cox. Proposed joint trench JT-A is designed at a 6-foot southerly offset, while civil storm drain Line A (36" to 60" RCP) runs at a 10-foot offset. This creates a longitudinal corridor co-location. Civil Sheet C-1 must cross-reference composite plan DU-1/DU-2, show joint trench alignments on C-8, and demonstrate written crossing/parallel clearance from all four utility grantees. Advisory A-1 notes that easement vacation would require utility joinder and a 12-week process; redesign within project limits is required.
* **U-3 (Sewer Profiles):** Rim and invert elevations, pipe sizes, and slopes must be added for all manholes on wet utility plans.
* **U-4 (Water/Sewer Separation):** Call out 10-ft horizontal and 18-inch vertical clearances at Sta. 3+15 and 7+90 of Desert Sage Parkway per Southern Nevada Uniform Design and Construction Standards.

### 5.2 Fire Access Discipline (Comments F-1 through F-4)
* **F-1 (Permanent Second Point of Access) — CRITICAL HARD GATE:** Current Street and Fire Access Plan FA-1 (and C-2) shows only a **SINGLE** permanent point of access to Windmill Lane at Sta. 22+80 (Keynote 1). Keynote 4 depicts the temporary construction stub connecting north to the Phase 2 loop. In CCFD approval FPB-2023-0417 (dated 06/12/2023, Capt. Emmett Roark), CCFD approved this stub for Phase 2 TEMPORARILY, stating: *"Upon commencement of Phase 3 development, the temporary secondary access route across Phase 3 shall be relinquished. The permanent Phase 3 buildout condition shall require a separate second point of access designed and approved to current CCFD standards. Reliance on this temporary approval to satisfy Phase 3 buildout access is not authorized."* Plan FA-1 violates this explicit mandate. Sundial must coordinate an emergency access connection with Capt. Roark and redesign C-2/FA-1 before resubmittal.
* **F-2 (Cul-de-sac Radii):** East-limit cul-de-sacs at Yucca Court and Cholla Court show 15-ft inside curb radii against CCFD's 45-ft inside turning radius template. Pavement transitions must be revised.
* **F-3 & F-4 (Hydrants & Fire Lanes):** Verify 500-ft hydrant spacing and 250-ft distance to farthest lot corners; add "NO PARKING — FIRE LANE" signage plan on streets under 32 ft width and along Parcel A park frontage.

### 5.3 Mapping & Survey Discipline (Comments M-1 through M-7)
* **M-4 (Schedule B Title Exceptions):** Silver Butte Title Report SBT-2026-04188 (effective 07/01/2026) is valid through 01/01/2027 (within 6 months). However, Special Exceptions 4(a), 4(b), 7 (1978 NV Energy 10-ft easement), and 8 (1989 LVVWD water easement) have not been plotted on final map checkprint FM-26-100290. They must be plotted with recording references.
* **M-3 (Basis of Bearings Reconciliation):** Sheet 1 of FM-26-100290 cites Basis of Bearings as N 00°02'18" W (West line of SW 1/4 Sec 27), whereas recorded Phase 1 & 2 map (Book 175, Page 60) cites N 89°57'42" E (South line of SW 1/4 Sec 27). This discrepancy must be reconciled.
* **M-5 (Owner's Dedication Certificate):** Callaway must provide authorized corporate signatory and current Nevada statutory notary acknowledgment block.
* **M-6 & M-7 (Agency Certificates & Closure):** Update spacing for County Surveyor, Zoning, DWR, and SNHD certificate blocks; complete lot closure sheets meeting Land Surveyor's Manual precision standards.

### 5.4 Grading & Drainage Discipline (Comments G-1 through G-8)
* **G-8 / A-5 (NDEP Stormwater Permit NVR100000) — CRITICAL REGULATORY GATE:** Public Works cited the complete omission of an Erosion and Sediment Control (ESC) plan. Tracker Item 10 incorrectly assumed coverage existed under original NOI NDEP-NVR-2022-1188. Inspection of NDEP records reveals that Sundial filed, and NDEP accepted, a Notice of Termination (NDEP-NOT-2025-0442) on March 24, 2025 for the entire 100 acres of Phases 1 & 2. NDEP's acknowledgment letter explicitly states: *"If any portion of the acreage is subsequently re-disturbed by earth-moving activity of one acre or more, a new Notice of Intent for coverage under NVR100000 shall be submitted to NDEP prior to commencement of that activity."* Phase 3 has **NO ACTIVE NVR100000 PERMIT**. A stand-alone ESC sheet must be prepared, and a new NOI submitted to NDEP to obtain an authorization tracking number before grading permits can issue.
* **G-5 (Storm Drain Cover at Sta. 4+80):** Pipe cover scales at 2.6 ft against the 3.0 ft minimum requirement for Class III RCP; profile must be regraded.
* **G-6 (Gutter Spread Violation):** Gutter spread at Windmill Ln. / Desert Sage Pkwy. sag point exceeds half-street width; inlet spacing must be redesigned.
* **G-3 / G-4 (Detention Sizing & Emergency Spillway):** Reconcile C-9 basin summary block with District-accepted 6.4 ac-ft allocation; size emergency spillway riprap apron per RFCD manual.
* **G-2 & G-7 (Offsite Contours & Construction Stub Removal):** Extend 1-ft contours 50 ft offsite on C-4–C-7; add detail for removal of temporary construction stub, invert matching, and Phase 2 pavement restoration.

---

## 6. REALISTIC TWO-STAGE SCHEDULE & RECONCILED PROJECT MILESTONES

Attempting to rush an uncoordinated resubmittal by November 30, 2026 is technically impossible and procedurally suicidal. Sundial proposes a professional, phased schedule that addresses all precedent technical gates, maintains regulatory credibility, and anchors Callaway's entitlement with absolute legal safety.

| Milestone Date | Activity / Deliverable | Responsible Lead | Governing Significance |
| :--- | :--- | :--- | :--- |
| **11/02/2026** | CCWRD Sewer Capacity Renewal & NDEP New NOI Filing | Max Braddock (Sundial) / Callaway | Initiate 15-20 day agency review clocks for sewer and stormwater |
| **11/06/2026** | CCFD Coordination Call with Capt. Roark (F-1) | Max Braddock / Priya Sarwal | Lock in permanent secondary access alignment on Sheet C-2 / FA-1 |
| **11/13/2026** | Title Plot, Civil Engineering Redesign & L-4 Set | Sundial Survey / Civil / Ocotillo | Resolve dry utility clashes, G-5 cover, G-6 spread, M-4 title exceptions |
| **11/18/2026** | Enterprise TAB Regular Meeting | Enterprise TAB / Callaway / HOA | HOA public comment on park turf/amenities; monitor staff direction |
| **11/25/2026** | Internal Comprehensive QA/QC Back-Check | Priya Sarwal / Kessler / Braddock | Verify cross-discipline harmony across all 9 Civil, 4 Landscape, and Map sheets |
| **12/15/2026** | Phase 3 Formal Resubmittal Transmitted to CC-PW | Sundial / Callaway Land Partners | Complete, fully coordinated resubmittal package with active sewer/NOI |
| **01/22/2027** | County Second-Round Plan Approval Target | Clark County Public Works | Standard 20-business-day review cycle yields clean, unconditioned approval |

*Final Map Presentation & Recordation Target: Submitting clean checkprints and certificate sets in mid-January 2027 allows routing through County Surveyor, Zoning, DWR, and SNHD, targeting final map recordation in mid-to-late February 2027. To ensure zero entitlement exposure, Callaway's land-use counsel should file a protective written extension request under NRS 278.360 with Comprehensive Planning on December 24, 2026 (the day immediately following expiration of the base two-year presentation period).*

---

## 7. MANDATORY ACTION CHECKLIST FOR CALLAWAY LAND PARTNERS & DESIGN TEAM

The following sequential actions must be authorized and executed starting Monday, November 2, 2026:
1. **Authorize CCWRD Sewer Renewal Request (Monday 11/02):** Execute formal written request to Clark County Water Reclamation District (reference CCWRD-SCC-2025-1187) requesting re-issuance of sanitary sewer capacity confirmation for Phase 3 (60 lots / 15,000 gpd).
2. **File New NDEP NOI under General Permit NVR100000 (Monday 11/02):** Prepare and submit initial Notice of Intent to NDEP Bureau of Water Pollution Control covering the 40.0-acre Phase 3 parcel to secure an active authorization tracking number for the stand-alone ESC sheet (G-8).
3. **CCFD Fire Access Alignment Conference (Target 11/06):** Hold technical coordination conference with Capt. Emmett Roark (CCFD Fire Prevention Bureau) to formalize the permanent secondary access connection on Sheet C-2/FA-1.
4. **Retract Exemption Argument; Adopt Functional Playground Classification (L-2/L-3):** Direct Ocotillo Landscape Studio to revise Sheet L-3 by delineating a dedicated 4,000–5,000 sf functional playground area with slides, swings, and climbing structures (satisfying SNWA Bulletin Section 3.1) and converting the remaining 13,000+ sf of passive lawn to high-efficiency desert landscape. This resolves comment L-2, achieves amenity parity with Phase 1/2, neutralizes the HOA's planned TAB protest, and protects Callaway from severe water-waste enforcement.
5. **Alternative Standards Coordination for L-4 Trees (Ocotillo / Sundial):** Lay out the revised 208 street tree locations against composite plan DU-1/DU-2 to verify zero physical clashes with joint trench JT-A, transformer pads TX-1 through TX-5, and Section 30.52.025 sight triangles.
6. **Reissue Sealed Engineer's Estimate & Update Resubmittal Tracker:** Sundial to update and re-seal the Engineer's Estimate reflecting revised Section 6 landscape quantities ($5,445,000–$5,452,000 bonded basis), transmit to Callaway's surety broker, and update all 30 Tracker items.
7. **Title & Survey Reconciliation:** Sundial Survey to plot Schedule B Exceptions 4(a), 4(b), 7, and 8 on FM-26-100290, reconcile Basis of Bearings with Book 175, Page 60, and obtain Callaway's authorized signatory for the Owner's Certificate.

---

Respectfully submitted,

**Max Braddock**  
Max Braddock, Project Manager  
Sundial Engineering & Survey  
mbraddock@sundialensv.com | (702) 555-0144 direct  

cc:  
* Jonathan R. Kessler, PE, Principal-in-Charge, Sundial Engineering & Survey (NV PE #14203)  
* Priya Sarwal, Senior Civil QC Reviewer, Sundial Engineering & Survey  
* Bea Cortland, PLA, Principal, Ocotillo Landscape Studio (NV LA #742)  
* Adrienne Vogel, Esq., Vogel & Marsh LLP (Counsel to Callaway Land Partners)  
* Project File 2201-03 (Desert Sage Ranch Phase 3 — Correspondence & Quality Records)
"""
    with open(md_path, "w") as f:
        f.write(content)

if __name__ == "__main__":
    build_full_memo()
