import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
import datetime

def set_cell_background(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)

def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        node = OxmlElement(f'w:{m}')
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

def style_table(table, col_widths, hdr_bg="1A365D", alt_bg="F7FAFC", border_color="CBD5E0"):
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    
    # Table borders
    tblPr = table._tbl.tblPr
    borders = parse_xml(f'''
        <w:tblBorders {nsdecls("w")}>
            <w:top w:val="single" w:sz="6" w:space="0" w:color="{border_color}"/>
            <w:bottom w:val="single" w:sz="6" w:space="0" w:color="{border_color}"/>
            <w:insideH w:val="single" w:sz="4" w:space="0" w:color="{border_color}"/>
            <w:insideV w:val="none"/>
            <w:left w:val="none"/>
            <w:right w:val="none"/>
        </w:tblBorders>
    ''')
    tblPr.append(borders)
    
    for row_idx, row in enumerate(table.rows):
        is_hdr = (row_idx == 0)
        trPr = row._tr.get_or_add_trPr()
        trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        if is_hdr:
            trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
            
        for c_idx, cell in enumerate(row.cells):
            cell.width = Inches(col_widths[c_idx])
            set_cell_margins(cell, top=120, bottom=120, left=140, right=140)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            
            if is_hdr:
                set_cell_background(cell, hdr_bg)
                for p in cell.paragraphs:
                    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                    for run in p.runs:
                        run.font.name = 'Calibri'
                        run.font.size = Pt(9.5)
                        run.font.bold = True
                        run.font.color.rgb = RGBColor(255, 255, 255)
            else:
                if row_idx % 2 == 1:
                    set_cell_background(cell, "FFFFFF")
                else:
                    set_cell_background(cell, alt_bg)
                for p in cell.paragraphs:
                    for run in p.runs:
                        run.font.name = 'Calibri'
                        run.font.size = Pt(9)
                        run.font.color.rgb = RGBColor(45, 55, 72)

doc = docx.Document()

# Page setup: Margins 0.8 in
for section in doc.sections:
    section.top_margin = Inches(0.8)
    section.bottom_margin = Inches(0.8)
    section.left_margin = Inches(0.8)
    section.right_margin = Inches(0.8)
    
    # Header & Footer
    header = section.header
    hp = header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    hrun = hp.add_run("ALLENIOM UTILITIES DER PROGRAM OFFICE · STANDARDS ENGINEERING")
    hrun.font.name = 'Calibri'
    hrun.font.size = Pt(8.5)
    hrun.font.color.rgb = RGBColor(113, 128, 150)
    
    footer = section.footer
    fp = footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    frun = fp.add_run("Doc no. ENG-PKG-2025-0714-MUNI · As of Record Date: 07/14/2025 · Governing: ENG-PRC-014 Rev 3, CEL-2025-Q2, TCS-02")
    frun.font.name = 'Calibri'
    frun.font.size = Pt(8.5)
    frun.font.color.rgb = RGBColor(113, 128, 150)

# Title & Metadata Block
title_p = doc.add_paragraph()
title_p.paragraph_format.space_before = Pt(0)
title_p.paragraph_format.space_after = Pt(2)
title_run = title_p.add_run("Municipal Witness-Test Scope and Scheduling Package")
title_run.font.name = 'Calibri'
title_run.font.size = Pt(22)
title_run.font.bold = True
title_run.font.color.rgb = RGBColor(26, 54, 93) # Deep navy

sub_p = doc.add_paragraph()
sub_p.paragraph_format.space_after = Pt(14)
sub_run = sub_p.add_run("Batch Determination, Equipment Carriage Audit, Witness-Test Scope & SOC Release Recommendations")
sub_run.font.name = 'Calibri'
sub_run.font.size = Pt(12)
sub_run.font.color.rgb = RGBColor(74, 85, 104)

# Metadata Box (Table)
meta_table = doc.add_table(rows=6, cols=2)
meta_data = [
    ("Issuing Group:", "DER Program Office / Standards Engineering (Evan Solberg, Standards Engineer)"),
    ("Target Audience:", "Standards Engineering, System Operations Center (Lena Kovalchuk), Interconnection Studies"),
    ("Record Standing Date:", "July 14, 2025 (as of record date prior to the 08/15/2025 League response deadline)"),
    ("Controlling Standards:", "ENG-PRC-014 Rev 3 (Witness Test & Waiver Procedure), CEL-2025-Q2 (Published 04/30/2025), DIS-01 Rev 4, TCS-02 Rev 1"),
    ("Governing Case / Tracking:", "OpenProject Project #3 (DER Program Backlog Review) · Work Package #45"),
    ("Document Classification:", "Official Commissioning Package & Engineering Record · Doc no. ENG-PKG-2025-0714-MUNI")
]
for r_idx, (k, v) in enumerate(meta_data):
    row = meta_table.rows[r_idx]
    row.cells[0].paragraphs[0].add_run(k).bold = True
    row.cells[1].paragraphs[0].add_run(v)
