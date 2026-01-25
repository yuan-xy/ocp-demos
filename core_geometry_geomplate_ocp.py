from OCP.BRepBuilderAPI import BRepBuilderAPI_MakePolygon
from OCP.BRepFill import BRepFill_Filling
from OCP.GeomPlate import (
    GeomPlate_BuildPlateSurface,
    GeomPlate_CurveConstraint,
    GeomPlate_PointConstraint,
    GeomPlate_MakeApprox,
)
from OCP.BRepAdaptor import BRepAdaptor_Curve
from OCP.GeomAbs import GeomAbs_C0
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace
from OCP.gp import gp_Pnt

from final_ocp_display import show_object, show_all, red_color, green_color, blue_color, yellow_color, magenta_color, cyan_color


def make_closed_polygon(points):
    """Create a closed polygon wire from a list of gp_Pnt points"""
    poly = BRepBuilderAPI_MakePolygon()
    for pt in points:
        poly.Add(pt)
    poly.Build()
    poly.Close()
    return poly.Wire()


def make_n_sided_filling(edges, points, continuity=GeomAbs_C0):
    """
    Build an n-sided patch using BRepFill_Filling
    edges: list of constraining edges
    points: list of constraining points
    continuity: GeomAbs_C0, etc.
    """
    n_sided = BRepFill_Filling()
    for edg in edges:
        n_sided.Add(edg, continuity)
    for pt in points:
        n_sided.Add(pt)
    n_sided.Build()
    return n_sided.Face()


def build_plate_surface(polygon_wires, points):
    """
    Build a surface using GeomPlate from constraining polygon(s) and point(s)
    """
    # Create plate surface builder
    bpSrf = GeomPlate_BuildPlateSurface(3, 15, 2)
    
    # Add curve constraints from polygon edges
    from OCP.TopExp import TopExp_Explorer
    from OCP.TopAbs import TopAbs_EDGE
    from OCP.TopoDS import TopoDS
    
    for poly_wire in polygon_wires:
        explorer = TopExp_Explorer()
        explorer.Init(poly_wire, TopAbs_EDGE)
        while explorer.More():
            edge = TopoDS.Edge_s(explorer.Current())
            curve_adaptor = BRepAdaptor_Curve(edge)
            constraint = GeomPlate_CurveConstraint(curve_adaptor, 0)
            bpSrf.Add(constraint)
            explorer.Next()
    
    # Add point constraints
    for pt in points:
        bpSrf.Add(GeomPlate_PointConstraint(pt, 0))
    
    bpSrf.Perform()
    
    # Approximate the surface
    srf = bpSrf.Surface()
    tol = 1e-4
    maxSeg, maxDeg, critOrder = 9, 8, 0
    dmax = max([tol, 10 * bpSrf.G0Error()])
    
    plate = GeomPlate_MakeApprox(srf, tol, maxSeg, maxDeg, dmax, critOrder)
    approx_surface = plate.Surface()
    
    # Create a face from the approximated surface
    uMin, uMax, vMin, vMax = approx_surface.Bounds()
    face_maker = BRepBuilderAPI_MakeFace(approx_surface, uMin, uMax, vMin, vMax, tol)
    return face_maker.Face()


if __name__ == "__main__":
    # Example 1: Simple n-sided filling with BRepFill_Filling
    print("=== Example 1: BRepFill_Filling ===")
    p1 = gp_Pnt(0, 0, 0)
    p2 = gp_Pnt(10, 0, 0)
    p3 = gp_Pnt(10, 10, 0)
    p4 = gp_Pnt(0, 10, 0)
    p5 = gp_Pnt(5, 5, 5)  # Center point
    
    polygon_wire = make_closed_polygon([p1, p2, p3, p4])
    
    # Extract edges from wire
    from OCP.TopExp import TopExp_Explorer
    from OCP.TopAbs import TopAbs_EDGE
    from OCP.TopoDS import TopoDS
    
    edges = []
    explorer = TopExp_Explorer()
    explorer.Init(polygon_wire, TopAbs_EDGE)
    while explorer.More():
        edge = TopoDS.Edge_s(explorer.Current())
        edges.append(edge)
        explorer.Next()
    
    # Create filled face
    filled_face = make_n_sided_filling(edges, [p5])
    
    # Display the polygon wire, center point, and filled face
    show_object(polygon_wire, color=blue_color())
    
    # Show center point as a vertex
    from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeVertex
    center_vertex = BRepBuilderAPI_MakeVertex(p5).Vertex()
    show_object(center_vertex, color=red_color())
    
    show_object(filled_face, color=green_color(), alpha=0.7)
    
    # Example 2: GeomPlate surface
    print("\n=== Example 2: GeomPlate surface ===")
    # Create a different polygon for variety
    p6 = gp_Pnt(15, 0, 0)
    p7 = gp_Pnt(25, 0, 0)
    p8 = gp_Pnt(25, 10, 0)
    p9 = gp_Pnt(15, 10, 0)
    p10 = gp_Pnt(20, 5, 3)  # Center point
    
    polygon_wire2 = make_closed_polygon([p6, p7, p8, p9])
    plate_face = build_plate_surface([polygon_wire2], [p10])
    
    show_object(polygon_wire2, color=yellow_color())
    
    center_vertex2 = BRepBuilderAPI_MakeVertex(p10).Vertex()
    show_object(center_vertex2, color=magenta_color())
    
    show_object(plate_face, color=cyan_color(), alpha=0.7)
    
    print("\nBoth examples demonstrate different methods for creating surfaces from boundary constraints.")
    print("Example 1 uses BRepFill_Filling for n-sided patches.")
    print("Example 2 uses GeomPlate_BuildPlateSurface for more complex surface fitting.")
    
    # Show all objects in a single window
    show_all()