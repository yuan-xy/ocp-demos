from OCP.gp import gp_Pnt
from OCP.GeomAPI import GeomAPI_Interpolate
from OCP.TColgp import TColgp_HArray1OfPnt
from OCP.GeomLib import GeomLib
from OCP.GeomConvert import GeomConvert
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge, BRepBuilderAPI_MakeVertex
from OCP.BRepLib import BRepLib_MakeVertex

from final_ocp_display import show_object, show_all, red_color, green_color, blue_color


# a bspline from three points
points = TColgp_HArray1OfPnt(1, 3)
points.SetValue(1, gp_Pnt(0, 0, 0))
points.SetValue(2, gp_Pnt(1, 1, 0))
points.SetValue(3, gp_Pnt(2, 3, 4))

interpolator = GeomAPI_Interpolate(points, False, 1e-6)
interpolator.Perform()
curve_to_extend = interpolator.Curve()

# Create edge from curve
edge1 = BRepBuilderAPI_MakeEdge(curve_to_extend).Edge()
show_object(edge1, color=blue_color())

# Extend the curve to another point
new_pnt = gp_Pnt(2.5, 6, -1)

# Display this new point
vertex = BRepLib_MakeVertex(new_pnt).Vertex()
show_object(vertex, color=red_color())

# Extend the curve
CONTINUITY = 1  # degree of continuity 1, 2 or 3
AFTER = True  # insert the new point at the end of the curve
extended_curve = GeomLib.ExtendCurveToPoint_s(curve_to_extend, new_pnt, CONTINUITY, AFTER)

if extended_curve is not None:
    show_object(BRepBuilderAPI_MakeEdge(extended_curve).Edge(), color=blue_color())
else:
    print("Error: Curve extension (GeomLib.ExtendCurveToPoint_s) failed.")

points2 = TColgp_HArray1OfPnt(1, 4)
points2.SetValue(1, gp_Pnt(0, 0, 0))
points2.SetValue(2, gp_Pnt(1, 1, 0))
points2.SetValue(3, gp_Pnt(2, 3, 4))
points2.SetValue(4, gp_Pnt(2.5, 6, -1))

interpolator2 = GeomAPI_Interpolate(points2, False, 1e-6)
interpolator2.Perform()
curve_to_extend2 = interpolator2.Curve()

# Create edge from curve
edge12 = BRepBuilderAPI_MakeEdge(curve_to_extend2).Edge()
show_object(edge12, color=red_color())


show_all()