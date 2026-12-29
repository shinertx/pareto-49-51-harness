### Executive Summary of Verification & Deliverable Issue

**Deliverable Generated and Saved:**  
`/filesystem/Thelbridge_Verification_Memo_Item048_BlockB.docx`  
Prepared on the official Thelbridge Project Management Services memorandum template, retaining all standard sections (**1. PURPOSE**, **2. DOCUMENTS REVIEWED**, **3. BASIS OF REVIEW**, **4. FINDINGS**, and **5. CONCLUSION AND RECOMMENDATION**), fully addressed to **Rachel Marlbeck** (University Program Director, Thornbury State University), authored and signed by **Adrian Vance, PE** (Project Engineer [Structural/Geotechnical], Owner’s Representative), and dated **07/20/2026**.

---

### Key Technical Results & Findings

#### 1. Evaluation Against Subsurface & Logged Groundwater Conditions
- **Subsurface Profile:** Borings B-04 and B-06 (drilled within the Block B pit) confirm 12.0 ft of newly placed engineered fill (El. 750.0 to 738.0, $\gamma = 118\text{ pcf}$), underlain by an 18.0-ft normally consolidated $\text{CL}$ clay aquitard (El. 738.0 to 720.0, $\gamma = 120\text{ pcf}$, $s_u = 900\text{--}1,100\text{ psf}$ in-situ, $k \approx 10^{-8}\text{ cm/s}$), overlying a dense $\text{SW-GW}$ sand and gravel artesian aquifer below El. 720.0 ($\gamma = 130\text{ pcf}$).
- **Groundwater Regimes:** Nineteen monitoring rounds (11/2024–06/2026) confirm two decoupled regimes:
  1. An unconfined shallow phreatic water table in the upper fill/sand centered at **El. 742.0**.
  2. A confined artesian piezometric head in the deep aquifer stable at **El. 738.0** (18.0 ft above the aquifer top).
- **The Catastrophic Unmitigated Base Heave Hazard:** Excavation to final subgrade El. 726.0 leaves only a residual $t_{\text{plug}} = 6.0\text{ ft}$ clay plug above the aquifer. Without depressurization, the upward artesian pressure at El. 720.0 is $u = (738.0 - 720.0)\times 62.4 = 1,123.2\text{ psf}$. The factored resisting plug weight ($0.90W$ per CB-DBM-001 §6.2) is only $0.90 \times (6.0 \times 120) = 648.0\text{ psf}$, yielding an unmitigated factor of safety of $FS_{\text{heave}} = 648.0 / 1,123.2 = \mathbf{0.58} \ll 1.0$ (or unfactored $720 / 1,123.2 = 0.64$). Uncontrolled excavation below El. 732.0 would cause catastrophic basal blowout, hydraulic piping, and complete loss of subgrade integrity.

#### 2. Technical Evaluation of Rev.2 Calculations (Letter KE-L-2026-0713)
- **Base Heave Stability (Section R2.2):** Under active depressurization holding confined head $\le \text{El. 726.5}$ ($\Delta h = 11.5\text{ ft}$ drawdown; upward head $h_w = 6.5\text{ ft}$):
  $$u = 6.5\text{ ft} \times 62.4\text{ pcf} = 405.6\text{ psf}, \quad 0.9W = 648.0\text{ psf} \implies FS_{\text{heave}} = \frac{648.0}{405.6} = \mathbf{1.60} \ge 1.50\quad (\text{Code Compliant}).$$
- **Lateral Driving Pressures (Section R2.3):** Active earth and surcharge line load $P_{\text{soil}} = 11,622.8\text{ lb/ft}$ plus hydrostatic water thrust ($h_w = 742.0 - 726.0 = 16.0\text{ ft}$) $P_w = 7,987.2\text{ lb/ft}$ yields a total driving load of $P_{\text{drive}} = \mathbf{19,610\text{ lb/ft}}$ and driving moment about waler El. 745.5 of $M_D = \mathbf{237,293\text{ ft-lb/ft}}$ (verified correct).
- **Sheet-Pile Toe Embedment (Section R2.4):** Toe deepened to El. 719.5 ($D = 6.5\text{ ft}$, pile length $L = 30.5\text{ ft}$). Undrained net passive resistance $p_n = 4s_u - \sigma_{v0} = 4(1,400) - 3,106 = 2,494\text{ psf}$, yielding $P_p = 16,211\text{ lb/ft}$, $M_R = 368,800\text{ ft-lb/ft}$, and rotational $FS_{\text{toe}} = 368,800 / 237,293 = \mathbf{1.55} \ge 1.50$ (mathematically compliant, but sensitive to $s_u$ and penetrates 0.5 ft into the aquifer, making sheet interlock sealant mandatory).
- **Tiebacks & Structural Sizing (Sections R2.5, R2.6, R2.7):** Tieback demand $T_{\text{design}} = \mathbf{56.2\text{ kips}}$ at 6 ft spacing, 20° inclination. Tendon capacity (140 kips) and proof load (74.8 kips) are verified. PZ-35 Grade 50 sheet piles have flexural capacity $M_{\text{allow}} = 121.2\text{ kip-ft/ft}$ against demand $M_{\text{max}} = 62.4\text{ kip-ft/ft}$ ($FS = \mathbf{1.94} \ge 1.50$). Predicted deflection $\delta_{\text{max}} = 1.30\text{ in} < H/200 = 1.44\text{ in}$.

