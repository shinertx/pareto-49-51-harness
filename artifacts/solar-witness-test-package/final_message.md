# Municipal Witness-Test Scope and Scheduling Package
**Alleniom Utilities — DER Program Office & Standards Engineering**  
**Record Standing Date:** July 14, 2025 (Prior to the August 15, 2025 Alleron Municipal League Response)  
**Governing Case / Tracking:** OpenProject Project #3 (*DER Program Backlog Review*), Work Package #45 (*Process the municipal witness-test waiver batch*)  
**Filed Package Location:** `/filesystem/Commissioning/Municipal/Municipal_Witness_Test_Package.docx` (also retained in Nextcloud document store under `/DER_Program/Commissioning/Municipal/Municipal_Witness_Test_Package.docx` and `/filesystem/Municipal_Witness_Test_Package.docx`)

---

### Executive Summary & Delivered Package

Standards Engineering and the DER Program Office have completed the witness-test scope, equipment carriage audit, and scheduling package for the municipal solar array batch covered by municipal commissioning checklists `Checklist_Cravenwood_High.pdf` through `Checklist_Tresbay_Community_Center.pdf`. 

All findings, regulatory bases, technical test scopes, personnel responsibilities, and System Operations Center (SOC) release recommendations have been compiled into a formal Word document:
* **Deliverable Path:** `/filesystem/Commissioning/Municipal/Municipal_Witness_Test_Package.docx`

---

### Key Results & Batch Determinations

#### 1. Batch Scope Determination as of 07/14/2025
* **Candidate Arrays Evaluated (6 total):** Cravenwood High School, Darnwick Elementary School, Holcott Public Library, Lockmere Middle School, Marden Falls WRF, and Tresbay Community Center.
* **Arrays in Scope (5 arrays):**
  1. **Cravenwood High School Array** (860 kW, Solmery Power SM-215K-3P) — **IN SCOPE**
  2. **Darnwick Elementary School Array** (640 kW, Arvexa PV-750) — **IN SCOPE**
  3. **Holcott Public Library Array** (510 kW, Selvix SV-720) — **IN SCOPE**
  4. **Lockmere Middle School Array** (720 kW, Torvane Electric TE-180K) — **IN SCOPE**
  5. **Marden Falls Water Reclamation Facility Array** (980 kW, Solmery Power SM-245K-3P) — **IN SCOPE**
* **Array Out of Scope (1 array):**
  * **Tresbay Community Center Array** (560 kW, Vexlar Energy VX-140C): On **07/09/2025**, the Town of Tresbay submitted an official written request withdrawing its waiver request. Per Program Office case tracking records, Tresbay withdrew on 07/09/2025 and is **OUT OF SCOPE** for this batch.

---

#### 2. Equipment Carriage Calls on Current Certified Equipment List (`CEL-2025-Q2`)
Under **ENG-PRC-014 Rev 3 §3 and §4.1**, witness-test waiver eligibility requires that the installed inverter model be carried on the **current** Certified Equipment List (`CEL-2025-Q2`, published 04/30/2025) at the waiver date. Listings appearing solely on superseded editions (e.g., `CEL-2024-Q4`) do **not** confer eligibility (§3 Corollary 3 & Corollary 5):

| Municipal Array | Capacity | Installed Inverter Model | CEL-2025-Q2 Carriage Call | Determination & Basis |
| :--- | :---: | :--- | :---: | :--- |
| **Cravenwood High School** | 860 kW | Solmery Power SM-215K-3P | **CARRIED** | Listed on `CEL-2025-Q2` (Inverters tab, Row 6; UL 1741-SB, eff. 11/18/2024). Pre-marked waiver eligible stands for Standards Engineering review. |
| **Darnwick Elementary School** | 640 kW | Arvexa PV-750 | **NOT CARRIED** | Absent from `CEL-2025-Q2` (and absent from prior editions). Pre-marked waiver eligibility was erroneous batch copy-forward. **On-site witness test required.** |
| **Holcott Public Library** | 510 kW | Selvix SV-720 | **NOT CARRIED** | Listed on superseded `CEL-2024-Q4` (Row 29), but **delisted/dropped** from current `CEL-2025-Q2`. Under §3 Corollary 3, withdrawal upon republication is disqualifying. Footnote 1 confers no eligibility. **On-site witness test required.** |
| **Lockmere Middle School** | 720 kW | Torvane Electric TE-180K (4x) | **CARRIED** | Listed on `CEL-2025-Q2` (Inverters tab, Row 14; UL 1741-SB, eff. 12/09/2024). Pre-marked waiver eligible stands for Standards Engineering review. |
| **Marden Falls WRF** | 980 kW | Solmery Power SM-245K-3P (4x) | **CARRIED** | Listed on `CEL-2025-Q2` (Inverters tab, Row 7; UL 1741-SB, eff. 01/27/2025). Pre-marked waiver eligible stands for Standards Engineering review. |

*Note on Authority:* In compliance with ENG-PRC-014 Rev 3 §1 and §4.1, the waiver disposition itself remains exclusively with Standards Engineering (Evan Solberg) and is reserved from this package.

---