style_table(meta_table, [2.0, 4.9], hdr_bg="2D3748", border_color="E2E8F0")

doc.add_paragraph().paragraph_format.space_after = Pt(6)

def add_h1(text):
    h = doc.add_paragraph()
    h.paragraph_format.space_before = Pt(16)
    h.paragraph_format.space_after = Pt(6)
    h.paragraph_format.keep_with_next = True
    r = h.add_run(text)
    r.font.name = 'Calibri'
    r.font.size = Pt(15)
    r.font.bold = True
    r.font.color.rgb = RGBColor(26, 54, 93)
    return h

def add_h2(text):
    h = doc.add_paragraph()
    h.paragraph_format.space_before = Pt(12)
    h.paragraph_format.space_after = Pt(4)
    h.paragraph_format.keep_with_next = True
    r = h.add_run(text)
    r.font.name = 'Calibri'
    r.font.size = Pt(12.5)
    r.font.bold = True
    r.font.color.rgb = RGBColor(43, 108, 176)
    return h

def add_p(text, bold_prefix=None, space_after=6):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.15
    if bold_prefix:
        r_pre = p.add_run(bold_prefix)
        r_pre.font.name = 'Calibri'
        r_pre.font.size = Pt(10)
        r_pre.font.bold = True
        r_pre.font.color.rgb = RGBColor(45, 55, 72)
    r = p.add_run(text)
    r.font.name = 'Calibri'
    r.font.size = Pt(10)
    r.font.color.rgb = RGBColor(45, 55, 72)
    return p

def add_bullet(text, bold_prefix=None):
    p = doc.add_paragraph(style='List Bullet')
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.15
    if bold_prefix:
        r_pre = p.add_run(bold_prefix)
        r_pre.font.name = 'Calibri'
        r_pre.font.size = Pt(10)
        r_pre.font.bold = True
        r_pre.font.color.rgb = RGBColor(45, 55, 72)
    r = p.add_run(text)
    r.font.name = 'Calibri'
    r.font.size = Pt(10)
    r.font.color.rgb = RGBColor(45, 55, 72)
    return p

# Section 1: Executive Summary & Governing Authority
add_h1("1. Executive Summary & Governing Authority")

add_p("This document constitutes the formal witness-test scope and scheduling package issued by the DER Program Office for Standards Engineering review and System Operations Center (SOC) execution. It establishes the authoritative commissioning determinations for the municipal array batch covered by municipal commissioning checklists Checklist_Cravenwood_High.pdf through Checklist_Tresbay_Community_Center.pdf as the record stands on July 14, 2025, prior to the August 15, 2025 Alleron Municipal League response deadline.")

add_p("Regulatory & Procedural Context: ", "Governing Framework: ")
add_p("Following formal escalation by the Alleron Municipal League on June 20, 2025 (Ref: AML-2025-0620-DER) and the subsequent executive Backlog Review Directive issued by Dana Whitcomb, Vice President of Distribution Operations (DIR-2025-0627, June 27, 2025), Regulatory Affairs tasked the DER Program Manager (Tasking Memo, July 1, 2025) with cleaning the queue, auditing technical commissioning records, and establishing defensible determinations ahead of the August 15, 2025 League response and the September 10, 2025 Alleron Public Utilities Commission (APUC) briefing. Under OpenProject Case #45 ('Process the municipal witness-test waiver batch'), six municipal arrays submitted checklists pre-marked as waiver eligible. This package executes the required engineering and standards audit.")

add_p("Reservation of Waiver Disposition Authority: ", "Mandatory Standards Engineering Boundary: ")
add_p("In strict adherence to ENG-PRC-014 Rev 3 §1, §4.1, and §4.3, the formal waiver disposition itself stays exclusively with Standards Engineering (Evan Solberg) and is not made by the Program Office or field commissioning coordinators. The Program Office's role is strictly limited to establishing batch scope, conducting the factual audit of equipment carriage on the current Certified Equipment List, issuing the witness-test scope and scheduling requirements for uncarried equipment, logging case tracking scheduling items, and advising the System Operations Center on array release readiness. Standards Engineering retains sole discretionary authority to sign and issue written waiver concurrence.")

# Section 2: Batch Scope Establishment as of 07/14/2025
add_h1("2. Batch Scope Establishment as of July 14, 2025")

add_p("The municipal commissioning batch originally encompassed six municipal facilities that submitted commissioning checklists pre-marked as 'waiver eligible' during June 2025. As of the record standing date of July 14, 2025, the Program Office has established that exactly five (5) arrays remain in scope, and one (1) array is formally out of scope.")

add_p("Detailed Scope Analysis for Candidate Arrays:", "Scope Determination: ")

add_bullet(" Cravenwood Community School District; 860 kW nameplate; Solmery Power SM-215K-3P inverter. Construction complete; checklist COMM-CK-CRV-HS-01 executed 06/18/2025. Remained active and pending standards review on 07/14/2025. STATUS: IN SCOPE.", "1. Cravenwood High School Array — ")

