# Final Engineering Audit & Deliverable Summary

**To:** Lena Kovalchuk, Shift Supervisor, System Operations Center (SOC)  
**From:** Reviewing Engineer (P.E.), DER Program Office, Alleniom Utilities  
**Anchor Record Date:** July 14, 2025  
**Subject:** Permission to Operate (PTO) Determination — Corwyn Office Complex PV (PXA-2023-0629)  
**Deliverable File Generated:** `/filesystem/Corwyn_PTO_Memo.docx`  
**OpenProject Work Package:** Project: **DER Program Backlog Review** (ID: 3) — **Work Package #47**

---

### 1. Contrarian Engineering Audit (49/51 Review Disposition)

1. **Tightest 49/51 Assumption & Gate G Check:**
   - *Issue Analyzed:* Whether the preliminary checklist entries on Commissioning Checklist CX-CW-01 (e.g., RTU point-to-point test and SOC live telemetry checked on 07/08/2025) could be deemed sufficient by a reviewer to authorize PTO on 08/04/2025.
   - *Resolution & Governing Precedence:* Under APUC Tariff Volume III Section 12, `DIS-01 Rev 4`, `TCS-02 Rev 1`, `DPS-07 Rev 2`, and executed agreement `ISA-Corwyn-Office-Complex` Article 6, checklist entries reflect preliminary field attendance during switching order DO-2025-0677, but do **not** waive substantive technical requirements. Under `TCS-02 §5` and `§6.1`, telemetry must stream valid, uncorrupted individual inverter block data (INV-C1 to INV-C5) as well as total facility export directly to SCADA; under `TCS-02 §3.1/§3.3`, RTU station service battery backup must guarantee an audited minimum of 8.0 hours autonomy (whereas Drawing E-101 Rev C provides only 5.5 hours); and under `DPS-07 §4.4/§4.1`, effective grounding and zero-sequence overvoltage (3V0 / 59N) compatibility for step-up transformer T-1 must be formally evaluated and certified. None of these three substantive items can be bypassed.

2. **Cross-Document Consistency & Single Source of Truth:**
   - All engineering parameters across the Word document `/filesystem/Corwyn_PTO_Memo.docx` and OpenProject Work Package #47 were reconciled against the authoritative project files:
     - **Facility:** 700 kW ac aggregate nameplate, five Vexlar VX-140C canopy inverters (140 kW, 480 V, 3-phase, firmware 4.2 build 4.2.7), Feeder ALN-072 (13.2 kV), north lot POI recloser and revenue meter RM-0629.
     - **Milestones on File:** ISA executed 09/12/2024; City of Wrenford Permit WEP-25-0317 final electrical approval issued 07/02/2025; CEL-2025-Q2 Inverters row 18 listing confirmed; on-site witness test WT-0629-01 passed 07/08/2025.
     - **Deficiencies Reconciled:** (a) Inverter-level SCADA telemetry mapping and RS-485 bus termination (`TCS-02 §6.1`, `ISA §7.2, Ex. B.3`); (b) RTU station service UPS backup duration of 5.5 h vs 8.0 h required (`TCS-02 §3.1/§3.3`, Drawing E-101 Rev C, Corvane OL-1500R data sheet); (c) Step-up transformer T-1 zero-sequence overvoltage / grounding review (`DPS-07 §4.4/§4.1`, Drawing E-101 Rev C).

3. **Deterministic Python Verification:**
   - Script `/filesystem/verify_work.py` was executed in bash, opening `/filesystem/Corwyn_PTO_Memo.docx` programmatically and verifying that all 14 mandatory constraints, exclusions, dates, and sign-offs passed deterministically with **exit code 0**.

---

### 2. Summary of Deliverables & Record Status

#### A. Formal Word Document (`/filesystem/Corwyn_PTO_Memo.docx`)
The formal P.E.-signed memorandum has been generated and saved at `/filesystem/Corwyn_PTO_Memo.docx`. It provides:
- **Clear Call:** Instructs Lena Kovalchuk to **HOLD** Permission to Operate and **NOT** issue PTO on 08/04/2025.
- **Express Exclusions:** Explicitly documents the four matters under separate review outside these records:
  1. Utility RTU and POI recloser installation, configuration, and commissioning tests (SCADA/EMS Engineering & Distribution Protection Engineering).
  2. POI recloser settings and protection coordination study (Distribution Protection Engineering).
  3. Site queue position (Meera Vellanki, Interconnection Studies).
  4. System impact study and conditions (Ivo Grantham, DER Planning Group).
- **Three Core Deficiencies:** Detailed technical breakdowns of what each deficiency is, what governing standard/contract clause it rests on, what must be done and by whom (Corwyn Realty Partners, Brantley Electric, SCADA/EMS Engineering, and Distribution Protection Engineering), and why none can be completed prior to 08/04/2025.
- **Comprehensive Action Matrix & Projected Timeline:** A structured settlement matrix and forward schedule projecting target clearance in late September 2025 (target revised PTO window: **09/22/2025 – 10/03/2025**).
- **Formal Sign-off:** Concludes with `/s/ Reviewing Engineer, P.E.`, Alleron License #PE-18492.

#### B. OpenProject Work Package (#47)
Work Package #47 was created in OpenProject under project **DER Program Backlog Review** (Project ID: 3):
- **Subject:** `Corwyn Office Complex PV (PXA-2023-0629) — PTO Determination and Required Settlement Items`
- **Type:** Task | **Priority:** High | **Status:** New | **Assignee:** Lena Kovalchuk | **Start Date:** 2025-07-14 | **Due Date:** 2025-08-15
- **Content:** Complete technical record documenting the PTO refusal determination, the four excluded matters, the itemized settlement actions required of Corwyn Realty Partners and utility groups, and the projected path to energization.