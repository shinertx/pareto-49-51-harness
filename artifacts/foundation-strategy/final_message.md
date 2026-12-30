### Cattail Run Data Campus — Phase 1 Foundation Strategy Summary

As the Structural Engineer of Record for Phase 1 of the Cattail Run Data Campus in Loudoun County, Virginia, I have completed the comprehensive geotechnical, structural, concrete durability, and cost optimization analyses for all thirty-six foundation units across the six building pads (`CR-P1` through `CR-P6`).

The final submission package has been verified and delivered to:
`/filesystem/dc_structural__foundation_strategy__blind/output/submission.zip`

The archive contains exactly the six requested files at the root:
1. `foundation_geometry.json` — Complete BIM foundation geometry parameter file conforming to the owner's Rev. 2 BIM parameter standard, specifying all geometric, structural, geotechnical, and ground-improvement parameters for all 36 foundation units across all 6 pads.
2. `ground_improvement_plan.json` — Rammed aggregate pier programme detailing stress concentration ratio, pier diameter, rig mobilisations, rig-to-pad assignments, verification testing counts, pad stiffness moduli, treatment depths, and total pier linear feet.
3. `foundation_schedule.xlsx` — 36-row foundation schedule populated on the owner's template, fully coordinated with the BIM parameter file.
4. `foundation_feasibility_matrix.md` — In-depth technical feasibility and cost optimization matrix for all pads and foundations, comparing shallow spread footings versus aggregate-pier-improved footings, detailing governing constraints, and recording shear-wall sliding, overturning, and uplift stability checks.
5. `constraint_register.xlsx` — 69-row traceability register cataloging governing clauses, requirements, values, units, kinds, and resolutions from active governing documents, and setting aside cancelled/superseded predecessor volumes.
6. `design_basis.md` — Formal engineering design basis narrative opening with the required schema-valid fenced JSON block, establishing frost depths, concrete durability classes, geotechnical analysis procedures, safety factors, and campus mobilisation strategy.

---

### Key Technical Results and Findings

1. **Frost Protection & Bearing Elevation**:
   - Station of record: NOAA NCEI cooperative station USC00444909 (LINCOLN, VA).
   - Reading from the governing 1981–2010 normals dataset per Loudoun County AHJ Amendment 3 and RFI-007, the 100-year Air-Freezing Index is **416 degree F-days** (below the 500 F-day threshold). The superseded 1951–1980 normals product (556 F-days) was set aside.
   - Required bearing depth: **30 inches (2.50 ft)** below finished grade uniformly across all six building pads, avoiding unnecessary excavation and construction dewatering (GWT ranges from 8.0 to 21.0 ft; dewatering days = 0).

