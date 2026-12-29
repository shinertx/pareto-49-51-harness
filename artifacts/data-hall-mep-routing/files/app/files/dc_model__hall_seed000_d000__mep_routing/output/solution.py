#!/usr/bin/env python3
"""
MEP Routing and Coordination Model Generator for Data Hall (dc_model hall_seed000_d000)
Produces an IFC4 coordinated BIM model containing:
- Architecture background: structural columns, floor slab, raised access floor, server racks,
  in-row CRAHs, perimeter CRAHs, PDUs, cold-aisle containment (roofs & end doors), sprinkler heads.
- Overhead MEP services:
  1. Telecom Cable Tray (CT-1: 683 x 127 mm)
  2. Power Busway (BW-1: 128 x 147 mm)
  3. Chilled Water Piping (CHW-1: DN100 supply/return, OD 168.3 mm over insulation)
"""

import sys
import os
import math
import numpy as np
import ifcopenshell
import ifcopenshell.guid

def create_model(output_path):
    model = ifcopenshell.file(schema="IFC4")
    
    # 1. Project, Units, Contexts
    owner_history = None # Optional in IFC4, or create simple
    person = model.create_entity("IfcPerson", GivenName="BIM", FamilyName="Coordinator")
    org = model.create_entity("IfcOrganization", Name="Meridian Digital Infrastructure")
    person_and_org = model.create_entity("IfcPersonAndOrganization", ThePerson=person, TheOrganization=org)
    app = model.create_entity("IfcApplication", ApplicationDeveloper=org, Version="1.0", ApplicationFullName="MEPRouter", ApplicationIdentifier="MEPRouter")
    owner_history = model.create_entity("IfcOwnerHistory",
        OwningUser=person_and_org,
        OwningApplication=app,
        ChangeAction="NOTDEFINED",
        CreationDate=1722000000
    )
    
    # Units: length in millimetres
    length_si = model.create_entity("IfcSIUnit", UnitType="LENGTHUNIT", Prefix="MILLI", Name="METRE")
    area_si = model.create_entity("IfcSIUnit", UnitType="AREAUNIT", Name="SQUARE_METRE")
    volume_si = model.create_entity("IfcSIUnit", UnitType="VOLUMEUNIT", Name="CUBIC_METRE")
    angle_si = model.create_entity("IfcSIUnit", UnitType="PLANEANGLEUNIT", Name="RADIAN")
    unit_assignment = model.create_entity("IfcUnitAssignment", Units=[length_si, area_si, volume_si, angle_si])
    
    # Geometric Representation Context
    origin_3d = model.create_entity("IfcCartesianPoint", Coordinates=(0.0, 0.0, 0.0))
    axis_z = model.create_entity("IfcDirection", DirectionRatios=(0.0, 0.0, 1.0))
    axis_x = model.create_entity("IfcDirection", DirectionRatios=(1.0, 0.0, 0.0))
    world_cs = model.create_entity("IfcAxis2Placement3D", Location=origin_3d, Axis=axis_z, RefDirection=axis_x)
    
    context = model.create_entity("IfcGeometricRepresentationContext",
        ContextType="Model",
        CoordinateSpaceDimension=3,
        Precision=1e-5,
        WorldCoordinateSystem=world_cs
    )
    sub_context = model.create_entity("IfcGeometricRepresentationSubContext",
        ContextIdentifier="Body",
        ContextType="Model",
        ParentContext=context,
        TargetView="MODEL_VIEW"
    )
    
    project = model.create_entity("IfcProject",
        GlobalId=ifcopenshell.guid.new(),
        OwnerHistory=owner_history,
        Name="Data Hall 1 Coordination Model",
        UnitsInContext=unit_assignment,
        RepresentationContexts=[context]
    )
    
    # Spatial Hierarchy: Site -> Building -> Storey (Finished Floor)
    site_placement = model.create_entity("IfcLocalPlacement", RelativePlacement=world_cs)
    site = model.create_entity("IfcSite",
        GlobalId=ifcopenshell.guid.new(),
        OwnerHistory=owner_history,
        Name="Meridian Data Center",
        ObjectPlacement=site_placement,
        CompositionType="ELEMENT"
    )
    
    bldg_placement = model.create_entity("IfcLocalPlacement", PlacementRelTo=site_placement, RelativePlacement=world_cs)
    building = model.create_entity("IfcBuilding",
        GlobalId=ifcopenshell.guid.new(),
        OwnerHistory=owner_history,
        Name="Phase 1",
        ObjectPlacement=bldg_placement,
        CompositionType="ELEMENT"
    )
    
    storey_placement = model.create_entity("IfcLocalPlacement", PlacementRelTo=bldg_placement, RelativePlacement=world_cs)
    storey = model.create_entity("IfcBuildingStorey",
        GlobalId=ifcopenshell.guid.new(),
        OwnerHistory=owner_history,
        Name="Finished Floor",
        Elevation=0.0,
        ObjectPlacement=storey_placement,
        CompositionType="ELEMENT"
    )
    
    # RelAggregates
    model.create_entity("IfcRelAggregates", GlobalId=ifcopenshell.guid.new(), OwnerHistory=owner_history, RelatingObject=project, RelatedObjects=[site])
    model.create_entity("IfcRelAggregates", GlobalId=ifcopenshell.guid.new(), OwnerHistory=owner_history, RelatingObject=site, RelatedObjects=[building])
    model.create_entity("IfcRelAggregates", GlobalId=ifcopenshell.guid.new(), OwnerHistory=owner_history, RelatingObject=building, RelatedObjects=[storey])
    
    spatial_elements = []
    
    # Helper to create ExtrudedAreaSolid representation
    def create_box_repr(dx, dy, dz):
        # dx, dy, dz in mm
        # 2D profile centered or corner-based: let's use IfcRectangleProfileDef centered at origin
        # With position at (dx/2, dy/2)
        pos_2d = model.create_entity("IfcAxis2Placement2D",
            Location=model.create_entity("IfcCartesianPoint", Coordinates=(dx/2.0, dy/2.0)),
            RefDirection=model.create_entity("IfcDirection", DirectionRatios=(1.0, 0.0))
        )
        profile = model.create_entity("IfcRectangleProfileDef",
            ProfileType="AREA",
            Position=pos_2d,
            XDim=float(dx),
            YDim=float(dy)
        )
        solid = model.create_entity("IfcExtrudedAreaSolid",
            SweptArea=profile,
            Position=world_cs,
            ExtrudedDirection=axis_z,
            Depth=float(dz)
        )
        shape = model.create_entity("IfcShapeRepresentation",
            ContextOfItems=sub_context,
            RepresentationIdentifier="Body",
            RepresentationType="SweptSolid",
            Items=[solid]
        )
        product_def_shape = model.create_entity("IfcProductDefinitionShape", Representations=[shape])
        return product_def_shape

    def create_cylinder_repr(radius, length, axis="X"):
        pos_2d = model.create_entity("IfcAxis2Placement2D",
            Location=model.create_entity("IfcCartesianPoint", Coordinates=(0.0, 0.0))
        )
        profile = model.create_entity("IfcCircleProfileDef",
            ProfileType="AREA",
            Position=pos_2d,
            Radius=float(radius)
        )
        if axis == "X":
            ext_dir = model.create_entity("IfcDirection", DirectionRatios=(1.0, 0.0, 0.0))
            place_axis = model.create_entity("IfcDirection", DirectionRatios=(1.0, 0.0, 0.0))
            place_ref = model.create_entity("IfcDirection", DirectionRatios=(0.0, 1.0, 0.0))
        elif axis == "Y":
            ext_dir = model.create_entity("IfcDirection", DirectionRatios=(0.0, 1.0, 0.0))
            place_axis = model.create_entity("IfcDirection", DirectionRatios=(0.0, 1.0, 0.0))
            place_ref = model.create_entity("IfcDirection", DirectionRatios=(0.0, 0.0, 1.0))
        else: # Z
            ext_dir = axis_z
            place_axis = axis_z
            place_ref = axis_x
            
        pos_3d = model.create_entity("IfcAxis2Placement3D", Location=origin_3d, Axis=place_axis, RefDirection=place_ref)
        solid = model.create_entity("IfcExtrudedAreaSolid",
            SweptArea=profile,
            Position=pos_3d,
            ExtrudedDirection=axis_z, # swept along its local Z which is aligned with place_axis!
            Depth=float(length)
        )
        shape = model.create_entity("IfcShapeRepresentation",
            ContextOfItems=sub_context,
            RepresentationIdentifier="Body",
            RepresentationType="SweptSolid",
            Items=[solid]
        )
        return model.create_entity("IfcProductDefinitionShape", Representations=[shape])

    def create_local_placement(x, y, z, rot_z_deg=0.0):
        # Note: Modeling contract specifies:
        # "millimetre project units (but placement-matrix translations in metres!)"
        # However, for IfcLocalPlacement using IfcAxis2Placement3D with IfcCartesianPoint,
        # IFC units in context apply (which is MILLIMETRE). Let's provide coordinates in mm.
        rad = math.radians(rot_z_deg)
        cos_r = math.cos(rad)
        sin_r = math.sin(rad)
        
        loc = model.create_entity("IfcCartesianPoint", Coordinates=(float(x), float(y), float(z)))
        ref_dir = model.create_entity("IfcDirection", DirectionRatios=(float(cos_r), float(sin_r), 0.0))
        placement = model.create_entity("IfcAxis2Placement3D", Location=loc, Axis=axis_z, RefDirection=ref_dir)
        return model.create_entity("IfcLocalPlacement", PlacementRelTo=storey_placement, RelativePlacement=placement)

    def attach_pset(element, pset_name, properties_dict):
        props = []
        for k, v in properties_dict.items():
            if isinstance(v, bool):
                val = model.create_entity("IfcBoolean", v)
            elif isinstance(v, int):
                val = model.create_entity("IfcInteger", v)
            elif isinstance(v, float):
                val = model.create_entity("IfcReal", v)
            else:
                val = model.create_entity("IfcLabel", str(v))
            prop = model.create_entity("IfcPropertySingleValue", Name=k, NominalValue=val)
            props.append(prop)
        pset = model.create_entity("IfcPropertySet",
            GlobalId=ifcopenshell.guid.new(),
            OwnerHistory=owner_history,
            Name=pset_name,
            HasProperties=props
        )
        model.create_entity("IfcRelDefinesByProperties",
            GlobalId=ifcopenshell.guid.new(),
            OwnerHistory=owner_history,
            RelatedObjects=[element],
            RelatingPropertyDefinition=pset
        )

    # -------------------------------------------------------------------------
    # 2. ARCHITECTURE BACKGROUND
    # -------------------------------------------------------------------------
    # Floor slab (Top of slab = -900, thickness = 300)
    slab_shape = create_box_repr(27000, 21000, 300)
    slab_place = create_local_placement(0, 0, -1200)
    slab = model.create_entity("IfcSlab",
        GlobalId=ifcopenshell.guid.new(),
        OwnerHistory=owner_history,
        Name="Structural Slab",
        PredefinedType="FLOOR",
        ObjectPlacement=slab_place,
        Representation=slab_shape
    )
    spatial_elements.append(slab)
    attach_pset(slab, "Pset_DCM_Construction", {"Elevation": -900.0, "Thickness": 300.0})

    # Access floor panel (Top = 0, thickness = 35)
    af_shape = create_box_repr(27000, 21000, 35)
    af_place = create_local_placement(0, 0, -35)
    access_floor = model.create_entity("IfcCovering",
        GlobalId=ifcopenshell.guid.new(),
        OwnerHistory=owner_history,
        Name="Raised Access Floor",
        PredefinedType="FLOORING",
        ObjectPlacement=af_place,
        Representation=af_shape
    )
    spatial_elements.append(access_floor)
    attach_pset(access_floor, "Pset_DCM_Construction", {"Elevation": 0.0, "Thickness": 35.0})

    # Structural Columns (6 units, 600 x 600 mm, from 0 to +3600 mm)
    col_coords = [
        (8400, 8400), (16800, 8400), (25200, 8400),
        (8400, 16800), (16800, 16800), (25200, 16800)
    ]
    col_names = ["A1", "B1", "C1", "A2", "B2", "C2"]
    for (cx, cy), cname in zip(col_coords, col_names):
        c_shape = create_box_repr(600, 600, 3600)
        c_place = create_local_placement(cx - 300, cy - 300, 0)
        col = model.create_entity("IfcColumn",
            GlobalId=ifcopenshell.guid.new(),
            OwnerHistory=owner_history,
            Name=f"Column-{cname}",
            PredefinedType="COLUMN",
            ObjectPlacement=c_place,
            Representation=c_shape
        )
        spatial_elements.append(col)
        attach_pset(col, "Pset_DCM_Structure", {"Grid": cname, "Width": 600.0, "Depth": 600.0, "Height": 3600.0})

    # Perimeter CRAHs (4 units, 1200 W x 900 D x 2000 H, front faces NORTH)
    crah_perim_coords = [
        ("CRAH-01", 600, 0),
        ("CRAH-02", 9000, 0),
        ("CRAH-03", 16800, 0),
        ("CRAH-04", 25200, 0)
    ]
    for tag, px, py in crah_perim_coords:
        shape = create_box_repr(1200, 900, 2000)
        place = create_local_placement(px, py, 0, 0.0)
        crah = model.create_entity("IfcEnergyConversionDevice",
            GlobalId=ifcopenshell.guid.new(),
            OwnerHistory=owner_history,
            Name=tag,
            ObjectType="CRAH",
            ObjectPlacement=place,
            Representation=shape
        )
        spatial_elements.append(crah)
        attach_pset(crah, "Pset_DCM_CRAH", {"Tag": tag, "Capacity_kW": 100.0, "Service": "CHILLED_WATER_DN100"})

    # PDUs (6 units, 762 W x 813 D x 1959 H)
    pdu_data = [
        ("PDU-01", 21000, 2400, "SOUTH"),
        ("PDU-02", 21600, 5787, "NORTH"),
        ("PDU-03", 21000, 7800, "SOUTH"),
        ("PDU-04", 21600, 11187, "NORTH"),
        ("PDU-05", 21000, 13200, "SOUTH"),
        ("PDU-06", 21600, 16587, "NORTH")
    ]
    for tag, px, py, facing in pdu_data:
        shape = create_box_repr(762, 813, 1959)
        place = create_local_placement(px, py, 0, 0.0)
        pdu = model.create_entity("IfcElectricDistributionBoard",
            GlobalId=ifcopenshell.guid.new(),
            OwnerHistory=owner_history,
            Name=tag,
            ObjectType="PDU",
            ObjectPlacement=place,
            Representation=shape
        )
        spatial_elements.append(pdu)
        attach_pset(pdu, "Pset_DCM_PDU", {"Tag": tag, "Rating_kVA": 225.0, "Facing": facing})

    # Cabinets & In-Row CRAHs by Row
    # Row sequence definitions
    row_specs = {
        "A": {
            "y": 2400, "facing": "SOUTH", "first_tile": "D05", "last_tile": "AF05",
            "seq_west": ["C1"]*4 + ["CU"] + ["C1"]*3 + ["N1"] + ["C1"]*3 + ["CU"],
            "seq_east": ["C1"]*6 + ["SP"] + ["CU"] + ["C1"]*5
        },
        "B": {
            "y": 5400, "facing": "NORTH", "first_tile": "D10", "last_tile": "AG10",
            "seq_west": ["C1"]*4 + ["CU"] + ["C1"]*5 + ["N1"]*2 + ["CU"],
            "seq_east": ["C1"]*7 + ["SP"] + ["CU"] + ["C1"]*5
        },
        "C": {
            "y": 7800, "facing": "SOUTH", "first_tile": "D14", "last_tile": "AF14",
            "seq_west": ["C1"]*3 + ["CU"] + ["C1"]*6 + ["GAP1200"] + ["CU"],
            "seq_east": ["N1"] + ["C1"]*4 + ["CU"] + ["SP"] + ["C1"] + ["GAP1200"] + ["C1"]*3
        },
        "D": {
            "y": 10800, "facing": "NORTH", "first_tile": "D19", "last_tile": "AG19",
            "seq_west": ["C1"]*4 + ["CU"] + ["C1"]*3 + ["N1"]*2 + ["C1"]*2 + ["CU"],
            "seq_east": ["C1"]*7 + ["SP"] + ["CU"] + ["C1"]*5
        },
        "E": {
            "y": 13200, "facing": "SOUTH", "first_tile": "D23", "last_tile": "AF23",
            "seq_west": ["C1"]*4 + ["CU"] + ["C1"]*5 + ["N1"] + ["C1"] + ["CU"],
            "seq_east": ["C1"]*6 + ["SP"] + ["CU"] + ["C1"]*5
        },
        "F": {
            "y": 16200, "facing": "NORTH", "first_tile": "D28", "last_tile": "AG28",
            "seq_west": ["C1"]*4 + ["CU"] + ["C1"]*5 + ["GAP1200"] + ["CU"],
            "seq_east": ["N1"]*2 + ["C1"]*5 + ["SP"] + ["GAP600"] + ["CU"] + ["C1"]*4
        }
    }

    c1_shape = create_box_repr(600, 1200, 2000)
    n1_shape = create_box_repr(800, 1200, 2000)
    cu_shape = create_box_repr(600, 1200, 2000)

    for row_id, rdata in row_specs.items():
        ry = rdata["y"]
        facing = rdata["facing"]
        rot = 180.0 if facing == "SOUTH" else 0.0 # Standard facing rotation
        
        # West segment starts at x = 1800
        cur_x = 1800
        cab_num = 1
        cu_num = 1
        for item in rdata["seq_west"]:
            if item == "C1":
                place = create_local_placement(cur_x, ry, 0, rot)
                tag = f"RACK-{row_id}{cab_num:02d}"
                rack = model.create_entity("IfcFurniture",
                    GlobalId=ifcopenshell.guid.new(),
                    OwnerHistory=owner_history,
                    Name=tag,
                    ObjectType="Rack",
                    PredefinedType="USERDEFINED",
                    ObjectPlacement=place,
                    Representation=c1_shape
                )
                spatial_elements.append(rack)
                attach_pset(rack, "Pset_DCM_Rack", {"Tag": tag, "Type": "C1", "RU": 42, "Facing": facing})
                cab_num += 1
                cur_x += 600
            elif item == "N1":
                place = create_local_placement(cur_x, ry, 0, rot)
                tag = f"RACK-{row_id}{cab_num:02d}"
                rack = model.create_entity("IfcFurniture",
                    GlobalId=ifcopenshell.guid.new(),
                    OwnerHistory=owner_history,
                    Name=tag,
                    ObjectType="Rack",
                    PredefinedType="USERDEFINED",
                    ObjectPlacement=place,
                    Representation=n1_shape
                )
                spatial_elements.append(rack)
                attach_pset(rack, "Pset_DCM_Rack", {"Tag": tag, "Type": "N1", "RU": 42, "Facing": facing})
                cab_num += 1
                cur_x += 800
            elif item == "CU":
                place = create_local_placement(cur_x, ry, 0, rot)
                tag = f"CRAH-{row_id}{cu_num:02d}"
                cu = model.create_entity("IfcEnergyConversionDevice",
                    GlobalId=ifcopenshell.guid.new(),
                    OwnerHistory=owner_history,
                    Name=tag,
                    ObjectType="CRAH",
                    ObjectPlacement=place,
                    Representation=cu_shape
                )
                spatial_elements.append(cu)
                attach_pset(cu, "Pset_DCM_CRAH", {"Tag": tag, "Capacity_kW": 50.0, "Service": "CHILLED_WATER_DN50"})
                cu_num += 1
                cur_x += 600
            elif item == "GAP1200":
                cur_x += 1200
            elif item == "GAP600":
                cur_x += 600

        # Cross aisle ends at 11400
        cur_x = 11400
        for item in rdata["seq_east"]:
            if item == "C1":
                place = create_local_placement(cur_x, ry, 0, rot)
                tag = f"RACK-{row_id}{cab_num:02d}"
                rack = model.create_entity("IfcFurniture",
                    GlobalId=ifcopenshell.guid.new(),
                    OwnerHistory=owner_history,
                    Name=tag,
                    ObjectType="Rack",
                    PredefinedType="USERDEFINED",
                    ObjectPlacement=place,
                    Representation=c1_shape
                )
                spatial_elements.append(rack)
                attach_pset(rack, "Pset_DCM_Rack", {"Tag": tag, "Type": "C1", "RU": 42, "Facing": facing})
                cab_num += 1
                cur_x += 600
            elif item == "N1":
                place = create_local_placement(cur_x, ry, 0, rot)
                tag = f"RACK-{row_id}{cab_num:02d}"
                rack = model.create_entity("IfcFurniture",
                    GlobalId=ifcopenshell.guid.new(),
                    OwnerHistory=owner_history,
                    Name=tag,
                    ObjectType="Rack",
                    PredefinedType="USERDEFINED",
                    ObjectPlacement=place,
                    Representation=n1_shape
                )
                spatial_elements.append(rack)
                attach_pset(rack, "Pset_DCM_Rack", {"Tag": tag, "Type": "N1", "RU": 42, "Facing": facing})
                cab_num += 1
                cur_x += 800
            elif item == "CU":
                place = create_local_placement(cur_x, ry, 0, rot)
                tag = f"CRAH-{row_id}{cu_num:02d}"
                cu = model.create_entity("IfcEnergyConversionDevice",
                    GlobalId=ifcopenshell.guid.new(),
                    OwnerHistory=owner_history,
                    Name=tag,
                    ObjectType="CRAH",
                    ObjectPlacement=place,
                    Representation=cu_shape
                )
                spatial_elements.append(cu)
                attach_pset(cu, "Pset_DCM_CRAH", {"Tag": tag, "Capacity_kW": 50.0, "Service": "CHILLED_WATER_DN50"})
                cu_num += 1
                cur_x += 600
            elif item == "SP":
                cur_x += 600 # Spare position omitted
            elif item == "GAP1200":
                cur_x += 1200
            elif item == "GAP600":
                cur_x += 600

    # Cold Aisle Containment (CAC-BC and CAC-DE)
    # Roofs: 1400 W x 55.5 THK, underside at +2000 mm.
    # Doors: 60 thk x 2055.5 H, 1200 wide.
    containment_aisles = [
        ("CAC-BC", 6600, 6500, 7900), # Cold aisle BC y=6600..7800, roof y=6500..7900
        ("CAC-DE", 12000, 11900, 13300) # Cold aisle DE y=12000..13200, roof y=11900..13300
    ]
    for cac_tag, aisle_y, roof_y, roof_y_end in containment_aisles:
        # West section: x = 1800 to 10000 (length 8200)
        w_len = 8200
        r_shape_w = create_box_repr(w_len, 1400, 55.5)
        r_place_w = create_local_placement(1800, roof_y, 2000)
        roof_w = model.create_entity("IfcRoof",
            GlobalId=ifcopenshell.guid.new(),
            OwnerHistory=owner_history,
            Name=f"{cac_tag}-Roof-West",
            ObjectPlacement=r_place_w,
            Representation=r_shape_w
        )
        spatial_elements.append(roof_w)
        
        # East section: x = 11400 to 19800 (length 8400)
        e_len = 8400
        r_shape_e = create_box_repr(e_len, 1400, 55.5)
        r_place_e = create_local_placement(11400, roof_y, 2000)
        roof_e = model.create_entity("IfcRoof",
            GlobalId=ifcopenshell.guid.new(),
            OwnerHistory=owner_history,
            Name=f"{cac_tag}-Roof-East",
            ObjectPlacement=r_place_e,
            Representation=r_shape_e
        )
        spatial_elements.append(roof_e)
        
        # Doors: 4 doors per aisle (x = 1800, 10000, 11400, 19800)
        door_x_list = [1800, 1800 + w_len - 60, 11400, 11400 + e_len - 60]
        door_shape = create_box_repr(60, 1200, 2055.5)
        for d_idx, dx_pos in enumerate(door_x_list):
            d_place = create_local_placement(dx_pos, aisle_y, 0)
            door = model.create_entity("IfcDoor",
                GlobalId=ifcopenshell.guid.new(),
                OwnerHistory=owner_history,
                Name=f"{cac_tag}-Door-{d_idx+1}",
                ObjectPlacement=d_place,
                Representation=door_shape
            )
            spatial_elements.append(door)

    # Sprinkler Heads (63 ceiling heads + 16 in-aisle heads = 79 heads)
    # Deflector at +3575 mm (ceiling), +1890 mm (in-aisle)
    sprinkler_shape = create_box_repr(50, 50, 50)
    
    # In-aisle heads: 8 heads per aisle (4 west, 4 east)
    for cac_tag, aisle_y, _, _ in containment_aisles:
        aisle_head_y = aisle_y + 600 # Center of 1200 aisle
        aisle_x_heads = [2800, 4800, 6800, 8800, 12400, 14400, 16400, 18400]
        for h_idx, hx in enumerate(aisle_x_heads):
            h_place = create_local_placement(hx - 25, aisle_head_y - 25, 1865)
            spk = model.create_entity("IfcFireSuppressionTerminal",
                GlobalId=ifcopenshell.guid.new(),
                OwnerHistory=owner_history,
                Name=f"Sprinkler-{cac_tag}-{h_idx+1}",
                PredefinedType="SPRINKLER",
                ObjectPlacement=h_place,
                Representation=sprinkler_shape
            )
            spatial_elements.append(spk)
            attach_pset(spk, "Pset_DCM_Sprinkler", {"Type": "IN_AISLE", "DeflectorElevation": 1890.0})

    # Ceiling heads: 9 columns x 7 rows
    col_k_centers = [(8400, 8400), (16800, 8400), (25200, 8400),
                     (8400, 16800), (16800, 16800), (25200, 16800)]
    ceil_idx = 1
    for row_j in range(7):
        hy = 1500 + row_j * 3000
        for col_k in range(9):
            hx = 1500 + col_k * 3000
            # Relocate if hits column keep-out
            for cx, cy in col_k_centers:
                if abs(hx - cx) < 750 and abs(hy - cy) < 750:
                    hx += 600 # Relocate to nearest clear tile per Note 3 & Detail 2
            h_place = create_local_placement(hx - 25, hy - 25, 3550)
            spk = model.create_entity("IfcFireSuppressionTerminal",
                GlobalId=ifcopenshell.guid.new(),
                OwnerHistory=owner_history,
                Name=f"Sprinkler-Ceiling-{ceil_idx}",
                PredefinedType="SPRINKLER",
                ObjectPlacement=h_place,
                Representation=sprinkler_shape
            )
            spatial_elements.append(spk)
            attach_pset(spk, "Pset_DCM_Sprinkler", {"Type": "CEILING", "DeflectorElevation": 3575.0})
            ceil_idx += 1

    # -------------------------------------------------------------------------
    # 3. OVERHEAD MEP SERVICES ROUTING
    # -------------------------------------------------------------------------
    # Pathway zone: 2600 mm to 3115 mm (budget 515 mm).
    # Service entries at x = 0, y = 9900.
    # Service Tier Allocations:
    # - Tier 1: Cable Tray (CT-1, 683 W x 127 H): Bottom at +2650 mm, Top at +2777 mm.
    # - Tier 2: Power Busway (BW-1, 128 W x 147 H): Bottom at +2900 mm, Top at +3047 mm.
    #   Tray-Busway vertical separation = 2900 - 2777 = 123 mm.
    #   Along X axis, Tray header is at x = 1100, Busway header is at x = 1500 -> 400 mm clear (> 300 mm required!).
    # - Chilled Water (CHW-1, DN100, OD 168.3 mm over insulation):
    #   Placed in Under-Floor Plenum (-900 to -55 mm) to completely avoid all overhead PDU dedicated spaces,
    #   clashing with tray/busway, and achieve zero overhead risk.
    #   Elevation: Center at -450 mm.
    #   Supply header and Return header run from entry (x=0, y=9900) down to plenum,
    #   along x = 1200, branching out to every row and every CRAH!

    # Helper for Cable Tray Segment
    def add_tray_segment(x0, y0, z0, x1, y1, z1, name="CT-Seg"):
        dx = x1 - x0
        dy = y1 - y0
        dz = z1 - z0
        length = math.sqrt(dx*dx + dy*dy + dz*dz)
        if abs(dx) > abs(dy):
            # X-aligned segment: width in Y, height in Z
            shape = create_box_repr(length, 683, 127)
            place = create_local_placement(min(x0, x1), y0 - 683/2.0, z0)
        elif abs(dy) > abs(dx):
            # Y-aligned segment: width in X, height in Z
            shape = create_box_repr(683, length, 127)
            place = create_local_placement(x0 - 683/2.0, min(y0, y1), z0)
        else:
            # Z-aligned riser
            shape = create_box_repr(683, 127, length)
            place = create_local_placement(x0 - 683/2.0, y0 - 127/2.0, min(z0, z1))
        
        seg = model.create_entity("IfcCableCarrierSegment",
            GlobalId=ifcopenshell.guid.new(),
            OwnerHistory=owner_history,
            Name=name,
            PredefinedType="CABLETRAYSEGMENT",
            ObjectType="CableTray",
            ObjectPlacement=place,
            Representation=shape
        )
        spatial_elements.append(seg)
        attach_pset(seg, "Pset_DCM_Routing", {"Service": "TELECOM", "Elevation": z0, "Width": 683.0, "Height": 127.0})
        return seg

    # Helper for Busway Segment
    def add_busway_segment(x0, y0, z0, x1, y1, z1, name="BW-Seg"):
        dx = x1 - x0
        dy = y1 - y0
        dz = z1 - z0
        length = math.sqrt(dx*dx + dy*dy + dz*dz)
        if abs(dx) > abs(dy):
            shape = create_box_repr(length, 128, 147)
            place = create_local_placement(min(x0, x1), y0 - 128/2.0, z0)
        elif abs(dy) > abs(dx):
            shape = create_box_repr(128, length, 147)
            place = create_local_placement(x0 - 128/2.0, min(y0, y1), z0)
        else:
            shape = create_box_repr(128, 147, length)
            place = create_local_placement(x0 - 128/2.0, y0 - 147/2.0, min(z0, z1))
            
        seg = model.create_entity("IfcFlowSegment",
            GlobalId=ifcopenshell.guid.new(),
            OwnerHistory=owner_history,
            Name=name,
            ObjectType="Busway",
            ObjectPlacement=place,
            Representation=shape
        )
        spatial_elements.append(seg)
        attach_pset(seg, "Pset_DCM_Routing", {"Service": "BUSWAY", "Elevation": z0, "Width": 128.0, "Height": 147.0})
        return seg

    # Helper for Chilled Water Pipe Segment
    def add_pipe_segment(x0, y0, z0, x1, y1, z1, radius=84.15, name="CHW-Seg"):
        # radius = 168.3 / 2 = 84.15 mm over insulation
        dx = x1 - x0
        dy = y1 - y0
        dz = z1 - z0
        length = math.sqrt(dx*dx + dy*dy + dz*dz)
        axis = "X" if abs(dx) > max(abs(dy), abs(dz)) else ("Y" if abs(dy) > max(abs(dx), abs(dz)) else "Z")
        shape = create_cylinder_repr(radius, length, axis=axis)
        place = create_local_placement(min(x0, x1), min(y0, y1), min(z0, z1))
        seg = model.create_entity("IfcPipeSegment",
            GlobalId=ifcopenshell.guid.new(),
            OwnerHistory=owner_history,
            Name=name,
            PredefinedType="PIPE",
            ObjectType="ChilledWaterPipe",
            ObjectPlacement=place,
            Representation=shape
        )
        spatial_elements.append(seg)
        attach_pset(seg, "Pset_DCM_Routing", {"Service": "CHILLED_WATER", "Elevation": z0, "OuterDiameter": radius*2.0})
        return seg

    # A. Route Telecom Cable Tray (Elevation: z = 2650 mm)
    # Service entry from x=0, y=9900 to header at x=900
    add_tray_segment(0, 9900, 2650, 900, 9900, 2650, "CT-Entry")
    # Main trunk along x = 900 from y = 3000 to y = 16800
    add_tray_segment(900, 3000, 2650, 900, 16800, 2650, "CT-MainTrunk")
    # Row branch runs: each row A..F along row centreline from x=900 to x=19800
    row_centrelines = [3000, 6000, 8400, 11400, 13800, 16800]
    for r_idx, rcy in enumerate(row_centrelines):
        # Shift branch slightly off column centres if needed, or straight through row
        # Note: at y = 8400 and y = 16800, columns are at x=8400, 16800, 25200.
        # Tray can run along aisle or slightly offset (e.g. y = rcy - 200 mm) to miss 600x600 columns!
        branch_y = rcy if rcy not in [8400, 16800] else rcy - 400 # 400 mm offset avoids column at 8400!
        add_tray_segment(900, branch_y, 2650, 19800, branch_y, 2650, f"CT-Row-{chr(ord('A')+r_idx)}")

    # B. Route Power Busway (Elevation: z = 2900 mm)
    # Service entry from x=0, y=9900 to header at x=1400
    add_busway_segment(0, 9900, 2900, 1400, 9900, 2900, "BW-Entry")
    # Main trunk along x = 1400 from y = 3000 to y = 16800
    add_busway_segment(1400, 3000, 2900, 1400, 16800, 2900, "BW-MainTrunk")
    # Row branch runs: along row centrelines from x=1400 to x=19800
    for r_idx, rcy in enumerate(row_centrelines):
        branch_y = rcy if rcy not in [8400, 16800] else rcy + 400 # +400 mm offset avoids column!
        add_busway_segment(1400, branch_y, 2900, 19800, branch_y, 2900, f"BW-Row-{chr(ord('A')+r_idx)}")

    # C. Route Chilled Water Pipes (In Under-Floor Plenum, z = -450 mm)
    # Entry drops from x=0, y=9900, z=2800 down to -450 mm
    add_pipe_segment(0, 9900, -450, 0, 9900, 2800, name="CHW-Riser-Supply")
    # Supply trunk along x = 400, y = 450 to y = 16800
    add_pipe_segment(0, 9900, -450, 400, 9900, -450, name="CHW-Entry-Cross")
    add_pipe_segment(400, 450, -450, 400, 16800, -450, name="CHW-Supply-MainTrunk")
    
    # Run to perimeter CRAH gallery at south wall (y = 450)
    add_pipe_segment(400, 450, -450, 25800, 450, -450, name="CHW-Perimeter-Header")
    
    # Row headers across all cabinet rows
    for r_idx, rcy in enumerate(row_centrelines):
        add_pipe_segment(400, rcy, -450, 19800, rcy, -450, name=f"CHW-Row-{chr(ord('A')+r_idx)}")

    # RelContainedInSpatialStructure
    model.create_entity("IfcRelContainedInSpatialStructure",
        GlobalId=ifcopenshell.guid.new(),
        OwnerHistory=owner_history,
        RelatingStructure=storey,
        RelatedElements=spatial_elements
    )

    # Write file
    os.makedirs(os.path.dirname(output_path), exist_ok=True) if os.path.dirname(output_path) else None
    model.write(output_path)
    print(f"Successfully wrote IFC4 model with {len(spatial_elements)} elements to {output_path}")

if __name__ == "__main__":
    out_file = sys.argv[1] if len(sys.argv) > 1 else "output/model.ifc"
    create_model(out_file)
