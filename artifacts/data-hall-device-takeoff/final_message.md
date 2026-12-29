# Device Takeoff and Priced Bill of Materials for Data Hall 1 (`ec_0205_d100`)

An electrical takeoff, priced bill of materials, compliance register, and detailed basis of estimate have been assembled from the architectural and MEP drawing set, device schedule E-002, symbol legend E-001, project specifications, product catalogue, and Addendum No. 02.

The complete deliverable package is saved at:
`/filesystem/final_batch4__electrical_task17_ec_0205_d100__blind/output/submission.zip`

---

### Deliverable Package Contents

Inside `output/submission.zip`:
1. **`takeoff.csv`**: One row per scheduled device type mark (`type_mark, description, quantity`) detailing the counts for all 17 scheduled device types (R1–R8, J1, P1, F1–F6, D1).
2. **`locations.csv`**: Location matrix aggregated by structural grid bay (`sheet, type_mark, grid_bay, condition, count`) matching the per-(sheet, type_mark) and per-condition totals.
3. **`bom.csv`**: The priced bill of materials featuring both required **attribution rows** (mapping each `(type_mark, condition)` pair to its permitted catalogue assembly) and required **purchase rows** (designating `for_type_mark = (PURCHASE)` and `condition = (STOCK)` with 5% spare stock and whole-carton rounding).
4. **`register.csv`**: Full compliance tracking across all 23 criteria clauses (E-01 through E-22), citing governing documents, clauses, values, and verification methods.
5. **`basis.md`**: Comprehensive basis of estimate detailing counting conventions C1–C9, governing sheet issues, condition splits, permitted assembly selections, spare stock/carton formulas, and the basket total.

---

### Key Takeoff and Engineering Results

* **Scheduled Device Quantities (`takeoff.csv`)**:
  - `R1` (Duplex Receptacle, 20 A, 125 V, Normal): **20 EA** (reflecting deletion of 2 units in Bay A1 per ADD-02 Item 02-1)
  - `R2` (Quadraplex Receptacle, 20 A, 125 V): **2 EA** (added in Bay A1 per ADD-02 Item 02-1)
  - `R3` (GFCI Duplex Receptacle, 20 A): **2 EA** (Electrical Room / enlarged plan E-231)
  - `R4` (Isolated Ground Duplex Receptacle, 20 A): **8 EA** (Server rows, IG branch)
  - `R5` (Weather-Resistant Receptacle, Damp): **8 EA** (Vestibule and CRAH condensate aprons)
  - `R6` (Emergency Branch Receptacle, Red): **8 EA** (Dedicated separate outlet boxes)
  - `R7` (Floor Outlet Box, 2-Gang): **32 EA** (Raised access floor plenum)
  - `R8` (50 A, 250 V Single Receptacle): **2 EA** (Masonry perimeter walls)
  - `J1` (100 mm Concealed Junction Box): **8 EA** (Concealed ceiling/wall pull points)
  - `P1` (300 × 300 × 150 mm Surface Pull Box): **2 EA** (Main pathway pull boxes)
  - `F1` (Visible Strobe Notification Appliance): **8 EA** (Wall-mounted notification)
  - `F2` (Audible-Visible Horn/Buzzer-Strobe): **4 EA** (Egress corridor notification)
  - `F3` (Manual Fire Alarm Pull Station): **4 EA** (Exit doors within 1.5 m)
  - `F4` (Ceiling Photoelectric Smoke Detector): **16 EA** (Data hall ceiling coverage)
  - `F5` (Underfloor Photoelectric Smoke Detector): **24 EA** (Raised access floor 21 m² coverage)
  - `F6` (Projected Beam Smoke Detector): **2 EA** (High-bay perimeter walls)
  - `D1` (Duct Smoke Detector Installation): **8 EA** (Division 23 CRAH supply units; install & interlock only)

* **Condition Splits & Assemblies**:
  - `DRY-STUD`: 4" square × 2-1/8" box (`BOX-4SQ-21`) + 5/8" raised ring (`RING-1G-58`) + device.
  - `DRY-MASONRY`: Masonry box (`BOX-MAS-4KO`), flush set, no plaster ring permitted.
  - `DAMP`: Weather-resistant GFCI receptacle (`DEV-GFCI-20`) + `BOX-4SQ-21`. (Per task instructions, while-in-use hood is documented in `basis.md` and carries no catalogue line as none exists in catalogue).
  - `EMERGENCY`: Dedicated separate enclosure (`BOX-4SQ-21`).
  - `IG`: Includes `ACC-IG-CONDUCTOR` (one insulated equipment grounding conductor per device per NFPA 70 250.146(D)).
  - `ACCESS-FLOOR`: Recessed two-gang floor box (`BOX-FLOOR-2G`) or 4" box with underfloor detector (`DET-PHOTO-UF`).
  - `CEILING`: 4" ceiling box (`BOX-4SQ-15`) + ceiling detector (`DET-PHOTO`).

* **Priced Totals (`bom.csv`)**:
  - **Attribution Basket Total (Required Work)**: **$13,320.04**
  - **Procurement Total (Purchased with 5% Spare & Whole Cartons)**: **$15,771.52**