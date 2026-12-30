Delivered **`submission/model.ifc`** (11,229 bytes, ISO-10303-21 IFC4 STEP file, 187 entities, 43 unique 22-character IFC Base64 GUIDs) along with the reproducible pure-Python generator and checker scripts (`solver.py`, `optimize_and_build.py`).

### Deliverable Summary

**Buildings (`IfcBuilding` with `IfcExtrudedAreaSolid` footprints, `IfcBuildingStorey` entities, and `DCD_Layout` property sets):**

| ID | Type | Phase | Footprint (m) | Area (m²) | Z-Range (m) | Storeys / Elevations (m) | GFA (m²) |
|---|---|---:|---|---:|---|---|---:|
| `DH_P1` | `data_hall` | 1 | `x=[166, 242], y=[178, 238]` (aspect 1.27) | 4,560.0 | `[0.0, 10.0]` | 2 / `[0.0, 5.0]` | 9,120.0 |
| `DH_P2` | `data_hall` | 2 | `x=[64, 140], y=[200, 260]` (aspect 1.27) | 4,560.0 | `[0.0, 10.0]` | 2 / `[0.0, 5.0]` | 9,120.0 |
| `SUB` | `substation` | 1 | `x=[266, 300], y=[178, 209]` | 1,054.0 | `[0.0, 6.0]` | 1 / `[0.0]` | 1,054.0 |
| `GEN` | `generator_yard` | 1 | `x=[274, 301], y=[240, 260]` | 540.0 | `[0.0, 3.0]` | 1 / `[0.0]` | 540.0 |
| `CTP` | `cooling_plant` | 1 | `x=[196, 238], y=[242, 262]` | 840.0 | `[0.0, 4.0]` | 1 / `[0.0]` | 840.0 |
| `BRM` | `berm` | 1 | `x=[260, 300], y=[213, 224]` | 440.0 | `[0.0, 10.0]` | 1 / `[0.0]` | 440.0 |
| `RET` | `stormwater_retention` | 1 | `x=[210, 260], y=[8, 48]` | 2,000.0 | `[-0.3, 0.0]` | 1 / `[0.0]` | 2,000.0 |

**Networks & Graph (`DCD_Networks` JSON property set on `IfcSite`):**
- **Roads (`width_m = 6.0`):** single south-frontage entrance at `(180, 0)` routed up the center of the upland corridor between `WET1` and `WET2` (`rd_p1` Phase 1 = `325.0 m`, `rd_p2` Phase 2 = `125.0 m`, total = `450.0 m`). Minimum centerline clearance to raw wetlands is `12.00 m` (exceeding `8.0 m` buffer + `3.0 m` half-width).
- **Medium-voltage power:** `mv_p1_entry` (`73.5 m`, Phase 1), `mv_p1_dh1` (`25.5 m`, Phase 1), `mv_p2_dh2` (`187.5 m`, Phase 2); total = `286.5 m`. All three lines join at `(265.0, 176.5)` (`0.0 m` join error, `1.5 m` outside `SUB`), terminate within `1.0 m` of `DH_P1`/`DH_P2` and `0.0 m` of `UTIL_PWR (320, 195)`, and never enter any building footprint.
- **Graph:** 9 nodes (`DH_P1`, `DH_P2`, `SUB`, `GEN`, `CTP`, `BRM`, `RET`, `GATE`, `UTIL_PWR`) and 8 typed edges (`utility_feed`, `power_feed`, and `vehicle_access`).

### Verification Results (Parsed Directly from `submission/model.ifc`)

- **IFC4 / Schema / Semantic gates:** Passed (valid ISO-10303-21 STEP, `FILE_SCHEMA(('IFC4'))`, SI `METRE` length unit, unique entity IDs and GUIDs, zero dangling references, zero `BoundingBox` representations, closed CCW `IfcPolyline` extruded profiles, `RET` top at `z = 0.0`, exact storey elevations and `GrossFloorAreaM2` agreement).
- **Lot coverage (2.5):** `11,554.0 / 89,600 = 12.90%` (limit `15.1%`).
- **Heights & GFA (2.2, A.1, A.3–A.5):** Max structure height `10.0 m ≤ 13.8 m`; data halls `2` storeys × `5.0 m` floor-to-floor (`∈ [3.2, 5.5] m`), GFA `9,120.0 m² ≥ 7,200 m²`.
- **Setbacks & Wetland buffers (2.3, 4.1, 4.4):** All non-exempt buildings `≥ 18.0 m` from lot lines; minimum building clearance to raw wetlands `9.49 m` (`RET` to `WET2`) and `10.00 m` (`DH_P1` to `WET1`), exceeding `8.0 m`.
- **Hazard separation (3.2, Schedule B):** `GEN` to `DH_P1` = `32.06 m`, `GEN` to `SUB` = `31.00 m`, `GEN` to `CTP` = `36.00 m` (all `≥ 28.0 m`).
- **Apparatus access (3.1, 3.3, Schedule C):** Single frontage entrance at `(180, 0)`, continuous road network, every occupied and hazardous building within `14.00 m` (`≤ 18.0 m`).
- **Stormwater retention (4.2):** `RET = 2,000.0 m²` vs. required `1,055.4 m²` (Phase 1) and `1,682.0 m²` (Full build-out).
- **Cost caps (6.4, 7.1):**
  - Phase 1: `99.0 + 0.3 × 325.0 = 196.50` (`≤ 314.0`).
  - Full build-out: `286.5 + 0.3 × 450.0 = 421.50` (`≤ 473.0`).
- **Acoustics & Visual screening (5.1, 5.2, A.2, A.6):**
  - Phase 1: `R1 = 36.34 dB(A)`, `R2 = 36.63 dB(A)` (`≤ 42.35 dB(A)`).
  - Full build-out: `R1 = 37.03 dB(A)`, `R2 = 36.86 dB(A)` (`≤ 42.35 dB(A)`), unchanged even under a stress check ignoring `BRM`.
  - All 5 sampled points of `GEN` (4 corners + centroid) at `z = 0..3 m` are blocked from both `R1` and `R2` (eye height `1.7 m`) by Phase 1 structures (`DH_P1` screens `R1`; `SUB` and `BRM` screen `R2`).
- **Total errors:** `0` across both Phase 1 standalone and full build-out.