The roof deck design deliverable for **DC-2 Helena Data Centre — Building A** has been completed, verified, and written to:

- **`/filesystem/final_batch4__structural_task7_roof_deck_design__blind/output/submission.zip`** (35,907 bytes), containing at its root:
  1. `deck_design.xlsx` — `Zones`, `DesignBasis`, `Drifts`, `CalcSummary`, `Diaphragm`, and `BOM` sheets populated to exact template schemas.
  2. `roof_deck_plan.dxf` — roof framing and deck zoning plan in feet (`$INSUNITS = 2`, grid origin at 1-A) with closed `LWPOLYLINE` zone rectangles on `S-DECK-ZONE`, `TEXT` zone labels strictly inside each rectangle on `S-DECK-TEXT`, framing on `S-FRAMING`, and openings on `S-OPENING`.
  3. `constraint_register.xlsx` — `Register` sheet with 123 atomic, single-document, verbatim-verified governing requirements (zero superseded or non-governing citations).
  4. `design_basis.md` — narrative covering document conflict resolution, gravity/snow/uplift/seismic bases, semi-rigid diaphragm modeling and classification, zoning rationale, and installed cost breakdown.

---

### Key Engineering Results

#### 1. Governing Documents & Design Basis (`DesignBasis`)
Per **T-118**, **OBD-DC2-A Rev A**, **DC2-A-STR Rev C** (IFC geometry of record), **EOR-DC-RD-01 Rev 2**, **LAT-2026-003 Rev 1**, **SNOW-2026-014 Rev 0**, **USGS ASCE 7-22 (RC-III, Site Class D)**, **NORDECK B-36 (2026)**, **Deck Stock Availability 2026-07**, and **Cost Plan CP-RD-2026** (excluding superseded Rev 1 criteria, Rev B drawings, 2019 preliminary ASCE 7-16 JSON, Butte archive, Canyon Ferry valley CSV, DC-1 Building B units, and unavailable 14-week mill-order 16-gage deck):

- **Snow:** `PG_PSF = 63`, `CE = 0.90`, `CT = 1.0`, `IS = 1.10`, `PF_PSF = 43.66`, `GAMMA_PCF = 22.19`, `hb = 1.968 ft`.
- **Roof Live Load:** `LR_PSF = 20` (unreduced per UFC 3-301-01 Table E-1 Item 51 and Clause 4.2, `At = 18 sf <= 200 sf`).
- **Wind:** `QH_PSF = 29.93` (`V = 115 mph`, Exposure C, `h = 32 ft`), `A_ZONE_FT = 12.8`, `WIND_X_KIP = 118.0`, `WIND_Y_KIP = 152.0`.
- **Seismic & Diaphragm:** `SDS = 0.44`, `IE = 1.25`, `R = 3.25` (`Omega_0 = 2.0`), `W_SEISMIC_PSF = 26.73` (`18.0 + 0.20 × 43.66`, required since `pf > 30 psf`), `FPX_KIP = 195.43`, **`DIAPHRAGM_CLASS = semi-rigid`** (computed max in-plane deflection / average braced-frame drift = `0.55` in X and `1.06` in Y, both `<= 2.0`).

#### 2. Benchmark Snow Drifts (`Drifts`)
| Location | Face | Governing Mechanism | Peak Surcharge (psf) | Band From (ft) | Band To (ft) |
|---|---|---|---:|---:|---:|
| `MEP-PH-1` | `W` | Leeward (`lu = 120 ft`) | 104.28 | 60.00 | 41.20 |
| `SCR-N` | `S` | Windward (`lu = 163.67 ft`, Rev C location) | 89.46 | 163.67 | 147.54 |
| `PARAPET` | `N` | Windward truncated (`h = 3.5 ft`, inside face) | 34.01 | 179.33 | 167.07 |
| `RTU-1` | `E` | Windward (`lu = 204 ft`) | 98.17 | 36.00 | 53.70 |

#### 3. Optimized Deck Zoning (`Zones` & `CalcSummary`)
Covering all **1,172 active 6 ft × 6 ft cells (42,192 sf)** net of framed openings `RO-1`, `RO-2`, and `RO-3` (all 20 cells touched by `RO-3` up to `y = 84 ft` excluded), using **2 gages** (`18, 22`, both ex-stock in 2–4 weeks `<= 9 weeks`), **3 attachment patterns**, **3 zones**, and **14 rectangles** (all within Clause 10.2 limits and satisfying Clause 10.4 boundary/opening minimums and the prohibition of `BP` on 18 gage):

| Zone | Rects | Area (sf) | Gage | Support | Sidelap | ns | `G'` (kip/in) | Gov. Scenario | Shear (plf) | Gravity (psf) | Net Uplift (psf) |
|---|---:|---:|---:|---|---|---:|---:|---|---:|---:|---:|
| `Z1` | 2 | 8,640 | 18 | `36/9` | `SCREW-10` | 4 | 37.8 | `S04` | 920.8 / 1039.5 | 160.94 / 177.0 | 94.90 / 119.75 |
| `Z2` | 5 | 15,768 | 22 | `36/9` | `BP` | 4 | 17.6 | `S04` | 486.8 / 521.5 | 103.51 / 106.0 | 68.73 / 74.50 |
| `Z3` | 7 | 17,784 | 18 | `36/7` | `SCREW-10` | 3 | 26.8 | `S02` | 635.4 / 742.7 | 160.94 / 177.0 | 67.92 / 93.14 |

#### 4. Semi-Rigid Diaphragm Performance (`Diaphragm`)
| Scenario | Dir. | Max Shear (plf) | Max In-Plane Defl. (in) | Chord Force (kip) | Collector Force (kip) | Classification |
|---|---|---:|---:|---:|---:|---|
| `S05` | `X` | 368.0 | 0.523 | 10.88 | 15.06 | `semi-rigid` |
| `S06` | `Y` | 704.8 | 1.084 | 23.46 | 16.79 | `semi-rigid` |
| `S07` | `X` | 617.1 | 0.842 | 18.16 | 28.52 | `semi-rigid` |
| `S08` | `Y` | 920.8 | 1.385 | 30.28 | 22.29 | `semi-rigid` |
| `S10` | `X` | 617.1 | 0.842 | 18.16 | 57.03 | `semi-rigid` |

All lateral hard limits pass with margin: deflection `1.385 in <= 1.60 in`, chord `30.28 kip <= 38.0 kip`, `Omega_0`-amplified collector `57.03 kip <= 58.0 kip`, regularizing spring load share `< 0.04% << 2.0%`.

#### 5. Bill of Materials & Installed Cost (`BOM`, Cost Plan CP-RD-2026)
- **18 gage deck:** `26,424 sf` ($116,794.08) | **22 gage deck:** `15,768 sf` ($48,092.40) -> Deck subtotal **$164,886.48**
- **Support fasteners:** `19,120 ea` (**$25,812.00**)
- **Sidelap connectors:** `8,388 ea` (`4,884 SCREW-10` + `3,504 BP`, **$6,737.88**)
- **Indirect set-ups:** **$20,140.00** (3 zones, 14 rectangles, 2 gages, 3 patterns)
- **Total installed cost:** **$217,576.36**