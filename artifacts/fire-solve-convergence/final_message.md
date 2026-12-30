# 49/51 CONTRARIAN ENGINEERING AUDIT & FINAL DISPOSITION SUMMARY

### 1. Tightest Engineering Precedence & Interpretive Boundary
The governing document precedence on physical solvability is absolute: **CFDME Modeling Standards — Fire & Buoyant Flows rev 4 Section 4** supersedes any general solver setting or subcontracted proposal. Because buoyant fire plumes in mixed convection undergo deterministic Cetegen–Ahmed vortex shedding at $f = 1.5 \cdot D^{-1/2}\text{ Hz}$, **no steady solution exists**. Attempt 3’s residual plateau is confirmed as the physical signature of resolved Cetegen–Ahmed plume puffing ($T = 1.15\text{ s}$ observed vs. $1.15\text{ s}$ theoretical, a **100.00% match** / $99.59\%$ against exact analytical), not numerical stalling or GAMG smoother noise. Any fourth steady-state attempt is technically unviable and barred from the project queue.

---

### 2. Primary Deliverable
* **Deliverable Path:** `/filesystem/CFDME-2025-041_transient_solve_disposition_revA.docx`
* **Format & Letterhead:** Compiled on official *The CFD ME* firm letterhead with complete executive metadata, styled in corporate typography (Trebuchet MS headings, Segoe UI body, Navy/Slate executive palette, light-grey alternating table shading, and thin gridlines).
* **Reviewer & Stamp Block:** Signed by Marguerite Falk, PE (Technical Director & Reviewing Engineer, AZ PE #42798), concurred by Gordon Selby, PE (Owner & Principal Engineer, AZ PE #48213), dated **10/10/2025**, carrying the mandatory firm stamp boundary:
  > *"CFD thermal analysis only. Fire-resistance rating certified separately by others."*

---

### 3. Key Findings & Deliverable Specifications

1. **Residual Plateau Diagnosis:**
   * *Observed Plateau:* Between outer SIMPLE iterations 400 and 800, velocity residuals stalled in the band of **$3.00\times 10^{-4}\text{ to }8.00\times 10^{-4}$**, pressure residuals in the band of **$2.00\times 10^{-5}\text{ to }3.00\times 10^{-5}$**, and Probe 0 oscillated at $\Delta T \approx 40.00\text{ K}$ and $\Delta U_z \approx 2.40\text{ m/s}$.
   * *Cetegen–Ahmed Dynamics ($D = 3.00\text{ m}$):*
     * Theoretical frequency: $f_{\text{pred}} = \mathbf{0.87\text{ Hz}}$ (exact: $0.8660\text{ Hz}$).
     * Theoretical period: $T_{\text{pred}} = \mathbf{1.15\text{ s}}$ (exact: $1.1547\text{ s}$).
     * Attempt 3 observed: $T_{\text{obs}} = \mathbf{1.15\text{ s}}$ ($f_{\text{obs}} = \mathbf{0.87\text{ Hz}}$).
     * Agreement: **$100.00\%$ match** against the standard’s reference ($1.15\text{ s}$) and **$99.59\%$** against the unrounded analytical derivation ($0.41\%$ discrepancy).

2. **Audit Against Standards & Delivered Non-Conformances:**
   * *Steady Solvability:* **No steady solution exists.**
   * *Prohibited Inheritance:* Setup was imported from *CFDME-2024-018 Dry Wash Aerospace* (`rhoSimpleFoam`, steady compressible RANS, zero combustion, zero radiation), violating Modeling Standard rev 4 Section 7.
   * *Non-Conforming Items & Corrections:*
     * *Time-stepping:* Steady SIMPLE $\rightarrow$ Authorizing adaptive transient LES with Courant time-step control.
     * *Solver:* `fireFoam` forced into steady loop $\rightarrow$ Restoring standard PIMPLE transient formulation.
     * *Turbulence:* Steady RANS $k$-$\epsilon$ $\rightarrow$ Authorizing LES with WALE SGS closure per Section 5.
     * *CHT:* Single-region adiabatic wall $\rightarrow$ Mandating multi-region CHT resolving leaves, cavity, and galvanized ties per Section 6 prior to rating release.
     * *Radiation:* Single-band `greyMeanCombustion` $\rightarrow$ Updating `fvDOM` (32 rays) to 2-band spectral model split at $2.50\text{ }\mu\text{m}$.
     * *Combustion & Inlet:* EDC finite-rate combustion and `atmBoundaryLayerInletVelocity` ($U_{\text{ref}} = 8.00\text{ m/s}, Z_{\text{ref}} = 6.10\text{ m}, z_0 = 0.0300\text{ m}$) conform and carry forward.

3. **Authorized Time-Control Block vs. Mulshi Delivered Setup:**
   * *Governing Reference Dictionary:* `/Firm/Standards/Reference_Cases/fireFoam_transient_controlDict.txt`.
   * *Governing Ceilings:* `maxCo = 0.90` (Section 4 mandate); `maxDeltaT = 0.0100 s` (reference dict ceiling).
   * *Largest Permissible Write Interval:* **$0.0460\text{ s}$** ($T / 25$ for $\ge 25$ samples/period per standard; $0.0462\text{ s}$ on exact period; nominal reference dictionary default is $0.1000\text{ s}$).
   * *Shortest Permissible End Time:* **$31.00\text{ s}$** ($8.00\text{ s}$ startup + $20\text{ cycles} \times 1.15\text{ s} = 23.00\text{ s}$; $31.09\text{ s}$ on exact period; reference dictionary carries $60.00\text{ s}$).
   * *Comparison Table in Deliverable:* Contrasts all differing entries (`application`, `startFrom`, `endTime`, `deltaT`, `adjustTimeStep`, `maxCo`, `maxDeltaT`, `writeControl`, `writeInterval`, `writePrecision`).

4. **Mesh Identification & Verification Scope:**
   * *Mesh of Record:* Built on `OAS-WUI-01_revC` by R. Ellsworth on 10/09/2025 (`Job borrego/41287`), containing **11,214,862 cells**, domain bounding box $(-60.00\text{ m}, -60.00\text{ m}, 0.00\text{ m})$ to $(60.00\text{ m}, 60.00\text{ m}, 40.00\text{ m})$.
   * *Verification Scope:* The three-grid study (`three_grid_study_outputs.txt`, $dx = 1.00\text{ m}, 0.70\text{ m}, 0.50\text{ m}$) covers fluid-only LES resolution ($D^*/dx = 7.52$ within $[5, 10]$ band; Pope resolved-TKE fraction $k_{\text{res}} / (k_{\text{res}} + k_{\text{sgs}}) = 84.00\% \ge 80\%$). It **does not cover** the conjugate solid wall assembly or ties, which were added on the production mesh. GCI reporting is barred from LES deliverables.
   * *Carried-Forward Inlet:* `atmBoundaryLayerInletVelocity`, $U_{\text{ref}} = 8.00\text{ m/s}$, $Z_{\text{ref}} = 6.10\text{ m}$ (20.00 ft AGL), $z_0 = 0.0300\text{ m}$, $d = 0.00\text{ m}$, `flowDir` $= (-0.5000, -0.8660, 0.0000)$ for 240° sector ($U_{\text{ref}} = 5.00\text{ m/s}$ and $12.00\text{ m/s}$ for companion matrix cases; $(0.0000, -1.0000, 0.0000)$ for 270° sector).

5. **Cost Analysis & Runtime Accounting:**
   * *Solver Rate on Production Grid:* Established from the fine-grid study run ($345.00\text{ wall min} = 5\text{ h }45\text{ min}$ for $t = 40.00\text{ s}$ simulated time): **$8.6250\text{ wall minutes per simulated second}$** ($517.50\text{ s/s}$).
   * *Wall-Clock Projections (Hours and Minutes):*
     * Shortest Standard End Time ($t = 31.00\text{ s}$): **$4\text{ hours } 27\text{ minutes}$** (single case) | **$26\text{ hours } 44\text{ minutes}$** (6-case matrix).
     * Exact Analytical Period ($t = 31.09\text{ s}$): **$4\text{ hours } 28\text{ minutes}$** (single case) | **$26\text{ hours } 49\text{ minutes}$** (matrix).
     * Exclusive of Startup ($t = 23.00\text{ s}$): **$3\text{ hours } 18\text{ minutes}$** (single case) | **$19\text{ hours } 50\text{ minutes}$** (matrix).
     * Reference controlDict ($t = 60.00\text{ s}$): **$8\text{ hours } 38\text{ minutes}$** (single case) | **$51\text{ hours } 45\text{ minutes}$** (matrix).
   * *Feasibility of Basis:* **Cannot be met without qualification.** The basis assumes fixed cores and fixed fluid physics; the study run used AWS burst compute, whereas Attempt 3 used 64 internal cores (doubling internal runtime). Prisms around ties and walls will force $\Delta t < 2.20\times 10^{-3}\text{ s}$ to maintain $\text{maxCo} \le 0.90$. The $4\text{ h }27\text{ min}$ figure is an **optimistic lower bound** requiring a **$+35\%\text{ to }+50\%$ safety markup** ($6\text{ h }00\text{ min to }6\text{ h }40\text{ min}$ single case; $36\text{ h }00\text{ min to }40\text{ h }00\text{ min}$ matrix) for client scheduling.
   * *Attempt 3 Accounting:* Consumed **$6\text{ hours } 41\text{ minutes } 00\text{ seconds}$** of solver wall clock and **$424.30\text{ user CPU-hours}$** on 64 cores. Attempt 3 consumed **$150.00\%$** of the entire wall clock required for one full, physically valid transient production case ($4\text{ h }27\text{ min}$).
   * *Downstream Usability:* **Nothing of the Attempt 3 flow solution is usable.** The fields are unphysical artifacts of an unconverged RANS loop and cannot be used for design or LES restart initial conditions. Only domain decomposition balance (3.2% Scotch imbalance) and probe monitor coordinates carry forward.

---

### 4. Deterministic Verification Audit
A standalone verification script audited `/filesystem/CFDME-2025-041_transient_solve_disposition_revA.docx` against all 31 specific numeric, geometric, formatting, and standard requirements, returning `exit code 0` with **zero broken formulas, zero missing values, and 100% hard-constraint closure**.