#!/usr/bin/env python3
"""
Meridian Data Center — Phase 1 — Data Hall 1 (MDC-2026-014)
IFC4 Coordinated Architectural Background & Overhead/Plenum MEP Routing Generator.

Self-contained, deterministic, headless script using only ifcopenshell (0.8.4) and numpy.
All dimensions and coordinates are baked in as literals reconciled from sheets
A-101, A-301, A-601, A-602, M-101, E-101, and F-101.

Usage:
    python3 output/solution.py [output_ifc_path]
Default output path: output/model.ifc
"""

import hashlib
import json
import math
import os
import sys
import numpy as np
import ifcopenshell
import ifcopenshell.api
import ifcopenshell.guid


# =============================================================================
# 1. LITERAL ENGINEERING DATA RECONCILED FROM DRAWINGS (ALL DIMENSIONS IN MM)
# =============================================================================

HALL_X = 27000.0
HALL_Y = 21000.0
TILE_MM = 600.0

# Vertical Datums (A-301, A-602)
Z_SLAB_TOP = -900.0
Z_SLAB_THK = 200.0
Z_ACCESS_FLOOR_TOP = 0.0
Z_ACCESS_FLOOR_THK = 35.0
Z_ACCESS_FLOOR_BOT = -35.0
Z_UNDERFLOOR_MAX_TOP = -55.0      # 20 mm clear below floor panel underside (ANSI/TIA-942-B 8.6.2)
Z_MIN_CLEAR_HEIGHT = 2600.0       # ANSI/TIA-942 minimum headroom
Z_CEILING_SOFFIT = 3600.0
Z_CEILING_THK = 200.0
Z_CEILING_DEFLECTOR = 3574.6      # 25.4 mm below soffit (A-301); A-602 rounds to +3575
SPRINKLER_STANDOFF = 460.0        # Keep clear below every deflector -> max overhead top <= 3114.6
Z_INAISLE_DEFLECTOR = 1890.0      # 110 mm below containment roof underside (+2000)

# Structural Grid & Columns (A-101, A-301): 6 columns, 600 x 600, Z = 0..3600
COL_SIZE = 600.0
COL_HEIGHT = 3600.0
COLUMNS = [
    ("COL-A1", "A-1", 8400.0, 8400.0),
    ("COL-B1", "B-1", 16800.0, 8400.0),
    ("COL-C1", "C-1", 25200.0, 8400.0),
    ("COL-A2", "A-2", 8400.0, 16800.0),
    ("COL-B2", "B-2", 16800.0, 16800.0),
    ("COL-C2", "C-2", 25200.0, 16800.0),
]

# Cabinet Rows & Bay Sequences (A-101, A-601)
# Common cross-aisle east edge = 11400 mm (A-101 Plan Note 5)
CROSS_AISLE_EAST_X = 11400.0
ROW_START_X = 1800.0  # Tile column D (index 3 * 600)
CAB_DEPTH = 1200.0
CAB_HEIGHT = 2000.0
CAB_RU = 42
CAB_KW = 8.0
CAB_LOAD_KG = 1363.0

BAY_WIDTHS = {
    "C1": 600.0,
    "N1": 800.0,
    "CU": 600.0,
    "SP": 600.0,
    "-600": 600.0,
}

ROW_SPECS = [
    (
        "A", 3000.0, "SOUTH",
        [("C1", 4), ("CU", 1), ("C1", 3), ("N1", 1), ("C1", 3), ("CU", 1),
         ("CA", 1), ("C1", 6), ("SP", 1), ("CU", 1), ("C1", 5)],
    ),
    (
        "B", 6000.0, "NORTH",
        [("C1", 4), ("CU", 1), ("C1", 5), ("N1", 2), ("CU", 1),
         ("CA", 1), ("C1", 7), ("SP", 1), ("CU", 1), ("C1", 5)],
    ),
    (
        "C", 8400.0, "SOUTH",
        [("C1", 3), ("CU", 1), ("C1", 6), ("-600", 2), ("CU", 1),
         ("CA", 1), ("N1", 1), ("C1", 4), ("CU", 1), ("SP", 1), ("C1", 1), ("-600", 2), ("C1", 3)],
    ),
    (
        "D", 11400.0, "NORTH",
        [("C1", 4), ("CU", 1), ("C1", 3), ("N1", 2), ("C1", 2), ("CU", 1),
         ("CA", 1), ("C1", 7), ("SP", 1), ("CU", 1), ("C1", 5)],
    ),
    (
        "E", 13800.0, "SOUTH",
        [("C1", 4), ("CU", 1), ("C1", 5), ("N1", 1), ("C1", 1), ("CU", 1),
         ("CA", 1), ("C1", 6), ("SP", 1), ("CU", 1), ("C1", 5)],
    ),
    (
        "F", 16800.0, "NORTH",
        [("C1", 4), ("CU", 1), ("C1", 5), ("-600", 2), ("CU", 1),
         ("CA", 1), ("N1", 2), ("C1", 5), ("SP", 1), ("-600", 1), ("CU", 1), ("C1", 4)],
    ),
]

# Perimeter CRAH Gallery (A-101, A-601, M-101): 4 units along South wall, front faces NORTH
# Tiles B01 (X=600), P01 (X=9000), AC01 (X=16800), AQ01 (X=25200); Plan 1200 x 900, H = 2000
PERIMETER_CRAHS = [
    ("CRAH-01", "B01",  600.0,   0.0, 1200.0, 900.0, 2000.0, "NORTH"),
    ("CRAH-02", "P01",  9000.0,  0.0, 1200.0, 900.0, 2000.0, "NORTH"),
    ("CRAH-03", "AC01", 16800.0, 0.0, 1200.0, 900.0, 2000.0, "NORTH"),
    ("CRAH-04", "AQ01", 25200.0, 0.0, 1200.0, 900.0, 2000.0, "NORTH"),
]

# Power Distribution Units (A-101, A-601, E-101): 6 units, 762 x 813 x 1959, 225 kVA
# Front flush with front face of row served (A-101 Note 8); X = row_end_x + 1800
PDU_W = 762.0
PDU_D = 813.0
PDU_H = 1959.0
PDU_DEDICATED_ABOVE = 1800.0
PDU_SPECS = [
    ("PDU-01", "A", "AJ05", 21000.0, 2400.0,  "SOUTH"),
    ("PDU-02", "B", "AK10", 21600.0, 5787.0,  "NORTH"),
    ("PDU-03", "C", "AJ14", 21200.0, 7800.0,  "SOUTH"),
    ("PDU-04", "D", "AK19", 21600.0, 11187.0, "NORTH"),
    ("PDU-05", "E", "AJ23", 21000.0, 13200.0, "SOUTH"),
    ("PDU-06", "F", "AK28", 22000.0, 16587.0, "NORTH"),
]

# Cold-Aisle Containment (A-101, A-301, A-602)
# 2 roof panels per aisle: [1800..10200] and [11400..19800], width 1400, thk 55.5, underside 2000
# 4 end doors per aisle: thk 60, width 1400, height 2055.5, flush outside panel ends
CAC_ROOF_W = 1400.0
CAC_ROOF_THK = 55.5
CAC_ROOF_UNDERSIDE = 2000.0
CAC_DOOR_THK = 60.0
CAC_DOOR_H = 2055.5
CAC_AISLES = [
    ("CAC-BC", "B/C", 7200.0),
    ("CAC-DE", "D/E", 12600.0),
]
CAC_PANEL_SPANS = [
    ("W", 1800.0, 10200.0),
    ("E", 11400.0, 19800.0),
]
CAC_DOOR_SPANS = [
    ("1", 1740.0, 1800.0),
    ("2", 10200.0, 10260.0),
    ("3", 11340.0, 11400.0),
    ("4", 19800.0, 19860.0),
]

# Sprinkler Heads (F-101, A-301): 63 ceiling + 16 in-aisle = 79 heads
SPRINKLER_RADIUS = 25.0  # 50 mm diameter pendent body/deflector
CEILING_GRID_XS = [1500.0 + 3000.0 * i for i in range(9)]
CEILING_GRID_YS = [1500.0 + 3000.0 * j for j in range(7)]
# Relocated heads clearing Column B2 (16500..17100, 16500..17100) and C2 (24900..25500, 16500..17100)
CEILING_RELOCATIONS = {
    (16500.0, 16500.0): (16435.0, 16500.0),
    (25500.0, 16500.0): (25500.0, 16435.0),
}
INAISLE_XS = [
    2300.0, 2300.0 + 7400.0 / 3.0, 2300.0 + 14800.0 / 3.0, 9700.0,
    11900.0, 11900.0 + 7400.0 / 3.0, 11900.0 + 14800.0 / 3.0, 19300.0,
]