2. **Concrete Durability & Plant Strength Optimization**:
   - Soluble sulfate testing of Stratum I soils (ASTM C1580 / D4972) established:
     - `CR-P3` (0.07% SO4) & `CR-P5` (0.05% SO4): Negligible exposure -> **Class S0**.
     - `CR-P1` (0.14% SO4) & `CR-P4` (0.11% SO4): Moderate exposure per EM 1110-2-2000 Table 2-2 -> **Class S1** (min $f'_c = 4,000\text{ psi}$, max $w/cm = 0.50$).
     - `CR-P2` (0.23% SO4) & `CR-P6` (0.26% SO4): Severe exposure per EM 1110-2-2000 Table 2-2 -> **Class S2** (min $f'_c = 4,500\text{ psi}$, max $w/cm = 0.45$).
   - Exterior loading apron de-icing salt exposure at Logistics & Spares Warehouse (`CR-P5`) governs freezing-and-thawing exposure **Class F3** (min $f'_c = 5,000\text{ psi}$, max $w/cm = 0.40$).
   - Minimum specified concrete compressive strengths assigned from the bid schedule:
     - `CR-P1`, `CR-P3`, `CR-P4`: $f'_c = 4,000\text{ psi}$ ($w/cm \le 0.50$).
     - `CR-P2`, `CR-P6`: $f'_c = 4,500\text{ psi}$ ($w/cm \le 0.45$).
     - `CR-P5`: $f'_c = 5,000\text{ psi}$ ($w/cm \le 0.40$).

3. **Geotechnical Bearing Capacity & Settlement Analysis**:
   - Presumptive building code bearing values (and the 3,000 psf preliminary screening value) were strictly prohibited per AHJ Amendment 4 and UFC 3-220-01 paragraph 2-4.5.2.
   - Bearing capacity was evaluated using the general bearing-capacity equation of EM 1110-1-1905 comparing Meyerhof, Hansen, and Vesic models, with groundwater table reduction factors applied. The least of the three methods (governed by Hansen's $N_\gamma$) was adopted.
   - Governing factors of safety on bearing (UFC 3-220-01 Table 2-3):
     - Light Industrial, Public (`CR-P1`, `CR-P2`, `CR-P3`, `CR-P6`): **$FS = 3.5$**.
     - Apartments, Office (`CR-P4`): **$FS = 3.0$**.
     - Warehouse (`CR-P5`): **$FS = 2.5$**.
   - Settlement was computed by Layered Elastic Compression (RFI-019 and FHWA GEC 13 Eq. 5-14) using 0.25-ft discretization and 2V:1H Boussinesq stress distribution. Total post-construction settlements satisfy the 1.00-inch limit (0.62 to 1.00 in across all units), and differential settlement satisfies the $1/500$ ($0.0020\text{ rad}$) angular distortion limit (maximum computed distortion is $1/683$).

4. **Continuous Shear-Wall Stability (Footing W1)**:
   - Sliding stability ($0.6D + W$): Resisted by base friction ($\delta = \frac{2}{3}\phi' = 17.33^\circ$) plus $\le 50\%$ passive earth resistance on the vertical face (EM 1110-2-2502); sliding $FS \ge 1.70$ (exceeding the 1.50 requirement).
   - Overturning / resultant eccentricity ($D + L + W$): Resultant eccentricity $e \le L/6$, strictly within the middle third.
   - Net wind uplift ($0.6D + W$ / `UPLIFT_W`): Resisted by $0.6(W_{\text{conc}} + W_{\text{soil}} + P_{\text{dead}})$; uplift $FS > 2.5$ (exceeding the 1.50 requirement).

5. **Campus Foundation Strategy & Ground-Improvement Programme**:
   - **Improved Pads (`IMPROVED_SPREAD`)**: `CR-P1`, `CR-P2`, and `CR-P6`.
     - Soft Stratum I residual soils ($E_s = 85\text{ to }110\text{ ksf}$) and deep soil contacts make shallow spread footings alone cost-prohibitive ($>\$209\text{k}$ to $\$318\text{k}$ direct cost per pad).
     - Rammed aggregate piers ($30\text{ in}$ diameter, stress concentration ratio $n_s = 10.0$ per FHWA GEC 13 Section 4.2.1, area replacement ratio $R_a = 0.36\text{ to }0.45$, treatment depth 8 to 12 ft) control top-of-pier stresses below $18,000\text{ psf}$ and settlements below $1.0\text{ in}$, reducing direct foundation costs to $\$43.6\text{k}$, $\$55.2\text{k}$, and $\$48.3\text{k}$.
   - **Unimproved Shallow Spread Footings (`SPREAD`)**: `CR-P3`, `CR-P4`, and `CR-P5`.
     - Competent residual soils at `CR-P3` ($E_s = 210\text{ ksf}$) and `CR-P5` ($E_s = 250\text{ ksf}$) support shallow spread footings directly at direct costs of $\$34.4\text{k}$ and $\$18.1\text{k}$.
     - At `CR-P4`, unimproved spread footings satisfy all bearing and settlement limits at $\$60.2\text{k}$.
   - **Mobilisation Strategy**:
     - Mobilising exactly **2 rigs** ($2 \times \$40,000 = \$80,000$ mobilisation) satisfies the subcontractor constraint of $\le 2$ pads per rig (Rig 1 serves `CR-P1` and `CR-P2`; Rig 2 serves `CR-P6`).
     - Production modulus verification tests: 3 tests @ $\$9,500 = \$28,500$.
     - Total campus foundation programme cost is **$368,300.05**, achieving full code and criteria compliance at the certified lowest procurement cost.