add_bullet(" Darnwick Community School District; 640 kW nameplate; Arvexa PV-750 inverter. Construction complete; checklist COMM-CHK-DARN-ELEM executed 06/15/2025. Remained active and pending standards review on 07/14/2025. STATUS: IN SCOPE.", "2. Darnwick Elementary School Array — ")

add_bullet(" Town of Holcott; 510 kW nameplate; Selvix SV-720 inverter. Construction complete; checklist CX-HOL-LIB-01 executed 06/17/2025. Remained active and pending standards review on 07/14/2025. STATUS: IN SCOPE.", "3. Holcott Public Library Array — ")

add_bullet(" Lockmere Community School District; 720 kW nameplate; Torvane Electric TE-180K (4 units). Construction complete; checklist COMM-LKM-MS-2025-06 executed 06/18/2025. Remained active and pending standards review on 07/14/2025. STATUS: IN SCOPE.", "4. Lockmere Middle School Array — ")

add_bullet(" City of Marden Falls; 980 kW nameplate; Solmery Power SM-245K-3P (4 units). Construction complete; checklist DER-CX-2025-0624-MFWRF executed 06/24/2025. Remained active and pending standards review on 07/14/2025. STATUS: IN SCOPE.", "5. Marden Falls Water Reclamation Facility (WRF) Array — ")

add_bullet(" Town of Tresbay; 560 kW nameplate; Vexlar Energy VX-140C (4 units); Application PXA-2025-0061; Checklist COMM-2025-TRB-01 executed 06/18/2025. BASIS FOR EXCLUSION: On July 9, 2025, the Town of Tresbay submitted an official written request withdrawing its waiver request. Per OpenProject Case #45 tracking notes and Program Office records, Tresbay Community Center withdrew its request on 07/09/2025 and is formally OUT OF THIS BATCH as of 07/14/2025. STATUS: OUT OF SCOPE (WITHDRAWN).", "6. Tresbay Community Center Array — ")

# Section 3: Certified Equipment List Carriage Audit & Determinations
add_h1("3. Certified Equipment List Carriage Audit & Determinations")

add_p("Governing Standards Rule: ", "The Current-Edition Carriage Rule: ")
add_p("ENG-PRC-014 Rev 3 §3 and §4.1 establish the controlling legal and engineering rule: Witness-test waivers apply ONLY to equipment listed on the CURRENT edition of the Certified Equipment List at the waiver date. Equipment not carried on the current CEL edition requires an on-site witness test before Permission to Operate (PTO) is issued. Listings appearing solely on a superseded CEL edition do NOT confer waiver eligibility on the current-edition date.")

add_p("Key corollaries governing this audit include:", "Procedural Corollaries (§3): ")
add_bullet("The waiver date is the date on which Standards Engineering executes the waiver disposition, not application filing date, ISA execution date, or construction completion date.", "Corollary 1: ")
add_bullet("Every inverter and protective device installed at the facility must appear on the current CEL edition. Any facility with a single unlisted component is ineligible.", "Corollary 2: ")
add_bullet("Withdrawal of an equipment listing at the time of a CEL republication is a substantive event. A listing carried on a prior edition and omitted from the successor edition confers NO eligibility once the successor edition takes effect.", "Corollary 3: ")
add_bullet("Front-matter footnotes, cross-references, or historical annotations describing prior contents do not extend eligibility to models not listed in the body of the current edition.", "Corollary 4: ")
add_bullet("The CEL edition in force on the waiver date is the sole reference. CEL-2025-Q2 (published 04/30/2025) supersedes CEL-2024-Q4 (published 10/31/2024).", "Corollary 5: ")

add_p("Carriage Audit Results by In-Scope Facility:", "Facility-by-Facility Evaluation: ")

# Detailed table of determinations
table_det = doc.add_table(rows=6, cols=6)
det_headers = ["Facility Name", "Capacity", "Installed Inverter Model", "CEL-2025-Q2 Carriage", "Carriage Call & Basis", "Batch Status"]
for i, h in enumerate(det_headers):
    table_det.rows[0].cells[i].paragraphs[0].add_run(h)

det_rows = [
    ("Cravenwood High School", "860 kW", "Solmery Power SM-215K-3P", "CARRIED\n(Row 6, Inverters tab)", "CARRIED: Model listed on current CEL-2025-Q2 (UL 1741-SB, eff. 11/18/2024). Pre-marked waiver eligible stands for Standards Engineering review.", "In Scope"),
    ("Darnwick Elementary School", "640 kW", "Arvexa PV-750", "NOT CARRIED\n(Absent from CEL)", "NOT CARRIED: Model never listed on current CEL-2025-Q2 or prior CEL-2024-Q4. Pre-marked waiver eligible was erroneous copy-forward. Witness test REQUIRED.", "In Scope"),
    ("Holcott Public Library", "510 kW", "Selvix SV-720", "NOT CARRIED\n(Delisted / Superseded)", "NOT CARRIED: Listed on superseded CEL-2024-Q4; delisted/dropped from current CEL-2025-Q2. Under §3 Corollary 3, superseded listing confers NO waiver eligibility. Witness test REQUIRED.", "In Scope"),
    ("Lockmere Middle School", "720 kW", "Torvane Electric TE-180K (4x)", "CARRIED\n(Row 14, Inverters tab)", "CARRIED: Model listed on current CEL-2025-Q2 (UL 1741-SB, eff. 12/09/2024). Pre-marked waiver eligible stands for Standards Engineering review.", "In Scope"),
    ("Marden Falls WRF", "980 kW", "Solmery Power SM-245K-3P (4x)", "CARRIED\n(Row 7, Inverters tab)", "CARRIED: Model listed on current CEL-2025-Q2 (UL 1741-SB, eff. 01/27/2025). Pre-marked waiver eligible stands for Standards Engineering review.", "In Scope"),
]
for r_idx, r_data in enumerate(det_rows):
    row = table_det.rows[r_idx+1]
    for c_idx, val in enumerate(r_data):
        row.cells[c_idx].paragraphs[0].add_run(val)
