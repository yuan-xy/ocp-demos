from OCP.gp import gp_Pnt2d, gp_Dir2d, gp_Circ2d, gp_Ax2d
from OCP.Geom2dAPI import Geom2dAPI_InterCurveCurve
from OCP.Geom2d import Geom2d_Circle
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge2d
from OCP.BRepLib import BRepLib_MakeVertex
from OCP.gp import gp_Pnt

from final_ocp_display import show_object, show_all, red_color, green_color, blue_color


def make_edge2d(curve2d):
    """Convert a Geom2d_Curve to a TopoDS_Edge"""
    edge = BRepBuilderAPI_MakeEdge2d(curve2d).Edge()
    return edge


# two 2d circles that intersect at two points
circle_1 = Geom2d_Circle(gp_Circ2d(gp_Ax2d(gp_Pnt2d(0, 0), gp_Dir2d(1, 0)), 10))
circle_2 = Geom2d_Circle(gp_Circ2d(gp_Ax2d(gp_Pnt2d(10, 0), gp_Dir2d(1, 0)), 12))

intersector = Geom2dAPI_InterCurveCurve(circle_1, circle_2)
nb_segments = intersector.NbSegments()
print(f"Number of segments: {nb_segments}")

nb_points = intersector.NbPoints()
print(f"Number of points: {nb_points}")

p_1 = intersector.Point(1)
p_2 = intersector.Point(2)
print(f"Point 1 coordinates: ({p_1.X()}, {p_1.Y()})")
print(f"Point 2 coordinates: ({p_2.X()}, {p_2.Y()})")

# Display circles as edges
edge1 = make_edge2d(circle_1)
edge2 = make_edge2d(circle_2)
show_object(edge1, color=blue_color())
show_object(edge2, color=green_color())

# Display intersection points as vertices
vertex1 = BRepLib_MakeVertex(gp_Pnt(p_1.X(), p_1.Y(), 0)).Vertex()
vertex2 = BRepLib_MakeVertex(gp_Pnt(p_2.X(), p_2.Y(), 0)).Vertex()
show_object(vertex1, color=red_color())
show_object(vertex2, color=red_color())

show_all()