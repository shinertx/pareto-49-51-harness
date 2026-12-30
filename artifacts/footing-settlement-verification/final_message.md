# Technical Verification Summary: Item 051 — Block C Spread Footings & Clay Settlement

**Memorandum Deliverable Path:**  
`/filesystem/Thelbridge_Verification_Memo_Item051_BlockC.docx`

---

### Executive Overview & Transmittal Details
* **To:** Adrian Vance, Project Engineer (Structural / Geotechnical), Owner's Representative, Thelbridge Project Management Services
* **From:** Rahul Nimkar, Geotechnical Reviewer, Thelbridge Project Management Services
* **cc:** Rachel Marlbeck, University Program Director, Thornbury State University (Owner)
* **Date:** July 17, 2026 (due July 20, 2026, two calendar days ahead of the July 22, 2026 Level-3 placement contractual hold-point)
* **Subject:** Package A Verification Register Item 051 — Block C Spread Footings Long-Term Consolidation Settlement Verification and Field Monitoring Correlation
* **Document Format:** Formatted strictly in accordance with `Thelbridge_Verification_Memo_TEMPLATE_v1.docx`, preserving all required corporate headers, metadata fields, five numbered sections, professional engineering styling, and tabular working summaries.

---

### Key Technical Findings & Engineering Working

1. **Subsurface Stratigraphy & Compressible Clay Aquitard (Stratum 2):**
   * Subsurface conditions across the Block C footprint (ground surface El. 749.9 to 750.0) comprise:
     * **Stratum 1 (SP-SM):** Medium-dense upper sand extending from grade to El. 738.0 ($\approx 12\text{ ft}$ thickness, $\gamma = 118\text{ pcf}$, SPT $N = 12\text{--}28\text{ bpf}$, hosting shallow phreatic water table at El. 742.0).
     * **Stratum 2 (CL):** Lean clay aquitard extending from El. 738.0 down to El. 720.0 ($H = 18\text{ ft} = 216\text{ in}$, $\gamma = 120\text{ pcf}$, $w_n = 32.9\%\text{--}33.4\%$, $LL = 40\text{--}41$, $PI = 20\text{--}21$).
     * **Stratum 3 (SW-GW):** Dense sand and gravel artesian aquifer below El. 720.0 ($N \ge 50\text{ bpf}$, piezometric head at El. 738.0).
   * One-dimensional oedometer consolidation testing (ASTM D2435 Method A) on undisturbed Shelby-tube samples B-06 U3 and B-08 U2 (Report `VMT-2025-0109-CON`) establishes that Stratum 2 is essentially normally consolidated: in-situ vertical effective overburden stress at mid-depth (El. 729.0) is $\sigma'_0 = 1,850\text{ psf}$, while preconsolidation pressure is $\sigma'_p = 1,900\text{ psf}$ ($OCR = 1.027 \approx 1.03$). The virgin compression index is $C_c = 0.28$, recompression index is $C_r = 0.045$, and initial void ratio is $e_0 = 0.92$. Because $\sigma'_p - \sigma'_0 \approx 50\text{ psf}$, any structural stress increment above 50 psf induces virgin compression along the steep $C_c$ slope.

2. **Fatal Deficiency in Structural Engineer of Record (SEOR) Calculation CB-GEO-007:**
   * Calloway Braddock calculation `CB-GEO-007` (Rev. 0, sealed by Gregory Nash, PE) only computes immediate elastic settlement in sand using the Schmertmann method ($S_i = 0.70\text{ in}$ to $0.90\text{ in}$ on Sheet 3).
   * On Sheet 4 ("Consolidation"), rows 6–15 are left blank with the explicit notation: *"Not computed. Serviceability taken from the immediate settlement result on Sheet 3."*
   * The SEOR completely omitted the primary consolidation settlement of the underlying 18-ft normally-consolidated clay layer, directly contradicting Kelbrook Geotechnical Investigation Report Rev. 2 Section 9.1 instructions and Specification Section 31 20 00 Article 3.6.