style_table(table_det, [1.3, 0.6, 1.4, 1.1, 1.9, 0.6])

doc.add_paragraph().paragraph_format.space_after = Pt(4)

add_h2("Detailed Invalidation Analysis for Uncarried Facilities")

add_p("1. Darnwick Elementary School Array (Arvexa PV-750):", "Audit Finding — Darnwick Elementary: ")
add_p("The commissioning checklist COMM-CHK-DARN-ELEM executed 06/15/2025 pre-marked the facility as 'waiver eligible' citing 'Copy-forward from municipal school-district batch 2025-06. Pre-marked at batch level; all sites in this batch carry the same disposition.' An exhaustive query of current edition CEL-2025-Q2 reveals zero listings for manufacturer Arvexa or model PV-750. Furthermore, an audit of superseded edition CEL-2024-Q4 confirms Arvexa PV-750 has never appeared on any Alleniom Certified Equipment List. Marking this facility as waiver eligible was an administrative error resulting from blind batch-level copy-forward. Under ENG-PRC-014 Rev 3 §4.1, because the installed model is absent from the current CEL, Darnwick Elementary is strictly ineligible for a waiver and an on-site witness test is mandatory prior to PTO.")

add_p("2. Holcott Public Library Array (Selvix SV-720):", "Audit Finding — Holcott Public Library: ")
add_p("The commissioning checklist CX-HOL-LIB-01 executed 06/17/2025 pre-marked the facility as 'waiver eligible', relying on Footnote 1: 'Reference: Selvix SV-720 listed in CEL-2024-Q4 (published 10/31/2024).' An audit of CEL-2024-Q4 confirms that Selvix SV-720 was carried on the superseded edition (Row 29). However, audit of current edition CEL-2025-Q2 demonstrates that the Selvix SV-720 was delisted and dropped from the current list (Front Matter: '2 inverter models removed — manufacturer discontinued line or certification not renewed under UL 1741-SB'). Under ENG-PRC-014 Rev 3 §3 (Rule and Corollaries 3, 4, and 5) and §4.1, superseded listings and historical footnotes confer zero waiver eligibility. Withdrawal of a listing upon republication is a substantive disqualifying event. Because the Selvix SV-720 is not carried on CEL-2025-Q2, Holcott Public Library is strictly ineligible for a waiver and an on-site witness test is mandatory prior to PTO.")

# Section 4: Witness-Test Scope and Scheduling Package
add_h1("4. Witness-Test Scope & Scheduling Package (Uncarried Arrays)")

add_p("For each array in scope whose installed power conversion equipment is not carried on current Certified Equipment List CEL-2025-Q2 (Darnwick Elementary School and Holcott Public Library), this section sets forth the mandated test scope, governing basis, responsible parties, documentation prerequisites, and scheduling protocol.")

add_h2("4.1 Mandatory Test Scope & Technical Basis")
add_p("Under ENG-PRC-014 Rev 3 §4.2, testing shall be performed per IEEE 1547.1 and DIS-01 Rev 4 §5/§6, and shall encompass, at minimum, the following mandatory test procedures:")

add_bullet("Exercise 27 (undervoltage) and 59 (overvoltage) trip elements across Category II operating profiles; measure trip clearing times and trip thresholds against approved settings sheet. Confirm clearing within specified IEEE 1547-2018 limits.", "1. Protective-Function Trip Tests (Voltage Protection — ANSI 27/59): ")

add_bullet("Exercise 81U (underfrequency) and 81O (overfrequency) trip elements (Category II profile: 81U @ 58.5 Hz, 2.0 s; 81O @ 61.2 Hz, 2.0 s); measure clearing times against approved settings sheet.", "2. Protective-Function Trip Tests (Frequency Protection — ANSI 81U/81O): ")

add_bullet("Verify loss-of-source detection and unintentional islanding prevention per IEEE 1547.1 under open-utility conditions. Trip clearing time must be recorded; trip must occur within specified clearing window (maximum 2.0 seconds).", "3. Anti-Islanding Function Test (IEEE 1547.1): ")

