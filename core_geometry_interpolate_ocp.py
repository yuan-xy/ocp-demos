from OCP.gp import gp_Pnt
from OCP.BRep import BRep_Tool
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakePolygon
from OCP.GeomAPI import GeomAPI_Interpolate
from OCP.TColgp import TColgp_HArray1OfPnt

from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_VERTEX
from OCP.TopoDS import TopoDS

from final_ocp_display import show_object, show_all, red_color, green_color, blue_color


def get_ordered_vertices_from_wire(wire):
    """Get unique vertices from a wire in order using TopExp_Explorer"""
    explorer = TopExp_Explorer()
    explorer.Init(wire, TopAbs_VERTEX)
    vertices = []
    seen_points = set()
    while explorer.More():
        vertex = TopoDS.Vertex_s(explorer.Current())
        pnt = BRep_Tool.Pnt_s(vertex)
        # Create a tuple rounded to 6 decimal places for comparison
        key = (round(pnt.X(), 6), round(pnt.Y(), 6), round(pnt.Z(), 6))
        if key not in seen_points:
            seen_points.add(key)
            vertices.append(vertex)
        explorer.Next()
    return vertices


if __name__ == "__main__":
    # Create a polygonal wire
    polygon = BRepBuilderAPI_MakePolygon()
    polygon.Add(gp_Pnt(0, 0, 0))
    polygon.Add(gp_Pnt(3, 1, 0))
    polygon.Add(gp_Pnt(5, 4, 1))
    polygon.Add(gp_Pnt(2, 6, 2))
    polygon.Add(gp_Pnt(-1, 5, 1))
    polygon.Add(gp_Pnt(-2, 2, 0))
    polygon.Close()  # Close the polygon
    
    # Get the polygon wire
    polygon_wire = polygon.Wire()
    
    # Get vertices from wire
    vertices = get_ordered_vertices_from_wire(polygon_wire)
    
    # Create array of points for interpolation
    num_points = len(vertices) + 1  # +1 to close the spline
    all_points_in_wire = TColgp_HArray1OfPnt(1, num_points)
    
    for i, vertex in enumerate(vertices):
        the_pnt = BRep_Tool.Pnt_s(vertex)
        all_points_in_wire.SetValue(i + 1, the_pnt)
    
    # Add the first point again to close the spline
    all_points_in_wire.SetValue(num_points, all_points_in_wire(1))
    
    # Perform interpolation
    interpolator = GeomAPI_Interpolate(all_points_in_wire, False, 1e-6)
    interpolator.Perform()
    
    # Get the resulting curve
    interpolated_curve = interpolator.Curve()
    
    # Display the polygon wire in blue
    show_object(polygon_wire, color=blue_color())
    
    # Display the interpolated curve in red
    # Need to create an edge from the curve for display
    from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge
    
    interpolated_edge = BRepBuilderAPI_MakeEdge(interpolated_curve).Edge()
    show_object(interpolated_edge, color=red_color())
    
    # Also display vertices as points
    from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeVertex
    
    for i, vertex in enumerate(vertices):
        pnt = BRep_Tool.Pnt_s(vertex)
        v = BRepBuilderAPI_MakeVertex(pnt).Vertex()
        show_object(v, color=green_color())
    
    print(f"Created a closed polygon with {len(vertices)} vertices")
    print("Interpolated a smooth spline curve through these points")
    
    # Show all objects in a single window
    show_all()