---

### Inventory of Design Checks: Carried Forward vs. Cannot Stand

1. **Checks That CANNOT Stand (Must Be Superseded or Rejected):**
   - **Rev.1 §3.4 & §4.3 (Dry Excavation & Zero Water Load):** Formally withdrawn by Rev.2; cannot stand as it contradicts the physical site groundwater regime.
   - **Rev.1 §8 (Global Overturning & Sliding Stability Checks):** Erroneously left in force by Rev.2 Table 1. Rev.1 §8 was computed using obsolete dry forces ($M_o = 177,576\text{ ft-lb/ft}$; $P_A = 17,844\text{ lb/ft}$) and is in direct internal conflict with Rev.2 loadings. Must be superseded by an updated global stability check.
   - **Rev.2 §R2.5 (Tieback Free-Length Geometry):** An anchor inclined at 20° with a 25 ft unbonded length only reaches El. 736.95, placing the 24 ft bond zone entirely within the clay aquitard (where $\tau_{\text{bond}} \ll 20\text{ psi}$), rather than within the dense gravel aquifer. Cannot stand as drawn without reconciling drill length or clay bond stress.
2. **Checks That CAN Be Carried Forward (or Conditionally Carried Forward):**
   - **Carried Forward:** Rev.1 §1–§3.3 (Soil properties, 250 psf surcharge); Rev.2 §R2.3 (Layered lateral earth & hydrostatic loads); Rev.2 §R2.6 (PZ-35 flexural bending check); Rev.2 §R2.7 (Deflection sizing and monitoring trigger levels); Rev.1 §11.3–§11.4 (Driving equipment and waler sizing).
   - **Conditionally Carried Forward (Contingent on Physical Execution):** Rev.2 §R2.1 & §R2.2 (Depressurization and base heave safety, contingent on active pumping system submittals and permits); Rev.2 §R2.4 (Toe embedment, contingent on sheet interlock sealing across the aquitard).

---

### Impact on Permanent Works Already Built at Block B

