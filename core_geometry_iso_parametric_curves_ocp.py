import math
from OCP.gp import gp_Pnt
from OCP.TColgp import TColgp_Array2OfPnt
from OCP.GeomAPI import GeomAPI_PointsToBSplineSurface
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace, BRepBuilderAPI_MakeEdge
from OCP.Geom import Geom_Surface

from final_ocp_display import show_object, show_all, red_color, blue_color, green_color, yellow_color


def create_surface_points():
    """Creates a set of points defining a wavy surface"""
    # Grid dimensions for points
    u_points = 6
    v_points = 6
    
    points = []
    
    # Generate points for a wavy surface
    for i in range(u_points):
        row = []
        for j in range(v_points):
            # Normalized parameters
            u = i / (u_points - 1) if u_points > 1 else 0
            v = j / (v_points - 1) if v_points > 1 else 0
            
            # Base coordinates
            x = u * 10.0
            y = v * 10.0
            
            # Wavy surface using math functions
            z = (
                2.0 * math.sin(2 * math.pi * u) * math.cos(2 * math.pi * v)
                + 1.0 * math.sin(4 * math.pi * u)
                + 0.5 * math.cos(6 * math.pi * v)
                + 0.3 * math.sin(8 * math.pi * u * v)
            )
            
            row.append(gp_Pnt(x, y, z))
        points.append(row)
    
    return points, u_points, v_points


def points_to_bspline_surface(points, u_points, v_points):
    """Converts a point array to a B-spline surface"""
    # Create 2D point array for OCC
    points_array = TColgp_Array2OfPnt(1, u_points, 1, v_points)
    
    for i in range(u_points):
        for j in range(v_points):
            points_array.SetValue(i + 1, j + 1, points[i][j])
    
    # Create B-spline surface
    surface_builder = GeomAPI_PointsToBSplineSurface(points_array)
    
    if not surface_builder.IsDone():
        raise Exception("Unable to create B-spline surface")
    
    return surface_builder.Surface()


def create_iso_curves(surface, num_u_iso=6, num_v_iso=6):
    """Creates U and V isoparametric curves on the surface"""
    # Get parametric bounds of the surface
    u_min, u_max, v_min, v_max = surface.Bounds()
    
    iso_curves = []
    
    # U isoparametric curves (constant V)
    for i in range(num_v_iso):
        v_param = v_min + (v_max - v_min) * i / (num_v_iso - 1) if num_v_iso > 1 else v_min
        iso_u = surface.VIso(v_param)
        edge = BRepBuilderAPI_MakeEdge(iso_u, u_min, u_max).Edge()
        iso_curves.append(("U", edge))
    
    # V isoparametric curves (constant U)
    for i in range(num_u_iso):
        u_param = u_min + (u_max - u_min) * i / (num_u_iso - 1) if num_u_iso > 1 else u_min
        iso_v = surface.UIso(u_param)
        edge = BRepBuilderAPI_MakeEdge(iso_v, v_min, v_max).Edge()
        iso_curves.append(("V", edge))
    
    return iso_curves


if __name__ == "__main__":
    # Create surface points
    points, u_points, v_points = create_surface_points()
    print(f"Created {u_points}x{v_points} control points for surface")
    
    # Create B-spline surface
    surface = points_to_bspline_surface(points, u_points, v_points)
    
    # Create face from surface
    face = BRepBuilderAPI_MakeFace(surface, 1e-6).Face()
    
    # Create isoparametric curves
    iso_curves = create_iso_curves(surface, num_u_iso=6, num_v_iso=6)
    print(f"Created {len(iso_curves)} isoparametric curves")
    
    # Display the surface face with transparency
    show_object(face, color=green_color(), alpha=0.3)
    
    # Display isoparametric curves with different colors
    for curve_type, edge in iso_curves:
        if curve_type == "U":
            show_object(edge, color=red_color(), alpha=0.8)
        else:
            show_object(edge, color=blue_color(), alpha=0.8)
    
    # Display control points as vertices
    from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeVertex
    
    for i in range(u_points):
        for j in range(v_points):
            vertex = BRepBuilderAPI_MakeVertex(points[i][j]).Vertex()
            show_object(vertex, color=yellow_color())
    
    print("Surface and isoparametric curves created successfully")
    print("Green: B-spline surface (transparent)")
    print("Red: U isoparametric curves (constant V)")
    print("Blue: V isoparametric curves (constant U)")
    print("Yellow: Control points")
    
    # Show all objects in a single window
    show_all()