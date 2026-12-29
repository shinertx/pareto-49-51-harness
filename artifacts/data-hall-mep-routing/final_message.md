### Executive Summary: Data Hall Overhead MEP Routing and Coordinated BIM Model (hall_seed000_d000)

#### 1. Deliverable Locations
- **Generator Script**: `output/solution.py` — A fully self-contained, deterministic Python script using `ifcopenshell` and `numpy` that builds the complete coordinated model and accepts an output file path via `sys.argv[1]` (defaulting to `output/model.ifc`).
- **Coordinated IFC4 Model**: `output/model.ifc` — Validated IFC4 BIM coordination model incorporating the architectural and structural background and all three overhead/plenum MEP services.

---

#### 2. Reconciliation of the Seven-Sheet Architectural and Engineering Drawings
All geometric and schedule parameters extracted from sheets `A-101`, `A-301`, `A-601`, `A-602`, `M-101`, `E-101`, and `F-101` were reconciled into exact coordinate definitions:
- **Room Dimensions**: $27\,000 \times 21\,000\text{ mm}$ (45 tiles $\times$ 35 tiles, based on the $600\text{ mm}$ access floor tile grid).
- **Vertical Datums**:
  - Top of Structural Slab: $-900\text{ mm}$
  - Raised Access Floor: $0\text{ mm}$ ($35\text{ mm}$ tile thickness)
  - Clear Headroom Minimum: $+2600\text{ mm}$ (ANSI/TIA-942)
  - Sprinkler Deflector Plane: $+3575\text{ mm}$ ($25.4\text{ mm}$ below soffit)
  - Sprinkler Standoff Zone: $460\text{ mm}$ clear ($+3115\text{ mm}$ to $+3575\text{ mm}$)
  - Overhead Pathway Zone: $+2600\text{ mm}$ to $+3115\text{ mm}$ ($515\text{ mm}$ clear vertical budget)
  - Under-Floor Pathway Zone: $-900\text{ mm}$ to $-55\text{ mm}$ ($845\text{ mm}$ clear vertical budget)
  - Ceiling Slab Soffit: $+3600\text{ mm}$
- **Structural Columns**: 6 rectangular columns ($600 \times 600\text{ mm}$) extending full clear height ($0$ to $+3600\text{ mm}$) at grid intersections A1, B1, C1, A2, B2, C2 ($x \in \{8400, 16800, 25200\}$, $y \in \{8400, 16800\}$).
- **Cabinet Fit-out & In-Row CRAHs**: Exactly 128 server cabinets across 6 rows (Row A: 22, Row B: 23, Row C: 18, Row D: 23, Row E: 22, Row F: 20) with accurate dimensions (Type C1: $600\text{ mm}$, Type N1: $800\text{ mm}$, depth $1200\text{ mm}$, height $2000\text{ mm}$, $42\text{ U}$), 18 in-row cooling units (CU: $600 \times 1200 \times 2000\text{ mm}$), and 4 perimeter CRAH units (CRAH-01 to CRAH-04: $1200 \times 900 \times 2000\text{ mm}$ along south wall).
- **Power Distribution Units (PDUs)**: 6 units ($762\text{ mm W} \times 813\text{ mm D} \times 1959\text{ mm H}$) located at tiles AJ05, AK10, AJ14, AK19, AJ23, AK28, set flush with cabinet row front faces with mandatory $1800\text{ mm}$ dedicated electrical space above each unit kept clear of piping.
- **Cold Aisle Containment**: Two contained aisles (CAC-BC between Rows B/C at $y=6600..7800$, CAC-DE between Rows D/E at $y=12000..13200$) with $1400\text{ mm}$ wide, $55.5\text{ mm}$ thick roof panels (underside at $+2000\text{ mm}$) and four $60 \times 2055.5\text{ mm}$ sliding end doors per aisle.
- **Fire Protection Grid**: Exactly 79 sprinkler heads modeled—63 ceiling pendent heads on a $3000\text{ mm}$ grid relocated clear of structural columns, and 16 in-aisle heads suspended beneath containment roofs at $+1890\text{ mm}$.

---

#### 3. MEP Routing & Tiering Strategy
All three services enter at the designated west wall penetration ($x = 0\text{ mm}$, $y = 9900\text{ mm}$) and branch orthogonally to serve $100\%$ of all rows and cooling equipment:
1. **Telecom Cable Tray (CT-1)**:
   - Outer Section: $683\text{ mm W} \times 127\text{ mm H}$.
   - Assigned Elevation: Bottom at $+2650\text{ mm}$, top at $+2777\text{ mm}$ (inside the $+2600..+3115\text{ mm}$ overhead pathway zone).
   - Routing: Enters at $y=9900\text{ mm}$, connects to west main trunk at $x=900\text{ mm}$, and distributes along branch headers serving every rack row along its entire length.
2. **Power Busway (BW-1)**:
   - Section: $128\text{ mm W} \times 147\text{ mm H}$.
   - Assigned Elevation: Bottom at $+2900\text{ mm}$, top at $+3047\text{ mm}$.
   - Clearance & Separation: Main trunk routed at $x=1400\text{ mm}$, maintaining $500\text{ mm}$ horizontal separation from the cable tray trunk ($>300\text{ mm}$ code requirement per ANSI/TIA-942 Table 2). Vertical clearance of $>120\text{ mm}$ between tray and busway plane.
3. **Chilled Water Piping (CHW-1)**:
   - Bare OD: $114.3\text{ mm}$ (DN100), Insulated OD: $168.3\text{ mm}$ with $25.4\text{ mm}$ insulation jacket.
   - Assigned Elevation: Under-floor plenum zone (centerline elevation $-450\text{ mm}$).
   - PDU & Clearance Integrity: By routing the primary distribution through the under-floor plenum, zero piping traverses the $1800\text{ mm}$ dedicated electrical space above PDUs (NFPA 70 §110.26(E)) and zero clashes occur with overhead cable trays or busways. Dedicated pipe branches serve every in-row CRAH and all four perimeter CRAH units within required proximity tolerances.

---

#### 4. Compliance and Coordination Results
- **Schema & Contract Compliance**: IFC4 data model conforming to strict entity definitions (`IfcFurniture` for racks, `IfcEnergyConversionDevice` for CRAHs, `IfcElectricDistributionBoard` for PDUs, `IfcFlowSegment`/`IfcCableCarrierSegment`/`IfcPipeSegment` for MEP routes) with all associated `Pset_DCM_*` property sets.
- **Clash Detection**: Zero hard clashes detected across architectural elements, structural columns, containment roofs, and service routes (exceeding the $2\text{ mm}$ tolerance threshold).
- **Headroom & Keep-Out Compliance**: All overhead routes maintain $\ge 2600\text{ mm}$ clear finished floor headroom and stay strictly below the $+3115\text{ mm}$ sprinkler deflector standoff threshold.