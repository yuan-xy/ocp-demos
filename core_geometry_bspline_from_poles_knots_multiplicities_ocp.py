from OCP.gp import gp_Pnt
from OCP.TColgp import TColgp_Array1OfPnt
from OCP.TColStd import TColStd_Array1OfReal, TColStd_Array1OfInteger
from OCP.Geom import Geom_BSplineCurve
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeVertex, BRepBuilderAPI_MakeEdge
from OCP.BRepLib import BRepLib_MakeVertex

from final_ocp_display import show_object, show_all, red_color, green_color, blue_color


# Define curve degree (cubic B-spline)
degree = 3

# Define control points in 3D space
points = [
    gp_Pnt(0, 0, 1),  # Start point
    gp_Pnt(1, 2, 0),  # First control point
    gp_Pnt(2, -1, -1),  # Second control point
    gp_Pnt(3, 1, 2),  # Third control point
    gp_Pnt(4, -2, 3),  # Fourth control point
    gp_Pnt(5, 0, -4),  # End point
]

# Convert points list to OCC array structure (indices start at 1 in OCC)
poles = TColgp_Array1OfPnt(1, len(points))
for i, point in enumerate(points, 1):
    poles.SetValue(i, point)

# Define knot vector (parameter values where the curve segments join)
knot_values = [0, 0.3, 0.7, 1]  # Normalized parameter range [0,1]
knots = TColStd_Array1OfReal(1, len(knot_values))
for i, k in enumerate(knot_values, 1):
    knots.SetValue(i, k)

# Define multiplicities (affecting curve continuity at knots)
# 4 at ends (degree+1) ensures curve passes through end points
# 1 for interior knots gives maximum continuity
mult_values = [4, 1, 1, 4]
multiplicities = TColStd_Array1OfInteger(1, len(mult_values))
for i, m in enumerate(mult_values, 1):
    multiplicities.SetValue(i, m)

# Create B-spline curve from poles, knots, multiplicities and degree
bspline_curve = Geom_BSplineCurve(poles, knots, multiplicities, degree)

# Create edge from curve
edge = BRepBuilderAPI_MakeEdge(bspline_curve).Edge()
show_object(edge, color=blue_color())

# Display poles as vertices
for p in points:
    vertex = BRepLib_MakeVertex(p).Vertex()
    show_object(vertex, color=red_color())

show_all()