### 49/51 Contrarian Engineering Audit Summary

#### 1. Tightest 49/51 Engineering Assumption
* **The Sensitivity of "Amendment Trigger" vs. Preliminary Detention Calculation:**
  In `Reports-Studies/DSR_Ph3_Detention_Calc_prelim.xlsx` (drafted 09/25/2026 by drafter MRO), an internal sensitivity run modeled a hypothetical required storage of $8.10\text{ acre-feet}$ based on an unapproved $65\%$ project-wide impervious cover and an arbitrary $6.0\text{ cfs}$ single-stage release cap. A hostile reviewer might argue that if this preliminary workbook represents the "true" Phase 3 condition, the basin design on C-9 would exceed the accepted $6.40\text{ acre-foot}$ allocation by $1.70\text{ acre-feet}$ ($+26.5\%$), triggering a mandatory formal study amendment under CCRFCD rules.
* **Resolution & Defense:** 
  The audit confirms that `DSR_Ph3_Detention_Calc_prelim.xlsx` is strictly an unsealed, preliminary internal working draft with zero regulatory standing. The governing entitlement documents are the *Master Drainage Study, Desert Sage Ranch (140 acres)* (Revision 1 dated February 2022, sealed by Jonathan R. Kessler, PE No. 14203) and the CCRFCD Acceptance Letter (dated February 28, 2022, signed by Timothy L. Anders, PE No. 15884), which legally fix the Phase 3 allocation at $6.40\text{ acre-feet}$ and $42\%$ build-out impervious cover. Sheet C-9 adheres exactly to this accepted allocation ($6.40\text{ acre-feet}$ stored between $2,851.00\text{ ft}$ and $2,857.91\text{ ft NAVD 88}$) and honors the $Q_{100} \le 78.0\text{ cfs}$ shared outfall cap. Therefore, no study amendment is triggered.

#### 2. Cross-Document Consistency & Single Source of Truth
* All elevations, volumes, dimensions, and flow rates across the text, callouts, and summary registers agree with zero conflicting values:
  * Basin Bottom: $2,851.00\text{ ft NAVD 88}$ (Sheets C-6, C-9, MDS App. D-2).
  * 100-Year Design WSEL: $2,857.91\text{ ft NAVD 88}$ (Sheets C-6, C-9, MDS App. D-2, Storm Drain HGL).
  * Spillway Weir Crest: $2,858.50\text{ ft NAVD 88}$ (Sheets C-6, C-9, MDS App. D-2).
  * Top of Basin Berm: $2,859.20\text{ ft NAVD 88}$ (Sheets C-6, C-9, MDS App. D-2).
  * Freeboard Breakdown: Total freeboard $= 1.2900\text{ ft}$; freeboard to weir crest $= 0.5900\text{ ft}$; spillway notch depth $= 0.7000\text{ ft}$.
  * Broad-Crested Weir Capacity: $Q_{\text{weir}} = 30.81\text{ cfs}$ ($C = 2.63$, $L = 20.0\text{ ft}$, $H = 0.70\text{ ft}$).
  * Maximum Combined Basin Release: $Q_{\text{total}} = 74.66\text{ cfs} \le 78.0\text{ cfs}$ regional cap.
  * Apron Geometry & Scour Protection: $15.0\text{ ft} \times 20.0\text{ ft}$ grouted rip-rap ($D_{50} = 12\text{ in}$, $T = 18\text{ in}$) terminating at elev. $2,853.00\text{ ft NAVD 88}$ with a $12\text{ in} \times 24\text{ in}$ concrete toe cutoff wall.
  * Overflow Discharge Path: Discharges into the Common-Area Parcel "E" engineered swale (Sheet C-6), draining south directly into the Windmill Lane public right-of-way curb and gutter flow line.

#### 3. Deterministic Verification
* The audit script `/filesystem/contrarian_audit.py` was executed in bash, reopened `/filesystem/Memo_to_Callaway_Spillway_2026-10-31.docx`, verified all 33 hard constraints, structural schemas, equations, units, and citation sources, and returned **`exit code 0`** with zero errors.

---

### Deliverable Location
* **Path:** `/filesystem/Memo_to_Callaway_Spillway_2026-10-31.docx`
* **Date:** October 31, 2026
* **Signatory:** Max Braddock, PE, Project Manager, Sundial Engineering & Survey
* **Recipient:** Callaway Land Partners (Attn: Garrett Nokes, VP Land Development)