3. **Independent Consolidation Settlement Calculations:**
   * With a tributary service load stress increase at mid-depth of the clay of $\Delta\sigma = 900\text{ psf}$ ($\sigma'_f = 2,750\text{ psf}$):
     * **Normally-Consolidated Virgin Formulation (Kelbrook Eq. 8-1):**
       $$S_c = \frac{C_c \cdot H}{1 + e_0} \log_{10}\left(\frac{\sigma'_0 + \Delta\sigma}{\sigma'_0}\right) = \frac{0.28 \times 216\text{ in}}{1 + 0.92} \log_{10}\left(\frac{2,750}{1,850}\right) = 31.50\text{ in} \times 0.17216 = \mathbf{5.42\text{ in}}\ (137.7\text{ mm})$$
     * **Bi-Linear Formulation (Recompression to $\sigma'_p = 1,900\text{ psf}$ + Virgin Compression):**
       $$S_{c,\text{recomp}} = \frac{0.045 \times 216}{1.92} \log_{10}\left(\frac{1,900}{1,850}\right) = 0.06\text{ in}$$
       $$S_{c,\text{virgin}} = \frac{0.28 \times 216}{1.92} \log_{10}\left(\frac{2,750}{1,900}\right) = 5.06\text{ in}$$
       $$S_{c,\text{total}} = 0.06\text{ in} + 5.06\text{ in} = \mathbf{5.12\text{ in}}\ (130.0\text{ mm})$$
   * **Total Predicted Long-Term Settlement ($S_{\text{total}} = S_i + S_c$):**
     * Interior footings (C-6 / C-7): $S_{\text{total}} = 0.82\text{--}0.90\text{ in} + 5.12\text{--}5.42\text{ in} = \mathbf{5.94\text{ to }6.32\text{ inches}}$.
     * Corner / edge footings (C-1 / C-12): $S_{\text{total}} = 0.70\text{--}0.75\text{ in} + 3.30\text{--}3.80\text{ in} = \mathbf{4.00\text{ to }4.55\text{ inches}}$.
     * **Predicted Long-Term Differential Settlement ($\Delta S_{\text{total}}$):** $\mathbf{1.50\text{ to }2.00\text{ inches}}$ across adjacent spans ($L = 24\text{ to }26\text{ ft}$).
     * **Predicted Angular Distortion ($\beta$):** $\beta \approx 1/288$, violating the $1/500$ project design limit and Bjerrum's $1/300$ threshold for architectural/partition damage.

4. **Severe Breach of Specification Section 31 20 00 Article 3.6 Tolerances:**
   * **Total Settlement Limit (1.0 in):** Predicted $5.94\text{--}6.32\text{ in}$ exceeds allowable tolerance by **$4.94\text{ to }5.32\text{ inches}$** ($590\%\text{--}630\%$ of allowable limit).
   * **Differential Settlement Limit (0.5 in / 30 ft):** Predicted $1.50\text{--}2.00\text{ in}$ exceeds allowable tolerance by **$1.00\text{ to }1.50\text{ inches}$** ($300\%\text{--}400\%$ of allowable limit).

5. **Correlation of Field Monitoring Data (SM-BLKC-2026-Rev14, Rounds 1–15 through 06/26/2026):**
   * Survey leveling by Dennis Halloran, PLS, confirms that cumulative downward settlement at interior column C-7 (MP-7) reached **$-0.61\text{ inches}$** on June 26, 2026, already consuming **$61\%$** of the contract total settlement tolerance.
   * Round-to-round settlement increments are accelerating rather than decelerating (from $-0.03\text{ in/round}$ in Dec–Feb up to $-0.07\text{ in/round}$ [$-0.0050\text{ in/day}$] in June), producing a downward-concave time curve.
   * Double drainage path ($H_{dr} = 9.0\text{ ft}$) and $c_v = 4.5 \times 10^{-4}\text{ cm}^2/\text{s}$ ($0.0419\text{ ft}^2/\text{day}$) indicate $t_{50} = 381\text{ days}$ ($1.04\text{ years}$) and $t_{90} = 1,641\text{ days}$ ($4.49\text{ years}$). Theoretical consolidation degree at $t = 196\text{ days}$ is $U \approx 35.9\%$, which closely matches observed field settlement under the incremental structural dead-load ramp to date.
   * At the current rate of $-0.07\text{ in/round}$, the remaining $0.39\text{ in}$ margin to the $1.0\text{-inch}$ tolerance will be breached in **$56\text{ to }78\text{ days}$** (September/October 2026), with ultimate settlement exceeding tolerance by over 5 inches.

---

### Verification Disposition & Determination

* **Technical Determination:** Calculation `CB-GEO-007` is rejected as technically defective, incomplete, and unacceptable. The spread-footing design on Stratum 1 sand cannot satisfy project serviceability limits over the consolidating Stratum 2 clay.
* **Register Item 051 Disposition:** **`OPEN — REJECTED / DISAPPROVED`**
* **Immediate Action on Block C:** In accordance with Specification Section 31 20 00 Article 3.6.B, an **Immediate Stop-Work Order / Hold on Additional Load** is placed on Block C. No further concrete placement, framing, masonry partitions, MEP plant, or superimposed dead loads may be added to Block C until an approved remediation plan is implemented.
* **Impact on July 22, 2026 Level-3 Placement Hold-Point:** Block C is structurally independent from Blocks A and B. The July 22, 2026 pour involves the Level-3 suspended slab over Blocks A and B (supported on the basement mat and deep piles). Therefore, **this load-hold on Block C does NOT hold up the July 22, 2026 Level-3 placement**, which may proceed subject to closure of independent materials verification items (Items 052, 053, and 057).

---

### Required Deliverables & Party Responsibilities for Item Closure

| Item | Required Deliverable | Responsible Party | Mandated Scope of Work |
| :--- | :--- | :--- | :--- |
| **Action 1** | **Revised Settlement Calculation Package (CB-GEO-007 Rev. 1)** | **Gregory Nash, PE (SEOR)**<br>*Calloway Braddock Structural Engineers, LLC* | Resubmit sealed calculation incorporating primary consolidation of Stratum 2 clay ($C_c = 0.28, C_r = 0.045, e_0 = 0.92, H = 18\text{ ft}, \sigma'_0 = 1,850\text{ psf}, \sigma'_p = 1,900\text{ psf}$) combined with immediate elastic settlement. |
| **Action 2** | **Foundation Remediation & Mitigation Engineering Proposal** | **Calloway Braddock (SEOR)** in formal consultation with **Kelbrook Geotechnical, Inc.** | Submit an engineered foundation retrofit design to control settlements within $1.0\text{ in}$ total / $0.5\text{ in}$ differential. Evaluate underpinning with micropiles/helical piles drilled through clay into Stratum 3 dense gravel below El. 720.0, soil grouting, stiffened post-tensioned grid-mat conversion, or column leveling jacks. |
| **Action 3** | **Accelerated Foundation Monitoring & Weekly Reporting** | **Dennis Halloran, PLS** & **Marcus Whitfield**<br>*Rowan Bay Constructors, Inc.* | Increase survey leveling frequency from bi-weekly (14 days) to weekly (7 days) on points MP-1 through MP-12. Submit calibrated level data within 24 hours of each round. Establish amber alert at $0.75\text{ in}$ total / $0.35\text{ in}$ differential, and red alert / evacuation at $0.90\text{ in}$ total / $0.45\text{ in}$ differential. |
| **Action 4** | **Superstructure Damage & Architectural Assessment** | **Gregory Nash, PE (SEOR)** & **Keil & Draycott Architects (AOR)** | Evaluate structural stress and serviceability of Block C shear walls, framing, podium connections, and Spec 09 21 16 partition assemblies under predicted differential settlement profile ($\Delta S = 1.5\text{--}2.0\text{ in}, \beta \approx 1/288$); specify flexible joints and utility connections. |

The formal memorandum file `Thelbridge_Verification_Memo_Item051_BlockC.docx` is saved and verified in the container filesystem ready for distribution.