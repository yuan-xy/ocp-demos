"""OCP version of core_geometry_axis.py
Demonstrates coordinate axis creation and display using OCP."""

from OCP.gp import gp_Pnt, gp_Dir, gp_Ax3
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeVertex

from final_ocp_display import show_object, show_all, red_color, green_color

p1 = gp_Pnt(2.0, 3.0, 4.0)
d = gp_Dir(4.0, 5.0, 6.0)
a = gp_Ax3(p1, d)
a_IsDirect = a.Direct()
print("a is direct:", a_IsDirect)

p2 = gp_Pnt(5.0, 3.0, 4.0)
a2 = gp_Ax3(p2, d)
a2.YReverse()
a2_IsDirect = a2.Direct()
print("a2 is direct:", a2_IsDirect)

vertex1 = BRepBuilderAPI_MakeVertex(p1).Vertex()
vertex2 = BRepBuilderAPI_MakeVertex(p2).Vertex()

show_object(vertex1, options={'color': red_color()})
show_object(vertex2, options={'color': green_color()})

show_all()