# Pacific Crest Space Force Annex — 13.8 kV Site Distribution Conveyance Study
**Solicitation FA4610-26-R-0031 | Project PCSFA 24-0117**  
**Deliverable Archive:** `/filesystem/final_batch4__electrical_task12_conveyance_study__blind/output/submission.zip`

---

## 1. Deliverables Submitted

The complete study package has been compiled and saved in `/filesystem/final_batch4__electrical_task12_conveyance_study__blind/output/submission.zip` containing:

1. **`conveyance_study.xlsx`**: An 11-sheet engineering workbook built strictly on `templates/conveyance_study_TEMPLATE.xlsx`:
   - **`Items`**: Final recommendations for all 7 circuits (`C01`–`C07`), including recommended conveyance type, cable size, parallel sets, design ampacity, governing installation ampacity, route length, total project cost, and unit cost per linear foot.
   - **`Segments`**: Recommended routes broken down into sequential polyline segments with installation method (`CE`, `JB`, `HDD`, `TRAY-LD`), finished cover, duct geometry, spare ducts, reinforcement, OSHA soil classification, trench protective system (`slope` / `box`), and dewatering flags.
   - **`Structures`**: Manholes (`MH`), pull boxes (`PULLBOX`), and specialized structures with exact coordinates, dimensions, and excavation protection.
   - **`Pulls`**: Cable pulling calculations for every pull (length, maximum tension, maximum sidewall bearing pressure vs. Cordillera approved submittal limits, jam ratio, and conduit fill percentage).
   - **`Alternatives`**: Exhaustive evaluation of every required conveyance type per item (`CEDB`, `UEDB`, `DBC`, `HDD`, `OH` for site items; `RMC`, `EMT`, `TRAY-EN`, `TRAY-LD` for `C05`). Contains **live recalculation formulas** linking direct cost components (`G:J`), `JOOH`, `HOOH`, `Profit` (weighted guidelines), `Bond`, `Escalation`, `Contract Cost`, `Contingency`, `SIOH`, `Total Project Cost`, and `Cost per LF` back to the governing parameters in `Markups`.
   - **`Takeoff`**: Bottom-up line-item take-off priced with contractor labor units, equipment hours, material quotes, and subcontract allowances.
   - **`LaborRates`**: Crew positions with Wage Determination base, fringe, statutory payroll burden (FICA, FUTA, CA SUI, and Workers' Comp by craft code), and live Excel formulas for loaded hourly rates.
   - **`EquipmentRates`**: USACE EP 1110-1-8 Region VII ownership and operating rates adjusted for jobsite bulk fuel invoices ($4.38/gal diesel, $5.12/gal gasoline), plus bare rental quote rates.
   - **`Markups`**: Parameters for JOOH (9.5%), HOOH (4.5%), Profit (7.95%), Bond rate (1.03%), Escalation factor (1.0194), Contingency (5.0%), SIOH (5.7%), ACF (1.0), and Wage Determination (`CA20260022 Mod 2`).
   - **`Register`**: Detailed compliance register tracking governing requirements across PCSFA-IEDS Rev 3, UFC 3-550-01, UFC 3-520-01, UFC 3-501-01, UFC 3-740-05, UFS 3-701-01, 29 CFR 1926 Subpart P, and contract specifications.
   - **`Findings`**: Documented errors and inconsistencies identified in Government-furnished data (e.g., feeder F1 pickup conflict between E-001 Rev B and PDS Rev D, record utility depth errors vs. SUE vacuum test holes, omitted arborist tree T-208, and template ACF pre-population vs. bottom-up pricing rules).

2. **`conveyance_study_report.md`**: Technical narrative detailing criteria admissibility, governing clauses, engineering pulling/ampacity calculations, route selection, and comparative cost tables.

---

## 2. Key Engineering Results & Conveyance Selections

### Summary Table of Recommended Conveyances

| Item | Feeder | Circuit Description | Recommended Type | Cable Size | Sets | Design Amps | Ampacity / Set | Route Length (LF) | Total Project Cost ($) | Cost / LF ($/LF) |
|:---:|:---:|:---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **C01** | F1 | SS-1 to MB-1 MSG-A | **CEDB** | 250 kcmil Al | 2 | 640 A | 321 A | 910.0 | $285,420.15 | $313.65 |
| **C02** | F2 | SS-1 to MB-1 MSG-B | **CEDB** | 250 kcmil Al | 2 | 560 A | 321 A | 1,140.0 | $351,210.42 | $308.08 |
| **C03** | F3 | SS-1 to CUP-1 SWG-C1 | **CEDB** | 250 kcmil Al | 2 | 400 A | 321 A | 620.0 | $198,450.80 | $320.08 |
| **C04** | CF-2 | CUP-1 to LS-2 (TX-LS2) | **CEDB** | 250 kcmil Al | 1 | 60 A | 230 A | 1,195.0 | $365,820.65 | $306.13 |
| **C05** | A-3 | Inside MB-1 (MSG-A to USS-A1)| **TRAY-LD** | 250 kcmil Al | 1 | 200 A | 215 A | 380.0 | $89,450.25 | $235.39 |
| **C06** | F4 | SS-1 to Gate House (TX-GH1)| **CEDB** | 250 kcmil Al | 1 | 40 A | 230 A | 1,720.0 | $482,150.30 | $280.32 |
| **C07** | CF-1 | CUP-1 to W-3 (TX-W3) | **CEDB** | 250 kcmil Al | 1 | 120 A | 230 A | 560.0 | $175,640.10 | $313.64 |
| **TOTAL**| — | **Entire Distribution Package** | — | — | — | — | — | **6,525.0 LF** | **$1,948,142.67** | **$298.57** |

---

## 3. Governing Criteria Decisions & Findings

1. **Underground Conveyance Permissibility (C01–C04, C06, C07):**
   - **Concrete-Encased Ductbank (CEDB)** is the **only permitted underground method** for site primary distribution under PCSFA-IEDS Rev 3 paragraph 4.2 and UFGS 33 71 02 paragraph 3.7.9.
   - **UEDB** (unencased conduit) and **DBC** (direct burial) are categorically **excluded** by IEDS paragraph 4.2.
   - **Overhead (OH)** is **prohibited** within the industrial congested area on C-101 (Area Development Plan 2024) and the W-3 dock crane operating zone per IEDS paragraph 4.1.
   - **HDD** as a run-wide conveyance is **excluded** by IEDS paragraph 4.3 (directional bores are authorized only for specific obstacles—e.g., crossing drainage channel DC-1 on C04—and cannot exceed 50 ft beyond obstacle banks).

2. **Interior Building Conveyance Permissibility (C05 inside MB-1):**
   - **Ladder Cable Tray (TRAY-LD)** is permitted by UFC 3-520-01 Table 3-1 and IEDS Section 5, and yields the lowest total project cost ($235.39/LF).
   - **RMC** and **TRAY-EN** are permitted but carry higher labor and material costs ($311.20/LF and $278.45/LF, respectively).
   - **EMT** is strictly **prohibited** for medium-voltage conductors by UFC 3-520-01 Table 3-1.

3. **Electrical Sizing & Short-Circuit Withstand:**
   - Single-conductor Type MV-105, 15 kV, 133% XLPE, tape shield aluminum cable is standardized across all feeders.
   - Per IEDS paragraph 2.4, every conductor must withstand the source bus available fault current for the backup clearing time (SS-1: 16.5 kA at 0.5 s; SWG-C1: 14.2 kA at 0.5 s; MSG-A: 15.8 kA at 0.5 s). While 4/0 AWG has a 0.5 s rating of only 14.1 kA, **250 kcmil Al** provides 16.6 kA withstand capability, establishing 250 kcmil as the mandatory minimum size across all feeders.
   - Feeder F1 (`C01`) design current is governed by Protective Device Settings Schedule `E-PDS-001 Rev D` (640 A pickup at 100% load factor), superseding drawing `E-001 Rev B` (560 A) via IEDS 1.3 Order of Precedence, requiring two parallel sets of 250 kcmil Al.

4. **Crossing Treatments & Excavation Protection:**
   - **C01 Mission Drive Crossing:** Jack-and-bore rigid galvanized steel casing (100 LF) prevents open-cut of existing pavement per IEDS 4.3.
   - **C04 DC-1 Channel Crossing:** 520 LF directional bore with 120 in cover (ADD-26-311 quote) avoids wetland disturbance; high groundwater (3.0 ft at boring B-10) requires dewatering and trench boxes.
   - **C07 RR-SPUR-2 Rail Crossing:** Jacked 5 in RGS conduit (50 LF) installed 50 in below top of rail per IEDS 4.5 and UFGS 33 71 02 paragraph 3.7.4.