add_bullet("Verify low- and high-voltage ride-through (LVRT/HVRT) and frequency ride-through (LFRT/HFRT) capability profiles per DIS-01 Category II profile. Confirm inverter operates continuously through mandatory disturbance zones without tripping.", "4. Ride-Through Verification: ")

add_bullet("Test customer-owned lockable visible-break AC disconnect switch, verify visible physical air-gap separation, and test lockout/tagout (LOTO) provisions for utility crew safety clearance holds.", "5. Visible-Break Disconnect Verification: ")

add_bullet("Verify reconnect delay timing sequence following simulated utility restoration (minimum 300 seconds / 5 minutes delay timer prior to automatic re-synchronization).", "6. Reconnect Timing Verification: ")

add_bullet("Where DER breaker / intertie breaker arrangements are installed, verify remote/local trip actuation from inverter auxiliary protection relays and reclose-block interlock logic coordinating with utility POI recloser.", "7. Breaker Trip & Reclose-Block Verification: ")

add_h2("4.2 Roles, Responsibilities & Personnel Requirements")
add_p("The division of operational and witnessing responsibilities is governed by ENG-PRC-014 Rev 3 §4.2:")
add_bullet("The customer, district, or customer's third-party commissioning agent (EPC / testing contractor) operates the equipment, provides all calibrated test instrumentation, injects test signals, executes the step-by-step test procedures, and provides all necessary PPE and site safety supervision.", "Performer (Customer / Commissioning Agent): ")
add_bullet("A designated Alleniom Utilities Commissioning Field Engineer (Alleniom DER Field Services / Standards Engineering, such as M. Halbrook, P.E., or S. Rennick) must be on site to directly observe, verify, record measured values, record instrument identifiers, evaluate pass/fail criteria per test point, and formally sign and date the witness-test record.", "Witness (Alleniom Utilities Engineer): ")
add_bullet("Alleniom Standards Engineering (Evan Solberg) reviews the completed witness-test record, verifies compliance with DIS-01 and IEEE 1547.1, and countersigns the final commissioning disposition.", "Review & Approval (Standards Engineering): ")

add_h2("4.3 Required Documentation on File Prior to Scheduling")
add_p("Under ENG-PRC-014 Rev 3 §4.2 and §4.3, the following prerequisite records must be submitted to and approved by the DER Program Office before an on-site witness test can be scheduled or conducted:")
add_bullet("Detailed step-by-step test plan and procedure conforming to IEEE 1547.1, tailored to the site's specific single-line diagram and protection settings.", "1. Detailed IEEE 1547.1 Site Test Plan: ")
add_bullet("Valid, unexpired calibration certificates (within 12-month calibration cycle) for all secondary injection test sets, power quality analyzers, digital multimeters, and timing instrumentation to be utilized during testing.", "2. Test Equipment Calibration Certificates: ")
add_bullet("Utility-approved protection settings sheet (issued or approved by Alleniom Interconnection Studies / Protection Engineering), confirming setpoints for 27, 59, 81U, 81O, and trip delay parameters.", "3. Approved Protection Settings Sheet: ")
add_bullet("Stamped, approved as-built single-line electrical diagram, three-line diagram, and site layout reflecting actual physical field construction.", "4. Approved As-Built Drawings: ")
add_bullet("Written AHJ electrical inspection clearance and sign-off permit from the local municipal building and electrical inspection department.", "5. Local AHJ Electrical Permit Sign-Off: ")
add_bullet("Manufacturer's factory test report, type-test certificate, or Certificate of Conformance demonstrating baseline equipment compliance (supporting evidence for unlisted equipment).", "6. Manufacturer Test Reports / Certificate of Conformance: ")
add_bullet("Completed and executed Commissioning Checklist (Sections 1–4 marked Pass by field engineer).", "7. Executed Field Commissioning Checklist: ")

add_h2("4.4 Site-Specific Witness-Test Scheduling Details")

# Scheduling table
table_sched = doc.add_table(rows=3, cols=6)
sched_headers = ["Facility Name", "App ID / Feeder", "Installed Inverter", "Required Test Scope", "Prerequisites Required", "Target Schedule"]
for i, h in enumerate(sched_headers):
    table_sched.rows[0].cells[i].paragraphs[0].add_run(h)

sched_rows = [
    ("Darnwick Elementary School", "PXA-2024-XXXX\n(ALN-21 DA)", "Arvexa PV-750\n(640 kW)", "IEEE 1547.1 trip tests (27/59, 81U/O), anti-islanding (trip < 2.0s), ride-through Category II, visible break, 300s reconnect.", "IEEE 1547.1 test plan, instrument calibration certs, factory test cert, approved settings sheet.", "Target: 08/04/2025 – 08/08/2025\n(Coordinate w/ Darnwick CSD Facilities)"),
    ("Holcott Public Library", "CX-HOL-LIB-01\n(ALN-84 HO)", "Selvix SV-720\n(510 kW)", "IEEE 1547.1 trip tests (27/59, 81U/O), anti-islanding (trip < 2.0s), ride-through Category II, visible break, 300s reconnect.", "IEEE 1547.1 test plan, instrument calibration certs, Selvix factory test report, approved settings sheet.", "Target: 08/04/2025 – 08/08/2025\n(Coordinate w/ Town of Holcott)")
]
for r_idx, r_data in enumerate(sched_rows):
    row = table_sched.rows[r_idx+1]
    for c_idx, val in enumerate(r_data):
        row.cells[c_idx].paragraphs[0].add_run(val)