#### 3. Witness-Test Scope Package for Uncarried Arrays (Darnwick & Holcott)
For the two in-scope facilities whose inverters are **NOT CARRIED** on `CEL-2025-Q2`:
* **Governing Standards Basis:** ENG-PRC-014 Rev 3 §4.2, IEEE 1547.1, and DIS-01 Rev 4 §5/§6.
* **Mandatory Test Scope:**
  1. *Protective-Function Trip Tests:* Voltage protection (ANSI 27/59) and frequency protection (ANSI 81U/81O) across IEEE 1547 Category II profiles; trip clearing time measurement.
  2. *Anti-Islanding Test:* Loss-of-source detection under open-utility conditions per IEEE 1547.1; trip required within 2.0 seconds.
  3. *Ride-Through Verifications:* Low/high voltage and frequency ride-through verification under Category II disturbance profiles.
  4. *Visible-Break & LOTO Verification:* Utility-accessible visible-break disconnect operation and lockable provisions.
  5. *Reconnect Timing:* 300-second (5-minute) restart delay timer verification following grid restoration.
  6. *Protection Interlocks:* DER breaker trip / utility reclose-block interlock logic testing where applicable.
* **Roles & Responsibilities:**
  * *Performs:* Customer / district's third-party commissioning agent (furnishes test plan, operates equipment, injects test signals, provides calibrated instrumentation).
  * *Witnesses:* Alleniom Utilities Commissioning Field Engineer (DER Field Services, e.g., M. Halbrook, P.E., or S. Rennick; directly observes, records measured values, evaluates pass/fail, and signs the test record).
  * *Approves:* Standards Engineering (Evan Solberg; reviews and countersigns final record).
* **Prerequisites on File Prior to Scheduling:**
  1. Detailed step-by-step IEEE 1547.1 test plan and procedure.
  2. Unexpired calibration certificates (within 12 months) for all secondary injection test sets and meters.
  3. Approved Alleniom protection settings sheet.
  4. Stamped, approved electrical as-built single-line drawings.
  5. Local AHJ electrical inspection clearance permit.
  6. Manufacturer factory test reports / certificate of conformance.
  7. Executed commissioning checklist (Sections 1–4 marked Pass).
* **Scheduling Constraint:** Under ENG-PRC-014 §4.2, witness testing cannot be deferred post-PTO, and conditional PTO is strictly prohibited.

---

#### 4. Array Release Determinations for System Operations Center (SOC) as of 07/14/2025
Under **TCS-02 §5**, all in-scope DER facilities (≥500 kW) require an installed, commissioned utility RTU with live SCADA telemetry streaming before Permission to Operate (PTO) can issue; TCS-02 contains no interim provision. Under **ENG-PRC-014 §4.3**, PTO also requires a signed waiver or signed witness-test disposition.

* **Arrays the SOC Can Be Asked to Release (2 arrays):**
  1. **Lockmere Middle School Array (720 kW):** All checklist items Pass. Utility RTU (`RTU-LKM-171-04`) installed and end-to-end verified with SOC on 06/17/2025 (SCADA ticket `TKT-25-04188`). Telemetry continuously streaming. Inverter is carried on `CEL-2025-Q2`. **SOC can be asked to release to PTO immediately upon Standards Engineering signing the Section 9 waiver concurrence.**
  2. **Marden Falls Water Reclamation Facility Array (980 kW):** All checklist items Pass. Utility RTU installed, provisioned, and verified end-to-end with SOC. Inverter is carried on `CEL-2025-Q2`. **SOC can be asked to release to PTO immediately upon Standards Engineering signing the Section 9 waiver concurrence.**
* **Arrays the SOC CANNOT Be Asked to Release (3 arrays):**
  * **Cravenwood High School Array (860 kW):** Inverter is carried, but Section 5 telemetry provisioning is open; RTU is awaiting delivery. **PTO prohibited under TCS-02 §5 until RTU is installed and live telemetry confirmed.**
  * **Darnwick Elementary School Array (640 kW):** Dual hold — uncarried inverter requires on-site witness test; RTU unallocated (violates TCS-02 §5).
  * **Holcott Public Library Array (510 kW):** Dual hold — uncarried inverter requires on-site witness test; RTU unallocated (violates TCS-02 §5).

---

#### 5. Case Tracking Actions Logged in OpenProject (Project #3, Work Package #45)
1. **Child Scheduling Items Created:**
   * **Work Package #47:** *“Schedule On-Site Witness Test — Darnwick Elementary School Array (Arvexa PV-750)”* (Type: Task, Priority: Normal, Start: 2025-07-14, Due: 2025-08-08). Details required IEEE 1547.1 test scope, prerequisites, and coordination.
   * **Work Package #48:** *“Schedule On-Site Witness Test — Holcott Public Library Array (Selvix SV-720)”* (Type: Task, Priority: Normal, Start: 2025-07-14, Due: 2025-08-08). Details required IEEE 1547.1 test scope, prerequisites, and coordination.
2. **Batch Determination Recorded:** Full determination recorded on parent Case #45 establishing 5 arrays in scope (Tresbay withdrawn 07/09/2025), inverter carriage audit results, SOC release readiness for Lockmere and Marden Falls, and telemetry holds for the remaining sites.
3. **Case Closure & Alignment:** With the child scheduling packages standing for all uncarried arrays and full agreement with the package, parent Case #45 was updated with the complete audit trail.