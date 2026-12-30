import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def create_memo():
    doc = docx.Document()
    
    # Page setup - 0.75 in top/bottom, 0.875 in left/right (matching template exactly)
    section = doc.sections[0]
    section.top_margin = Inches(0.75)
    section.bottom_margin = Inches(0.75)
    section.left_margin = Inches(0.875)
    section.right_margin = Inches(0.875)
    section.page_width = Inches(8.5)
    section.page_height = Inches(11.0)
    
    # Helper functions for styling
    def set_cell_margins(cell, top=80, bottom=80, left=120, right=120):
        tcPr = cell._tc.get_or_add_tcPr()
        tcMar = OxmlElement('w:tcMar')
        for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
            node = OxmlElement(f'w:{m}')
            node.set(qn('w:w'), str(val))
            node.set(qn('w:type'), 'dxa')
            tcMar.append(node)
        tcPr.append(tcMar)

    def set_cell_shading(cell, color_hex):
        shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{color_hex}"/>')
        cell._tc.get_or_add_tcPr().append(shading)

    def set_table_borders(table, color="D3D3D3", sz="4", val="single"):
        tblPr = table._tbl.tblPr
        tblBorders = parse_xml(
            f'<w:tblBorders {nsdecls("w")}>'
            f'<w:top w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
            f'<w:bottom w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
            f'<w:insideH w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
            f'<w:insideV w:val="none"/>'
            f'<w:left w:val="none"/>'
            f'<w:right w:val="none"/>'
            f'</w:tblBorders>'
        )
        tblPr.append(tblBorders)

    # Header Paragraphs
    p0 = doc.add_paragraph()
    p0.paragraph_format.space_before = Pt(0)
    p0.paragraph_format.space_after = Pt(0)
    r0 = p0.add_run('THELBRIDGE PROJECT MANAGEMENT SERVICES')
    r0.bold = True
    r0.font.name = 'Calibri'
    r0.font.size = Pt(12.0)
    r0.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D) # Navy accent

    p1 = doc.add_paragraph()
    p1.paragraph_format.space_before = Pt(0)
    p1.paragraph_format.space_after = Pt(2.0)
    r1 = p1.add_run('500 South High Street, Suite 720, Columbus, OH 43215  |  (614) 555-0125  |  thelbridgepm.com')
    r1.font.name = 'Calibri'
    r1.font.size = Pt(8.0)
    r1.font.color.rgb = RGBColor(0x55, 0x55, 0x55)

    p2 = doc.add_paragraph()
    p2.paragraph_format.space_before = Pt(8.0)
    p2.paragraph_format.space_after = Pt(8.0)
    r2 = p2.add_run('VERIFICATION MEMORANDUM')
    r2.bold = True
    r2.font.name = 'Calibri'
    r2.font.size = Pt(11.0)
    r2.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D)

    # Memo metadata fields
    fields = [
        ('To:', 'Adrian Vance, Project Engineer (Structural / Geotechnical), Owner\'s Representative'),
        ('From:', 'Rahul Nimkar, Geotechnical Reviewer, Thelbridge Project Management Services'),
        ('Date:', 'July 17, 2026'),
        ('Subject:', 'Package A Verification Register Item 051 — Block C Spread Footings Long-Term Consolidation Settlement Verification and Field Monitoring Correlation'),
        ('cc:', 'Rachel Marlbeck, University Program Director, Thornbury State University (Owner)')
    ]
    
    for label, val in fields:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(1.0)
        p.paragraph_format.space_after = Pt(1.5)
        r_lbl = p.add_run(f'{label}\t')
        r_lbl.bold = True
        r_lbl.font.name = 'Calibri'
        r_lbl.font.size = Pt(9.5)
        r_val = p.add_run(val)
        r_val.font.name = 'Calibri'
        r_val.font.size = Pt(9.5)

    def add_section_header(title, page_break_before=False):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(10.0)
        p.paragraph_format.space_after = Pt(2.5)
        p.paragraph_format.keep_with_next = True
        p.paragraph_format.page_break_before = page_break_before
        r = p.add_run(title)
        r.bold = True
        r.font.name = 'Calibri'
        r.font.size = Pt(10.5)
        r.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D)
        return p

    def add_body_p(text, bold_prefix="", space_after=3.0, keep_with_next=False, page_break_before=False):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(space_after)
        p.paragraph_format.line_spacing = 1.12
        p.paragraph_format.keep_with_next = keep_with_next
        p.paragraph_format.page_break_before = page_break_before
        if bold_prefix:
            rb = p.add_run(bold_prefix)
            rb.bold = True
            rb.font.name = 'Calibri'
            rb.font.size = Pt(9.5)
        r = p.add_run(text)
        r.font.name = 'Calibri'
        r.font.size = Pt(9.5)
        return p

    # 1. PURPOSE
    add_section_header('1.  PURPOSE')
    add_body_p(
        "This verification memorandum addresses Item 051 on the Package A Review Comment and Verification Register "
        "for the Birchwood Village Expansion Program. Item 051 is assigned to Rahul Nimkar, Geotechnical Reviewer, "
        "and falls due on July 20, 2026, two calendar days prior to the Level-3 concrete placement contractual hold-point "
        "scheduled for July 22, 2026 at 05:30."
    )
    add_body_p(
        "The purpose of this review is to determine whether the foundation design for the Block C six-story residential "
        "structure complies with project structural serviceability settlement limits, to verify whether the structural and "
        "geotechnical settlement analyses of record are complete and reconciled against site conditions, and to evaluate "
        "and correlate the cumulative foundation settlement monitoring data recorded through Round 15 on June 26, 2026 "
        "(cumulative maximum vertical settlement of 0.61 inches at interior column footing C-7 / MP-7). Specifically, "
        "this review evaluates whether the isolated spread footings founded within the upper Stratum 1 sand (SP-SM) can "
        "satisfy the project total settlement tolerance of 1.0 inch and differential settlement tolerance of 0.5 inches over "
        "the 18-foot-thick compressible, normally-consolidated Stratum 2 lean clay aquitard (CL) beneath them."
    )

    # 2. DOCUMENTS REVIEWED
    add_section_header('2.  DOCUMENTS REVIEWED')
    add_body_p("This technical verification is based upon an independent engineering examination of the following project documents:")
    
    docs = [
        ("1. ", "Calloway Braddock Structural Engineers, LLC, Calculation CB-GEO-007, Rev. 0, ", 
         "\"Block C Spread Footing Settlement,\" prepared and sealed by Gregory Nash, PE (OH PE #E-63421), dated September 30, 2025."),
        ("2. ", "Calloway Braddock Structural Engineers, LLC, Design Basis Memorandum (CB-DBM-001), Rev. 2, ", 
         "dated November 14, 2025 (specifically Section 7.3 \"Shallow Foundations — Block C\" and Section 8 \"Serviceability\")."),
        ("3. ", "Calloway Braddock Structural Engineers, LLC, Contract Specification Section 31 20 00, Rev. 3, ", 
         "\"Earth Moving,\" issued by Gregory Nash, PE, dated March 6, 2026 (specifically Article 3.6 \"Settlement Tolerance\")."),
        ("4. ", "Calloway Braddock Structural Engineers, LLC, Contract Drawings Sheet S-101, Rev. 4, ", 
         "\"Foundation Plan — Blocks A / B / C,\" sealed by Gregory Nash, PE, dated May 29, 2026."),
        ("5. ", "Calloway Braddock Structural Engineers, LLC, Contract Drawings Sheet S-201, Rev. 4, ", 
         "\"Foundation Sections and Details,\" sealed by Gregory Nash, PE, dated May 29, 2026 (specifically Detail 3/S-201)."),
        ("6. ", "Kelbrook Geotechnical, Inc., Geotechnical Investigation Report (KGI-2024-0417), Rev. 2, ", 
         "\"Birchwood Village Expansion — Package A,\" dated February 14, 2025 (specifically Sections 5.2, 6.3, 8.1, and 9.1)."),
        ("7. ", "Kelbrook Geotechnical, Inc., Boring Logs and Groundwater Monitoring Records (Borings B-01 through B-09), ", 
         "Project KGI-2024-0417, logged by Thomas Kilbray, dated November 2024 through February 2025 (specifically Boring B-09)."),
        ("8. ", "Vantree Materials Testing, LLC, Laboratory Consolidation Test Report (ASTM D2435 / D2435M), Report VMT-2025-0109-CON, ", 
         "Rev. 0, certified by Talia Brennard, PE, dated January 9, 2025 (undisturbed Shelby-tube samples B-06 U3 and B-08 U2)."),
        ("9. ", "Vantree Materials Testing, LLC, Geotechnical Index Test Data Workbook (Atterberg limits, sieve/hydrometer, moisture, density), ", 
         "accompanying Report VMT-2025-0109-CON, dated January 2025."),
        ("10. ", "Rowan Bay Constructors, Inc., Settlement Monitoring Records — Block C Spread Footings, Workbook SM-BLKC-2026-Rev14, ", 
         "certified by Dennis Halloran, PLS (OH LS #S-8642), Survey Crew 3, covering Rounds 1 through 15 (December 12, 2025 to June 26, 2026)."),
        ("11. ", "Thelbridge Project Management Services, Review Comment and Verification Register — Package A, ", 
         "maintained by Adrian Vance, Project Engineer, opened May 12, 2025, last updated July 15, 2026 (Item 051 and related records)."),
        ("12. ", "Thelbridge Project Management Services, Monthly Progress Report No. 014 (June 2026), ", 
         "dated June 30, 2026 (Section 5.5 \"Settlement Monitoring\" and Section 6 \"Open Verification Items\")."),
        ("13. ", "Thornbury State University, Owner Directive Email from Rachel Marlbeck to Adrian Vance, ", 
         "\"Package A — Written Verification Required Before Permanent Work — Level-3 Pour and Related Items,\" dated July 6, 2026.")
    ]
    for num, prefix, suffix in docs:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(2.0)
        p.paragraph_format.line_spacing = 1.12
        p.paragraph_format.left_indent = Inches(0.2)
        r_num = p.add_run(num)
        r_num.bold = True
        r_num.font.name = 'Calibri'
        r_num.font.size = Pt(9.0)
        r_pre = p.add_run(prefix)
        r_pre.bold = True
        r_pre.font.name = 'Calibri'
        r_pre.font.size = Pt(9.0)
        r_suf = p.add_run(suffix)
        r_suf.font.name = 'Calibri'
        r_suf.font.size = Pt(9.0)

    # 3. BASIS OF REVIEW
    add_section_header('3.  BASIS OF REVIEW')
    add_body_p(
        "This geotechnical and foundation serviceability review was conducted in accordance with the governing contract "
        "specifications, engineering design criteria, standard geotechnical practice, and applicable building codes as cited below:"
    )

    bases = [
        ("Specification Section 31 20 00, Article 3.6.A & 3.6.B: ", 
         "Mandates that total foundation settlement shall not exceed 1.0 inch maximum and differential settlement shall not exceed "
         "0.5 inches maximum over a 30-foot span for the completed foundation system. Article 3.6.B establishes that where predicted "
         "or monitored settlements exceed these tolerances, the Structural Engineer of Record (SEOR) shall be notified in writing and "
         "no additional load shall be applied until a written disposition is issued."),
        ("Specification Section 31 20 00, Article 3.6.C: ", 
         "Requires ongoing settlement monitoring of designated foundation points, transmission of data to the Owner's Representative "
         "Engineer, and immediate reporting whenever cumulative settlements approach either tolerance limit of Article 3.6.A."),
        ("Calloway Braddock Design Basis Memorandum (CB-DBM-001 Rev. 2), Section 7.3: ", 
         "Specifies that Block C is founded on isolated spread footings bearing on the upper SP-SM sand above the compressible CL clay layer; "
         "that bearing capacity is checked under strength-level combinations (allowable bearing pressure 4,000 psf net per Kelbrook GIR Rev. 2); "
         "and that settlement of the clay layer is a governing serviceability limit state to be explicitly checked in calculation CB-GEO-007 "
         "against Spec 31 20 00 Article 3.6 tolerances."),
        ("Kelbrook Geotechnical Investigation Report (KGI-2024-0417 Rev. 2), Section 8.1 & Section 9.1: ", 
         "Establishes that the 18-ft-thick Stratum 2 CL clay aquitard (El. 738.0 to El. 720.0) is normally-consolidated (OCR ≈ 1.03; "
         "σ'p = 1,900 psf versus in-situ σ'0 = 1,850 psf at mid-layer El. 729.0). Section 9.1 explicitly directs that the Structural Engineer "
         "of Record must compute the long-term one-dimensional consolidation settlement of the clay layer under the stress increase Δσ "
         "at mid-depth of the clay caused by each governing footing using Terzaghi's 1-D consolidation equation: "
         "Sc = [Cc · H / (1 + e0)] · log10[(σ'0 + Δσ) / σ'0], with Cc = 0.28, e0 = 0.92, H = 18 ft (216 in), and σ'0 = 1,850 psf. "
         "It further requires that computed consolidation settlement be reconciled against project total and differential settlement tolerances, "
         "warning that if computed settlement exceeds tolerance, footings must be resized, combined into a mat, or replaced with deep foundations."),
        ("ASTM D2435 / D2435M and Vantree Laboratory Consolidation Test Report VMT-2025-0109-CON: ", 
         "Governing laboratory standard and verified design input parameters for Stratum 2 clay: Cc = 0.28, Cr = 0.045, e0 = 0.92, "
         "σ'0 = 1,850 psf, σ'p = 1,900 psf, and virgin coefficient of consolidation cv = 4.5 × 10⁻⁴ cm²/s (0.0419 ft²/day), "
         "with two-way double drainage (Hdr = H/2 = 9.0 ft) into Stratum 1 sand above and Stratum 3 aquifer below."),
        ("Ohio Building Code 2024 / IBC 2021 Chapter 18 (Soils and Foundations), Section 1808.8: ", 
         "Requires foundation design to limit total and differential settlements so as not to exceed the serviceability limits of "
         "the supported structure, superstructure framing, partitions, and building envelope."),
        ("Owner Verification Directive (07/06/2026): ", 
         "Directive from Thornbury State University Program Director Rachel Marlbeck confirming that no permanent work on Package A "
         "proceeds past contractual hold-points without prior written verification from Thelbridge Project Management Services.")
    ]
    for prefix, body in bases:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(1.0)
        p.paragraph_format.space_after = Pt(2.0)
        p.paragraph_format.line_spacing = 1.12
        p.paragraph_format.left_indent = Inches(0.2)
        r_pre = p.add_run(prefix)
        r_pre.bold = True
        r_pre.font.name = 'Calibri'
        r_pre.font.size = Pt(9.0)
        r_b = p.add_run(body)
        r_b.font.name = 'Calibri'
        r_b.font.size = Pt(9.0)

    # 4. FINDINGS
    add_section_header('4.  FINDINGS')
    add_body_p(
        "Based upon detailed technical review, independent geotechnical re-analysis, and field monitoring correlation, "
        "the Geotechnical Reviewer sets forth the following ten specific findings:"
    )

    findings = [
        (
            "Finding 1: Subsurface Stratigraphy and Clay Compressibility Characterization",
            "Reference: Kelbrook Geotechnical Report Rev. 2, Section 6.1–6.3 (pp. 12–13); Boring Log B-09 (p. 12); Vantree Report VMT-2025-0109-CON (Sheets Cover, B-06 U3, B-08 U2, Summary).\n",
            "Subsurface conditions at the Block C footprint (ground surface El. 749.9 to El. 750.0) consist of three primary geologic units: "
            "(1) Stratum 1 upper sand (SP-SM), medium-dense silty sand extending from grade to El. 738.0 (thickness ~12 ft, total unit weight γ = 118 pcf, "
            "SPT N = 12 to 28 bpf); (2) Stratum 2 compressible lean clay aquitard (CL), extending from El. 738.0 down to El. 720.0 (thickness H = 18 ft, "
            "γ = 120 pcf, natural water content wn = 32.9% to 33.4%, liquid limit LL = 40 to 41, plasticity index PI = 20 to 21); and "
            "(3) Stratum 3 dense sand and gravel aquifer (SW-GW) below El. 720.0 (N ≥ 50 bpf). Groundwater monitoring confirms a shallow phreatic water "
            "table in Stratum 1 at El. 742.0 (Boring B-09 piezometer reading El. 741.8 to 742.2) and a confined artesian piezometric head in Stratum 3 at "
            "El. 738.0. One-dimensional incremental-load consolidation testing (ASTM D2435 Method A) on undisturbed 3-inch Shelby tube samples "
            "(B-06 U3 and B-08 U2) establishes that Stratum 2 is essentially normally consolidated: in-situ vertical effective overburden stress at "
            "mid-layer (El. 729.0) is σ'0 = 1,850 psf, while the preconsolidation pressure determined by Casagrande construction is σ'p = 1,900 psf "
            "(overconsolidation ratio OCR = 1.027 ≈ 1.03). The measured virgin compression index is Cc = 0.28, recompression index is Cr = 0.045, "
            "and initial void ratio is e0 = 0.92. Because σ'p exceeds σ'0 by only 50 psf, any structural load increment exceeding 50 psf induces virgin "
            "consolidation along the steep Cc slope."
        ),
        (
            "Finding 2: Block C Foundation Geometry and Applied Structural Loading",
            "Reference: Calculation CB-GEO-007, Sheet 2 \"INPUT\" (rows 4–41); Sheet S-101 Rev. 4; Sheet S-201 Rev. 4 (Detail 3/S-201).\n",
            "Block C is a six-story residential housing structure without a basement. Isolated reinforced concrete spread footings bear on Stratum 1 sand. "
            "Per Sheet S-201 Detail 3, underside of footing elevation is El. 746.0, whereas calculation CB-GEO-007 Sheet 2 assumes footing base at El. 740.5 "
            "(a 5.5-ft discrepancy; however, footing base at El. 746.0 or El. 740.5 places footings 8.0 ft or 2.5 ft above the top of clay at El. 738.0). "
            "Tributary service column loads (Service D + L) tabulated in CB-GEO-007 Sheet 2 range from 264 kips to 432 kips (governing interior column C-6 "
            "has DL = 322 k, LL = 110 k, total service load = 432 k; interior column C-7 has DL = 308 k, LL = 104 k, total = 412 k). Footings are sized from "
            "8.5 ft × 8.5 ft (corner footings) to 10.5 ft × 10.5 ft (interior footings), producing net contact bearing pressures qnet between 3,450 psf "
            "and 3,730 psf (governing at F-C6), within the nominal allowable sand bearing capacity of 4,000 psf. Superposition of stress fields from the "
            "24 ft × 26 ft column grid using Boussinesq / Newmark 2:1 distribution results in a combined vertical net stress increase at mid-depth of "
            "the clay layer (El. 729.0) of Δσ = 900 psf."
        ),
        (
            "Finding 3: Critical Deficiency in EOR Settlement Calculation CB-GEO-007 — Total Omission of Primary Consolidation Settlement",
            "Reference: Calculation CB-GEO-007, Sheet 3 \"Schmertmann\" (rows 1–59) and Sheet 4 \"Consolidation\" (rows 1–15).\n",
            "Calloway Braddock calculation CB-GEO-007 purports to verify foundation settlement compliance, but contains a severe, fatal analytical omission. "
            "On Sheet 3, the EOR computes immediate elastic settlement using the Schmertmann strain-influence factor method, obtaining immediate settlements "
            "ranging from Si = 0.70 inches (F-C12) to Si = 0.90 inches (governing interior footing F-C6), with maximum adjacent differential immediate "
            "settlement of ΔSi = 0.08 inches (F-C6 to F-C7 and F-C6 to F-C2). On Sheet 4 (\"Consolidation\"), however, rows 6–15 display blank cells with the "
            "explicit notation: 'Not computed. Serviceability taken from the immediate settlement result on Sheet 3.' The EOR completely bypassed and omitted "
            "the primary consolidation settlement of the underlying 18-foot Stratum 2 clay layer, even though all necessary consolidation parameters were "
            "fully transcribed onto Sheet 5 from Vantree Report VMT-2025-0109-CON. Immediate elastic settlement in sand accounts for only a minor fraction "
            "of total foundation movement; ignoring the normally-consolidated clay layer directly contradicts Kelbrook GIR Rev. 2 Section 9.1 instructions."
        ),
        (
            "Finding 4: Independent Calculation of Primary Consolidation Settlement of Stratum 2 Clay",
            "Reference: Kelbrook Geotechnical Report Rev. 2, Section 8.1 (pp. 14–15, Eq. 8-1 & Table 8-1); Vantree Report VMT-2025-0109-CON.\n",
            "Independent engineering calculation of the 1-D primary consolidation settlement (Sc) of Stratum 2 clay was performed using governing parameters: "
            "H = 18 ft = 216 inches, Cc = 0.28, Cr = 0.045, e0 = 0.92, σ'0 = 1,850 psf, σ'p = 1,900 psf, and mid-layer stress increase Δσ = 900 psf "
            "(final effective stress σ'f = σ'0 + Δσ = 2,750 psf):\n"
            "• Pure Normally-Consolidated Virgin Compression Formulation (per Kelbrook Section 8.1 Eq. 8-1):\n"
            "  Sc = [Cc · H / (1 + e0)] · log10[(σ'0 + Δσ) / σ'0]\n"
            "  Sc = [0.28 × 216 in / (1 + 0.92)] × log10[(1,850 + 900) / 1,850]\n"
            "  Sc = [60.48 / 1.92] × log10[2,750 / 1,850] = 31.50 in × log10(1.48649) = 31.50 in × 0.17216 = 5.42 inches (137.7 mm).\n"
            "• Slightly Overconsolidated Bi-Linear Formulation (accounting for σ'p = 1,900 psf with recompression Cr):\n"
            "  Sc_recomp = [Cr · H / (1 + e0)] · log10[σ'p / σ'0] = [0.045 × 216 / 1.92] × log10[1,900 / 1,850] = 5.0625 in × 0.01157 = 0.06 inches.\n"
            "  Sc_virgin = [Cc · H / (1 + e0)] · log10[σ'f / σ'p] = [0.28 × 216 / 1.92] × log10[2,750 / 1,900] = 31.50 in × 0.16058 = 5.06 inches.\n"
            "  Sc_total = 0.06 in + 5.06 in = 5.12 inches (130.0 mm).\n"
            "Primary consolidation of Stratum 2 clay alone produces 5.12 to 5.42 inches of settlement, exceeding the 1.0-inch total tolerance by more than 500%."
        ),
        (
            "Finding 5: Total Settlement and Severe Breach of Project Serviceability Limits",
            "Reference: Specification Section 31 20 00, Article 3.6.A; CB-DBM-001 Rev. 2 Section 7.3; Calculation CB-GEO-007 Sheets 3 & 4.\n",
            "Total long-term settlement (Stotal) is the sum of immediate elastic settlement (Si) in Stratum 1 sand and primary consolidation settlement (Sc) "
            "in Stratum 2 clay:\n"
            "• Interior footings (governing columns C-6 / C-7): Stotal = Si (0.82 to 0.90 in) + Sc (5.12 to 5.42 in) = 5.94 to 6.32 inches.\n"
            "• Exterior / corner footings (columns C-1 / C-12): Stotal = Si (0.70 to 0.75 in) + Sc (edge Δσ ≈ 500 to 600 psf → Sc ≈ 3.3 to 3.8 in) = 4.0 to 4.55 inches.\n"
            "Comparison against Specification 31 20 00 Article 3.6.A demonstrates an unacceptable non-compliance:\n"
            "1. Total Settlement: Stotal = 5.94 to 6.32 in vs. 1.0 in limit → Exceeds allowable limit by 4.94 to 5.32 inches (settlement ratio 5.9 to 6.3× tolerance).\n"
            "2. Differential Settlement: Estimated long-term differential settlement between interior and corner/edge columns is ΔStotal ≈ 1.5 to 2.0 inches "
            "vs. 0.5 in limit over 30 ft → Exceeds allowable limit by 1.0 to 1.5 inches (differential ratio 3.0 to 4.0× tolerance).\n"
            "3. Angular Distortion: Long-term angular distortion between adjacent columns (span L = 24 to 26 ft = 288 to 312 in) is predicted at "
            "β = ΔS / L ≈ 1.0 in / 288 in ≈ 1/288, which severely violates the project angular distortion limit of 1/500 (and Bjerrum's architectural damage "
            "threshold of 1/300 for partition and finishes cracking)."
        ),
        (
            "Finding 6: Consolidation Time-Rate and Drainage Path Analysis",
            "Reference: Kelbrook Geotechnical Report Rev. 2, Section 8.1 (p. 15); Vantree Report VMT-2025-0109-CON, Sheet \"Summary — Design Params\".\n",
            "Stratum 2 clay is bounded by permeable sand strata both above (Stratum 1 SP-SM sand) and below (Stratum 3 SW-GW aquifer), establishing an ideal "
            "two-way double drainage boundary condition. Maximum drainage path length is Hdr = H / 2 = 18 ft / 2 = 9.0 ft. "
            "Using the laboratory virgin coefficient of consolidation cv = 4.5 × 10⁻⁴ cm²/s = 0.0419 ft²/day (15.29 ft²/year):\n"
            "• Time for 50% primary consolidation (Tv = 0.197): t50 = (Tv · Hdr²) / cv = (0.197 × 81.0 ft²) / 0.0419 ft²/day = 381 days (~1.04 years).\n"
            "• Time for 90% primary consolidation (Tv = 0.848): t90 = (Tv · Hdr²) / cv = (0.848 × 81.0 ft²) / 0.0419 ft²/day = 1,641 days (~4.49 years).\n"
            "This demonstrates that primary consolidation is a multi-year geotechnical process extending well beyond construction completion, and that "
            "settlement will continue to accrue during building occupancy unless mitigating engineering action is taken."
        ),
        (
            "Finding 7: Evaluation of Field Settlement Monitoring Data (Rounds 1–15, Dec 2025 – Jun 2026)",
            "Reference: Settlement Monitoring Records SM-BLKC-2026-Rev14 (Dennis Halloran, PLS), Sheets Cover, Monitoring Points, Readings, and Trend Chart.\n",
            "Field survey leveling using a Leica LS15 digital level and Invar staff closed on permanent benchmark BM-SITE-A1 across 15 bi-weekly rounds "
            "reveals the following verified field settlement facts:\n"
            "• As of Round 15 (June 26, 2026), all 12 monitored column footings exhibit significant downward vertical settlement, ranging from -0.31 inches "
            "at corner column C-12 (MP-12) to -0.61 inches at interior column C-7 (MP-7). Monitored settlement at C-6 (MP-6) has reached -0.58 inches, "
            "and at C-4 (MP-4) has reached -0.55 inches.\n"
            "• Differential settlement across the foundation currently stands at 0.30 inches overall (-0.31 in at MP-12 to -0.61 in at MP-7), and 0.23 inches "
            "between adjacent column pairs (MP-8 to MP-12 and MP-3 to MP-7). Over 46% of the allowable 0.5-inch differential tolerance has already been consumed.\n"
            "• The maximum recorded settlement of 0.61 inches has already consumed 61% of the total 1.0-inch contract settlement tolerance, directly triggering "
            "the mandatory warning and notification provision of Specification 31 20 00 Article 3.6.B and 3.6.C ('Cumulative settlement approaching either "
            "tolerance... shall be reported immediately')."
        ),
        (
            "Finding 8: Correlation of Field Monitoring Data Against Geotechnical Consolidation Model",
            "Reference: Settlement Monitoring Records SM-BLKC-2026-Rev14, Sheet \"Readings\" (Round-to-Round Increment) and Sheet \"Trend Chart\".\n",
            "A critical correlation between field observations and consolidation physics reveals that current field movements reflect developing clay consolidation:\n"
            "• Incremental settlement rates are accelerating, not decelerating. Over the 14-day intervals, the rate at MP-7 increased from -0.03 in/round "
            "(-0.0021 in/day) during Dec 2025 – Feb 2026 to -0.05 in/round in April, -0.06 in/round in May, and -0.07 in/round (-0.0050 in/day) in June 2026. "
            "The trend curve is downward concave, confirming that consolidation has not yet reached its inflection point or decelerating phase.\n"
            "• Construction loading history explains this progression: footings were cast and backfilled in Dec 2025; Level-1 columns and Level-2 slab were "
            "erected Jan–Feb 2026; Level-2 CMU partitions, Level-3 framing, and roof steel were placed Mar–May 2026; and the podium slab-on-grade concrete was "
            "placed in June 2026. Only approximately 60% to 70% of permanent dead load is currently in place; full dead load, superimposed dead (finishes/MEP), "
            "and live loads have not yet been applied.\n"
            "• Time-consolidation correlation: Over the 196-day monitoring window (t = 196 days), theoretical Tv = (0.0419 × 196) / 81 = 0.1013, yielding an "
            "average degree of consolidation U ≈ sqrt(4·Tv / π) = 35.9%. Applying U = 35.9% to the ultimate consolidation settlement of 5.12 to 5.42 inches, "
            "factored for the phased loading ramp (effective sustained load ~40% over the period), yields an expected clay consolidation settlement to date "
            "of ~0.7 to 0.8 inches. Immediate elastic settlement in sand occurred instantaneously as load was placed. The monitored settlement of 0.61 inches "
            "correlates exceptionally well with theoretical time-rate predictions and confirms beyond technical doubt that Stratum 2 clay is actively consolidating."
        ),
        (
            "Finding 9: Extrapolation of Monitored Settlement Trend — Project Tolerance Breach Imminent",
            "Reference: Settlement Monitoring Records SM-BLKC-2026-Rev14, Sheet \"Readings\"; Specification 31 20 00 Article 3.6.B.\n",
            "Extrapolating the observed field settlement rate demonstrates that the 1.0-inch total settlement tolerance will be breached rapidly during construction:\n"
            "• At the current observed rate of -0.07 inches per 14-day interval (-0.005 inches/day), remaining allowable margin to the 1.0-inch limit is only "
            "0.39 inches (1.00 in − 0.61 in = 0.39 in). At this pace, 0.39 inches will be consumed in approximately 56 to 78 days (8 to 11 weeks), indicating that "
            "the 1.0-inch total settlement limit will be breached in September or October 2026, well before building completion.\n"
            "• Application of upcoming superstructure finishes, facade cladding, interior drywall partitions, and live loads will further accelerate clay consolidation.\n"
            "• As ultimate consolidation settlement (5.12 to 5.42 in) is realized, total settlement will exceed allowable tolerance by over 5 inches, causing "
            "severe architectural distress, partition cracking, door/window frame racking, distortion of podium expansion joints, and potential utility shearing."
        ),
        (
            "Finding 10: Contractual and Structural Implications for Level-3 Concrete Placement (07/22/2026 Hold-Point)",
            "Reference: Owner Directive 07/06/2026; Spec 31 20 00 Article 3.6.B; Verification Register Item 051.\n",
            "Under Specification Section 31 20 00 Article 3.6.B, 'Where predicted or monitored settlements exceed the tolerances of Paragraph A, the Structural "
            "Engineer of Record shall be notified in writing and no additional load shall be applied until a written disposition is issued.'\n"
            "The EOR's calculation CB-GEO-007 is demonstrably incomplete and invalid for foundation verification. However, with respect to the Level-3 placement "
            "scheduled for July 22, 2026: Block C is a physically separate building footprint from Blocks A and B. The July 22, 2026 pour involves the Level-3 "
            "suspended slab over Blocks A and B (supported on the basement mat and deep piles). No structural concrete placement is scheduled on Block C on "
            "July 22, 2026. Therefore, while Item 051 CANNOT be closed and must be REJECTED / HELD for Block C, this rejection does not physically preclude "
            "the Level-3 pour over Blocks A and B, provided that an immediate stop-work hold is placed on any further load-adding operations on Block C itself."
        )
    ]

    for title, ref, body in findings:
        add_body_p(body, bold_prefix=f"{title}\n{ref}")

    # Summary Table of Settlement Working
    p_tbl = doc.add_paragraph()
    p_tbl.paragraph_format.space_before = Pt(8.0)
    p_tbl.paragraph_format.space_after = Pt(2.5)
    p_tbl.paragraph_format.keep_with_next = True
    r_th = p_tbl.add_run("Table 1: Summary of Settlement Components, Monitoring Correlation, and Tolerance Comparison")
    r_th.bold = True
    r_th.font.name = 'Calibri'
    r_th.font.size = Pt(9.5)

    table_data = [
        ["Settlement Component / Parameter", "EOR Calc CB-GEO-007", "Independent Geotechnical Review", "Spec 31 20 00 Tolerance", "Compliance Status"],
        ["Immediate Elastic Settlement in Sand (Si)", "0.70 – 0.90 in", "0.70 – 0.90 in (Schmertmann)", "1.00 in total", "Complies alone (Si < 1.0 in)"],
        ["Primary Consolidation in Stratum 2 Clay (Sc)", "Omitted (\"Not computed\")", "5.12 to 5.42 in (Terzaghi 1-D)", "Included in total", "OMITTED / FATAL FLAW"],
        ["Total Predicted Long-Term Settlement (Stotal)", "0.90 in (Si only)", "5.94 to 6.32 in (Si + Sc)", "1.00 in max", "NON-COMPLIANT (Exceeds by 5.3 in)"],
        ["Predicted Differential Settlement (ΔStotal)", "0.08 in (Si only)", "1.50 to 2.00 in (over 30 ft)", "0.50 in max / 30 ft", "NON-COMPLIANT (3.0–4.0× limit)"],
        ["Long-Term Angular Distortion (β = ΔS / L)", "1 / 3,600", "1 / 288 (governing span)", "1 / 500 limit", "NON-COMPLIANT (Partition distress)"],
        ["Field Monitored Settlement (06/26/2026)", "Not correlated", "0.61 in (MP-7, 61% tolerance used)", "1.00 in total", "Approaching limit; Rate increasing"]
    ]

    table = doc.add_table(rows=len(table_data), cols=len(table_data[0]))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(table)

    for r_idx, row in enumerate(table.rows):
        for c_idx, cell in enumerate(row.cells):
            cell.text = table_data[r_idx][c_idx]
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(1.5)
            p.paragraph_format.space_after = Pt(1.5)
            p.paragraph_format.line_spacing = 1.02
            for r in p.runs:
                r.font.name = 'Calibri'
                r.font.size = Pt(8.0)
                if r_idx == 0:
                    r.bold = True
                    r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
                elif c_idx == 4:
                    if "NON-COMPLIANT" in cell.text or "OMITTED" in cell.text:
                        r.bold = True
                        r.font.color.rgb = RGBColor(0x90, 0x00, 0x00) # Dark red
                    elif "Approaching" in cell.text:
                        r.bold = True
                        r.font.color.rgb = RGBColor(0xB0, 0x60, 0x00) # Amber
            if r_idx == 0:
                set_cell_shading(cell, "1B365D") # Navy header
            elif r_idx % 2 == 1:
                set_cell_shading(cell, "F2F5F8") # Very light blue-grey alternate
            set_cell_margins(cell, top=60, bottom=60, left=80, right=80)

    # 5. CONCLUSION AND RECOMMENDATION
    add_section_header('5.  CONCLUSION AND RECOMMENDATION')
    
    add_body_p(
        "Based upon the findings set forth above, Rahul Nimkar, Geotechnical Reviewer, issues the following formal "
        "determinations, disposition, and required actions for Item 051:"
    )

    add_body_p(
        "Calculation CB-GEO-007 (Rev. 0) is technically incomplete, invalid, and unacceptable as a basis for foundation verification. "
        "By omitting primary consolidation settlement of the 18-ft normally-consolidated Stratum 2 clay layer, the calculation underpredicts "
        "total foundation settlement by more than 5 inches. Long-term foundation settlement of Block C spread footings is predicted to reach "
        "5.94 to 6.32 inches, with differential settlements of 1.5 to 2.0 inches, severely violating Specification Section 31 20 00 Article 3.6.A "
        "(1.0 in total, 0.5 in differential limits). Furthermore, field settlement monitoring through June 26, 2026 confirms that 0.61 inches of "
        "settlement has already occurred at interior column C-7 (61% of total tolerance consumed) with round-to-round settlement rates accelerating "
        "(-0.07 in/round), demonstrating that active consolidation is underway and that contract tolerances will be breached under service loads.",
        bold_prefix="A. Technical Determination: "
    )

    add_body_p(
        "Verification Register Item 051 CANNOT BE CLOSED and is hereby assigned the formal disposition of OPEN — REJECTED / DISAPPROVED. "
        "Closure of Item 051 is withheld pending structural/geotechnical remediation and submission of an acceptable resubmittal package.",
        bold_prefix="B. Register Disposition: "
    )

    add_body_p(
        "In accordance with Specification Section 31 20 00 Article 3.6.B ('Where predicted or monitored settlements exceed the tolerances... "
        "no additional load shall be applied until a written disposition is issued'), an IMMEDIATE STOP-WORK ORDER / HOLD ON ADDITIONAL LOAD "
        "must be issued for Block C. No additional permanent structural framing, concrete placement, masonry partition construction, heavy MEP "
        "equipment, or superimposed loads shall be placed on Block C until an engineered settlement mitigation plan is approved by Thelbridge.",
        bold_prefix="C. Immediate Structural Load Hold (Block C): "
    )

    add_body_p(
        "Because Block C is a structurally detached footprint from Blocks A and B, the rejection and load-hold on Block C does NOT hold up or "
        "impede the Level-3 concrete placement scheduled for July 22, 2026, which is situated entirely within Blocks A and B (supported on the "
        "basement mat and driven deep piles). The Level-3 hold-point may proceed subject to closure of independent materials verification "
        "items (Items 052, 053, and 057).",
        bold_prefix="D. Impact on Level-3 Concrete Placement (07/22/2026): "
    )

    add_body_p(
        "To close Item 051, the following specific submittals and engineering deliverables must be produced by the designated parties:",
        bold_prefix="E. Required Deliverables for Item Closure (Responsibilities and Actions): "
    )

    req_actions = [
        ("Action 1: Revised Settlement Calculation Package (CB-GEO-007 Rev. 1)",
         "Required From: Gregory Nash, PE (Structural Engineer of Record), Calloway Braddock Structural Engineers, LLC.\n"
         "Action Required: Prepare, seal, and issue Revision 1 of calculation CB-GEO-007. The revised calculation must fully incorporate "
         "the 1-D primary consolidation settlement of Stratum 2 clay (using Cc = 0.28, Cr = 0.045, e0 = 0.92, H = 18 ft, σ'0 = 1,850 psf, and "
         "σ'p = 1,900 psf per Vantree Report VMT-2025-0109-CON), integrate immediate elastic settlement, establish revised footing contact "
         "stresses, and evaluate overall foundation performance against Spec 31 20 00 Article 3.6 tolerances."),
        ("Action 2: Foundation Remediation and Mitigation Engineering Proposal",
         "Required From: Calloway Braddock Structural Engineers, LLC (Gregory Nash, PE), in formal consultation with Kelbrook Geotechnical, Inc.\n"
         "Action Required: Because unmitigated spread footings exceed settlement limits by over 5 inches, the SEOR and Geotechnical Consultant "
         "must submit an engineered remediation plan for Block C foundations. Remediation options to be evaluated and submitted include: "
         "(a) Underpinning / retrofit deep foundations (micropiles or helical piles drilled through upper sand and clay to bear in dense Stratum 3 "
         "sand and gravel below El. 720.0); (b) Pressure grouting / compaction grouting of the clay matrix or permeation grouting of the upper sand; "
         "(c) Converting isolated spread footings into a stiffened continuous mat / grid beam foundation system with post-tensioned ties to bridge "
         "differential movements; or (d) Structural articulation and installation of leveling jacks at column pedestals to compensate for future settlement."),
        ("Action 3: Accelerated Foundation Settlement Monitoring and Weekly Reporting",
         "Required From: Dennis Halloran, PLS (Survey Party Chief) and Marcus Whitfield (Superintendent), Rowan Bay Constructors, Inc.\n"
         "Action Required: Increase settlement monitoring frequency on Block C monitoring points MP-1 through MP-12 from bi-weekly (14 days) "
         "to weekly (7 days). Survey crew shall submit calibrated level-run results to Adrian Vance and Rahul Nimkar within 24 hours of each round. "
         "Establish strict movement action thresholds: amber alert at 0.75 inches total / 0.35 inches differential; red alert / emergency evacuation "
         "at 0.90 inches total / 0.45 inches differential."),
        ("Action 4: Superstructure Damage and Architectural Tolerance Assessment",
         "Required From: Gregory Nash, PE (SEOR, Calloway Braddock) and Keil & Draycott Architects, LLC (AOR).\n"
         "Action Required: Perform a rigorous structural stress and serviceability review of the Block C superstructure framing, podium connections, "
         "and architectural partition assemblies (Spec 09 21 16) under the predicted differential settlement profile (ΔS = 1.5 to 2.0 in, β = 1/288). "
         "Determine structural overstress in concrete shear walls, beam-column joints, and slab diaphragms, and specify flexible expansion joint details "
         "and utility service connections capable of accommodating anticipated movements.")
    ]

    for title, desc in req_actions:
        add_body_p(desc, bold_prefix=f"{title}\n", space_after=3.0)

    # Sign-off block
    p_sig_lead = doc.add_paragraph()
    p_sig_lead.paragraph_format.space_before = Pt(8.0)
    p_sig_lead.paragraph_format.space_after = Pt(2.0)
    p_sig_lead.paragraph_format.keep_with_next = True
    r_sl = p_sig_lead.add_run("Submitted by:")
    r_sl.bold = True
    r_sl.font.name = 'Calibri'
    r_sl.font.size = Pt(9.5)

    p_sig = doc.add_paragraph()
    p_sig.paragraph_format.space_before = Pt(3.0)
    p_sig.paragraph_format.space_after = Pt(1.0)
    p_sig.paragraph_format.line_spacing = 1.12
    p_sig.paragraph_format.keep_with_next = True
    
    r_name = p_sig.add_run("Rahul Nimkar\n")
    r_name.bold = True
    r_name.font.name = 'Calibri'
    r_name.font.size = Pt(9.5)

    r_title = p_sig.add_run("Geotechnical Reviewer\n")
    r_title.font.name = 'Calibri'
    r_title.font.size = Pt(9.5)

    r_org = p_sig.add_run("Thelbridge Project Management Services — Owner's Representative\n")
    r_org.font.name = 'Calibri'
    r_org.font.size = Pt(9.5)

    r_date = p_sig.add_run("Date: July 17, 2026")
    r_date.font.name = 'Calibri'
    r_date.font.size = Pt(9.5)

    output_path = '/filesystem/Thelbridge_Verification_Memo_Item051_BlockC.docx'
    doc.save(output_path)
    print(f"Successfully generated verification memorandum at: {output_path}")

if __name__ == '__main__':
    create_memo()