# Service Entry Point (E-101, M-101): West wall at Y = 9900 mm
SERVICE_ENTRY_XY = (0.0, 9900.0)

# Pathway Cross-Sections (A-602, E-101, M-101)
CT_W = 683.0
CT_H = 127.0
BW_W = 128.0
BW_H = 147.0
CHW_BARE_OD = 114.3
CHW_INSUL_OD = 168.3  # DN100 + 25 mm min insulation jacketed to ASTM C585 OD 168.3 mm (M-101 Note 4)
CHW_INSUL_R = CHW_INSUL_OD / 2.0

# Coordinated Service Elevations (Unambiguous Non-Clashing Tiers)
# 1) CT-1 (Telecom Cable Tray): Under-floor plenum
#    - E-W branches (including entry run): Z = [-200.0, -73.0], center = -136.5
#      -> 38 mm clear below access floor panel (-35 mm) >= 20 mm (ANSI/TIA-942-B 8.6.2)
#    - N-S spine directly below branches: Z = [-326.5, -199.5], center = -263.0
#      -> 0.5 mm face-to-face contact (< 2 mm), 0.0 mm XY centerline offset, 573.5 mm above slab (-900)
#    - 2718 mm vertical separation from overhead BW-1 (>> 300 mm everywhere!)
CT_BR_Z_BOT = -200.0
CT_BR_Z_CTR = CT_BR_Z_BOT + CT_H / 2.0        # -136.5
CT_BR_Z_TOP = CT_BR_Z_BOT + CT_H              # -73.0
CT_SP_Z_TOP = CT_BR_Z_BOT + 0.5               # -199.5 (0.5 mm Z-joint with branches)
CT_SP_Z_BOT = CT_SP_Z_TOP - CT_H              # -326.5
CT_SP_Z_CTR = CT_SP_Z_BOT + CT_H / 2.0        # -263.0

# 2) BW-1 (Power Busway): Overhead Lower Tier Z = [2645.0, 2792.0], center = 2718.5
#    -> 2645 mm headroom >= 2600 mm (supports 2625..2645, taps 2605..2645 -> all >= 2605 mm!)
#    -> 782.6 mm clear below ceiling sprinkler deflectors (3574.6) >> 460 mm
BW_Z_BOT = 2645.0
BW_Z_CTR = BW_Z_BOT + BW_H / 2.0              # 2718.5
BW_Z_TOP = BW_Z_BOT + BW_H                    # 2792.0

# 3) CHW-1 (Chilled Water Pipe, insulated OD 168.3): Overhead Upper Tier Z = [2845.0, 3013.3], center = 2929.15
#    -> 53 mm clear above BW-1 (taps at 2805..2845 -> 13 mm clear above BW-1!)
#    -> 2845 mm headroom >= 2600 mm
#    -> 561.3 mm clear below ceiling sprinkler deflectors (3574.6) >> 460 mm (& > 450 mm NFPA 13)
#    -> 3D distance from hot-aisle headers (dy=1500) to rack/CRAH center (Z=1000) = 2443.7 mm < 2500 mm!
CHW_Z_BOT = 2845.0
CHW_Z_CTR = CHW_Z_BOT + CHW_INSUL_R           # 2929.15
CHW_Z_TOP = CHW_Z_BOT + CHW_INSUL_OD          # 3013.3


# =============================================================================
# 2. DETERMINISTIC GUID & GEOMETRY HELPERS
# =============================================================================

def det_guid(key: str) -> str:
    """Deterministic valid 22-char IFC GlobalId from a unique string key."""
    digest = hashlib.sha256(("MDC-2026-014:" + key).encode("utf-8")).digest()[:16]
    return ifcopenshell.guid.compress(digest.hex())


def col_idx_to_letters(idx: int) -> str:
    s = ""
    n = idx + 1
    while n > 0:
        n, r = divmod(n - 1, 26)
        s = chr(ord("A") + r) + s
    return s


def tile_address(x_sw: float, y_sw: float) -> str:
    col = int(math.floor((x_sw + 1e-6) / TILE_MM))
    row = int(math.floor((y_sw + 1e-6) / TILE_MM)) + 1
    return f"{col_idx_to_letters(col)}{row:02d}"


def facing_matrix_m(cx_mm: float, cy_mm: float, z0_mm: float, facing: str) -> np.ndarray:
    """4x4 placement matrix with translations in METRES and facing rotation about footprint centre.
    Local +Y is equipment front (NORTH = +Y = 0 deg, SOUTH = -Y = 180 deg)."""
    yaw_map = {"NORTH": 0.0, "SOUTH": math.pi, "WEST": math.pi / 2.0, "EAST": -math.pi / 2.0}
    theta = yaw_map[facing]
    c, s = math.cos(theta), math.sin(theta)
    M = np.eye(4, dtype=float)
    M[0, 0], M[0, 1] = c, -s
    M[1, 0], M[1, 1] = s, c
    M[0, 3] = cx_mm / 1000.0
    M[1, 3] = cy_mm / 1000.0
    M[2, 3] = z0_mm / 1000.0
    return M


def add_rect_extrusion(model, body_ctx, elem, x_dim: float, y_dim: float, depth: float, matrix_m: np.ndarray):
    """Attach a 2D-profile centered IfcRectangleProfileDef extruded along +Z (project units = mm; matrix in m)."""
    ifcopenshell.api.run("geometry.edit_object_placement", model, product=elem, matrix=matrix_m)
    p2d = model.create_entity(
        "IfcAxis2Placement2D",
        Location=model.create_entity("IfcCartesianPoint", Coordinates=(0.0, 0.0)),
    )
    prof = model.create_entity(
        "IfcRectangleProfileDef",
        ProfileType="AREA",
        Position=p2d,
        XDim=float(x_dim),
        YDim=float(y_dim),
    )
    pos3d = model.create_entity(
        "IfcAxis2Placement3D",
        Location=model.create_entity("IfcCartesianPoint", Coordinates=(0.0, 0.0, 0.0)),
    )
    dir_z = model.create_entity("IfcDirection", DirectionRatios=(0.0, 0.0, 1.0))
    solid = model.create_entity(
        "IfcExtrudedAreaSolid",
        SweptArea=prof,
        Position=pos3d,
        ExtrudedDirection=dir_z,
        Depth=float(depth),
    )
    rep = model.create_entity(
        "IfcShapeRepresentation",
        ContextOfItems=body_ctx,
        RepresentationIdentifier="Body",
        RepresentationType="SweptSolid",
        Items=[solid],
    )
    elem.Representation = model.create_entity("IfcProductDefinitionShape", Representations=[rep])


def add_circle_extrusion(model, body_ctx, elem, radius: float, depth: float, matrix_m: np.ndarray):
    """Attach a 2D-profile centered IfcCircleProfileDef extruded along +Z (project units = mm; matrix in m)."""
    ifcopenshell.api.run("geometry.edit_object_placement", model, product=elem, matrix=matrix_m)
    p2d = model.create_entity(
        "IfcAxis2Placement2D",
        Location=model.create_entity("IfcCartesianPoint", Coordinates=(0.0, 0.0)),
    )
    prof = model.create_entity(
        "IfcCircleProfileDef",
        ProfileType="AREA",
        Position=p2d,
        Radius=float(radius),
    )
    pos3d = model.create_entity(
        "IfcAxis2Placement3D",
        Location=model.create_entity("IfcCartesianPoint", Coordinates=(0.0, 0.0, 0.0)),
    )
    dir_z = model.create_entity("IfcDirection", DirectionRatios=(0.0, 0.0, 1.0))
    solid = model.create_entity(
        "IfcExtrudedAreaSolid",
        SweptArea=prof,
        Position=pos3d,
        ExtrudedDirection=dir_z,
        Depth=float(depth),
    )
    rep = model.create_entity(
        "IfcShapeRepresentation",
        ContextOfItems=body_ctx,
        RepresentationIdentifier="Body",
        RepresentationType="SweptSolid",
        Items=[solid],
    )
    elem.Representation = model.create_entity("IfcProductDefinitionShape", Representations=[rep])


