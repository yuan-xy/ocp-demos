from OCP.BRepFeat import BRepFeat_Gluer
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
from OCP.LocOpe import LocOpe_FindEdges
from OCP.TopAbs import TopAbs_FACE
from OCP.TopExp import TopExp_Explorer
from OCP.TopLoc import TopLoc_Location
from OCP.TopoDS import TopoDS
from OCP.gp import gp_Pnt, gp_Trsf, gp_Vec

from final_ocp_display import show_object, show_all, red_color, green_color, blue_color, yellow_color

def get_faces(_shape):
    topExp = TopExp_Explorer()
    topExp.Init(_shape, TopAbs_FACE)
    _faces = []
    while topExp.More():
        fc = TopoDS.Face_s(topExp.Current())
        _faces.append(fc)
        topExp.Next()
    return _faces

def glue_solids():
    S1 = BRepPrimAPI_MakeBox(
        gp_Pnt(500.0, 500.0, 0.0), gp_Pnt(100.0, 250.0, 300.0)
    ).Shape()
    facesA = get_faces(S1)
    F1 = facesA[5]

    S2 = BRepPrimAPI_MakeBox(
        gp_Pnt(400.0, 400.0, 300.0), gp_Pnt(200.0, 300.0, 500.0)
    ).Shape()
    facesB = get_faces(S2)
    F2 = facesB[4]

    glue1 = BRepFeat_Gluer(S2, S1)
    glue1.Bind(F2, F1)
    shape = glue1.Shape()

    show_object(S1, color=red_color())
    show_object(S2, color=green_color())
    show_object(shape, color=blue_color())

def glue_solids_edges():
    S3 = BRepPrimAPI_MakeBox(500.0, 400.0, 300.0).Shape()
    S4 = BRepPrimAPI_MakeBox(
        gp_Pnt(0.0, 0.0, 300.0), gp_Pnt(200.0, 200.0, 500.0)
    ).Shape()

    faces_S3 = get_faces(S3)
    faces_S4 = get_faces(S4)

    F3, F4 = faces_S3[5], faces_S4[4]

    glue2 = BRepFeat_Gluer(S4, S3)
    glue2.Bind(F4, F3)
    glue2.Build()
    shape = glue2.Shape()

    common_edges = LocOpe_FindEdges(F4, F3)
    common_edges.InitIterator()

    while common_edges.More():
        edge_from = common_edges.EdgeFrom()
        edge_to = common_edges.EdgeTo()
        show_object(edge_from, color=yellow_color())
        show_object(edge_to, color=yellow_color())
        glue2.Bind(edge_from, edge_to)
        common_edges.Next()

    show_object(S3, color=red_color())
    show_object(S4, color=green_color())
    show_object(shape, color=blue_color())

if __name__ == "__main__":
    glue_solids()
    glue_solids_edges()
    show_all()