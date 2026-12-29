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
    tcMar = parse_xml(f'<w:tcMar {nsdecls("w")}><w:top w:w="{top}" w:type="dxa"/><w:bottom w:w="{bottom}" w:type="dxa"/><w:left w:w="{left}" w:type="dxa"/><w:right w:w="{right}" w:type="dxa"/></w:tcMar>')
    tcPr.append(tcMar)

def create_document():
    doc = docx.Document()
    
    # Page setup
    for section in doc.sections:
        section.top_margin = Inches(0.85)
        section.bottom_margin = Inches(0.85)
        section.left_margin = Inches(0.85)
        section.right_margin = Inches(0.85)
        section.page_width = Inches(8.5)
        section.page_height = Inches(11.0)
        
    # Set default style font
    style = doc.styles['Normal']
    font = style.font
    font.name = 'Calibri'
    font.size = Pt(11)
    font.color.rgb = RGBColor(0x22, 0x22, 0x22)
    style.paragraph_format.line_spacing = 1.15
    style.paragraph_format.space_after = Pt(4)

    # Colors
    NAVY = RGBColor(0x00, 0x33, 0x66)
    DARK_GRAY = RGBColor(0x33, 0x33, 0x33)
    SLATE = RGBColor(0x55, 0x55, 0x55)
    BLACK = RGBColor(0x11, 0x11, 0x11)
    
    # Letterhead / Header
    p_lh1 = doc.add_paragraph()
    p_lh1.paragraph_format.space_after = Pt(1)
    r_lh1 = p_lh1.add_run("ALLENIOM UTILITIES — DER PROGRAM OFFICE")
    r_lh1.bold = True
    r_lh1.font.size = Pt(13)
    r_lh1.font.color.rgb = NAVY
    
    p_lh2 = doc.add_paragraph()
    p_lh2.paragraph_format.space_after = Pt(14)
    r_lh2 = p_lh2.add_run("4200 Veldmere Boulevard, Halston, Alleron 01HA  ·  (612) 555-0100  ·  der.program@alleniom.com")
    r_lh2.font.size = Pt(9.5)
    r_lh2.font.color.rgb = SLATE

    # Document Reference / Metadata Block
    meta_table = doc.add_table(rows=6, cols=2)
    meta_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    meta_table.autofit = False
    
    col_widths = [Inches(1.8), Inches(4.8)]
    
    metadata = [
        ("Date:", "July 14, 2025"),
        ("To:", "Peter Ashford, Director of Project Development\nNorthline Renewables LLC\n1840 Ferngate Parkway, Suite 210, Halston, Alleron 02HA\npeter.ashford@northlinerenewables.com  ·  (612) 555-1826"),
        ("From:", "Alleniom Utilities — DER Program Office\n(in coordination with Distribution Planning & Interconnection Studies)"),
        ("Subject:", "Written Response to Pre-Application Request — Feeder ALN-108 Capacity Confirmation (Elderpine Substation Area / Proposed 3.0 MW Elderpine Solar I)"),
        ("Case Reference:", "OpenProject Work Package #44 / Tasking Memo Ref §3.7 (Feeder ALN-108 Pre-Application Request)"),
        ("Tracking Posture:", "Formal Written Determination Issued; Follow-Up Map Maintenance Logged; Case Closed")
    ]
    
    for row_idx, (label, val) in enumerate(metadata):
        row = meta_table.rows[row_idx]
        cell_lbl, cell_val = row.cells[0], row.cells[1]
        
        cell_lbl.width = col_widths[0]
        cell_val.width = col_widths[1]
        
        p_l = cell_lbl.paragraphs[0]
        p_l.paragraph_format.space_after = Pt(2)
        p_l.paragraph_format.space_before = Pt(2)
        r_l = p_l.add_run(label)
        r_l.bold = True
        r_l.font.size = Pt(10)
        r_l.font.color.rgb = NAVY
        
        p_v = cell_val.paragraphs[0]
        p_v.paragraph_format.space_after = Pt(2)
        p_v.paragraph_format.space_before = Pt(2)
        r_v = p_v.add_run(val)
        r_v.font.size = Pt(10)
        r_v.font.color.rgb = BLACK
        
        set_cell_background(cell_lbl, "F4F6F9")
        set_cell_background(cell_val, "FAFAFA")
        set_cell_margins(cell_lbl, top=60, bottom=60, left=100, right=100)
        set_cell_margins(cell_val, top=60, bottom=60, left=100, right=100)

    p_div = doc.add_paragraph()
    p_div.paragraph_format.space_before = Pt(8)
    p_div.paragraph_format.space_after = Pt(8)
    r_div = p_div.add_run("_________________________________________________________________________________")
    r_div.font.color.rgb = RGBColor(0xCC, 0xCC, 0xCC)

    def add_heading_1(text):
        h = doc.add_paragraph()
        h.paragraph_format.space_before = Pt(14)
        h.paragraph_format.space_after = Pt(4)
        h.paragraph_format.keep_with_next = True
        r = h.add_run(text)
        r.bold = True
        r.font.size = Pt(12.5)
        r.font.color.rgb = NAVY
        return h

    def add_heading_2(text):
        h = doc.add_paragraph()
        h.paragraph_format.space_before = Pt(10)
        h.paragraph_format.space_after = Pt(3)
        h.paragraph_format.keep_with_next = True
        r = h.add_run(text)
        r.bold = True
        r.font.size = Pt(11)
        r.font.color.rgb = DARK_GRAY
        return h

    # Section 1
    add_heading_1("1. Executive Summary & Definitive Determination")
    
    p = doc.add_paragraph()
    p.add_run("The DER Program Office of Alleniom Utilities, in close coordination with Distribution Planning and Interconnection Studies, has completed its formal technical review of the pre-application request submitted by Northline Renewables LLC (\"Northline\") dated ")
    r_bold = p.add_run("July 2, 2025")
    r_bold.bold = True
    p.add_run(". Northline's request seeks written confirmation of currently available hosting capacity for a proposed ")
    p.add_run("3.0 MW-AC (approx. 3.9 MW-DC) pure-generation photovoltaic facility").bold = True
    p.add_run(" (working title: ")
    p.add_run("Elderpine Solar I").italic = True
    p.add_run(") sited in the Elderpine substation service area, with an intended point of interconnection (POI) on ")
    p.add_run("Feeder ALN-108").bold = True
    p.add_run(" at nominal 13.2 kV.")

    p2 = doc.add_paragraph()
    p2.add_run("Northline's request expressly relied upon the published Alleniom Utilities Feeder Hosting Capacity Map (Document No. HCM-2024-Q2, publication date ")
    p2.add_run("05/15/2024").bold = True
    p2.add_run("), which reflects ")
    p2.add_run("3.0 MW").bold = True
    p2.add_run(" of published available capacity for Feeder ALN-108 based on an underlying planning study dated April 2024. Northline noted that its project was deliberately scoped at nameplate 3.0 MW so as to sit precisely at the published headroom figure without exceeding it.")

    # Callout box for Definitive Determination
    callout = doc.add_table(rows=1, cols=1)
    callout.alignment = WD_TABLE_ALIGNMENT.CENTER
    callout.autofit = False
    c_cell = callout.rows[0].cells[0]
    c_cell.width = Inches(6.6)
    set_cell_background(c_cell, "EBF3FA")
    set_cell_margins(c_cell, top=140, bottom=140, left=200, right=200)
    
    cp = c_cell.paragraphs[0]
    cp.paragraph_format.space_after = Pt(2)
    cp.paragraph_format.space_before = Pt(2)
    c_run1 = cp.add_run("FORMAL PROGRAM DETERMINATION: CAPACITY CALL — DENIED AT 3.0 MW\n")
    c_run1.bold = True
    c_run1.font.size = Pt(11)
    c_run1.font.color.rgb = NAVY
    
    c_run2 = cp.add_run(
        "1. Written Confirmation of 3.0 MW Available Capacity: DENIED (UNAVAILABLE).\n"
        "Alleniom Utilities cannot confirm 3.0 MW of available capacity on Feeder ALN-108. The published 3.0 MW figure from the 05/15/2024 Hosting Capacity Map does NOT reflect subsequent higher-queued interconnection applications that have encumbered feeder headroom.\n\n"
        "2. Current Available Net Headroom as of July 14, 2025: EXACTLY 0.8 MW (800 kW).\n"
        "As determined against the Active Queue Report of record at July 14, 2025, exactly 2.2 MW of cumulative generation capacity has been queued on Feeder ALN-108 across two active, higher-priority applications since the baseline study: 1.2 MW (PXA-2024-0231) and 1.0 MW (PXA-2025-0044). Straight-line nameplate netting against the 3.0 MW baseline leaves only 0.8 MW of unallocated headroom.\n\n"
        "3. Requested 3.0 MW Interconnection Posture: DEFICIT OF 2.2 MW.\n"
        "A 3.0 MW pure-generation interconnection request on Feeder ALN-108 would exceed current available feeder headroom by 2.2 MW (or 275% over capacity), necessitating significant distribution system reinforcements, thermal/voltage upgrades, and a mandatory Detailed System Impact Study."
    )
    c_run2.font.size = Pt(10)
    c_run2.font.color.rgb = BLACK

    # Section 2
    add_heading_1("2. Regulatory & Procedural Context")
    p = doc.add_paragraph()
    p.add_run("This written response is issued pursuant to the Alleron Public Utilities Commission (APUC) Electric Tariff, Volume III, Section 12 (Interconnection Provisions), the Alleniom DER Interconnection Standard (DIS-01 Rev 4), and the internal program directives governing the DER Program Backlog Review. Specifically:")
    
    bullets = [
        ("Internal Directive DIR-2025-0627 & Tasking Memo (07/01/2025): ", "Issued by Dana Whitcomb, Vice President of Distribution Operations, and operationalized by Harriet Ngoyi, Director of Regulatory Affairs. Section 3.7 of the tasking memo explicitly tasks the DER Program Manager: \"Hosting-capacity corrections. Before any capacity figure from the published hosting-capacity map is communicated externally, confirm that the figure reflects the current state of the affected feeder. A priority refresh is to be requested from Distribution Planning under the published refresh-prioritization criteria.\""),
        ("Tariff-Defensible Ground Rules: ", "The directive mandates that every determination issued by the Program Office must be fully tariff-defensible on the face of the file, supported by governing standards and verified records as they stand at the July 14, 2025 anchor date."),
        ("Timeliness Relative to External Milestones: ", "This response is completed and transmitted on July 14, 2025, well in advance of the August 15, 2025 Alleron Municipal League (AML) formal response deadline and the September 10, 2025 APUC Energy Resources Division program briefing (Docket APUC-2025-ER-014). Resolving pre-application inquiries accurately prevents prospective developers from submitting unviable applications that would exacerbate queue congestion.")
    ]
    for b_title, b_text in bullets:
        bp = doc.add_paragraph(style='List Bullet')
        bp.paragraph_format.space_after = Pt(3)
        r_bt = bp.add_run(b_title)
        r_bt.bold = True
        bp.add_run(b_text)

    # Section 3
    add_heading_1("3. Comprehensive Feeder Queue Audit & Net Headroom Calculation")
    p = doc.add_paragraph()
    p.add_run("To establish the true technical headroom on Feeder ALN-108, the DER Program Office conducted a complete audit of the DER Program records as of July 14, 2025, cross-referencing the Active Queue Report, the On-Hold Queue Report, the Existing-DER Register Extract, the Withdrawal Notice Log, and Distribution Planning records.")

    add_heading_2("3.1 Feeder ALN-108 Baseline & Prior Study Accounting")
    p = doc.add_paragraph()
    p.add_run("Per the published Feeder Hosting Capacity Map (HCM-2024-Q2, 05/15/2024), Feeder ALN-108 is a 13.2 kV radial distribution feeder originating from the Elderpine Substation, classified under the ")
    p.add_run("Pure Generation").bold = True
    p.add_run(" DER category. The published available capacity of record is ")
    p.add_run("3.0 MW").bold = True
    p.add_run(", based on the last completed distribution planning study of record dated ")
    p.add_run("April 2024").bold = True
    p.add_run(".")

    p_base = doc.add_paragraph()
    p_base.add_run("An examination of the Active Queue Report as of July 14, 2025 reveals four (4) active projects assigned to Feeder ALN-108, categorized by their relationship to the April 2024 study baseline:")

    # Table of ALN-108 Projects
    q_table = doc.add_table(rows=5, cols=6)
    q_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    q_table.autofit = False
    
    t_widths = [Inches(1.1), Inches(1.5), Inches(1.3), Inches(0.8), Inches(0.9), Inches(1.0)]
    headers = ["Project ID", "Customer of Record", "Site Name", "Capacity", "Queue Date", "Queue Status"]
    
    hdr_row = q_table.rows[0]
    for c_idx, h_text in enumerate(headers):
        cell = hdr_row.cells[c_idx]
        cell.width = t_widths[c_idx]
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(3)
        p.paragraph_format.space_after = Pt(3)
        r = p.add_run(h_text)
        r.bold = True
        r.font.size = Pt(9.5)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        set_cell_background(cell, "003366")
        set_cell_margins(cell, top=80, bottom=80, left=80, right=80)

    q_data = [
        ("PXA-2023-0894", "Ravenford Data Services", "Ravenford Campus Rooftop PV", "1.1 MW", "11/20/2023", "ISA executed (In Baseline)"),
        ("PXA-2024-0091", "Fenwyn Industries Corp", "Fenwyn Facility 3 Array", "690 kW", "04/03/2024", "construction (In Baseline)"),
        ("PXA-2024-0231", "Grantwyck Solar LLC", "Grantwyck ALN-108 Field Solar", "1.2 MW", "09/18/2024", "system impact study (Post-Pub Queue)"),
        ("PXA-2025-0044", "Cindermere Renewables LLC", "Cindermere Feeder Site A", "1.0 MW", "02/06/2025", "technical screening (Post-Pub Queue)")
    ]

    for r_idx, row_data in enumerate(q_data):
        row = q_table.rows[r_idx + 1]
        for c_idx, val in enumerate(row_data):
            cell = row.cells[c_idx]
            cell.width = t_widths[c_idx]
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            r = p.add_run(val)
            r.font.size = Pt(9)
            if c_idx == 0:
                r.bold = True
            bg = "F4F6F9" if r_idx % 2 == 1 else "FFFFFF"
            set_cell_background(cell, bg)
            set_cell_margins(cell, top=60, bottom=60, left=80, right=80)

    p_note = doc.add_paragraph()
    p_note.paragraph_format.space_before = Pt(4)
    p_note.add_run("Note on Baseline Encumbrances: ").bold = True
    p_note.add_run("Projects PXA-2023-0894 (1.1 MW, queued 11/20/2023) and PXA-2024-0091 (690 kW, queued 04/03/2024) were queued prior to the April 2024 planning study of record. Under Alleniom Distribution Planning methodology, pre-baseline active applications, executed ISAs, and existing interconnected generation are fully incorporated into the baseline power-flow models (thermal, voltage, and protection screens) that established the 3.0 MW published available figure. They do not represent post-publication netting against the 3.0 MW headroom.")

    add_heading_2("3.2 Post-Publication Queue Encumbrances & Chronological Progression")
    p = doc.add_paragraph()
    p.add_run("The front matter of the published Hosting Capacity Map (HCM-2024-Q2, Applicability Note) expressly provides: ")
    p.add_run("\"Published values do not reflect interconnection queue activity recorded after the publication date; the active-queue register maintained by the DER Program Office is the record of that activity. A pre-application capacity response is prepared against the published value as adjusted for queue entries added since publication.\"").italic = True

    p_steps = doc.add_paragraph()
    p_steps.add_run("Post-publication queue activity on Feeder ALN-108 progressed in two distinct chronological stages:")
    
    p_s1 = doc.add_paragraph(style='List Bullet')
    p_s1.add_run("Stage 1 — October 15, 2024 Interim Study (PLN-ALN-108-2024-10): ").bold = True
    p_s1.add_run("On 10/15/2024, Distribution Planning Engineer June Halloway issued an interim post-publication planning update following the queue entry of ")
    p_s1.add_run("PXA-2024-0231 (Grantwyck Solar LLC, 1.2 MW, queued 09/18/2024)").bold = True
    p_s1.add_run(". That study netted the 1.2 MW pure-generation request against the 3.0 MW baseline, establishing a temporary interim working figure of ")
    p_s1.add_run("1.8 MW").bold = True
    p_s1.add_run(" (3.0 MW − 1.2 MW). That document expressly cautioned that the figure reflected the state of the queue as of October 15, 2024 only, and would require reassessment upon subsequent queue activity.")

    p_s2 = doc.add_paragraph(style='List Bullet')
    p_s2.add_run("Stage 2 — February 6, 2025 Incremental Queue Addition (PXA-2025-0044): ").bold = True
    p_s2.add_run("On 02/06/2025, a second material pure-generation application was accepted and queued on Feeder ALN-108: ")
    p_s2.add_run("PXA-2025-0044 (Cindermere Renewables LLC, Cindermere Feeder Site A, 1.0 MW)").bold = True
    p_s2.add_run(", currently undergoing technical screening. This application further encumbers Feeder ALN-108 by exactly 1.0 MW.")

    # Mathematical Walkdown Table
    add_heading_2("3.3 Mathematical Net Headroom Walkdown as of July 14, 2025")
    p_calc = doc.add_paragraph()
    p_calc.add_run("Applying straight-line nameplate netting against the published capacity of record in accordance with Distribution Planning methodology yields the following definitive walkdown:")

    calc_table = doc.add_table(rows=5, cols=4)
    calc_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    calc_table.autofit = False
    
    c_widths = [Inches(3.2), Inches(1.1), Inches(1.1), Inches(1.2)]
    c_headers = ["Accounting Element / Project Description", "Capacity Impact", "Net Feeder Headroom", "Governing Source / Reference"]
    
    c_hdr_row = calc_table.rows[0]
    for c_idx, h_text in enumerate(c_headers):
        cell = c_hdr_row.cells[c_idx]
        cell.width = c_widths[c_idx]
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(3)
        p.paragraph_format.space_after = Pt(3)
        r = p.add_run(h_text)
        r.bold = True
        r.font.size = Pt(9.5)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        set_cell_background(cell, "003366")
        set_cell_margins(cell, top=80, bottom=80, left=80, right=80)

    calc_data = [
        ("Published Available Capacity Baseline (HCM-2024-Q2)", "—", "3.0 MW", "Hosting Capacity Map (05/15/2024)"),
        ("Less: Post-Publication Queue Entry #1\nPXA-2024-0231 (Grantwyck Solar LLC, Q: 09/18/2024)", "− 1.2 MW", "1.8 MW", "Active Queue R175; Study PLN-ALN-108-2024-10"),
        ("Less: Post-Publication Queue Entry #2\nPXA-2025-0044 (Cindermere Renewables LLC, Q: 02/06/2025)", "− 1.0 MW", "0.8 MW", "Active Queue R342 (2025-07-14 Report)"),
        ("CURRENT REMAINING AVAILABLE HEADROOM", "—", "0.8 MW (800 kW)", "DER Program Office Verified Figure")
    ]

    for r_idx, row_data in enumerate(calc_data):
        row = calc_table.rows[r_idx + 1]
        for c_idx, val in enumerate(row_data):
            cell = row.cells[c_idx]
            cell.width = c_widths[c_idx]
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            r = p.add_run(val)
            r.font.size = Pt(9.5)
            if r_idx == 3:
                r.bold = True
                set_cell_background(cell, "EBF3FA")
            else:
                bg = "F4F6F9" if r_idx % 2 == 1 else "FFFFFF"
                set_cell_background(cell, bg)
            set_cell_margins(cell, top=60, bottom=60, left=80, right=80)

    # Section 4
    add_heading_1("4. Technical Screening & Interconnection Implications for 3.0 MW Request")
    p = doc.add_paragraph()
    p.add_run("In response to Item 2 of Northline's request concerning known conditions, restrictions, or upgrade indications, the DER Program Office provides the following technical advisory based on governing standards DIS-01 Rev 4, DPS-07 Rev 2, TCS-02 Rev 1, and Tariff Section 12:")

    tech_items = [
        ("Screening Failure & Severe Capacity Overrun: ", 
         "A formal application for 3.0 MW on Feeder ALN-108 would immediately fail Fast-Track Initial Screening under DIS-01 §5, as the requested capacity (3.0 MW) exceeds remaining feeder headroom (0.8 MW) by 2.2 MW. Total queued and requested generation would reach 5.2 MW (including PXA-2023-0894, PXA-2024-0091, PXA-2024-0231, PXA-2025-0044, and Northline), substantially exceeding the circuit's thermal and voltage hosting limits."),
        ("Mandatory Study Process (Detailed System Impact Study): ", 
         "Because the request exceeds 1.0 MW (medium-scale commercial DER per Tariff §12.2(b)) and severely exceeds available headroom, it cannot be resolved through Supplemental Review (SRP-3 Rev 3). The project would be routed to the DER Planning Group for a full, formal Feeder System Impact Study (SIS) and Facilities Study, requiring execution of a study agreement and developer funding. The study would model reverse power flow, substation transformer backfeed, dynamic voltage regulation, and feeder protective relay coordination."),
        ("System Protection & Recloser Requirements (DPS-07 Rev 2 / DIS-01 Rev 4 / ERP-9): ", 
         "Under DIS-01 §5 Table 5-1 and Distribution Protection Standard DPS-07 §4.2, any pure-generation (pure-export) facility in Category 2 (1 MW – 5 MW) interconnected at 13.2 kV requires a utility-owned, three-phase, microprocessor-controlled Point of Interconnection (POI) automatic circuit recloser with ANSI 32 directional power elements, transfer trip (DTT) to the Elderpine substation breaker, and anti-islanding protection (see precedent determinations ER-11-2025-004 and ER-11-2025-009)."),
        ("SCADA Telemetry & Remote Terminal Unit Requirements (TCS-02 Rev 1): ", 
         "Under Telemetry and Communications Standard TCS-02 §3, in-scope commercial DER (≥500 kW) requires a dedicated utility-owned Remote Terminal Unit (RTU) at the POI communicating via DNP3 over cellular/fiber to the Alleniom System Operations Center (SOC). Active SOC telemetry verification is a mandatory prerequisite for Permission to Operate (PTO) under standing operating directives."),
        ("Utility Distribution Upgrades & Financial Responsibility: ", 
         "Distribution Planning anticipates that connecting an additional 3.0 MW on Feeder ALN-108 would trigger distribution conductor reconductoring (or 3-phase extension), line voltage regulator additions or controller retrofits, substation transformer reverse-power protection upgrades, and direct transfer trip (DTT) telecommunications. Under Tariff Section 12, all interconnection facilities and distribution system upgrade costs are the sole financial responsibility of the interconnecting customer.")
    ]
    for t_title, t_desc in tech_items:
        tp = doc.add_paragraph(style='List Bullet')
        tp.paragraph_format.space_after = Pt(3)
        tp.add_run(t_title).bold = True
        tp.add_run(t_desc)

    # Section 5
    add_heading_1("5. Guidance, Recommended Developer Alternatives & Next Steps")
    p = doc.add_paragraph()
    p.add_run("Northline Renewables is advised of three practical development pathways, in order of feasibility:")

    alt_items = [
        ("Option A: Downsize Project to Align with Stated Headroom (0.8 MW-AC / ≤800 kW): ", 
         "If Northline's primary development objective is to obtain rapid fast-track interconnection with minimal utility system upgrade costs, Northline may downsize the Elderpine Solar I inverter nameplate rating to not exceed 800 kW-AC (0.8 MW). An 800 kW request would fully absorb the remaining 0.8 MW headroom without exceeding circuit capacity, significantly reducing study cycle times and network reinforcement costs."),
        ("Option B: Proceed with 3.0 MW Application Subject to Detailed Studies & Upgrades: ", 
         "Northline may submit a formal interconnection application at the full 3.0 MW rating pursuant to Tariff §12.3. Northline must acknowledge in advance that the project will enter the SIS study queue behind PXA-2024-0231 and PXA-2025-0044, will require a complete Feeder System Impact Study and Facilities Study, and will be contingent on the developer funding all required utility distribution network reinforcements and POI equipment."),
        ("Option C: Alternative Geographic Siting / Feeder Interconnection: ", 
         "Northline may explore alternative feeder segments within the Elderpine substation service area that retain substantial published pure-generation available headroom on the current Hosting Capacity Map, such as Feeder ALN-097 (6.1 MW available) or Feeder ALN-103 (5.5 MW available). Pre-application capacity verification should be requested for those feeders prior to land acquisition or detailed design.")
    ]
    for a_title, a_desc in alt_items:
        ap = doc.add_paragraph(style='List Bullet')
        ap.paragraph_format.space_after = Pt(3)
        ap.add_run(a_title).bold = True
        ap.add_run(a_desc)

    p_dial = doc.add_paragraph()
    p_dial.paragraph_format.space_before = Pt(4)
    p_dial.add_run("Pre-Application Dialogue Meeting: ").bold = True
    p_dial.add_run("In response to Item 3 of Northline's request, the DER Program Office welcomes a pre-application technical dialogue meeting. Staff from Distribution Planning (June Halloway) and Interconnection Studies (Meera Vellanki) are available during the week of July 21–25, 2025. Please contact the Program Office at der.program@alleniom.com or (612) 555-0100 to coordinate schedules and agenda items.")

    # Section 6
    add_heading_1("6. Program Office Case Tracking Disposition & Map Maintenance Actions")
    p = doc.add_paragraph()
    p.add_run("In accordance with Program Manager Tasking Memo Ref §3.7 and standard operating procedures, the DER Program Office has formally logged the following actions in the program's case tracking system (OpenProject Work Package #44):")

    track_table = doc.add_table(rows=6, cols=3)
    track_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    track_table.autofit = False
    
    tr_widths = [Inches(1.8), Inches(1.6), Inches(3.2)]
    tr_headers = ["Case Tracking Field", "Recorded Posture / Value", "Operational Detail & Regulatory Basis"]
    
    tr_hdr_row = track_table.rows[0]
    for c_idx, h_text in enumerate(tr_headers):
        cell = tr_hdr_row.cells[c_idx]
        cell.width = tr_widths[c_idx]
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(3)
        p.paragraph_format.space_after = Pt(3)
        r = p.add_run(h_text)
        r.bold = True
        r.font.size = Pt(9.5)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        set_cell_background(cell, "003366")
        set_cell_margins(cell, top=80, bottom=80, left=80, right=80)

    tr_data = [
        ("Work Package ID & Subject", "WP #44\nALN-108 Pre-App Request", "Respond to Feeder ALN-108 pre-application request dated 07/02/2025 from Northline Renewables LLC."),
        ("Case Status & Progress", "Closed (100% Done)\n(Status ID: 12)", "Work package marked Closed. Written response finalized and filed in Correspondence store prior to League response deadline."),
        ("Formal Substantive Call", "DENIED at 3.0 MW;\nConfirmed Available: 0.8 MW", "Determined that published 3.0 MW map figure is outdated due to post-publication queue entries PXA-2024-0231 (1.2 MW) and PXA-2025-0044 (1.0 MW)."),
        ("Follow-Up Action #1:\nPriority Map Refresh", "Logged with Dist. Planning\n(Assignee: June Halloway)", "Formal request logged for Distribution Planning to conduct priority feeder re-study and update published capacity on HCM from 3.0 MW to 0.8 MW in Q3 refresh."),
        ("Follow-Up Action #2:\nPre-App Dialogue", "Logged for Developer\n(Assignee: Interconnection Studies)", "Pre-application technical conference offered for week of July 21–25, 2025 to discuss project downsizing (≤800 kW) or alternative feeders (ALN-097/103).")
    ]

    for r_idx, row_data in enumerate(tr_data):
        row = track_table.rows[r_idx + 1]
        for c_idx, val in enumerate(row_data):
            cell = row.cells[c_idx]
            cell.width = tr_widths[c_idx]
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            r = p.add_run(val)
            r.font.size = Pt(9)
            if c_idx == 0:
                r.bold = True
            bg = "F4F6F9" if r_idx % 2 == 1 else "FFFFFF"
            set_cell_background(cell, bg)
            set_cell_margins(cell, top=60, bottom=60, left=80, right=80)

    # Sign-off block
    p_sign = doc.add_paragraph()
    p_sign.paragraph_format.space_before = Pt(16)
    p_sign.paragraph_format.keep_with_next = True
    p_sign.add_run("Respectfully submitted on behalf of the DER Program Office,\n\n").bold = True
    p_sign.add_run(
        "DER Program Manager\n"
        "Alleniom Utilities — DER Program Office\n"
        "4200 Veldmere Boulevard, Halston, Alleron 01HA\n"
        "der.program@alleniom.com  ·  (612) 555-0100\n\n"
        "In concurrence with:\n"
        "June Halloway, Distribution Planning Engineer (june.halloway@alleniom.com)\n"
        "Meera Vellanki, Manager, Interconnection Studies (meera.vellanki@alleniom.com)\n"
        "Harriet Ngoyi, Director, Regulatory Affairs (harriet.ngoyi@alleniom.com)"
    )

    # Save to requested destination
    out_path = "/filesystem/ALN-108_PreApplication_Response.docx"
    doc.save(out_path)
    print(f"Document successfully created and saved at: {out_path}")

    # Also copy to Correspondence folder in document store if needed
    corr_path = "/filesystem/Correspondence/ALN-108_PreApplication_Response.docx"
    doc.save(corr_path)
    print(f"Document also filed in Correspondence folder at: {corr_path}")

if __name__ == "__main__":
    create_document()