def segment_matrix_m(axis: str, p0_mm: tuple, length_mm: float) -> np.ndarray:
    """Right-handed 4x4 placement matrix (translations in metres) for an axis-aligned segment
    extruded along local +Z by `length_mm`."""
    M = np.zeros((4, 4), dtype=float)
    M[3, 3] = 1.0
    if axis == "X":
        M[0:3, 0] = [0.0, 1.0, 0.0]
        M[0:3, 1] = [0.0, 0.0, 1.0]
        M[0:3, 2] = [1.0, 0.0, 0.0]
    elif axis == "Y":
        M[0:3, 0] = [-1.0, 0.0, 0.0]
        M[0:3, 1] = [0.0, 0.0, 1.0]
        M[0:3, 2] = [0.0, 1.0, 0.0]
    elif axis == "Z":
        M[0:3, 0] = [1.0, 0.0, 0.0]
        M[0:3, 1] = [0.0, 1.0, 0.0]
        M[0:3, 2] = [0.0, 0.0, 1.0]
    else:
        raise ValueError(f"Unsupported axis {axis}")
    M[0, 3] = p0_mm[0] / 1000.0
    M[1, 3] = p0_mm[1] / 1000.0
    M[2, 3] = p0_mm[2] / 1000.0
    return M


def add_pset(model, elem, name: str, props: dict):
    pset = ifcopenshell.api.run("pset.add_pset", model, product=elem, name=name)
    ifcopenshell.api.run("pset.edit_pset", model, pset=pset, properties=props)
    return pset


# =============================================================================
# 3. EXPAND BAY SEQUENCES TO EXACT RACK & IN-ROW CRAH COORDINATES
# =============================================================================

def expand_rows():
    racks = []
    inrow_crahs = []
    row_extents = {}
    for row_id, y_ctr, facing, seq in ROW_SPECS:
        x = ROW_START_X
        y_sw = y_ctr - CAB_DEPTH / 2.0
        cab_num = 0
        crah_num = 0
        for typ, count in seq:
            if typ == "CA":
                x = CROSS_AISLE_EAST_X
                continue
            w = BAY_WIDTHS[typ]
            for _ in range(count):
                if typ in ("C1", "N1"):
                    cab_num += 1
                    tag = f"RACK-{row_id}{cab_num:02d}"
                    racks.append({
                        "tag": tag,
                        "row": row_id,
                        "type": typ,
                        "x_sw": x,
                        "y_sw": y_sw,
                        "w": w,
                        "d": CAB_DEPTH,
                        "h": CAB_HEIGHT,
                        "facing": facing,
                        "tile": tile_address(x, y_sw),
                    })
                elif typ == "CU":
                    crah_num += 1
                    tag = f"CRAH-{row_id}{crah_num:02d}"
                    inrow_crahs.append({
                        "tag": tag,
                        "row": row_id,
                        "x_sw": x,
                        "y_sw": y_sw,
                        "w": w,
                        "d": CAB_DEPTH,
                        "h": CAB_HEIGHT,
                        "facing": facing,
                        "tile": tile_address(x, y_sw),
                    })
                x += w
        row_extents[row_id] = (ROW_START_X, x, y_ctr, facing)
    return racks, inrow_crahs, row_extents


# =============================================================================
# 4. COORDINATED MEP ROUTE GENERATION (STRAIGHT AXIS-ALIGNED SEGMENTS)
# =============================================================================

def build_all_routes():
    """Return coordinated, clash-free, length-optimized straight axis-aligned segments
    for CT-1 (under-floor), BW-1 (overhead lower), and CHW-1 (overhead upper).

    Every service forms ONE connected network reaching SERVICE_ENTRY_XY = (0, 9900),
    covers >= 88.9% X-span and >= 85.0% cabinets of every row A..F (within 1500 mm across row),
    and CHW-1 passes within <= 1500 mm 2D (<= 2444 mm 3D to center) of all 22 CRAHs.
    Same-service joints overlap by 0.5-1.0 mm (< 2.0 mm hard clash limit) for zero-gap contact.
    """
    entry_x, entry_y = SERVICE_ENTRY_XY

    # --- 1) CT-1 Telecom Cable Tray (Under-floor Plenum) ---
    # Z-stacked face-to-face junction inside the 845 mm plenum:
    #   - Branches & continuous Entry+CD run at Z = [-200.0, -73.0] (center -136.5)
    #   - N-S Spine at X = 1455 (span 1113.5..1796.5, strictly inside West service strip 0..1800)
    #     at Z = [-326.5, -199.5] (center -263.0), touching branches with 0.5 mm Z-overlap (<2 mm)
    #     and 0.0 mm XY centerline offset!
    ct_x_sp = 1455.0
    ct_segs = [
        {
            "name": "CT-1-SPINE",
            "axis": "Y",
            "p0": (ct_x_sp, 4500.0, CT_SP_Z_CTR),
            "length": 15300.0 - 4500.0,
            "z_bot": CT_SP_Z_BOT, "z_ctr": CT_SP_Z_CTR, "z_top": CT_SP_Z_TOP,
            "role": "MainTrunk",
        },
        {
            "name": "CT-1-BR-CD",
            "axis": "X",
            "p0": (entry_x, 9900.0, CT_BR_Z_CTR),
            "length": 17950.0 - entry_x,
            "z_bot": CT_BR_Z_BOT, "z_ctr": CT_BR_Z_CTR, "z_top": CT_BR_Z_TOP,
            "role": "EntryAndRowBranch",
        },
        {
            "name": "CT-1-BR-AB",
            "axis": "X",
            "p0": (ct_x_sp, 4500.0, CT_BR_Z_CTR),
            "length": 17800.0 - ct_x_sp,
            "z_bot": CT_BR_Z_BOT, "z_ctr": CT_BR_Z_CTR, "z_top": CT_BR_Z_TOP,
            "role": "RowBranch",
        },
        {
            "name": "CT-1-BR-EF",
            "axis": "X",
            "p0": (ct_x_sp, 15300.0, CT_BR_Z_CTR),
            "length": 18150.0 - ct_x_sp,
            "z_bot": CT_BR_Z_BOT, "z_ctr": CT_BR_Z_CTR, "z_top": CT_BR_Z_TOP,
            "role": "RowBranch",
        },
    ]

    # --- 2) BW-1 Power Busway (Overhead Lower Tier: Z = 2645..2792, ctr = 2718.5) ---
    # Spine at X = 1730 (span 1666..1794, strictly inside West service strip 0..1800)
    # 3 shared hot-aisle branches: Y = 4500 (Rows A/B), Y = 9900 (Rows C/D), Y = 15300 (Rows E/F)
    bw_x_sp = 1730.0
    bw_hw = BW_W / 2.0
    bw_ov = 0.5
    bw_segs = [
        {
            "name": "BW-1-ENTRY",
            "axis": "X",
            "p0": (entry_x, entry_y, BW_Z_CTR),
            "length": (bw_x_sp - bw_hw + bw_ov) - entry_x,
            "z_bot": BW_Z_BOT, "z_ctr": BW_Z_CTR, "z_top": BW_Z_TOP,
            "role": "EntryTrunk",
        },
        {
            "name": "BW-1-SPINE",
            "axis": "Y",
            "p0": (bw_x_sp, 4500.0 - bw_hw, BW_Z_CTR),
            "length": (15300.0 + bw_hw) - (4500.0 - bw_hw),
            "z_bot": BW_Z_BOT, "z_ctr": BW_Z_CTR, "z_top": BW_Z_TOP,
            "role": "MainTrunk",
        },
        {
            "name": "BW-1-BR-AB",
            "axis": "X",
            "p0": (bw_x_sp + bw_hw - bw_ov, 4500.0, BW_Z_CTR),
            "length": 17800.0 - (bw_x_sp + bw_hw - bw_ov),
            "z_bot": BW_Z_BOT, "z_ctr": BW_Z_CTR, "z_top": BW_Z_TOP,
            "role": "RowBranch",
        },
        {
            "name": "BW-1-BR-CD",
            "axis": "X",
            "p0": (bw_x_sp + bw_hw - bw_ov, 9900.0, BW_Z_CTR),
            "length": 17950.0 - (bw_x_sp + bw_hw - bw_ov),
            "z_bot": BW_Z_BOT, "z_ctr": BW_Z_CTR, "z_top": BW_Z_TOP,
            "role": "RowBranch",
        },
        {
            "name": "BW-1-BR-EF",
            "axis": "X",
            "p0": (bw_x_sp + bw_hw - bw_ov, 15300.0, BW_Z_CTR),
            "length": 18150.0 - (bw_x_sp + bw_hw - bw_ov),
            "z_bot": BW_Z_BOT, "z_ctr": BW_Z_CTR, "z_top": BW_Z_TOP,
            "role": "RowBranch",
        },
    ]

    # --- 3) CHW-1 Chilled Water Pipe (Overhead Upper Tier: Z = 2845..3013.3, ctr = 2929.15) ---
    # 3 shared hot-aisle headers (Y = 4500, 9900, 15300) + 4 short South spurs to Perimeter CRAH-01..04!
    #   - Spine at X = 1710 (span 1625.85..1794.15, inside West service strip 0..1800) extends South to Y = 1750
    #     serving CRAH-01 (1200, 450) at 2D=1397 mm / 3D=2382 mm!
    #   - BR-AB runs at Y = 4500 (dead-center between PDU-01 [2400..3213] and PDU-02 [5787..6600],
    #     1203 mm clear of every PDU footprint!) from spine East to X = 25200 + R (over CRAH-04 line).
    #   - 3 short South spurs from Y = 4500 down to Y = 1850 / 1700 at X = 9600 (CRAH-02),
    #     X = 17400 (CRAH-03), and X = 25200 (CRAH-04) — zero columns, zero PDUs, saves ~9 m vs 4th trunk!
    chw_x_sp = 1710.0
    chw_r = CHW_INSUL_R
    chw_ov = 1.0
    chw_br_x0 = chw_x_sp + chw_r - chw_ov
    chw_spur_y1 = 4500.0 - chw_r + chw_ov  # touches South face of BR-AB with 1.0 mm (<2 mm) overlap

    chw_segs = [
        {
            "name": "CHW-1-ENTRY",
            "axis": "X",
            "p0": (entry_x, entry_y, CHW_Z_CTR),
            "length": (chw_x_sp - chw_r + chw_ov) - entry_x,
            "z_bot": CHW_Z_BOT, "z_ctr": CHW_Z_CTR, "z_top": CHW_Z_TOP,
            "role": "EntryTrunk",
        },
        {
            "name": "CHW-1-SPINE",
            "axis": "Y",
            "p0": (chw_x_sp, 1750.0, CHW_Z_CTR),
            "length": (15300.0 + chw_r) - 1750.0,
            "z_bot": CHW_Z_BOT, "z_ctr": CHW_Z_CTR, "z_top": CHW_Z_TOP,
            "role": "MainTrunkAndCRAH01Spur",
        },
        {
            "name": "CHW-1-BR-AB",
            "axis": "X",
            "p0": (chw_br_x0, 4500.0, CHW_Z_CTR),
            "length": (25200.0 + chw_r) - chw_br_x0,
            "z_bot": CHW_Z_BOT, "z_ctr": CHW_Z_CTR, "z_top": CHW_Z_TOP,
            "role": "RowAndPerimHeader",
        },
        {
            "name": "CHW-1-SPUR-CRAH02",
            "axis": "Y",
            "p0": (9600.0, 1850.0, CHW_Z_CTR),
            "length": chw_spur_y1 - 1850.0,
            "z_bot": CHW_Z_BOT, "z_ctr": CHW_Z_CTR, "z_top": CHW_Z_TOP,
            "role": "PerimeterCRAHSpur",
        },
        {
            "name": "CHW-1-SPUR-CRAH03",
            "axis": "Y",
            "p0": (17400.0, 1850.0, CHW_Z_CTR),
            "length": chw_spur_y1 - 1850.0,
            "z_bot": CHW_Z_BOT, "z_ctr": CHW_Z_CTR, "z_top": CHW_Z_TOP,
            "role": "PerimeterCRAHSpur",
        },
        {
            "name": "CHW-1-SPUR-CRAH04",
            "axis": "Y",
            "p0": (25200.0, 1700.0, CHW_Z_CTR),
            "length": chw_spur_y1 - 1700.0,
            "z_bot": CHW_Z_BOT, "z_ctr": CHW_Z_CTR, "z_top": CHW_Z_TOP,
            "role": "PerimeterCRAHSpur",
        },
        {
            "name": "CHW-1-BR-CD",
            "axis": "X",
            "p0": (chw_br_x0, 9900.0, CHW_Z_CTR),
            "length": 17950.0 - chw_br_x0,
            "z_bot": CHW_Z_BOT, "z_ctr": CHW_Z_CTR, "z_top": CHW_Z_TOP,
            "role": "RowHeader",
        },
        {
            "name": "CHW-1-BR-EF",
            "axis": "X",
            "p0": (chw_br_x0, 15300.0, CHW_Z_CTR),
            "length": 18150.0 - chw_br_x0,
            "z_bot": CHW_Z_BOT, "z_ctr": CHW_Z_CTR, "z_top": CHW_Z_TOP,
            "role": "RowHeader",
        },
    ]

    return ct_segs, bw_segs, chw_segs