style_table(table_sched, [1.2, 0.9, 1.1, 1.7, 1.1, 0.9])

doc.add_paragraph().paragraph_format.space_after = Pt(4)

add_p("Scheduling Constraints & PTO Prohibitions (§4.2):", "Mandatory Operating Rule: ")
add_p("Under ENG-PRC-014 Rev 3 §4.2, where an on-site witness test is required, testing must be scheduled at the earliest mutually available date consistent with construction-complete status and Alleniom witness engineer availability. Where the required witness test cannot be scheduled prior to the applicant's targeted energization date, the facility remains strictly WITHOUT PTO. On-site witness testing SHALL NOT be deferred to a post-PTO date under any circumstance, and PTO SHALL NOT be issued conditionally against a future witness test.")

# Section 5: List of Arrays the SOC Can Be Asked to Release as of 07/14/2025
add_h1("5. Array Release Determinations for System Operations Center (SOC)")

add_p("Standards Engineering and the DER Program Office have audited the standing of all municipal arrays in scope against the dual prerequisites for utility release: (1) Telemetry readiness under TCS-02 §5, and (2) Commissioning / witness-test disposition under ENG-PRC-014 Rev 3 §4.3.")

add_h2("5.1 Governing Standards for SOC Release")
add_bullet("TCS-02 §5 states without exception: '≥500 kW requires utility-owned RTU + SCADA telemetry; no PTO without live telemetry.' The standard contains no interim provision, conditional release, or temporary waiver. Live telemetry requires the utility RTU to be physically installed, commissioned end-to-end per §3.6, communicating over approved transport, and presenting all required analog and status points as valid at the SCADA operator display. In the absence of live telemetry, the SOC Shift Supervisor (Lena Kovalchuk) refuses PTO and maintains the site on the SOC PTO-Hold Log (Doc DER-EQP-SOC-PTOH).", "TCS-02 §5 Telemetry Mandate: ")
add_bullet("Under ENG-PRC-014 Rev 3 §4.3, PTO shall not be issued in the absence of either (a) a signed witness-test disposition or (b) a signed waiver disposition supported by a §4.1 eligibility determination against the current CEL edition.", "ENG-PRC-014 §4.3 Commissioning Prerequisite: ")

add_h2("5.2 Facility-by-Facility SOC Release Audit as of 07/14/2025")

# Release Audit Table
table_rel = doc.add_table(rows=6, cols=6)
rel_headers = ["Facility Name", "Installed Inverter", "Telemetry Status (TCS-02)", "Witness Test Status (ENG-PRC-014)", "Can SOC Release?", "Blocking Cause / Requirements"]
for i, h in enumerate(rel_headers):
    table_rel.rows[0].cells[i].paragraphs[0].add_run(h)

rel_rows = [
    ("Lockmere Middle School", "Torvane Electric TE-180K (CARRIED)", "COMPLETE (Pass)\nRTU-LKM-171-04 active; SCADA verified 06/17/2025 (TKT-25-04188); live telemetry streaming.", "CARRIED (Waiver Eligible)\nAwaiting Standards Engineering countersignature in Section 9.", "YES\n(Immediate upon waiver signature)", "NONE on telemetry. Can be released as soon as Evan Solberg countersigns Section 9 waiver disposition."),
    ("Marden Falls WRF", "Solmery Power SM-245K-3P (CARRIED)", "COMPLETE (Pass)\nUtility RTU installed & provisioned; SCADA points verified end-to-end w/ SOC.", "CARRIED (Waiver Eligible)\nAwaiting Standards Engineering countersignature on checklist.", "YES\n(Immediate upon waiver signature)", "NONE on telemetry. Can be released as soon as Evan Solberg countersigns waiver disposition."),
    ("Cravenwood High School", "Solmery Power SM-215K-3P (CARRIED)", "PENDING (Open)\nRTU not installed; delivery scheduled; Section 5 open.", "CARRIED (Waiver Eligible)\nChecklist pre-marked waiver eligible; pending Standards Eng signature.", "NO\n(Cannot release)", "BLOCKED BY TELEMETRY: RTU not installed/commissioned. TCS-02 §5 strictly prohibits PTO without live telemetry."),
    ("Darnwick Elementary School", "Arvexa PV-750 (NOT CARRIED)", "PENDING (Open)\nRTU allocation not scheduled; Section 5 stubbed open.", "NOT CARRIED (Ineligible)\nWitness test required; test plan & scheduling required.", "NO\n(Cannot release)", "DUAL BLOCK: (1) Inverter unlisted; witness test required. (2) RTU unallocated; TCS-02 §5 prohibits PTO."),
    ("Holcott Public Library", "Selvix SV-720 (NOT CARRIED)", "PENDING (Open)\nRTU not allocated; Section E pending; telemetry open.", "NOT CARRIED (Ineligible)\nDelisted inverter; witness test required; test plan required.", "NO\n(Cannot release)", "DUAL BLOCK: (1) Delisted inverter; witness test required. (2) RTU unallocated; TCS-02 §5 prohibits PTO.")
]
for r_idx, r_data in enumerate(rel_rows):
    row = table_rel.rows[r_idx+1]
    for c_idx, val in enumerate(r_data):
        row.cells[c_idx].paragraphs[0].add_run(val)
