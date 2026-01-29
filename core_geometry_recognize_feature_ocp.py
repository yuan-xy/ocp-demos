#!/usr/bin/env python

import os

from final_ocp_display import show_object, show_all, red_color, green_color, blue_color, yellow_color, magenta_color, cyan_color

from OCP.GeomAbs import GeomAbs_Plane, GeomAbs_Cylinder, GeomAbs_BSplineSurface
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.TopoDS import TopoDS_Face, TopoDS_Shape, TopoDS
from OCP.IFSelect import IFSelect_RetDone
from OCP.STEPControl import STEPControl_Reader
from OCP.TopAbs import TopAbs_FACE
from OCP.TopExp import TopExp_Explorer


def read_step_file(filename):
    """Read a STEP file and return the shape"""
    reader = STEPControl_Reader()
    status = reader.ReadFile(filename)
    
    if status != IFSelect_RetDone:
        raise ValueError("Error reading STEP file")
    
    # Transfer all roots
    reader.TransferRoots()
    shape = reader.OneShape()
    return shape


def recognize_face(a_face):
    """Takes a TopoDS face and identifies its nature
    whether it is a plane, cylinder, etc.
    """
    if not isinstance(a_face, TopoDS_Face):
        print("Error: Input is not a TopoDS_Face")
        return
    
    surf = BRepAdaptor_Surface(a_face, True)
    surf_type = surf.GetType()
    
    if surf_type == GeomAbs_Plane:
        print("Identified Plane Geometry")
        gp_pln = surf.Plane()
        location = gp_pln.Location()
        normal = gp_pln.Axis().Direction()
        print(f"--> Location: ({location.X()}, {location.Y()}, {location.Z()})")
        print(f"--> Normal: ({normal.X()}, {normal.Y()}, {normal.Z()})")
        
    elif surf_type == GeomAbs_Cylinder:
        print("Identified Cylinder Geometry")
        gp_cyl = surf.Cylinder()
        location = gp_cyl.Location()
        axis = gp_cyl.Axis().Direction()
        radius = gp_cyl.Radius()
        print(f"--> Location: ({location.X()}, {location.Y()}, {location.Z()})")
        print(f"--> Axis: ({axis.X()}, {axis.Y()}, {axis.Z()})")
        print(f"--> Radius: {radius}")
        
    elif surf_type == GeomAbs_BSplineSurface:
        print("Identified BSplineSurface Geometry")
        # Additional analysis could be done here
        
    else:
        print(f"Surface type {surf_type} recognition not implemented")


def recognize_batch():
    """Process all faces in the STEP file"""
    # Load STEP file
    step_file = os.path.join("..", "pythonocc-demos", "assets", "models", "as1_pe_203.stp")
    if not os.path.exists(step_file):
        print(f"STEP file not found: {step_file}")
        return
    
    shp = read_step_file(step_file)
    
    # Show the shape
    show_object(shp, color=blue_color())
    
    # Count and analyze faces
    face_count = 0
    explorer = TopExp_Explorer(shp, TopAbs_FACE)
    while explorer.More():
        face_shape = explorer.Current()
        face = TopoDS.Face_s(face_shape)
        if not face.IsNull():
            face_count += 1
            print(f"\n--- Analyzing Face {face_count} ---")
            recognize_face(face)
        explorer.Next()
    
    print(f"\nTotal faces analyzed: {face_count}")


if __name__ == "__main__":
    recognize_batch()
    show_all()