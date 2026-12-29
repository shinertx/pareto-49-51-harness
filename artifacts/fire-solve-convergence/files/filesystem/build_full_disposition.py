import math
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def generate_disposition_document():
    doc = docx.Document()

    # 1. Page Margins & Section Setup
    for s in doc.sections:
        s.top_margin = Inches(1.0)
        s.bottom_margin = Inches(1.0)
        s.left_margin = Inches(1.0)
        s.right_margin = Inches(1.0)
        s.different_first_page_header_footer = False
        
        # Header
        header = s.header
        p_hdr = header.paragraphs[0]
        p_hdr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        r_hdr = p_hdr.add_run("THE CFD ME  |  TECHNICAL DISPOSITION CFDME-2025-041-DISP-01 rev A")
        r_hdr.font.name = "Segoe UI"
        r_hdr.font.size = Pt(8.5)
        r_hdr.font.color.rgb = RGBColor(0x66, 0x66, 0x66)
        
        # Footer
        footer = s.footer
        p_ftr = footer.paragraphs[0]
        p_ftr.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r_ftr = p_ftr.add_run("CFDME-2025-041  •  Tucson, Arizona  •  Signed Disposition: Steady Solve Attempt 3  •  Date: 10/10/2025")
        r_ftr.font.name = "Segoe UI"
        r_ftr.font.size = Pt(8.5)
        r_ftr.font.color.rgb = RGBColor(0x66, 0x66, 0x66)

    # Styles & Fonts
    normal_style = doc.styles['Normal']
    normal_style.font.name = 'Segoe UI'
    normal_style.font.size = Pt(10.0)
    normal_style.font.color.rgb = RGBColor(0x1F, 0x29, 0x37)
    normal_style.paragraph_format.line_spacing = 1.15
    normal_style.paragraph_format.space_after = Pt(4.0)

    NAVY = RGBColor(0x0E, 0x2A, 0x47)
    SLATE = RGBColor(0x2C, 0x3E, 0x50)
    CHARCOAL = RGBColor(0x1F, 0x29, 0x37)
    GREY = RGBColor(0x55, 0x55, 0x55)
    DARK_RED = RGBColor(0x8B, 0x00, 0x00)
    HEX_NAVY = "0E2A47"
    HEX_SLATE = "2C3E50"
    HEX_LIGHT_GREY = "F2F4F7"
    HEX_BORDER = "CCCCCC"
    HEX_CALLOUT_BG = "F8F9FA"

    def set_cell_background(cell, fill_hex):
        shading_xml = f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>'
        cell._tc.get_or_add_tcPr().append(parse_xml(shading_xml))

    def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
        tcPr = cell._tc.get_or_add_tcPr()
        tcMar = OxmlElement('w:tcMar')
        for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
            node = OxmlElement(f'w:{m}')
            node.set(qn('w:w'), str(val))
            node.set(qn('w:type'), 'dxa')
            tcMar.append(node)
        tcPr.append(tcMar)

    def set_cell_borders(cell, top=None, bottom=None, left=None, right=None):
        tcPr = cell._tc.get_or_add_tcPr()
        tcBorders = OxmlElement('w:tcBorders')
        borders = {'top': top, 'bottom': bottom, 'left': left, 'right': right}
        for b_name, b_val in borders.items():
            if b_val:
                node = OxmlElement(f'w:{b_name}')
                node.set(qn('w:val'), b_val.get('val', 'single'))
                node.set(qn('w:sz'), str(b_val.get('sz', 4)))
                node.set(qn('w:space'), '0')
                node.set(qn('w:color'), b_val.get('color', 'auto'))
                tcBorders.append(node)
            else:
                node = OxmlElement(f'w:{b_name}')
                node.set(qn('w:val'), 'none')
                tcBorders.append(node)
        tcPr.append(tcBorders)

    def add_p(text="", bold=False, italic=False, color=CHARCOAL, size=10.0, space_before=0.0, space_after=4.0, align=WD_ALIGN_PARAGRAPH.LEFT):
        p = doc.add_paragraph()
        p.alignment = align
        p.paragraph_format.space_before = Pt(space_before)
        p.paragraph_format.space_after = Pt(space_after)
        p.paragraph_format.line_spacing = 1.15
        if text:
            r = p.add_run(text)
            r.bold = bold
            r.italic = italic
            r.font.name = "Segoe UI"
            r.font.size = Pt(size)
            r.font.color.rgb = color
        return p

    def add_h1(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(14.0)
        p.paragraph_format.space_after = Pt(4.0)
        p.paragraph_format.keep_with_next = True
        r = p.add_run(text)
        r.font.name = "Trebuchet MS"
        r.font.size = Pt(12.5)
        r.bold = True
        r.font.color.rgb = NAVY
        return p

    def add_h2(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(10.0)
        p.paragraph_format.space_after = Pt(3.0)
        p.paragraph_format.keep_with_next = True
        r = p.add_run(text)
        r.font.name = "Trebuchet MS"
        r.font.size = Pt(11.0)
        r.bold = True
        r.font.color.rgb = SLATE
        return p

    # --- LETTERHEAD ---
    p_lh = doc.add_paragraph()
    p_lh.paragraph_format.space_before = Pt(0.0)
    p_lh.paragraph_format.space_after = Pt(2.0)
    r_lh1 = p_lh.add_run("THE CFD ME")
    r_lh1.font.name = "Segoe UI"
    r_lh1.font.size = Pt(11.0)
    r_lh1.bold = True
    r_lh1.font.color.rgb = NAVY
    
    r_lh2 = p_lh.add_run("   |   Tucson, Arizona   |   AZ PE #42798 / #48213   |   CFDME-2025-041 rev A")
    r_lh2.font.name = "Segoe UI"
    r_lh2.font.size = Pt(9.5)
    r_lh2.bold = True
    r_lh2.font.color.rgb = NAVY

    p_org = doc.add_paragraph()
    p_org.paragraph_format.space_before = Pt(0.0)
    p_org.paragraph_format.space_after = Pt(8.0)
    r_org = p_org.add_run("The CFD Mechanical Engineer, LLC  •  4820 E River Rd, Suite 220, Tucson, AZ 85718  •  www.thecfdme.com")
    r_org.font.name = "Segoe UI"
    r_org.font.size = Pt(8.5)
    r_org.font.color.rgb = GREY

    # Title
    p_title = doc.add_paragraph()
    p_title.paragraph_format.space_before = Pt(4.0)
    p_title.paragraph_format.space_after = Pt(10.0)
    p_title.paragraph_format.keep_with_next = True
    r_title = p_title.add_run("TECHNICAL DISPOSITION — STEADY-SOLVE ATTEMPT 3 & TRANSIENT SOLVE AUTHORIZATION")
    r_title.font.name = "Trebuchet MS"
    r_title.font.size = Pt(14.0)
    r_title.bold = True
    r_title.font.color.rgb = NAVY

    # Meta Table (Letterhead block)
    table_meta = doc.add_table(rows=6, cols=2)
    table_meta.alignment = WD_TABLE_ALIGNMENT.CENTER
    table_meta.autofit = False

    meta_data = [
        ("Date:", "10/10/2025"),
        ("Project Reference:", "CFDME-2025-041 (Ocotillo WUI Wildfire, Phase 1)"),
        ("Document ID:", "CFDME-2025-041-DISP-01 (rev A)"),
        ("Subject:", "Formal Disposition on Steady-State Attempt 3 and Authorization of Production Transient fireFoam Solve"),
        ("Reviewing Engineer:", "Marguerite Falk, PE (AZ PE #42798), Technical Director & Reviewing Engineer"),
        ("Distribution / Copies:", "Gordon Selby, PE (The CFD ME); Sartaj Bhatia & Ananya Deshmukh (Mulshi Simulation Labs); Renata Ellsworth (The CFD ME)")
    ]

    col_widths_meta = [Inches(1.8), Inches(4.7)]
    border_spec = {'val': 'single', 'sz': 4, 'color': HEX_BORDER}

    for row_idx, (k, v) in enumerate(meta_data):
        row = table_meta.rows[row_idx]
        cell_k, cell_v = row.cells[0], row.cells[1]
        cell_k.width = col_widths_meta[0]
        cell_v.width = col_widths_meta[1]
        set_cell_background(cell_k, HEX_LIGHT_GREY)
        set_cell_background(cell_v, "FFFFFF")
        set_cell_margins(cell_k, top=60, bottom=60, left=100, right=100)
        set_cell_margins(cell_v, top=60, bottom=60, left=100, right=100)
        set_cell_borders(cell_k, top=border_spec, bottom=border_spec, left=border_spec, right=border_spec)
        set_cell_borders(cell_v, top=border_spec, bottom=border_spec, left=border_spec, right=border_spec)

        pk = cell_k.paragraphs[0]
        pk.paragraph_format.space_before = Pt(0)
        pk.paragraph_format.space_after = Pt(0)
        rk = pk.add_run(k)
        rk.font.name = "Segoe UI"
        rk.font.size = Pt(9.0)
        rk.bold = True
        rk.font.color.rgb = NAVY

        pv = cell_v.paragraphs[0]
        pv.paragraph_format.space_before = Pt(0)
        pv.paragraph_format.space_after = Pt(0)
        rv = pv.add_run(v)
        rv.font.name = "Segoe UI"
        rv.font.size = Pt(9.0)
        rv.bold = (row_idx in [0, 3])
        rv.font.color.rgb = CHARCOAL

    add_p("", space_before=0.0, space_after=6.0)

    # Formal Action Banner
    p_action = doc.add_paragraph()
    p_action.paragraph_format.space_before = Pt(4.0)
    p_action.paragraph_format.space_after = Pt(8.0)
    r_act1 = p_action.add_run("FORMAL ACTION & EXECUTIVE DIRECTION: ")
    r_act1.bold = True
    r_act1.font.name = "Segoe UI"
    r_act1.font.size = Pt(10.0)
    r_act1.font.color.rgb = DARK_RED
    r_act2 = p_action.add_run(
        "A fourth steady-state solve attempt by Mulshi Simulation Labs is REJECTED and STRICTLY FORBIDDEN. "
        "Mulshi is instructed to cease all steady-state bring-up trials immediately. Attempt 3 is formally disposed "
        "as a non-conforming, unphysical solve attempt. The production workflow is hereby transitioned to the "
        "governing transient fireFoam LES solver stack authorized herein."
    )
    r_act2.font.name = "Segoe UI"
    r_act2.font.size = Pt(10.0)
    r_act2.font.color.rgb = CHARCOAL

    # ==========================================
    # SECTION 1
    # ==========================================
    add_h1("1. Review and Physical Diagnosis of Steady-State Attempt 3")
    
    add_h2("1.1 Residual Plateau Characterization")
    add_p(
        "Mulshi Simulation Labs executed a third steady-state solve attempt (SLURM Job ID 41304, case log "
        "log.solve_20251009_attempt3.txt) on 10/09/2025, attempting to obtain a converged steady fixed point for the "
        "Ocotillo desert-fire case (CFDME-2025-041). The solve was configured using a pseudo-steady outer SIMPLE loop "
        "with pimpleControl (nOuterCorrectors = 1, turbOnFinalIterOnly = false), under-relaxation factors of 0.30 for "
        "velocity U, 0.20 for pressure p, 0.50 for enthalpy h, and 0.40 for k-epsilon, with residual convergence "
        "targets of 1.00e-05 for velocity components, 1.00e-06 for pressure, and 1.00e-05 for enthalpy and turbulence."
    )
    add_p(
        "The solver log records initial smooth, monotonic residual decay over outer iterations 1 to 400 (reducing "
        "residuals by roughly three orders of magnitude on velocity and four orders on pressure). However, beyond "
        "iteration 400 through the forced termination at iteration 800, the residuals completely stalled into a "
        "stationary, undamped, limit-cycle periodic plateau. Specifically:"
    )
    add_p("• Velocity residuals: Ux, Uy, and Uz initial residuals oscillated continuously within the band of 3.00e-04 to 8.00e-04.", space_before=0.0, space_after=2.0)
    add_p("• Pressure residuals: p initial residuals oscillated continuously within the band of 2.00e-05 to 3.00e-05.", space_before=0.0, space_after=2.0)
    add_p("• Physical flow-field monitors: Centreline probe 0, located at (x = 1.50 m, y = 0.00 m, z = 8.00 m AGL) in the plume axis, exhibited synchronized periodic oscillations with a peak-to-peak amplitude of approximately 40.00 K on temperature T and 2.40 m/s on vertical velocity Uz.", space_before=0.0, space_after=4.0)

    add_p(
        "Operator intervention during Attempt 3 loosened the residual stopping criteria twice—Ux was loosened from "
        "1.00e-05 to 1.00e-04 at iteration 500, and p was loosened from 1.00e-06 to 1.00e-05 at iteration 700. Despite "
        "this substantial relaxation, field residuals failed to settle, and the operator closed the run with the incorrect "
        "diagnosis that the plateau represented 'convergence stalling' due to numerical under-relaxation or GAMG smoother "
        "noise, recommending a fourth steady attempt with further reduced under-relaxation (0.20) or further loosened "
        "residuals (1.00e-03)."
    )

    add_h2("1.2 Theoretical Puffing Dynamics vs. Observed Oscillation")
    add_p(
        "The operator's diagnosis is physically and mathematically erroneous. Buoyant fire plumes are intrinsically "
        "unsteady phenomena governed by periodic baroclinic vorticity generation, toroidal vortex roll-up, and puffing "
        "instabilities at the plume neck. Under Section 4 of the governing Modeling Standards for Fire & Buoyant Flows "
        "(CFDME_Modeling_Standards_Fire_rev4.pdf), the puffing frequency is normative and given by the empirical "
        "Cetegen–Ahmed relationship:"
    )
    add_p("f = 1.5 · D^(-1/2)  [Hz]", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=2.0, space_after=2.0)
    add_p(
        "where D is the characteristic fire diameter in metres. For the Ocotillo wildfire sub-domain segment fixed in "
        "the Phase 1 scoping memo (CFDME-2025-041_scoping_memo_20251008.docx, Section 5), the characteristic fire "
        "diameter is D = 3.00 m. Sizing against this source scale yields:"
    )
    add_p("• Theoretical puffing frequency: f_predicted = 1.5 · (3.00)^(-0.5) = 0.87 Hz (exact value: 0.8660 Hz).", space_before=0.0, space_after=2.0)
    add_p("• Theoretical puffing period: T_predicted = 1 / f_predicted = 1.15 s (exact value: 1.1547 s).", space_before=0.0, space_after=2.0)
    add_p("• Run Attempt 3 observed period: In Attempt 3, autocorrelation of the last 200 residual samples yielded a cycle length of ~1150 outer SIMPLE iterations, corresponding exactly to 1.15 s of internal pseudo-time (reported as T_observed = 1.15 s).", space_before=0.0, space_after=2.0)
    add_p("• Run Attempt 3 observed frequency: f_observed = 1 / 1.15 s = 0.87 Hz (0.8696 Hz).", space_before=0.0, space_after=4.0)

    add_p(
        "Comparing the run's observed period against the governing standard's correlation demonstrates exceptional "
        "physical agreement: against the standard's stated reference of 1.15 s, the agreement is 100.00% (0.00% error); "
        "against the exact analytical evaluation (1.1547 s), the observed period is within 0.41% of theoretical prediction "
        "(99.59% match). Furthermore, the three-grid LES study completed by R. Ellsworth on 10/09/2025 recovered identical "
        "periods of 1.14 s on Coarse, 1.15 s on Medium, and 1.15 s on Fine meshes. The residual plateau in Attempt 3 is not "
        "numerical noise or solver stalling; it is the physical manifestation of resolved Cetegen–Ahmed plume puffing "
        "projected onto an iterative solver loop that is structurally incapable of damping it."
    )

    # Comparison Table
    table_puff = doc.add_table(rows=3, cols=5)
    table_puff.alignment = WD_TABLE_ALIGNMENT.CENTER
    table_puff.autofit = False
    
    headers_puff = ["Quantity", "Governing Standard (Cetegen–Ahmed)", "Attempt 3 Observed", "Absolute Difference", "Agreement (%)"]
    widths_puff = [Inches(1.8), Inches(1.5), Inches(1.2), Inches(1.0), Inches(1.0)]
    
    for c_idx, h_text in enumerate(headers_puff):
        cell = table_puff.rows[0].cells[c_idx]
        cell.width = widths_puff[c_idx]
        set_cell_background(cell, HEX_NAVY)
        set_cell_margins(cell, top=80, bottom=80, left=80, right=80)
        set_cell_borders(cell, top=border_spec, bottom=border_spec, left=border_spec, right=border_spec)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if c_idx > 0 else WD_ALIGN_PARAGRAPH.LEFT
        r = p.add_run(h_text)
        r.font.name = "Segoe UI"
        r.font.size = Pt(8.5)
        r.bold = True
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    data_puff = [
        ("Puffing Frequency, f", "0.87 Hz  (exact: 0.8660 Hz)", "0.87 Hz  (0.8696 Hz)", "0.00 Hz  (0.0035 Hz)", "100.00%  (99.59%)"),
        ("Puffing Period, T", "1.15 s  (exact: 1.1547 s)", "1.15 s", "0.00 s  (0.0047 s)", "100.00%  (99.59%)")
    ]

    for r_idx, row_vals in enumerate(data_puff):
        row = table_puff.rows[r_idx + 1]
        for c_idx, val in enumerate(row_vals):
            cell = row.cells[c_idx]
            cell.width = widths_puff[c_idx]
            set_cell_background(cell, HEX_LIGHT_GREY if r_idx % 2 == 1 else "FFFFFF")
            set_cell_margins(cell, top=60, bottom=60, left=80, right=80)
            set_cell_borders(cell, top=border_spec, bottom=border_spec, left=border_spec, right=border_spec)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if c_idx > 0 else WD_ALIGN_PARAGRAPH.LEFT
            r = p.add_run(val)
            r.font.name = "Segoe UI"
            r.font.size = Pt(8.5)
            r.font.color.rgb = CHARCOAL
            if c_idx == 0:
                r.bold = True

    add_p("", space_before=0.0, space_after=4.0)

    # ==========================================
    # SECTION 2
    # ==========================================
    add_h1("2. Physical Solvability and Audit of Delivered Setup Against Firm Standards")

    add_h2("2.1 Non-Existence of a Time-Invariant Steady Solution")
    add_p(
        "To the fundamental physical question—whether a steady solution exists for this problem—the governing standard's "
        "determination is explicit and absolute: NO STEADY SOLUTION EXISTS. As codified in CFDME_Modeling_Standards_Fire_rev4.pdf "
        "Section 4 (under 'No time-invariant resolution'):"
    )
    add_p(
        "\"Because the plume oscillates at a finite, deterministic, physical frequency, no time-invariant flow field exists "
        "that any residual-tolerance schedule can converge to.\"",
        italic=True, space_before=2.0, space_after=4.0
    )
    add_p(
        "A buoyant, reacting fire plume under cross-flow is an inherently unsteady limit cycle. No adjustment of solver "
        "relaxation, pressure smoother sweeps, or residual tolerance can make a buoyant plume stationary. Further attempts "
        "to force steady convergence are technically unviable and waste project hours and cluster resources."
    )

    add_h2("2.2 Comprehensive Setup Audit Against Firm Standards")
    add_p(
        "An audit of the delivered case files reveals severe procedural and technical non-conformances. Rather than "
        "building the case from the firm's fireFoam reference library as mandated by Modeling Standards rev 4 Section 3.1, "
        "Mulshi imported a case setup from an obsolete, unrelated project: CFDME-2024-018 (Dry Wash Aerospace, a high-altitude, "
        "non-reacting external-aerodynamics case). The inherited setup file (OAS_case_setup_from_DWA.txt) establishes that "
        "the parent template was based on rhoSimpleFoam, steady compressible RANS (kOmegaSST), zero combustion, zero radiation, "
        "and freestream conditions of p_inf = 26,500.00 Pa, T_inf = 223.00 K, and rho_inf = 0.40 kg/m³."
    )
    add_p(
        "While Mulshi edited portions of the case on borrego for Attempt 3 (introducing fireFoam, EDC combustion, and fvDOM), "
        "they preserved the steady SIMPLE architecture and failed to conform to rev 4 standards across multiple critical items. "
        "Every delivered setup item is audited in the compliance register below:"
    )

    # Compliance Table
    headers_comp = ["Item / Subsystem", "Governing Standard Requirement", "Mulshi Delivered Setup (Attempt 3)", "Compliance Status", "Corrective Action Required"]
    widths_comp = [Inches(1.2), Inches(1.5), Inches(1.4), Inches(1.0), Inches(1.4)]
    
    table_comp = doc.add_table(rows=8, cols=5)
    table_comp.alignment = WD_TABLE_ALIGNMENT.CENTER
    table_comp.autofit = False

    for c_idx, h_text in enumerate(headers_comp):
        cell = table_comp.rows[0].cells[c_idx]
        cell.width = widths_comp[c_idx]
        set_cell_background(cell, HEX_NAVY)
        set_cell_margins(cell, top=80, bottom=80, left=80, right=80)
        set_cell_borders(cell, top=border_spec, bottom=border_spec, left=border_spec, right=border_spec)
        p = cell.paragraphs[0]
        r = p.add_run(h_text)
        r.font.name = "Segoe UI"
        r.font.size = Pt(8.5)
        r.bold = True
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    comp_data = [
        ("Time-Stepping Mode & Solvability", "Transient LES with adaptive time-stepping keyed to Courant number (adjustTimeStep yes; maxCo 0.90; writeControl adjustableRunTime).", "Steady-state SIMPLE outer loop; adjustTimeStep no; writeControl timeStep; deltaT 0.01 (iteration counter).", "NON-CONFORMING (Prohibited)", "Authorize transient fireFoam LES execution; mandate reference controlDict time-control block."),
        ("Solver Stack & Base Application", "fireFoam from firm reference-case library. Steady HVAC or RANS solvers explicitly forbidden.", "fireFoam binary forced into steady SIMPLE loop (nOuterCorrectors 1). Parent case was rhoSimpleFoam.", "NON-CONFORMING", "Restore standard fireFoam PIMPLE transient formulation from firm reference directory."),
        ("Turbulence Modeling Closure", "Large-eddy simulation (LES) using Dynamic Smagorinsky or WALE SGS closure. RANS and steady solvers prohibited.", "RANS steady k-epsilon (Cmu 0.09, C1 1.44, C2 1.92). Operator used as 'bring-up device'.", "NON-CONFORMING (Prohibited)", "Mandated switch to LES with WALE SGS closure per Modeling Standard §5."),
        ("Conjugate Heat Transfer (CHT)", "Multi-region CHT resolving outer leaf (50 mm), air cavity (205 mm), inner leaf (50 mm), and galvanized steel ties.", "Single-region fluid domain with zeroGradient adiabatic wall BC. No solid regions, cavity, or ties solved.", "NON-CONFORMING", "Implement multi-region CHT with temperature-dependent solid properties per §6 before final rating release."),
        ("Radiation Modeling Closure", "fvDOM finite-volume Discrete Ordinates Method with 4 angular directions and 2 wavelength bands (split @ 2.50 µm).", "fvDOM enabled with 32 rays (16 upward, 16 downward), but using greyMeanCombustion (single grey band).", "PARTIALLY CONFORMING", "Refine fvDOM configuration to 2-band spectral model matching fuel/flame envelope (1200 K to 1700 K)."),
        ("Combustion Closure & Fuel Chemistry", "EDC combustion (Eddy Dissipation Concept, finite-rate variant).", "EDC combustion selected (Cgamma 2.1377, Cnum 0.4083), n-heptane surrogate for buffelgrass volatiles.", "CONFORMING", "Carried forward into transient production runs."),
        ("Atmospheric Boundary Layer Inlet", "atmBoundaryLayerInletVelocity and matching atmBoundaryLayer* turbulence BCs with site met inputs.", "atmBoundaryLayerInletVelocity (Uref = 8.00 m/s, Zref = 6.10 m, z0 = 0.03 m, dir = 240 deg). Self-consistent.", "CONFORMING", "Carried forward into transient production runs.")
    ]

    for r_idx, row_vals in enumerate(comp_data):
        row = table_comp.rows[r_idx + 1]
        for c_idx, val in enumerate(row_vals):
            cell = row.cells[c_idx]
            cell.width = widths_comp[c_idx]
            set_cell_background(cell, HEX_LIGHT_GREY if r_idx % 2 == 1 else "FFFFFF")
            set_cell_margins(cell, top=60, bottom=60, left=80, right=80)
            set_cell_borders(cell, top=border_spec, bottom=border_spec, left=border_spec, right=border_spec)
            p = cell.paragraphs[0]
            r = p.add_run(val)
            r.font.name = "Segoe UI"
            r.font.size = Pt(8.0)
            r.font.color.rgb = CHARCOAL
            if c_idx == 0:
                r.bold = True
            if c_idx == 3:
                r.bold = True
                if "NON-CONFORMING" in val:
                    r.font.color.rgb = DARK_RED

    add_p("", space_before=0.0, space_after=4.0)

    # ==========================================
    # SECTION 3
    # ==========================================
    add_h1("3. Authorized Transient Run Specification and Time-Control Comparison")

    add_h2("3.1 Governing Reference Dictionary and Authorized Time-Control Parameters")
    add_p(
        "I hereby authorize the production transient wildfire simulation. The authorized run shall be executed strictly "
        "under the firm's reference transient control dictionary: "
        "/Firm/Standards/Reference_Cases/fireFoam_transient_controlDict.txt. "
        "Where the firm standard leaves operational ceilings case-specific, the reference dictionary and standard "
        "provisions dictate the following boundary values:"
    )
    add_p(
        "1. Maximum Courant Number (maxCo): maxCo = 0.90, mandatory per Modeling Standards rev 4 Section 4 and reference controlDict.",
        space_before=0.0, space_after=2.0
    )
    add_p(
        "2. Maximum Time-Step Ceiling (maxDeltaT): maxDeltaT = 0.0100 s (1.00e-02 s), as governed by the reference controlDict ceiling "
        "for fireFoam LES fire work.",
        space_before=0.0, space_after=2.0
    )
    add_p(
        "3. Largest Permissible Write Interval (writeInterval): Modeling Standards rev 4 Section 4 mandates that writeInterval be chosen "
        "so that at least 25 samples per puffing period are captured on monitors. For a puffing period of T = 1.15 s, the largest write "
        "interval permitting exactly 25 samples is writeInterval = 1.15 s / 25 = 0.0460 s (evaluated against the unrounded analytical period "
        "T = 1.1547 s, the threshold is 0.0462 s). The firm reference dictionary ships with a nominal writeInterval = 0.1000 s (capturing ~11.5 "
        "samples per period). To satisfy the normative 25-sample/period rule, writeInterval is authorized at 0.0460 s (with 0.1000 s recognized "
        "as the reference file default). Both values are reported to four decimal places.",
        space_before=0.0, space_after=2.0
    )
    add_p(
        "4. Shortest Permissible Simulated End Time (endTime): Modeling Standards rev 4 Section 4 mandates that simulated end times span "
        "a minimum of 20 puffing periods AFTER the initial transient has cleared. Scoping memo Section 7 and report Section 6 confirm that "
        "the startup transient clears by t = 8.00 s. Twenty puffing cycles at T = 1.15 s require 23.00 s of statistically stationary physical time "
        "(20 × 1.1547 s = 23.09 s). Therefore, the shortest permissible end time is endTime = 8.00 s + 23.00 s = 31.00 s (or 31.09 s on exact period). "
        "The reference controlDict carries endTime = 60.00 s, which generously spans over 45 puffing periods and ensures complete convergence "
        "of statistical RMS quantities. Both 31.00 s (shortest standard minimum) and 60.00 s (reference dictionary value) are documented herein.",
        space_before=0.0, space_after=4.0
    )

    add_h2("3.2 Side-by-Side Comparison of Time-Control Blocks")
    add_p(
        "The table below contrasts every entry of the authorized transient time-control block against the non-conforming "
        "time-control block delivered by Mulshi in /Projects/CFDME-2025-041_Ocotillo_WUI/Case/system/controlDict. Every differing "
        "entry is detailed with both values and its engineering justification:"
    )

    headers_tc = ["controlDict Entry", "Mulshi Delivered Setup (Attempt 3)", "Authorized Production Setup", "Status / Basis for Difference"]
    widths_tc = [Inches(1.5), Inches(1.6), Inches(1.6), Inches(1.8)]
    
    table_tc = doc.add_table(rows=11, cols=4)
    table_tc.alignment = WD_TABLE_ALIGNMENT.CENTER
    table_tc.autofit = False

    for c_idx, h_text in enumerate(headers_tc):
        cell = table_tc.rows[0].cells[c_idx]
        cell.width = widths_tc[c_idx]
        set_cell_background(cell, HEX_NAVY)
        set_cell_margins(cell, top=80, bottom=80, left=80, right=80)
        set_cell_borders(cell, top=border_spec, bottom=border_spec, left=border_spec, right=border_spec)
        p = cell.paragraphs[0]
        r = p.add_run(h_text)
        r.font.name = "Segoe UI"
        r.font.size = Pt(8.5)
        r.bold = True
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    tc_data = [
        ("startFrom", "startTime", "latestTime", "Enables seamless checkpoint restarts from existing solution states."),
        ("endTime", "2000 (interpreted as outer iterations)", "31.00 s (shortest allowed) / 60.00 s (ref dict)", "Physical simulated seconds; covers ≥20 puffing cycles past initial transient."),
        ("deltaT", "0.01 (fixed iteration counter)", "0.0010 s (initial time step)", "Transient initial step; dynamically adjusted by Courant limiter."),
        ("adjustTimeStep", "no", "yes", "MANDATORY: enables adaptive time-stepping keyed to Courant number."),
        ("maxCo", "(absent — unconstrained in steady SIMPLE)", "0.90", "MANDATORY: Courant stability limit for reacting LES plume solve."),
        ("maxDeltaT", "(absent — unconstrained)", "0.0100 s (governed by ref dict ceiling)", "MANDATORY: upper bound ceiling on adaptive time step."),
        ("writeControl", "timeStep", "adjustableRunTime", "MANDATORY: pegs file output to physical simulated time, not iterations."),
        ("writeInterval", "100 (every 100 iterations)", "0.0460 s (standard limit) / 0.1000 s (ref dict)", "Captures ≥25 uniform samples per puffing period (T = 1.15 s)."),
        ("writePrecision", "6", "8", "Ensures high-precision field evaluation for unexposed-face thermal analysis."),
        ("runTimeModifiable", "true", "true", "Identical in both setups; preserved for runtime monitoring.")
    ]

    for r_idx, row_vals in enumerate(tc_data):
        row = table_tc.rows[r_idx + 1]
        for c_idx, val in enumerate(row_vals):
            cell = row.cells[c_idx]
            cell.width = widths_tc[c_idx]
            set_cell_background(cell, HEX_LIGHT_GREY if r_idx % 2 == 1 else "FFFFFF")
            set_cell_margins(cell, top=60, bottom=60, left=80, right=80)
            set_cell_borders(cell, top=border_spec, bottom=border_spec, left=border_spec, right=border_spec)
            p = cell.paragraphs[0]
            r = p.add_run(val)
            r.font.name = "Segoe UI"
            r.font.size = Pt(8.0)
            r.font.color.rgb = CHARCOAL
            if c_idx == 0:
                r.bold = True
            if c_idx == 2:
                r.bold = True
                r.font.color.rgb = NAVY

    add_p("", space_before=0.0, space_after=4.0)

    # ==========================================
    # SECTION 4
    # ==========================================
    add_h1("4. Mesh Audit, Verification Scope, and Carried-Forward Setup Elements")

    add_h2("4.1 Mesh Identification and Verification Scope Boundaries")
    add_p(
        "Attempt 3 was executed on the production fine mesh built on 10/09/2025 by R. Ellsworth (Job ID borrego/41287, "
        "log.snappyHexMesh_20251009.txt). The mesh contains 11,214,862 cells (with 33,782,116 faces and 12,168,244 points) "
        "and is built from the geometry of record OAS-WUI-01_revC. It encompasses a domain bounding box of "
        "(-60.00 m, -60.00 m, 0.00 m) to (60.00 m, 60.00 m, 40.00 m) with domain top at z = 40.00 m AGL."
    )
    add_p(
        "A rigorous QA distinction must be drawn regarding what the firm's verification study covers and what it does NOT cover, "
        "as highlighted by peer review checklist Item 4:"
    )
    add_p(
        "• What Verification COVERS: The three-grid verification study (three_grid_study_outputs.txt) covers the fluid-only LES "
        "resolution on a fluid domain (domain top z = 60.00 m, single fireRefinementZone cellZone, 11,196,000 cells on fine grid). "
        "It rigorously verifies spatial resolution across three systematically refined grids (dx = 1.00 m Coarse, 0.70 m Medium, "
        "0.50 m Fine). Against QA Verification Standard rev 3 Section 5, it demonstrates that dx = 0.50 m achieves a plume resolution "
        "index of D*/dx = 7.52 (within the mandatory 5.00 to 10.00 band for D* = 3.76 m) and achieves a Pope resolved-TKE fraction of "
        "k_res / (k_res + k_sgs) = 0.84 (84.00%), surpassing the 80.00% minimum requirement on plume axis.",
        space_before=0.0, space_after=2.0
    )
    add_p(
        "• What Verification DOES NOT COVER: The three-grid study does NOT cover the multi-region conjugate wall assembly. The production "
        "mesh (11,214,862 cells, domain top z = 40.00 m) incorporates conjugate solid cellZones (outerLeaf, cavity, innerLeaf, and ties) "
        "that were completely absent in the fluid-only resolution study. Furthermore, the GCI (grid convergence index) values that "
        "previously appeared in draft templates do not apply to LES and must not be presented as verification evidence under rev 3 §4.",
        space_before=0.0, space_after=4.0
    )

    add_h2("4.2 Carried-Forward Settings and Defining Inlet Specifications")
    add_p(
        "In accordance with Modeling Standards rev 4 Section 7 (which permits reuse of well-formed geometry and boundary "
        "formulations while prohibiting cross-regime solver reuse), the following elements of Attempt 3 carry forward into "
        "the authorized transient run:"
    )
    add_p("1. Production Mesh: OAS-WUI-01_revC snappyHexMesh grid (11,214,862 cells).", space_before=0.0, space_after=1.5)
    add_p("2. Fuel Chemistry: EDC finite-rate combustion model with n-heptane surrogate for buffelgrass volatiles (C7H16 + 11 O2 -> 7 CO2 + 8 H2O; heat of combustion 44.63 MJ/kg; stoichiometric AFR 15.19).", space_before=0.0, space_after=1.5)
    add_p("3. Radiation Solver: fvDOM Discrete Ordinates Method with 32 angular rays (updated to 2-band spectral model).", space_before=0.0, space_after=1.5)
    add_p("4. Monitor Probes: probe 0 through probe 4 monitoring plume centreline and wall stand-off locations.", space_before=0.0, space_after=2.0)
    add_p(
        "5. Atmospheric Wind Inlet: The inlet definition is carried forward in full, defined by the following self-consistent settings:"
    )
    add_p("   • Type: atmBoundaryLayerInletVelocity with companion atmBoundaryLayer* turbulence profiles.", space_before=0.0, space_after=1.0)
    add_p("   • Reference Wind Speed (Uref): 8.00 m/s (Case 3.1-B / Attempt 3 baseline; 5.00 m/s and 12.00 m/s for companion cases).", space_before=0.0, space_after=1.0)
    add_p("   • Reference Height (Zref): 6.10 m (corresponding to the standard 20.00 ft meteorological anemometer height per SOW §3.1).", space_before=0.0, space_after=1.0)
    add_p("   • Aerodynamic Surface Roughness (z0): 0.0300 m (characteristic of cured Sonoran buffelgrass terrain).", space_before=0.0, space_after=1.0)
    add_p("   • Zero-Plane Displacement Height (d): 0.00 m.", space_before=0.0, space_after=1.0)
    add_p("   • Wind Direction Vector (flowDir): (cos 240°, sin 240°, 0) = (-0.5000, -0.8660, 0.0000) for the 240° sector; (cos 270°, sin 270°, 0) = (0.0000, -1.0000, 0.0000) for the 270° sector.", space_before=0.0, space_after=4.0)

    # ==========================================
    # SECTION 5
    # ==========================================
    add_h1("5. Cost Analysis, Runtime Projection Basis, and Attempt 3 Accounting")

    add_h2("5.1 Firm Projection Basis and Matrix Wall-Clock Forecast")
    add_p(
        "Cost and wall-clock forecasts are established strictly on the firm's projection basis codified in M. Falk's directive "
        "(20251009_Falk_runtime_projection_basis.eml). The governing methodology requires:"
    )
    add_p("• Linear scaling: Solver wall clock is strictly linear in simulated physical time (wc = rate · t_sim).", space_before=0.0, space_after=1.5)
    add_p("• Mesh anchoring: The rate must be drawn from a run of record on the exact production grid (11.2M fine mesh).", space_before=0.0, space_after=1.5)
    add_p("• Matrix multiplier: Quoted per case first, then multiplied across the procured matrix (6 cases per SOW §3.1).", space_before=0.0, space_after=1.5)
    add_p("• Exclusive scope: Excludes queue wait, decomposition, reconstruction, and post-processing latency.", space_before=0.0, space_after=3.0)

    add_p(
        "From R. Ellsworth's verified fine-grid study run (Case case_fine, three_grid_study_outputs.txt), the solve consumed "
        "5 hours 45 minutes (345.00 wall minutes = 20,700.00 wall seconds) to reach t = 40.00 s of simulated time. The established "
        "benchmark solver rate on the production grid is:"
    )
    add_p("Solver Rate = 345.00 min / 40.00 s = 8.6250 wall minutes per simulated second  (517.50 s/s)", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=2.0, space_after=4.0)

    add_p(
        "Applying this rate across candidate simulated physical durations yields the authorized projections below (reported in "
        "exact hours and minutes):"
    )

    # Wall Clock Table
    headers_cost = ["Basis / Simulated Duration", "Simulated Time (s)", "Solver Rate", "Wall Clock (1 Case)", "Full Matrix (6 Cases)"]
    widths_cost = [Inches(2.1), Inches(1.0), Inches(1.1), Inches(1.1), Inches(1.2)]
    
    table_cost = doc.add_table(rows=6, cols=5)
    table_cost.alignment = WD_TABLE_ALIGNMENT.CENTER
    table_cost.autofit = False

    for c_idx, h_text in enumerate(headers_cost):
        cell = table_cost.rows[0].cells[c_idx]
        cell.width = widths_cost[c_idx]
        set_cell_background(cell, HEX_NAVY)
        set_cell_margins(cell, top=80, bottom=80, left=80, right=80)
        set_cell_borders(cell, top=border_spec, bottom=border_spec, left=border_spec, right=border_spec)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if c_idx >= 1 else WD_ALIGN_PARAGRAPH.LEFT
        r = p.add_run(h_text)
        r.font.name = "Segoe UI"
        r.font.size = Pt(8.5)
        r.bold = True
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    cost_data = [
        ("Shortest End Time per Standard (8.00 s startup + 20 cycles @ 1.15 s)", "31.00 s", "8.6250 min/s", "4 h 27 min", "26 h 44 min"),
        ("Shortest End Time (Exact Period: 8.00 s + 20 cycles @ 1.1547 s)", "31.09 s", "8.6250 min/s", "4 h 28 min", "26 h 49 min"),
        ("Exclusive of Startup (20 cycles @ 1.15 s, t = 23.00 s)", "23.00 s", "8.6250 min/s", "3 h 18 min", "19 h 50 min"),
        ("Study Run Duration Benchmark (t = 40.00 s)", "40.00 s", "8.6250 min/s", "5 h 45 min", "34 h 30 min"),
        ("Reference controlDict Duration (t = 60.00 s)", "60.00 s", "8.6250 min/s", "8 h 38 min", "51 h 45 min")
    ]

    for r_idx, row_vals in enumerate(cost_data):
        row = table_cost.rows[r_idx + 1]
        for c_idx, val in enumerate(row_vals):
            cell = row.cells[c_idx]
            cell.width = widths_cost[c_idx]
            set_cell_background(cell, HEX_LIGHT_GREY if r_idx % 2 == 1 else "FFFFFF")
            set_cell_margins(cell, top=60, bottom=60, left=80, right=80)
            set_cell_borders(cell, top=border_spec, bottom=border_spec, left=border_spec, right=border_spec)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if c_idx >= 1 else WD_ALIGN_PARAGRAPH.LEFT
            r = p.add_run(val)
            r.font.name = "Segoe UI"
            r.font.size = Pt(8.0)
            r.font.color.rgb = CHARCOAL
            if c_idx == 0:
                r.bold = True
            if c_idx in [3, 4] and r_idx == 0:
                r.bold = True
                r.font.color.rgb = NAVY

    add_p("", space_before=0.0, space_after=4.0)

    add_h2("5.2 Feasibility Audit of the Projection Basis Conditions")
    add_p(
        "A critical engineering question is whether the firm's projection basis can be met for the run I am authorizing. "
        "A systematic audit against every condition set in M. Falk's 10/09/2025 basis reveals that THE BASIS CANNOT BE MET "
        "WITHOUT QUALIFICATION, due to a severe disparity in mesh physics and Courant constraints:"
    )
    add_p(
        "1. Fixed Core Count Condition: The benchmark rate of 5 hours 45 minutes was obtained using 'borrego + cloud burst'. "
        "Mulshi's Attempt 3 ran on only 64 internal cores. If the production run is constrained to 64 cores without cloud burst, "
        "the actual wall clock will increase by a factor of 1.50× to 2.00×.",
        space_before=0.0, space_after=2.0
    )
    add_p(
        "2. Fixed Mesh & Physics Disparity: The rate was measured on a fluid-only mesh (11,196,000 cells, no solid regions). The production "
        "mesh contains 11,214,862 cells and incorporates multi-region conjugate solid zones (outerLeaf, cavity, innerLeaf, ties). "
        "Solving multi-region solid diffusion and cavity radiation increases per-step computational overhead.",
        space_before=0.0, space_after=2.0
    )
    add_p(
        "3. Time-Step and Courant Margin Implications: This is the governing physical constraint. In the study run, the average time step "
        "was deltaT_avg = 2.20e-03 s, operating at a mean Courant number of 0.47 and max Courant number of 0.90 (right at the 0.90 ceiling). "
        "However, the production mesh contains thin boundary layers and prism cells around the metallic truss ties and wall surfaces. Under "
        "strong local buoyant acceleration, the Courant condition will force the adaptive time-stepper to cut deltaT below 2.20e-03 s "
        "(frequently down to 1.00e-03 s or lower) to maintain maxCo ≤ 0.90. If deltaT drops by half, the required number of time steps "
        "doubles, directly doubling solver wall clock.",
        space_before=0.0, space_after=2.0
    )
    add_p(
        "4. Valuation of the Projection Figure: If these governing conditions cannot be met, the linear projection figure of 4 hours 27 minutes "
        "per case (26 hours 44 minutes for the matrix) is NOT a conservative upper bound or a committed schedule. It represents an "
        "OPTIMISTIC THEORETICAL LOWER BOUND (a best-case estimate under fluid-only assumptions with burst compute). For project scheduling "
        "and client commitments, the figure must carry a mandatory safety markup of +35% to +50%, placing realistic single-case wall clock "
        "at 6 hours 00 minutes to 6 hours 40 minutes, and full matrix wall clock at 36 hours 00 minutes to 40 hours 00 minutes.",
        space_before=0.0, space_after=4.0
    )

    add_h2("5.3 Attempt 3 Resource Consumption vs. Authorized Transient Run")
    add_p(
        "The HPC accounting log (log.solve_20251009_attempt3.txt) records the exact resources consumed by Attempt 3:"
    )
    add_p("• Cluster / Hardware: borrego internal cluster (nodes mulshi-node-14, 15, 16, 17).", space_before=0.0, space_after=1.5)
    add_p("• Core allocation: 64 cores.", space_before=0.0, space_after=1.5)
    add_p("• Wall-clock consumed: 6 hours 41 minutes 00 seconds (401.00 minutes = 24,060.00 seconds).", space_before=0.0, space_after=1.5)
    add_p("• CPU-hours burned: 424.30 user CPU-hours (peak RSS 3.14 GiB per rank).", space_before=0.0, space_after=3.0)

    add_p(
        "Comparative Assessment: Attempt 3 burned 6 hours 41 minutes of wall clock and 424.30 CPU-hours to execute 800 unphysical SIMPLE "
        "iterations that terminated in an undamped plateau. In comparison, ONE full authorized transient production case at the shortest "
        "standard end time (31.00 s) requires only 4 hours 27 minutes of wall clock on the projection basis (or ~6 hours 41 minutes even with "
        "conservative conjugate overhead). Attempt 3 consumed 150.00% of the wall clock required to execute a complete, physically valid, "
        "standard-conforming transient production case."
    )
    add_p(
        "Downstream Usability of Attempt 3 Data: What of Attempt 3 is usable downstream? NOTHING OF THE FLOW SOLUTION IS USABLE. "
        "The flow field, velocity, pressure, and temperature fields are unphysical artifacts of an unconverged steady RANS loop that "
        "forced a dynamic puffing plume into an artificial steady constraint. They cannot serve as validated data, cannot be used for "
        "structural or thermal design, and cannot be used as restart fields for transient LES (interpolating an unphysical RANS field "
        "with smeared turbulent viscosity into LES introduces severe non-physical transients that corrupt early averaging windows). "
        "The ONLY usable artifacts from Attempt 3 are operational and geometric: (a) confirmation of domain decomposition balance across "
        "64 subdomains (3.2% scotch imbalance), and (b) validation of probe monitor syntax and spatial coordinates.",
        space_before=0.0, space_after=6.0
    )

    # ==========================================
    # SECTION 6
    # ==========================================
    doc.add_page_break()
    add_h1("6. Formal Reviewer & Stamp Block")
    add_p(
        "This technical disposition constitutes formal engineering review under the firm's QA program. Sign-off and "
        "statutory stamp boundary language are executed below in accordance with firm procedures."
    )

    # Stamp Table Box
    table_stamp = doc.add_table(rows=5, cols=2)
    table_stamp.alignment = WD_TABLE_ALIGNMENT.CENTER
    table_stamp.autofit = False

    stamp_widths = [Inches(3.25), Inches(3.25)]
    stamp_border = {'val': 'single', 'sz': 6, 'color': HEX_NAVY}

    for r in table_stamp.rows:
        for c_idx, cell in enumerate(r.cells):
            cell.width = stamp_widths[c_idx]
            set_cell_margins(cell, top=80, bottom=80, left=100, right=100)

    # Header row of stamp table
    cell_s00, cell_s01 = table_stamp.rows[0].cells[0], table_stamp.rows[0].cells[1]
    set_cell_background(cell_s00, HEX_NAVY)
    set_cell_background(cell_s01, HEX_NAVY)
    set_cell_borders(cell_s00, top=stamp_border, bottom=stamp_border, left=stamp_border, right=stamp_border)
    set_cell_borders(cell_s01, top=stamp_border, bottom=stamp_border, left=stamp_border, right=stamp_border)
    
    p = cell_s00.paragraphs[0]
    r = p.add_run("REVIEWING ENGINEER SIGN-OFF")
    r.font.name = "Segoe UI"
    r.font.size = Pt(9.0)
    r.bold = True
    r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    p = cell_s01.paragraphs[0]
    r = p.add_run("PROFESSIONAL ENGINEER STAMP BLOCK")
    r.font.name = "Segoe UI"
    r.font.size = Pt(9.0)
    r.bold = True
    r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    # Body row 1: Names
    cell_s10, cell_s11 = table_stamp.rows[1].cells[0], table_stamp.rows[1].cells[1]
    set_cell_background(cell_s10, "FFFFFF")
    set_cell_background(cell_s11, "FFFFFF")
    set_cell_borders(cell_s10, top=stamp_border, bottom=stamp_border, left=stamp_border, right=stamp_border)
    set_cell_borders(cell_s11, top=stamp_border, bottom=stamp_border, left=stamp_border, right=stamp_border)

    p = cell_s10.paragraphs[0]
    r = p.add_run("Reviewer: Marguerite Falk, PE\nRegistration: Arizona PE #42798\nRole: Technical Director & Reviewing Engineer\nOrganization: The CFD Mechanical Engineer, LLC")
    r.font.name = "Segoe UI"
    r.font.size = Pt(8.5)
    r.font.color.rgb = CHARCOAL

    p = cell_s11.paragraphs[0]
    r = p.add_run("Principal: Gordon Selby, PE\nRegistration: Arizona PE #48213\nRole: Owner & Principal Engineer\nOrganization: The CFD Mechanical Engineer, LLC")
    r.font.name = "Segoe UI"
    r.font.size = Pt(8.5)
    r.font.color.rgb = CHARCOAL

    # Body row 2: Signatures & Dates
    cell_s20, cell_s21 = table_stamp.rows[2].cells[0], table_stamp.rows[2].cells[1]
    set_cell_background(cell_s20, HEX_LIGHT_GREY)
    set_cell_background(cell_s21, HEX_LIGHT_GREY)
    set_cell_borders(cell_s20, top=stamp_border, bottom=stamp_border, left=stamp_border, right=stamp_border)
    set_cell_borders(cell_s21, top=stamp_border, bottom=stamp_border, left=stamp_border, right=stamp_border)

    p = cell_s20.paragraphs[0]
    r = p.add_run("Signed: /s/ Marguerite Falk, PE\nDate: 10/10/2025\nDisposition: REJECT STEADY ATTEMPT 4;\nAUTHORIZE TRANSIENT LES RUN")
    r.font.name = "Segoe UI"
    r.font.size = Pt(8.5)
    r.bold = True
    r.font.color.rgb = NAVY

    p = cell_s21.paragraphs[0]
    r = p.add_run("Professional Seal / Stamp:\n[ SEAL — Gordon Selby, PE — AZ #48213 ]\nConcurrence Date: 10/10/2025")
    r.font.name = "Segoe UI"
    r.font.size = Pt(8.5)
    r.bold = True
    r.font.color.rgb = NAVY

    # Body row 3: Stamp Boundary Language (Full Width Merge)
    cell_merge = table_stamp.rows[3].cells[0]
    cell_merge.merge(table_stamp.rows[3].cells[1])
    set_cell_background(cell_merge, HEX_CALLOUT_BG)
    set_cell_borders(cell_merge, top=stamp_border, bottom=stamp_border, left=stamp_border, right=stamp_border)
    p_sb = cell_merge.paragraphs[0]
    r_sb1 = p_sb.add_run("MANDATORY STAMP BOUNDARY LANGUAGE:\n")
    r_sb1.bold = True
    r_sb1.font.name = "Segoe UI"
    r_sb1.font.size = Pt(8.5)
    r_sb1.font.color.rgb = DARK_RED
    r_sb2 = p_sb.add_run(
        "\"CFD thermal analysis only. Fire-resistance rating certified separately by others.\"\n"
        "Fire-resistance rating certification is reserved to the fire-protection professional engineer of record for "
        "the project. Where the firm's CFD work supports a rating certification issued by a fire-protection PE, the firm's "
        "deliverable and the fire-protection PE's certification remain separately stamped and separately scoped. A CFD "
        "validation finding under this procedure is not a rating action; a rating action is not a CFD validation finding. "
        "Neither substitutes for the other, and neither shall be represented as the other in any client-facing communication."
    )
    r_sb2.italic = True
    r_sb2.font.name = "Segoe UI"
    r_sb2.font.size = Pt(8.0)
    r_sb2.font.color.rgb = CHARCOAL

    # Body row 4: Peer review checklist closure
    cell_cl = table_stamp.rows[4].cells[0]
    cell_cl.merge(table_stamp.rows[4].cells[1])
    set_cell_background(cell_cl, "FFFFFF")
    set_cell_borders(cell_cl, top=stamp_border, bottom=stamp_border, left=stamp_border, right=stamp_border)
    p_cl = cell_cl.paragraphs[0]
    r_cl = p_cl.add_run(
        "Peer-Review Checklist Action: Peer Review Checklist Item 2 (Regime selection) is CLOSED as mixed-convection transient LES. "
        "Item 3 (Solver package) is CLOSED as fireFoam LES. Items 4, 5, 6, 7, and 9 remain open pending receipt of production transient "
        "LES deliverables and final peer-review reconciliation."
    )
    r_cl.font.name = "Segoe UI"
    r_cl.font.size = Pt(8.0)
    r_cl.font.color.rgb = GREY

    output_path = "/filesystem/CFDME-2025-041_transient_solve_disposition_revA.docx"
    doc.save(output_path)
    print(f"Successfully generated full technical disposition at: {output_path}")

if __name__ == "__main__":
    generate_disposition_document()