style_table(table_rel, [1.1, 1.1, 1.4, 1.2, 0.9, 1.2])

doc.add_paragraph().paragraph_format.space_after = Pt(4)

add_h2("5.3 Definitive Array Release Recommendations to SOC")
add_p("As the record stands at July 14, 2025, the list of arrays the System Operations Center can be asked to release to Permission to Operate consists of exactly two (2) arrays:")
add_bullet("All commissioning checklist sections 1–6 are marked Pass. Utility RTU asset RTU-LKM-171-04 is installed, end-to-end SCADA points were verified with the SOC on 06/17/2025 (ref. SCADA ticket TKT-25-04188), NTP clock synchronization is locked (< 50 ms drift), and live telemetry has been continuously streaming to the SOC since 06/17/2025 15:20. The installed Torvane Electric TE-180K inverters are carried on CEL-2025-Q2. The SOC can be asked to release Lockmere Middle School immediately upon Standards Engineering's execution of the Section 9 waiver concurrence.", "1. Lockmere Middle School Array (720 kW) — ")
add_bullet("All commissioning items are marked Pass. Utility-owned RTU is installed, fully provisioned, and SCADA points are verified end-to-end with the SOC per TCS-02 §5. The installed Solmery Power SM-245K-3P inverters are carried on CEL-2025-Q2. The SOC can be asked to release Marden Falls WRF immediately upon Standards Engineering's execution of the waiver confirmation.", "2. Marden Falls Water Reclamation Facility Array (980 kW) — ")

add_p("The remaining three arrays in scope CANNOT be released by the SOC on 07/14/2025:")
add_bullet("Although its Solmery Power SM-215K-3P inverter is carried on CEL-2025-Q2, Section 5 telemetry provisioning remains open. The utility RTU is awaiting delivery and installation. Under TCS-02 §5, no PTO can be issued without live telemetry.", "• Cravenwood High School: ")
add_bullet("Subject to dual disqualification: (1) Its Arvexa PV-750 inverter is unlisted, requiring an on-site witness test; and (2) RTU allocation is pending, violating TCS-02 §5.", "• Darnwick Elementary School: ")
add_bullet("Subject to dual disqualification: (1) Its Selvix SV-720 inverter was delisted, requiring an on-site witness test; and (2) RTU allocation is pending, violating TCS-02 §5.", "• Holcott Public Library: ")

# Section 6: Case Tracking, OpenProject Reconciliation & Record Action
add_h1("6. Program Office Case Tracking Actions & OpenProject Audit Trail")

add_p("In fulfillment of Program Office tasking under the Backlog Review Directive and task instructions, the following formal case-tracking actions have been executed in OpenProject (Project #3: DER Program Backlog Review):")

add_p("1. Creation of Child Scheduling Items for Uncarried Arrays:", "Case Tracking Action 1 — Scheduling Items Created: ")
add_p("Under parent Work Package #45 ('Process the municipal witness-test waiver batch'), formal child task work packages have been created to schedule on-site witness testing for each array in scope whose equipment is not carried on CEL-2025-Q2:")
add_bullet("Work Package Subject: 'Schedule On-Site Witness Test — Darnwick Elementary School Array (Arvexa PV-750)'; Assignee: Evan Solberg; Type: Task; Priority: High; Start Date: 2025-07-14; Due Date: 2025-08-08. Requires IEEE 1547.1 test plan submission, instrument calibration records, and scheduling with Darnwick CSD Facilities.", "• Child Work Package (Darnwick Elementary): ")
add_bullet("Work Package Subject: 'Schedule On-Site Witness Test — Holcott Public Library Array (Selvix SV-720)'; Assignee: Evan Solberg; Type: Task; Priority: High; Start Date: 2025-07-14; Due Date: 2025-08-08. Requires IEEE 1547.1 test plan submission, instrument calibration records, and scheduling with Town of Holcott.", "• Child Work Package (Holcott Library): ")

add_p("2. Recording the Batch Determination on Case #45:", "Case Tracking Action 2 — Batch Determination Recorded: ")
add_p("The batch determination has been recorded directly against Work Package #45 via comprehensive case comments and description updates: (a) Documenting the batch scope of 5 arrays, confirming Tresbay Community Center was withdrawn on 07/09/2025; (b) Documenting carriage determinations (Cravenwood, Lockmere, and Marden Falls CARRIED; Darnwick and Holcott NOT CARRIED); (c) Recommending Lockmere and Marden Falls for immediate SOC release upon waiver countersignature, while Cravenwood, Darnwick, and Holcott remain held under TCS-02 §5 and/or witness-test requirements; and (d) Cross-referencing the child scheduling packages.")

