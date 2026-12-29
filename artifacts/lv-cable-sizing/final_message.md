### Executive Summary of Deliverables

As the Electrical Engineer of Record for Project P-4210 (Building 4210, Consolidated Support Facility, Naval Support Activity Whitmore Ridge), I have completed the comprehensive low-voltage wire sizing, raceway specification, duct-bank assignment, and installed-cost optimization. 

The complete package has been built, verified, and submitted to the designated archive path:
**`/filesystem/electrical__lv_cable_sizing__blind/output/submission.zip`** (Size: 33,612 bytes).

The archive contains the required five top-level deliverables:
1. `wire_schedule.csv` — The contract wire schedule covering all 32 circuits from the connected load schedule with exact required headers.
2. `E-621_wire_schedule.dxf` — The issued-for-construction contract drawing sheet E-621 with complete title block, abbreviation legend, and text entity schedule.
3. `calc_book.xlsx` — The calculation basis workbook with sheets `front_sheet`, `duct_assignment`, and `cost_ledger`.
4. `design_basis.md` — The engineering narrative opening with the required structured JSON parameter block followed by detailed technical prose.
5. `constraint_register.xlsx` — The code-compliance traceability matrix cataloging 69 verified federal, installation, and code requirements across governing documents.

---

### Key Engineering Decisions & Results

#### 1. Codes of Record & Hierarchy of Precedence
- **Codes of Record:** Prepared against NFPA 70 (NEC) 2023 Edition and International Building Code (IBC) 2024 Edition, adopted via UFC 1-200-01 (Change 4, 17 December 2024), UFC 3-501-01 (27 November 2024), UFC 3-520-01 (16 January 2025), and NSA-WR EDS-26 Rev 4 (12 June 2026).
- **Precedence:** The most restrictive requirement governs across all documents (EDS-26 Section 1.1 and Sheet G-001). Superseded documents (EDS-26 Rev 2 and E-601 Rev A) were formally identified and rejected.

#### 2. Environmental & Soil Parameters (from Certified Site Data)
- **Outdoor Design Dry-Bulb:** **42 °C** (highest daily normal maximum of 106.8 °F = 41.56 °C rounded up per EDS-26 5.4 from NOAA Station USW00003145).
- **Roof Cable Tray Ambient:** **46 °C** (outdoor dry-bulb + 4 K boundary film allowance per EDS-26 5.4 and Memo M-501-C).
- **Earth Ambient Temperature:** **27.4 °C** (annual mean of daily average normals 76.00 °F = 24.45 °C + 3 K per EDS-26 5.3.2).
- **Thermal Backfill Resistivity:** **0.60 K·m/W** (specified sand-cement slurry per GEO-4210-T 2.2, which completely encases DB-1 and DB-2; native soil dryout resistivity of 0.95 K·m/W was evaluated and rejected). Concrete encasement resistivity: **0.55 K·m/W**.
- **Solar Irradiance on Roof Tray:** **1030 W/m²** with absorptivity $\alpha_s = 0.60$ and film coefficient $h = 14.0\text{ W/(m}^2\cdot\text{K)}$ producing a solar temperature rise $\Delta T_s = 14.05\text{ K}$.

#### 3. Service Entrance & Duct-Bank Thermal Modeling
- **Service Entrance (SE-1):** Sized for continuous operation at not less than the 2000 A main bus ampacity of MSB-1 (UFC 3-501-01 3-2.3.3 and EDS-26 2.2). Provided with 6 parallel sets of 500 kcmil CU (corrected ampacity 372.0 A/set = 2232 A total capacity).
- **Duct Bank DB-1 Assignment:** 12 ducts total (5-inch EPC-40); D11 (owner reserve) and D12 (existing site lighting) are preserved empty. SE-1 is assigned to peripheral ducts **D1, D2, D3, D4, D7, and D8**, while ATS-1 feeder F-10 (2 sets of 500 kcmil CU) occupies **D9 and D10**. Under full Neher-McGrath mutual heating analysis ($LF = 1.0$), the maximum mutual heating rise is held to **26.68 K** (governing duct D7).
- **Duct Bank DB-2 Assignment:** 4 ducts total (4-inch EPC-40); E4 is reserved for communications. Feeder F-05 (2 sets of 500 kcmil CU) is assigned to **E1 and E2** with a mutual heating rise of only **1.15 K**.

#### 4. Voltage-Drop Budget Allocation & Topology
- **Starting Point:** Primary/secondary boundary at utility pad-mount transformer T-1 secondary lugs (nominal 480Y/277 V).
- **Continuous Transformation:** Per UFC 3-501-01 3-2.7.4.5.3, percentage drops carry through transformer K-13 without resetting.
- **Compliance Across All 32 Circuits:**
  - Service Entrance SE-1: **1.04%** (5.01 V).
  - Feeders: All held strictly $\le 3.0\%$ (F-01: 1.12%, F-02: 0.32%, F-05: 1.78%, F-06: 0.14%, F-07: 0.83%).
  - Branch Circuits: All held strictly $\le 3.0\%$ individual drop and $\le 5.0\%$ cumulative drop from T-1 (maximum cumulative drop across the entire installation is 4.79% on circuit B-18).
  - Fire Pump (F-03): Sized with 2/0 AWG CU to satisfy NFPA 70 Article 695 and EDS-26 4.6.3 (running voltage drop = 0.20% $\le 5\%$; locked-rotor drop = 1.13% $\le 15\%$).

#### 5. Project Standardization & Equipment Grounding
- **Size Standardization (EDS-26 3.4.2):** Sizing standardized on exactly **four** distinct phase-conductor sizes larger than #1 AWG across the entire project: **2/0 AWG, 250 kcmil, 4/0 AWG, and 500 kcmil** (mandatory limit is $\le 5$).
- **Equipment Grounding Conductors (EGC):** Sized per NFPA 70 Table 250.122 based on circuit OCPD ratings, and increased proportionally in circular-mil area for every circuit upsized for voltage drop per NEC 250.122(B) and UFC 3-501-01 3-2.7.
- **Roof Tray CT-R1 Loading:** The sum of cable outside diameters is 6.224 inches, consuming only 38.4% of the 16.2-inch allowable width (90% of 18 inches), satisfying EDS-26 6.3.2.

#### 6. Cost Ledger Summary
- **Conductor Package (Material & Labor):** $128,442.22
- **Compression Terminations (Material & Labor):** $10,248.40
- **Interior Rigid Steel Conduit (Material & Labor):** $50,524.00
- **Total Installed Cost:** **$189,214.61** (Material: $137,027.29; Labor: $52,187.32). Total installed conductor length is 35,736 ft. Numbers are reconciled across the CSV, calculation front sheet, cost ledger, and design narrative.