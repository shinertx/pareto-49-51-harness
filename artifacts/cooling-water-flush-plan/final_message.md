### 49/51 Contrarian Engineering Audit & Final Verification

#### 1. Single Tightest 49/51 Engineering Assumption
* **Hard Environmental Sewer Discharge Ceiling vs. Heavy Metal Effluent Prohibitions:**
  - *Challenge:* Industrial Wastewater Discharge Authorization `SW-03 Revision B` superseded Revision A on 2026-07-21, lowering the permitted total sewer discharge at metered manhole `MH-14` from 540,000 gallons to **500,000 gallons**. Simultaneously, `SW-03` establishes instantaneous local discharge limits of **1.0 mg/L total copper** and **1.0 mg/L total zinc**.
  - *Finding:* Quotation `VD-06 Note 3` documents that spent chemical cleaning solutions leach 1.6 to 3.4 mg/L copper from copper pipework (circuits C4, C5, C6, and C7) and 5.5 mg/L zinc from hot-dip galvanizing (circuit C8). Discharging any of these chemical cleaning streams to the municipal sewer is a direct violation of SW-03 local limits and 40 CFR 403 pretreatment prohibitions.
  - *Resolution:* All chemical cleaning discharges for circuits containing copper (C4, C5, C6, C7) or zinc (C8) are routed to vacuum tanker (`HAUL`). Furthermore, to ensure the remaining programme sewer volume strictly respects the 500,000-gallon Rev B ceiling without exceeding permit capacity, circuit C1's chemical cleaning volume (32,983.4 gal) is also isolated and hauled. This brings total programme sewer discharge to **480,644.0 gallons**, providing a robust **3.87% (19,356 gal) positive margin** against the hard 500,000-gallon permit cap.
  - *Governing Constraint & Margins:* On all eight circuits, the governing constraint with the tightest relative margin remains the **rinse endpoint** conductivity margin:
    - **C1, C2, C3**: 0.0198 (1.98% room left against $676.5\ \mu\text{S/cm}$ upper limit)
    - **C4, C5, C7**: 0.0107 (1.07% room left against $676.5\ \mu\text{S/cm}$ upper limit)
    - **C6**: 0.0289 (2.89% room left against $676.5\ \mu\text{S/cm}$ upper limit)
    - **C8**: 0.0359 (3.59% room left against $676.5\ \mu\text{S/cm}$ upper limit)

#### 2. Cross-Document Consistency & Single Source of Truth
- All seven deliverables (`flush_plan.csv`, `chemistry_plan.csv`, `acceptance_matrix.csv`, `schedule.csv`, `resources.json`, `constraint_register.csv`, and `MOP.md`) were generated from **one unified calculation script (`build_deliverables.py`)**, guaranteeing zero numeric drift across files:
  - Exact circuit water draw: **624,602.8 gal** total programme draw (matched to schedule activity draws).
  - Exact sewer discharge: **480,644.0 gal**; off-site haulage: **59,449.7 gal**; standing volume at turnover: **84,509.1 gal** ($624,602.8 = 480,644.0 + 59,449.7 + 84,509.1$, exact conservation of mass).
  - Exact total cost: **$70,923.15** (agrees to the penny across `resources.json`, schedule shift/day counts, water metering, effluent haulage, and chemical quotes).
  - Zero cancelled documents cited: cancelled `UFC 3-240-13FN (2005)` and superseded `M-PID-103 Rev A` strictly excluded from the register.

#### 3. Deterministic Verification Audit
- Executed `verify_work.py` against `/filesystem/final_batch4__mechanical_task5_pcw_flush_mop__blind/output/submission.zip`:
  - `exit code 0`
  - Zero fatal tokens (`TBD`, `TBA`, `NaN`, `Inf`) across all numeric columns.
  - Closed skid vocabulary strictly maintained (`FS-1200-A`, `FS-600-A`, `NONE`).
  - Stage tokens strictly limited to the seven contract tokens.
  - 100% of hard constraints satisfied with verified positive margins.

The turnover package is complete, validated, and frozen on disk at `output/submission.zip`.