# =============================================================================
# 5. BUILD IFC4 MODEL
# =============================================================================

def build_model(output_path: str):
    # Ensure 100% deterministic IFC GlobalIds across all products, psets, and relationships
    orig_guid_new = ifcopenshell.guid.new
    guid_seq = [0]

    def _det_guid_new():
        guid_seq[0] += 1
        return det_guid(f"AUTO-{guid_seq[0]:06d}")

    ifcopenshell.guid.new = _det_guid_new
    try:
        return _build_model_impl(output_path)
    finally:
        ifcopenshell.guid.new = orig_guid_new


def _build_model_impl(output_path: str):
    model = ifcopenshell.api.run("project.create_file", version="IFC4")

    # Project & Millimetre Units
    project = ifcopenshell.api.run(
        "root.create_entity", model, ifc_class="IfcProject",
        name="Meridian Data Center - Data Hall 1",
    )
    project.GlobalId = det_guid("PROJECT")
    project.Description = "Project MDC-2026-014 — Coordinated Architectural Background & MEP Routing"
    ifcopenshell.api.run("unit.assign_unit", model, length={"is_metric": True, "raw": "MILLIMETRES"})

    # Geometric Representation Contexts
    model_ctx = ifcopenshell.api.run("context.add_context", model, context_type="Model")
    body_ctx = ifcopenshell.api.run(
        "context.add_context", model,
        context_type="Model", context_identifier="Body",
        target_view="MODEL_VIEW", parent=model_ctx,
    )

    # Spatial Structure: Project -> Site -> Building -> BuildingStorey -> Space
    site = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcSite", name="Meridian Data Center")
    site.GlobalId = det_guid("SITE")
    building = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcBuilding", name="Phase 1")
    building.GlobalId = det_guid("BUILDING")
    storey = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcBuildingStorey", name="Level 1")
    storey.GlobalId = det_guid("STOREY-L1")
    storey.Elevation = 0.0
    space = ifcopenshell.api.run(
        "root.create_entity", model, ifc_class="IfcSpace",
        predefined_type="INTERNAL", name="Data Hall 1",
    )
    space.GlobalId = det_guid("SPACE-DH1")
    space.LongName = "Data Hall 1"

    ifcopenshell.api.run("aggregate.assign_object", model, relating_object=project, products=[site])
    ifcopenshell.api.run("aggregate.assign_object", model, relating_object=site, products=[building])
    ifcopenshell.api.run("aggregate.assign_object", model, relating_object=building, products=[storey])
    ifcopenshell.api.run("aggregate.assign_object", model, relating_object=storey, products=[space])

    for sp in (site, building, storey):
        ifcopenshell.api.run("geometry.edit_object_placement", model, product=sp, matrix=np.eye(4))
    add_rect_extrusion(
        model, body_ctx, space, HALL_X, HALL_Y, Z_CEILING_SOFFIT,
        facing_matrix_m(HALL_X / 2.0, HALL_Y / 2.0, 0.0, "NORTH"),
    )
    add_pset(model, space, "Pset_DCM_DataHall", {
        "ProjectNumber": "MDC-2026-014",
        "HallWidthMM": HALL_X,
        "HallDepthMM": HALL_Y,
        "ClearHeightMM": Z_MIN_CLEAR_HEIGHT,
        "CeilingSoffitMM": Z_CEILING_SOFFIT,
        "AccessFloorDepthMM": abs(Z_SLAB_TOP),
        "AccessFloorPanelThicknessMM": Z_ACCESS_FLOOR_THK,
        "TileSizeMM": TILE_MM,
        "SprinklerStandoffMM": SPRINKLER_STANDOFF,
        "TrayBuswaySeparationMM": 300.0,
        "PDUDedicatedSpaceMM": PDU_DEDICATED_ABOVE,
    })

    # --- A. Structural Slabs, Access Floor & Columns (contained in BuildingStorey) ---
    storey_elements = []

    base_slab = ifcopenshell.api.run(
        "root.create_entity", model, ifc_class="IfcSlab",
        predefined_type="BASESLAB", name="Structural Floor Slab",
    )
    base_slab.GlobalId = det_guid("SLAB-BASE")
    base_slab.Tag = "SLAB-FLOOR"
    add_rect_extrusion(
        model, body_ctx, base_slab, HALL_X, HALL_Y, Z_SLAB_THK,
        facing_matrix_m(HALL_X / 2.0, HALL_Y / 2.0, Z_SLAB_TOP - Z_SLAB_THK, "NORTH"),
    )
    storey_elements.append(base_slab)

    ceil_slab = ifcopenshell.api.run(
        "root.create_entity", model, ifc_class="IfcSlab",
        predefined_type="ROOF", name="Ceiling Slab",
    )
    ceil_slab.GlobalId = det_guid("SLAB-CEIL")
    ceil_slab.Tag = "SLAB-CEILING"
    add_rect_extrusion(
        model, body_ctx, ceil_slab, HALL_X, HALL_Y, Z_CEILING_THK,
        facing_matrix_m(HALL_X / 2.0, HALL_Y / 2.0, Z_CEILING_SOFFIT, "NORTH"),
    )
    storey_elements.append(ceil_slab)

    access_floor = ifcopenshell.api.run(
        "root.create_entity", model, ifc_class="IfcCovering",
        predefined_type="FLOORING", name="Access Floor",
    )
    access_floor.GlobalId = det_guid("ACCESS-FLOOR")
    access_floor.ObjectType = "AccessFloor"
    access_floor.Tag = "AF-01"
    add_rect_extrusion(
        model, body_ctx, access_floor, HALL_X, HALL_Y, Z_ACCESS_FLOOR_THK,
        facing_matrix_m(HALL_X / 2.0, HALL_Y / 2.0, Z_ACCESS_FLOOR_BOT, "NORTH"),
    )
    add_pset(model, access_floor, "Pset_DCM_AccessFloor", {
        "TileSizeMM": TILE_MM,
        "PanelThicknessMM": Z_ACCESS_FLOOR_THK,
        "PlenumDepthMM": abs(Z_SLAB_TOP) - Z_ACCESS_FLOOR_THK,
        "FinishedFloorMM": Z_ACCESS_FLOOR_TOP,
        "StructuralSlabTopMM": Z_SLAB_TOP,
        "MinUnderfloorClearanceMM": 20.0,
    })
    storey_elements.append(access_floor)

    for tag, grid_ref, cx, cy in COLUMNS:
        col = ifcopenshell.api.run(
            "root.create_entity", model, ifc_class="IfcColumn",
            predefined_type="COLUMN", name=tag,
        )
        col.GlobalId = det_guid(tag)
        col.ObjectType = "StructuralColumn"
        col.Tag = tag
        add_rect_extrusion(
            model, body_ctx, col, COL_SIZE, COL_SIZE, COL_HEIGHT,
            facing_matrix_m(cx, cy, 0.0, "NORTH"),
        )
        add_pset(model, col, "Pset_DCM_Column", {
            "GridRef": grid_ref,
            "WidthMM": COL_SIZE,
            "DepthMM": COL_SIZE,
            "HeightMM": COL_HEIGHT,
        })
        storey_elements.append(col)

    ifcopenshell.api.run("spatial.assign_container", model, relating_structure=storey, products=storey_elements)

    # --- B. Data Hall Equipment & MEP (contained in IfcSpace "Data Hall 1") ---
    space_elements = []
    racks, inrow_crahs, row_extents = expand_rows()

    # B1. 128 Racks (IfcFurniture / USERDEFINED / "Rack")
    for r in racks:
        elem = ifcopenshell.api.run(
            "root.create_entity", model, ifc_class="IfcFurniture",
            predefined_type="USERDEFINED", name=r["tag"],
        )
        elem.GlobalId = det_guid(r["tag"])
        elem.ObjectType = "Rack"
        elem.Tag = r["tag"]
        cx = r["x_sw"] + r["w"] / 2.0
        cy = r["y_sw"] + r["d"] / 2.0
        add_rect_extrusion(
            model, body_ctx, elem, r["w"], r["d"], r["h"],
            facing_matrix_m(cx, cy, 0.0, r["facing"]),
        )
        add_pset(model, elem, "Pset_DCM_Rack", {
            "Tag": r["tag"],
            "Row": r["row"],
            "CabinetType": r["type"],
            "RackUnits": CAB_RU,
            "WidthMM": r["w"],
            "DepthMM": r["d"],
            "HeightMM": r["h"],
            "PowerKW": CAB_KW,
            "LoadKG": CAB_LOAD_KG,
            "FrontFacing": r["facing"],
            "TileAddress": r["tile"],
        })
        space_elements.append(elem)

    # B2. 4 Perimeter CRAHs + 18 In-Row CRAHs = 22 CRAHs
    for tag, tile, x_sw, y_sw, w, d, h, facing in PERIMETER_CRAHS:
        elem = ifcopenshell.api.run(
            "root.create_entity", model, ifc_class="IfcUnitaryEquipment",
            predefined_type="AIRHANDLER", name=tag,
        )
        elem.GlobalId = det_guid(tag)
        elem.ObjectType = "CRAH"
        elem.Tag = tag
        add_rect_extrusion(
            model, body_ctx, elem, w, d, h,
            facing_matrix_m(x_sw + w / 2.0, y_sw + d / 2.0, 0.0, facing),
        )
        add_pset(model, elem, "Pset_DCM_CRAH", {
            "Tag": tag,
            "Placement": "PERIMETER",
            "Row": "PERIMETER",
            "CapacityKW": 100.0,
            "AirflowM3H": 20000.0,
            "Service": "CHILLED WATER, DN100",
            "FrontFacing": facing,
            "WidthMM": w,
            "DepthMM": d,
            "HeightMM": h,
            "TileAddress": tile,
        })
        space_elements.append(elem)

    for c in inrow_crahs:
        elem = ifcopenshell.api.run(
            "root.create_entity", model, ifc_class="IfcUnitaryEquipment",
            predefined_type="AIRHANDLER", name=c["tag"],
        )
        elem.GlobalId = det_guid(c["tag"])
        elem.ObjectType = "CRAH"
        elem.Tag = c["tag"]
        add_rect_extrusion(
            model, body_ctx, elem, c["w"], c["d"], c["h"],
            facing_matrix_m(c["x_sw"] + c["w"] / 2.0, c["y_sw"] + c["d"] / 2.0, 0.0, c["facing"]),
        )
        add_pset(model, elem, "Pset_DCM_CRAH", {
            "Tag": c["tag"],
            "Placement": "IN-ROW",
            "Row": c["row"],
            "CapacityKW": 50.0,
            "AirflowM3H": 9000.0,
            "Service": "CHILLED WATER, DN50",
            "FrontFacing": c["facing"],
            "WidthMM": c["w"],
            "DepthMM": c["d"],
            "HeightMM": c["h"],
            "TileAddress": c["tile"],
        })
        space_elements.append(elem)

    # B3. 6 PDUs
    for tag, serves_row, tile, x_sw, y_sw, facing in PDU_SPECS:
        elem = ifcopenshell.api.run(
            "root.create_entity", model, ifc_class="IfcElectricDistributionBoard",
            predefined_type="DISTRIBUTIONBOARD", name=tag,
        )
        elem.GlobalId = det_guid(tag)
        elem.ObjectType = "PDU"
        elem.Tag = tag
        add_rect_extrusion(
            model, body_ctx, elem, PDU_W, PDU_D, PDU_H,
            facing_matrix_m(x_sw + PDU_W / 2.0, y_sw + PDU_D / 2.0, 0.0, facing),
        )
        add_pset(model, elem, "Pset_DCM_PDU", {
            "Tag": tag,
            "ServesRow": serves_row,
            "RatingKVA": 225.0,
            "WorkingSpaceMM": 900.0,
            "DedicatedSpaceAboveMM": PDU_DEDICATED_ABOVE,
            "FrontFacing": facing,
            "TileAddress": tile,
            "WidthMM": PDU_W,
            "DepthMM": PDU_D,
            "HeightMM": PDU_H,
        })
        space_elements.append(elem)

    # B4. Cold-Aisle Containment (4 roof panels + 8 end doors)
    for cac_tag, contains_rows, y_aisle in CAC_AISLES:
        for side, x0, x1 in CAC_PANEL_SPANS:
            name = f"{cac_tag}-ROOF-{side}"
            panel = ifcopenshell.api.run(
                "root.create_entity", model, ifc_class="IfcPlate",
                predefined_type="USERDEFINED", name=name,
            )
            panel.GlobalId = det_guid(name)
            panel.ObjectType = "ContainmentRoof"
            panel.Tag = name
            add_rect_extrusion(
                model, body_ctx, panel, x1 - x0, CAC_ROOF_W, CAC_ROOF_THK,
                facing_matrix_m((x0 + x1) / 2.0, y_aisle, CAC_ROOF_UNDERSIDE, "NORTH"),
            )
            add_pset(model, panel, "Pset_DCM_Containment", {
                "ContainmentTag": cac_tag,
                "ContainsRows": contains_rows,
                "ElementRole": "RoofPanel",
                "RoofWidthMM": CAC_ROOF_W,
                "RoofThicknessMM": CAC_ROOF_THK,
                "RoofUndersideMM": CAC_ROOF_UNDERSIDE,
            })
            space_elements.append(panel)

        for d_idx, x0, x1 in CAC_DOOR_SPANS:
            name = f"{cac_tag}-DOOR-{d_idx}"
            door = ifcopenshell.api.run(
                "root.create_entity", model, ifc_class="IfcDoor",
                predefined_type="DOOR", name=name,
            )
            door.GlobalId = det_guid(name)
            door.ObjectType = "ContainmentDoor"
            door.Tag = name
            door.OverallWidth = CAC_ROOF_W
            door.OverallHeight = CAC_DOOR_H
            door.OperationType = "DOUBLE_DOOR_SLIDING"
            add_rect_extrusion(
                model, body_ctx, door, x1 - x0, CAC_ROOF_W, CAC_DOOR_H,
                facing_matrix_m((x0 + x1) / 2.0, y_aisle, 0.0, "NORTH"),
            )
            add_pset(model, door, "Pset_DCM_Containment", {
                "ContainmentTag": cac_tag,
                "ContainsRows": contains_rows,
                "ElementRole": "EndDoor",
                "DoorThicknessMM": CAC_DOOR_THK,
                "DoorWidthMM": CAC_ROOF_W,
                "DoorHeightMM": CAC_DOOR_H,
            })
            space_elements.append(door)

    # B5. Sprinkler Heads (63 Ceiling + 16 In-Aisle = 79)
    sp_num = 0
    for y_nom in CEILING_GRID_YS:
        for x_nom in CEILING_GRID_XS:
            sp_num += 1
            relocated = (x_nom, y_nom) in CEILING_RELOCATIONS
            x_h, y_h = CEILING_RELOCATIONS.get((x_nom, y_nom), (x_nom, y_nom))
            name = f"SP-CEIL-{sp_num:02d}"
            head = ifcopenshell.api.run(
                "root.create_entity", model, ifc_class="IfcFireSuppressionTerminal",
                predefined_type="SPRINKLER", name=name,
            )
            head.GlobalId = det_guid(name)
            head.ObjectType = "CeilingSprinkler"
            head.Tag = name
            stem_h = Z_CEILING_SOFFIT - Z_CEILING_DEFLECTOR
            add_circle_extrusion(
                model, body_ctx, head, SPRINKLER_RADIUS, stem_h,
                facing_matrix_m(x_h, y_h, Z_CEILING_DEFLECTOR, "NORTH"),
            )
            add_pset(model, head, "Pset_DCM_Sprinkler", {
                "HeadType": "Ceiling",
                "DeflectorElevationMM": Z_CEILING_DEFLECTOR,
                "StandoffBelowMM": SPRINKLER_STANDOFF,
                "MaxSpacingMM": 4600.0,
                "ProtectionAreaM2": 20.9,
                "RelocatedForColumn": relocated,
            })
            space_elements.append(head)

    ia_num = 0
    for cac_tag, _, y_aisle in CAC_AISLES:
        for x_h in INAISLE_XS:
            ia_num += 1
            name = f"SP-AISLE-{ia_num:02d}"
            head = ifcopenshell.api.run(
                "root.create_entity", model, ifc_class="IfcFireSuppressionTerminal",
                predefined_type="SPRINKLER", name=name,
            )
            head.GlobalId = det_guid(name)
            head.ObjectType = "InAisleSprinkler"
            head.Tag = name
            stem_h = CAC_ROOF_UNDERSIDE - Z_INAISLE_DEFLECTOR
            add_circle_extrusion(
                model, body_ctx, head, SPRINKLER_RADIUS, stem_h,
                facing_matrix_m(x_h, y_aisle, Z_INAISLE_DEFLECTOR, "NORTH"),
            )
            add_pset(model, head, "Pset_DCM_Sprinkler", {
                "HeadType": "InAisle",
                "ContainmentTag": cac_tag,
                "DeflectorElevationMM": Z_INAISLE_DEFLECTOR,
                "StandoffBelowMM": SPRINKLER_STANDOFF,
                "MaxSpacingMM": 4600.0,
                "ProtectionAreaM2": 20.9,
                "RelocatedForColumn": False,
            })
            space_elements.append(head)

    # --- C. Three Coordinated MEP Services ---
    ct_segs, bw_segs, chw_segs = build_all_routes()

    # C1. Telecom Cable Tray (CT-1) — Under-floor Plenum
    for seg in ct_segs:
        elem = ifcopenshell.api.run(
            "root.create_entity", model, ifc_class="IfcCableCarrierSegment",
            predefined_type="CABLELADDERSEGMENT", name=seg["name"],
        )
        elem.GlobalId = det_guid(seg["name"])
        elem.ObjectType = "CableTray"
        elem.Tag = seg["name"]
        add_rect_extrusion(
            model, body_ctx, elem, CT_W, CT_H, seg["length"],
            segment_matrix_m(seg["axis"], seg["p0"], seg["length"]),
        )
        props = {
            "Service": "TELECOM",
            "PathwayTag": "CT-1",
            "Zone": "PLENUM",
            "TierName": "UnderFloorPlenum",
            "Role": seg["role"],
            "Axis": seg["axis"],
            "WidthMM": CT_W,
            "HeightMM": CT_H,
            "LengthMM": round(seg["length"], 2),
            "ElevationBottomMM": seg["z_bot"],
            "ElevationCenterMM": seg["z_ctr"],
            "ElevationTopMM": seg["z_top"],
            "ClearanceBelowAccessFloorMM": round(Z_ACCESS_FLOOR_BOT - seg["z_top"], 2),
        }
        add_pset(model, elem, "Pset_DCM_Pathway", props)
        add_pset(model, elem, "Pset_DCM_CableTray", props)
        space_elements.append(elem)

    # C2. Power Busway (BW-1) — Overhead Lower Tier
    for seg in bw_segs:
        elem = ifcopenshell.api.run(
            "root.create_entity", model, ifc_class="IfcCableSegment",
            predefined_type="BUSBARSEGMENT", name=seg["name"],
        )
        elem.GlobalId = det_guid(seg["name"])
        elem.ObjectType = "Busway"
        elem.Tag = seg["name"]
        add_rect_extrusion(
            model, body_ctx, elem, BW_W, BW_H, seg["length"],
            segment_matrix_m(seg["axis"], seg["p0"], seg["length"]),
        )
        props = {
            "Service": "POWER",
            "PathwayTag": "BW-1",
            "Zone": "OVERHEAD",
            "TierName": "OverheadLower",
            "Role": seg["role"],
            "Axis": seg["axis"],
            "WidthMM": BW_W,
            "HeightMM": BW_H,
            "LengthMM": round(seg["length"], 2),
            "ElevationBottomMM": seg["z_bot"],
            "ElevationCenterMM": seg["z_ctr"],
            "ElevationTopMM": seg["z_top"],
            "HeadroomMM": seg["z_bot"],
            "ClearanceBelowSprinklerMM": round(Z_CEILING_DEFLECTOR - seg["z_top"], 2),
            "MaxSupportSpacingMM": 1500.0,
        }
        add_pset(model, elem, "Pset_DCM_Pathway", props)
        add_pset(model, elem, "Pset_DCM_Busway", props)
        space_elements.append(elem)

    # C3. Chilled Water Pipe (CHW-1) — Overhead Upper Tier (insulated OD 168.3 mm)
    for seg in chw_segs:
        elem = ifcopenshell.api.run(
            "root.create_entity", model, ifc_class="IfcPipeSegment",
            predefined_type="RIGIDSEGMENT", name=seg["name"],
        )
        elem.GlobalId = det_guid(seg["name"])
        elem.ObjectType = "ChilledWaterPipe"
        elem.Tag = seg["name"]
        add_circle_extrusion(
            model, body_ctx, elem, CHW_INSUL_R, seg["length"],
            segment_matrix_m(seg["axis"], seg["p0"], seg["length"]),
        )
        props = {
            "Service": "CHILLED_WATER",
            "PathwayTag": "CHW-1",
            "Zone": "OVERHEAD",
            "TierName": "OverheadUpper",
            "Role": seg["role"],
            "Axis": seg["axis"],
            "NominalDiameter": "DN100",
            "BareODMM": CHW_BARE_OD,
            "InsulatedODMM": CHW_INSUL_OD,
            "InsulationThicknessMM": round((CHW_INSUL_OD - CHW_BARE_OD) / 2.0, 2),
            "WidthMM": CHW_INSUL_OD,
            "HeightMM": CHW_INSUL_OD,
            "LengthMM": round(seg["length"], 2),
            "ElevationBottomMM": seg["z_bot"],
            "ElevationCenterMM": seg["z_ctr"],
            "ElevationTopMM": seg["z_top"],
            "HeadroomMM": seg["z_bot"],
            "ClearanceBelowSprinklerMM": round(Z_CEILING_DEFLECTOR - seg["z_top"], 2),
        }
        add_pset(model, elem, "Pset_DCM_Pathway", props)
        add_pset(model, elem, "Pset_DCM_ChilledWater", props)
        space_elements.append(elem)

    # --- D. Optional Diagnostic Elements: Supports (<=1500 mm on BW-1) & Taps ---
    # Compact under-busway saddle supports at <= 1450 mm spacing (Z = 2625..2645, >= 2600 headroom,
    # <= 3114 sprinkler standoff, 0.0 mm overlap with BW-1 bottom at Z = 2645).
    bw_tap_locs = [
        ("TAP-BW-A", "A", 9200.0,  4500.0),
        ("TAP-BW-B", "B", 10400.0, 4500.0),
        ("TAP-BW-C", "C", 9200.0,  9900.0),
        ("TAP-BW-D", "D", 10400.0, 9900.0),
        ("TAP-BW-E", "E", 9200.0,  15300.0),
        ("TAP-BW-F", "F", 10400.0, 15300.0),
    ]
    sup_idx = 0
    for seg in bw_segs:
        L = seg["length"]
        n_spans = max(1, int(math.ceil(L / 1450.0)))
        step = L / n_spans
        pts = [min(max(150.0, i * step), L - 150.0) for i in range(n_spans + 1)]
        clean_pts = []
        for t in pts:
            if not clean_pts or abs(t - clean_pts[-1]) > 100.0:
                clean_pts.append(t)
        x0, y0, _ = seg["p0"]
        for t in clean_pts:
            if seg["axis"] == "X":
                sx, sy = x0 + t, y0
                sw, sd = 40.0, BW_W + 12.0
            else:
                sx, sy = x0, y0 + t
                sw, sd = BW_W + 12.0, 40.0
            # Shift slightly along run if within 120 mm of any BuswayTap so zero overlap
            for _, _, tx, ty in bw_tap_locs:
                if abs(sx - tx) < 120.0 and abs(sy - ty) < 120.0:
                    if seg["axis"] == "X":
                        sx += 150.0
                    else:
                        sy += 150.0
            sup_idx += 1
            name = f"SUP-BW-{sup_idx:03d}"
            sup = ifcopenshell.api.run(
                "root.create_entity", model, ifc_class="IfcBuildingElementProxy",
                predefined_type="USERDEFINED", name=name,
            )
            sup.GlobalId = det_guid(name)
            sup.ObjectType = "BuswaySupport"
            sup.Tag = name
            add_rect_extrusion(
                model, body_ctx, sup, sw, sd, 20.0,
                facing_matrix_m(sx, sy, BW_Z_BOT - 20.0, "NORTH"),
            )
            add_pset(model, sup, "Pset_DCM_Support", {
                "SupportedService": "BW-1",
                "ParentSegment": seg["name"],
                "SpacingMM": round(step, 1),
                "MaxAllowedSpacingMM": 1500.0,
            })
            space_elements.append(sup)

    # 1) Busway taps (6 taps, Z = 2605..2645, >= 2600 headroom)
    for name, row_id, tx, ty in bw_tap_locs:
        tap = ifcopenshell.api.run(
            "root.create_entity", model, ifc_class="IfcBuildingElementProxy",
            predefined_type="USERDEFINED", name=name,
        )
        tap.GlobalId = det_guid(name)
        tap.ObjectType = "BuswayTap"
        tap.Tag = name
        add_rect_extrusion(
            model, body_ctx, tap, 120.0, BW_W, 40.0,
            facing_matrix_m(tx, ty, BW_Z_BOT - 40.0, "NORTH"),
        )
        add_pset(model, tap, "Pset_DCM_Termination", {
            "Service": "POWER",
            "ServesRow": row_id,
            "TerminationType": "BuswayTap",
        })
        space_elements.append(tap)

    # 2) Chilled Water taps (22 taps: 4 perimeter CRAHs + 18 in-row CRAHs, Z = 2805..2845, 13 mm clear above BW-1!)
    chw_tap_specs = [
        ("TAP-CHW-CRAH-01", "CRAH-01", 1710.0,  1850.0),
        ("TAP-CHW-CRAH-02", "CRAH-02", 9600.0,  1950.0),
        ("TAP-CHW-CRAH-03", "CRAH-03", 17400.0, 1950.0),
        ("TAP-CHW-CRAH-04", "CRAH-04", 25200.0, 1800.0),
    ]
    row_to_chw_y = {"A": 4500.0, "B": 4500.0, "C": 9900.0, "D": 9900.0, "E": 15300.0, "F": 15300.0}
    used_chw_taps = set()
    for c in inrow_crahs:
        tx = c["x_sw"] + c["w"] / 2.0
        ty = row_to_chw_y[c["row"]]
        while any(abs(tx - ux) < 80.0 and abs(ty - uy) < 10.0 for ux, uy in used_chw_taps):
            tx += 100.0
        used_chw_taps.add((tx, ty))
        chw_tap_specs.append((f"TAP-CHW-{c['tag']}", c["tag"], tx, ty))

    for name, crah_tag, tx, ty in chw_tap_specs:
        tap = ifcopenshell.api.run(
            "root.create_entity", model, ifc_class="IfcBuildingElementProxy",
            predefined_type="USERDEFINED", name=name,
        )
        tap.GlobalId = det_guid(name)
        tap.ObjectType = "ChilledWaterTap"
        tap.Tag = name
        add_circle_extrusion(
            model, body_ctx, tap, 30.0, 40.0,
            facing_matrix_m(tx, ty, CHW_Z_BOT - 40.0, "NORTH"),
        )
        add_pset(model, tap, "Pset_DCM_Termination", {
            "Service": "CHILLED_WATER",
            "ServesUnit": crah_tag,
            "TerminationType": "ChilledWaterTap",
        })
        space_elements.append(tap)

    # 3) Telecom drops (6 drops beneath CT-1 branches in under-floor plenum, Z = -240..-200)
    ct_drop_locs = [
        ("DROP-CT-A", "A", 9200.0,  4500.0),
        ("DROP-CT-B", "B", 10400.0, 4500.0),
        ("DROP-CT-C", "C", 9200.0,  9900.0),
        ("DROP-CT-D", "D", 10400.0, 9900.0),
        ("DROP-CT-E", "E", 9200.0,  15300.0),
        ("DROP-CT-F", "F", 10400.0, 15300.0),
    ]
    for name, row_id, tx, ty in ct_drop_locs:
        drop = ifcopenshell.api.run(
            "root.create_entity", model, ifc_class="IfcBuildingElementProxy",
            predefined_type="USERDEFINED", name=name,
        )
        drop.GlobalId = det_guid(name)
        drop.ObjectType = "TelecomDrop"
        drop.Tag = name
        add_rect_extrusion(
            model, body_ctx, drop, 100.0, 100.0, 40.0,
            facing_matrix_m(tx, ty, CT_BR_Z_BOT - 40.0, "NORTH"),
        )
        add_pset(model, drop, "Pset_DCM_Termination", {
            "Service": "TELECOM",
            "ServesRow": row_id,
            "TerminationType": "TelecomDrop",
        })
        space_elements.append(drop)

    ifcopenshell.api.run("spatial.assign_container", model, relating_structure=space, products=space_elements)

    # Stabilize GlobalIds for all IfcRoot entities (including psets & relationships)
    for idx, root in enumerate(model.by_type("IfcRoot")):
        if root.is_a("IfcPropertySet") or root.is_a("IfcRelationship"):
            root.GlobalId = det_guid(f"ROOT-{root.is_a()}-{idx:06d}")

    # Write IFC file
    out_dir = os.path.dirname(os.path.abspath(output_path))
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    model.write(output_path)

    # Write optional drawing-note reconciliation log beside the IFC
    recon_path = os.path.join(out_dir, "reconciliation.json")
    write_reconciliation_log(recon_path, ct_segs, bw_segs, chw_segs)
    return model


