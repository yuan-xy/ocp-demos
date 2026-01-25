from OCP.gp import gp_Pnt2d, gp_Pln
from OCP.Geom import Geom_Plane
from OCP.FairCurve import FairCurve_MinimalVariation, FairCurve_AnalysisCode
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge

from final_ocp_display import show_object, show_all, red_color, green_color, blue_color

import math


def error_code(n):
    errors = {
        0: "FairCurve_OK",
        1: "FairCurve_NotConverged",
        2: "FairCurve_InfiniteSliding",
        3: "FairCurve_NullHeight",
    }
    return errors[n]


def batten_curve(pt1, pt2, height, slope, angle1, angle2):
    fc = FairCurve_MinimalVariation(pt1, pt2, height, slope)
    fc.SetConstraintOrder1(2)
    fc.SetConstraintOrder2(2)
    fc.SetAngle1(angle1)
    fc.SetAngle2(angle2)
    fc.SetHeight(height)
    fc.SetSlope(slope)
    fc.SetFreeSliding(True)
    
    success = fc.Compute(FairCurve_AnalysisCode.FairCurve_OK)
    if success:
        print("FairCurve computation successful")
    else:
        print("FairCurve computation failed")
    
    return fc.Curve()


if __name__ == "__main__":
    # Define curve parameters
    pt1 = gp_Pnt2d(0.0, 0.0)
    pt2 = gp_Pnt2d(0.0, 120.0)
    height = 100.0
    
    # Create a plane for the 3D edge
    pl = Geom_Plane(gp_Pln())
    
    # Generate several curves with different slopes and angles
    curves = []
    for i in range(0, 6):  # Reduced from 40 to 6 for simplicity
        slope = i / 100.0
        bc = batten_curve(pt1, pt2, height, slope, math.radians(i), math.radians(-i))
        
        # Create edge from curve
        edge = BRepBuilderAPI_MakeEdge(bc, pl).Edge()
        curves.append(edge)
        
        # Display each edge with different color
        color_idx = i % 3
        if color_idx == 0:
            show_object(edge, color=red_color(), alpha=0.7)
        elif color_idx == 1:
            show_object(edge, color=green_color(), alpha=0.7)
        else:
            show_object(edge, color=blue_color(), alpha=0.7)
    
    # Also show the start and end points as vertices
    from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeVertex
    from OCP.gp import gp_Pnt
    
    v1 = BRepBuilderAPI_MakeVertex(gp_Pnt(pt1.X(), pt1.Y(), 0)).Vertex()
    v2 = BRepBuilderAPI_MakeVertex(gp_Pnt(pt2.X(), pt2.Y(), 0)).Vertex()
    
    show_object(v1, color=red_color())
    show_object(v2, color=green_color())
    
    # Show all objects in a single window
    show_all()