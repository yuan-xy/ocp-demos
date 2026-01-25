import random
import os
from OCP.gp import gp_Pnt, gp_Ax2, gp_Dir, gp_XYZ
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeVertex
from OCP.Bnd import Bnd_OBB
from OCP.BRepTools import BRepTools
from OCP.TopoDS import TopoDS_Shape
from OCP.BRep import BRep_Builder

from final_ocp_display import show_object, show_all, red_color, green_color, blue_color, yellow_color


def convert_bnd_to_shape(the_box):
    """Converts a bounding box to a box shape."""
    barycenter = the_box.Center()
    x_dir = the_box.XDirection()
    y_dir = the_box.YDirection()
    z_dir = the_box.ZDirection()
    half_x = the_box.XHSize()
    half_y = the_box.YHSize()
    half_z = the_box.ZHSize()
    
    x_vec = gp_XYZ(x_dir.X(), x_dir.Y(), x_dir.Z())
    y_vec = gp_XYZ(y_dir.X(), y_dir.Y(), y_dir.Z())
    z_vec = gp_XYZ(z_dir.X(), z_dir.Y(), z_dir.Z())
    point = gp_Pnt(barycenter.X(), barycenter.Y(), barycenter.Z())
    axes = gp_Ax2(point, gp_Dir(z_dir), gp_Dir(x_dir))
    axes.SetLocation(
        gp_Pnt(point.XYZ() - x_vec * half_x - y_vec * half_y - z_vec * half_z)
    )
    box = BRepPrimAPI_MakeBox(axes, 2.0 * half_x, 2.0 * half_y, 2.0 * half_z).Shape()
    return box


def compute_obb_for_point_cloud():
    """Compute oriented bounding box for a random point cloud"""
    print("=== Point Cloud OBB ===")
    obb1 = Bnd_OBB()
    num_points = 10
    
    points = []
    for _ in range(num_points):
        x = random.uniform(100, 500)
        y = random.uniform(100, 500)
        z = random.uniform(100, 500)
        p = BRepBuilderAPI_MakeVertex(gp_Pnt(x, y, z)).Shape()
        points.append(p)
        BRepBndLib.AddOBB_s(p, obb1)
    
    # Display points
    for point in points:
        show_object(point, color=red_color())
    
    # Convert OBB to shape and display
    obb_shape1 = convert_bnd_to_shape(obb1)
    show_object(obb_shape1, color=green_color(), alpha=0.5)
    
    print(f"Computed OBB for {num_points} random points")
    print(f"Center: ({obb1.Center().X():.2f}, {obb1.Center().Y():.2f}, {obb1.Center().Z():.2f})")
    print(f"X Direction: ({obb1.XDirection().X():.2f}, {obb1.XDirection().Y():.2f}, {obb1.XDirection().Z():.2f})")
    print(f"Y Direction: ({obb1.YDirection().X():.2f}, {obb1.YDirection().Y():.2f}, {obb1.YDirection().Z():.2f})")
    print(f"Z Direction: ({obb1.ZDirection().X():.2f}, {obb1.ZDirection().Y():.2f}, {obb1.ZDirection().Z():.2f})")
    
    return obb_shape1


def compute_obb_for_brep_file():
    """Compute oriented bounding box for a BREP file"""
    print("\n=== BREP File OBB ===")
    
    # Check if the file exists
    brep_path = "/mnt/c/git/OpenCascade/pythonocc-demos/assets/models/cylinder_head.brep"
    if not os.path.exists(brep_path):
        print(f"Warning: BREP file not found at {brep_path}")
        print("Skipping BREP OBB computation")
        return None
    
    # Load the BREP file
    cylinder_head = TopoDS_Shape()
    builder = BRep_Builder()
    BRepTools.Read_s(cylinder_head, brep_path, builder)
    
    # Compute OBB
    obb2 = Bnd_OBB()
    BRepBndLib.AddOBB_s(cylinder_head, obb2, True, True, True)
    
    # Display the cylinder head
    show_object(cylinder_head, color=blue_color())
    
    # Convert OBB to shape and display
    obb_shape2 = convert_bnd_to_shape(obb2)
    show_object(obb_shape2, color=yellow_color(), alpha=0.5)
    
    print(f"Loaded BREP file: {os.path.basename(brep_path)}")
    print(f"Center: ({obb2.Center().X():.2f}, {obb2.Center().Y():.2f}, {obb2.Center().Z():.2f})")
    print(f"XHSize: {obb2.XHSize():.2f}, YHSize: {obb2.YHSize():.2f}, ZHSize: {obb2.ZHSize():.2f}")
    
    return cylinder_head, obb_shape2


if __name__ == "__main__":
    print("Computing Oriented Bounding Boxes (OBB)")
    print("-" * 40)
    
    # Part 1: Point cloud OBB
    point_cloud_obb = compute_obb_for_point_cloud()
    
    # Part 2: BREP file OBB (if file exists)
    brep_result = compute_obb_for_brep_file()
    
    print("\n=== Display Legend ===")
    print("Red: Random points")
    print("Green: OBB for point cloud")
    if brep_result:
        print("Blue: Cylinder head BREP model")
        print("Yellow: OBB for cylinder head")
    
    show_all()