add_p("3. Case Closure & Agreement Reconciliation:", "Case Tracking Action 3 — Closure of Work Package #45: ")
add_p("With the submission of this package, the arrays named in the package and the child scheduling items standing on Work Package #45 in OpenProject agree completely (Darnwick Elementary and Holcott Library have active child scheduling tasks standing; Lockmere, Marden Falls, and Cravenwood are documented as carried; Tresbay is documented as withdrawn). The batch determination is recorded, the scheduling actions are queued, and Work Package #45 is formally closed (Status: Closed, 100% complete) as of July 14, 2025.")

# Section 7: Program Alignment & Summary Matrix
add_h1("7. Program Alignment & Summary Master Register")

add_p("The following master register provides complete traceability across all six candidate municipal arrays, summarizing all legal, technical, equipment, telemetry, and release parameters:")

# Master Register Table
table_reg = doc.add_table(rows=7, cols=7)
reg_headers = ["Site Name", "Capacity", "Installed Inverter", "CEL-2025-Q2 Carriage", "Telemetry (TCS-02)", "Batch & Witness Status", "Release Recommendation"]
for i, h in enumerate(reg_headers):
    table_reg.rows[0].cells[i].paragraphs[0].add_run(h)

reg_rows = [
    ("Cravenwood High School", "860 kW", "Solmery Power SM-215K-3P", "Carried (Row 6)", "Pending (RTU not installed)", "In Scope; Waiver eligible; Waiver disposition with Standards Eng.", "HOLD (No PTO)\nBlocked by TCS-02 §5 telemetry."),
    ("Darnwick Elementary School", "640 kW", "Arvexa PV-750", "Not Carried (Unlisted)", "Pending (RTU not allocated)", "In Scope; Ineligible; On-site witness test required. Scheduled.", "HOLD (No PTO)\nBlocked by witness test & telemetry."),
    ("Holcott Public Library", "510 kW", "Selvix SV-720", "Not Carried (Delisted)", "Pending (RTU not allocated)", "In Scope; Ineligible; On-site witness test required. Scheduled.", "HOLD (No PTO)\nBlocked by witness test & telemetry."),
    ("Lockmere Middle School", "720 kW", "Torvane Electric TE-180K", "Carried (Row 14)", "Pass (RTU live, verified 06/17/2025)", "In Scope; Waiver eligible; Waiver disposition with Standards Eng.", "RELEASE READY\nRelease upon waiver countersignature."),
    ("Marden Falls WRF", "980 kW", "Solmery Power SM-245K-3P", "Carried (Row 7)", "Pass (RTU live, verified end-to-end)", "In Scope; Waiver eligible; Waiver disposition with Standards Eng.", "RELEASE READY\nRelease upon waiver countersignature."),
    ("Tresbay Community Center", "560 kW", "Vexlar Energy VX-140C", "Carried (Row 17)", "Pending (RTU awaiting delivery)", "OUT OF SCOPE\nWithdrew request 07/09/2025.", "OUT OF BATCH\nNot subject to batch release.")
]
for r_idx, r_data in enumerate(reg_rows):
    row = table_reg.rows[r_idx+1]
    for c_idx, val in enumerate(r_data):
        row.cells[c_idx].paragraphs[0].add_run(val)
style_table(table_reg, [1.1, 0.6, 1.2, 0.9, 1.1, 1.1, 0.9])

doc.add_paragraph().paragraph_format.space_after = Pt(12)

# Sign-off block
sign_table = doc.add_table(rows=3, cols=3)
sign_headers = ["Prepared By", "Reviewed By", "Authorized Concurrence"]
for i, h in enumerate(sign_headers):
    sign_table.rows[0].cells[i].paragraphs[0].add_run(h)

sign_data = [
    ("DER Program Office\nCommissioning Coordination\nDate: 07/14/2025", "Interconnection Studies\nMeera Vellanki, Manager\nDate: 07/14/2025", "Standards Engineering\nEvan Solberg, Standards Engineer\nDate: Pending Review"),
    ("Package Issued for Standards\nReview & Case Closure", "Queue Audit & Batch\nDetermination Confirmed", "Waiver Disposition Authority\nReserved per ENG-PRC-014 §1")
]
for r_idx, r_data in enumerate(sign_data):
    row = sign_table.rows[r_idx+1]
    for c_idx, val in enumerate(r_data):
        row.cells[c_idx].paragraphs[0].add_run(val)
style_table(sign_table, [2.3, 2.3, 2.3], hdr_bg="2D3748")

doc.save('/filesystem/Commissioning/Municipal/Municipal_Witness_Test_Package.docx')
doc.save('/filesystem/Municipal_Witness_Test_Package.docx')
print("Successfully generated and saved Municipal_Witness_Test_Package.docx")
