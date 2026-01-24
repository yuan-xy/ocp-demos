import sys
from math import pi

from OCP.gp import gp_Pnt
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace
from OCP.TColgp import TColgp_Array2OfPnt
from OCP.GeomAPI import GeomAPI_PointsToBSplineSurface
from OCP.GeomAbs import GeomAbs_C2
from OCP.ShapeAnalysis import ShapeAnalysis_Surface

from final_ocp_display import show_object, show_all, red_color, green_color, blue_color, yellow_color

def build_surf():
    p1 = gp_Pnt(-15, 200, 10)
    p2 = gp_Pnt(5, 204, 0)
    p3 = gp_Pnt(15, 200, 0)
    p4 = gp_Pnt(-15, 20, 15)
    p5 = gp_Pnt(-5, 20, 0)
    p6 = gp_Pnt(15, 20, 35)

    array = TColgp_Array2OfPnt(1, 3, 1, 2)
    array.SetValue(1, 1, p1)
    array.SetValue(2, 1, p2)
    array.SetValue(3, 1, p3)
    array.SetValue(1, 2, p4)
    array.SetValue(2, 2, p5)
    array.SetValue(3, 2, p6)
    bspl_surf = GeomAPI_PointsToBSplineSurface(array, 3, 8, GeomAbs_C2, 0.001).Surface()
    return bspl_surf

def build_points_network(bspl_srf):
    """Creates a list of gp_Pnt points from a bspline surface"""
    # first create a face
    face = BRepBuilderAPI_MakeFace(bspl_srf, 1e-6).Face()
    
    # For BSpline surfaces, UV bounds are typically [0, 1]
    umin, umax, vmin, vmax = 0.0, 1.0, 0.0, 1.0
    print("Using default UV Bounds:", umin, umax, vmin, vmax)

    pnts = []
    sas = ShapeAnalysis_Surface(bspl_srf)

    u = umin
    while u < umax:
        v = vmin
        while v < vmax:
            p = sas.Value(u, v)
            print("u=", u, " v=", v, "->X=", p.X(), " Y=", p.Y(), " Z=", p.Z())
            pnts.append(p)
            v += 0.1
        u += 0.1
    return pnts

if __name__ == "__main__":
    surf = build_surf()
    # Convert surface to face for display
    face = BRepBuilderAPI_MakeFace(surf, 1e-6).Face()
    show_object(face, color=blue_color())
    
    pts = build_points_network(surf)
    # Note: show_object doesn't directly display gp_Pnt, so we can only display the surface
    show_all()