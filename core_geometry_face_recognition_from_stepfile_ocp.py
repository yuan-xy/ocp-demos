from OCP.STEPControl import STEPControl_Reader
from OCP.IFSelect import IFSelect_RetDone
from OCP.GeomAbs import GeomAbs_Plane, GeomAbs_Cylinder, GeomAbs_Cone, GeomAbs_Sphere, GeomAbs_Torus, GeomAbs_BezierSurface, GeomAbs_BSplineSurface, GeomAbs_SurfaceOfRevolution, GeomAbs_SurfaceOfExtrusion, GeomAbs_OffsetSurface, GeomAbs_OtherSurface
from OCP.TopoDS import TopoDS_Face, TopoDS
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE
from OCP.gp import gp_Pln, gp_Cylinder, gp_Cone, gp_Sphere, gp_Torus

from final_ocp_display import show_object, show_all, red_color, green_color, blue_color, yellow_color, magenta_color, cyan_color

import os


def read_step_file(filename):
    """read the STEP file and returns a compound"""
    step_reader = STEPControl_Reader()
    status = step_reader.ReadFile(filename)
    if status == IFSelect_RetDone:
        step_reader.TransferRoot(1)
        a_shape = step_reader.Shape(1)
    else:
        raise RuntimeError(f"Error: can't read file {filename}")
    return a_shape


def recognize_face(a_face):
    """Takes a TopoDS shape and tries to identify its nature
    whether it is a plane a cylinder a torus etc.
    if a plane, returns the normal
    if a cylinder, returns the radius
    """
    surf = BRepAdaptor_Surface(a_face, True)
    surf_type = surf.GetType()
    
    if surf_type == GeomAbs_Plane:
        print("--> plane")
        gp_pln = surf.Plane()
        location = gp_pln.Location()
        normal = gp_pln.Axis().Direction()
        print(f"--> Location (global coordinates) {location.X()} {location.Y()} {location.Z()}")
        print(f"--> Normal (global coordinates) {normal.X()} {normal.Y()} {normal.Z()}")
        return "plane", location, normal
    elif surf_type == GeomAbs_Cylinder:
        print("--> cylinder")
        gp_cyl = surf.Cylinder()
        location = gp_cyl.Location()
        axis = gp_cyl.Axis().Direction()
        radius = gp_cyl.Radius()
        print(f"--> Location (global coordinates) {location.X()} {location.Y()} {location.Z()}")
        print(f"--> Axis (global coordinates) {axis.X()} {axis.Y()} {axis.Z()}")
        print(f"--> Radius: {radius}")
        return "cylinder", location, axis, radius
    elif surf_type == GeomAbs_Cone:
        print("--> cone")
        gp_cone = surf.Cone()
        location = gp_cone.Location()
        axis = gp_cone.Axis().Direction()
        radius = gp_cone.RefRadius()
        angle = gp_cone.SemiAngle()
        print(f"--> Location (global coordinates) {location.X()} {location.Y()} {location.Z()}")
        print(f"--> Axis (global coordinates) {axis.X()} {axis.Y()} {axis.Z()}")
        print(f"--> RefRadius: {radius}, SemiAngle: {angle}")
        return "cone", location, axis, radius, angle
    elif surf_type == GeomAbs_Sphere:
        print("--> sphere")
        gp_sphere = surf.Sphere()
        location = gp_sphere.Location()
        radius = gp_sphere.Radius()
        print(f"--> Location (global coordinates) {location.X()} {location.Y()} {location.Z()}")
        print(f"--> Radius: {radius}")
        return "sphere", location, radius
    elif surf_type == GeomAbs_Torus:
        print("--> torus")
        gp_torus = surf.Torus()
        location = gp_torus.Location()
        axis = gp_torus.Axis().Direction()
        major_radius = gp_torus.MajorRadius()
        minor_radius = gp_torus.MinorRadius()
        print(f"--> Location (global coordinates) {location.X()} {location.Y()} {location.Z()}")
        print(f"--> Axis (global coordinates) {axis.X()} {axis.Y()} {axis.Z()}")
        print(f"--> MajorRadius: {major_radius}, MinorRadius: {minor_radius}")
        return "torus", location, axis, major_radius, minor_radius
    else:
        print(f"Surface type not implemented: {surf_type}")
        return "other", None


if __name__ == "__main__":
    # Load the STEP file
    step_file = os.path.join("assets", "models", "face_recognition_sample_part.stp")
    if not os.path.exists(step_file):
        raise FileNotFoundError(f"STEP file not found: {step_file}")
    
    shape = read_step_file(step_file)
    
    # Display the whole shape
    show_object(shape, color=blue_color())
    
    # Traverse all faces and recognize them
    explorer = TopExp_Explorer()
    explorer.Init(shape, TopAbs_FACE)
    
    face_count = 0
    plane_count = 0
    cylinder_count = 0
    other_count = 0
    
    while explorer.More():
        face = TopoDS.Face_s(explorer.Current())
        
        # Color faces based on their type for visualization
        result = recognize_face(face)
        face_type = result[0] if result else "unknown"
        
        if face_type == "plane":
            show_object(face, color=green_color(), alpha=0.5)
            plane_count += 1
        elif face_type == "cylinder":
            show_object(face, color=red_color(), alpha=0.5)
            cylinder_count += 1
        elif face_type == "cone":
            show_object(face, color=yellow_color(), alpha=0.5)
            other_count += 1
        elif face_type == "sphere":
            show_object(face, color=magenta_color(), alpha=0.5)
            other_count += 1
        elif face_type == "torus":
            show_object(face, color=cyan_color(), alpha=0.5)
            other_count += 1
        else:
            other_count += 1
        
        face_count += 1
        explorer.Next()
    
    print(f"\n=== Recognition Summary ===")
    print(f"Total faces: {face_count}")
    print(f"Planes: {plane_count}")
    print(f"Cylinders: {cylinder_count}")
    print(f"Other surfaces: {other_count}")
    
    # Show all objects in a single window
    show_all()