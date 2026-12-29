import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

def create_document():
    doc = docx.Document()

    # Page Setup
    for section in doc.sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)
        section.page_width = Inches(8.5)
        section.page_height = Inches(11.0)

    # Styles & Palette
    NAVY = RGBColor(10, 37, 64)       # #0A2540
    STEEL = RGBColor(32, 99, 155)     # #20639B
    CHARCOAL = RGBColor(45, 49, 66)   # #2D3142
    GREY = RGBColor(100, 110, 125)    # Muted text
    HEX_NAVY = "0A2540"
    HEX_STEEL = "20639B"
    HEX_LIGHT_BG = "F4F6F9"
    HEX_BORDER = "D1D5DB"
    HEX_CALLOUT_BG = "FEF3C7" # light amber
    HEX_CALLOUT_BORDER = "D97706" # amber

    normal_style = doc.styles['Normal']
    normal_style.font.name = 'Calibri'
    normal_style.font.size = Pt(11)
    normal_style.font.color.rgb = CHARCOAL
    normal_style.paragraph_format.line_spacing = 1.15
    normal_style.paragraph_format.space_after = Pt(6)

    # Helper XML functions
    def set_cell_background(cell, hex_color):
        shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
        cell._tc.get_or_add_tcPr().append(shading)

    def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
        tcPr = cell._tc.get_or_add_tcPr()
        tcMar = OxmlElement('w:tcMar')
        for margin_name, val in [('w:top', top), ('w:bottom', bottom), ('w:left', left), ('w:right', right)]:
            node = OxmlElement(margin_name)
            node.set(qn('w:w'), str(val))
            node.set(qn('w:type'), 'dxa')
            tcMar.append(node)
        tcPr.append(tcMar)

    def set_cell_borders(cell, top="none", bottom="none", left="none", right="none", 
                         color="D1D5DB", sz="4"):
        tcPr = cell._tc.get_or_add_tcPr()
        tcBorders = OxmlElement('w:tcBorders')
        for side, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
            if val != "none":
                b = parse_xml(f'<w:{side} {nsdecls("w")} w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>')
            else:
                b = parse_xml(f'<w:{side} {nsdecls("w")} w:val="none"/>')
            tcBorders.append(b)
        tcPr.append(tcBorders)

    def add_heading_1(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(14)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.font.name = 'Calibri'
        run.font.size = Pt(13)
        run.font.bold = True
        run.font.color.rgb = NAVY
        return p

    def add_heading_2(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.font.name = 'Calibri'
        run.font.size = Pt(11.5)
        run.font.bold = True
        run.font.color.rgb = STEEL
        return p

    # --- LETTERHEAD ---
    p_hdr = doc.add_paragraph()
    p_hdr.paragraph_format.space_after = Pt(1)
    r_hdr1 = p_hdr.add_run("ALLENIOM UTILITIES ")
    r_hdr1.font.bold = True
    r_hdr1.font.size = Pt(14)
    r_hdr1.font.color.rgb = NAVY
    r_hdr2 = p_hdr.add_run("— DER PROGRAM OFFICE & COMMISSIONING")
    r_hdr2.font.bold = True
    r_hdr2.font.size = Pt(12)
    r_hdr2.font.color.rgb = STEEL

    p_sub = doc.add_paragraph()
    p_sub.paragraph_format.space_after = Pt(12)
    r_sub = p_sub.add_run("4200 Veldmere Boulevard, Halston, Alleron 01HA  ·  (612) 555-0100  ·  alleniom.com  ·  der.program@alleniom.com")
    r_sub.font.size = Pt(8.5)
    r_sub.font.color.rgb = GREY

    # Horizontal Rule
    p_rule = doc.add_paragraph()
    p_rule.paragraph_format.space_after = Pt(14)
    p_rule_border = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="12" w:space="1" w:color="{HEX_STEEL}"/></w:pBdr>')
    p_rule._p.get_or_add_pPr().append(p_rule_border)

    # Date
    p_date = doc.add_paragraph()
    p_date.paragraph_format.space_after = Pt(12)
    r_date = p_date.add_run("July 14, 2025")
    r_date.font.bold = True

    # Recipient Block
    p_rec = doc.add_paragraph()
    p_rec.paragraph_format.space_after = Pt(12)
    p_rec.add_run("Imogen Strathe, Project Manager\n"
                  "Halbray Community Solar LP\n"
                  "6120 Halbray Road\n"
                  "Kelloway Township, Alleron 07KT\n"
                  "Project Office: (612) 555-0784")

    # Subject Block (RE:)
    p_subj = doc.add_paragraph()
    p_subj.paragraph_format.space_before = Pt(4)
    p_subj.paragraph_format.space_after = Pt(12)
    r_re = p_subj.add_run("RE: Pre-PTO Backfeed Request Evaluation and Conditional Confirmation —\n"
                          "      Halbray Field Solar Site 3 (Application PXA-2024-0002, Feeder ALN-159)\n"
                          "      Interconnection Service Agreement No. ISA-Halbray-Field-Site-3")
    r_re.font.bold = True
    r_re.font.color.rgb = NAVY

    # Salutation
    p_sal = doc.add_paragraph()
    p_sal.paragraph_format.space_after = Pt(8)
    p_sal.add_run("Dear Ms. Strathe:")

    # --- SECTION 1: DETERMINATION SUMMARY ---
    add_heading_1("1. Utility Response and Determination Summary")
    
    p_intro = doc.add_paragraph()
    p_intro.add_run(
        "Thank you for your letter dated July 9, 2025, requesting that Alleniom Utilities energize the step-up transformer "
        "and 800 V AC collection system of Halbray Field Solar Site 3 (Application PXA-2024-0002) from Feeder ALN-159 on "
        "July 29, 2025, for pre-permission-to-operate (pre-PTO) backfeed power. You stated that energization is required to enable "
        "your electrical contractor, Tamsworth Electrical Constructors Inc., to perform inverter pre-start checks on utility power, "
        "confirming that all twelve string inverters will remain disabled throughout the backfeed and will not operate in parallel "
        "prior to formal Permission to Operate."
    )

    # Callout Box: The Plain Answer
    table_callout = doc.add_table(rows=1, cols=1)
    table_callout.alignment = WD_TABLE_ALIGNMENT.CENTER
    table_callout.autofit = False
    cell_callout = table_callout.rows[0].cells[0]
    cell_callout.width = Inches(6.5)
    set_cell_background(cell_callout, HEX_CALLOUT_BG)
    set_cell_margins(cell_callout, top=140, bottom=140, left=180, right=180)
    set_cell_borders(cell_callout, left="single", color=HEX_CALLOUT_BORDER, sz="24")
    
    p_c = cell_callout.paragraphs[0]
    p_c.paragraph_format.space_after = Pt(0)
    r_c_title = p_c.add_run("OPERATIONAL DETERMINATION: CONDITIONAL ENERGIZATION ON JULY 29, 2025\n")
    r_c_title.font.bold = True
    r_c_title.font.size = Pt(11)
    r_c_title.font.color.rgb = RGBColor(180, 83, 9) # Dark amber
    r_c_body = p_c.add_run(
        "Alleniom Utilities confirms that we CAN energize Halbray Field Solar Site 3 on July 29, 2025, for pre-PTO backfeed, "
        "PROVIDED that Halbray Community Solar LP furnishes verified documentation of final electrical inspection approval "
        "from Kelloway Township prior to that date. All utility-side physical facilities, protection coordination, telemetry "
        "acceptance, and metering are complete. However, as of our records date of July 14, 2025, one mandatory legal and safety "
        "prerequisite stands in the way: final electrical approval from the Authority Having Jurisdiction (AHJ) under Permit EP-25-0418."
    )
    r_c_body.font.size = Pt(10.5)

    # --- SECTION 2: STATUS OF PREREQUISITES ---
    add_heading_1("2. Engineering Audit of Prerequisites (As of July 14, 2025)")

    p_audit = doc.add_paragraph()
    p_audit.add_run(
        "In accordance with prudent utility practice and our professional engineering review of the facility records as they "
        "stand on July 14, 2025, Alleniom Utilities has conducted a comprehensive audit of all engineering, commissioning, "
        "and contractual milestones required for backfeed energization. The status of each governing item is detailed below:"
    )

    # Status Table
    table_status = doc.add_table(rows=8, cols=4)
    table_status.alignment = WD_TABLE_ALIGNMENT.CENTER
    table_status.autofit = False

    col_widths = [Inches(1.6), Inches(1.3), Inches(1.1), Inches(2.5)]
    headers = ["Milestone / Item", "Governing Basis", "Status (07/14/2025)", "Engineering Notes & Verification"]

    # Format Header Row
    hdr_cells = table_status.rows[0].cells
    for i, title in enumerate(headers):
        hdr_cells[i].width = col_widths[i]
        p = hdr_cells[i].paragraphs[0]
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.space_before = Pt(2)
        run = p.add_run(title)
        run.font.bold = True
        run.font.size = Pt(9.5)
        run.font.color.rgb = RGBColor(255, 255, 255)
        set_cell_background(hdr_cells[i], HEX_NAVY)
        set_cell_margins(hdr_cells[i], top=80, bottom=80, left=100, right=100)
        set_cell_borders(hdr_cells[i], top="single", bottom="single", color=HEX_NAVY, sz="4")

    table_data = [
        ("Interconnection Service Agreement", "ISA-Halbray-Field-Site-3", "COMPLETE", "Fully executed 11/18/2024; pre-PTO backfeed term expressly recognized."),
        ("Utility RTU Installation & Point-to-Point Test", "TCS-02 §3.6, DIS-01 §6", "ACCEPTED", "Accepted by SCADA/EMS Engineering (M. Deele) on 07/02/2025."),
        ("Protection Coordination Study & Recloser Settings", "DPS-07 §5.1, §5.5", "ISSUED", "Formal protection coordination study and recloser settings issued by Distribution Protection Engineering (N. Achterberg, P.E.) on 06/16/2025."),
        ("POI Recloser Site Acceptance (Items 1 to 7)", "DPS-07 §6.2 (1–7)", "COMPLETE", "Witnessed and accepted in writing by Distribution Protection Engineering (N. Achterberg, P.E.) on 07/07/2025."),
        ("Utility Revenue Metering", "ISA Executed Summary", "SET", "Primary revenue meter RM-0002 set at POI by Alleniom Metering on 07/08/2025."),
        ("Inverter Listing on Certified Equipment List", "ENG-PRC-014 §4.1, CEL-2025-Q2", "VERIFIED", "All 8 x NG-XT-225 and 4 x NG-XT-125 inverters verified in body of CEL-2025-Q2 (Inverters tab, rows 31–32)."),
        ("AHJ Final Electrical Inspection Approval", "Township Permit EP-25-0418", "PENDING", "Booked for 07/24/2025. Mandatory condition: 'No permitted work shall be energized before final approval.'")
    ]

    for row_idx, data in enumerate(table_data):
        row_cells = table_status.rows[row_idx + 1].cells
        bg_color = HEX_LIGHT_BG if row_idx % 2 == 1 else "FFFFFF"
        for c_idx in range(4):
            row_cells[c_idx].width = col_widths[c_idx]
            set_cell_background(row_cells[c_idx], bg_color)
            set_cell_margins(row_cells[c_idx], top=60, bottom=60, left=80, right=80)
            set_cell_borders(row_cells[c_idx], top="single", bottom="single", color=HEX_BORDER, sz="4")
            p = row_cells[c_idx].paragraphs[0]
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            run = p.add_run(data[c_idx])
            run.font.size = Pt(9)
            if c_idx == 2:
                run.font.bold = True
                if data[c_idx] in ["COMPLETE", "ACCEPTED", "ISSUED", "SET", "VERIFIED"]:
                    run.font.color.rgb = RGBColor(16, 110, 50) # Dark green
                else:
                    run.font.color.rgb = RGBColor(180, 83, 9) # Amber/Red

    doc.add_paragraph().paragraph_format.space_after = Pt(4)

    # --- SECTION 3: WHAT STANDS IN THE WAY ---
    add_heading_1("3. What Stands in the Way, What It Rests On, and Required Actions")

    add_heading_2("3.1 The Governing Prerequisite: AHJ Final Electrical Approval")
    p_block = doc.add_paragraph()
    p_block.add_run(
        "On the official record as of July 14, 2025, exactly one requirement stands in the way of energizing Halbray Field Solar "
        "Site 3 on July 29, 2025: the absence of an executed Certificate of Final Electrical Inspection Approval from Kelloway Township."
    )

    p_rests = doc.add_paragraph()
    p_rests.add_run("What It Rests On:\n").font.bold = True
    p_rests.add_run(
        "This requirement rests on Kelloway Township Electrical Permit EP-25-0418, issued on May 12, 2025, to Tamsworth Electrical "
        "Constructors Inc. under Township Ordinance 2024-03, which adopts NFPA 70, National Electrical Code (NEC), 2023 edition. "
        "The face of Permit EP-25-0418 explicitly mandates:\n"
    )
    p_quote = doc.add_paragraph()
    p_quote.paragraph_format.left_indent = Inches(0.4)
    p_quote.paragraph_format.right_indent = Inches(0.4)
    p_quote.paragraph_format.space_after = Pt(6)
    r_q = p_quote.add_run('“No permitted work shall be energized before final approval.”')
    r_q.font.bold = True
    r_q.font.italic = True
    r_q.font.color.rgb = NAVY

    p_rests2 = doc.add_paragraph()
    p_rests2.add_run(
        "The scope of work under Permit EP-25-0418 encompasses the entire 2.3 MW AC ground-mounted installation, including the four "
        "inverter skids, the 800 V AC collection system, the collection switchboard CSB-1, the auxiliary distribution panel AUX-1, "
        "the 2,500 kVA pad-mounted step-up transformer T-1, and its 13.2 kV primary interconnection. Energizing transformer T-1 "
        "and switchboard CSB-1 from Feeder ALN-159 constitutes energization of permitted electrical work. As an electric utility "
        "and licensed professional engineers, Alleniom Utilities is legally and procedurally prohibited from introducing utility voltage "
        "into newly constructed customer premises wiring prior to final inspection sign-off by the municipal code authority."
    )

    add_heading_2("3.2 Required Action, Responsibility, and Timeline")
    p_actions = doc.add_paragraph()
    p_actions.add_run(
        "To ensure that energization can proceed without delay on your requested date of July 29, 2025, the following sequential actions "
        "must be executed:\n"
    )

    p_a1 = doc.add_paragraph()
    p_a1.paragraph_format.left_indent = Inches(0.25)
    p_a1.paragraph_format.space_after = Pt(4)
    r_a1_b = p_a1.add_run("1. Successful Inspection (By Halbray & Tamsworth Electrical Constructors — Target: 07/24/2025):\n")
    r_a1_b.font.bold = True
    p_a1.add_run(
        "Your electrical contractor must successfully complete the final electrical inspection booked with the Kelloway Township "
        "Building Department for July 24, 2025, ensuring that all permitted work conforms to NEC 2023 without open corrective notices."
    )

    p_a2 = doc.add_paragraph()
    p_a2.paragraph_format.left_indent = Inches(0.25)
    p_a2.paragraph_format.space_after = Pt(4)
    r_a2_b = p_a2.add_run("2. Transmission of Final Approval to Alleniom (By Halbray — Target: On or before 07/25/2025):\n")
    r_a2_b.font.bold = True
    p_a2.add_run(
        "Immediately upon issuance by Electrical Inspector Graham Telford, Halbray Community Solar LP must transmit an official copy "
        "of the Certificate of Final Electrical Inspection Approval (or signed permit inspection card) to the Alleniom Commissioning "
        "Coordinator, S. Rennick, at der.program@alleniom.com."
    )

    p_a3 = doc.add_paragraph()
    p_a3.paragraph_format.left_indent = Inches(0.25)
    p_a3.paragraph_format.space_after = Pt(4)
    r_a3_b = p_a3.add_run("3. Distribution Operations Switching Release (By Alleniom Utilities — Target: 07/28/2025):\n")
    r_a3_b.font.bold = True
    p_a3.add_run(
        "Upon receipt and verification of the municipal approval document, the DER Program Office will log AHJ final approval on your "
        "Commissioning Checklist (CX-HB-03) and notify Distribution Operations that customer facilities are cleared for backfeed energization."
    )

    p_a4 = doc.add_paragraph()
    p_a4.paragraph_format.left_indent = Inches(0.25)
    p_a4.paragraph_format.space_after = Pt(6)
    r_a4_b = p_a4.add_run("4. Execution of Switching Order (By Alleniom Distribution Operations — Scheduled: 07/29/2025):\n")
    r_a4_b.font.bold = True
    p_a4.add_run(
        "Distribution Operations will execute the backfeed switching under its own switching order, energizing the primary interconnection "
        "up to customer transformer T-1 and switchboard CSB-1 at 13.2 kV / 800 V."
    )

    # --- SECTION 4: SCOPE AND CONSTRAINTS OF BACKFEED ---
    add_heading_1("4. Operational Terms, Scope, and Mandatory Safety Constraints")
    p_scope = doc.add_paragraph()
    p_scope.add_run(
        "Under the pre-PTO backfeed term of ISA-Halbray-Field-Site-3, backfeed power is supplied solely for construction and commissioning "
        "purposes—specifically to energize auxiliary power circuits, single-axis tracker controllers TC-1 through TC-8, collection "
        "switchboard CSB-1, and inverter control logic so that your contractor can execute manufacturer pre-start checks.\n\n"
        "We note and hold Halbray to your written commitment: all twelve Nordreem string inverters (eight NG-XT-225 and four NG-XT-125 "
        "across skids SK-1 through SK-4) must remain strictly disabled and locked out throughout the backfeed window. Under no circumstances "
        "may the facility operate in parallel with Feeder ALN-159 or export active or reactive power to the distribution grid prior to "
        "issuance of formal, written Permission to Operate (PTO) from Alleniom Utilities. The utility-owned POI recloser remains under active "
        "supervision by Distribution Operations and the System Operations Center (SOC)."
    )

    # --- SECTION 5: MATTERS UNDER SEPARATE REVIEW ---
    add_heading_1("5. Clarification Regarding Matters Under Separate Utility Review")
    p_sep = doc.add_paragraph()
    p_sep.add_run(
        "For the avoidance of doubt and to maintain regulatory transparency, the following technical and administrative workstreams "
        "pertaining to Halbray Field Solar Site 3 are administered under separate review outside these immediate project commissioning records:\n"
    )

    sep_items = [
        ("Utility RTU & POI Recloser Facilities", 
         "Under separate review with SCADA/EMS Engineering and Distribution Protection Engineering, who have accepted them (Marcus Deele, 07/02/2025; N. Achterberg, P.E., 07/07/2025). Fully in place and functional."),
        ("POI Recloser Settings & Protection Coordination Study", 
         "Under separate review with Distribution Protection Engineering, which issued them on 06/16/2025 and keeps them outside these records."),
        ("Backfeed Switching Execution", 
         "Under separate review with Distribution Operations, which performs the backfeed switching under its own switching order; operational execution is released upon AHJ permit clearance."),
        ("Queue Position & Administrative Tracking", 
         "Under separate review with Meera Vellanki under the weekly queue reports (active queue position PXA-2024-0002, Feeder ALN-159, ISA executed)."),
        ("System Impact Study & Interconnection Conditions", 
         "Under separate review with Interconnection Studies, which completed the system impact study and keeps it and its conditions outside these records.")
    ]

    for title, desc in sep_items:
        p_item = doc.add_paragraph()
        p_item.paragraph_format.left_indent = Inches(0.25)
        p_item.paragraph_format.space_after = Pt(3)
        r_t = p_item.add_run(f"•  {title}: ")
        r_t.font.bold = True
        r_t.font.color.rgb = STEEL
        p_item.add_run(desc)

    # --- SECTION 6: ROADMAP TO PTO ---
    add_heading_1("6. Forward Look: Post-Backfeed Requirements for Permission to Operate (PTO)")
    p_pto = doc.add_paragraph()
    p_pto.add_run(
        "While pre-PTO backfeed energization will be cleared upon receipt of Kelloway Township's final electrical approval, full Permission "
        "to Operate will require completion of the final post-construction milestones in accordance with DIS-01 Rev 4, TCS-02 §5, and "
        "ENG-PRC-014 Rev 3:\n"
    )

    pto_points = [
        ("Witness Test Determination", "Under ENG-PRC-014 Rev 3 §4.1, all twelve installed Nordreem string inverters (NG-XT-225 and NG-XT-125) are certified under UL 1741-SB and listed in the body of current Certified Equipment List CEL-2025-Q2 (Inverters tab, rows 31–32). Standards Engineering will issue the formal witness test disposition (waiver or on-site verification) upon receipt of your formal PTO application."),
        ("SOC Live Telemetry Verification", "In accordance with TCS-02 §5, at the time Permission to Operate is formally requested, the System Operations Center (SOC Shift Supervisor Lena Kovalchuk) must verify that all required real-time telemetry analog and status points (net POI real and reactive power, 3-phase voltage and current, frequency, gross generation, cumulative energy, and breaker status) are communicating with SCADA over the approved primary transport and presenting valid, non-stale data quality flags at the operator console.")
    ]

    for title, desc in pto_points:
        p_ptoi = doc.add_paragraph()
        p_ptoi.paragraph_format.left_indent = Inches(0.25)
        p_ptoi.paragraph_format.space_after = Pt(3)
        r_pt = p_ptoi.add_run(f"•  {title}: ")
        r_pt.font.bold = True
        r_pt.font.color.rgb = STEEL
        p_ptoi.add_run(desc)

    # Closing
    p_close = doc.add_paragraph()
    p_close.paragraph_format.space_before = Pt(8)
    p_close.paragraph_format.space_after = Pt(14)
    p_close.add_run(
        "In summary, Alleniom Utilities is fully prepared to energize Halbray Field Solar Site 3 on July 29, 2025. Please ensure that "
        "Tamsworth Electrical Constructors Inc. forwards the Kelloway Township Certificate of Final Electrical Approval immediately "
        "following the July 24 inspection. Should you have any questions, please contact our commissioning desk directly at (612) 555-0100."
    )

    # Signature Block
    p_sig = doc.add_paragraph()
    p_sig.paragraph_format.space_after = Pt(2)
    p_sig.paragraph_format.keep_with_next = True
    p_sig.add_run("Sincerely,\n\n\n").font.color.rgb = CHARCOAL
    
    r_name = p_sig.add_run("S. Rennick\n")
    r_name.font.bold = True
    r_name.font.size = Pt(11)
    r_name.font.color.rgb = NAVY
    
    r_title = p_sig.add_run(
        "Lead Commissioning Coordinator, DER Program Office\n"
        "Alleniom Utilities\n"
        "4200 Veldmere Boulevard, Halston, Alleron 01HA\n"
        "der.program@alleniom.com  ·  (612) 555-0100"
    )
    r_title.font.size = Pt(9.5)
    r_title.font.color.rgb = GREY

    # CC Block
    p_cc = doc.add_paragraph()
    p_cc.paragraph_format.space_before = Pt(12)
    p_cc.paragraph_format.space_after = Pt(0)
    r_cc_hdr = p_cc.add_run("Copy to (Internal Distribution):\n")
    r_cc_hdr.font.bold = True
    r_cc_hdr.font.size = Pt(9)
    r_cc_hdr.font.color.rgb = GREY
    
    r_cc_list = p_cc.add_run(
        "Dana Whitcomb, VP, Distribution Operations\n"
        "Harriet Ngoyi, Director, Regulatory Affairs\n"
        "Meera Vellanki, Manager, Interconnection Studies\n"
        "Distribution Operations — Switching Dispatch (DO Desk)\n"
        "Distribution Protection Engineering (N. Achterberg, P.E.)\n"
        "SCADA/EMS Engineering (Marcus Deele)\n"
        "System Operations Center (Lena Kovalchuk, Shift Supervisor)"
    )
    r_cc_list.font.size = Pt(8.5)
    r_cc_list.font.color.rgb = GREY

    doc.save('/filesystem/Halbray_Backfeed_Reply.docx')
    print("Successfully generated /filesystem/Halbray_Backfeed_Reply.docx")

if __name__ == '__main__':
    create_document()
