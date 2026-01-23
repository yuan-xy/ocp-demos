"""OCP version of core_geometry_nurbs.py
Demonstrates NURBS curve creation and display using OCP with VTK integration."""

from OCP.gp import gp_Pnt
from OCP.TColgp import TColgp_Array1OfPnt
from OCP.TColStd import TColStd_Array1OfReal, TColStd_Array1OfInteger
from OCP.Geom import Geom_BSplineCurve
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge, BRepBuilderAPI_MakeVertex

from final_ocp_display import show_object, show_all, red_color, green_color, blue_color

poles = TColgp_Array1OfPnt(1, 3)
poles.SetValue(1, gp_Pnt(0, 0, 0))
poles.SetValue(2, gp_Pnt(1, 1, 0))
poles.SetValue(3, gp_Pnt(2, 0, 0))

weights = TColStd_Array1OfReal(1, 3)
weights.SetValue(1, 1.0)
weights.SetValue(2, 2.0)
weights.SetValue(3, 1.0)

knots = TColStd_Array1OfReal(1, 2)
knots.SetValue(1, 0)
knots.SetValue(2, 1)

multiplicities = TColStd_Array1OfInteger(1, 2)
multiplicities.SetValue(1, 3)
multiplicities.SetValue(2, 3)

degree = 2
periodic = False
check_rational = True
curve = Geom_BSplineCurve(
    poles, weights, knots, multiplicities, degree, periodic, check_rational
)

edge = BRepBuilderAPI_MakeEdge(curve).Edge()
show_object(edge, options={'color': red_color()})

for i in range(1, 4):
    vertex = BRepBuilderAPI_MakeVertex(poles(i)).Vertex()
    show_object(vertex, options={'color': green_color()})

show_all()