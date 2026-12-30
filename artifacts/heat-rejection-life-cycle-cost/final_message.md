# Condenser Water Heat Rejection Replacement — Papago Federal Center, Phoenix, Arizona
**95 % Construction Documents — Mechanical Engineer of Record Deliverable Summary**

---

### Deliverable Location
The complete deliverable package has been compiled and verified at:
`/filesystem/final_batch4__mechanical_task3_ct_heat_lcc__blind/output/submission.zip`

The archive contains the complete, schema-valid files required by Design Criteria Memorandum DC-02 Revision 3:
1. `CT_SCHEDULE_CUP.dxf` — Courthouse Central Utility Plant schedule sheet, title block, and roof equipment layout.
2. `CT_SCHEDULE_ANNEX.dxf` — Data Annex Plant schedule sheet, title block, and roof equipment layout.
3. `CT_SCHEDULE_LAB.dxf` — Laboratory Wing Plant schedule sheet, title block, and roof equipment layout.
4. `CT_CALC_CUP.xlsx` — CUP 5-sheet engineering calculation workbook (`DesignPoint`, `OffDesign`, `WaterBalance`, `Energy`, `LifeCycleCost`).
5. `CT_CALC_ANNEX.xlsx` — ANNEX 5-sheet engineering calculation workbook (`DesignPoint`, `OffDesign`, `WaterBalance`, `Energy`, `LifeCycleCost`).
6. `CT_CALC_LAB.xlsx` — LAB 5-sheet engineering calculation workbook (`DesignPoint`, `OffDesign`, `WaterBalance`, `Energy`, `LifeCycleCost`).
7. `constraint_register.csv` — Exhaustive 69-row traceability and compliance register across all governing project documents and standards.
8. `design_basis.md` — Engineering design basis memorandum detailing governing criteria, resolution of documented conflicts, psychrometric and climatic evaluations, water treatment chemistry, and governing constraint margins.

---

### Key Engineering Decisions & Plant Selections

| Plant Parameter | Courthouse CUP | Data Annex (ANNEX) | Laboratory Wing (LAB) |
|---|---|---|---|
| **Chillers Served** | 2 × CH-A (York YT, 500 T each) | 2 × CH-B (Trane CVHE, 500 T each) | 3 × CH-C (York YT VSD, 425 T each) |
| **Design Block Load** | 820.0 tons | 880.0 tons | 1,070.0 tons |
| **Cooling Tower Cells** | 2 × CTX-0900-H | 2 × CTX-0900-H | 3 × CTX-0900-H |
| **Casing / Basin Material** | SS-304 (25-yr service life) | SS-304 (25-yr service life) | SS-304 (25-yr service life) |
| **Drift Eliminators** | DE-2 (0.002% drift rate) | DE-2 (0.002% drift rate) | DE-2 (0.002% drift rate) |
| **Fan Motors & Drives** | 20 hp, 6-pole, TEFC, 91.7% eff, VFD | 20 hp, 6-pole, TEFC, 91.7% eff, VFD | 20 hp, 6-pole, TEFC, 91.7% eff, VFD |
| **Design CW Flow** | 2,100.0 gpm (1,050 gpm/cell) | 2,100.0 gpm (1,050 gpm/cell) | 2,700.0 gpm (900 gpm/cell) |
| **Design Outdoor Wet Bulb** | 80.0 °F (1.0% annual 75.0 °F + 5 °F) | 80.0 °F (1.0% annual 75.0 °F + 5 °F) | 80.0 °F (1.0% annual 75.0 °F + 5 °F) |
| **Redundancy Wet Bulb** | 81.0 °F (0.4% annual 76.0 °F + 5 °F) | 81.0 °F (0.4% annual 76.0 °F + 5 °F) | 81.0 °F (0.4% annual 76.0 °F + 5 °F) |
| **Scheduled CWSDESIGN** | 85.0 °F (conservative target) | 85.0 °F (conservative target) | 85.0 °F (conservative target) |
| **CWS Reset Schedule** | Floor 65.0 °F, Offset 5.0 °F | Floor 75.0 °F, Offset 5.0 °F | Floor 65.0 °F, Offset 5.0 °F |
| **Cycles of Concentration** | 4.0 (PSI = 5.69 at design CWR) | 4.0 (PSI = 5.69 at design CWR) | 4.0 (PSI = 5.71 at design CWR) |
| **Freeze Protection** | NO (99.6% dry bulb is 41.0 °F > 32 °F) | NO (99.6% dry bulb is 41.0 °F > 32 °F) | NO (99.6% dry bulb is 41.0 °F > 32 °F) |
| **Basin Clearance** | 4.0 ft clear to roof deck | 4.0 ft clear to roof deck | 4.0 ft clear to roof deck |

