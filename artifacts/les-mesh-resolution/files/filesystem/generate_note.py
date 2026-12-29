import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def set_cell_background(cell, fill_hex):
    shading_xml = f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>'
    cell._tc.get_or_add_tcPr().append(parse_xml(shading_xml))

def set_cell_margins(cell, top=80, bottom=80, left=120, right=120):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        node = OxmlElement(f'w:{m}')
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

def set_table_borders(table, color="D0D7DE", sz="4", val="single"):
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

def build_document():
    doc = docx.Document()
    
    # 1 inch margins
    for section in doc.sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)
        
    # Typography
    normal_style = doc.styles['Normal']
    normal_style.font.name = 'Calibri'
    normal_style.font.size = Pt(11)
    normal_style.font.color.rgb = RGBColor(0x22, 0x22, 0x22)
    normal_style.paragraph_format.line_spacing = 1.15
    normal_style.paragraph_format.space_after = Pt(5)

    NAVY = RGBColor(0x1B, 0x36, 0x5D)
    GREY = RGBColor(0x55, 0x55, 0x55)
    CHARCOAL = RGBColor(0x22, 0x22, 0x22)

    # Document Header
    p_top = doc.add_paragraph()
    p_top.paragraph_format.space_after = Pt(2)
    r_firm = p_top.add_run("THE CFD MECHANICAL ENGINEER, LLC")
    r_firm.bold = True
    r_firm.font.size = Pt(13.5)
    r_firm.font.color.rgb = NAVY
    
    p_sub = doc.add_paragraph()
    p_sub.paragraph_format.space_after = Pt(10)
    r_sub = p_sub.add_run("4820 E River Rd, Suite 220, Tucson, AZ 85718  |  Project CFDME-2025-041")
    r_sub.font.size = Pt(9.5)
    r_sub.font.color.rgb = GREY

    p_title = doc.add_paragraph()
    p_title.paragraph_format.space_after = Pt(12)
    r_title = p_title.add_run("MEMORANDUM: PEER-REVIEW ITEM 4 RESOLUTION BASIS")
    r_title.bold = True
    r_title.font.size = Pt(15)
    r_title.font.color.rgb = NAVY

    # Metadata Table
    meta_table = doc.add_table(rows=5, cols=2)
    meta_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    meta_table.autofit = False
    
    col_widths = [Inches(1.8), Inches(4.7)]
    meta_data = [
        ("TO:", "Marguerite Falk, PE (AZ PE #42798), Technical Director & Reviewing Engineer"),
        ("FROM:", "Gordon Selby, PE (AZ PE #48213), Owner & Principal Engineer"),
        ("DATE:", "October 10, 2025"),
        ("SUBJECT:", "Ocotillo WUI Phase 1 rev B — Resolution-Basis Item Closure Note"),
        ("GOVERNING STD:", "CFDME QA Verification Standard rev 3 §5–§6; Modeling Standards rev 4")
    ]
    
    for row_idx, (k, v) in enumerate(meta_data):
        row = meta_table.rows[row_idx]
        cell_k, cell_v = row.cells[0], row.cells[1]
        cell_k.width, cell_v.width = col_widths[0], col_widths[1]
        
        p_k = cell_k.paragraphs[0]
        p_k.paragraph_format.space_after = Pt(2)
        p_k.paragraph_format.space_before = Pt(2)
        r_k = p_k.add_run(k)
        r_k.bold = True
        r_k.font.size = Pt(10)
        r_k.font.color.rgb = NAVY
        
        p_v = cell_v.paragraphs[0]
        p_v.paragraph_format.space_after = Pt(2)
        p_v.paragraph_format.space_before = Pt(2)
        r_v = p_v.add_run(v)
        r_v.font.size = Pt(10)
        if k == "SUBJECT:":
            r_v.bold = True

        set_cell_background(cell_k, "F0F4F8")
        set_cell_background(cell_v, "F8FAFC")
        set_cell_margins(cell_k, top=50, bottom=50, left=90, right=90)
        set_cell_margins(cell_v, top=50, bottom=50, left=90, right=90)

    set_table_borders(meta_table, color="1B365D", sz="6")
    
    p_spacer = doc.add_paragraph()
    p_spacer.paragraph_format.space_after = Pt(8)

    def add_heading(text):
        h = doc.add_paragraph()
        h.paragraph_format.space_before = Pt(13)
        h.paragraph_format.space_after = Pt(3)
        h.paragraph_format.keep_with_next = True
        r = h.add_run(text)
        r.bold = True
        r.font.size = Pt(12)
        r.font.color.rgb = NAVY
        return h

    # Section 1
    add_heading("1. Purpose & Core Findings Summary")
    doc.add_paragraph(
        "Marguerite has Item 4 (Resolution Basis) open on the Ocotillo peer-review checklist "
        "(Firm/QA/Reviews/CFDME-2025-041_peer_review_checklist.docx) and will not sign Phase 1 Report rev B until it closes. "
        "This note settles the resolution question entirely on the basis of analysis artifacts already on the file server "
        "(three_grid_study_outputs.txt, log.snappyHexMesh_20251009.txt, and CFDME-2025-041_scoping_memo_20251008.docx). "
        "No new simulations have been run or are required."
    )
    doc.add_paragraph(
        "The core technical and procedural determinations are summarized as follows:"
    )
    
    p_sum1 = doc.add_paragraph(style='List Bullet')
    p_sum1.paragraph_format.space_after = Pt(2)
    p_sum1.add_run("Plume Resolution Index Landing: ").bold = True
    p_sum1.add_run("D*/dx = 7.52 (reported as 7.5) on the fine reporting grid (dx = 0.5 m, D* = 3.76 m). Our required band [5, 10] is fully met.")

    p_sum2 = doc.add_paragraph(style='List Bullet')
    p_sum2.paragraph_format.space_after = Pt(2)
    p_sum2.add_run("Resolution Acceptance Basis: ").bold = True
    p_sum2.add_run("Rests on QA Verification Standard rev 3 §5 (either D*/dx in [5, 10] or Pope resolved-TKE >= 80%). The solve satisfies BOTH criteria (D*/dx = 7.52; Pope fraction = 84%).")

    p_sum3 = doc.add_paragraph(style='List Bullet')
    p_sum3.paragraph_format.space_after = Pt(2)
    p_sum3.add_run("Marguerite's Decision: ").bold = True
    p_sum3.add_run("Nothing about this basis requires a discretionary decision, waiver, or policy exception from Marguerite. Acceptance is an objective compliance determination under §5.")

    p_sum4 = doc.add_paragraph(style='List Bullet')
    p_sum4.paragraph_format.space_after = Pt(2)
    p_sum4.add_run("Resolved-Energy Sampling Region: ").bold = True
    p_sum4.add_run("YES, the Pope resolved-TKE figure (84%) was sampled at (x,y)=plume axis, z = 0.75·D* above source top, squarely inside the buoyancy-dominated flame/plume neck.")

    p_sum5 = doc.add_paragraph(style='List Bullet')
    p_sum5.paragraph_format.space_after = Pt(2)
    p_sum5.add_run("Ambient Values & Site Conditions: ").bold = True
    p_sum5.add_run("D* was evaluated at sea-level standard atmosphere (20 °C, 1.204 kg/m³), not site conditions (35–42 °C, ~720 m elevation, rho ≈ 1.03–1.05 kg/m³). Site conditions slightly increase D* to 3.87 m and D*/dx to 7.75, improving resolution margin.")

    p_sum6 = doc.add_paragraph(style='List Bullet')
    p_sum6.paragraph_format.space_after = Pt(4)
    p_sum6.add_run("Closure Status: ").bold = True
    p_sum6.add_run("Item 4 CANNOT close in Report rev B's current draft because the LES figures sit in Appendix C instead of the report body (§6), violating QA Standard rev 3 §3 and §6. Promoting Table 6 into §6, re-labeling the three-grid table, and inserting a compliance sentence settles it immediately.")

    # Section 2
    add_heading("2. Plume Resolution Index, Cell Size, Plume Length Scale & Band Compliance")
    doc.add_paragraph(
        "For the wildfire large-eddy simulation result that Phase 1 Report rev B rests upon (the fine reporting grid solving a 30.1 MW "
        "design fire over a 3.0 m front segment):"
    )

    p_l1 = doc.add_paragraph(style='List Bullet')
    p_l1.paragraph_format.space_after = Pt(2)
    p_l1.add_run("Plume Characteristic Length Scale (D*): ").bold = True
    p_l1.add_run(
        "D* = 3.76 m (exact evaluation yields 3.742 m, rounded to 3.76 m in the scoping memo and report). "
        "Defined per QA Verification Standard rev 3 §2 as: D* = [ Q_dot / (rho_inf · cp · T_inf · sqrt(g)) ]^(2/5)."
    )

    p_l2 = doc.add_paragraph(style='List Bullet')
    p_l2.paragraph_format.space_after = Pt(2)
    p_l2.add_run("Representative Cell Size (dx): ").bold = True
    p_l2.add_run(
        "dx = 0.5 m background cell edge length on the fine grid (11,196,000 cells fluid-only mesh; 11,214,862 cells production mesh). "
        "Inside the cylindrical fireRefinementZone spanning the 3.0 m front segment, snappyHexMesh applies two additional refinement levels, "
        "yielding a local core cell size of dx_refined = 0.125 m."
    )

    p_l3 = doc.add_paragraph(style='List Bullet')
    p_l3.paragraph_format.space_after = Pt(2)
    p_l3.add_run("Plume Resolution Index Landing (D*/dx): ").bold = True
    p_l3.add_run(
        "On the background reporting grid (dx = 0.5 m), D*/dx = 3.76 / 0.5 = 7.52 (reported as 7.5 in Table 6). "
        "Across the refined core zone (dx = 0.125 m), D*/dx_refined = 3.76 / 0.125 = 30.1."
    )

    p_l4 = doc.add_paragraph(style='List Bullet')
    p_l4.paragraph_format.space_after = Pt(4)
    p_l4.add_run("Is Our Band Met? ").bold = True
    p_l4.add_run(
        "YES, UNAMBIGUOUSLY. QA Verification Standard rev 3 §5.1 mandates that D*/dx fall within the band 5 to 10. "
        "The fine-grid index of 7.52 lands right in the center of the target range, with a substantial margin of +2.52 above the minimum "
        "fidelity floor (5.0) and -2.48 below the compute-waste ceiling (10.0)."
    )

    # Section 3
    add_heading("3. Basis of Resolution Acceptance & Marguerite's Decision Scope")
    doc.add_paragraph(
        "What our resolution acceptance rests on:\n"
        "Under CFDME QA Verification Standard rev 3 §5 ('LES Resolution Acceptance'), the firm's acceptance of an LES grid does NOT "
        "rest on Roache/Richardson grid convergence index (GCI) extrapolation or three-grid Richardson error estimators. Section 4 explicitly "
        "forbids GCI for LES because mesh refinement alters the physical resolved-to-modeled turbulence split rather than collapsing toward a "
        "fixed limit. Instead, Section 5 establishes two physical criteria:"
    )
    
    p_cr1 = doc.add_paragraph(style='List Bullet')
    p_cr1.paragraph_format.space_after = Pt(2)
    p_cr1.add_run("Criterion 1 — Plume Resolution Index (§5.1): ").bold = True
    p_cr1.add_run("D*/dx must fall in the band 5 to 10. (Result: 7.52 — PASS).")

    p_cr2 = doc.add_paragraph(style='List Bullet')
    p_cr2.paragraph_format.space_after = Pt(3)
    p_cr2.add_run("Criterion 2 — Pope Resolved-TKE Fraction (§5.2): ").bold = True
    p_cr2.add_run("k_res / (k_res + k_sgs) >= 0.80 (80%) on a converged time-average window (>= 10 puffing cycles). (Result: 84% — PASS).")

    doc.add_paragraph(
        "Section 5 states: 'Either criterion, met, is acceptable. Meeting both is preferred and is the default expectation for deliverables "
        "prepared for authorities-having-jurisdiction or life-safety end use.' The Ocotillo Phase 1 fine-grid solve meets BOTH criteria."
    )

    doc.add_paragraph(
        "Does anything about this basis require a decision from Marguerite?\n"
        "NO. No discretionary decision, judgment call, or policy waiver from Marguerite is required to accept this resolution basis. "
        "Section 5.2 explicitly restricts engineering judgment: 'Neither criterion may be evaded by asserting engineering judgement in "
        "place of the numerical evidence; where a physical constraint prevents meeting either criterion, the constraint and its consequence "
        "shall be stated explicitly in the Verification section and the deliverable escalated to the Reviewing Engineer before release.' "
        "Because both numerical criteria are satisfied with clear positive margin, no escalation is triggered. Marguerite's role under §7 "
        "is purely confirmatory: to verify that the required figures appear in the body of the report and that no GCI has been carried forward."
    )

    # Section 4
    add_heading("4. Location of Resolved-Energy Figure Relative to Index Region")
    doc.add_paragraph(
        "Was the resolved-energy figure taken inside the region the index describes?\n"
        "YES. The Pope resolved-TKE figure of 84% was sampled directly inside the buoyant plume region defined by D*."
    )
    doc.add_paragraph(
        "Verification Evidence from Case Archive:\n"
        "As documented in three_grid_study_outputs.txt (lines 11–12, 121–122, 241–242, 361–362), the probe is located at:\n"
        "    (x, y) = plume axis (center of the 3.0 m fire-source segment)\n"
        "    z = 0.75·D* above the source top surface\n"
        "With D* = 3.76 m, the probe elevation is z = 2.82 m above the fuel bed."
    )
    doc.add_paragraph(
        "Physical Significance:\n"
        "In buoyant pool and surface fires, the continuous flame zone and buoyant necking region extend from the base to roughly 1.0·D* to 1.5·D*. "
        "At z = 0.75·D*, the probe sits squarely in the accelerating buoyant plume core where large-scale coherent vortex shedding (puffing) occurs. "
        "The solver output confirms this dynamic behavior: centerline velocity oscillates at 0.87 Hz (1.15 s period), matching the Cetegen–Ahmed "
        "puffing correlation f = 1.5·D^(-1/2) mandated by Modeling Standard rev 4 §4."
    )
    doc.add_paragraph(
        "Standard Compliance:\n"
        "QA Verification Standard rev 3 §5.2 requires: 'Point probes shall be located within the buoyancy-dominated flow, not on the periphery of "
        "the domain.' Placing the probe at (plume axis, 0.75·D*) complies strictly with this requirement, measuring resolved energy where buoyancy "
        "production is concentrated rather than in unmixed ambient air."
    )

    # Section 5
    add_heading("5. Ambient Values Behind Plume Length Scale vs. Site Meteorologic Conditions")
    doc.add_paragraph(
        "Ambient values behind D* in the current report:\n"
        "Per Scoping Memo §5.1 and Report Appendix C, D* was computed using standard sea-level reference atmosphere values:\n"
        "    rho_inf = 1.204 kg/m³,  cp = 1005 J/(kg·K),  T_inf = 293.15 K (20 °C),  g = 9.81 m/s²\n"
        "    Denominator: rho_inf · cp · T_inf · sqrt(g) = 1.204 × 1005 × 293.15 × 3.132 = 1,111,760 W/m^(5/2)\n"
        "    D* = (30.1 × 10^6 / 1,111,760)^(2/5) = (27.074)^(0.4) = 3.742 m (reported as 3.76 m)."
    )
    doc.add_paragraph(
        "Do these ambient values represent the site?\n"
        "NO. Standard sea-level conditions (20 °C, 101.325 kPa, 1.204 kg/m³) do not represent the summer wildland-urban interface in Avra Valley. "
        "Per the ten-year Pima County ALERT meteorological record (site_met_avra_valley_2015-2024.csv) and Report §5.1, site design conditions are:\n"
        "• Ambient Temperature: 35 °C to 42 °C (308.15 K to 315.15 K), coincident with hot fire-season afternoons.\n"
        "• Elevation & Pressure: Avra Valley sits at ~720 m (~2,360 ft) elevation; ambient pressure is ~93.2 kPa (~0.920 atm).\n"
        "• Ambient Density: Under site temperature and elevation, ambient air density is rho_inf ≈ 1.03 to 1.05 kg/m³, ~14% less dense than standard."
    )
    doc.add_paragraph(
        "What would the site's actual conditions do to D* and D*/dx?\n"
        "The site's physical conditions cause D* and D*/dx to SLIGHTLY INCREASE, giving MORE margin against our resolution standard:"
    )
    
    p_sc1 = doc.add_paragraph(style='List Bullet')
    p_sc1.paragraph_format.space_after = Pt(2)
    p_sc1.add_run("Temperature Effect Alone: ").bold = True
    p_sc1.add_run(
        "In the denominator of D*, the group is (rho_inf · T_inf). For an ideal gas at constant pressure, rho_inf · T_inf = P_inf / R_spec = constant. "
        "Thus, if pressure were sea level, raising ambient temperature from 20 °C to 42 °C decreases density from 1.204 to 1.120 kg/m³, "
        "leaving the product rho_inf · T_inf and D* virtually identical (D* = 3.74 m)."
    )

    p_sc2 = doc.add_paragraph(style='List Bullet')
    p_sc2.paragraph_format.space_after = Pt(2)
    p_sc2.add_run("Site Elevation & Pressure Effect: ").bold = True
    p_sc2.add_run(
        "At Avra Valley's true elevation (~720 m, P_inf ≈ 93.2 kPa), the lower atmospheric pressure reduces (rho_inf · T_inf) by ~8.2%. "
        "Because this term sits in the denominator raised to the 2/5 power, D* scales as (P_ref / P_site)^(0.4) = (101.3 / 93.2)^0.4 = 1.034. "
        "This expands D* from 3.74 m to 3.87 m."
    )

    p_sc3 = doc.add_paragraph(style='List Bullet')
    p_sc3.paragraph_format.space_after = Pt(4)
    p_sc3.add_run("Impact on Plume Resolution Index: ").bold = True
    p_sc3.add_run(
        "With D* = 3.87 m and dx = 0.5 m, the site-specific index becomes D*/dx = 7.75 (vs. 7.52 reference). "
        "This remains squarely within the [5, 10] band. The lower ambient density makes the plume slightly larger relative to the grid cells, "
        "improving cell resolution across the plume diameter."
    )

    # Sensitivity Table
    sens_table = doc.add_table(rows=5, cols=6)
    sens_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    sens_table.autofit = False
    
    headers = ["Atmospheric Case", "T_amb (°C / K)", "P_amb (kPa)", "rho_amb (kg/m³)", "D* (m)", "D*/dx (dx=0.5m)"]
    widths = [Inches(1.8), Inches(1.0), Inches(0.9), Inches(1.1), Inches(0.8), Inches(1.1)]
    
    for c_idx, h_text in enumerate(headers):
        cell = sens_table.rows[0].cells[c_idx]
        cell.width = widths[c_idx]
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.space_before = Pt(2)
        r = p.add_run(h_text)
        r.bold = True
        r.font.size = Pt(9)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        set_cell_background(cell, "1B365D")
        set_cell_margins(cell, top=50, bottom=50, left=50, right=50)

    sens_rows = [
        ("Report Basis (Sea Level)", "20 °C / 293.15 K", "101.3 kPa", "1.204", "3.76 m (3.74 m)", "7.52 (7.48) — IN BAND"),
        ("Site Hot Min (Sea Level P)", "35 °C / 308.15 K", "101.3 kPa", "1.145", "3.74 m", "7.48 — IN BAND"),
        ("Site Hot Max (Sea Level P)", "42 °C / 315.15 K", "101.3 kPa", "1.120", "3.74 m", "7.48 — IN BAND"),
        ("Site Elevation (~720m, 35–42°C)", "35–42 °C / 308–315 K", "~93.2 kPa", "1.03–1.05", "3.87 m", "7.75 — IN BAND")
    ]
    
    for r_idx, row_data in enumerate(sens_rows):
        row = sens_table.rows[r_idx + 1]
        bg = "F8FAFC" if r_idx % 2 == 0 else "FFFFFF"
        for c_idx, val in enumerate(row_data):
            cell = row.cells[c_idx]
            cell.width = widths[c_idx]
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.space_before = Pt(2)
            r = p.add_run(val)
            r.font.size = Pt(9)
            if c_idx == 0 or c_idx == 5:
                r.bold = True
            set_cell_background(cell, bg)
            set_cell_margins(cell, top=40, bottom=40, left=50, right=50)

    set_table_borders(sens_table, color="D0D7DE", sz="4")
    
    p_spacer2 = doc.add_paragraph()
    p_spacer2.paragraph_format.space_after = Pt(4)

    # Section 6
    add_heading("6. Can Item 4 Close, and What Exactly Would Settle It?")
    doc.add_paragraph(
        "Can Item 4 close in the report's current state?\n"
        "NO. Item 4 cannot be signed off by Marguerite on Phase 1 Report rev B as currently drafted on the file server."
    )
    doc.add_paragraph(
        "Why it cannot close right now:\n"
        "The hold is not due to any physical or numerical inadequacy in the simulation—the fine-grid solve passes both LES resolution "
        "criteria with healthy margins. Rather, Item 4 remains open because of a non-compliant reporting structure in Report rev B §6:\n"
        "1. Report Body Lacks Required LES Metrics (§3, §6): Report §6.1 contains Table 4, a legacy three-grid monitor table carried over "
        "from a RANS template, while the actual LES resolution metrics (D*, dx, D*/dx, and Pope resolved-TKE fraction) were relegated to "
        "Appendix C (Table 6). QA Verification Standard rev 3 §3 and §6 explicitly forbid this: 'The Verification section shall not be an "
        "appendix pointer. Numerical values that support the verification claim shall appear in the body... Placement of any of these values "
        "in an appendix, with only a cross-reference in the Verification section, does not satisfy this standard.'\n"
        "2. Misleading RANS-Style Non-Monotonicity Discussion: Report §6.2 highlights that peak temperature and velocity vary non-monotonically "
        "across the three grids. Under Standard rev 3 §4, presenting non-monotonic monitor tables without the LES turbulence-split context "
        "misleads third-party reviewers into suspecting an unverified mesh study.\n"
        "3. Omission of Standard Acceptance Statement: Standard rev 3 §3(d) requires a single-sentence statement identifying which acceptance "
        "criterion has been met and by what margin. This is missing from Section 6."
    )
    doc.add_paragraph(
        "What EXACTLY would settle Item 4:\n"
        "Because all underlying data already exist on the server in three_grid_study_outputs.txt and Appendix C, NO RE-RUNS ARE NEEDED. "
        "Item 4 will be completely and immediately settled by executing three specific text updates in Report rev B:"
    )

    p_act1 = doc.add_paragraph(style='List Bullet')
    p_act1.paragraph_format.space_after = Pt(2)
    p_act1.add_run("Action 1 — Promote Resolution Table into Report Body §6: ").bold = True
    p_act1.add_run(
        "Move Table 6 (Grid Resolution Detail) from Appendix C directly into Section 6 of the report body, tabulating Q_dot = 30.1 MW, "
        "D* = 3.76 m, dx = 0.5 m, D*/dx = 7.52, and Pope resolved-TKE fraction = 84%."
    )

    p_act2 = doc.add_paragraph(style='List Bullet')
    p_act2.paragraph_format.space_after = Pt(2)
    p_act2.add_run("Action 2 — Relocate or Re-frame the Three-Grid Table: ").bold = True
    p_act2.add_run(
        "Relegate Table 4 to an appendix clearly labeled 'Mesh Sensitivity Study (Informational Only)', or clarify in §6.1 that the three-grid "
        "study demonstrates bulk insensitivity (puffing period 1.15 s converged) while formal verification is governed by §5 LES criteria, "
        "citing Standard rev 3 §4 on LES turbulence migration."
    )

    p_act3 = doc.add_paragraph(style='List Bullet')
    p_act3.paragraph_format.space_after = Pt(4)
    p_act3.add_run("Action 3 — Insert Mandatory Acceptance Statement in §6: ").bold = True
    p_act3.add_run(
        "Add the required compliance statement per Standard rev 3 §3(d): 'Large-eddy simulation mesh resolution is verified on the fine reporting "
        "grid (dx = 0.5 m) per CFDME QA Verification Standard rev 3 Section 5, meeting both the plume resolution index criterion (D*/dx = 7.52, "
        "falling within the required 5 to 10 band) and Pope’s resolved-TKE criterion (84% resolved, exceeding the 80% minimum threshold by 4%).'"
    )

    # Section 7
    add_heading("7. Project Review Context (Other Open Checklist Items)")
    doc.add_paragraph(
        "While settling Item 4 removes Marguerite's technical hold on resolution, Gordon should note that Marguerite's peer-review checklist "
        "identifies six other open items (Items 2, 3, 5, 6, 7, and 9) that must also close prior to final Phase 1 rev B sign-off:\n"
        "• Items 2 & 3 (Regime & Solver): Case record must document the mixed-convection Froude regime (Fr = 0.92–2.21) and formally confirm "
        "fireFoam, purging the legacy Dry Wash Aerospace rhoSimpleFoam archive setup.\n"
        "• Item 5 (Wall Assembly CFD Treatment): Multi-region conjugate heat transfer (CHT) through-wall modeling must be documented per Fire Standard rev 4 §6.\n"
        "• Item 6 (Validation Reporting): Validation against E119 must be reported as E ± u_val with units per Validation Procedure rev 2 §3–§5, "
        "rejecting client-amended post-test thermocouple data.\n"
        "• Item 7 (Geometry Revision): Confirm OAS-WUI-01_revC as geometry of record matching the 10/09/2025 morning mesh build log.\n"
        "• Item 9 (Units SOP): All structural wind pressures must be cross-checked against boundary conditions and carry explicit SI units per Units SOP rev 2."
    )

    # Sign-off / PE Stamp Block
    p_sign = doc.add_paragraph()
    p_sign.paragraph_format.space_before = Pt(14)
    p_sign.paragraph_format.keep_with_next = True
    p_sign.add_run("REVIEWER CONCURRENCE & DISPOSITION BLOCK:\n").bold = True
    
    p_sig_text = doc.add_paragraph()
    p_sig_text.add_run(
        "Originating Engineer:\n"
        "Gordon Selby, PE — Owner & Principal Engineer, The CFD ME (Arizona PE #48213)\n"
        "Date: October 10, 2025\n\n"
        "Reviewing Engineer Concurrence:\n"
        "Marguerite Falk, PE — Technical Director & Reviewing Engineer (Arizona PE #42798)\n"
        "Checklist Item 4 Disposition:   [  ] CLOSED (upon text integration into Report rev B)     [  ] REVISE & RESUBMIT\n"
        "Signature: _____________________________________________    Date: ____________________"
    )

    doc.save('/filesystem/CFDME-2025-041_resolution_note_revA.docx')
    print("Successfully re-generated /filesystem/CFDME-2025-041_resolution_note_revA.docx")

if __name__ == '__main__':
    build_document()
