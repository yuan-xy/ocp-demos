from OCP.gp import gp_Pnt, gp_Ax2, gp_Circ
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge, BRepBuilderAPI_MakeVertex

from final_ocp_display import show_object, show_all, red_color, green_color, blue_color, cyan_color


def make_vertex(pnt):
    return BRepBuilderAPI_MakeVertex(pnt).Vertex()


def make_edge(p1, p2=None):
    if p2 is None:
        # Assume p1 is a curve
        return BRepBuilderAPI_MakeEdge(p1).Edge()
    else:
        # Two points
        return BRepBuilderAPI_MakeEdge(p1, p2).Edge()


def compute_minimal_distance_between_cubes():
    """compute the minimal distance between 2 cubes
    the line between the 2 points is rendered in cyan
    """
    b1 = BRepPrimAPI_MakeBox(gp_Pnt(100, 0, 0), 10.0, 10.0, 10.0).Shape()
    b2 = BRepPrimAPI_MakeBox(gp_Pnt(45, 45, 45), 10.0, 10.0, 10.0).Shape()
    
    show_object(b1, color=red_color())
    show_object(b2, color=green_color())
    
    dss = BRepExtrema_DistShapeShape(b1, b2)
    dss.Perform()
    
    assert dss.IsDone()
    
    print("Minimal distance between cubes: ", dss.Value())
    
    # Create edge connecting the closest points
    p1 = dss.PointOnShape1(1)
    p2 = dss.PointOnShape2(1)
    connecting_edge = make_edge(p1, p2)
    show_object(connecting_edge, color=cyan_color())
    
    # Show the closest points as vertices
    show_object(make_vertex(p1), color=cyan_color())
    show_object(make_vertex(p2), color=cyan_color())
    
    return dss.Value()


def compute_minimal_distance_between_circles():
    """compute the minimal distance between 2 circles
    here the minimal distance overlaps the intersection of the circles
    the points are rendered to indicate the locations
    """
    L = gp_Pnt(4, 10, 0)
    M = gp_Pnt(10, 16, 0)
    
    Laxis = gp_Ax2()
    Maxis = gp_Ax2()
    Laxis.SetLocation(L)
    Maxis.SetLocation(M)
    
    r1 = 12.0
    r2 = 15.0
    Lcircle = gp_Circ(Laxis, r1)
    Mcircle = gp_Circ(Maxis, r2)
    
    l_edge = make_edge(Lcircle)
    m_edge = make_edge(Mcircle)
    
    show_object(l_edge, color=blue_color())
    show_object(m_edge, color=red_color())
    
    # compute the minimal distance between 2 circles
    dss = BRepExtrema_DistShapeShape(l_edge, m_edge)
    
    print("Minimal distance between circles: ", dss.Value())
    print(f"Number of solutions: {dss.NbSolution()}")
    
    for i in range(1, dss.NbSolution() + 1):
        pnt = dss.PointOnShape1(i)
        vertex = make_vertex(pnt)
        show_object(vertex, color=green_color())
        print(f"Solution {i}: point at ({pnt.X()}, {pnt.Y()}, {pnt.Z()})")
    
    return dss.Value()


if __name__ == "__main__":
    cube_distance = compute_minimal_distance_between_cubes()
    circle_distance = compute_minimal_distance_between_circles()
    
    print("\n=== Summary ===")
    print(f"Cube-to-cube minimal distance: {cube_distance}")
    print(f"Circle-to-circle minimal distance: {circle_distance}")
    
    show_all()