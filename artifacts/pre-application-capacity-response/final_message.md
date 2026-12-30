### Written Response Summary: Pre-Application Request on Feeder ALN-108

The DER Program Office has completed its technical review of Northline Renewables LLC’s pre-application request dated **July 2, 2025** (signed by Peter Ashford, Director of Project Development), which sought written confirmation of available hosting capacity for a proposed **3.0 MW pure-generation photovoltaic facility** (*Elderpine Solar I*) on **Feeder ALN-108** (Elderpine Substation, 13.2 kV).

The evaluation was performed against the **2025-07-14 Active Queue Report**, the **05/15/2024 Published Feeder Hosting Capacity Map (HCM-2024-Q2)**, the **October 15, 2024 Interim Feeder Planning Study (PLN-ALN-108-2024-10)**, the DER Program records as of July 14, 2025, and governing regulatory standards (APUC Interconnection Tariff §12, DIS-01 Rev 4, DPS-07 Rev 2, TCS-02 Rev 1, and the Program Manager Tasking Memo Ref §3.7).

The formal response has been issued, filed in the Program Office's document store, and recorded in the Program Office's case tracking system (OpenProject Work Package #44), with necessary follow-up logged and the case formally closed.

---

### Deliverable Files

- **Primary Deliverable:** `/filesystem/ALN-108_PreApplication_Response.docx`
- **Filing in Document Store Correspondence Folder:** `/filesystem/Correspondence/ALN-108_PreApplication_Response.docx`

---

### Key Determinations & Basis Relied Upon

#### 1. Available Capacity Call: **DENIED at 3.0 MW; Current Available Headroom is 0.8 MW (800 kW)**
- **Call Made:** Written confirmation of 3.0 MW available capacity is **DENIED**. True available net capacity on Feeder ALN-108 as of July 14, 2025 is **0.8 MW (800 kW)**.
- **Basis Relied Upon:**
  - **Published Baseline:** The published Hosting Capacity Map (HCM-2024-Q2, 05/15/2024) reflects **3.0 MW** of available capacity based on an underlying planning study of record completed in April 2024.
  - **Baseline Encumbrances:** Active Queue entries `PXA-2023-0894` (Ravenford Data Services, 1.1 MW, queued 11/20/2023) and `PXA-2024-0091` (Fenwyn Industries Corp, 690 kW, queued 04/03/2024) predate the April 2024 study and were already embedded in the power-flow modeling establishing the 3.0 MW baseline.
  - **Post-Publication Queue Encumbrances:** Per the HCM Applicability Note, published values do not reflect subsequent queue additions, which must be straight-line netted. Two material pure-generation applications were queued after map publication:
    1. `PXA-2024-0231` (Grantwyck Solar LLC, **1.2 MW**, queued 09/18/2024, currently in System Impact Study). Interim study PLN-ALN-108-2024-10 netted this entry on 10/15/2024, yielding an interim working figure of 1.8 MW.
    2. `PXA-2025-0044` (Cindermere Renewables LLC, **1.0 MW**, queued 02/06/2025, currently in Technical Screening).
  - **Net Headroom Calculation:**
    $$\text{Net Available Capacity} = 3.0\text{ MW (Baseline)} - 1.2\text{ MW (PXA-2024-0231)} - 1.0\text{ MW (PXA-2025-0044)} = \mathbf{0.8\text{ MW (800 kW)}}.$$
  - **Capacity Overrun:** A 3.0 MW project exceeds available capacity by **2.2 MW** (a 275% deficit), creating an aggregate queued/requested generation load of 5.2 MW on the circuit.

#### 2. Interconnection & Technical Conditions (Item 2 of Developer Request)
- **Fast-Track Screening Failure:** A 3.0 MW application will immediately fail Fast-Track initial screening under DIS-01 §5 and cannot be resolved via Supplemental Review (SRP-3 Rev 3).
- **Mandatory System Impact Study (SIS):** Sized in the medium-scale category (1 MW – 5 MW per Tariff §12.2(b)), the project must execute a study agreement and undergo a full Feeder System Impact Study and Facilities Study conducted by the DER Planning Group.
- **Protection Requirements:** Under DIS-01 §5 Table 5-1 and DPS-07 §4.2 (and ERP-9 precedent determinations ER-11-2025-004 and ER-11-2025-009), a pure-generation export facility of this scale at 13.2 kV requires a utility-owned, three-phase Point of Interconnection (POI) recloser with ANSI 32 directional elements, anti-islanding, and direct transfer trip (DTT) to the Elderpine substation.
- **SCADA Telemetry:** Under TCS-02 §3, the facility requires a dedicated utility-owned Remote Terminal Unit (RTU) communicating DNP3 to the System Operations Center (SOC); active telemetry verification is required before Permission to Operate (PTO).
- **System Reinforcements:** Siting 3.0 MW will trigger feeder conductor upgrades, line voltage regulation additions, and substation reverse-power protection modifications, all at developer expense under Tariff §12.

#### 3. Guidance & Recommended Developer Alternatives
- **Alternative A (Downsizing):** Downsize project nameplate capacity to **$\le$800 kW-AC (0.8 MW)** to sit exactly within current feeder headroom, facilitating expedited screening and avoiding extensive network upgrade costs.
- **Alternative B (Proceed at 3.0 MW):** Proceed with formal application at 3.0 MW with advance acknowledgment of study queue position, required SIS/Facilities Study, and full developer funding of distribution upgrades.
- **Alternative C (Alternative Siting):** Investigate adjacent feeders originating from Elderpine Substation with substantial published available capacity on HCM-2024-Q2, such as **Feeder ALN-097 (6.1 MW available)** or **Feeder ALN-103 (5.5 MW available)**.
- **Pre-Application Dialogue:** Offered an in-person or virtual technical dialogue meeting with Distribution Planning (June Halloway) and Interconnection Studies (Meera Vellanki) during the week of July 21–25, 2025.

---

### Case Tracking & Follow-Up Logged (OpenProject Work Package #44)

In accordance with Program Manager Tasking Memo Ref §3.7 and the Backlog Review Directive (DIR-2025-0627):
1. **Activity Logged:** Recorded a comprehensive case activity note detailing:
   - The substantive call (Denied at 3.0 MW; confirmed available headroom of 0.8 MW).
   - The complete queue netting walkdown (PXA-2024-0231 and PXA-2025-0044).
   - The technical screening implications, study requirements, and developer alternatives.
2. **Follow-Up #1 Logged (Hosting Capacity Map Maintenance):** Logged an action item for Distribution Planning (June Halloway) requesting a priority feeder re-study and map refresh for Feeder ALN-108 under published prioritization criteria (earliest pending queue date, requested capacity vs. headroom, and pure-generation weighting) to adjust the published capacity from 3.0 MW to 0.8 MW in the upcoming quarterly release.
3. **Follow-Up #2 Logged (Developer Dialogue):** Logged scheduling availability for the week of July 21–25, 2025 for Northline Renewables.
4. **Case Status:** Updated Work Package #44 status from **New** to **Closed** (Status ID 12) with `done_ratio = 100%`.