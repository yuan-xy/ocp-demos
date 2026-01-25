from OCP.gp import gp_Pnt, gp_Pnt2d, gp_Dir2d, gp_Ax22d
from OCP.Geom2d import Geom2d_Circle
from OCP.Geom2dAdaptor import Geom2dAdaptor_Curve
from OCP.GCPnts import GCPnts_UniformAbscissa
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeVertex
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge
from OCP.Geom import Geom_Plane

from final_ocp_display import show_object, show_all, red_color, green_color, blue_color, yellow_color


def extract_points_from_curve():
    """Extract uniformly spaced points from a 2D circle curve"""
    
    radius = 5.0
    abscissa = 3.0
    
    # Create 2D circle (OCP doesn't have gp_OX2d, so we construct axes)
    origin = gp_Pnt2d(0, 0)
    x_dir = gp_Dir2d(1, 0)
    y_dir = gp_Dir2d(0, 1)
    axes = gp_Ax22d(origin, x_dir, y_dir)
    circle = Geom2d_Circle(axes, radius)
    
    # Adapt curve for point sampling
    gac = Geom2dAdaptor_Curve(circle)
    ua = GCPnts_UniformAbscissa(gac, abscissa)
    
    points = []
    if ua.IsDone():
        n = ua.NbPoints()
        for count in range(1, n + 1):
            p = gp_Pnt2d()
            circle.D0(ua.Parameter(count), p)
            points.append(p)
        print(f"Generated {n} uniformly spaced points on circle")
        print(f"Circle radius: {radius}")
        print(f"Abscissa (spacing): {abscissa}")
    else:
        print("Failed to generate uniform points on curve")
        return [], None
    
    # Display circle as 3D edge (in z=0 plane)
    from OCP.gp import gp_Pln
    plane = Geom_Plane(gp_Pln())  # Default XY plane
    circle_edge = BRepBuilderAPI_MakeEdge(circle, plane).Edge()
    show_object(circle_edge, color=blue_color())
    
    # Display points as 3D vertices (z=0)
    for i, p in enumerate(points, 1):
        pnt_3d = gp_Pnt(p.X(), p.Y(), 0)
        vertex = BRepBuilderAPI_MakeVertex(pnt_3d).Vertex()
        show_object(vertex, color=red_color())
        
        param = ua.Parameter(i)
        print(f"Point {i}: ({p.X():.2f}, {p.Y():.2f}), parameter: {param:.2f}")
    
    return points, circle_edge


if __name__ == "__main__":
    print("=== Extract Points from Curve ===")
    print("Generating uniformly spaced points on a 2D circle")
    print("-" * 50)
    
    points, circle = extract_points_from_curve()
    
    if points:
        print(f"\nTotal points extracted: {len(points)}")
        print("\n=== Display Legend ===")
        print("Blue: 2D circle (in z=0 plane)")
        print("Red: Uniformly spaced points")
        
        show_all()
    else:
        print("No points were generated")