1. **Forty-Eight (48) Driven Closed-End Steel Pipe Piles (16-in OD, 62 ft long, installed 11/2025):**
   - The piles pass through 12 ft of newly placed fill and 18 ft of consolidating clay to bear in the $\text{SW-GW}$ aquifer at El. 686–690 (design service load 180 kips/pile, CB-GEO-004).
   - Pumping the four relief wells to draw down the confined head by $\Delta h = 11.5\text{ ft}$ drops pore water pressure by $\Delta u = 718\text{ psf}$ at the base of the clay (El. 720.0). By Terzaghi’s effective stress principle ($\Delta\sigma' = -\Delta u$), this imposes an effective stress increase of up to 718 psf on the normally consolidated clay.
   - This initiates accelerated consolidation settlement of the clay (estimated at 2.0 to 3.0 inches), inducing severe downward relative displacement against the rigid pile shafts. This will generate massive **negative skin friction (downdrag)**, adding an estimated **40 to 70 kips of downward axial load per pile**, severely eroding the pile safety factor ($FS = 2.0$ in CB-GEO-004) and threatening pile structural/geotechnical capacity. The SEOR has not evaluated or cleared this condition.
2. **Adjacent Cast-in-Place Basement Mat (3.0 ft thick, placed 01/12/2026, underside El. 731.5):**
   - Excavation subgrade (El. 726.0) is 5.5 ft below the mat underside, removing lateral confinement from the bearing sand directly adjacent to the mat edge. Driving vibrations and tieback installations could cause localized settlement or cracking along the mat edge and compromise construction joints (e.g., Joint F-2, already under investigation for seepage).
   - The mat relies on 700 psf resisting load against 655.2 psf hydrostatic uplift at water table El. 742.0 (buoyancy ratio 1.07). Groundwater disturbances must be strictly controlled to prevent destabilizing the mat.

---

### What Must Be Produced Before Excavation Can Start & Who Must Produce It

Physical excavation cannot start until the following six deliverables are formally produced, reviewed, and approved:
1. **Delegated Dewatering and Groundwater Control Plan for Block B (Submittal 31-DW-B):** Detailed well design, pumping rates, drawdown cone modeling, pump curves, and 100% emergency backup power.  
   *Responsible Party:* **Rowan Bay Constructors, Inc. / Specialty Dewatering Subcontractor**.
2. **Ohio EPA NPDES Discharge Permit / City of Columbus Approval:** Environmental discharge permit covering large-volume pumping of deep aquifer water to campus storm sewers, with sediment basin design.  
   *Responsible Party:* **Rowan Bay Constructors, Inc.**
3. **Shoring Submittal Rev.3 Calculations and Sealed Working Drawings:** Sealed drawings detailing pile lengths (30.5 ft), sheet interlock sealant, waler/strut connections, anchor bond lengths/casings, and superseding Rev.1 §8 global stability.  
   *Responsible Party:* **Kesterline Engineering, PC (Byron A. Halvard, PE)**.
4. **Structural EOR Engineering Review of Pile Downdrag & Mat Edge Stability:** Calculation and formal written concurrence that the 48 permanent piles can safely carry the additional downdrag loads induced by the 11.5 ft aquifer drawdown, and that the mat edge is protected.  
   *Responsible Party:* **Calloway Braddock Structural Engineers, LLC (Gregory Nash, PE)**.
5. **Comprehensive Geotechnical & Structural Instrumentation Plan:** Monitoring protocols and baselines for piezometers VW-B1–B3, pile cap optical targets, and mat edge prisms.  
   *Responsible Party:* **Rowan Bay Constructors, Inc. / Kesterline Engineering, PC**.
6. **Relief Well Installation & 72-Hour Continuous Piezometer Hold Demonstration:** Physical installation of wells RW-B1–B4 and piezometers VW-B1–B3, followed by a continuous 72-hour pumping test verifying head is held $\le \text{El. 726.5}$ prior to excavating below El. 732.0.  
   *Responsible Party:* **Rowan Bay Constructors, Inc. (witnessed and certified by Thelbridge and Kelbrook Geotechnical)**.

---

### Schedule Implications for the Planned 08/10/2026 Excavation Start

- **Determination:** The Contractor's planned excavation start date of **08/10/2026 CANNOT BE ACHIEVED** and must be formally stayed.
- **Basis:** Compiling and reviewing the dewatering engineering submittal (14–21 days), securing Ohio EPA discharge permitting (30–60 days), completing SEOR pile downdrag analysis (7–14 days), reissuing sealed shoring drawings, installing relief wells, and executing the mandatory 72-hour continuous drawdown hold cannot physically or administratively occur within the 21 calendar days remaining between 07/20/2026 and 08/10/2026.
- **Impact:** Mobilization and excavation must be deferred to **mid-to-late September 2026** (an estimated delay of 4 to 6 weeks), conditioned entirely upon how rapidly Rowan Bay advances the dewatering submittal and environmental permitting.

---

### Formal Register Entry & Status for Package A Register

```text
REGISTER ENTRY — THELBRIDGE REVIEW COMMENT & VERIFICATION REGISTER (PACKAGE A)
Item #: 048
Discipline: Geotechnical / Structural
Category: Design
Reference Documents: KGI-2024-0417 Rev.2, Boring Logs B-01 to B-09, Submittal 31-SH-B (Rev.1 & Rev.2 
                     Supplement KE-L-2026-0713), Submittal 31-DW-A Rev.1, CB-DBM-001 Rev.2, 
                     Sheets S-101/S-201/S-102, KGI-FO-2026-0528, Calculation CB-GEO-004.
Comment / Question: Verify the Block B plant-room shoring design (Kesterline Rev.1 sealed 06/11/2026 
                    supplemented by Rev.2 letter KE-L-2026-0713) against logged site groundwater 
                    and subsurface conditions for Package A.
Response / Disposition: Revise and Resubmit (Not Verified / Hold Point Active). Thelbridge has reviewed 
                        Submittal 31-SH-B Rev.1 as supplemented by Revision 2 Engineering Supplement 
                        (Kesterline letter KE-L-2026-0713 dated 07/13/2026). While Kesterline's 
                        supplement properly withdraws the unsupportable dry-excavation assumption and 
                        demonstrates theoretical base heave safety (FS = 1.60 per CB-DBM-001 §6.2) 
                        under active depressurization to El. 726.5, Item 048 CANNOT BE CLOSED and 
                        excavation CANNOT BE RELEASED. Rev.2 is predicated on active relief-well pumping 
                        for which NO delegated dewatering plan, pumping analysis, discharge routing, or 
                        Ohio EPA NPDES permit exists (Submittal 31-DW-A is limited to Block A). 
                        Furthermore, Rev.1 Section 8 global stability calculations contradict Rev.2 loads 
                        and must be superseded; the 11.5 ft aquifer drawdown will induce unanalyzed 
                        consolidation in the clay aquitard, generating severe additive downdrag on the 48 
                        permanent driven pipe piles at Block B (180 kips service load, CB-GEO-004) 
                        requiring SEOR evaluation; tieback bond zone geometry within the clay must be 
                        reconciled; and sealed PE working drawings must be furnished. Contractor planned 
                        excavation start of 08/10/2026 is STAYED pending submittal, review, and verification 
                        of: (1) Block B Dewatering Plan 31-DW-B; (2) Ohio EPA NPDES permit; (3) Shoring 
                        Rev.3 calculations and sealed drawings; (4) SEOR concurrence on pile downdrag 
                        and mat influence; and (5) successful completion of the 72-hour piezometer 
                        confirmation hold.
Response By: A. Vance (Thelbridge)
Response Date: 07/20/2026
Status: Open
Verification Date: — (Item remains OPEN)
```

The comprehensive memorandum file has been generated and validated directly at `/filesystem/Thelbridge_Verification_Memo_Item048_BlockB.docx`.