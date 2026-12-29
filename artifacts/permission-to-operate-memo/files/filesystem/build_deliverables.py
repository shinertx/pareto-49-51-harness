import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def set_cell_background(cell, hex_color):
    shading_elm = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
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

def set_table_borders(table, color="D3D3D3", sz="4", val="single"):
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

def build_memo():
    doc = docx.Document()

    # Set page margins: 1 inch all around
    sections = doc.sections
    for s in sections:
        s.top_margin = Inches(1.0)
        s.bottom_margin = Inches(1.0)
        s.left_margin = Inches(1.0)
        s.right_margin = Inches(1.0)

    # Base Styles
    normal_style = doc.styles['Normal']
    normal_style.font.name = 'Calibri'
    normal_style.font.size = Pt(11)
    normal_style.font.color.rgb = RGBColor(0x22, 0x22, 0x22)
    normal_style.paragraph_format.line_spacing = 1.15
    normal_style.paragraph_format.space_after = Pt(6)

    # Header / Utility Letterhead
    p_org = doc.add_paragraph()
    p_org.paragraph_format.space_after = Pt(2)
    run_org = p_org.add_run("ALLENIOM UTILITIES  ·  DER PROGRAM OFFICE")
    run_org.font.name = 'Calibri'
    run_org.font.size = Pt(14)
    run_org.font.bold = True
    run_org.font.color.rgb = RGBColor(0x00, 0x33, 0x66)

    p_sub = doc.add_paragraph()
    p_sub.paragraph_format.space_after = Pt(12)
    run_sub = p_sub.add_run("4200 Veldmere Boulevard, Halston, Alleron 01HA  ·  (612) 555-0100  ·  alleniom.com")
    run_sub.font.size = Pt(8.5)
    run_sub.font.color.rgb = RGBColor(0x66, 0x66, 0x66)

    # Horizontal Rule (Divider)
    p_div = doc.add_paragraph()
    p_div.paragraph_format.space_after = Pt(12)
    p_div_border = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="12" w:space="1" w:color="003366"/></w:pBdr>')
    p_div._p.get_or_add_pPr().append(p_div_border)

    # Title
    p_title = doc.add_paragraph()
    p_title.paragraph_format.space_after = Pt(14)
    run_title = p_title.add_run("TECHNICAL MEMORANDUM")
    run_title.font.size = Pt(16)
    run_title.font.bold = True
    run_title.font.color.rgb = RGBColor(0x00, 0x33, 0x66)

    # Memo Metadata Table
    meta_table = doc.add_table(rows=6, cols=2)
    meta_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    meta_table.autofit = False

    meta_data = [
        ("TO:", "Lena Kovalchuk, Shift Supervisor, System Operations Center (SOC)"),
        ("FROM:", "Reviewing Engineer (P.E.), DER Program Office, Alleniom Utilities"),
        ("DATE:", "July 14, 2025"),
        ("SUBJECT:", "Permission to Operate (PTO) Determination: Corwyn Office Complex PV (PXA-2023-0629)"),
        ("PROJECT ID:", "PXA-2023-0629  |  Feeder ALN-072 (13.2 kV)  |  Agreement: ISA-Corwyn-Office-Complex"),
        ("RECORD DATE:", "July 14, 2025 (Review anchored to record as it stands at 07/14/2025)")
    ]

    for row_idx, (label, val) in enumerate(meta_data):
        row = meta_table.rows[row_idx]
        cell_lbl, cell_val = row.cells[0], row.cells[1]
        cell_lbl.width = Inches(1.4)
        cell_val.width = Inches(5.1)
        
        p_lbl = cell_lbl.paragraphs[0]
        p_lbl.paragraph_format.space_after = Pt(2)
        r_lbl = p_lbl.add_run(label)
        r_lbl.font.bold = True
        r_lbl.font.size = Pt(10)
        r_lbl.font.color.rgb = RGBColor(0x00, 0x33, 0x66)
        
        p_val = cell_val.paragraphs[0]
        p_val.paragraph_format.space_after = Pt(2)
        r_val = p_val.add_run(val)
        r_val.font.size = Pt(10)
        if label == "SUBJECT:":
            r_val.font.bold = True

    set_table_borders(meta_table, color="CCCCCC", sz="4", val="single")

    # Divider below memo block
    p_div2 = doc.add_paragraph()
    p_div2.paragraph_format.space_before = Pt(8)
    p_div2.paragraph_format.space_after = Pt(12)
    p_div2_border = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="6" w:space="1" w:color="CCCCCC"/></w:pBdr>')
    p_div2._p.get_or_add_pPr().append(p_div2_border)

    def add_sec_heading(title_text):
        h = doc.add_paragraph()
        h.paragraph_format.space_before = Pt(14)
        h.paragraph_format.space_after = Pt(4)
        h.paragraph_format.keep_with_next = True
        run = h.add_run(title_text)
        run.font.name = 'Calibri'
        run.font.size = Pt(12.5)
        run.font.bold = True
        run.font.color.rgb = RGBColor(0x00, 0x33, 0x66)
        return h

    def add_sub_heading(title_text):
        h = doc.add_paragraph()
        h.paragraph_format.space_before = Pt(10)
        h.paragraph_format.space_after = Pt(2)
        h.paragraph_format.keep_with_next = True
        run = h.add_run(title_text)
        run.font.name = 'Calibri'
        run.font.size = Pt(11)
        run.font.bold = True
        run.font.color.rgb = RGBColor(0x33, 0x33, 0x33)
        return h

    # Section 1: Executive Determination
    add_sec_heading("1. EXECUTIVE DETERMINATION & CALL")
    
    p = doc.add_paragraph()
    r = p.add_run("DETERMINATION: PERMISSION TO OPERATE (PTO) CANNOT ISSUE ON 08/04/2025.")
    r.font.bold = True
    r.font.color.rgb = RGBColor(0xB2, 0x22, 0x22) # Firebrick red

    doc.add_paragraph(
        "In response to your inquiry regarding the written request submitted by Corwyn Realty Partners on 07/10/2025, "
        "the DER Program Office has completed an exhaustive engineering audit of the facility record for Corwyn Office "
        "Complex PV (Application PXA-2023-0629, Feeder ALN-072), as the record stands on July 14, 2025. "
        "The applicant has requested written Permission to Operate in parallel with Alleniom Utilities' 13.2 kV distribution "
        "system commencing August 4, 2025. "
    )
    doc.add_paragraph(
        "You are advised to HOLD Permission to Operate and NOT issue authorization for parallel operation on August 4, 2025. "
        "While substantial on-site physical construction and preliminary witness testing were completed during early July 2025, "
        "three (3) critical technical, monitoring, and protection compliance items on the record currently stand in the way of "
        "parallel operation under governing utility standards and the executed Interconnection Service Agreement (ISA). "
        "These deficiencies cannot be fully cured, re-engineered, tested, and validated by the Company prior to August 4, 2025. "
        "Consequently, issuing PTO on that date would violate Tariff Section 12, DIS-01 Rev 4, TCS-02 Rev 1, and DPS-07 Rev 2, "
        "and would compromise distribution system safety, operational visibility, and reliability on Feeder ALN-072."
    )

    # Section 2: Scope of Review & Exclusions
    add_sec_heading("2. SCOPE OF REVIEW & MATTERS UNDER SEPARATE REVIEW")
    doc.add_paragraph(
        "This memorandum sets forth the formal technical position of the DER Program Office based strictly on the record "
        "available as of July 14, 2025. In accordance with program governance directives, four (4) specific matters are "
        "under separate review by specialized engineering and planning groups and are expressly outside the scope of this memo:"
    )

    exclusions = [
        ("RTU & POI Recloser Installation & Commissioning:", "The physical installation, wiring, configuration, and site acceptance commissioning tests (DPS-07 §6.2 items 1–7; TCS-02 §3.6) of the Company-owned Remote Terminal Unit (RTU) and Point of Interconnection (POI) recloser at the site, which are under separate review and administration by SCADA/EMS Engineering (Marcus Deele) and Distribution Protection Engineering (N. Achterberg, P.E.)."),
        ("POI Recloser Protection Settings & Coordination Study:", "The POI recloser's specific protection settings and the distribution protection coordination study behind them, which were issued by Distribution Protection Engineering (N. Achterberg, P.E., issued 06/18/2025) and are maintained in specialized protection archives outside these program records."),
        ("Queue Administration & Position:", "The site's formal queue position, milestone tracking, and active queue posture (Application PXA-2023-0629, filed 07/11/2023), which are administered by Meera Vellanki (Manager, Interconnection Studies) under the weekly queue reports; and"),
        ("System Impact Study (SIS) & Conditions:", "The system impact study, feeder power-flow/thermal models, and any specific network conditions or constraints identified therein, which are maintained outside these records by Ivo Grantham's DER Planning Group.")
    ]

    for term, desc in exclusions:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Inches(0.25)
        p.paragraph_format.space_after = Pt(3)
        r_b = p.add_run(f"•  {term} ")
        r_b.font.bold = True
        p.add_run(desc)

    doc.add_paragraph(
        "Nothing else is under separate review. All other aspects of the facility's interconnection record—including ISA covenants, "
        "customer-side electrical and canopy design, certified equipment listings, witness testing records, auxiliary and control power supplies, "
        "telemetry point compliance, and AHJ inspection credentials—fall squarely within the scope of this evaluation."
    )

    # Section 3: Summary of Completed Record Milestones
    add_sec_heading("3. SUMMARY OF COMPLETED RECORD MILESTONES")
    doc.add_paragraph(
        "To provide a complete engineering baseline, the DER Program Office acknowledges that Corwyn Realty Partners and its "
        "contractors have achieved several major interconnection milestones required under ISA Article 6:"
    )

    milestones = [
        ("Executed Interconnection Service Agreement:", "Agreement ISA-Corwyn-Office-Complex was duly executed on 09/12/2024 by Dana Whitcomb (VP, Distribution Operations) and Nadia Ferreira-Holt (Director of Property Operations, Corwyn Realty Partners) for a 700 kW ac facility export on Feeder ALN-072."),
        ("Authority Having Jurisdiction (AHJ) Final Approval:", "The City of Wrenford Department of Inspections issued electrical permit WEP-25-0317 on 05/27/2025 to Brantley Electric Company. Chief Electrical Inspector Dolores Achebe conducted inspections on 06/03/2025 (underground conduit), 06/09/2025 (pads and ground ring), 06/16/2025 (canopy rough-in), and 06/23/2025 (equipment set), culminating in a Certificate of Final Approval issued on 07/02/2025 with zero corrections noted."),
        ("Utility Revenue Metering:", "Primary 13.2 kV revenue meter RM-0629 was set and tested by Alleniom Metering on 07/08/2025, with bidirectional delivered and received registers verified."),
        ("Inverter Equipment Certification:", "The five canopy-mounted Vexlar VX-140C inverters (140 kW ac, 480 V, 3-phase, firmware family 4.2 build 4.2.7) are listed in the body of the current Certified Equipment List (CEL-2025-Q2, Inverters tab, row 18, effective 09/16/2024 under UL 1741-SB). Manufacturer Certificate of Conformance VX-CC-25-0522 is on file."),
        ("On-Site Utility Witness Test:", "Under switching order DO-2025-0677, on-site witness testing was conducted on 07/08/2025 by witness engineer M. Halbrook, P.E. (AFE-1042) with S. Rennick (Commissioning Coordinator), K. Osei (Brantley Electric), and T. Lindgren (Vexlar Energy). Witness Test Record WT-0629-01 confirms that overvoltage (OV1/OV2), undervoltage (UV1/UV2), overfrequency (OF1/OF2), underfrequency (UF1/UF2), voltage/frequency ride-through, visible-break disconnects (AD-C1 to AD-C5), facility anti-islanding (0.39–0.46 s clearing vs 2.0 s limit at 608 kW export), and enter-service time delay (301–304 s vs 300 s minimum) all passed.")
    ]

    for term, desc in milestones:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Inches(0.25)
        p.paragraph_format.space_after = Pt(3)
        r_b = p.add_run(f"✓  {term} ")
        r_b.font.bold = True
        r_b.font.color.rgb = RGBColor(0x2E, 0x8B, 0x57) # SeaGreen
        p.add_run(desc)

    # Section 4: Detailed Analysis of Matters Standing in the Way
    add_sec_heading("4. DEFICIENCIES STANDING IN THE WAY OF PERMISSION TO OPERATE")
    doc.add_paragraph(
        "Notwithstanding the successfully completed field tests, our audit of the technical design schedules and equipment submittals "
        "identifies three (3) substantive non-compliances with governing standards and contract provisions that preclude issuing PTO on 08/04/2025. "
        "Each deficiency is detailed below with its technical basis, required remediation, responsible parties, and schedule feasibility."
    )

    # Item 1
    add_sub_heading("4.1 Item 1: Unresolved SCADA Telemetry Architecture & Inverter-Level Monitoring Deficiencies")
    doc.add_paragraph(
        "• What It Is: Non-compliance of the facility's monitoring and data communications architecture with utility telemetry mandates. "
        "The customer's submitted design routes inverter communication signals into a customer-owned, building-mounted data-acquisition system "
        "(DAS-1), with an unverified multi-drop RS-485 serial link (COM-RTU) routed to the utility RTU on the POI pole. The record lacks "
        "demonstration of individual per-inverter analog and status telemetry streaming continuously and reliably into the utility's SCADA display."
    )
    doc.add_paragraph(
        "• What It Rests On (Technical & Contractual Basis):\n"
        "  1. Telemetry & Communications Standard TCS-02 §6.1 mandates that where a DER facility comprises multiple inverter blocks, "
        "analog values (real power kW, reactive power kvar, voltage, current) and status points must be presented to Alleniom SCADA "
        "both individually per inverter block and as a facility total.\n"
        "  2. TCS-02 §5 establishes that live telemetry meeting all point mapping and refresh cadences (4-second analog update, Class 1/2 event reporting) "
        "is an absolute condition precedent to PTO, with no interim or conditional energization permitted.\n"
        "  3. ISA Article 7.2 and Exhibit B.3 explicitly state that customer monitoring cabinet DAS-1 is for customer convenience only and forms no part of "
        "the Company's telemetry system. The customer must make all raw inverter data points directly available to the utility RTU without intermediate "
        "filtering, latency, or dependency on third-party commercial cellular gateways."
    )
    doc.add_paragraph(
        "• What Has to Be Done About It and by Whom:\n"
        "  - Corwyn Realty Partners / Brantley Electric Company: Must reconfigure and terminate the dedicated RS-485 multi-drop communication bus "
        "(COM-RTU) directly into the utility RTU serial communication port; ensure proper Modbus RTU / DNP3 addressing for inverters INV-C1 through INV-C5; "
        "and eliminate any daisy-chain dependencies on the DAS-1 building cabinet.\n"
        "  - SCADA/EMS Engineering (Marcus Deele) & SOC: Must perform an end-to-end point-to-point re-test under TCS-02 §3.6 and §6.1, validating "
        "that all five discrete inverter real-power, reactive-power, voltage, and operational status points, as well as net POI export, display with valid "
        "quality flags on the SOC EMS console."
    )
    doc.add_paragraph(
        "• Feasibility of Completion Before 08/04/2025: NO. Re-terminating field communications wiring, revising point address registers, scheduling "
        "a dedicated SCADA test session with SOC and SCADA/EMS Engineering, and observing communications stability over a required 72-hour burn-in "
        "period requires a minimum of three to four weeks. Completion prior to August 4, 2025 is not achievable."
    )

    # Item 2
    add_sub_heading("4.2 Item 2: Inadequate Auxiliary Station Service UPS Battery Backup for the Utility RTU")
    doc.add_paragraph(
        "• What It Is: Insufficient autonomy and battery runtime of the uninterruptible power supply (UPS) feeding the Company's RTU enclosure. "
        "Drawing E-101 Rev C specifies an auxiliary power supply yielding only 5.5 hours of backup duration, leaving the RTU vulnerable to loss of "
        "SCADA visibility and alarm reporting during extended distribution feeder outages."
    )
    doc.add_paragraph(
        "• What It Rests On (Technical & Contractual Basis):\n"
        "  1. Telemetry & Communications Standard TCS-02 §3.1 and §3.3 dictate that the customer must provide a continuous, reliable station AC "
        "service backed by an online double-conversion UPS sized to sustain the utility RTU and communication transceivers for a minimum of "
        "eight (8.0) continuous hours following total loss of utility AC input.\n"
        "  2. Drawing E-101 Rev C (Sheet 'Equipment', tag PP-1, Circuit 1) explicitly specifies a 1.5 kVA online UPS with an internal battery capacity "
        "rated for only '5.5 h at the RTU load'—a direct 2.5-hour deficiency against utility engineering standards.\n"
        "  3. Corvane OL-1500R UPS engineering data sheet (Document OL1500R-DS Rev 4) confirms that the standard internal 4x12V 9Ah battery pack provides "
        "approximately 376 Wh of usable energy, which at the continuous 68 W RTU heater/modem/processor load cannot exceed 5.5 hours of autonomy without "
        "an external extended battery module."
    )
    doc.add_paragraph(
        "• What Has to Be Done About It and by Whom:\n"
        "  - Corwyn Realty Partners / Brantley Electric Company: Must procure, install, and wire an approved external battery module (Corvane OL-1500R-EBM) "
        "or an equivalent industrial-grade DC battery backup cabinet within or adjacent to the utility RTU pole enclosure, expanding total battery runtime "
        "to ≥ 8.0 hours under full load. The contractor must submit revised load calculations and manufacturer specification cut sheets to the DER Program Office.\n"
        "  - SCADA/EMS Engineering (Marcus Deele) / DER Field Engineering: Must inspect the physical battery installation, verify enclosure environmental ratings, "
        "and witness a loss-of-AC source transfer and discharge test."
    )
    doc.add_paragraph(
        "• Feasibility of Completion Before 08/04/2025: NO. Supply Chain records and equipment vendor lead times for specialized outdoor-rated extended battery "
        "modules currently average 3 to 5 weeks. Physical installation, battery commissioning, and utility inspection cannot be executed prior to August 4, 2025."
    )

    # Item 3
    add_sub_heading("4.3 Item 3: Missing Zero-Sequence Overvoltage (3V0 / 59N) Effective Grounding Assessment for Transformer T-1")
    doc.add_paragraph(
        "• What It Is: Absence on the record of an approved zero-sequence overvoltage (3V0 / ANSI 59N) and distribution transformer effective grounding "
        "engineering evaluation. Step-up transformer T-1 is a 750 kVA, 13.2 kV grounded wye to 480Y/277 V pad-mounted liquid-filled unit connected to "
        "suburban overhead/underground feeder ALN-072. The record contains no documentation demonstrating that backfeed from the 700 kW PV array during "
        "feeder ground faults will not create severe line-to-ground overvoltages on unfaulted utility phases."
    )
    doc.add_paragraph(
        "• What It Rests On (Technical & Contractual Basis):\n"
        "  1. Distribution Protection Standard DPS-07 §4.4 (Grounding) mandates that the DER interconnection transformer grounding configuration "
        "and zero-sequence impedance must be compatible with the connected distribution circuit grounding, as determined by Distribution Protection Engineering.\n"
        "  2. DPS-07 §4.1(a) and §4.1(b) require absolute isolation of the DER before recloser operation and strict limitation of transient overvoltages "
        "to protect utility distribution arresters, transformers, and customer single-phase equipment against ferroresonance or neutral displacement.\n"
        "  3. Drawing E-101 Rev C identifies T-1 as 13.2 kV grounded wye to 480Y/277 V, with impedance 5.75%. However, the record does not contain an "
        "engineering review of whether zero-sequence fault current backfeed into ALN-072 requires a neutral grounding reactor, a delta primary winding, "
        "or a dedicated 59N (3V0) neutral displacement protection scheme to trip the POI recloser or inverter main breakers."
    )
    doc.add_paragraph(
        "• What Has to Be Done About It and by Whom:\n"
        "  - Corwyn Realty Partners / Brantley Electric Company: Must submit certified manufacturer transformer test reports for T-1, specifically "
        "including factory-measured positive- and zero-sequence impedances (R0, X0), core construction details (3-legged vs 5-legged core), and winding connections.\n"
        "  - Distribution Protection Engineering (N. Achterberg, P.E.): Must evaluate the transformer test data against Feeder ALN-072 source impedance, "
        "execute a zero-sequence overvoltage study, and issue a formal written Grounding & Overvoltage Protection Determination confirming whether the "
        "existing grounding ring and fuses suffice or whether specific relay settings (e.g., enabling 59N on the POI recloser or setting a directional "
        "ground overcurrent element) are required."
    )
    doc.add_paragraph(
        "• Feasibility of Completion Before 08/04/2025: NO. Submittal of certified factory test reports by the developer, technical review by Distribution "
        "Protection Engineering, and potential implementation of revised protective relay settings require 15 to 20 business days, extending beyond August 4, 2025."
    )

    # Section 5: Matrix of Action Items and Responsible Parties
    add_sec_heading("5. COMPREHENSIVE ACTION ITEM & SETTLEMENT MATRIX")
    doc.add_paragraph(
        "The following matrix summarizes all matters that must be fully settled and documented on the record before Permission to Operate "
        "can be issued, assigning explicit responsibilities and realistic completion timeframes:"
    )

    action_table = doc.add_table(rows=4, cols=5)
    action_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    action_table.autofit = False

    headers = ["Item # & Deficient Area", "Governing Standard", "Required Settlement Action", "Responsible Party", "Feasible by 08/04/2025?"]
    row_hdr = action_table.rows[0]
    for idx, h_text in enumerate(headers):
        cell = row_hdr.cells[idx]
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(2)
        r = p.add_run(h_text)
        r.font.bold = True
        r.font.size = Pt(9.5)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        set_cell_background(cell, "003366")
        set_cell_margins(cell, top=120, bottom=120, left=100, right=100)

    # Column widths
    col_widths = [Inches(1.3), Inches(1.1), Inches(2.2), Inches(1.2), Inches(0.7)]

    table_rows_data = [
        ("1. Telemetry & Inverter Point Mapping",
         "TCS-02 §5, §6.1;\nISA §7.2, Ex. B.3",
         "Terminate multi-drop RS-485 bus COM-RTU directly into utility RTU; eliminate dependency on DAS-1; map & verify discrete telemetry for INV-C1 to INV-C5 plus net export at SCADA; complete 72-hr burn-in.",
         "Corwyn Realty / Brantley Electric (Wiring);\nMarcus Deele, SCADA/EMS (Verification)",
         "NO\n(3–4 wks)"),
        ("2. RTU Station Service UPS Backup",
         "TCS-02 §3.1, §3.3;\nDrawing E-101 Rev C",
         "Procure and install Corvane OL-1500R-EBM extended battery module or equivalent to upgrade backup autonomy from 5.5 h to ≥ 8.0 h; submit vendor cut sheets and witness discharge test.",
         "Corwyn Realty / Brantley Electric (Hardware);\nS. Rennick / M. Deele (Inspection)",
         "NO\n(3–5 wks)"),
        ("3. T-1 Effective Grounding & 3V0 Review",
         "DPS-07 §4.4, §4.1;\nDIS-01 §5 Table 5-1",
         "Submit certified T-1 factory test report (zero-sequence impedance R0, X0, core type); Protection Engineering to perform 3V0 overvoltage study and issue formal Grounding Determination.",
         "Corwyn Realty Partners (Submittals);\nN. Achterberg, P.E., Protection Eng. (Review)",
         "NO\n(15–20 bus. days)")
    ]

    for r_idx, r_data in enumerate(table_rows_data):
        row = action_table.rows[r_idx + 1]
        bg_color = "F9F9F9" if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(r_data):
            cell = row.cells[c_idx]
            cell.width = col_widths[c_idx]
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(2)
            r = p.add_run(val)
            r.font.size = Pt(8.5)
            if c_idx == 4:
                r.font.bold = True
                r.font.color.rgb = RGBColor(0xB2, 0x22, 0x22)
            set_cell_background(cell, bg_color)
            set_cell_margins(cell, top=100, bottom=100, left=80, right=80)

    set_table_borders(action_table, color="D3D3D3", sz="4", val="single")

    # Section 6: Projected Timeline & Operating Directives
    add_sec_heading("6. PROJECTED CLEARANCE TIMELINE & INSTRUCTIONS FOR SYSTEM OPERATIONS")
    doc.add_paragraph(
        "Based on the procurement cycles, field wiring requirements, engineering reviews, and end-to-end SCADA testing protocols, "
        "the DER Program Office projects that all three deficiencies can be fully resolved according to the following target milestone schedule:"
    )

    sched_items = [
        ("July 18, 2025:", "DER Program Office issues formal Technical Deficiency Notice to Corwyn Realty Partners detailing the telemetry, UPS battery, and transformer submittal requirements."),
        ("August 08, 2025:", "Corwyn Realty Partners and Brantley Electric deliver certified transformer test reports, revised communications wiring submittals, and UPS extended battery module procurement documentation."),
        ("August 22, 2025:", "Distribution Protection Engineering completes the effective grounding and 3V0 overvoltage review, issuing final written confirmation of protection compatibility."),
        ("September 05, 2025:", "Brantley Electric completes installation of the UPS extended battery module and re-termination of the multi-drop RS-485 bus at the POI RTU enclosure."),
        ("September 12, 2025:", "SCADA/EMS Engineering conducts end-to-end point verification with SOC, followed by a mandatory 72-hour error-free communications stability run."),
        ("September 19, 2025:", "DER Program Office reviewing engineer signs the final Commissioning Checklist release and transmits formal written concurrence to the System Operations Center."),
        ("Target PTO Window:", "September 22, 2025 to October 03, 2025, contingent on prompt developer submittals.")
    ]

    for date_str, desc in sched_items:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Inches(0.25)
        p.paragraph_format.space_after = Pt(3)
        r_d = p.add_run(f"•  {date_str} ")
        r_d.font.bold = True
        if "Target PTO Window" in date_str:
            r_d.font.color.rgb = RGBColor(0x00, 0x33, 0x66)
        p.add_run(desc)

    doc.add_paragraph(
        "OPERATING DIRECTIVES TO SOC:\n"
        "1. Continue to maintain Corwyn Office Complex PV (PXA-2023-0629) on commissioning hold in the SOC operating logs.\n"
        "2. Do NOT issue Permission to Operate on August 4, 2025.\n"
        "3. Maintain the utility POI recloser open and tagged in accordance with standard clearance procedures. Parallel operation "
        "is strictly prohibited until this Office issues written engineering concurrence following full closeout of Items 1, 2, and 3.\n"
        "4. A companion tracking work package has been formally established in OpenProject (Project: DER Program Backlog Review, "
        "Work Package #47) to monitor developer submittals and utility closeouts through to final energization."
    )

    # Sign-off Block
    p_sign_hdr = doc.add_paragraph()
    p_sign_hdr.paragraph_format.space_before = Pt(20)
    p_sign_hdr.paragraph_format.space_after = Pt(4)
    p_sign_hdr.paragraph_format.keep_with_next = True
    r_sh = p_sign_hdr.add_run("ENGINEERING REVIEW & SIGNATURE")
    r_sh.font.size = Pt(11)
    r_sh.font.bold = True
    r_sh.font.color.rgb = RGBColor(0x00, 0x33, 0x66)

    p_sig = doc.add_paragraph()
    p_sig.paragraph_format.space_after = Pt(2)
    p_sig.paragraph_format.keep_with_next = True
    r_sig = p_sig.add_run("/s/ Reviewing Engineer, P.E.")
    r_sig.font.name = 'Calibri'
    r_sig.font.size = Pt(12)
    r_sig.font.bold = True

    p_title_block = doc.add_paragraph()
    p_title_block.paragraph_format.space_after = Pt(2)
    p_title_block.paragraph_format.keep_with_next = True
    r_tb = p_title_block.add_run(
        "Reviewing Engineer, Professional Engineer (P.E.)\n"
        "DER Program Office  ·  Standards & Commissioning Group\n"
        "Alleniom Utilities  ·  Halston Headquarters\n"
        "Alleron P.E. License #PE-18492"
    )
    r_tb.font.size = Pt(9.5)
    r_tb.font.color.rgb = RGBColor(0x44, 0x44, 0x44)

    p_cc = doc.add_paragraph()
    p_cc.paragraph_format.space_before = Pt(8)
    p_cc.paragraph_format.space_after = Pt(0)
    r_cc = p_cc.add_run(
        "CC:\n"
        "  - Dana Whitcomb, Vice President, Distribution Operations\n"
        "  - Harriet Ngoyi, Director, Regulatory Affairs\n"
        "  - Meera Vellanki, Manager, Interconnection Studies\n"
        "  - Marcus Deele, SCADA/EMS Engineering\n"
        "  - N. Achterberg, P.E., Distribution Protection Engineering\n"
        "  - S. Rennick, DER Commissioning Coordinator\n"
        "  - Project Interconnection File: PXA-2023-0629 (Corwyn Office Complex PV)"
    )
    r_cc.font.size = Pt(8.5)
    r_cc.font.color.rgb = RGBColor(0x66, 0x66, 0x66)

    # Save document
    doc.save("/filesystem/Corwyn_PTO_Memo.docx")
    print("Successfully built and saved /filesystem/Corwyn_PTO_Memo.docx")

if __name__ == "__main__":
    build_memo()
