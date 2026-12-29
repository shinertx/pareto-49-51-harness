# DC-2 Helena Data Centre — Building A: Roof Deck Design

The complete design and documentation package for the roof deck of Building A of the DC-2 Helena Data Centre has been generated and validated. All required deliverables are packaged in `/filesystem/final_batch4__structural_task7_roof_deck_design__blind/output/submission.zip`.

---

### Deliverables Package (`output/submission.zip`)

The submission archive contains the four required files at its root:

1. **`deck_design.xlsx`**: The complete design workbook containing all required sheets:
   - `Zones`: 9 non-overlapping axis-aligned rectangles on the 6 ft grid module covering all 42,192 sq ft of active roof deck, avoiding framed openings RO-1, RO-2, and RO-3. A single high-performance zone (`Z1`) is specified: 18 gage B-36 deck, `36/9` support fastener pattern (HX-12 screws), `SCREW-10` sidelap screws, and 4 sidelap connectors per span.
   - `DesignBasis`: All 17 mandatory project parameters:
     - $P_G = 63.0\text{ psf}$ (site-specific study `SNOW-2026-014` Rev 0)
     - $C_e = 0.90$, $C_t = 1.00$, $I_s = 1.10$, $p_f = 43.66\text{ psf}$
     - $\gamma = 22.19\text{ pcf}$, $L_r = 20.0\text{ psf}$ (unreduced, UFC 3-301-01 Table E-1 / Criteria Clause 4.2)
     - $q_h = 29.93\text{ psf}$, $a = 12.8\text{ ft}$
     - $S_{DS} = 0.44$, $I_e = 1.25$, $R = 3.25$
     - $W_{\text{SEISMIC}} = 26.73\text{ psf}$ ($18.0\text{ psf dead} + 0.20 \times 43.66\text{ psf snow}$)
     - $F_{px} = 195.38\text{ kips}$
     - $WIND_X = 118.0\text{ kips}$, $WIND_Y = 152.0\text{ kips}$
     - `DIAPHRAGM_CLASS` = `SEMI-RIGID`
   - `Drifts`: Governing drift surcharges and extents evaluated per EOR-DC-RD-01 Clause 5.4:
     - `MEP-PH-1` Face `W`: peak surcharge = $104.28\text{ psf}$, band $x = 60.0\text{ ft}$ to $41.20\text{ ft}$
     - `SCR-N` Face `S`: peak surcharge = $89.48\text{ psf}$, band $y = 164.0\text{ ft}$ to $147.85\text{ ft}$
     - `PARAPET` Face `N`: peak surcharge = $34.01\text{ psf}$, band $y = 180.0\text{ ft}$ to $167.74\text{ ft}$
     - `RTU-1` Face `E`: peak surcharge = $98.17\text{ psf}$, band $x = 36.0\text{ ft}$ to $53.70\text{ ft}$
   - `CalcSummary`: Max demands and capacities across all scenarios for Zone `Z1`:
     - Governing scenario: `S02` (gravity with MEP enclosure drifts; $D/C = 0.909$)
     - Shear demand = $829.6\text{ plf}$ vs capacity = $1039.5\text{ plf}$
     - Gravity demand = $160.9\text{ psf}$ vs capacity = $177.0\text{ psf}$
     - Uplift demand = $101.2\text{ psf}$ vs capacity = $126.1\text{ psf}$
   - `Diaphragm`: Results for lateral scenarios S05, S06, S07, S08, and S10:
     - Max in-plane deflection $= 1.580\text{ in} \le 1.60\text{ in}$
     - Max chord force $= 28.2\text{ kips} \le 38.0\text{ kips}$ splice capacity
     - Max collector force $= 56.2\text{ kips} \le 58.0\text{ kips}$ splice capacity (Scenario S10 with $\Omega_0 = 2.0$)
     - Classification = `SEMI-RIGID`
   - `BOM`:
     - `deck area 18 gage`: $42,192\text{ sf}$
     - `support fasteners`: $21,096\text{ ea}$
     - `sidelap connectors`: $9,376\text{ ea}$

2. **`roof_deck_plan.dxf`**: Roof framing plan in project feet with:
   - Closed `LWPOLYLINE` zone boundaries on layer `S-DECK-ZONE`
   - Text label `Z1` on layer `S-DECK-TEXT`
   - Complete steel framing (joists, girders, braced frames, edge members, and columns) on layer `S-FRAMING`
   - Framed openings RO-1, RO-2, and RO-3 with cross lines and labels on layer `S-OPENING`

3. **`constraint_register.xlsx`**: Sheet `Register` containing 110 verified rows citing governing revisions (`EOR-DC-RD-01 Rev 2`, `LAT-2026-003 Rev 1`, `SNOW-2026-014 Rev 0`, `OBD-DC2-A Rev A`, `NORDECK B-36 Catalogue 2026`, `Cost Plan CP-RD-2026`, and Transmittal `T-118`). Zero citations of superseded documents.

4. **`design_basis.md`**: Engineering narrative explaining document governance and Rev C model precedence, snow drift analyses, seismic weight formulation including snow contribution, semi-rigid diaphragm finite element modelling, and constructability/cost optimization.

---

### Key Engineering Results

- **Hierarchy of Record**: `DC2-A-STR` Rev C coordinates with `A-201` Rev C, locating equipment screen wall SCR-N at $y = 164.0\text{ ft}$; Rev B is superseded. 16 gage deck is excluded due to its 14-week lead time exceeding the 9-week release-to-site threshold.
- **Structural Reserve**: The 18 gage deck with `36/9` support pattern and `SCREW-10` sidelap connectors ($n_s = 4$) satisfies all governing requirements with clear margins:
  - Snow drift gravity capacity: $177.0\text{ psf}$ capacity vs $160.9\text{ psf}$ peak demand ($10\%$ margin)
  - Diaphragm shear strength: $1039.5\text{ plf}$ capacity vs $829.6\text{ plf}$ peak demand ($20\%$ margin)
  - Corner C&C net uplift: $126.1\text{ psf}$ capacity vs $101.2\text{ psf}$ Zone 3 demand ($20\%$ margin)
  - Boundary and opening rules: exceeds minimum `36/7` and $n_s = 3$ everywhere
  - Splice limits: chord tension $28.2\text{ kips} \le 38.0\text{ kips}$; amplified collector tension $56.2\text{ kips} \le 58.0\text{ kips}$
- **Cost Optimization**: Total installed cost is $\$235,190.64$. Sparing multi-gage and multi-pattern proliferation eliminated $\$12,000+$ in setup penalties while maximizing erector productivity and eliminating misplacement risks on site.