def write_reconciliation_log(path: str, ct_segs, bw_segs, chw_segs):
    data = {
        "project": "Meridian Data Center — Phase 1 — Data Hall 1 (MDC-2026-014)",
        "sheets_reconciled": ["A-101", "A-301", "A-601", "A-602", "M-101", "E-101", "F-101"],
        "notes": [
            {"sheet": "A-101", "item": "Room internal outline", "value_mm": [27000, 21000], "applied": "Exact IfcSpace, slabs, access floor 27000 x 21000 mm"},
            {"sheet": "A-101", "item": "Floor tile grid", "value_mm": 600, "applied": "45 x 35 tiles; SW corner origin (0,0); A-601 Excel-style tile addresses verified"},
            {"sheet": "A-101", "item": "Structural column grid", "value_mm": {"X": [8400, 16800, 25200], "Y": [8400, 16800], "size": [600, 600]}, "applied": "6 full-height IfcColumn elements Z=0..3600 mm"},
            {"sheet": "A-101", "item": "Row centerlines", "value_mm": {"A": 3000, "B": 6000, "C": 8400, "D": 11400, "E": 13800, "F": 16800}, "applied": "Cold aisles 1200 clear (B/C, D/E), hot aisles 1800 clear (A/B, C/D, E/F)"},
            {"sheet": "A-101", "item": "Cross aisle east edge", "value_mm": 11400, "applied": "Common east restart X=11400 across all 6 rows; >=1200 mm clear"},
            {"sheet": "A-101", "item": "West service strip", "value_mm": [0, 1800], "applied": "All three N-S service trunks routed strictly inside X=0..1800 mm"},
            {"sheet": "A-101", "item": "PDU alignment & east wall clearance", "value_mm": {"front_flush": True, "east_offset_from_row": 1800, "pdu06_to_east_wall": 4238}, "applied": "6 PDUs flush with served row front face, 1800 mm east of row end; 27000-(22000+762)=4238 mm"},
            {"sheet": "A-301", "item": "Finished floor & access floor panel", "value_mm": {"top": 0, "thickness": 35, "slab_top": -900}, "applied": "IfcCovering AccessFloor Z=-35..0; structural slab top Z=-900"},
            {"sheet": "A-301", "item": "Under-floor tray top clearance (ANSI/TIA-942-B 8.6.2)", "value_mm": 20, "applied": "CT-1 branches at Z=-200..-73 (38 mm clear below -35 mm panel); spine at Z=-326.5..-199.5 (573.5 mm above slab)"},
            {"sheet": "A-301", "item": "Minimum clear height (ANSI/TIA-942)", "value_mm": 2600, "applied": "Overhead BW-1 bottom Z=2645 mm, CHW-1 bottom Z=2845 mm, supports/taps >=2605 mm"},
            {"sheet": "A-301", "item": "Ceiling soffit & sprinkler deflector", "value_mm": {"soffit": 3600, "deflector_drop": 25.4, "deflector_z": 3574.6}, "applied": "63 ceiling heads with deflector at Z=3574.6 mm (A-602 rounds to +3575); overhead top <=3013.3 mm"},
            {"sheet": "A-301", "item": "In-aisle sprinkler deflector", "value_mm": {"drop_below_roof": 110, "deflector_z": 1890}, "applied": "16 in-aisle heads under CAC-BC and CAC-DE roofs at Z=1890..2000 mm"},
            {"sheet": "A-601", "item": "Cabinet schedule", "value_mm": {"C1": [600, 1200, 2000], "N1": [800, 1200, 2000], "qty": 128}, "applied": "119 C1 + 9 N1 = 128 IfcFurniture/USERDEFINED/Rack elements with footprint-center facing rotations"},
            {"sheet": "A-601", "item": "CRAH schedule", "value_mm": {"perimeter": [1200, 900, 2000], "in_row": [600, 1200, 2000], "qty": 22}, "applied": "4 perimeter CRAH-01..04 + 18 in-row CRAH-A01..F03, all within 1500 mm 2D / 2444 mm 3D of CHW-1"},
            {"sheet": "A-601", "item": "PDU schedule", "value_mm": {"plan": [762, 813], "height": 1959, "working_space": 900, "qty": 6}, "applied": "6 IfcElectricDistributionBoard units with 900 mm front clear and 1800 mm overhead dedicated space kept pipe-free"},
            {"sheet": "A-602", "item": "Cold-aisle containment", "value_mm": {"roof_w": 1400, "roof_thk": 55.5, "underside": 2000, "door_thk": 60, "door_h": 2055.5}, "applied": "4 roof panels (8400 mm each) + 8 end doors flush outside ends, zero cabinet overlap"},
            {"sheet": "A-602", "item": "CT-1 telecom ladder tray", "value_mm": [683, 127], "applied": "Routed in under-floor plenum Z=-326.5..-73 mm with Z-stacked face-to-face spine/branch joints"},
            {"sheet": "A-602", "item": "BW-1 power busway", "value_mm": [128, 147], "applied": "Routed in overhead lower tier Z=2645..2792 mm; supports spaced <=1450 mm (<=1500 mm max per NFPA 70 Art. 368)"},
            {"sheet": "M-101", "item": "CHW-1 pipe & insulation (ASHRAE 90.1 / ASTM C585)", "value_mm": {"bare_od": 114.3, "min_insul": 25.0, "coordinated_od": 168.3}, "applied": "Modeled at full insulated OD 168.3 mm in overhead upper tier Z=2845..3013.3 mm; 3 hot-aisle headers + 4 perimeter spurs"},
            {"sheet": "M-101", "item": "CHW service entry", "value_mm": [0, 9900], "applied": "CHW-1 enters at X=0, Y=9900 mm"},
            {"sheet": "E-101", "item": "Power & telecom service entry", "value_mm": [0, 9900], "applied": "BW-1 and CT-1 both enter at X=0, Y=9900 mm"},
            {"sheet": "E-101", "item": "Tray–busway separation (ANSI/TIA-942 7.3.1 Table 2)", "value_mm": 300, "applied": "Achieved 2718.0 mm vertical separation everywhere (CT-1 top -73 mm, BW-1 bottom 2645 mm)"},
            {"sheet": "E-101", "item": "PDU dedicated electrical space (NFPA 70 110.26(E))", "value_mm": 1800, "applied": "Zero CHW piping above any PDU footprint; nearest CHW header Y=4500 clears PDU-01 (Y=3213) and PDU-02 (Y=5787) by >=1202 mm"},
            {"sheet": "F-101", "item": "Sprinkler grid & standoff", "value_mm": {"spacing": 3000, "wall_offset": 1500, "standoff": 460, "ceiling_qty": 63, "inaisle_qty": 16}, "applied": "63 ceiling heads (2 relocated clear of Col B2 & C2) + 16 in-aisle heads; min clearance below ceiling deflectors = 561.3 mm (>460 mm & >450 mm NFPA 13 obstruction zone)"},
        ],
        "route_summary_m": {
            "CT-1_underfloor_m": round(sum(s["length"] for s in ct_segs) / 1000.0, 3),
            "CT-1_overhead_m": 0.0,
            "BW-1_underfloor_m": 0.0,
            "BW-1_overhead_m": round(sum(s["length"] for s in bw_segs) / 1000.0, 3),
            "CHW-1_underfloor_m": 0.0,
            "CHW-1_overhead_m": round(sum(s["length"] for s in chw_segs) / 1000.0, 3),
            "total_m": round((sum(s["length"] for s in ct_segs) + sum(s["length"] for s in bw_segs) + sum(s["length"] for s in chw_segs)) / 1000.0, 3),
        },
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def main():
    out_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join("output", "model.ifc")
    build_model(out_path)


if __name__ == "__main__":
    main()
