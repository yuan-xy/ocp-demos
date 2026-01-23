"""
Demonstrates B-spline curve creation and display using OCP with VTK integration.
"""

from OCP.gp import gp_Pnt2d
from OCP.Geom2dAPI import Geom2dAPI_Interpolate, Geom2dAPI_PointsToBSpline
from OCP.TColgp import TColgp_HArray1OfPnt2d, TColgp_Array1OfPnt2d

from final_ocp_display import show_object, show_all, red_color, green_color, blue_color, yellow_color


# First B-spline: Using TColgp_Array1OfPnt2d
array = TColgp_Array1OfPnt2d(1, 5)
array.SetValue(1, gp_Pnt2d(0, 0))
array.SetValue(2, gp_Pnt2d(1, 2))
array.SetValue(3, gp_Pnt2d(2, 3))
array.SetValue(4, gp_Pnt2d(4, 3))
array.SetValue(5, gp_Pnt2d(5, 5))

bspline_1 = Geom2dAPI_PointsToBSpline(array).Curve()

# Second B-spline: Using TColgp_HArray1OfPnt2d with interpolation
harray = TColgp_HArray1OfPnt2d(1, 5)
harray.SetValue(1, gp_Pnt2d(0, 0))
harray.SetValue(2, gp_Pnt2d(1, 2))
harray.SetValue(3, gp_Pnt2d(2, 3))
harray.SetValue(4, gp_Pnt2d(4, 3))
harray.SetValue(5, gp_Pnt2d(5, 5))

anInterpolation = Geom2dAPI_Interpolate(harray, False, 0.01)
anInterpolation.Perform()
bspline_2 = anInterpolation.Curve()

# Third B-spline: Using different points with periodicity
harray2 = TColgp_HArray1OfPnt2d(1, 5)
harray2.SetValue(1, gp_Pnt2d(11, 0))
harray2.SetValue(2, gp_Pnt2d(12, 2))
harray2.SetValue(3, gp_Pnt2d(13, 3))
harray2.SetValue(4, gp_Pnt2d(15, 3))
harray2.SetValue(5, gp_Pnt2d(16, 5))

anInterpolation2 = Geom2dAPI_Interpolate(harray2, True, 0.01)
anInterpolation2.Perform()
bspline_3 = anInterpolation2.Curve()


# Convert 2D curves to edges for display

from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge
from OCP.Geom import Geom_Plane
from OCP.gp import gp_Ax3, gp_Pln

# Create XY plane surface for curve projection
plane = gp_Pln(gp_Ax3())
geom_plane = Geom_Plane(plane)

edge1 = BRepBuilderAPI_MakeEdge(bspline_1, geom_plane).Edge()
edge2 = BRepBuilderAPI_MakeEdge(bspline_2, geom_plane).Edge()
edge3 = BRepBuilderAPI_MakeEdge(bspline_3, geom_plane).Edge()


show_object(edge1, name="B-spline 1", options={'color': red_color()})
show_object(edge2, name="B-spline 2", options={'color': green_color()})
show_object(edge3, name="B-spline 3", options={'color': blue_color()})

# Display control points from harray
for i in range(1, 6):
    pnt2d = harray(i)
    from OCP.gp import gp_Pnt
    from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeVertex
    vertex = BRepBuilderAPI_MakeVertex(gp_Pnt(pnt2d.X(), pnt2d.Y(), 0)).Vertex()
    show_object(vertex, options={'color': yellow_color()})

# Display control points from harray2
for i in range(1, 6):
    pnt2d = harray2(i)
    from OCP.gp import gp_Pnt
    from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeVertex
    vertex = BRepBuilderAPI_MakeVertex(gp_Pnt(pnt2d.X(), pnt2d.Y(), 0)).Vertex()
    show_object(vertex, options={'color': yellow_color()})

show_all()

