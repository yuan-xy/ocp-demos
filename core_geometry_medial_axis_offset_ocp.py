from OCP.gp import gp_Pnt
from OCP.TopAbs import TopAbs_WIRE
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut
from OCP.BRepOffsetAPI import BRepOffsetAPI_MakeOffset
from OCP.GeomAbs import GeomAbs_Arc
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge, BRepBuilderAPI_MakeWire, BRepBuilderAPI_MakeFace
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeVertex
from OCP.TopoDS import TopoDS_Compound
from OCP.BRep import BRep_Builder

from final_ocp_display import show_object, show_all, red_color, green_color, blue_color


def make_vertex(pnt):
    return BRepBuilderAPI_MakeVertex(pnt).Vertex()


def make_edge(v1, v2):
    return BRepBuilderAPI_MakeEdge(v1, v2).Edge()


def make_wire(edges):
    wire_builder = BRepBuilderAPI_MakeWire()
    for edge in edges:
        wire_builder.Add(edge)
    return wire_builder.Wire()


def make_face(wire):
    return BRepBuilderAPI_MakeFace(wire).Face()


def boolean_cut(shapeToCutFrom, cuttingShape):
    cut = BRepAlgoAPI_Cut(shapeToCutFrom, cuttingShape)
    return cut.Shape()


def make_face_to_contour_from():
    v1 = make_vertex(gp_Pnt(0, 0, 0))
    v2 = make_vertex(gp_Pnt(10, 0, 0))
    v3 = make_vertex(gp_Pnt(7, 10, 0))
    v4 = make_vertex(gp_Pnt(10, 20, 0))
    v5 = make_vertex(gp_Pnt(0, 20, 0))
    v6 = make_vertex(gp_Pnt(3, 10, 0))
    e1 = make_edge(v1, v2)
    e2 = make_edge(v2, v3)
    e3 = make_edge(v3, v4)
    e4 = make_edge(v4, v5)
    e5 = make_edge(v5, v6)
    e6 = make_edge(v6, v1)
    
    v7 = make_vertex(gp_Pnt(2, 2, 0))
    v8 = make_vertex(gp_Pnt(8, 2, 0))
    v9 = make_vertex(gp_Pnt(7, 3, 0))
    v10 = make_vertex(gp_Pnt(3, 3, 0))
    e7 = make_edge(v7, v8)
    e8 = make_edge(v8, v9)
    e9 = make_edge(v9, v10)
    e10 = make_edge(v10, v7)
    
    w1 = make_wire([e1, e2, e3, e4, e5, e6])
    f = make_face(w1)
    
    w2 = make_wire([e7, e8, e9, e10])
    f2 = make_face(w2)
    
    f3 = boolean_cut(f, f2)
    return f3


def create_offsets(face, nr_of_counters, distance_between_contours):
    offset = BRepOffsetAPI_MakeOffset()
    offset.Init(GeomAbs_Arc)
    
    explorer = TopExp_Explorer()
    explorer.Init(face, TopAbs_WIRE)
    while explorer.More():
        wire = TopoDS.Wire_s(explorer.Current())
        offset.AddWire(wire)
        explorer.Next()
    
    for i in range(nr_of_counters):
        offset.Perform(-distance_between_contours * i)
        if offset.IsDone():
            yield offset.Shape()


if __name__ == "__main__":
    face = make_face_to_contour_from()
    show_object(face, color=red_color(), alpha=0.3)
    
    for i, contour in enumerate(create_offsets(face, 50, 0.12)):
        color = green_color() if i % 2 == 0 else blue_color()
        show_object(contour, color=color)
    
    print("Created face with medial axis offsets")
    print("Red: Original face with hole")
    print("Green/Blue: Offset contours")
    
    show_all()