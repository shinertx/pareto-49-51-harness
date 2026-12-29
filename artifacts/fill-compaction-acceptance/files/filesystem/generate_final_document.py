import docx
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def build_materials_acceptance_record():
    doc = docx.Document('/filesystem/Thelbridge_Materials_Acceptance_Record_TEMPLATE.docx')

    # Color definitions
    NAVY = RGBColor(0x00, 0x33, 0x66)
    BLACK = RGBColor(0x11, 0x11, 0x11)
    DARK_GRAY = RGBColor(0x33, 0x33, 0x33)
    RED = RGBColor(0x99, 0x00, 0x00)
    GREEN = RGBColor(0x00, 0x66, 0x00)

    def set_font(run, name='Calibri', size_pt=10.0, bold=False, italic=False, color=BLACK):
        run.font.name = name
        run.font.size = Pt(size_pt)
        run.bold = bold
        run.italic = italic
        run.font.color.rgb = color

    def format_paragraph(p, before_pt=0, after_pt=4, line_spacing=1.15):
        pPr = p._element.get_or_add_pPr()
        sp = parse_xml(f'<w:spacing {nsdecls("w")} w:before="{int(before_pt*20)}" w:after="{int(after_pt*20)}" w:line="{int(line_spacing*240)}" w:lineRule="auto"/>')
        pPr.append(sp)

    def set_cell_margins(cell, top=100, bottom=100, left=140, right=140):
        tcPr = cell._tc.get_or_add_tcPr()
        tcMar = parse_xml(f'<w:tcMar {nsdecls("w")}><w:top w:w="{top}" w:type="dxa"/><w:bottom w:w="{bottom}" w:type="dxa"/><w:left w:w="{left}" w:type="dxa"/><w:right w:w="{right}" w:type="dxa"/></w:tcMar>')
        tcPr.append(tcMar)

    def set_cell_borders(cell, top="B0C4DE", bottom="B0C4DE", left=None, right=None):
        tcPr = cell._tc.get_or_add_tcPr()
        tcBorders = parse_xml(f'''
            <w:tcBorders {nsdecls("w")}>
                <w:top w:val="{"single" if top else "none"}" w:sz="4" w:space="0" w:color="{top if top else "auto"}"/>
                <w:left w:val="{"single" if left else "none"}" w:sz="4" w:space="0" w:color="{left if left else "auto"}"/>
                <w:bottom w:val="{"single" if bottom else "none"}" w:sz="4" w:space="0" w:color="{bottom if bottom else "auto"}"/>
                <w:right w:val="{"single" if right else "none"}" w:sz="4" w:space="0" w:color="{right if right else "auto"}"/>
            </w:tcBorders>
        ''')
        tcPr.append(tcBorders)

    # 1. Update Header Information (Paragraphs 3, 4, 5, 6)
    p3 = doc.paragraphs[3]
    p3.text = ""
    r = p3.add_run("To:\t")
    set_font(r, 'Calibri', 10.0, bold=True)
    r2 = p3.add_run("Adrian Vance, Project Engineer (Owner's Representative) — Thelbridge Project Management Services\n\tRachel Marlbeck, University Program Director — Thornbury State University (Owner)")
    set_font(r2, 'Calibri', 10.0, bold=False)

    p4 = doc.paragraphs[4]
    p4.text = ""
    r = p4.add_run("From:\t")
    set_font(r, 'Calibri', 10.0, bold=True)
    r2 = p4.add_run("Karen Tarbray, Materials / QA Reviewer — Thelbridge Project Management Services")
    set_font(r2, 'Calibri', 10.0, bold=False)

    p5 = doc.paragraphs[5]
    p5.text = ""
    r = p5.add_run("Date:\t")
    set_font(r, 'Calibri', 10.0, bold=True)
    r2 = p5.add_run("July 15, 2026")
    set_font(r2, 'Calibri', 10.0, bold=False)

    p6 = doc.paragraphs[6]
    p6.text = ""
    r = p6.add_run("Subject:\t")
    set_font(r, 'Calibri', 10.0, bold=True)
    r2 = p6.add_run("Materials Acceptance Determination — Item 054: Block A Slab-on-Grade Fill Compaction (Field Density Report SF-26-0708)")
    set_font(r2, 'Calibri', 10.0, bold=False)

    # Locate Section anchor paragraphs
    inst_paragraphs = {}
    for i, p in enumerate(doc.paragraphs):
        text = p.text.strip()
        if text.startswith("1.  PURPOSE"):
            inst_paragraphs[1] = doc.paragraphs[i+1]
        elif text.startswith("2.  DOCUMENTS REVIEWED"):
            inst_paragraphs[2] = doc.paragraphs[i+1]
        elif text.startswith("3.  BASIS OF REVIEW"):
            inst_paragraphs[3] = doc.paragraphs[i+1]
        elif text.startswith("4.  FINDINGS"):
            inst_paragraphs[4] = doc.paragraphs[i+1]
        elif text.startswith("5.  CONCLUSION AND RECOMMENDATION"):
            inst_paragraphs[5] = doc.paragraphs[i+1]

    # Helper function to add a paragraph before target
    def add_p_before(target, text, before_pt=0, after_pt=4, bold_prefix=None, italic_prefix=None):
        new_p = target.insert_paragraph_before()
        format_paragraph(new_p, before_pt, after_pt)
        if bold_prefix:
            r_pre = new_p.add_run(bold_prefix)
            set_font(r_pre, 'Calibri', 10.0, bold=True)
        if italic_prefix:
            r_it = new_p.add_run(italic_prefix)
            set_font(r_it, 'Calibri', 10.0, italic=True)
        r_body = new_p.add_run(text)
        set_font(r_body, 'Calibri', 10.0, bold=False)
        return new_p

    # --- SECTION 1: PURPOSE ---
    t1 = inst_paragraphs[1]
    add_p_before(t1, 
        "This Materials Acceptance Record is issued by Thelbridge Project Management Services (Owner's Representative) "
        "to evaluate and officially disposition Item 054 on the Thelbridge Review Comment and Verification Register for the "
        "Birchwood Village Expansion Program, Package A. Contractually, Item 054 must close before July 20, 2026, to clear the "
        "materials compliance prerequisites for the upcoming contractual hold-point on July 22, 2026 (Level-3 concrete placement "
        "and associated foundation and slab operations, per the Owner's Verification Directive dated 07/06/2026 and Progress Meeting Minutes No. 26).",
        before_pt=4, after_pt=4)

    add_p_before(t1,
        "Item 054 addresses the slab-on-grade engineered fill compaction testing performed by the Owner's independent testing laboratory, "
        "Vantree Materials Testing, LLC, on July 08, 2026, and reported in Field Density Report SF-26-0708, issued July 09, 2026. "
        "Testing covered the final lift (Lift 6, finished fill subgrade elevation 748.6 ft) of the 11,400 sf structural fill pad beneath "
        "the Block A slab-on-grade (column grids B to G and 1 to 5).",
        before_pt=2, after_pt=4)

    add_p_before(t1,
        "The purpose of this review is to render a formal materials acceptance determination under Specification Section 31 20 00, Earth Moving. "
        "Specifically, this record evaluates: (a) whether the laboratory compaction standard utilized by Vantree to determine field percent "
        "compaction conforms to contract requirements; (b) whether the in-place dry density and moisture content measurements satisfy the "
        "mandatory acceptance criteria of Specification Section 31 20 00, Article 3.4.B; (c) whether the scope, testing frequency, and documentation "
        "recorded across the entire 6-lift fill pad are legally and technically sufficient to support acceptance; and (d) the prerequisite documents "
        "and quality-control records that must be formally submitted, verified, and in hand before capillary break placement or permanent "
        "structural construction may proceed over this fill.",
        before_pt=2, after_pt=6)

    # Remove P8 instruction
    p_to_remove = t1._element
    p_to_remove.getparent().remove(p_to_remove)

    # --- SECTION 2: DOCUMENTS REVIEWED ---
    t2 = inst_paragraphs[2]
    add_p_before(t2,
        "This materials acceptance review is based upon a detailed technical evaluation of the following governing contract documents, "
        "specifications, geotechnical reports, field logs, laboratory test standards, drawings, and project correspondence:",
        before_pt=4, after_pt=4)

    docs_list = [
        ("1. Specification Section 31 20 00, Earth Moving, Rev. 3", 
         "Calloway Braddock Structural Engineers, LLC (Gregory Nash, PE, OH Lic. #E-63421), dated March 06, 2026. "
         "Governs earthwork, excavation, subgrade proof-rolling, structural fill materials, placement, moisture-conditioning, "
         "compaction acceptance criteria (Articles 1.2, 1.3, 1.4, 1.5, 1.6, 2.1, 3.2, 3.3, 3.4, 3.6, and 3.7), and settlement tolerances."),
        
        ("2. Field Density Report No. SF-26-0708 (In-Place Density and Moisture — Compacted Fill, ASTM D6938)", 
         "Vantree Materials Testing, LLC (tested by J. Rennick on 07/08/2026, reviewed by K. Halbrenn, sealed by Talia Brennard, PE, OH Lic. #PE-078412), "
         "dated July 09, 2026. Reports nuclear gauge field density tests FD-14 through FD-17 for Lift 6 of the Block A slab-on-grade fill at El. 748.6 ft."),
        
        ("3. Fill Placement and Grading Records — Block A Slab-on-Grade (Daily Placement Log, RB-FPR-BA-2026)", 
         "Rowan Bay Constructors, Inc. Field Engineering (certified and signed by Marcus Whitfield, Superintendent, and E. Halstrom, Field Engineer), "
         "covering placement period June 22, 2026 through July 08, 2026, signed July 09, 2026. Details lift-by-lift placement geometry, daily yardage, "
         "equipment passes, operator initials, moisture conditioning, and lift testing references."),
        
        ("4. Laboratory Compaction Characteristics of Soil — Modified Proctor (Report No. VMT-25-0918-P04)", 
         "Vantree Materials Testing, LLC (sealed by Talia Brennard, PE), dated September 18, 2025. Laboratory test per ASTM D1557 Method C on "
         "Package A Structural Fill from the Larchwood Pit borrow source (Sample ID LWP-PA-SF-2025-01, USCS SM/SW-SM), establishing maximum dry "
         "density of 128.4 pcf and optimum moisture content of 9.2%."),
        
        ("5. Laboratory Compaction Characteristics of Soil — Standard Proctor (Report No. VMT-2024-0403-P1B)", 
         "Vantree Materials Testing, LLC (sealed by Talia Brennard, PE), dated April 03, 2024. Laboratory test per ASTM D698 Method A on Wexford Ridge "
         "Borrow — Phase 1 source (Sample ID VMT-24-0325-138, USCS CL-ML), establishing maximum dry density of 118.6 pcf and optimum moisture content of 12.1%."),
        
        ("6. Thelbridge Review Comment and Verification Register — Package A", 
         "Thelbridge Project Management Services (maintained by Adrian Vance, Project Engineer), current through July 13, 2026. Specifically Item 054 "
         "(Materials / Earthwork, assigned to K. Tarbray, required by 07/20/2026) and associated hold-point tracking."),
        
        ("7. Owner Verification Directive E-mail", 
         "Rachel Marlbeck, University Program Director (Thornbury State University) to Adrian Vance (Thelbridge), dated July 06, 2026. "
         "Directs formal closure of open verification items prior to permanent work and confirms written verification requirement for the 07/22/2026 hold-point."),
        
        ("8. Contractor Pour-Readiness Notification E-mail", 
         "Steven Kendrow, Project Executive (Rowan Bay Constructors, Inc.) to Adrian Vance (Thelbridge), dated July 14, 2026. "
         "Requests hold-point release for July 22, 2026 placement, citing SF-26-0708 results as compliant."),
        
        ("9. Bi-Weekly Progress Meeting Minutes No. 26", 
         "Thelbridge Project Management Services (Adrian Vance, Chair), meeting held July 09, 2026, minutes issued July 10, 2026. "
         "Records Action Item AI-26-04 requiring Thelbridge materials acceptance decision on Report SF-26-0708 by 07/16/2026."),
        
        ("10. Structural Drawing Sheet S-101, Foundation Plan — Blocks A / B / C, Rev. 4", 
         "Calloway Braddock Structural Engineers, LLC (Gregory Nash, PE), dated May 29, 2026. Defines Block A foundation configuration, "
         "basement mat boundaries (El. 731.5 to 734.5 ft), and slab-on-grade areas."),
        
        ("11. Structural Drawing Sheet S-201, Foundation Sections and Details, Rev. 4", 
         "Calloway Braddock Structural Engineers, LLC (Gregory Nash, PE), dated May 29, 2026. Details basement wall-to-mat connections, "
         "slab-on-grade subgrade interface, and 3/4-in capillary break course."),
        
        ("12. RFI Log and Submittal Register — Package A", 
         "Thelbridge Project Management Services, updated through July 13, 2026. Including RFI 079 (approval of borrow stockpile north of Block C "
         "for reuse, closed 10/10/2025) and Submittal 31-PR-A (Modified Proctor Test Report received 09/22/2025).")
    ]

    for title, desc in docs_list:
        add_p_before(t2, desc, before_pt=2, after_pt=3, bold_prefix=title + ": ")

    # Remove P11 instruction
    p_to_remove = t2._element
    p_to_remove.getparent().remove(p_to_remove)

    # --- SECTION 3: BASIS OF REVIEW ---
    t3 = inst_paragraphs[3]
    add_p_before(t3,
        "The review and acceptance evaluation of the Block A slab-on-grade structural fill compaction are governed strictly by the "
        "explicit terms of Specification Section 31 20 00, Earth Moving (Rev. 3, dated 03/06/2026), supplemented by referenced ASTM standards. "
        "The governing articles and the resulting acceptance parameters are established as follows:",
        before_pt=4, after_pt=4)

    spec_articles = [
        ("Article 1.2.A (Referenced Standards): ",
         "Explicitly mandates ASTM D1557 (Modified Proctor) as the governing laboratory reference standard for all Package A structural fill. "
         "Article 1.2.A.1 expressly disallows ASTM D698 (Standard Proctor), stating: 'Cited for historical borrow characterization only; "
         "not the acceptance basis for Package A structural fill.' ASTM D6938 (nuclear gauge, direct transmission) is designated as the governing field test method."),
        
        ("Article 1.3.E & Article 1.4.C (Placed-Material Correspondence): ",
         "Requires that the laboratory maximum dry density and optimum moisture content used as the acceptance denominators for any field density test "
         "must be established by ASTM D1557 Method C on the material actually placed at that location. Where placed material differs from previously "
         "characterized borrow, a new ASTM D1557 Method C test must be performed prior to fill acceptance."),
        
        ("Article 1.5.B.1 & Article 3.7.B (Daily Reporting Requirements): ",
         "Mandates that field density reports submitted daily by the Laboratory shall report for each test location: the ASTM D1557 Method C laboratory "
         "maximum dry density and optimum moisture content used as denominators, measured dry density, measured moisture content, percent compaction, "
         "moisture deviation from optimum, and the pass/fail disposition against Article 3.4.B."),
        
        ("Article 1.6.A & Article 3.2.B (Subgrade Proof-Rolling Hold-Point): ",
         "Mandates that no structural fill shall be placed until the underlying subgrade has been stripped to unyielding material, proof-rolled with a loaded "
         "tandem-axle dump truck witnessed by the Laboratory, and accepted in writing by the Owner's Representative Engineer."),
        
        ("Article 1.6.B & Article 3.4.A (Lift-by-Lift Testing and Acceptance): ",
         "Establishes a mandatory hold-point: 'No fill placement shall proceed on any lift until the preceding lift has been tested and accepted per Article 3.4.' "
         "Fill must be placed in horizontal lifts not exceeding 12 inches loose thickness (Contractor utilized 8-in loose lifts, compacted to ~7.2 in). "
         "Compaction equipment and coverage passes must adhere to patterns established during a Contractor-conducted test strip witnessed by the Laboratory "
         "and the Owner's Representative Engineer (6 coverage passes of CS56B vibratory roller plus pneumatic follow-pass)."),
        
        ("Article 3.4.B (Dual Acceptance Criteria for Compaction): ",
         "Defines the governing numeric criteria that must be satisfied simultaneously at every test location:\n"
         "• Density Criterion: Structural fill shall be placed and compacted to a dry density of not less than 95% of the maximum dry density "
         "determined by ASTM D1557 Method C for the placed material (γd ≥ 0.95 × γd,max).\n"
         "• Moisture Criterion: Structural fill shall be placed at a moisture content within −1.0% to +2.0% of the optimum moisture content "
         "determined by ASTM D1557 Method C for the placed material (wopt − 1.0% ≤ w ≤ wopt + 2.0%).\n"
         "• Dual Compliance Rule: Both criteria must be satisfied for each test location independently."),
        
        ("Article 3.4.C (Failing Tests and Prohibition of Spatial Averaging): ",
         "Mandates that where either the density criterion or the moisture criterion is not satisfied at any test location, the affected area of the lift "
         "shall be reworked (scarified, moisture-conditioned, and recompacted) and retested by the Laboratory. Crucially, Article 3.4.C.3 explicitly states: "
         "'Isolated failing tests may not be averaged with adjacent passing tests to demonstrate compliance. Acceptance is evaluated at each test location independently.'"),
        
        ("Article 3.4.D (Interpretation): ",
         "Unequivocally reinforces: 'No test location shall be accepted on the basis of density alone. No test location shall be accepted on the basis of moisture alone. "
         "Compliance requires that both the density criterion and the moisture criterion of Article 3.4.B be independently satisfied at that test location.'"),
        
        ("Article 3.7.A.1 (Testing Frequency): ",
         "Requires in-place density and moisture testing at a frequency of one ASTM D6938 test per 5,000 square feet per lift, and 'not fewer than three tests per lift "
         "regardless of lift area.' For the 11,400 sf Block A slab pad, a minimum of 3 tests per lift is required (11,400 / 5,000 = 2.28 -> 3 tests)."),
        
        ("Article 3.7.C (Non-Conforming Reporting Disallowance): ",
         "Mandates: 'Any lift not meeting Article 3.4.B, or any lift for which the ASTM D1557 Method C denominators used in reporting do not correspond to the "
         "material actually placed, shall be reworked as required by Article 3.4.C before any additional lift is placed.'")
    ]

    for title, desc in spec_articles:
        add_p_before(t3, desc, before_pt=2, after_pt=3, bold_prefix=title)

    add_p_before(t3,
        "Acceptance Limits Produced by the Governing Basis:\n"
        "Under the governing laboratory compaction standard for Package A structural fill—Vantree Report VMT-25-0918-P04 (ASTM D1557 Method C)—the "
        "material reference values are: Maximum Dry Density (γd,max) = 128.4 pcf, and Optimum Moisture Content (wopt) = 9.2%. "
        "Applying Specification Section 31 20 00 Article 3.4.B produces the following absolute acceptance limits:\n"
        "1. Minimum In-Place Dry Density: 95.0% of 128.4 pcf = 121.98 pcf (governing limit: ≥ 122.0 pcf).\n"
        "2. Allowable Moisture Content Range: 9.2% − 1.0% to 9.2% + 2.0% = 8.2% to 11.2% in-place moisture (allowable deviation: −1.0% to +2.0% from wopt).",
        before_pt=3, after_pt=4)

    add_p_before(t3,
        "Record Establishing the Acceptance Basis for this Fill:\n"
        "The project record conclusively establishes that the Larchwood Pit / stockpile material characterized under ASTM D1557 Method C in Report "
        "VMT-25-0918-P04 is the sole governing acceptance basis for the Block A slab-on-grade fill. This is confirmed by four independent project records:\n"
        "1. Contractor's Placement Log (Fill_Placement_Records_BlockA_SlabOnGrade.xlsx): Cover Row 23 identifies the borrow source as 'Stockpile north of Block C — "
        "approved for reuse per RFI 079'; Cover Row 24 and Notes Row 7 (Note 5) explicitly state: 'Governing Proctor reference: Vantree Materials Testing Report "
        "VMT-25-0918-P04, ASTM D1557 Method C, γd,max = 128.4 pcf, wopt = 9.2%, as used on the Block B mass fill record RB-FPR-BB-2025.' Cover Row 25 explicitly commits "
        "to 'Compaction acceptance basis: Specification Section 31 20 00, Article 3.4.B.'\n"
        "2. Specification Mandate: Specification 31 20 00 Articles 1.2.A.2 and 2.1.A specifically identify ASTM D1557 Method C as the sole governing standard, "
        "while Article 1.2.A.1 specifically excludes ASTM D698 for Package A structural fill.\n"
        "3. Verification Register Item 054: Column E lists 'Proctor D1557 — Package A Structural Fill' as the governing reference document and explicitly charges "
        "Thelbridge to 'Verify that the field density results are evaluated against the appropriate laboratory reference compaction standard for this fill.'\n"
        "4. Misapplication in Report SF-26-0708: In Report SF-26-0708, Section 3, Vantree erroneously reported percent compaction against ASTM D698 Method A (standard Proctor) "
        "using Report VMT-2024-0403-P1B (γd,max = 118.6 pcf, wopt = 12.1%). That report was an obsolete, historical borrow characterization performed in April 2024 "
        "on Wexford Ridge silty clay (USCS CL-ML) for Phase 1, having no technical or contractual applicability to Package A structural fill (USCS SM/SW-SM silty sand).",
        before_pt=3, after_pt=6)

    # Remove P14 instruction
    p_to_remove = t3._element
    p_to_remove.getparent().remove(p_to_remove)

    # --- SECTION 4: FINDINGS ---
    t4 = inst_paragraphs[4]
    add_p_before(t4,
        "Based upon an exhaustive audit of Field Density Report SF-26-0708, the Contractor's placement records, laboratory Proctor certificates, "
        "and Specification Section 31 20 00, Thelbridge records the following specific, numbered findings. Each finding cites the governing "
        "documents and exact pages/records upon which it rests:",
        before_pt=4, after_pt=4)

    findings = [
        ("Finding 1: Erroneous Laboratory Compaction Reference Utilized by the Testing Laboratory.",
         "Vantree Materials Testing Report SF-26-0708, Page 1, Section 3 ('Reference Proctor') cites ASTM D698 Method A (Standard Proctor), "
         "listing a maximum dry density of 118.6 pcf and optimum moisture content of 12.1% from Report VMT-2024-0403-P1B (dated 04/03/2024). "
         "This directly violates Specification Section 31 20 00, Article 1.2.A.1, which expressly states that ASTM D698 is 'Cited for historical "
         "borrow characterization only; not the acceptance basis for Package A structural fill.' Article 1.2.A.2, Article 1.4.C, and Article 2.1.D "
         "mandate that ASTM D1557 Method C (Modified Proctor) is the governing laboratory standard. Report VMT-2024-0403-P1B characterized a Phase 1 "
         "Wexford Ridge borrow source consisting of low-plasticity silty clay (USCS CL-ML, 68% passing No. 200 sieve, PI = 11). In contrast, the material "
         "placed on the Block A slab pad is well-graded silty sand with gravel (USCS SM/SW-SM, 9.4% passing No. 200 sieve, non-plastic), correctly "
         "tested under ASTM D1557 Method C in Vantree Report VMT-25-0918-P04 (dated 09/18/2025; γd,max = 128.4 pcf, wopt = 9.2%). Using the Standard "
         "Proctor denominator of 118.6 pcf artificially inflated reported compaction values by approximately 8.3 percentage points (reporting 103.6% "
         "to 106.3% instead of 95.7% to 98.2%), masking true field performance and violating Article 3.7.B and Article 3.7.C."),
        
        ("Finding 2: Incomplete and Non-Conforming Reporting Format in Report SF-26-0708.",
         "Vantree Report SF-26-0708, Pages 1–2, Section 5 ('Tabulation of Field Density Test Results') tabulates in-place dry density, moisture content, "
         "calculated percent compaction against the erroneous standard Proctor, and a 'Density Pass/Fail' determination. The report entirely fails "
         "to report or evaluate: (a) moisture deviation from optimum (w − wopt), and (b) a moisture pass/fail determination. Furthermore, in Section 6 "
         "('Disposition'), the Laboratory states: 'All tests exceed the specified 95 percent of maximum dry density; PASS. The fill placement observed "
         "and tested this date is accepted for density in the area described.' This reporting format directly breaches Specification Section 31 20 00, "
         "Article 3.4.D ('No test location shall be accepted on the basis of density alone... Compliance requires that both the density criterion and "
         "the moisture criterion... be independently satisfied') and Article 3.7.B (which mandates that daily field density reports explicitly show the "
         "ASTM D1557 denominators, percent compaction, moisture deviation from optimum, and disposition against Article 3.4.B)."),
        
        ("Finding 3: Re-Evaluation of In-Place Density Against Governing ASTM D1557 Criteria (Pass).",
         "When the in-place dry density test data recorded in Report SF-26-0708, Section 5, are re-evaluated against the governing ASTM D1557 Method C "
         "maximum dry density denominator of 128.4 pcf (minimum 95.0% compaction requirement = 122.0 pcf per Article 3.4.B), all four test locations "
         "achieve passing in-place dry density:\n"
         "• Test FD-14 (Grid B-3, El. 748.6): Measured γd = 124.8 pcf -> 124.8 / 128.4 = 97.20% compaction (Exceeds 95.0%; PASS)\n"
         "• Test FD-15 (Grid D-5, El. 748.6): Measured γd = 123.5 pcf -> 123.5 / 128.4 = 96.18% compaction (Exceeds 95.0%; PASS)\n"
         "• Test FD-16 (Grid F-4, El. 748.6): Measured γd = 122.9 pcf -> 122.9 / 128.4 = 95.72% compaction (Exceeds 95.0%; PASS)\n"
         "• Test FD-17 (Grid G-2, El. 748.6): Measured γd = 126.1 pcf -> 126.1 / 128.4 = 98.21% compaction (Exceeds 95.0%; PASS)\n"
         "While all four test locations satisfy the dry density requirement, the true compaction levels range from 95.7% to 98.2%, leaving modest margins "
         "(0.7% to 3.2% above the threshold) rather than the inflated 103.6% to 106.3% reported by Vantree."),
        
        ("Finding 4: Evaluation of In-Place Moisture Content Against Governing Criteria (Severe Failures).",
         "Specification Section 31 20 00, Article 3.4.B mandates that fill moisture content at compaction be within −1.0% to +2.0% of the ASTM D1557 "
         "optimum moisture content (wopt = 9.2%). This establishes an allowable placement moisture range of 8.2% to 11.2% (moisture deviation Δw between "
         "−1.0% and +2.0%). Re-evaluating the in-place moisture data from Report SF-26-0708 reveals severe non-compliance:\n"
         "• Test FD-14 (Grid B-3): Moisture content = 6.1%. Deviation Δw = 6.1% − 9.2% = −3.1%. This is 2.1% below the lower specification limit (8.2%). Status: FAIL (Severely dry).\n"
         "• Test FD-15 (Grid D-5): Moisture content = 9.8%. Deviation Δw = 9.8% − 9.2% = +0.6%. Within allowable range [8.2% to 11.2%]. Status: PASS.\n"
         "• Test FD-16 (Grid F-4): Moisture content = 10.4%. Deviation Δw = 10.4% − 9.2% = +1.2%. Within allowable range [8.2% to 11.2%]. Status: PASS.\n"
         "• Test FD-17 (Grid G-2): Moisture content = 5.8%. Deviation Δw = 5.8% − 9.2% = −3.4%. This is 2.4% below the lower specification limit (8.2%). Status: FAIL (Severely dry).\n"
         "Two of the four tests (FD-14 and FD-17), representing the west (Grid B-3) and east (Grid G-2) portions of the pad, fail the moisture criterion by "
         "substantial margins. Under Article 3.4.C.3, these failing tests cannot be averaged with passing tests; each test point stands independently. "
         "Consequently, 50% of Lift 6 fails the governing specification."),
        
        ("Finding 5: Engineering Consequences of Dry Compaction for Slab-on-Grade Subgrade.",
         "Granular soil compacted significantly dry of optimum (−3.1% and −3.4% below optimum) develops an unstable, open fabric with high air voids "
         "and locked-in compaction shear stresses. When such fill subsequently undergoes wetting—either through capillary rise, vapor migration from underlying "
         "subgrade, precipitation prior to building enclosure, or utility leaks—the soil structure is subject to collapse settlement (hydro-consolidation) "
         "and volumetric change upon saturation. For an 11,400 sf slab-on-grade bearing directly above this fill, localized collapse or differential softening "
         "between dry-compacted zones (Grids B-3 and G-2) and compliant zones (Grids D-5 and F-4) will induce differential settlement beneath the slab, leading to "
         "cracking, slab curl, loss of subgrade support, and potential distress to non-structural partitions and slab joints. This violates the intent of "
         "Specification Section 31 20 00 Article 3.6 (Settlement Tolerances: total settlement ≤ 1.0 in, differential settlement ≤ 0.5 in over 30 ft)."),
        
        ("Finding 6: Test Frequency, Method, and Standard Count Checks.",
         "Testing protocol review indicates that Vantree adhered to physical test method standards: ASTM D6938 direct-transmission mode was utilized with a "
         "standard 6-inch probe depth, Troxler Model 3440 gauge (Serial No. 34-047162, factory calibrated 02/06/2026). Daily standard counts (density count 2,478; "
         "moisture count 738) were verified within tolerance prior to testing on 07/08/2026 (Report SF-26-0708, Section 2). The testing frequency of 4 tests "
         "for the 11,400 sf pad satisfies Article 3.7.A.1 (minimum one test per 5,000 sf and not fewer than three tests per lift; 11,400 / 5,000 = 2.28 -> 3 tests minimum). "
         "However, technical execution was fatally flawed by the technician's failure to recognize and correct severe moisture deficiency in the field and the "
         "supervising engineer's seal on a non-conforming standard Proctor reference."),
        
        ("Finding 7: Contractor Placement Records Corroborate Dry Field Conditions and Rework Patterns.",
         "The Contractor's placement log (Fill_Placement_Records_BlockA_SlabOnGrade.xlsx, Daily Placement Log sheet) documents that during Lift 6 placement "
         "on 07/08/2026, conditions were hot and clear (ambient temperature 71–84 °F), with 23 truckloads placed over 11,400 sf and compacted with 6 vibratory "
         "passes and 4 pneumatic passes. In Notes Row 9 (Note 7), the Contractor's field engineer explicitly noted: 'Ambient temperatures ran high through the "
         "placement period and surface moisture loss between spreading and rolling was noted by the field engineer on 06/26 and 06/30.' Furthermore, on Lift 5 "
         "(06/30/2026), the log records: 'One rework pass covering approximately 1,500 sf near grid E-4 for moisture correction on the dry side; water applied and re-rolled.' "
         "On Lift 6, however, no moisture correction was executed prior to testing, resulting in the desiccated conditions measured at FD-14 and FD-17."),
        
        ("Finding 8: Lift-by-Lift Quality Assurance Chain Deficiencies (Lifts 1 through 5 Documentation).",
         "Under Specification Section 31 20 00, Article 1.6.B and Article 3.4.A, no structural fill lift may be placed until the preceding lift has been tested "
         "and accepted per Article 3.4.B. While Rowan Bay's placement log (Cover Row 31 and Daily Placement Log) asserts that Lifts 1 through 5 were tested under "
         "Vantree reports FDR-BA-01 through FDR-BA-05 (three tests per lift, totaling 15 tests), those underlying reports are not currently in the project record file. "
         "Because Report SF-26-0708 systematically applied the wrong Proctor reference (ASTM D698 instead of ASTM D1557) and omitted moisture evaluation, there is "
         "a high likelihood that reports FDR-BA-01 through FDR-BA-05 contain the exact same systemic error. If Lifts 1 through 5 were evaluated against the lower "
         "standard Proctor and suffered from uncorrected moisture deficits during hot June placement, the structural integrity of the entire 3.6-ft fill mass "
         "is unverified."),
        
        ("Finding 9: Missing Subgrade and Test Strip Documentation in the Verification Record.",
         "Contractor placement records cite subgrade proof-roll acceptance under Thelbridge memo TPM-26-063 (dated 06/18/2026) and a production test strip "
         "executed 06/19/2026 (Notes 2 and 3). However, formal copies of memo TPM-26-063, the Laboratory's proof-roll inspection log, and the test-strip verification "
         "report are missing from the Materials Verification dossier and must be compiled into the permanent record package.")
    ]

    for title, desc in findings:
        add_p_before(t4, desc, before_pt=2, after_pt=3, bold_prefix=title + " ")

    # Add Audit Summary Table before t4
    p_tbl_intro = add_p_before(t4, "Table 1 below presents the technical audit of Field Density Report SF-26-0708, comparing the reported values against the governing requirements of Specification Section 31 20 00, Article 3.4.B:", before_pt=3, after_pt=3)
    
    # Create Table 1
    table1 = doc.add_table(rows=6, cols=11)
    table1.alignment = WD_TABLE_ALIGNMENT.CENTER
    table1.autofit = False

    # Define headers and data
    headers = [
        "Test ID", "Grid Loc.", "Elev. (ft)", "In-Place γd (pcf)", "Reported % Comp. (D698)", 
        "Reported Disp.", "Gov. γd Denom. (D1557)", "Gov. % Comp. (≥95%)", "In-Place Moist. (%)", 
        "Gov. Moist. Dev. (−1% to +2%)", "Final Compliance"
    ]
    table_data = [
        ["FD-14", "Grid B-3", "748.6", "124.8", "105.2%", "PASS*", "128.4 pcf", "97.2% (PASS)", "6.1%", "−3.1% (FAIL: Dry)", "REJECTED"],
        ["FD-15", "Grid D-5", "748.6", "123.5", "104.1%", "PASS*", "128.4 pcf", "96.2% (PASS)", "9.8%", "+0.6% (PASS)", "ACCEPTED"],
        ["FD-16", "Grid F-4", "748.6", "122.9", "103.6%", "PASS*", "128.4 pcf", "95.7% (PASS)", "10.4%", "+1.2% (PASS)", "ACCEPTED"],
        ["FD-17", "Grid G-2", "748.6", "126.1", "106.3%", "PASS*", "128.4 pcf", "98.2% (PASS)", "5.8%", "−3.4% (FAIL: Dry)", "REJECTED"],
        ["Lift 6 Summary", "Full Pad (11,400 sf)", "El. 748.6", "Mean: 124.3 pcf", "Mean: 104.8%", "INVALID", "ASTM D1557 Method C", "All ≥ 95.0% (Density Met)", "Range: 5.8%–10.4%", "2 of 4 Tests Fail Moisture Range", "NON-CONFORMING"]
    ]

    # Populate header
    hdr_cells = table1.rows[0].cells
    for c_idx, title in enumerate(headers):
        hdr_cells[c_idx].text = title
        set_font(hdr_cells[c_idx].paragraphs[0].runs[0], 'Calibri', 8.0, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF))
        hdr_cells[c_idx].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        set_cell_margins(hdr_cells[c_idx], top=80, bottom=80, left=60, right=60)
        set_cell_borders(hdr_cells[c_idx], top="003366", bottom="003366")
        shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="003366"/>')
        hdr_cells[c_idx]._tc.get_or_add_tcPr().append(shd)

    # Populate rows
    for r_idx, row_values in enumerate(table_data):
        row_cells = table1.rows[r_idx+1].cells
        is_summary = (r_idx == 4)
        bg_color = "F0F4F8" if (r_idx % 2 == 1 and not is_summary) else ("E6ECF2" if is_summary else "FFFFFF")
        
        for c_idx, val in enumerate(row_values):
            row_cells[c_idx].text = val
            p = row_cells[c_idx].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_idx not in [0, 1] else WD_ALIGN_PARAGRAPH.LEFT
            run = p.runs[0]
            
            bold_val = is_summary or ("REJECTED" in val or "NON-CONFORMING" in val or "FAIL" in val)
            color_val = RED if ("REJECTED" in val or "FAIL" in val or "NON-CONFORMING" in val or "INVALID" in val) else (GREEN if ("ACCEPTED" in val or "PASS" in val and "FAIL" not in val) else BLACK)
            set_font(run, 'Calibri', 7.5 if is_summary else 8.0, bold=bold_val, color=color_val)
            
            set_cell_margins(row_cells[c_idx], top=60, bottom=60, left=60, right=60)
            set_cell_borders(row_cells[c_idx], top="CCCCCC", bottom="003366" if is_summary else "CCCCCC")
            shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{bg_color}"/>')
            row_cells[c_idx]._tc.get_or_add_tcPr().append(shd)

    # Move table before t4
    t4._element.addprevious(table1._element)

    add_p_before(t4, 
        "*Note: Vantree's reported PASS was based exclusively on density evaluated against the invalid ASTM D698 standard (118.6 pcf) "
        "and omitted moisture verification entirely. Under the governing ASTM D1557 criteria, Lift 6 contains two failing locations.", 
        before_pt=2, after_pt=6, italic_prefix="Table 1 Note: ")

    # Remove P17 instruction
    p_to_remove = t4._element
    p_to_remove.getparent().remove(p_to_remove)

    # --- SECTION 5: CONCLUSION AND RECOMMENDATION ---
    t5 = inst_paragraphs[5]
    
    # 5.1 DETERMINATION
    p_det = add_p_before(t5, "", before_pt=4, after_pt=4)
    r_det_title = p_det.add_run("5.1  MATERIALS ACCEPTANCE DETERMINATION:  ")
    set_font(r_det_title, 'Calibri', 11.0, bold=True, color=NAVY)
    r_det_val = p_det.add_run("REJECTED")
    set_font(r_det_val, 'Calibri', 12.0, bold=True, color=RED)

    add_p_before(t5,
        "The slab-on-grade fill compaction results submitted under Vantree Materials Testing Field Density Report SF-26-0708 "
        "are hereby REJECTED for the following non-negotiable contractual and technical reasons:\n"
        "1. Material Non-Conformance to Specification 31 20 00 Article 3.4.B: Two of the four test locations representing Lift 6 "
        "(Test FD-14 at Grid B-3 and Test FD-17 at Grid G-2) fail the mandatory placement moisture criteria, exhibiting severe moisture "
        "deficiencies (−3.1% and −3.4% relative to optimum, against the allowable limit of −1.0%). Under Article 3.4.C.3, failing tests may not "
        "be averaged with adjacent tests. Under Article 3.4.D, no test location may be accepted on the basis of density alone.\n"
        "2. Invalid Reference Standard: Report SF-26-0708 evaluates field compaction against ASTM D698 Method A (standard Proctor, γd,max = 118.6 pcf), "
        "which is expressly disallowed by Specification 31 20 00 Article 1.2.A.1, instead of the governing ASTM D1557 Method C standard "
        "(modified Proctor, γd,max = 128.4 pcf, wopt = 9.2%) established by Report VMT-25-0918-P04 and affirmed in the Contractor's placement log.\n"
        "3. Incomplete Report: Report SF-26-0708 omits moisture deviation reporting and moisture compliance dispositions, violating Articles 3.4.D and 3.7.B.\n"
        "4. Status of Verification Register Item 054: Item 054 remains OPEN (NON-CONFORMING). It SHALL NOT BE CLOSED on the Thelbridge Verification "
        "Register until all corrective actions and prerequisite documentation specified herein are formally completed and accepted in writing.",
        before_pt=2, after_pt=6)

    # 5.2 REQUIRED CONTRACTOR CORRECTIVE ACTIONS
    add_p_before(t5, "5.2  REQUIRED CONTRACTOR CORRECTIVE ACTIONS (LIFT 6 REWORK)", before_pt=4, after_pt=3, bold_prefix="")
    add_p_before(t5,
        "In accordance with Specification Section 31 20 00, Article 3.4.C and Article 3.7.C, Rowan Bay Constructors, Inc. shall immediately execute "
        "the following remedial work at its own expense:\n"
        "1. Scarification and Moisture Conditioning: The Contractor shall scarify the entire non-conforming areas of Lift 6 (specifically the western "
        "half encompassing Grid B-3 / Test FD-14 and the eastern half encompassing Grid G-2 / Test FD-17, or the full 11,400 sf pad) to the full depth "
        "of the lift (minimum 8 inches). Uniformly apply potable water via distributor truck and thoroughly disk/rototill the material to achieve "
        "a uniform, homogeneous moisture content within the specification window of 8.2% to 11.2% (optimum 9.2%, −1.0% to +2.0%).\n"
        "2. Recompaction: Recompact the conditioned fill utilizing the approved compaction equipment train (Caterpillar CS56B vibratory smooth-drum "
        "roller and Caterpillar PS-150C pneumatic follow-pass roller) in accordance with the established test-strip protocol (minimum 6 vibratory passes "
        "plus pneumatic finish passes).\n"
        "3. Laboratory Retesting: The Owner's independent testing laboratory (Vantree Materials Testing) shall retest the reworked areas per ASTM D6938 "
        "at a minimum of four (4) locations across the pad. Both in-place dry density (≥ 122.0 pcf, ≥ 95.0% of 128.4 pcf) AND moisture content (8.2% to 11.2%) "
        "must be independently satisfied at every retest location before Lift 6 can be accepted.\n"
        "4. Revised Reporting (Report SF-26-0708-Rev.1): Vantree Materials Testing shall reissue Field Density Report SF-26-0708 as Revision 1, sealed by "
        "Talia Brennard, PE. The revised report must explicitly cite ASTM D1557 Method C (Report VMT-25-0918-P04; γd,max = 128.4 pcf, wopt = 9.2%) as the sole "
        "reference standard, report moisture deviation from optimum for all tests, and document the retest results for Lift 6.",
        before_pt=2, after_pt=6)

    # 5.3 PREREQUISITES REQUIRED IN HAND BEFORE BUILDING ON THIS FILL
    add_p_before(t5, "5.3  PREREQUISITES REQUIRED IN HAND BEFORE BUILDING ON THIS FILL", before_pt=4, after_pt=3, bold_prefix="")
    add_p_before(t5,
        "A formal HOLD is hereby placed upon the Block A slab-on-grade fill pad. Absolutely no permanent work—including placement of the 3/4-inch capillary "
        "break crushed stone course per Specification Section 31 20 00 Article 2.3, installation of under-slab drainage, vapor barrier, reinforcement, or "
        "concrete placement—shall proceed over this fill until the following complete documentation package is formally submitted, reviewed, and in hand "
        "with Thelbridge Project Management Services:\n"
        "1. Re-Evaluation and Audit of Lifts 1 through 5 Test Reports: The Contractor and Laboratory shall produce all underlying field density test reports "
        "for Lifts 1 through 5 (Vantree Reports FDR-BA-01 through FDR-BA-05, comprising 15 tests total). Vantree shall perform a written audit confirming "
        "that every test point was evaluated against ASTM D1557 Method C (128.4 pcf / 9.2% optimum) and met both the density (≥ 95.0%) and moisture (−1% to +2%) "
        "criteria. If any underlying lift was accepted on standard Proctor (D698) or failed moisture, engineering assessment and possible exploratory test-pitting "
        "will be required by the Structural Engineer of Record (Gregory Nash, PE).\n"
        "2. Passing Retest Report for Lift 6: Official receipt of Vantree Retest Report (or SF-26-0708-Rev.1) demonstrating 100% passing results for both "
        "density (≥ 122.0 pcf) and moisture (8.2% to 11.2%) at all test locations across Lift 6.\n"
        "3. Complete Subgrade and Test Strip Records: Formal transmittal into the materials record of: (a) Written Subgrade Acceptance Memo TPM-26-063 "
        "(dated 06/18/2026) and Laboratory proof-roll inspection log; and (b) Production Test Strip Demonstration Report (dated 06/19/2026) confirming roller passes.\n"
        "4. Contractor Certified As-Built Placement Log: Certified, signed final copy of Rowan Bay placement log RB-FPR-BA-2026 incorporating the rework and retest records.\n"
        "5. Structural Engineer of Record Concurrence: Written review and concurrence by Gregory Nash, PE (Calloway Braddock Structural Engineers, LLC) "
        "confirming that the recompacted fill pad satisfies all foundation support and settlement criteria of Specification Section 31 20 00 Article 3.6.\n"
        "6. Verification Register Closure: Formal execution of Item 054 closure on the Thelbridge Verification Register and issuance of a written Hold-Point "
        "Release by Adrian Vance, Owner's Representative Engineer.",
        before_pt=2, after_pt=6)

    # 5.4 IMPACT ON PROGRAM SCHEDULE AND HOLD-POINT 07/22/2026
    add_p_before(t5, "5.4  IMPACT ON PROGRAM SCHEDULE AND CONTRACTUAL HOLD-POINT (07/22/2026)", before_pt=4, after_pt=3, bold_prefix="")
    add_p_before(t5,
        "The Contractor is advised that this rejection directly affects the pour-readiness verification requested in Steven Kendrow's notification dated 07/14/2026. "
        "In accordance with the Owner's Verification Directive (Rachel Marlbeck, 07/06/2026), no contractual hold-point will be released with open, non-conforming "
        "materials items. Rework of Lift 6, retesting, report reissuance, and Lifts 1–5 documentation audit must be completed expeditiously prior to July 20, 2026, "
        "to prevent delay to the scheduled July 22, 2026 placement.",
        before_pt=2, after_pt=6)

    # Remove P20 instruction
    p_to_remove = t5._element
    p_to_remove.getparent().remove(p_to_remove)

    # Now let's carefully clean up the trailing paragraphs of the original template
    # Find the original sign-off paragraphs: 'Name', 'Title', 'Thelbridge...', 'Date'
    # We will search from the end backwards and set exact values.
    # Let's inspect paragraphs that end the document:
    for p in doc.paragraphs:
        t = p.text.strip()
        if t == "Name":
            p.text = "Karen Tarbray"
            set_font(p.runs[0], 'Calibri', 10.0, bold=True)
            format_paragraph(p, before_pt=14, after_pt=1)
        elif t == "Title":
            p.text = "Materials / QA Reviewer"
            set_font(p.runs[0], 'Calibri', 10.0, bold=False)
            format_paragraph(p, before_pt=0, after_pt=1)
        elif t == "Thelbridge Project Management Services - Owner's Representative":
            p.text = "Thelbridge Project Management Services — Owner's Representative"
            set_font(p.runs[0], 'Calibri', 10.0, bold=False)
            format_paragraph(p, before_pt=0, after_pt=1)
        elif t == "Date":
            p.text = "Date: July 15, 2026"
            set_font(p.runs[0], 'Calibri', 10.0, bold=False)
            format_paragraph(p, before_pt=0, after_pt=6)

    # Add Distribution list at very end
    p_dist = doc.add_paragraph()
    format_paragraph(p_dist, before_pt=6, after_pt=2)
    r_dist = p_dist.add_run("Distribution (Standing List 5.3 — Test Reports & 5.4 — Hold-Point Release):")
    set_font(r_dist, 'Calibri', 9.0, bold=True, color=DARK_GRAY)

    dist_entries = [
        "• Rachel Marlbeck, University Program Director — Thornbury State University (Owner)",
        "• Adrian Vance, Project Engineer (Owner's Representative) — Thelbridge Project Management Services",
        "• Steven Kendrow, Project Executive — Rowan Bay Constructors, Inc. (General Contractor)",
        "• Marcus Whitfield, Superintendent — Rowan Bay Constructors, Inc. (General Contractor)",
        "• Talia Brennard, PE, Testing-Lab Engineer — Vantree Materials Testing, LLC (Independent Testing Laboratory)",
        "• Gregory Nash, PE, Structural Engineer of Record — Calloway Braddock Structural Engineers, LLC",
        "• Rahul Nimkar, Geotechnical Reviewer — Thelbridge Project Management Services",
        "• Project Record File — Thelbridge Project Management Services (Package A Item 054)"
    ]
    for de in dist_entries:
        p_de = doc.add_paragraph()
        format_paragraph(p_de, before_pt=0, after_pt=1)
        r_de = p_de.add_run(de)
        set_font(r_de, 'Calibri', 8.5, bold=False, color=DARK_GRAY)

    output_path = '/filesystem/Thelbridge_Materials_Acceptance_Fill_Compaction_2026-0708.docx'
    doc.save(output_path)
    print(f"Document successfully created and saved at: {output_path}")

if __name__ == '__main__':
    build_materials_acceptance_record()
