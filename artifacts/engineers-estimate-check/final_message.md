### 49/51 Contrarian Engineering Audit Summary

1. **Tightest 49/51 Engineering Assumption Identified & Stress-Tested:**
   - **Riprap Quantification (Item 2.42) vs. Spillway Apron (Detail on C-9) vs. Outfall Invert Protection (Note on C-6 & C-9):** Sheet C-9 explicitly dimensions a 15′ × 20′ (33.33 SY) grouted riprap apron at the emergency spillway toe. However, Sheet C-6 Note 5 and Sheet C-9 Note mandate unquantified riprap protection at the 30-inch outfall pipe invert per Clark County Standard Drawing SD-402 without fixed stationing or dimensions. Under the governing instruction (*"Where the plans give no dimension or stationing for a line item already in the estimate, the quantity already carried stands"*), reducing Item 2.42 from 500 SY to 33.33 SY would prematurely de-bond required outfall erosion protection. The carried 500 SY ($43,000.00) was therefore preserved in the subtotal.
   - **Missing 30-inch RCP Outfall Reach (Item 2.03):** Verified from Sheets C-6 and C-9 (Detail 3). Detail 3 specifies the 30″ RCP connecting the basin outlet control headwall (invert 2,851.00′) to the existing Phase 2 stub (invert 2,850.75′) at a slope of 0.25% (0.0025 ft/ft). Physical reach length is $(2,851.00′ - 2,850.75′) / 0.0025 = 100.0\text{ LF}$. Sched. Item 2.03 publishes $138.00/LF, adding exactly **$13,800.00**.
   - **Line A Trunk Pipe Lengths:** Reaches from `DSR_Ph3_StormDrain_HGL.xlsx` (Pipe Schedule tab) were checked against Sheet C-8 stationing and rounded to the next whole foot per instructions:
     - 36″ RCP: STA 0+00.00 to 8+69.58 = 869.58 LF $\rightarrow$ **870 LF** (carried stands).
     - 48″ RCP: STA 8+69.58 to 15+56.09 = 686.51 LF $\rightarrow$ **687 LF** (carried stands).
     - 60″ RCP: STA 15+56.09 to 26+49.65 (1,093.56 LF) + Reach 14 Line B (240.00 LF) = 1,333.56 LF $\rightarrow$ **1,334 LF** (carried stands).
   - **Flagged Items Rule:** Articulated Concrete Block (ACB, 12″×18″) on the spillway weir crest, 6″ aggregate base maintenance access ramp, and 12′ chain-link vehicle swing gate are shown on Sheets C-6 and C-9 but lack matching Section 2 unit prices in the published schedule. Per ground rules, they are flagged and their costs remain carried in the subtotal under related earthwork, fencing, and outlet allowances ($0.00 additional extension).

2. **Cross-Document Consistency & Deterministic Verification:**
   - Ran `final_contrarian_audit.py` in bash (`exit code 0`), re-generating and programmatically reopening `/filesystem/Correspondence/Client/Memo_to_Callaway_2026-10-31.docx`.
   - Verified zero schema/formatting errors, 100% hard constraint satisfaction, exact matching of all arithmetic extensions, and cross-document reconciliation against `DSR_Ph3_Engineers_Estimate.xlsx`, `DSR_Ph3_Improvement_Plans_C1-C9.pdf` (Sheets C-6, C-8, C-9), and `DSR_Ph3_StormDrain_HGL.xlsx`.

---

### Final Deliverable & Key Results

- **Deliverable Path:** `/filesystem/Correspondence/Client/Memo_to_Callaway_2026-10-31.docx`
- **Addressee:** Callaway Land Partners (Attn: Garrett Nokes, Vice President, Land Development)
- **Signatory:** Jonathan R. Kessler, PE, Principal-in-Charge, Sundial Engineering & Survey (Nevada PE No. 14203)
- **Date:** October 31, 2026
- **Corrected Section 2 Subtotal:** **$1,290,734.00** *(Original: $1,276,934.00; Net adjustment: +$13,800.00)*
- **Reconciled Construction Subtotal (Sections 1–8):** **$4,870,365.75** *(Original: $4,856,565.75)*
- **Total Unrounded Estimate (including Section 9 Allowances):** **$5,370,365.75**
- **Revised Rounded Bond Figure:** **$5,371,000.00** *(Original: $5,357,000.00; rounded up to the next $1,000 per Sched. Sec. 12.02)*