import math
from OCP.gp import (
    gp_Pnt,
    gp_Sphere,
    gp_Ax3,
    gp_Dir,
    gp_Circ,
    gp_Ax2,
    gp_Pnt2d,
    gp_Dir2d,
)
from OCP.BRepBuilderAPI import (
    BRepBuilderAPI_MakeEdge,
    BRepBuilderAPI_MakeFace,
    BRepBuilderAPI_MakeWire,
)
from OCP.TColgp import TColgp_Array2OfPnt
from OCP.GeomAPI import GeomAPI_PointsToBSplineSurface
from OCP.GeomAbs import GeomAbs_C2
from OCP.GeomAbs import *
from OCP.Geom2d import Geom2d_Line

from final_ocp_display import show_object, show_all, red_color, green_color, blue_color, yellow_color, rgb_color

p1 = gp_Pnt()
p2 = gp_Pnt()
p3 = gp_Pnt()
p4 = gp_Pnt()
p5 = gp_Pnt()
p6 = gp_Pnt()
p1.SetCoord(-15, 200, 10)
p2.SetCoord(5, 204, 0)
p3.SetCoord(15, 200, 0)
p4.SetCoord(-15, 20, 15)
p5.SetCoord(-5, 20, 0)
p6.SetCoord(15, 20, 35)
array = TColgp_Array2OfPnt(1, 3, 1, 2)
array.SetValue(1, 1, p1)
array.SetValue(2, 1, p2)
array.SetValue(3, 1, p3)
array.SetValue(1, 2, p4)
array.SetValue(2, 2, p5)
array.SetValue(3, 2, p6)
curve = GeomAPI_PointsToBSplineSurface(array, 3, 8, GeomAbs_C2, 0.001).Surface()
red_face = BRepBuilderAPI_MakeFace(curve, 1e-6)
show_object(red_face.Face(), color=red_color())

row_start = array.LowerRow()
row_end = array.UpperRow()
col_start = array.LowerCol()
col_end = array.UpperCol()

for i in range(row_start, row_end + 1):
    for j in range(col_start, col_end + 1):
        pnt2d = array.__call__(i, j)
        from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeVertex
        vertex = BRepBuilderAPI_MakeVertex(gp_Pnt(pnt2d.X(), pnt2d.Y(), 0)).Vertex()
        show_object(vertex, options={'color': yellow_color()})


show_all()