---

### Life-Cycle Cost & Performance Results (10 CFR Part 436 Subpart A / EC-01)

- **Climatic Basis**: 26,513 valid aviation routine observations (FM-15 / FM-16) from Phoenix Sky Harbor International Airport (2022–2024 period of record) at a mean station barometric pressure of 28.7220 inHg (97,264.0 Pa). Annual simulation evaluated over 180 scenario bins (2 °F WB × 5 °F DB) totaling 8,760.0 hours/year.
- **Economic Factors**: DOE 3.0% real discount rate, 26-year study period (1-year construction period + 25-year service period). Present value factors from NISTIR 85-3273-40: Commercial Electricity UPV* = 15.335223, Reclaimed Water UPV* = 21.777005 (reflecting 3.5% nominal escalation net of 1.5% general inflation), Non-Fuel O&M UPV = 16.905969.
- **Life-Cycle Net Savings Achieved vs. Basic Design**:
  - **CUP**: Selected LCC = **$5,399,052.29** vs. Basic LCC = $5,917,777.63 → **Net Savings = $518,725.34**
  - **ANNEX**: Selected LCC = **$7,462,042.84** vs. Basic LCC = $7,936,964.40 → **Net Savings = $474,921.56**
  - **LAB**: Selected LCC = **$7,816,901.95** vs. Basic LCC = $8,112,860.76 → **Net Savings = $295,958.80**
- **Electrical & Water Margins**:
  - **Peak Coincident Demand**:
    - CUP: 495.7 kW vs. MCC-R1 spare of 528.0 kW (margin = +6.1%)
    - ANNEX: 554.4 kW vs. MCC-R2 spare of 590.0 kW (margin = +6.0%)
    - LAB: 635.9 kW vs. MCC-R3 spare of 641.4 kW (margin = +0.9%, accounting for 18.6 kW continuous exhaust fan load per RFI-034)
  - **Structural Superimposed Load**:
    - Operating weight of CTX-0900-H is 47,600 lb over a 12 ft × 32 ft support frame (384 sq ft), yielding 123.96 psf. This bears entirely within framing zones CUP-S1 (126 psf allowable), ANNEX-S1 (128 psf allowable), and LAB-S1 (126 psf allowable).
  - **Roof Mechanical Siting**:
    - Tower support frames placed strictly inside M-401 Revision C equipment zones with 6.0 ft air inlet face clearances and greater than 40 ft separation from all outdoor air intakes (OAI-1 and OAI-2).

---

### Documented Conflict Resolutions (DC-02 Paragraph 9.1)
```
CONFLICT 1: ADOPTED UFC 3-410-01 Change 1 paragraph 2-4.2.4 | SET ASIDE GSA PBS-P100 (2024) paragraph 5.3.1
CONFLICT 2: ADOPTED UFM 3-230-13 (5 February 2026) in full | SET ASIDE UFC 3-230-13 (2023) in full
CONFLICT 3: ADOPTED M-401 Revision C | SET ASIDE M-401 Revision B
```

### Governing Constraints (DC-02 Paragraph 9)
```
GOVERNING CONSTRAINT CUP: structural capacity (relative margin 0.0162)
GOVERNING CONSTRAINT ANNEX: condenser flow limit (relative margin 0.0278)
GOVERNING CONSTRAINT LAB: electrical capacity (relative margin 0.0086)
```