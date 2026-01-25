from OCP.gp import gp_Pnt2d, gp_Dir2d, gp_Ax22d, gp_Parab2d, gp_Pnt, gp_Pln
from OCP.GCE2d import GCE2d_MakeParabola
from OCP.Geom2d import Geom2d_TrimmedCurve, Geom2d_Curve
from OCP.Geom import Geom_Plane
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeVertex

from final_ocp_display import show_object, show_all, red_color, green_color, blue_color


def create_and_display_parabola():
    """Create a 2D parabola and display it in 3D space"""
    
    # P is the vertex point
    # P and D give the axis of symmetry
    # 6 is the focal length of the parabola
    a_pnt = gp_Pnt2d(2, 3)
    a_dir = gp_Dir2d(4, 5)
    an_ax = gp_Ax22d(a_pnt, a_dir, True)
    para = gp_Parab2d(an_ax, 6)
    
    # Create parabola curve
    aParabola = GCE2d_MakeParabola(para)
    if not aParabola.IsDone():
        print("Failed to create parabola")
        return
    
    gParabola = aParabola.Value()
    
    # Trim the curve
    aTrimmedCurve = Geom2d_TrimmedCurve(gParabola, -100, 100, True)
    
    # Display vertex point in 3D (z=0 plane)
    vertex_3d = gp_Pnt(a_pnt.X(), a_pnt.Y(), 0)
    vertex_shape = BRepBuilderAPI_MakeVertex(vertex_3d).Vertex()
    show_object(vertex_shape, color=red_color())
    
    # Create a plane for the 2D curve (z=0 plane)
    plane = Geom_Plane(gp_Pln())
    
    # Convert 2D curve to 3D edge
    parabola_edge = BRepBuilderAPI_MakeEdge(aTrimmedCurve, plane).Edge()
    show_object(parabola_edge, color=blue_color())
    
    # Print information
    print("=== 2D Parabola ===")
    print(f"Vertex: ({a_pnt.X()}, {a_pnt.Y()})")
    print(f"Direction: ({a_dir.X()}, {a_dir.Y()})")
    print(f"Focal length: 6")
    print(f"Parameter range: [-100, 100]")
    print("\n=== Display Legend ===")
    print("Red: Vertex point (converted to 3D)")
    print("Blue: Parabola curve (in z=0 plane)")
    
    return vertex_shape, parabola_edge


if __name__ == "__main__":
    vertex, parabola_curve = create_and_display_parabola()
    show_all()